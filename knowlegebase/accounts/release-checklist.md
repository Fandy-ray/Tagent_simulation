# TAgent 完整版 OpenNotebook 账号模式上线核对

核对 TAgent 主线和独立的完整版 OpenNotebook 是否配套部署。原始验收基线为 TAgent `feat/auth-full-notebook-20261116` 与 OpenNotebook `feat/tagent-account-isolation-20261109`。完整版的服务、迁移和 worker 按独立仓库的部署要求准备。 [账号与课程](README.md) · [账号环境模板](../../backend/.env.auth.example) · [后续 HTTP 部署记录](../deployment/http-account-record.md)

## 启用前

1. 为 TAgent 前端和完整版 OpenNotebook 前端提供同一主机名的可信 HTTPS 入口；可使用受信任的 IP 证书。浏览器必须能验证证书。TAgent 后端、OpenNotebook API、worker 与 SurrealDB 只允许内网或本机访问，不向公网开放。
2. 记录正在运行的版本、进程、端口与数据目录；备份并试恢复 TAgent 学习记录库、身份库、OpenNotebook SurrealDB、上传文件、播客文件和 SQLite 聊天检查点。保留旧版本的回滚路径。
3. 配置两个仓库的 `.env.auth.example` 所列变量。TAgent 后端使用 `backend/.env.runtime`。TAgent 与 OpenNotebook 的生命周期密钥须一致，OpenNotebook API 和 worker 的数据库签名密钥须一致。`TAGENT_MAIL_MODE=disabled` 时，邮箱作为唯一登录标识，忘记密码由管理员核验后在服务器终端重置。 [TAgent 账号环境模板](../../backend/.env.auth.example)
4. 在运行中的 SurrealDB 创建 TAgent 专用 namespace、database 和仅有该数据库权限的运行账号。把 `TAGENT_DB_URL`、`TAGENT_DB_NAMESPACE`、`TAGENT_DB_DATABASE`、`TAGENT_DB_ADMIN_USER` 和 `TAGENT_DB_ADMIN_PASSWORD` 放进服务器上的独立初始化配置文件，例如 `~/.config/tagent/auth-db-init.env`。其中 `TAGENT_DB_ADMIN_USER` 和 `TAGENT_DB_ADMIN_PASSWORD` 使用 SurrealDB 实例级管理员的凭据。`backend/.env.runtime` 使用同一身份库地址和范围，并配置库级运行账号的 `TAGENT_DB_USER`、`TAGENT_DB_PASSWORD`。两个配置文件都应当仅供运行命令的账号读取。

   以下为 Linux 命令示例，从项目根目录执行。请使用尚未加载其他环境的 `TAGENT_DB_*` 变量的终端，避免已有环境变量覆盖文件值。

   ```bash
   cd backend/basic-agent &&
     chmod 600 "$HOME/.config/tagent/auth-db-init.env" ../.env.runtime &&
     uv run --env-file "$HOME/.config/tagent/auth-db-init.env" python -m tools.init_auth_db &&
     uv run --env-file ../.env.runtime python -m tools.bootstrap_admin
   ```

   建表成功后，第二条命令会提示输入首位 TAgent 管理员的邮箱和密码。核对新账号的 UUID，OpenNotebook 迁移 27 将旧共享内容归给它。 [建表命令](../../backend/basic-agent/tools/init_auth_db.py) · [创建管理员命令](../../backend/basic-agent/tools/bootstrap_admin.py)

