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


---

## 实施状态（2026-12-11）

| 里程碑 | 内容 | 状态 |
| --- | --- | --- |
| P0 | 骨架、清单、依赖垫片 | ✅ 容器内验证 |
| P1 | 115 客户端、搜索客户端 | ✅ 真实账号验证 |
| P2 | 缺集、择优、STRM、存储 | ✅ 规则与写入验证 |
| P3 | 转存编排 | ✅ 真实转存 0.98GB 单集并清场 |
| P4 | 302、表单、接口、订阅事件 | ✅ 装上实例验证 |
| P5 | 115 存储驱动 | ✅ 列举/存在/取项/只读拒写验证 |
| P6 | 回归 | ✅ status / dry-run / 302 / 事件 / 表单 |

### 实测记录

- 缺集：镀金时代 S4（TMDB 81723）已播 6 集 → 缺 1–6
- 择优：4K 整季 169 分 > 1080p「更新至 5 集」146 分；季号不符资源被拒
- 转存：分享内单集 0.98GB → `/电影/美剧/_p115flow_test`，pickcode 换取 115cdn 直链
- 302：`/api/v1/plugin/P115Flow/redirect_url` 返回 302；非法 pickcode 返回 400
- 事件：新建订阅后日志出现 `收到 SubscribeAdded：subscribe_id=2` 并触发单订阅同步
- 表单：`render_mode=vuetify`，`conf = [VExpansionPanels]`

### 踩坑记录

1. `p115client` 需要 `compat115` 垫片（`threadpool_map`/`taskgroup_map` 已改名）
2. `fs_files` 不解析路径，必须自建 `path → cid` 缓存
3. `fs.walk()` 返回 `(root, dirs, files)` 且元素是 `AttrDict`
4. 订阅事件载荷是 **dict**，不能用 `getattr`
5. `FileItem.path` 必须是 `str`，不能用 `Path`
6. 同版本号重装会被跳过，改代码后必须升版本


### 后续变更（1.4.0）

- 移除插件内置的 115 存储驱动：MoviePilot 的浏览/整理不认插件存储对象，保留只会污染存储页
- 115 文件误判目录的 bug 已修复（cid/fid 同时存在，改以 fid 判空）
- STRM 落盘改为媒体服务器规范路径，并接入刷新
