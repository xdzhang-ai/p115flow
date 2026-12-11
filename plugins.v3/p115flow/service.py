"""同步流程编排：订阅 → 缺集/已有 → 搜索 → 转存或离线 → STRM。

两类订阅分开处理：
- 电视剧：按季集计算缺失，只转缺失集
- 电影：没有季集概念，按「是否已有正片文件」判断，转存/离线整部

所有失败只记日志与历史，不向上抛；单轮只处理有限个候选，避免风控。
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .client115 import P115, P115Error, P115RateLimited, P115ShareExpired
from .config import build_mappings
from .matcher import Candidate, Scored, pick
from .pansou import Pansou, PansouError, ShareLink
from .planner import PlanResult, build_plan
from .strm import (
    DEFAULT_PLUGIN_ID,
    StrmError,
    build_content,
    build_movie_strm_path,
    build_series_strm_path,
    map_cloud_to_local,
    parse_mappings,
    write_to_path,
)
from .store import Store

#: 视为正片的扩展名
VIDEO_EXT = {".mkv", ".mp4", ".ts", ".avi", ".m2ts", ".rmvb", ".mov", ".wmv", ".flv", ".iso", ".mpg"}

#: 明显不是正片的文件名片段
_SAMPLE_HINTS = ("sample", "trailer", "预告", "花絮", "样片")


@dataclass
class SyncReport:
    """一轮同步的结果。"""

    scanned: int = 0
    planned: int = 0
    transferred: int = 0
    offlined: int = 0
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
            "offlined": self.offlined,
            "skipped": self.skipped,
            "failed": self.failed,
            "details": self.details[:50],
        }


class SyncService:
    """把各模块串成一条可重复执行的流程。"""

    def __init__(
        self,
        config: Dict[str, Any],
        logger: Any,
        store: Optional[Store] = None,
        plugin_id: str = DEFAULT_PLUGIN_ID,
    ) -> None:
        self._config = config or {}
        self._logger = logger
        self._store = store
        # 插件 API 前缀的大小写必须与宿主注册一致，否则播放端 404
        self._plugin_id = (plugin_id or DEFAULT_PLUGIN_ID).strip()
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

    def _transfer_root(self) -> str:
        return str(self._config.get("transfer_root") or "/").rstrip("/") or "/"

    def _prefer(self) -> Tuple[str, ...]:
        raw = self._config.get("quality_prefer") or ("4K", "1080P")
        if isinstance(raw, str):
            raw = [p.strip() for p in raw.split(",") if p.strip()]
        return tuple(raw)

    def _mappings(self) -> List[Tuple[str, str]]:
        return parse_mappings(build_mappings(self._config))

    # ---------- 基础操作 ----------

    def _walk_files(self, cloud_dir: str, depth: int = 4) -> List[str]:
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

    def _walk_entries(self, cloud_dir: str, depth: int = 4) -> List[Dict[str, Any]]:
        """递归收集目录下的文件条目（含 pickcode 与大小）。"""
        entries: List[Dict[str, Any]] = []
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
                entries.append({**item, "dir": path})
            continue
        return entries

    def _find_show_dir(self, title: str, year: Optional[str]) -> Optional[str]:
        """在 transfer_root 下按名称找已存在的剧集/电影目录。"""
        root = self._transfer_root()
        try:
            items = self.p115.list_dir(root)
        except P115Error:
            return None
        candidates = []
        for item in items:
            if not item["is_dir"]:
                continue
            name = item["name"]
            if title and title in name:
                candidates.append(name)
        if not candidates:
            return None
        if year:
            for name in candidates:
                if str(year) in name:
                    return f"{root}/{name}"
        return f"{root}/{candidates[0]}"

    def _local_root(self, cloud_dir: str) -> Optional[Path]:
        """把 115 目录映射回本地根目录（取最长前缀）。

        映射的本地侧写绝对路径时直接使用；写相对路径时以 ``strm_local_root`` 为根。
        """
        best: Optional[Tuple[str, str]] = None
        for local_root, cloud_root in self._mappings():
            root = cloud_root.rstrip("/")
            if cloud_dir == root or cloud_dir.startswith(root + "/"):
                if best is None or len(root) > len(best[1]):
                    best = (local_root, root)
        if best is None:
            return None
        local = best[0]
        if not local.startswith("/"):
            base = str(self._config.get("strm_local_root") or "").rstrip("/")
            if base:
                return Path(base) / local
        return Path(local)

    def _ensure_strms(
        self,
        cloud_dir: str,
        title: str,
        year: Optional[str],
        kind: str,
        season: Optional[int] = None,
        tmdb_id: Optional[str] = None,
    ) -> int:
        """按媒体服务器规范目录写入 STRM，并返回新写入数量。

        剧集：``剧名 (年) {tmdb-id}/Season 01/剧名 - S01E01.strm``
        电影：``片名 (年) {tmdb-id}/片名 (年).strm``
        """
        base = str(self._config.get("moviepilot_address") or "")
        local_root = self._local_root(cloud_dir)
        if local_root is None:
            self._logger.warning(f"p115flow 目录未匹配 path_mappings，跳过 STRM：{cloud_dir}")
            return 0

        written = 0
        touched: List[Path] = []
        for item in self._walk_entries(cloud_dir):
            if Path(item["name"]).suffix.lower() not in VIDEO_EXT:
                continue
            pickcode = str(item.get("pickcode") or "")
            if not pickcode:
                continue
            try:
                content = build_content(base, pickcode, self._plugin_id)
                if kind == "movie":
                    target = build_movie_strm_path(local_root, title, year, tmdb_id)
                else:
                    file_season, episode = _season_episode_of(item["name"])
                    if not episode or season is None:
                        continue
                    if file_season is not None and file_season != int(season):
                        continue
                    target = build_series_strm_path(
                        local_root, title, year, int(season), episode, tmdb_id
                    )
                if self._write_if_changed(content, target):
                    written += 1
                    touched.append(target)
            except (StrmError, OSError) as exc:
                self._logger.warning(f"p115flow 写 STRM 失败：{exc}")

        if written:
            self._logger.info(f"p115flow 写入 {written} 个 STRM（{kind}），目录：{local_root}")
            self._refresh(touched)
        return written

    @staticmethod
    def _write_if_changed(content: str, target: Path) -> bool:
        """内容一致就不重写，避免每轮都记成“补齐 N 个 STRM”。"""
        try:
            if target.exists() and target.read_text(encoding="utf-8").strip() == content.strip():
                return False
        except OSError:
            pass
        return write_to_path(content, target, overwrite=True)

    def _refresh(self, targets: Iterable[Path]) -> None:
        """通知媒体服务器刷新落盘目录。"""
        names = self._config.get("mediaserver_name") or ""
        if isinstance(names, str):
            names = [n.strip() for n in names.split(",") if n.strip()]
        if not names:
            return
        dirs = sorted({str(p.parent) for p in targets})
        try:
            from .refresh import refresh_media_servers

            refresh_media_servers(dirs, list(names), self._logger)
        except Exception as exc:  # noqa: BLE001
            self._logger.warning(f"p115flow 刷新媒体库失败：{exc}")

    # 订阅流水线的节点（前端按此渲染任务流）
    PIPELINE_STEPS: Tuple[Tuple[str, str], ...] = (
        ("trigger", "订阅触发"),
        ("search", "搜索资源"),
        ("rank", "择优"),
        ("transfer", "转存/离线"),
        ("strm", "生成 STRM"),
        ("refresh", "刷新媒体库"),
        ("done", "本轮完成"),
    )

    @staticmethod
    def _pipeline_node(status: str, message: str) -> int:
        """把最近一次同步的状态映射到流水线节点下标。"""
        text = str(message or "")
        if status in ("ok", "success", "transferred"):
            return 6
        if status in ("skip", "info"):
            return 6
        if status in ("offline_submitted",):
            return 3
        if status in ("offline_failed", "offline_disabled", "need_vip"):
            return 3
        if status in ("rate_limited", "error", "failed"):
            return 3
        if status in ("no_match", "no_candidate", "no_transfer"):
            return 2
        if status == "dry_run":
            return 2
        return 0

    def pipeline(self) -> List[Dict[str, Any]]:
        """每个订阅一条任务流：当前停在哪一步、状态与补充信息。"""
        from app.db.oper.subscribe import SubscribeOper  # 延迟导入

        try:
            subs = SubscribeOper().list("N,R") or []
        except Exception as exc:  # noqa: BLE001
            self._logger.error(f"p115flow 读取订阅失败：{exc}")
            return []

        steps_def = self.PIPELINE_STEPS
        result: List[Dict[str, Any]] = []
        for sub in subs:
            sid = int(getattr(sub, "id", 0) or 0)
            title = str(getattr(sub, "name", "") or "")
            season = getattr(sub, "season", None)
            rows = self._store.history(limit=5, subscribe_id=sid) if self._store else []
            latest = rows[0] if rows else None
            status = str((latest or {}).get("status") or "pending")
            message = str((latest or {}).get("message") or "")
            node = self._pipeline_node(status, message) if latest else 0
            steps = []
            for index, (key, label) in enumerate(steps_def):
                if index < node:
                    state = "done"
                elif index == node:
                    state = "current"
                else:
                    state = "pending"
                steps.append({"key": key, "label": label, "state": state})
            result.append({
                "subscribe_id": sid,
                "title": title,
                "season": season,
                "node": node,
                "step": steps_def[node][1],
                "status": status,
                "time": (latest or {}).get("ts"),
                "message": message,
                "total_episode": getattr(sub, "total_episode", None),
                "lack_episode": getattr(sub, "lack_episode", None),
                "steps": steps,
                "events": [
                    {
                        "ts": row.get("ts"),
                        "status": row.get("status"),
                        "message": row.get("message"),
                    }
                    for row in rows
                ],
            })
        return result

    def _sync_subscribe_progress(self, sub: Any, have: int, total: int) -> None:
        """把实际集数回写给 MoviePilot 订阅，避免它的缺集统计与实际不符。"""
        try:
            from app.db.oper.subscribe import SubscribeOper  # 延迟导入

            mp_total = int(getattr(sub, "total_episode", 0) or 0) or int(total)
            lack = max(0, mp_total - int(have))
            SubscribeOper().update(int(sub.id), {"lack_episode": lack})
            self._logger.info(f"p115flow 订阅 {sub.id} 缺集数更新为 {lack}（已有 {have}/{mp_total}）")
        except Exception as exc:  # noqa: BLE001
            self._logger.warning(f"p115flow 更新订阅缺集数失败：{exc}")

    def _existing_quality_tier(self, names: Iterable[str]) -> Optional[int]:
        """从已有文件名推断当前画质档位（0=2160p，1=1080p，2=720p）。"""
        best: Optional[int] = None
        for name in names:
            lower = str(name).lower()
            if any(w in lower for w in ("2160p", "4k", "uhd")):
                tier = 0
            elif any(w in lower for w in ("1080p", "1080i")):
                tier = 1
            elif "720p" in lower:
                tier = 2
            else:
                continue
            if best is None or tier < best:
                best = tier
        return best

    def _search(self, keyword: str, kinds: Tuple[str, ...]) -> List[Candidate]:
        """搜索并转成候选；kinds 决定要 115 分享还是磁力/电驴。"""
        out: List[Candidate] = []
        try:
            links = self.pansou.search(
                keyword,
                limit=int(self._config.get("pansou_result_limit") or 30),
                kinds=kinds,
            )
        except PansouError as exc:
            self._logger.warning(f"p115flow 搜索失败（{keyword}）：{exc}")
            return out
        for link in links:
            out.append(
                Candidate(
                    title=link.title,
                    url=link.url,
                    password=link.password,
                    channel=link.channel,
                    published_at=link.published_at,
                    kind=link.kind,
                )
            )
        return out

    # ---------- 转存与离线 ----------

    def _receive_share(
        self,
        candidate: Candidate,
        target_cid: int,
        keep: Optional[Iterable[int]] = None,
        season: Optional[int] = None,
    ) -> int:
        """把 115 分享中需要文件转到目标目录，返回转存文件数。"""
        share_code, receive_code = self.p115.parse_share(candidate.url)
        if self._store and self._store.seen(share_code):
            return 0
        try:
            files = self.p115.list_share(candidate.url)
        except P115RateLimited as exc:
            self._logger.warning(f"p115flow 读取分享被限流，本轮停止：{exc}")
            raise
        except P115ShareExpired:
            self._logger.warning(f"p115flow 分享已失效：{candidate.url}")
            return 0

        videos = [
            f for f in files
            if Path(str(f.get("name") or "")).suffix.lower() in VIDEO_EXT
            and not any(h in str(f.get("name") or "").lower() for h in _SAMPLE_HINTS)
        ]
        if not videos:
            return 0
        if keep is not None:
            keep_set = set(keep)
            kept = []
            for f in videos:
                file_season, file_episode = _season_episode_of(f["name"])
                if file_episode not in keep_set:
                    continue
                # 季号必须一致，避免把 S01E01 当成 S02E01 转存
                if season is not None and file_season is not None and file_season != int(season):
                    continue
                kept.append(f)
            videos = kept
            if not videos:
                return 0

        try:
            self.p115.receive(share_code, receive_code, [f["id"] for f in videos], target_cid)
        except P115Error as exc:
            self._logger.warning(f"p115flow 转存失败：{exc}")
            return 0
        if self._store:
            self._store.mark_seen(share_code)
        return len(videos)

    def _submit_offline(self, candidate: Candidate, target_cid: int) -> Dict[str, Any]:
        """提交离线下载；非会员或未启用时直接返回原因。"""
        if not self._config.get("enable_offline"):
            return {"status": "offline_disabled"}
        try:
            info = self.p115.user_info()
        except P115Error as exc:
            return {"status": "offline_failed", "reason": f"账号校验失败：{exc}"}
        if not info.get("is_vip"):
            return {"status": "need_vip", "reason": "离线下载需要 115 会员"}

        try:
            self.p115.add_offline(candidate.url, target_cid)
        except P115Error as exc:
            return {"status": "offline_failed", "reason": str(exc)[:160]}
        return {"status": "offline_submitted"}

    # ---------- 电视剧 ----------

    def sync_tv(self, sub: Any, dry_run: bool = False) -> Dict[str, Any]:
        title = str(getattr(sub, "name", "") or "")
        year = str(getattr(sub, "year", "") or "") or None
        media_id = str(getattr(sub, "media_id", "") or "")
        season = getattr(sub, "season", None)
        if not media_id or season is None:
            return {"title": title, "type": "电视剧", "status": "skip", "reason": "缺少 TMDB ID 或季号"}

        cloud_dir = self._find_show_dir(title, year)
        local_names = self._walk_files(cloud_dir) if cloud_dir else []
        min_tier = self._existing_quality_tier(local_names) if self._config.get("strict_quality") else None
        plan = build_plan(
            tmdb_id=int(media_id),
            season=int(season),
            local_names=local_names,
            start_episode=getattr(sub, "start_episode", None),
            total_episode=getattr(sub, "total_episode", None),
        )
        if not plan.missing:
            healed = 0
            if not dry_run and cloud_dir:
                # 已有集但 STRM 可能缺失（例如上次写入失败），这里补齐
                healed = self._ensure_strms(
                    cloud_dir, title, year, "series", season=int(season), tmdb_id=media_id
                )
            have = len(plan.have)
            total = len(plan.aired) or have
            eps_text = f"{have}/{total} 集"
            if not dry_run:
                self._sync_subscribe_progress(sub, have, total)
            if healed:
                return {
                    "title": title,
                    "type": "电视剧",
                    "status": "ok",
                    "reason": f"{eps_text}已齐，补齐 {healed} 个 STRM",
                    "strm_written": healed,
                    "transferred": 0,
                    "plan": plan.as_dict(),
                }
            return {
                "title": title,
                "type": "电视剧",
                "status": "skip",
                "reason": f"{eps_text}已齐，无需处理",
                "strm_written": 0,
                "plan": plan.as_dict(),
            }
        if dry_run:
            return {"title": title, "type": "电视剧", "status": "dry_run", "plan": plan.as_dict()}

        target_dir = cloud_dir or f"{self._transfer_root()}/{title}"
        keywords = [f"{title} 第{int(season)}季", f"{title} S{int(season):02d}", title]
        candidates: List[Candidate] = []
        for keyword in keywords:
            candidates.extend(self._search(keyword, ("115",)))

        chosen = pick(
            candidates,
            names=[title],
            season=int(season),
            missing=plan.missing,
            prefer=self._prefer(),
            year=year,
            limit=int(self._config.get("max_transfer_per_run") or 5),
            max_tier=min_tier,
        )

        target_cid = self.p115.resolve_cid(target_dir, create=True)
        transferred = 0
        for item in chosen:
            count = self._receive_share(
                item.candidate, target_cid, keep=plan.missing, season=int(season)
            )
            if count:
                transferred += count
                self._logger.info(f"p115flow 转存 {title} 第{season}季 {count} 个文件")
                break

        written = (
            self._ensure_strms(target_dir, title, year, "series", season=int(season), tmdb_id=media_id)
            if transferred else 0
        )

        if not transferred:
            offline_candidates: List[Candidate] = []
            for keyword in keywords:
                offline_candidates.extend(self._search(keyword, ("magnet", "ed2k")))
            offline_pick = pick(
                offline_candidates,
                names=[title],
                season=int(season),
                missing=plan.missing,
                prefer=self._prefer(),
                year=year,
                limit=1,
            )
            if offline_pick:
                result = self._submit_offline(offline_pick[0].candidate, target_cid)
                return {
                    "title": title,
                    "type": "电视剧",
                    "status": result.get("status"),
                    "reason": result.get("reason", ""),
                    "plan": plan.as_dict(),
                    "candidates": len(candidates),
                }
            return {
                "title": title,
                "type": "电视剧",
                "status": "no_match",
                "plan": plan.as_dict(),
                "candidates": len(candidates),
            }

        have = len(plan.have)
        total = len(plan.aired) or have
        if not dry_run:
            self._sync_subscribe_progress(sub, have + transferred, total)
        return {
            "title": title,
            "type": "电视剧",
            "status": "ok",
            "reason": f"补到 {have + transferred}/{total} 集",
            "plan": plan.as_dict(),
            "transferred": transferred,
            "strm_written": written,
        }

    # ---------- 电影 ----------

    def sync_movie(self, sub: Any, dry_run: bool = False) -> Dict[str, Any]:
        title = str(getattr(sub, "name", "") or "")
        year = str(getattr(sub, "year", "") or "") or None
        if not title:
            return {"title": title, "type": "电影", "status": "skip", "reason": "缺少片名"}

        cloud_dir = self._find_show_dir(title, year)
        existing = [
            name for name in (self._walk_files(cloud_dir) if cloud_dir else [])
            if Path(name).suffix.lower() in VIDEO_EXT
        ]
        if existing:
            healed = 0
            if not dry_run and cloud_dir:
                healed = self._ensure_strms(
                    cloud_dir, title, year, "movie",
                    tmdb_id=str(getattr(sub, "media_id", "") or "") or None,
                )
            if not dry_run:
                self._sync_subscribe_progress(sub, 1, 1)
            if healed:
                return {
                    "title": title,
                    "type": "电影",
                    "status": "ok",
                    "reason": f"正片已存在（{len(existing)} 个文件），补齐 {healed} 个 STRM",
                    "strm_written": healed,
                    "transferred": 0,
                    "files": len(existing),
                }
            return {
                "title": title,
                "type": "电影",
                "status": "skip",
                "reason": "正片已存在",
                "strm_written": 0,
                "files": len(existing),
            }

        keywords = [f"{title} {year}" if year else title, title]
        candidates: List[Candidate] = []
        for keyword in keywords:
            candidates.extend(self._search(keyword, ("115",)))

        chosen = pick(
            candidates,
            names=[title],
            season=None,
            missing=[],
            prefer=self._prefer(),
            year=year,
            limit=1,
        )
        if dry_run:
            return {
                "title": title,
                "type": "电影",
                "status": "dry_run",
                "reason": f"115 候选 {len(candidates)} 条，可用 {len(chosen)} 条",
                "candidates": len(candidates),
                "matched": len(chosen),
            }
        if chosen:
            target_dir = f"{self._transfer_root()}/{title}" + (f" ({year})" if year else "")
            target_cid = self.p115.resolve_cid(target_dir, create=True)
            count = self._receive_share(chosen[0].candidate, target_cid)
            if count:
                written = self._ensure_strms(
                    target_dir, title, year, "movie", tmdb_id=str(getattr(sub, "media_id", "") or "") or None
                )
                return {
                    "title": title,
                    "type": "电影",
                    "status": "ok",
                    "transferred": count,
                    "strm_written": written,
                }

        offline_candidates: List[Candidate] = []
        for keyword in keywords:
            offline_candidates.extend(self._search(keyword, ("magnet", "ed2k")))
        offline_pick = pick(
            offline_candidates,
            names=[title],
            season=None,
            missing=[],
            prefer=self._prefer(),
            year=year,
            limit=1,
        )
        if offline_pick:
            target_dir = f"{self._transfer_root()}/{title}" + (f" ({year})" if year else "")
            target_cid = self.p115.resolve_cid(target_dir, create=True)
            result = self._submit_offline(offline_pick[0].candidate, target_cid)
            return {
                "title": title,
                "type": "电影",
                "status": result.get("status"),
                "reason": result.get("reason", ""),
                "candidates": len(candidates),
            }

        return {"title": title, "type": "电影", "status": "no_match", "candidates": len(candidates)}

    # ---------- 入口 ----------

    def sync_subscription(self, sub: Any, dry_run: bool = False) -> Dict[str, Any]:
        """按订阅类型分派到电视剧或电影流程。"""
        mtype = str(getattr(sub, "type", "") or "")
        try:
            if mtype == "电影":
                return self.sync_movie(sub, dry_run=dry_run)
            return self.sync_tv(sub, dry_run=dry_run)
        except P115RateLimited as exc:
            return {
                "title": str(getattr(sub, "name", "") or ""),
                "type": mtype or "未知",
                "status": "rate_limited",
                "reason": f"{str(exc)[:160]}（稍后自动重试）",
            }
        except P115Error as exc:
            return {
                "title": str(getattr(sub, "name", "") or ""),
                "type": mtype or "未知",
                "status": "error",
                "reason": str(exc)[:200],
            }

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
            elif status == "offline_submitted":
                report.offlined += 1
            elif status in ("skip", "no_candidate", "no_match", "no_transfer", "need_vip", "offline_disabled", "offline_failed", "rate_limited"):
                report.skipped += 1
            report.add(**result)

            # 「没有缺集、也没有补 STRM」属于空跑，不写历史，避免刷屏
            boring = status == "skip" and not result.get("strm_written")
            if self._store and not boring:
                self._store.add_history(
                    title=str(result.get("title") or ""),
                    action="sync",
                    status="ok" if status in ("ok", "dry_run", "offline_submitted") else status,
                    message=str(result.get("reason") or ""),
                    subscribe_id=getattr(sub, "id", None),
                    season=getattr(sub, "season", None),
                )
        return report


_SE_RE = re.compile(r"[Ss](\d{1,2})[\s._-]*[Ee](\d{1,4})")
_EP_RE = re.compile(r"第\s*(\d{1,4})\s*[集话話]")


def _season_episode_of(filename: str) -> Tuple[Optional[int], Optional[int]]:
    """解析 (季号, 集号)；只有中文集号时季号为 None。"""
    text = str(filename)
    match = _SE_RE.search(text)
    if match:
        return int(match.group(1)), int(match.group(2))
    match = _EP_RE.search(text)
    if match:
        return None, int(match.group(1))
    return None, None


def _episode_of(filename: str) -> Optional[int]:
    """从文件名提取集号（供缺集过滤）。"""
    return _season_episode_of(filename)[1]
