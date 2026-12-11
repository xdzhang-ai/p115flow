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
    "strict_quality": True,
    # 网盘
    "p115_cookie": "",
    "transfer_root": "/电影",
    "enable_offline": True,
    "max_transfer_per_run": 5,
    # STRM
    "strm_local_root": "",
    "path_mappings": "",
    "mapping_1_local": "",
    "mapping_1_cloud": "",
    "mapping_2_local": "",
    "mapping_2_cloud": "",
    "mapping_3_local": "",
    "mapping_3_cloud": "",
    "mapping_4_local": "",
    "mapping_4_cloud": "",
    "moviepilot_address": "",
    "mediaserver_name": "",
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


# ---------------------------------------------------------------------------
# 配置页（Vuetify 模式，无需前端构建）
# ---------------------------------------------------------------------------

#: 界面模式：
#: - panels = VExpansionPanels 折叠分组（宿主已有先例，默认最稳）
#: - tabs = VTabs 分页（部分构建未注册 VTabs 时会空白，切换前请先打开配置页确认）
UI_MODE = "panels"

_TABS = [
    ("tab-basic", "基础"),
    ("tab-search", "搜索"),
    ("tab-netdisk", "网盘"),
    ("tab-strm", "STRM"),
]


def _text(model: str, label: str, hint: str = "", placeholder: str = "", password: bool = False) -> dict:
    props = {
        "model": model,
        "label": label,
        "placeholder": placeholder,
        "persistent-hint": True,
    }
    if hint:
        props["hint"] = hint
    if password:
        props["type"] = "password"
        props["autocomplete"] = "new-password"
    return {"component": "VTextField", "props": props}


def _switch(model: str, label: str, hint: str = "") -> dict:
    props = {"model": model, "label": label}
    if hint:
        props["hint"] = hint
        props["persistent-hint"] = True
    return {"component": "VSwitch", "props": props}


def _textarea(model: str, label: str, hint: str = "") -> dict:
    props = {"model": model, "label": label, "rows": 4, "persistent-hint": True}
    if hint:
        props["hint"] = hint
    return {"component": "VTextarea", "props": props}


def _mapping_card(index: int) -> dict:
    """一组路径映射：本地目录 ↔ 115 目录。"""
    return {
        "component": "VCard",
        "props": {"variant": "tonal", "class": "mb-2"},
        "content": [
            {"component": "VCardText", "props": {"class": "py-2"}, "content": [
                {"component": "VRow", "props": {"align": "center"}, "content": [
                    {"component": "VCol", "props": {"cols": 12, "sm": 5}, "content": [
                        _text(f"mapping_{index}_local", "本地目录", placeholder="/library/美剧"),
                    ]},
                    {"component": "VCol", "props": {"cols": 12, "sm": 2, "class": "text-center"}, "content": [
                        {"component": "span", "props": {"class": "text-h6 text-medium-emphasis"}, "text": "↔"},
                    ]},
                    {"component": "VCol", "props": {"cols": 12, "sm": 5}, "content": [
                        _text(f"mapping_{index}_cloud", "115 目录", placeholder="/电影/美剧"),
                    ]},
                ]},
            ]},
        ],
    }


def _row(*items: dict) -> dict:
    return {"component": "VRow", "content": [{"component": "VCol", "props": {"cols": 12}, "content": [i]} for i in items]}


def _tab_basic(config: Dict[str, Any]) -> List[dict]:
    return [
        _row(
            _switch("enabled", "启用插件", "关闭时不会执行任何同步"),
            _switch("notify", "同步后通知"),
            _switch("dry_run", "试运行", "只计算不转存，用于验证匹配规则"),
        ),
        _row(_text("cron", "同步周期（Cron）", "事件触发为主，这里是兜底周期，例：0 */2 * * *")),
    ]


