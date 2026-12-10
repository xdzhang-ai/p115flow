"""网盘搜索客户端（pansou 兼容接口）。

仅依赖标准库，接口形态：``POST {base}/api/search``，返回 ``data.results[].links[]``。
响应可能包含非法 UTF-8 字节，必须容错解码。
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class ShareLink:
    """一条 115 分享链接。"""

    title: str
    url: str
    password: str
    channel: str
    published_at: str

    def as_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "password": self.password,
            "channel": self.channel,
            "published_at": self.published_at,
        }


class PansouError(Exception):
    """搜索服务不可用或返回异常。"""


class Pansou:
    """pansou 搜索客户端。"""

    def __init__(self, base_url: str, timeout: int = 45, channels: Optional[List[str]] = None) -> None:
        base_url = (base_url or "").strip().rstrip("/")
        if not base_url:
            raise PansouError("未配置网盘搜索地址")
        if not base_url.startswith(("http://", "https://")):
            raise PansouError("网盘搜索地址必须以 http:// 或 https:// 开头")
        self._base = base_url
        self._timeout = max(5, min(int(timeout or 45), 120))
        self._channels = [c for c in (channels or []) if str(c).strip()]

    def search(self, keyword: str, limit: int = 30, refresh: bool = False) -> List[ShareLink]:
        """按关键词搜索，仅返回 115 分享。"""
        keyword = (keyword or "").strip()
        if not keyword:
            return []

        payload: Dict[str, Any] = {
            "kw": keyword,
            "refresh": bool(refresh),
            "res": "results",
            "src": "all",
        }
        if self._channels:
            payload["channels"] = self._channels

        raw = self._post(payload)
        try:
            doc = json.loads(raw.decode("utf-8", "replace"))
        except json.JSONDecodeError as exc:
            raise PansouError(f"搜索响应不是合法 JSON: {str(exc)[:80]}") from exc

        results = ((doc or {}).get("data") or {}).get("results") or []
        links: List[ShareLink] = []
        for item in results:
            title = str(item.get("title") or "")
            published = str(item.get("datetime") or "")[:10]
            channel = str(item.get("channel") or "")
            for link in item.get("links") or []:
                if str(link.get("type") or "").lower() != "115":
                    continue
                url = str(link.get("url") or "").strip()
                if "115" not in url:
                    continue
                links.append(
                    ShareLink(
                        title=title,
                        url=url,
                        password=str(link.get("password") or ""),
                        channel=channel,
                        published_at=published,
                    )
                )
                if len(links) >= max(1, int(limit)):
                    return links
        return links

    def _post(self, payload: Dict[str, Any]) -> bytes:
        req = urllib.request.Request(
            f"{self._base}/api/search",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            raise PansouError(f"搜索接口返回 HTTP {exc.code}") from exc
        except urllib.error.URLError as exc:
            raise PansouError(f"搜索服务不可达: {exc.reason}") from exc
        except TimeoutError as exc:
            raise PansouError(f"搜索超时（{self._timeout}s）") from exc
