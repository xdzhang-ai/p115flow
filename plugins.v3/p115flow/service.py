"""同步流程编排：订阅 → 缺集 → 搜索 → 转存 → STRM。

设计要点：
- 宿主侧只读（订阅数据、TMDB、媒体服务器）
- 所有失败只记日志与历史，不向上抛
- 幂等：同一分享 code 只转存一次
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .client115 import P115, P115Error, P115ShareExpired
from .matcher import Candidate, Scored, pick
from .pansou import Pansou, PansouError, ShareLink
from .planner import PlanResult, build_plan
from .strm import StrmError, build_content, map_cloud_to_local, parse_mappings, write_strm
from .store import Store


@dataclass
class SyncReport:
    """一轮同步的结果。"""

    scanned: int = 0
    planned: int = 0
    transferred: int = 0
    skipped: int = 0
    failed: int = 0
    details: List[Dict[str, Any]] = field(default_factory=list)

    def add(self, **kwargs: Any) -> None:
        self.details.append(kwargs)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "scanned": self.scanned,
            "planned": self.planned,
            "transferred": self.transferred,
            "skipped": self.skipped,
            "failed": self.failed,
            "details": self.details[:50],
        }


class SyncService:
    """把各模块串成一条可重复执行的流程。"""

    def __init__(self, config: Dict[str, Any], logger: Any, store: Optional[Store] = None) -> None:
        self._config = config or {}
        self._logger = logger
        self._store = store
        self._p115: Optional[P115] = None
        self._pansou: Optional[Pansou] = None

    # ---------- 组件 ----------

    @property
    def p115(self) -> P115:
        if self._p115 is None:
            self._p115 = P115(str(self._config.get("p115_cookie") or ""))
        return self._p115

    @property
    def pansou(self) -> Pansou:
        if self._pansou is None:
            self._pansou = Pansou(
                str(self._config.get("pansou_url") or ""),
                timeout=int(self._config.get("pansou_timeout") or 45),
                channels=self._channels(),
            )
        return self._pansou

    def _channels(self) -> List[str]:
        raw = self._config.get("pansou_channels") or []
        if isinstance(raw, str):
            raw = [part.strip() for part in raw.replace("\n", ",").split(",")]
        return [str(item).strip() for item in raw if str(item).strip()]

    # ---------- 工具 ----------

    def _walk_files(self, cloud_dir: str, depth: int = 2) -> List[str]:
        """递归收集目录下文件名（默认两层，够覆盖 剧名/季/集 结构）。"""
        names: List[str] = []
        queue: List[Tuple[str, int]] = [(cloud_dir, 0)]
        while queue:
            path, level = queue.pop(0)
            try:
                items = self.p115.list_dir(path)
            except P115Error:
                continue
            for item in items:
                if item["is_dir"]:
                    if level < depth:
                        queue.append((f"{path.rstrip('/')}/{item['name']}", level + 1))
                    continue
                names.append(item["name"])
        return names

    def _show_dir(self, title: str, year: Optional[str]) -> Optional[str]:
        """按名称在 transfer_root 下找到剧集目录。"""
        root = str(self._config.get("transfer_root") or "/")
        try:
            items = self.p115.list_dir(root)
        except P115Error:
            return None
        for item in items:
            if not item["is_dir"]:
                continue
            name = item["name"]
            if title and title in name:
                if year and str(year) in name:
                    return f"{root.rstrip('/')}/{name}"
                return f"{root.rstrip('/')}/{name}"
        return None

    def _mappings(self) -> List[Tuple[str, str]]:
        return parse_mappings(str(self._config.get("path_mappings") or ""))

    def _write_strms(self, files: Iterable[Dict[str, Any]], cloud_dir: str) -> int:
        """为转存后的文件写 STRM，返回写入数量。"""
        base = str(self._config.get("moviepilot_address") or "")
        mappings = self._mappings()
        local_dir = map_cloud_to_local(cloud_dir, mappings)
        if local_dir is None:
            self._logger.warning(f"p115flow 目录未匹配 path_mappings，跳过 STRM：{cloud_dir}")
            return 0
        written = 0
        for item in files:
            pickcode = str(item.get("pickcode") or "")
            if not pickcode:
                continue
            try:
                content = build_content(base, pickcode)
                stem = Path(str(item.get("name") or "unknown")).stem
                if write_strm(content, local_dir, stem):
                    written += 1
            except (StrmError, OSError) as exc:
                self._logger.warning(f"p115flow 写 STRM 失败：{exc}")
        return written

    # ---------- 单条订阅 ----------

    def sync_subscription(self, sub: Any, dry_run: bool = False) -> Dict[str, Any]:
        """处理一条订阅，返回结果摘要。"""
        title = str(getattr(sub, "name", "") or "")
        year = str(getattr(sub, "year", "") or "") or None
        media_id = str(getattr(sub, "media_id", "") or "")
        season = getattr(sub, "season", None)
        if not media_id or season is None:
            return {"title": title, "status": "skip", "reason": "缺少 TMDB ID 或季号（暂只处理电视剧）"}

        cloud_dir = self._show_dir(title, year)
        local_names = self._walk_files(cloud_dir) if cloud_dir else []
        plan = build_plan(
            tmdb_id=int(media_id),
            season=int(season),
            local_names=local_names,
            start_episode=getattr(sub, "start_episode", None),
            total_episode=getattr(sub, "total_episode", None),
        )
        if not plan.missing:
            return {"title": title, "status": "skip", "reason": "没有缺失集", "plan": plan.as_dict()}
        if dry_run:
            return {"title": title, "status": "dry_run", "plan": plan.as_dict()}

        keywords = [f"{title} 第{int(season)}季", f"{title} S{int(season):02d}", title]
        candidates: List[Candidate] = []
        for keyword in keywords:
            try:
                for link in self.pansou.search(keyword, limit=int(self._config.get("pansou_result_limit") or 30)):
                    candidates.append(
                        Candidate(
                            title=link.title,
                            url=link.url,
                            password=link.password,
                            channel=link.channel,
                            published_at=link.published_at,
                        )
                    )
            except PansouError as exc:
                self._logger.warning(f"p115flow 搜索失败（{keyword}）：{exc}")
        if not candidates:
            return {"title": title, "status": "no_candidate", "plan": plan.as_dict()}

        names = [title] + ([str(getattr(sub, "name", ""))] if title else [])
        chosen = pick(
            candidates,
            names=[n for n in names if n],
            season=int(season),
            missing=plan.missing,
            prefer=self._config.get("quality_prefer") or ("4K", "1080P"),
            year=year,
            limit=int(self._config.get("max_transfer_per_run") or 5),
        )
        if not chosen:
            return {"title": title, "status": "no_match", "plan": plan.as_dict(), "candidates": len(candidates)}

        target_dir = cloud_dir or f"{str(self._config.get('transfer_root') or '/').rstrip('/')}/{title}"
        target_cid = self.p115.resolve_cid(target_dir, create=True)

        transferred = 0
        written = 0
        for item in chosen:
            share_code, receive_code = self.p115.parse_share(item.candidate.url)
            if self._store and self._store.seen(share_code):
                continue
            try:
                files = self.p115.list_share(item.candidate.url)
            except P115ShareExpired:
                self._logger.warning(f"p115flow 分享已失效：{item.candidate.url}")
                continue
            wanted = [f for f in files if _episode_of(f["name"]) in set(plan.missing)]
            if not wanted:
                continue
            try:
                self.p115.receive(share_code, receive_code, [f["id"] for f in wanted], target_cid)
            except P115Error as exc:
                self._logger.warning(f"p115flow 转存失败：{exc}")
                continue
            transferred += len(wanted)
            if self._store:
                self._store.mark_seen(share_code)
            time.sleep(max(0.5, float(self._config.get("max_transfer_per_run") or 1) * 0.2))
            try:
                written += self._write_strms(self.p115.list_dir(target_dir), target_dir)
            except P115Error as exc:
                self._logger.warning(f"p115flow 读取转存结果失败：{exc}")
            break  # 一轮只处理一个候选，避免批量风控

        return {
            "title": title,
            "status": "ok" if transferred else "no_transfer",
            "plan": plan.as_dict(),
            "transferred": transferred,
            "strm_written": written,
        }

    # ---------- 入口 ----------

    def run(self, dry_run: Optional[bool] = None) -> SyncReport:
        """执行一轮同步（只处理 N/R 状态订阅）。"""
        from app.db.oper.subscribe import SubscribeOper  # 延迟导入，便于脱离宿主测试

        report = SyncReport()
        dry = bool(self._config.get("dry_run")) if dry_run is None else bool(dry_run)
        try:
            subscribes = SubscribeOper().list("N,R") or []
        except Exception as exc:  # noqa: BLE001
            self._logger.error(f"p115flow 读取订阅失败：{exc}")
            return report

        for sub in subscribes:
            report.scanned += 1
            try:
                result = self.sync_subscription(sub, dry_run=dry)
            except Exception as exc:  # noqa: BLE001
                report.failed += 1
                report.add(title=str(getattr(sub, "name", "")), status="error", reason=str(exc)[:200])
                self._logger.error(f"p115flow 处理订阅 {getattr(sub, 'name', '')} 失败：{exc}")
                continue

            status = result.get("status")
            if status == "dry_run":
                report.planned += 1
            elif status == "ok":
                report.transferred += int(result.get("transferred") or 0)
            elif status in ("skip", "no_candidate", "no_match", "no_transfer"):
                report.skipped += 1
            report.add(**result)

            if self._store:
                self._store.add_history(
                    title=str(result.get("title") or ""),
                    action="sync",
                    status="success" if status in ("ok", "dry_run") else status,
                    message=str(result.get("reason") or ""),
                    subscribe_id=getattr(sub, "id", None),
                    season=getattr(sub, "season", None),
                )
        return report


def _episode_of(filename: str) -> Optional[int]:
    """从文件名提取集号（供缺集过滤）。"""
    import re

    match = re.search(r"[Ss]\d{1,2}[\s._-]*[Ee](\d{1,4})", str(filename))
    if not match:
        match = re.search(r"第\s*(\d{1,4})\s*[集话話]", str(filename))
    if not match:
        return None
    try:
        return int(match.group(1))
    except ValueError:
        return None