def _tab_search(config: Dict[str, Any]) -> List[dict]:
    return [
        _row(
            _text("pansou_url", "网盘搜索地址 *", "例：http://your-host:port", "http://your-host:port"),
            _text("pansou_result_limit", "单次结果上限"),
            _text("pansou_timeout", "超时（秒）"),
        ),
        _row(_textarea("pansou_channels", "搜索频道白名单", "每行一个频道名，留空表示不限制")),
        _row(_text("quality_prefer", "画质偏好", "逗号分隔，例：4K,1080P")),
        _row(_switch("strict_quality", "画质不降级", "已有 4K 时不再用 1080P 补集，避免同一部剧画质混杂")),
    ]


def _tab_netdisk(config: Dict[str, Any]) -> List[dict]:
    return [
        _row(_text("p115_cookie", "115 Cookie *", "在浏览器登录 115 后从开发者工具获取", password=True)),
        _row(
            _text("transfer_root", "转存根目录", "115 内路径，例：/电影"),
            _text("max_transfer_per_run", "单轮转存上限", "防止触发风控，建议不超过 5"),
        ),
        _row(_switch("enable_offline", "无分享时尝试离线下载", "需要 115 会员；非会员会自动跳过")),
    ]


def _tab_strm(config: Dict[str, Any]) -> List[dict]:
    return [
        _row(
            _text("strm_local_root", "STRM 根目录", "目录映射写相对路径时以此为根；写绝对路径则以映射为准"),
            _text("moviepilot_address", "MoviePilot 地址 *", "例：http://your-host:port", "http://your-host:port"),
        ),
        {
            "component": "VRow",
            "props": {"class": "mb-1"},
            "content": [
                {"component": "VCol", "props": {"cols": 12}, "content": [
                    {"component": "div", "props": {"class": "text-subtitle-2 mb-1"},
                     "text": "路径映射（本地目录 ↔ 115 目录）"},
                    {"component": "div", "props": {"class": "text-caption text-medium-emphasis"},
                     "text": "填几组用几组，留空即忽略。例：本地 /library/美剧 ↔ 网盘 /电影/美剧"},
                ]},
            ],
        },
        *[_mapping_card(i) for i in range(1, 5)],
        _row(_text("mediaserver_name", "媒体服务器名称", "留空则跳过刷新")),
    ]


def build_form(config: Dict[str, Any] | None = None) -> List[dict]:
    """构建配置表单：默认 Tab 分页，失败可切折叠面板（内容同源）。"""
    config = config or DEFAULT_CONFIG
    panels = [
        ("⚙️ 基础", _tab_basic(config)),
        ("🔍 搜索", _tab_search(config)),
        ("☁️ 网盘", _tab_netdisk(config)),
        ("📄 STRM", _tab_strm(config)),
    ]

    if UI_MODE == "tabs":
        tabs = {
            "component": "VTabs",
            "props": {"model": "activeTab", "grow": True},
            "content": [
                {"component": "VTab", "props": {"value": key}, "text": label}
                for key, label in _TABS
            ],
        }
        window = {
            "component": "VWindow",
            "props": {"model": "activeTab"},
            "content": [
                {"component": "VWindowItem", "props": {"value": key}, "content": content}
                for (key, _label), (_title, content) in zip(_TABS, panels)
            ],
        }
        return [tabs, window]

    return [
        {
            "component": "VExpansionPanels",
            "props": {"multiple": False, "variant": "accordion"},
            "content": [
                {
                    "component": "VExpansionPanel",
                    "content": [
                        {"component": "VExpansionPanelTitle", "text": title},
                        {"component": "VExpansionPanelText", "content": content},
                    ],
                }
                for title, content in panels
            ],
        }
    ]


def build_mappings(config: Dict[str, Any] | None = None) -> str:
    """把卡片式映射合成为 ``本地#115`` 多行文本；新字段全空时回退旧配置。"""
    config = config or {}
    lines = []
    for index in range(1, 5):
        local = str(config.get(f"mapping_{index}_local") or "").strip()
        cloud = str(config.get(f"mapping_{index}_cloud") or "").strip()
        if local and cloud:
            lines.append(f"{local}#{cloud}")
    if lines:
        return "\n".join(lines)
    return str(config.get("path_mappings") or "").strip()
