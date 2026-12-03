# Notebook Lite

[返回 Notebook Lite](README.md)

把原来当黑盒用的 OpenNotebook 1.15.0（Next.js + FastAPI + SurrealDB + 后台 worker）手工拆开，
**只留 tagent 真正用到的部分**：笔记本、来源（文本 / 文件 / 网址）、笔记、检索（文本 + 向量）、
问答、笔记本聊天、来源聊天、洞察。播客、模型与凭据管理、变换管理、设置页、高级页都砍掉了。

- 后端位于仓库的 `backend/basic-agent/`，使用 Flask + waitress + SQLite，
  接口路径、字段、编号格式、错误体都和原版一致，tagent 现有的 `opennotebook_kb.py` 和前端白名单不用改。
- 前端 `notebook-lite/frontend/`：原版 Next.js 前端源码，只删了砍掉功能的页面和入口，其余组件、样式、字体、
  14 种界面语言原样保留，**保留下来的页面外观和原版一致**。

拆分过程和分层对应关系见[架构分析与拆分方案](architecture.md)。

Notebook Lite 的后端集成在 `backend/basic-agent`，默认通过 `127.0.0.1:5055` 提供兼容接口。TAgent 可在同一进程内调用笔记本检索服务。
组件源码结构

```text
notebook-lite/
  frontend/               Next.js 精简笔记本界面，监听 8502
  theme/                  TAgent 配色和主题应用脚本
  LICENSE.open-notebook   上游许可证
```

主题的配置与应用步骤见[配色与主题脚本](theme.md)。
Notebook Lite 适用于 `TAGENT_AUTH_ENABLED=0` 的共享笔记本部署，使用同一份 SQLite 数据。启用 `TAGENT_AUTH_ENABLED=1` 后，basic-agent 不挂载 Lite 接口，平台的笔记本入口使用独立部署的完整版 OpenNotebook。 [后端装配](../../backend/basic-agent/app/factory.py) · [账号交付清单](../accounts/delivery.md)

## 跑起来

未启用账号模式时，可以用项目根目录的 `start.command` / `start.bat` 或 `backend/scripts/start.sh` 启动。脚本拉起 basic-agent（答疑 `5001`，笔记本接口 `5055`），待笔记本接口就绪后再启动 `notebook-lite/frontend/`（`8502`）。

笔记本后端源码在 `backend/basic-agent/app/` 的各层 `notebook/` 子包，不再单独起一个 Python 进程。

