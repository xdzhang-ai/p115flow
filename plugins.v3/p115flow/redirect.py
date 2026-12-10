"""STRM 播放时的 302 跳转端点。

STRM 里只有一行指向本端点的 URL，播放器请求后由本端点换取网盘直链并 302 跳转，
视频数据不经过 MoviePilot。
"""

from __future__ import annotations

from typing import Optional
from urllib.parse import quote

from starlette.responses import JSONResponse, Response

from .client115 import P115, P115Error, P115ShareExpired


def _content_disposition(file_name: str) -> str:
    """非 ASCII 文件名用 RFC 5987 写法，避免下载器解析失败。"""
    name = (file_name or "").strip() or "video"
    try:
        name.encode("ascii")
        return f'attachment; filename="{name}"'
    except UnicodeEncodeError:
        return f"attachment; filename*=UTF-8''{quote(name, safe='')}"


def build_redirect_response(
    api: P115,
    pickcode: str,
    file_name: str = "",
    user_agent: Optional[str] = None,
) -> Response:
    """校验 pickcode 并返回 302；失败返回结构化错误，不抛异常到宿主。"""
    pickcode = (pickcode or "").strip()
    if not pickcode:
        return JSONResponse({"error": "缺少 pickcode 参数"}, status_code=400)
    if len(pickcode) != 17 or not pickcode.isalnum():
        return JSONResponse({"error": f"非法 pickcode: {pickcode}"}, status_code=400)

    try:
        url = api.download_url(pickcode, user_agent=user_agent)
    except P115ShareExpired as exc:
        return JSONResponse({"error": f"分享已失效: {str(exc)[:80]}"}, status_code=410)
    except P115Error as exc:
        return JSONResponse({"error": f"获取直链失败: {str(exc)[:120]}"}, status_code=500)

    return Response(
        status_code=302,
        headers={
            "Location": url,
            "Content-Disposition": _content_disposition(file_name),
            "Cache-Control": "no-store",
        },
        media_type="application/json",
    )
