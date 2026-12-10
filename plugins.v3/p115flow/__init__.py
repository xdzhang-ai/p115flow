"""115 订阅直连插件入口。

设计约束（见 docs/PLAN.md）：
- 不 monkeypatch 宿主：只读订阅数据，不改订阅表、不替换调度器任务
- 通过 ``EventType.SubscribeAdded/Modified/Complete`` 接入 MoviePilot 原生订阅流程
- cron 仅作为兜底
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from . import compat115  # noqa: F401  必须在任何 p115client 导入之前

compat115.ensure()

from app.plugins import _PluginBase  # noqa: E402
from app.sdk.logging import logger  # noqa: E402
from app.sdk.events import eventmanager  # noqa: E402
from app.schemas.types import EventType  # noqa: E402

from .config import DEFAULT_CONFIG, merge_config, missing_required  # noqa: E402


class P115Flow(_PluginBase):
    """115 订阅直连。"""

    plugin_name = "115 订阅直连"
    plugin_desc = (
        "订阅缺集 → 网盘搜索 → 云端转存/离线 → 生成 STRM → 刷新媒体库；"
        "附带 115 存储驱动（可开关）"
    )
    plugin_icon = ""
    plugin_version = "1.0.0"
    plugin_author = "xdzhang-ai"
    author_url = "https://github.com/xdzhang-ai"
    plugin_config_prefix = "p115flow_"
    plugin_order = 20
    auth_level = 1

    def __init__(self) -> None:
        super().__init__()
        self._config: Dict[str, Any] = dict(DEFAULT_CONFIG)
        self._enabled = False

    # ---------- 生命周期 ----------

    def init_plugin(self, config: Optional[Dict[str, Any]] = None) -> None:
        """生效配置。必填项缺失时保持「未启用」并给出提示，绝不抛异常。"""
        self._config = merge_config(config)
        self._enabled = bool(self._config.get("enabled"))

        patched = compat115.patched_names()
        if patched:
            logger.info(f"{self.plugin_name} 已补齐依赖兼容别名：{', '.join(patched)}")

        lacking = missing_required(self._config)
        if lacking:
            self._enabled = False
            logger.warning(
                f"{self.plugin_name} 缺少必填配置（{('、'.join(lacking))}），同步不会启动"
            )
            return

        if not self._enabled:
            logger.info(f"{self.plugin_name} 已配置但未启用")
            return

        logger.info(f"{self.plugin_name} 已启用，同步周期：{self._config.get('cron')}")

    def get_state(self) -> bool:
        return self._enabled

    def stop_service(self) -> None:
        """停止插件服务（当前无外部调度器，保留钩子）。"""
        return None

    # ---------- 界面 ----------

    def get_form(self) -> Tuple[List[dict], Dict[str, Any]]:
        """配置页。P4 里程碑填充分页表单，当前返回默认值占位。"""
        return [], dict(DEFAULT_CONFIG)

    def get_page(self) -> Optional[List[dict]]:
        """详情页。P4 里程碑填充同步历史表格。"""
        return None

    # ---------- 接口 ----------

    def get_api(self) -> List[Dict[str, Any]]:
        """插件 API（P4 里程碑实现 /sync、/status、/history）。"""
        return []

    def get_service(self) -> Optional[List[Dict[str, Any]]]:
        """定时兜底服务（P4 里程碑实现）。"""
        return None

    # ---------- 原生订阅事件接入 ----------

    @eventmanager.register(EventType.SubscribeAdded)
    def on_subscribe_added(self, event: Any) -> None:
        """订阅新增：入队并触发一次同步（P3 里程碑实现）。"""
        logger.info(f"{self.plugin_name} 收到 SubscribeAdded 事件")

    @eventmanager.register(EventType.SubscribeModified)
    def on_subscribe_modified(self, event: Any) -> None:
        """订阅修改：入队并触发一次同步（P3 里程碑实现）。"""
        logger.info(f"{self.plugin_name} 收到 SubscribeModified 事件")

    @eventmanager.register(EventType.SubscribeComplete)
    def on_subscribe_complete(self, event: Any) -> None:
        """订阅完成：停止追更（P3 里程碑实现）。"""
        logger.info(f"{self.plugin_name} 收到 SubscribeComplete 事件")