手动启动需要 Python 3.12、uv 和 Node.js。包含开发检查在内的依赖需要 Node.js 20.19+（20.x）、22.13+（22.x）或 24+。建议使用 Node.js 22 LTS。 [uv](https://docs.astral.sh/uv/) · [前端锁文件](../../notebook-lite/frontend/package-lock.json)

```bash
# 后端在 basic-agent 里（5001 和 5055）
cd backend/basic-agent
uv sync
uv run python main.py
```

```bash
# 另开终端，从项目根目录启动前端
cd notebook-lite/frontend
npm ci
INTERNAL_API_URL=http://127.0.0.1:5055 npm run build
HOSTNAME=127.0.0.1 API_URL=http://localhost:8502 INTERNAL_API_URL=http://127.0.0.1:5055 npm start
```

Windows 手动启动前端时，在项目根目录打开 PowerShell 执行以下命令。

```powershell
Set-Location notebook-lite/frontend
npm.cmd ci
$env:HOSTNAME = '127.0.0.1'
$env:API_URL = 'http://localhost:8502'
$env:INTERNAL_API_URL = 'http://127.0.0.1:5055'
npm.cmd run build
if ($LASTEXITCODE -eq 0) { npm.cmd start }
```

浏览器打开 <http://localhost:8502>。教学前端在未启用账号模式时默认在 `/notebook` 嵌入 `http://localhost:8502/notebooks`。

如果已有其他服务占用 5055 或 8502，可先停止对应服务，或按下文改用空闲端口。

前端的两个地址分别供浏览器和 Next.js 使用。

- `API_URL` 是浏览器请求普通笔记本接口时使用的地址，由 Next.js 的 `/config` 在运行时返回。设为笔记本页面的访问源，浏览器就会从同源访问 `/api/*`。未设置时，`/config` 会尝试使用 `NEXT_PUBLIC_API_URL`，再根据请求地址推导主机和 `5055` 端口。 [运行时配置](../../notebook-lite/frontend/src/app/config/route.ts)
- `INTERNAL_API_URL` 是 Next.js 到 basic-agent 的地址，默认 `http://localhost:5055`。普通 `/api/*` 转发使用构建时保存的地址，流式问答和来源聊天使用运行时地址。切换后端端口时，带着新值重新构建并启动。 [Next.js 转发配置](../../notebook-lite/frontend/next.config.ts) · [流式转发](../../notebook-lite/frontend/src/app/api/_sse-proxy.ts)

换端口的完整例子（后端 5056、前端 8503）：

```bash
ON_PORT=5056 uv run python main.py                      # backend/basic-agent/ 下
INTERNAL_API_URL=http://127.0.0.1:5056 npm run build     # notebook-lite/frontend/ 下
HOSTNAME=127.0.0.1 PORT=8503 API_URL=http://localhost:8503 INTERNAL_API_URL=http://127.0.0.1:5056 npm start
```

### 局域网反代

basic-agent 的 Lite 接口固定监听回环地址 `127.0.0.1`，`ON_PORT` 可改端口。集成入口不使用 `ON_HOST`。在同一主机启动 basic-agent 和 Notebook Lite 的 Next.js 服务，由 Next.js 将 `/api/*` 转发到回环地址。 [监听入口](../../backend/basic-agent/main.py)

例如，将外层 HTTPS 反代的 `https://notebook.example.com` 转发到同主机的 `http://127.0.0.1:8502`，并保留流式响应。将以下命令中的域名换成实际部署地址，从 `notebook-lite/frontend/` 执行。

```bash
INTERNAL_API_URL=http://127.0.0.1:5055 npm run build
HOSTNAME=127.0.0.1 API_URL=https://notebook.example.com INTERNAL_API_URL=http://127.0.0.1:5055 npm start
```

浏览器访问 HTTPS 入口，Next.js 经回环转发到 5055。可通过该入口的 `/config` 确认 `apiUrl` 正确，再访问 `/api/config` 确认 API 转发成功。需要接入教学前端时，在 `frontend/.env` 配置 `PUBLIC_OPENNOTEBOOK_URL=https://notebook.example.com/notebooks` 和 `PUBLIC_OPENNOTEBOOK_API_URL=/opennotebook-api`，然后重新启动教学前端。 [教学前端代理](../../frontend/vite.config.ts)

Notebook Lite 的口令保护覆盖共享笔记本接口。设置 `OPEN_NOTEBOOK_PASSWORD` 后，需将同一口令提供给 basic-agent 和教学前端的代理进程。只运行 Notebook Lite 时也可用 `ON_PASSWORD`；该变量优先于 `OPEN_NOTEBOOK_PASSWORD`，若两者同时配置需保持一致，避免后端与教学前端代理使用不同口令而返回 401。空值会让能访问该入口的人直接使用笔记本。 [口令校验](../../backend/basic-agent/app/api/notebook/security.py) · [教学前端代理](../../frontend/vite.config.ts)

### 前端为什么用 webpack 构建

Next 16 默认的 Turbopack 在**路径里有中文**时处理 Google 字体会报
`next/font/google queries have exactly one entry`（同一份代码放到英文路径下就能构建，已验证）。
`dev` / `build` 脚本使用 `--webpack`，以兼容包含中文的工作区路径。
构建要下载原版用的三种 Google 字体，下载不了时加代理：`HTTPS_PROXY=http://127.0.0.1:17897 npm run build`。

## 数据目录

`ON_DATA_DIR` 可指定 SQLite 数据库和上传文件的位置。默认位置为

- macOS 使用 `~/Library/Application Support/OpenNotebookLite`。
- Windows 使用 `%APPDATA%/OpenNotebookLite`。
- Linux 使用 `${XDG_DATA_HOME:-~/.local/share}/opennotebook-lite`。

迁移本地笔记时，先停止后端，再复制整个数据目录，并通过 `ON_DATA_DIR` 指定新位置。

## 配置（后端环境变量，全部可选）

| 变量 | 默认 | 说明 |
|---|---|---|
| `ON_PORT` | `5055` | Lite 接口的回环监听端口；设为教学接口端口时共用该监听 |
| `ON_DATA_DIR` | macOS `~/Library/Application Support/OpenNotebookLite` | SQLite 库 `notebook.sqlite3` 和上传文件 `uploads/` 放这里 |
| `ON_PASSWORD`（或原版的 `OPEN_NOTEBOOK_PASSWORD`） | 空 = 不鉴权 | 设了就要 `Authorization: Bearer <口令>`（也认 `X-Password`） |
| `ON_LLM_BASE_URL` | `http://127.0.0.1:5001/v1/raw` | OpenAI 兼容接口；默认就是 tagent 的原样转发通道 |
| `ON_LLM_MODEL` / `ON_LLM_API_KEY` | 空 | 模型名（空 = tagent 默认模型）、密钥（tagent 本机通道不需要） |
| `ON_LLM_TIMEOUT` | `180` | 单次模型调用超时（秒） |
| `ON_EMBEDDING` | `local` | `off` 关掉向量检索，只用全文检索 |
| `ON_EMBEDDING_MODEL` | `shibing624/text2vec-base-chinese` | 和 tagent 本地知识库同一个，先读本机缓存 |
| `ON_MAX_UPLOAD_MB` | `100` | 上传大小上限 |
| `ON_ALLOW_PRIVATE_URLS` | `false` | 网址来源默认不许访问本机/内网（防 SSRF） |
| `ON_CORS_ORIGINS` | `*` | 逗号分隔 |
| `ON_JOB_WORKERS` / `ON_THREADS` | `2` / `8` | 后台处理线程数 / HTTP 线程数 |

## 和原版的差别

| 方面 | 原版 | Notebook Lite |
|---|---|---|
| 进程 | Next.js + FastAPI + SurrealDB + worker（supervisord） | Next.js + Flask 两个进程 |
| 存储 | SurrealDB | SQLite（WAL），一个文件 |
| 全文检索 | BM25，英文分词，**中文搜不到句中的词** | FTS5 + 中文单字/两字切词，中文可用 |
| 向量检索 | 要在界面上配嵌入模型（现网没配，一直 400） | 默认本地 text2vec，开箱即用 |
| 模型 | 24 家供应商、界面上配凭据 | 只认 OpenAI 兼容接口，环境变量配置，默认走 tagent |
| 来源抽取 | content-core：网页、Office、PDF、音视频、YouTube | 文本、txt/md/csv/json/xml/html、PDF、docx、普通网页 |
| 变换 | 可增删改的提示词模板 | 内置 6 个（中文提示词），只读 |
| 界面 | 11 个页面 | 6 个页面（登录、笔记本列表/详情、来源列表/详情、检索与问答），外观不变 |

## 检查

```bash
cd backend/basic-agent && uv run pytest tests/notebook -q && uv run python tools/check_architecture.py
```

```bash
cd notebook-lite/frontend && npx tsc --noEmit && npm run lint && npm test && npm run build
```

## 许可

前端 `notebook-lite/frontend/` 和后端里照搬的接口设计来自 [open-notebook](https://github.com/lfnovo/open-notebook)（MIT 许可，
Copyright (c) 2024 Luis Novo），原版许可证见 [LICENSE.open-notebook](../../notebook-lite/LICENSE.open-notebook)。

