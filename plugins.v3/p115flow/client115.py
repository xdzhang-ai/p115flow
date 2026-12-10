"""115 网盘业务客户端。

只封装本插件需要的五件事：账号校验、目录解析、分享列表、转存、直链。

注意：``p115client`` 必须在本模块导入前完成兼容垫片（见 ``compat115.py``）。
"""

from __future__ import annotations

import time
from typing import Any, Dict, Iterable, List, Optional, Tuple
from urllib.parse import parse_qs, urlsplit

from . import compat115

compat115.ensure()

from .config import (  # noqa: E402
    DEFAULT_CONFIG,  # noqa: F401  （保持与配置同源）
)

# 延迟导入 p115client，确保垫片先执行
from p115client import P115Client  # noqa: E402
from p115client.fs import P115ShareFileSystem  # noqa: E402


class P115Error(Exception):
    """115 操作失败。"""


class P115AuthError(P115Error):
    """115 凭证无效或已被风控。"""


class P115ShareExpired(P115Error):
    """分享链接已失效。"""


class P115RateLimited(P115Error):
    """115 接口限流（频繁读取分享会被封 IP 一段时间）。"""


_EXPIRED_HINTS = ("分享已取消", "分享不存在", "分享已过期", "share_not_found")
_AUTH_HINTS = ("请重新登录", "登录失败", "token", "cookie")


