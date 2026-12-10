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


def build_content(moviepilot_address: str, pickcode: str) -> str:
    """拼出 STRM 内容。"""
    base = (moviepilot_address or "").strip().rstrip("/")
    pickcode = (pickcode or "").strip()
    if not base:
        raise StrmError("未配置 MoviePilot 地址")
    if not pickcode:
        raise StrmError("缺少 pickcode")
    return f"{base}/api/v1/plugin/p115flow/redirect_url?pickcode={pickcode}"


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
