"""115 订阅直连插件入口。

约束（见 docs/PLAN.md）：
- 不 monkeypatch 宿主：只读订阅数据，不改订阅表、不替换调度器任务
- 通过订阅事件接入 MoviePilot 原生订阅流程，cron 仅作兜底
- 所有外部依赖（地址、凭证）来自配置，代码内不写死
"""

from __future__ import annotations

import threading
from typing import Any, Dict, List, Optional, Tuple

def _read_plugin_version() -> str:
    """版本以 package.json 为单一来源，避免类属性和清单不一致。"""
    try:
        import json
        from pathlib import Path

        data = json.loads((Path(__file__).parent / "package.json").read_text(encoding="utf-8"))
        return str(data.get("version") or "1.1.0")
    except Exception:  # noqa: BLE001
        return "1.1.0"


from . import compat115  # noqa: F401  必须在任何 p115client 导入之前

compat115.ensure()

from fastapi import Body, Query, Request  # noqa: E402
from starlette.responses import JSONResponse, Response  # noqa: E402

from app.plugins import _PluginBase  # noqa: E402
from app.sdk.logging import logger  # noqa: E402
from app.sdk.events import eventmanager  # noqa: E402
from app.schemas.types import ChainEventType, EventType  # noqa: E402

from .client115 import P115, P115AuthError, P115Error  # noqa: E402
from .config import DEFAULT_CONFIG, build_form, merge_config, missing_required  # noqa: E402
from .redirect import build_redirect_response  # noqa: E402
from .service import SyncService  # noqa: E402
from .storage115 import Storage115  # noqa: E402
from .store import Store  # noqa: E402


