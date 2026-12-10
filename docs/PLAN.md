# p115flow 实施计划（已批准 v3）

## 硬约束

1. **代码零硬编码**：无 IP、端口、域名、URL、Key、Cookie、账号密码；默认值一律空串；缺配置安全降级
2. **合并 115 存储驱动**（可开关，默认关）
3. **接入原生订阅流程**：`EventType.SubscribeAdded/Modified/Complete` 事件驱动，cron 兜底
4. **多合一配置必须分组/分页呈现**

## 已核实事实

- MoviePilot V3.3.2；插件基类 `app.plugins._PluginBase`；渲染模式默认 `("vuetify", None)` → 配置页用 Python 声明，无需 Vue 构建
- `get_form() -> (List[dict], Dict)`；`get_api() -> [{path, endpoint, methods, auth}]`；`get_service() -> [{id, name, trigger, func, kwargs}]`
- 订阅只读：`app.db.oper.subscribe.SubscribeOper`，字段含 `name/year/type/media_source/media_id/season/state/total_episode/start_episode/lack_episode/save_path`
- 订阅事件数据类：`SubscribeAddedEventData`（含 `subscribe_id`）/`SubscribeModifiedEventData`/`SubscribeCompleteEventData`
- 存储驱动：`StorageHelper().get_storagies()/add_storage(...)` + `@eventmanager.register(ChainEventType.StorageOperSelection)`
- 媒体库刷新：`MediaServerHelper().get_services(name_filters=[...])` → `instance.refresh_library_by_items([RefreshMediaItem(...)])`
- TMDB 季集：`TmdbApi().season_obj.details(tv_id, season)`
- 115 客户端：`p115client` 0.0.9.6.5.1 与 concurrenttools 0.1.8 不兼容（`threadpool_map` 改名），必须用 `compat115.py` 垫片
- 网盘搜索接口：`POST {base}/api/search`，body `{"kw","refresh":false,"res":"results","src":"all","channels":[...]}`，响应含非法 UTF-8，需容错解码
- 配置页分页：前端主包含 `VTabs`/`VWindow`/`VExpansionPanels`；`VExpansionPanels` 在配置表单有先例，`VTabs` 无先例 → **先做 15 分钟 spike，不通则降级折叠面板**

## 仓库结构

```
p115flow/
├── package.v3.json
├── requirements.txt
├── plugins.v3/p115flow/
│   ├── __init__.py      # 插件主类
│   ├── config.py        # 配置与默认值
│   ├── compat115.py     # 依赖垫片（最先导入）
│   ├── client115.py     # 115 业务客户端
│   ├── storage115.py    # 115 存储驱动
│   ├── pansou.py        # 搜索客户端
│   ├── matcher.py       # 候选择优
│   ├── planner.py       # 缺集计算
│   ├── strm.py          # STRM 写入
│   ├── redirect.py      # 302 端点
│   ├── refresh.py       # 媒体库刷新
│   ├── store.py         # 插件 SQLite
│   └── service.py       # 流程编排
└── docs/PLAN.md
```

## 里程碑

| 阶段 | 内容 | 验收 |
| --- | --- | --- |
| P0 | 骨架、清单、`compat115`、README | 容器内垫片 + `import p115client` 成功 |
| P1 | `client115` + `pansou` | 用用户填的凭证列目录、搜到 115 候选 |
| P2 | `planner` + `matcher` | dry-run 输出缺集与候选 |
| P3 | `service` + `strm` + `store` | 真实转存 → 115 有文件 → 本地 `.strm`；幂等 |
| P4 | `redirect` + `refresh` + 表单 + API + 订阅事件 | 新增订阅触发；302 通过；Jellyfin 可见 |
| P4.5 | 配置页分页 spike | 定 `UI_MODE`，配置页分组 |
| P5 | `storage115` | MP 存储页出现并可被整理选中 |
| P6 | 打包回归 | 十条验收全过 + 密钥自检 |

## 安全自检

```bash
grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}|https?://[0-9]|api[_-]?key|token' --include=*.py --include=*.json .
```

预期仅命中占位符与键名。
