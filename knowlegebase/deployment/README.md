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
- [校园网部署记录](campus-record.md)
- [账号模式与 HTTP 部署记录](http-account-record.md)

安装脚本与服务模板位于 [deploy/](../../deploy/)。

## 装之前

先按[平台启动与使用说明](../getting-started/overview.md#快速开始)手动启动一次。
确认浏览器能打开 <http://localhost:5173> 并完成模型登记后，再安装常驻服务。

三个系统共同的前置：

- **uv**（装 Python 依赖，会自动带上 Python 3.12）
- **Node.js ≥ 18**（推荐 22 LTS）+ npm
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

一键启动脚本和 Windows 的计划任务可以拉起 Lite 页面。Linux 和 macOS 的常驻安装器注册 TAgent 前后端，Lite 页面可按 [OpenNotebook Lite 说明](../notebook/overview.md) 中的前端步骤构建并另行启动。使用旧版 Docker 笔记本的部署可自行提供 `opennotebook/docker-compose.yml`，两个安装器检测到该文件和 Docker 后才注册旧版容器服务。

数据与日志：

```text
backend/.env.runtime                   本机密钥（禁止外传）
backend/basic-agent/config/            model_providers.json —— 明文 API Key
backend/logs/runtime/                  运行日志（macOS/Windows；Linux 走 journald）
```

Lite 的 SQLite 数据库和上传文件位置由 `ON_DATA_DIR` 指定。默认目录见 [OpenNotebook Lite 说明](../notebook/overview.md)。卸载脚本只移除服务定义，保留数据和配置。

## 端口为什么是 5001 不是 5000

两个原因：`frontend/vite.config.ts` 里 `/agent-api` 的代理写死了
`http://127.0.0.1:5001`；而 macOS 的「隔空播放接收器」常年占着 5000。
改端口要两边一起改，否则前端所有请求 502。

## 为什么前端跑的是 dev server（以及为什么该换）

这三套服务定义写的时候以为 `/agent-api → 127.0.0.1:5001` 这条反向代理只存在于 Vite dev server，
所以跑的都是 `vite dev`。其实 `vite preview` 默认沿用同一份代理（2026-10-02 实测：健康检查和
流式回答都能经它到 5001）。一键启动脚本已经改成「先 `vite build`、再 `vite preview`」——
答疑页首次打开从 159 个请求、2.5MB、1.3 秒降到 35 个请求、142KB、0.12 秒。

这里的 launchd / systemd / 计划任务还是 `vite dev`：改成生产包需要在服务启动前先构建一次
（systemd 用 `ExecStartPre`，launchd 和 Windows 计划任务要包一层脚本），而且要在三个系统上
各自实测，留到下一轮。真要装成常驻服务又在意打开速度，可以先手动 `npm run build`，再把服务里的
`dev` 换成 `preview`。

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