class P115Flow(_PluginBase):
    """115 订阅直连。"""

    plugin_name = "115 订阅直连"
    plugin_desc = (
        "订阅缺集 → 网盘搜索 → 云端转存/离线 → 生成 STRM → 刷新媒体库；"
        "附带 115 存储驱动（可开关）"
    )
    plugin_icon = ""
    plugin_version = _read_plugin_version()
    plugin_author = "xdzhang-ai"
    author_url = "https://github.com/xdzhang-ai"
    plugin_config_prefix = "p115flow_"
    plugin_order = 20
    auth_level = 1

    def __init__(self) -> None:
        super().__init__()
        self._config: Dict[str, Any] = dict(DEFAULT_CONFIG)
        self._enabled = False
        self._store: Optional[Store] = None
        self._service: Optional[SyncService] = None
        self._storage_oper: Optional[Storage115] = None
        self._lock = threading.Lock()

    # ---------- 生命周期 ----------

    def init_plugin(self, config: Optional[Dict[str, Any]] = None) -> None:
        self._config = merge_config(config)
        self._enabled = bool(self._config.get("enabled"))

        patched = compat115.patched_names()
        if patched:
            logger.info(f"{self.plugin_name} 已补齐依赖兼容别名：{', '.join(patched)}")

        lacking = missing_required(self._config)
        if lacking:
            self._enabled = False
            logger.warning(
                f"{self.plugin_name} 缺少必填配置（{'、'.join(lacking)}），同步不会启动"
            )
            return

        try:
            self._store = Store(self.get_data_path() / "p115flow.db")
        except Exception as exc:  # noqa: BLE001
            logger.error(f"{self.plugin_name} 初始化本地存储失败：{exc}")
            self._store = None

        self._service = SyncService(self._config, logger, self._store)

        if self._config.get("enable_storage") and self._config.get("p115_cookie"):
            self._register_storage()

        if self._enabled:
            logger.info(
                f"{self.plugin_name} 已启用，兜底周期：{self._config.get('cron')}；"
                f"转存根目录：{self._config.get('transfer_root')}"
            )
        else:
            logger.info(f"{self.plugin_name} 已配置但未启用")

    #: 存储类型标识。必须是稳定英文串：中文会被宿主判定为“不支持的存储类型”
    STORAGE_TYPE = "p115flow"

    def _register_storage(self) -> None:
        """注册 115 存储驱动。

        宿主 ``add_storage`` 每次都会追加一条新记录，因此这里先查重，
        避免每次重载插件都在存储页堆出一条“未配置”的空条目。
        """
        name = str(self._config.get("storage_display_name") or "115网盘").strip()
        try:
            from app.sdk.services import StorageHelper

            self._storage_oper = Storage115(
                P115(str(self._config.get("p115_cookie") or "")),
                name,
                logger,
                readonly=bool(self._config.get("storage_readonly")),
            )
            existing = [
                item for item in (StorageHelper.get_storagies() or [])
                if str(getattr(item, "type", "")) == self.STORAGE_TYPE
            ]
            if existing:
                logger.info(f"{self.plugin_name} 存储驱动已存在，跳过重复注册：{name}")
                return
            StorageHelper().add_storage(storage=self.STORAGE_TYPE, name=name, conf={})
            logger.info(f"{self.plugin_name} 已注册存储驱动：{name}（类型 {self.STORAGE_TYPE}）")
        except Exception as exc:  # noqa: BLE001
            self._storage_oper = None
            logger.warning(f"{self.plugin_name} 注册存储驱动失败：{exc}")

    @eventmanager.register(ChainEventType.StorageOperSelection)
    def on_storage_select(self, event: Any) -> None:
        """宿主选中本存储时返回操作对象。"""
        if not self._storage_oper:
            return
        data = getattr(event, "event_data", None)
        storage = data.get("storage") if isinstance(data, dict) else getattr(data, "storage", None)
        expected = str(self._config.get("storage_display_name") or "115网盘(订阅直连)").strip()
        if storage != expected:
            return
        if isinstance(data, dict):
            data["storage_oper"] = self._storage_oper
        else:
            data.storage_oper = self._storage_oper

    def get_state(self) -> bool:
        return self._enabled

    def stop_service(self) -> None:
        self._service = None
        return None

    # ---------- 界面 ----------

    def get_form(self) -> Tuple[List[dict], Dict[str, Any]]:
        return build_form(dict(DEFAULT_CONFIG)), dict(DEFAULT_CONFIG)

    def get_page(self) -> Optional[List[dict]]:
        if self._store is None:
            return None
        rows = self._store.history(limit=30)
        summary = self._store.summary()
        return [
            {
                "component": "VRow",
                "props": {"class": "mb-2"},
                "content": [
                    {
                        "component": "VCol",
                        "props": {"cols": 6, "md": 3},
                        "content": [{"component": "VCard", "props": {"variant": "tonal", "color": "primary"},
                                     "content": [{"component": "VCardText",
                                                  "content": [{"component": "div", "text": f"总记录 {summary['total']}"}]}]}],
                    },
                    {
                        "component": "VCol",
                        "props": {"cols": 6, "md": 3},
                        "content": [{"component": "VCard", "props": {"variant": "tonal", "color": "success"},
                                     "content": [{"component": "VCardText",
                                                  "content": [{"component": "div", "text": f"成功 {summary['success']}"}]}]}],
                    },
                ],
            },
            {
                "component": "VTable",
                "props": {"density": "compact"},
                "content": [
                    {"component": "thead", "content": [{"component": "tr", "content": [
                        {"component": "th", "text": h} for h in ("时间", "订阅", "季", "动作", "状态", "说明")
                    ]}]},
                    {"component": "tbody", "content": [
                        {"component": "tr", "content": [
                            {"component": "td", "text": str(row.get("ts", ""))},
                            {"component": "td", "text": str(row.get("title") or "")},
                            {"component": "td", "text": str(row.get("season") or "")},
                            {"component": "td", "text": str(row.get("action") or "")},
                            {"component": "td", "text": str(row.get("status") or "")},
                            {"component": "td", "text": str(row.get("message") or "")[:60]},
                        ]} for row in rows
                    ]},
                ],
            },
        ]

    # ---------- 接口 ----------

    def get_api(self) -> List[Dict[str, Any]]:
        return [
            {
                "path": "/sync",
                "endpoint": self.api_sync,
                "methods": ["POST"],
                "summary": "执行一轮同步",
            },
            {
                "path": "/status",
                "endpoint": self.api_status,
                "methods": ["GET"],
                "summary": "查看插件状态",
            },
            {
                "path": "/history",
                "endpoint": self.api_history,
                "methods": ["GET"],
                "summary": "查看同步历史",
            },
            {
                "path": "/refresh",
                "endpoint": self.api_refresh,
                "methods": ["POST"],
                "summary": "刷新指定目录到媒体服务器",
            },
            {
                "path": "/redirect_url",
                "endpoint": self.api_redirect,
                "methods": ["GET", "HEAD"],
                "allow_anonymous": True,
                "summary": "STRM 播放跳转（302）",
            },
        ]

    def api_sync(self, payload: Optional[Dict[str, Any]] = Body(default=None)) -> Dict[str, Any]:
        if not self._enabled:
            return {"success": False, "message": "插件未启用或配置不完整"}
        if self._service is None:
            return {"success": False, "message": "同步服务未初始化"}
        dry_run = bool((payload or {}).get("dry_run", self._config.get("dry_run")))
        report = self._service.run(dry_run=dry_run)
        return {"success": True, "message": "完成", "data": report.as_dict()}

    def api_status(self) -> Dict[str, Any]:
        return {
            "success": True,
            "data": {
                "enabled": self._enabled,
                "cron": self._config.get("cron"),
                "transfer_root": self._config.get("transfer_root"),
                "strm_local_root": self._config.get("strm_local_root"),
                "mediaserver_name": self._config.get("mediaserver_name"),
                "store": self._store.summary() if self._store else {},
            },
        }

    def api_refresh(self, payload: Optional[Dict[str, Any]] = Body(default=None)) -> Dict[str, Any]:
        """手动触发媒体库刷新（给 STRM 落盘后补刮削用）。"""
        paths = list((payload or {}).get("paths") or [])
        if not paths:
            return {"success": False, "message": "缺少 paths"}
        names = self._config.get("mediaserver_name") or ""
        if isinstance(names, str):
            names = [n.strip() for n in names.split(",") if n.strip()]
        if not names:
            return {"success": False, "message": "未配置媒体服务器名称"}
        try:
            from .refresh import refresh_media_servers

            count = refresh_media_servers(paths, list(names), logger)
        except Exception as exc:  # noqa: BLE001
            return {"success": False, "message": f"刷新失败: {str(exc)[:160]}"}
        return {"success": True, "data": {"refreshed_servers": count, "paths": paths}}

    def api_history(self) -> Dict[str, Any]:
        return {"success": True, "data": self._store.history(50) if self._store else []}

    def api_redirect(
        self,
        request: Request,
        pickcode: str = Query(default="", description="115 pickcode"),
        file_name: str = Query(default="", description="文件名（用于响应头）"),
    ) -> Response:
        cookie = str(self._config.get("p115_cookie") or "")
        try:
            api = P115(cookie)
        except P115AuthError:
            return JSONResponse({"error": "115 Cookie 未配置或不可用"}, status_code=503)
        except P115Error as exc:
            return JSONResponse({"error": f"115 客户端初始化失败: {str(exc)[:120]}"}, status_code=500)
        user_agent = request.headers.get("User-Agent") or ""
        return build_redirect_response(api, pickcode, file_name, user_agent=user_agent)

    # ---------- 定时服务 ----------

    def get_service(self) -> Optional[List[Dict[str, Any]]]:
        if not self._enabled:
            return None
        cron = str(self._config.get("cron") or "0 */2 * * *").strip()
        try:
            from apscheduler.triggers.cron import CronTrigger

            trigger = CronTrigger.from_crontab(cron)
        except Exception as exc:  # noqa: BLE001
            logger.error(f"{self.plugin_name} Cron 表达式无效（{cron}）：{exc}，定时同步不启用")
            return None
        return [
            {
                "id": "p115flow_sync",
                "name": "115 订阅直连同步",
                "trigger": trigger,
                "func": self.run_sync_service,
                "kwargs": {},
            }
        ]

    def run_sync_service(self) -> None:
        if not self._enabled or self._service is None:
            return
        try:
            report = self._service.run()
            logger.info(f"{self.plugin_name} 定时同步完成：{report.as_dict().get('transferred')} 个文件")
        except Exception as exc:  # noqa: BLE001
            logger.error(f"{self.plugin_name} 定时同步异常：{exc}")

    # ---------- 原生订阅事件 ----------

    @eventmanager.register(EventType.SubscribeAdded)
    def on_subscribe_added(self, event: Any) -> None:
        self._dispatch_event("SubscribeAdded", event)

    @eventmanager.register(EventType.SubscribeModified)
    def on_subscribe_modified(self, event: Any) -> None:
        self._dispatch_event("SubscribeModified", event)

    @eventmanager.register(EventType.SubscribeComplete)
    def on_subscribe_complete(self, event: Any) -> None:
        self._dispatch_event("SubscribeComplete", event)

    @staticmethod
    def _event_value(data: Any, key: str) -> Any:
        """事件载荷可能是 dict，也可能是带字段的对象，这里统一取值。"""
        if data is None:
            return None
        if isinstance(data, dict):
            return data.get(key)
        return getattr(data, key, None)

    def _dispatch_event(self, name: str, event: Any) -> None:
        data = getattr(event, "event_data", None)
        subscribe_id = self._event_value(data, "subscribe_id")
        logger.info(f"{self.plugin_name} 收到 {name}：subscribe_id={subscribe_id}")
        if not self._enabled or subscribe_id is None:
            return
        if name == "SubscribeComplete":
            if self._store:
                self._store.add_history(
                    title=f"订阅 {subscribe_id}", action="complete", status="info",
                    message="订阅完成，停止追更", subscribe_id=int(subscribe_id),
                )
            return
        threading.Thread(
            target=self._sync_one, args=(int(subscribe_id),), daemon=True, name="p115flow-event"
        ).start()

    def _sync_one(self, subscribe_id: int) -> None:
        """事件触发的单订阅同步（线程内执行，异常不外抛）。"""
        if self._service is None:
            return
        try:
            from app.db.oper.subscribe import SubscribeOper  # 延迟导入

            sub = SubscribeOper().get(subscribe_id)
            if sub is None:
                logger.warning(f"{self.plugin_name} 未找到订阅 {subscribe_id}")
                return
            with self._lock:
                result = self._service.sync_subscription(sub, dry_run=bool(self._config.get("dry_run")))
            logger.info(f"{self.plugin_name} 事件同步结果：{result.get('status')} {result.get('title', '')}")
            if self._store:
                self._store.add_history(
                    title=str(result.get("title") or ""), action="event_sync",
                    status=str(result.get("status")), message=str(result.get("reason") or ""),
                    subscribe_id=subscribe_id, season=getattr(sub, "season", None),
                )
        except Exception as exc:  # noqa: BLE001
            logger.error(f"{self.plugin_name} 事件同步异常（订阅 {subscribe_id}）：{exc}")

