"""插件配置模型与默认值。

约定：**所有外部依赖（地址、端口、Cookie、密钥）一律留空**，由用户在插件配置页填写。
代码中不得出现任何真实地址或密钥。
"""

from __future__ import annotations

from typing import Any, Dict, List

#: 实测可用的网盘搜索频道名（仅名称，非地址；用户可自行增删）
DEFAULT_CHANNELS: List[str] = [
    "QukanMovie",
    "Lsp115",
    "vip115hot",
    "dianying4k",
    "gimy100",
    "gimy115iso",
    "douerpan",
]

#: 配置默认值（键名即表单 model）
DEFAULT_CONFIG: Dict[str, Any] = {
    # 基础
    "enabled": False,
    "notify": True,
    "cron": "0 */2 * * *",
    "dry_run": False,
    # 搜索
    "pansou_url": "",
    "pansou_channels": list(DEFAULT_CHANNELS),
    "pansou_result_limit": 30,
    "pansou_timeout": 45,
    "quality_prefer": ["4K", "1080P"],
    # 网盘
    "p115_cookie": "",
    "transfer_root": "/电影",
    "enable_offline": True,
    "max_transfer_per_run": 5,
    # STRM
    "strm_local_root": "",
    "path_mappings": "",
    "moviepilot_address": "",
    "mediaserver_name": "",
    # 存储
    "enable_storage": False,
    "storage_display_name": "115网盘",
    "storage_readonly": False,
}

#: 必填项（为空时插件降级为「未配置」，不启动同步）
REQUIRED_KEYS: Dict[str, str] = {
    "p115_cookie": "115 Cookie",
    "pansou_url": "网盘搜索地址",
    "strm_local_root": "STRM 本地根目录",
    "moviepilot_address": "MoviePilot 地址",
}


def merge_config(config: Dict[str, Any] | None) -> Dict[str, Any]:
    """把用户配置合并到默认值上，返回完整配置。"""
    merged = dict(DEFAULT_CONFIG)
    if config:
        merged.update({k: v for k, v in config.items() if v is not None})
    return merged


def missing_required(config: Dict[str, Any]) -> List[str]:
    """返回缺失的必填项中文名，用于启动时提示。"""
    return [
        label
        for key, label in REQUIRED_KEYS.items()
        if not str(config.get(key) or "").strip()
    ]
