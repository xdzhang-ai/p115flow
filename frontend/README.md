# p115flow 前端

插件配置页的 Vue 远程组件（Module Federation），基于 MoviePilot 官方示例
`MoviePilot-Frontend/examples/plugin-component` 改造。

- 开发预览：`pnpm install && pnpm dev`
- 构建产物：`pnpm build`，输出 `dist/`，把内容复制到 `plugins.v3/p115flow/dist/`
- 插件侧通过 `get_render_mode() -> ("vue", "dist/assets")` 加载
- 组件约定：props `initialConfig` / `api`，emit `save` / `close`