def _pick(item: Dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if item.get(key) not in (None, ""):
            return item[key]
    return None


class P115:
    """115 网盘最小业务封装（同步实现）。"""

    def __init__(self, cookie: str, rate_limit: float = 1.0) -> None:
        cookie = (cookie or "").strip()
        if not cookie:
            raise P115AuthError("未配置 115 Cookie")
        self._cookie = cookie
        self._rate_limit = max(0.2, float(rate_limit))
        self._last_call = 0.0
        self._client: Optional[P115Client] = None
        self._cid_cache: Dict[str, int] = {"/": 0}

    # ---------- 基础 ----------

    @property
    def client(self) -> P115Client:
        if self._client is None:
            self._client = P115Client(self._cookie)
        return self._client

    def _throttle(self) -> None:
        wait = self._rate_limit - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        self._last_call = time.monotonic()

    def _call(self, func, *args, **kwargs):
        """限速 + 重试 + 错误归类。"""
        last: Optional[Exception] = None
        for attempt in range(3):
            self._throttle()
            try:
                return func(*args, **kwargs)
            except Exception as exc:  # noqa: BLE001 - 统一归类后重抛
                text = str(exc)
                if "405" in text or "429" in text or "Too Many" in text:
                    raise P115RateLimited(f"115 接口限流：{text[:80]}") from exc
                if any(h in text for h in _EXPIRED_HINTS):
                    raise P115ShareExpired(text) from exc
                if any(h in text for h in _AUTH_HINTS):
                    raise P115AuthError(text) from exc
                last = exc
                time.sleep(1.5 * (attempt + 1))
        raise P115Error(str(last) if last else "115 调用失败")

    # ---------- 账号 ----------

    def user_info(self) -> Dict[str, Any]:
        resp = self._call(self.client.user_info)
        data = (resp or {}).get("data") or {}
        if not data:
            raise P115AuthError("115 账号信息为空，请更新 Cookie")
        return {
            "user_id": str(data.get("user_id") or ""),
            "user_name": str(data.get("user_name") or ""),
            "is_vip": str(data.get("is_vip") or "0") != "0",
        }

    # ---------- 目录 ----------

    def _children(self, cid: int) -> List[Dict[str, Any]]:
        resp = self._call(self.client.fs_files, cid)
        return list((resp or {}).get("data") or [])

    def resolve_cid(self, path: str, create: bool = False) -> int:
        """把 ``/a/b/c`` 解析成目录 cid；``create=True`` 时逐级创建。"""
        path = "/" + "/".join(part for part in (path or "/").split("/") if part)
        if path in self._cid_cache:
            return self._cid_cache[path]

        cid = 0
        walked = ""
        for part in [p for p in path.split("/") if p]:
            walked = f"{walked}/{part}"
            if walked in self._cid_cache:
                cid = self._cid_cache[walked]
                continue
            found = None
            for item in self._children(cid):
                if _pick(item, "n", "name") == part and (_pick(item, "cid") is not None):
                    found = int(_pick(item, "cid"))
                    break
            if found is None:
                if not create:
                    raise P115Error(f"115 目录不存在: {walked}")
                resp = self._call(self.client.fs_mkdir, {"cname": part}, cid)
                found = int(((resp or {}).get("cid")) or ((resp or {}).get("data") or {}).get("cid") or 0)
                if not found:
                    raise P115Error(f"115 创建目录失败: {walked}")
            self._cid_cache[walked] = found
            cid = found
        self._cid_cache[path] = cid
        return cid

    def list_dir(self, path: str) -> List[Dict[str, Any]]:
        """列出目录内容，返回统一结构。"""
        cid = self.resolve_cid(path)
        out: List[Dict[str, Any]] = []
        for item in self._children(cid):
            # 115 的文件条目同时带 cid 和 fid，只能靠 fid 是否为空判断目录
            fid = _pick(item, "fid", "file_id")
            is_dir = not fid and _pick(item, "cid") is not None
            out.append(
                {
                    "name": str(_pick(item, "n", "name") or ""),
                    "id": str(_pick(item, "cid") if is_dir else fid or ""),
                    "is_dir": is_dir,
                    "size": int(_pick(item, "s", "size") or 0),
                    "pickcode": str(_pick(item, "pc", "pick_code") or ""),
                    "sha1": str(_pick(item, "sha", "sha1") or ""),
                }
            )
        return out

    # ---------- 分享 ----------

    @staticmethod
    def parse_share(url: str) -> Tuple[str, str]:
        """从分享链接解析 ``(share_code, receive_code)``，支持带密码与不带密码。"""
        parts = urlsplit(url.strip())
        seg = [s for s in parts.path.split("/") if s]
        if not seg or seg[0] != "s" or len(seg) < 2:
            raise P115Error(f"无法解析 115 分享链接: {url}")
        share_code = seg[1]
        receive_code = ""
        if parts.query:
            receive_code = (parse_qs(parts.query).get("password") or [""])[0]
        return share_code, receive_code

    def list_share(self, url: str) -> List[Dict[str, Any]]:
        """列出分享内**递归**的文件（含目录内文件），用于按集转存。"""
        share_code, receive_code = self.parse_share(url)
        fs = P115ShareFileSystem(self._client_or_new(), share_code, receive_code or None)
        out: List[Dict[str, Any]] = []
        try:
            # walk() 产出 (root, dirs, files)，其中各项是 dict 风格的 AttrDict
            for _root, _dirs, files in fs.walk("/"):
                for item in files or []:
                    if isinstance(item, dict):
                        name = str(item.get("name") or "")
                        file_id = item.get("id")
                        size = int(item.get("size") or 0)
                    else:  # 兼容未来的 Path 风格返回值
                        name = str(getattr(item, "name", "") or "")
                        file_id = getattr(item, "id", None)
                        size = int(getattr(item, "size", 0) or 0)
                    if not name or file_id is None:
                        continue
                    out.append({"name": name, "id": str(file_id), "size": size})
        except P115ShareExpired:
            raise
        except Exception as exc:  # noqa: BLE001
            text = str(exc)
            if "405" in text or "429" in text:
                raise P115RateLimited(f"115 接口限流：{text[:80]}") from exc
            if any(h in text for h in _EXPIRED_HINTS):
                raise P115ShareExpired(text) from exc
            raise P115Error(f"读取分享失败: {text[:120]}") from exc
        return out

    def _client_or_new(self) -> P115Client:
        return self.client

    def receive(self, share_code: str, receive_code: str, file_ids: Iterable[str], target_cid: int) -> Dict[str, Any]:
        """把分享中的指定文件转存到自己网盘的 ``target_cid``。"""
        ids = [str(i) for i in file_ids if str(i).strip()]
        if not ids:
            raise P115Error("没有要转存的文件 id")
        payload = {
            "share_code": share_code,
            "receive_code": receive_code,
            "file_id": ",".join(ids),
            "cid": target_cid,
        }
        resp = self._call(self.client.share_receive, payload)
        if not (resp or {}).get("state", True):
            raise P115Error(f"转存失败: {(resp or {}).get('error')}")
        return resp

    # ---------- 离线 ----------

    def add_offline(self, url: str, target_cid: int, savepath: str = "") -> Dict[str, Any]:
        """提交单条离线（云下载）任务，需 115 会员。

        :param url: HTTP/HTTPS/FTP/磁力/电驴链接
        :param target_cid: 保存目录 cid
        :param savepath: 目录下相对路径（可空）
        """
        url = str(url or "").strip()
        if not url:
            raise P115Error("离线链接为空")
        payload: Dict[str, Any] = {"url": url, "wp_path_id": target_cid}
        if savepath:
            payload["savepath"] = savepath
        resp = self._call(self.client.clouddownload_task_add_url, payload) or {}
        if not resp.get("state"):
            detail = (
                resp.get("error_msg")
                or (resp.get("data") or {}).get("error_msg")
                or resp.get("error")
                or "未知原因"
            )
            raise P115Error(f"离线提交失败: {detail}")
        return resp

    def offline_task(self, task_id: str) -> Dict[str, Any]:
        resp = self._call(self.client.clouddownload_task, {"page": 1, "size": 30})
        data = (resp or {}).get("data") or {}
        for task in data.get("tasks") or []:
            if str(task.get("info_hash") or task.get("task_id") or "") == str(task_id):
                return task
        return {}

    # ---------- 直链 ----------

    def download_url(self, pickcode: str, user_agent: Optional[str] = None) -> str:
        if not pickcode or len(pickcode) != 17 or not pickcode.isalnum():
            raise P115Error(f"非法 pickcode: {pickcode!r}")
        url = self._call(self.client.download_url, pickcode, user_agent=user_agent)
        return str(url)
