# 私有企业调研档案 API

本服务与公开 GitHub Pages 前端分离。企业档案只保存在 Cloudflare D1，不进入公开网站构建产物、Git 仓库或静态 JSON 文件。

## 安全设计

- GitHub OAuth 登录；同时校验账号名 `ly5681672-max` 和已核验的不可变 GitHub 数字 ID `240878860`。
- OAuth state 存储在 D1，10 分钟过期，并使用 Secure、HttpOnly、SameSite=Lax Cookie 绑定发起登录的浏览器；回调生成一次性授权码，2 分钟内兑换。
- API 使用短期 bearer session；数据库仅保存 session token 的 SHA-256 摘要，明文令牌只返回给已通过 OAuth 的浏览器会话。
- 档案按 GitHub 数字用户 ID 隔离；所有读写均带 user_id 条件。
- CORS 仅允许指定 GitHub Pages 源；服务端仍独立校验身份，CORS 不是访问控制边界。
- 原文证据要求引文、HTTPS 来源和抓取日期；招聘状态强制写为“待核实”。

## 部署前配置

1. 在 Cloudflare 创建 D1 数据库，名称使用 `career-private-research`。
2. 将 D1 数据库 ID 写入 `wrangler.toml` 的 `database_id`。
3. 确定 Worker 的 workers.dev 地址，并更新 `WORKER_ORIGIN`。
4. 创建 GitHub OAuth App：
   - Homepage URL: `https://ly5681672-max.github.io`
   - Authorization callback URL: `https://<实际 Worker 域名>/auth/callback`
   - 仅申请读取公开用户资料，不申请仓库访问权限。
5. 在 Worker secrets 中设置：
   - `GITHUB_CLIENT_ID`
   - `GITHUB_CLIENT_SECRET`
6. 在 GitHub Actions 仓库 Secrets 中设置：
   - `CLOUDFLARE_API_TOKEN`（仅限目标账号部署 Worker / D1 所需权限）
   - `CLOUDFLARE_ACCOUNT_ID`
   - `GH_OAUTH_CLIENT_ID`
   - `GH_OAUTH_CLIENT_SECRET`
7. 先运行 D1 migrations，再部署 Worker。不要把任何 secret 写入仓库。

## 当前边界

运行 `node --test private-api/test.mjs` 可使用模拟 GitHub 身份服务和 SQLite 验证访问控制及档案 CRUD。部署工作流另外检查实际 Worker 健康、D1 表及未授权访问；真实 GitHub 登录与独立设备读取仍需线上验证。
