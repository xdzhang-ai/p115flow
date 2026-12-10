"""媒体库刷新。

只调用宿主公开能力，不修改任何宿主数据；失败仅记日志。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, Iterator, List, Optional


def _load_refresh_models():
    """延迟导入宿主的刷新模型。"""
    from app.schemas import RefreshMediaItem  # type: ignore

    return RefreshMediaItem


def iter_refresh_items(paths: Iterable[str]) -> Iterator[Any]:
    """把待刷新路径转换为宿主要求的条目（识别失败则跳过）。"""
    from app.schemas import MediaInfo  # noqa: F401  # 仅用于类型提示的可导入性检查
    from app.sdk.media import MetaInfoPath  # type: ignore
    from app.chain.media import MediaChain  # type: ignore

    RefreshMediaItem = _load_refresh_models()
    chain = MediaChain()
    for path in paths:
        target = Path(path)
        try:
            mediainfo = chain.recognize_media(meta=MetaInfoPath(path=target))
        except Exception:  # noqa: BLE001
            mediainfo = None
        if not mediainfo:
            continue
        yield RefreshMediaItem(
            title=mediainfo.title,
            year=mediainfo.year,
            type=mediainfo.type,
            category=mediainfo.category,
            target_path=target,
        )


def refresh_media_servers(paths: Iterable[str], server_names: List[str], logger: Any) -> int:
    """通知指定媒体服务器刷新这些路径，返回成功刷新的服务器数量。"""
    paths = [str(p) for p in paths if p]
    if not paths:
        return 0
    if not server_names:
        logger.warning("p115flow 未配置媒体服务器，跳过刷新")
        return 0

    from app.sdk.services import MediaServerHelper  # type: ignore

    try:
        services = MediaServerHelper().get_services(name_filters=server_names) or {}
    except Exception as exc:  # noqa: BLE001
        logger.warning(f"p115flow 获取媒体服务器失败：{exc}")
        return 0
    if not services:
        logger.warning("p115flow 没有可用的媒体服务器实例")
        return 0

    items = list(iter_refresh_items(paths))
    if not items:
        logger.warning("p115flow 待刷新路径无法识别媒体信息，跳过")
        return 0

    refreshed = 0
    for name, service in services.items():
        instance = getattr(service, "instance", None)
        if instance is None or getattr(instance, "is_inactive", lambda: False)():
            logger.warning(f"p115flow 媒体服务器 {name} 不可用")
            continue
        try:
            if hasattr(instance, "refresh_library_by_items"):
                instance.refresh_library_by_items(items)
                refreshed += 1
            elif hasattr(instance, "refresh_root_library"):
                # Jellyfin 客户端只提供全库刷新，走降级路径（较慢但有效）
                instance.refresh_root_library()
                refreshed += 1
                logger.info(f"p115flow 媒体服务器 {name} 已触发全库刷新")
            else:
                logger.warning(f"p115flow 媒体服务器 {name} 没有可用的刷新接口")
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"p115flow 刷新 {name} 失败：{exc}")
    return refreshed
