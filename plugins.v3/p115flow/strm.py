"""STRM 文件生成与路径映射。

STRM 内容形如 ``{moviepilot_address}/api/v1/plugin/p115flow/redirect_url?pickcode=<pickcode>``，
只包含一行文本，不落地视频数据。
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional, Tuple

STRM_SUFFIX = ".strm"


class StrmError(Exception):
    """STRM 生成失败。"""


def parse_mappings(raw: str) -> List[Tuple[str, str]]:
    """解析映射配置，每行 ``本地目录#115目录``。

    :return: [(本地目录, 115 目录)]，已去空行与去尾部斜杠
    """
    pairs: List[Tuple[str, str]] = []
    for line in str(raw or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "#" not in line:
            continue
        local, _, cloud = line.partition("#")
        local = local.strip().rstrip("/")
        cloud = cloud.strip().rstrip("/")
        if local and cloud:
            pairs.append((local, cloud))
    return pairs


#: 插件 API 路径前缀里的插件 ID，必须与宿主注册的大小写完全一致，
#: 否则 Jellyfin / 播放器请求会 404（MoviePilot 路由区分大小写）。
DEFAULT_PLUGIN_ID = "P115Flow"


def build_content(moviepilot_address: str, pickcode: str, plugin_id: str = DEFAULT_PLUGIN_ID) -> str:
    """拼出 STRM 内容。"""
    base = (moviepilot_address or "").strip().rstrip("/")
    pickcode = (pickcode or "").strip()
    plugin_id = (plugin_id or DEFAULT_PLUGIN_ID).strip()
    if not base:
        raise StrmError("未配置 MoviePilot 地址")
    if not pickcode:
        raise StrmError("缺少 pickcode")
    return f"{base}/api/v1/plugin/{plugin_id}/redirect_url?pickcode={pickcode}"


def map_cloud_to_local(cloud_path: str, mappings: Iterable[Tuple[str, str]]) -> Optional[Path]:
    """把 115 内路径映射为本地路径（取最长前缀匹配）。"""
    cloud_path = "/" + "/".join(part for part in str(cloud_path or "").split("/") if part)
    best: Optional[Tuple[str, str]] = None
    for local_root, cloud_root in mappings:
        root = "/" + "/".join(part for part in cloud_root.split("/") if part)
        if cloud_path == root or cloud_path.startswith(root + "/"):
            if best is None or len(root) > len(best[1]):
                best = (local_root, root)
    if best is None:
        return None
    local_root, cloud_root = best
    relative = cloud_path[len(cloud_root):].lstrip("/")
    return Path(local_root) / relative if relative else Path(local_root)


def write_strm(
    content: str,
    local_dir: Path,
    file_stem: str,
    overwrite: bool = False,
) -> Optional[Path]:
    """在 ``local_dir`` 下写入 ``<file_stem>.strm``；已存在且非空时默认跳过。"""
    target = Path(local_dir) / f"{file_stem}{STRM_SUFFIX}"
    if target.exists() and target.stat().st_size > 0 and not overwrite:
        return None
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.strip() + "\n", encoding="utf-8")
    except OSError as exc:
        raise StrmError(f"写入 STRM 失败: {target}: {exc}") from exc
    return target


# ---------------------------------------------------------------------------
# Jellyfin / Emby 规范路径
# ---------------------------------------------------------------------------

#: 剧集标识后缀（与既有库保持一致，便于媒体服务器直接识别）
TMDB_SUFFIX = " {{tmdb-{tmdb_id}}}"


def _show_name(title: str, year: str | None, tmdb_id: str | None = None) -> str:
    name = f"{title} ({year})" if year else title
    if tmdb_id:
        name += TMDB_SUFFIX.format(tmdb_id=tmdb_id)
    return name


def build_series_strm_path(
    local_root: Path,
    title: str,
    year: str | None,
    season: int,
    episode: int,
    tmdb_id: str | None = None,
) -> Path:
    """剧集 STRM 路径：``<root>/剧名 (年) {tmdb-id}/Season 01/剧名 - S01E01.strm``。"""
    show = _show_name(title, year, tmdb_id)
    season_dir = f"Season {int(season):02d}"
    filename = f"{show} - S{int(season):02d}E{int(episode):02d}.strm"
    return Path(local_root) / show / season_dir / filename


def build_movie_strm_path(
    local_root: Path,
    title: str,
    year: str | None,
    tmdb_id: str | None = None,
) -> Path:
    """电影 STRM 路径：``<root>/片名 (年) {tmdb-id}/片名 (年).strm``。"""
    name = _show_name(title, year, tmdb_id)
    return Path(local_root) / name / f"{name}.strm"


def write_to_path(content: str, target: Path, overwrite: bool = False) -> Path | None:
    """按完整路径写 STRM；已存在且非空则跳过。"""
    target = Path(target)
    if target.exists() and target.stat().st_size > 0 and not overwrite:
        return None
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content.strip() + "\n", encoding="utf-8")
    except OSError as exc:
        raise StrmError(f"写入 STRM 失败: {target}: {exc}") from exc
    return target
