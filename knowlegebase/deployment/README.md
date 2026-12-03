# TAgent 教学平台常驻部署

[返回研发知识库](../README.md)

在项目根目录双击 `start.bat` 或 `start.command` 即可手动启动平台。
这里的部署脚本用于课程演示机和实验室服务器，支持开机或登录后自启，以及服务异常退出后的自动恢复。

三个系统各用各自的原生机制，不引入任何第三方守护工具：

| 系统 | 用什么 | 装在哪 | 需要管理员 |
|---|---|---|---|
| **Linux** | systemd unit | `/etc/systemd/system/` | 是（`sudo`） |
| **macOS** | launchd LaunchAgent | `~/Library/LaunchAgents/` | 否 |
| **Windows** | 任务计划程序 + 看门狗 | 任务库 `\TAgent\` | 一般不用，注册失败时用管理员 |

## 平台部署与运行记录

- [Linux systemd 部署](linux.md)
- [macOS launchd 部署](macos.md)
- [Windows 任务计划程序部署](windows.md)
- [从旧版容器笔记本切换](legacy-notebook-migration.md)
- [校园网部署记录](campus-record.md)
- [账号模式与 HTTP 部署记录](http-account-record.md)

安装脚本与服务模板位于 [deploy/](../../deploy/)。

## 装之前

先按[平台启动与使用说明](../getting-started/overview.md#快速开始)手动启动一次。
确认浏览器能打开 <http://localhost:5173> 并完成模型登记后，再安装常驻服务。

三个系统共同的前置：

- **uv**（装 Python 依赖，会自动带上 Python 3.12）
- **Node.js 20.19+（20.x）、22.13+（22.x）或 24+**（推荐 22 LTS 最新版）+ npm
- 首次约 2 GiB 可用空间

安装脚本都会先跑一次 `backend/scripts/start.sh --prepare`（Windows 是 `backend\scripts\start.ps1 -Prepare`）
把依赖装好、密钥生成好，再去注册服务。这一步是**幂等**的：已经装过就几秒返回，
`.env.runtime` 里已有的密钥永远不会被改写。

如果已有部署是在目录改名之前安装的，请用本版本的安装脚本重新注册服务，更新里面的绝对路径。

## 装完是什么样

| 服务 | 地址 | 说明 |
|---|---|---|
| basic-agent | `127.0.0.1:5001` | 检索、答疑、出卷判卷 |
| 前端 | `127.0.0.1:5173` | **浏览器开这个** |
| OpenNotebook Lite | 页面 `8502` / 接口 `5055` | `notebook-lite/frontend/` 提供页面，未启用账号模式时接口随 basic-agent 启动 |

当前启动与常驻安装流程使用原生进程。一键启动脚本和 Windows 的计划任务可以拉起 Lite 页面。Linux 和 macOS 的常驻安装器注册 TAgent 前后端，Lite 页面可按 [OpenNotebook Lite 说明](../notebook/overview.md) 中的前端步骤构建并另行启动。账号模式的完整版 OpenNotebook 由独立仓库部署，见[账号上线核对](../accounts/release-checklist.md)。

数据与日志：

```text
backend/.env.runtime                   本机密钥（禁止外传）
backend/basic-agent/config/            model_providers.json —— 明文 API Key
backend/logs/runtime/                  运行日志（macOS/Windows；Linux 走 journald）
```

Lite 的 SQLite 数据库和上传文件位置由 `ON_DATA_DIR` 指定。默认目录见 [OpenNotebook Lite 说明](../notebook/overview.md)。卸载脚本只移除服务定义，保留数据和配置。

## 端口为什么是 5001 不是 5000

`frontend/vite.config.ts` 的 `/agent-api` 代理默认访问 `http://127.0.0.1:5001`，
而 macOS 的「隔空播放接收器」常年占着 5000。手动部署更换后端端口时，同时在 Vite 进程环境中设置
`AGENT_API_TARGET=http://127.0.0.1:<新端口>`；笔记本 API 的代理目标由 `OPENNOTEBOOK_API_TARGET` 设置，默认 `http://127.0.0.1:5055`。重启前端后生效，漏配会导致请求 502。

## 前端的构建与运行方式

一键启动脚本和 Windows 计划任务默认先 `vite build`，再用 `vite preview` 提供页面；显式传入
`--dev` / `-Dev` 或构建失败时才回退到开发服务器。Windows 看门狗调用同一启动脚本，默认也会构建并运行 preview。

Linux systemd 和 macOS launchd 的前端模板目前直接运行 `vite dev`。若切换成 preview，需在
`frontend/` 下先执行 `npm run build`，再调整服务启动参数，并在每次更新代码后重新构建。
`vite preview` 默认沿用 `server.proxy`，两种方式都能代理后端请求。

要上真正的生产静态托管，得自己在 Nginx / Caddy 里补一条 `/agent-api` 的反代规则
指向 5001，那是另一套部署，不在本目录范围内。
答疑（SSE）和闪卡（`/quiz/flash/stream`，一行一个 JSON）都是边写边发的，反代不能把响应攒齐了再转：
后端已带 `X-Accel-Buffering: no`，Nginx 会照做；别的反代要自己关掉响应缓冲。
反代还要像 Vite 那样给转发的请求盖上 `X-Tagent-Via-Frontend: 1`（覆盖客户端自带的同名头）：
后端凭它拒绝从前端端口来的 `/v1/raw` 透传请求，漏了这一条，谁能访问前端谁就能拿登记的 Key 随便调模型。

## 安全

- 默认只监听 `127.0.0.1`。加 `--lan` / `-Lan` 才对外，那是**明文 HTTP**，
  答疑内容和管理 token 都不加密，只适合内网短期演示。对外提供服务请在前面
  加反向代理并配 HTTPS。
- `.env.runtime`（管理 token）和 `basic-agent/config/model_providers.json`
  （**明文 API Key**）要当密码文件对待，别连同项目目录打包外传。
- Linux 的安装脚本默认用**调用 sudo 的那个普通用户**跑服务，不是 root；
  macOS 装的是用户级 LaunchAgent；Windows 的任务以当前用户身份、不提权运行。