5. 配置公开地址和本机 API。以下示例使用同一个公开 HTTPS 来源 `https://tagent.example.org`（标准端口 443），TAgent 后端监听 `127.0.0.1:5001`，完整版 OpenNotebook API 监听 `127.0.0.1:5056`。外层反代已将 `/notebooks` 及完整版笔记本所需的其他路由和资源交给完整版服务，其余教学路由交给 TAgent。按完整版部署说明核对该路由划分和浏览器访问。

   在 `backend/.env.runtime` 中配置公开来源和私有接口。`TAGENT_PUBLIC_ORIGIN` 用于主站请求的来源校验，`OPEN_NOTEBOOK_PUBLIC_ORIGIN` 为 `/auth/*` 写接口补充允许的笔记本来源。`OPEN_NOTEBOOK_API_URL` 用于答疑、出题等功能检索账号笔记，`TAGENT_NOTEBOOK_LIFECYCLE_URL` 用于导出和注销等账号操作。两个服务均使用 `__Host-tagent_session`，TAgent 启用 `Secure` Cookie。若此前用过 HTTP 验收，同步关闭 `TAGENT_ALLOW_INSECURE_HTTP` 和 `OPEN_NOTEBOOK_ALLOW_INSECURE_HTTP`，并检查双方的 Cookie 名称。

   ```ini
   # backend/.env.runtime
   TAGENT_PUBLIC_ORIGIN=https://tagent.example.org
   OPEN_NOTEBOOK_PUBLIC_ORIGIN=https://tagent.example.org
   TAGENT_AUTH_COOKIE_SECURE=1
   TAGENT_SESSION_COOKIE_NAME=__Host-tagent_session
   OPEN_NOTEBOOK_API_URL=http://127.0.0.1:5056
   KNOWLEDGE_SOURCE=composite
   TAGENT_NOTEBOOK_LIFECYCLE_URL=http://127.0.0.1:5056
   ```

   `frontend/.env` 的 `PUBLIC_OPENNOTEBOOK_URL` 是浏览器打开完整版笔记本的完整页面地址。它包含实际页面路径。 [笔记本页面](../../frontend/src/routes/notebook/+page.svelte) · [后端接口配置](../../backend/basic-agent/app/config.py) · [来源校验](../../backend/basic-agent/app/api/auth_gate.py)

   ```ini
   # frontend/.env
   PUBLIC_OPENNOTEBOOK_URL=https://tagent.example.org/notebooks
   ```

   在主站 Vite 进程环境中提供 `AGENT_API_TARGET` 和 `OPENNOTEBOOK_API_TARGET`，分别对应 `/agent-api` 和 `/opennotebook-api` 的本机目标。把 `TAGENT_PUBLIC_ORIGIN` 设为与后端相同的公开来源，供笔记本代理校验写请求。外层反代把 `X-Real-IP` 覆盖为经受信任代理确认的客户端 IP，供登录和注册限流使用。修改 `frontend/.env` 或进程环境后，重启主站的 Vite 进程。服务托管时在现有服务配置中设置这三个环境变量。以下为从项目根目录手动启动预览的示例。 [Vite 代理配置](../../frontend/vite.config.ts)

   ```bash
   cd frontend && npm ci && npm run build &&
     AGENT_API_TARGET=http://127.0.0.1:5001 \
     OPENNOTEBOOK_API_TARGET=http://127.0.0.1:5056 \
     TAGENT_PUBLIC_ORIGIN=https://tagent.example.org \
     npm run preview -- --host 127.0.0.1 --port 5173 --strictPort
   ```

6. 准备期间保持 TAgent 的 `TAGENT_AUTH_ENABLED=0` 和完整版的 `OPEN_NOTEBOOK_TAGENT_ACCOUNT_MODE=0`。完成身份库初始化、可信 HTTPS 与私有接口配置、备份恢复检查后，排空旧 OpenNotebook 后台队列。将 `backend/.env.runtime` 的 `TAGENT_AUTH_ENABLED` 和完整版服务环境中的 `OPEN_NOTEBOOK_TAGENT_ACCOUNT_MODE` 都设为 `1`。先启动 TAgent 单个后端进程、OpenNotebook API 和 worker，再启动两个前端或按上述方式重启已运行的进程，最后验证 HTTPS 入口。账号模式首次启动会运行完整版笔记本的数据迁移。需要回滚时，使用迁移前的备份恢复。学生提供的模型地址还需由服务器出站网络策略限制为外部 HTTPS 目的地。

## 上线验收

- 用两个独立浏览器注册不同学生账号，在各自设备再次登录；检查 TAgent 答疑历史、个人设置和完整版 OpenNotebook 笔记、资料、聊天、模型密钥与设置随账号读取。
- 登录后在主站 `/notebook` 打开完整版笔记本，用本账号的笔记验证答疑检索和引用。另一账号应只检索到其有权访问的内容。
- 交叉访问对方的笔记 ID、资料下载地址和后台任务结果，应被拒绝；旧共享内容只能由管理员看到。
- 验证退出登录、换账号、改密码后旧会话失效；检查导出 ZIP 含本人数据和上传文件，注销后本人会话失效而其他账号数据仍在。
- 让 OpenNotebook worker 实际处理上传、检索和播客任务，检查任务完成后仍只属于发起账号。记录浏览器、API、worker 和数据库证据。
- 复核 HTTPS 证书、Cookie 的 `Secure`/`HttpOnly`、浏览器来源限制、后端私有监听、备份可恢复性和异常时回滚流程。

任何一项失败都不要开放注册。当前本地 HTTP 夹具与自动测试不能替代以上服务器验收；在可信 HTTPS 入口就绪前保持 `TAGENT_AUTH_ENABLED=0` 和 `OPEN_NOTEBOOK_TAGENT_ACCOUNT_MODE=0`。
