# p115flow

MoviePilot V3 插件：**订阅缺集 → 网盘搜索 → 云端转存/离线 → 生成 STRM → 刷新媒体库**，
并可选提供 115 网盘存储驱动。

全程云端操作，不下载到本地；不修改宿主订阅数据；不 monkeypatch 宿主。

## 安装

在 MoviePilot 的「插件市场」中添加本仓库地址：

```
https://github.com/xdzhang-ai/p115flow
```

或把 `plugins.v3/p115flow` 放到 MoviePilot 的 `/config/plugins/p115flow`。

## 配置

所有外部依赖都在插件配置页填写，**代码内不含任何地址与密钥**。

| 分组 | 配置项 | 说明 |
| --- | --- | --- |
| 基础 | `enabled` / `notify` / `cron` / `dry_run` | 开关、通知、同步周期、试运行 |
| 搜索 | `pansou_url` | 网盘搜索服务地址，例：`http://your-host:port` |
| 搜索 | `pansou_channels` | 频道白名单（只填名称） |
| 搜索 | `pansou_result_limit` / `pansou_timeout` / `quality_prefer` | 搜索参数与画质偏好 |
| 网盘 | `p115_cookie` | 115 登录凭证，用户自填 |
| 网盘 | `transfer_root` / `enable_offline` / `max_transfer_per_run` | 转存落点、是否启用离线、单轮上限 |
| STRM | `strm_local_root` | STRM 写入根目录（MoviePilot 容器内路径） |
| STRM | `path_mappings` | 每行 `本地目录#115目录` |
| STRM | `moviepilot_address` | 用于拼接 STRM 内容，例：`http://your-host:port` |
| STRM | `mediaserver_name` | 需要刷新的媒体服务器名称 |
| 存储 | `enable_storage` / `storage_display_name` / `storage_readonly` | 115 存储驱动开关与显示名 |

## 工作方式

1. 监听 MoviePilot 原生订阅事件（新增 / 修改 / 完成），事件驱动 + 定时兜底
2. 读取订阅（只读），结合季集信息与网盘已有文件计算缺失集
3. 调用网盘搜索服务，仅取 115 分享链接，按季集与画质择优
4. 云端转存到指定目录（无分享时可走离线，需会员）
5. 为每个文件生成 `.strm`，内容指向本插件的 302 端点
6. 通知媒体服务器刷新，播放器取流时 302 跳转到网盘直链

## 依赖说明

`requirements.txt` 固定 `p115client==0.0.9.6.5.1`。
该版本依赖 `concurrenttools` 的旧函数名，而新版 concurrenttools 已改名，
因此插件启动时通过 `compat115.py` 自动补齐别名（见该文件注释）。

## 许可

GPL-3.0，详见 `LICENSE`。
