# TAgent 教学平台 Windows 部署（任务计划程序）

[返回部署指南](README.md)

Windows 使用系统自带的任务计划程序启动和恢复 TAgent 教学平台。

```text
\TAgent\TAgent-Start      登录时运行 backend\scripts\start.ps1
\TAgent\TAgent-Watchdog   登录 2 分钟后开始检查，默认每 5 分钟检查一次
```

看门狗检查 basic-agent 的 `5001/health` 和教学前端的 `5173/`。任一检查失败时会重启平台，健康时直接退出。Lite 页面 `8502` 的可用性在第三节单独检查。

## 一、前置

使用 Windows PowerShell 5.1 或更高版本，并在项目根目录打开 PowerShell 执行下文命令。需要 uv 和 Node.js。前端工具链支持 Node.js 20.19+（20.x）、22.13+（22.x）或 24+，推荐 22 LTS。

```powershell
winget install --id astral-sh.uv --exact
winget install --id OpenJS.NodeJS.LTS --exact
```

安装后重新打开 PowerShell，运行 `uv --version` 和 `node --version` 检查环境。uv 会按项目配置准备 Python 3.12。

启动任务通过 `start.ps1` 默认先构建教学前端，再用 Vite preview 提供页面。构建失败时改用开发服务器并记录日志。未启用账号模式时，Lite 笔记本接口随 basic-agent 启动，接口就绪后会拉起 `notebook-lite/frontend/` 的页面。

安装任务前先在项目根目录双击 `start.bat`，确认浏览器能打开 <http://localhost:5173>，再双击 `stop.bat`。

## 二、安装

从项目根目录执行：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\install.ps1
```

只检查将要注册的任务和参数时，可以先预览：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\install.ps1 -DryRun
```

| 参数 | 说明 |
|---|---|
| `-Lan` | 教学前端监听 `0.0.0.0`，供局域网访问。Lite 页面远程访问需单独配置地址和反代 |
| `-NoWatchdog` | 本次只注册登录启动任务。已有看门狗需先停用 |
| `-NoNotebook` | 启动和恢复时跳过 Lite 页面，未启用账号模式时 basic-agent 仍提供 Lite 接口 |
| `-SkipPrepare` | 跳过依赖安装（确认装好了才用） |
| `-IntervalMinutes <N>` | 看门狗间隔，默认 5 分钟 |
| `-DryRun` | 只打印会注册什么，不真的注册 |

安装脚本检查环境，准备依赖和配置，注册任务并立即触发一次启动，最后检查教学前后端。重新安装会更新同名任务。 [安装脚本](../../deploy/windows/install.ps1)

> **任务以当前用户身份、在登录会话里运行**，所以不需要保存密码。
> 要「不登录也运行」必须把账户密码交给任务计划程序保存，本脚本不做这件事
> —— 需要无人值守请见文末。

## 三、验证

从项目根目录打开 PowerShell，检查任务、教学前后端和已启动的 Lite 页面。

```powershell
Get-ScheduledTask -TaskPath '\TAgent\' | Format-Table TaskName, State
Invoke-RestMethod http://127.0.0.1:5001/health      # status = ok
Invoke-WebRequest http://127.0.0.1:5173/ -UseBasicParsing
# 未启用账号模式且启动了 Lite 页面时
Invoke-RestMethod http://127.0.0.1:5055/api/health   # status = healthy
Invoke-RestMethod http://127.0.0.1:8502/config      # apiUrl
```

打开 <http://localhost:8502/notebooks> 确认页面可用。配置了共享口令时，用该口令登录。账号模式的完整版笔记本按独立部署验收。 [账号上线核对](../accounts/release-checklist.md)

试一下看门狗（手动停掉服务，等一个间隔看它拉不拉得回来）：

```powershell
.\stop.bat
# 等 5 分钟，或者直接手动跑一次看门狗：
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\watchdog.ps1
Invoke-RestMethod http://127.0.0.1:5001/health
```

手动调用看门狗时，按安装设置补上 `-Lan` 或 `-NoNotebook`。

### 单独启动 Lite 页面

适用于 basic-agent 已运行、未启用账号模式且 Lite API `5055` 已就绪的环境。从项目根目录另开一个 PowerShell 窗口执行：

```powershell
Set-Location .\notebook-lite\frontend
npm.cmd ci
$env:HOSTNAME = '127.0.0.1'
$env:API_URL = 'http://localhost:8502'
$env:INTERNAL_API_URL = 'http://127.0.0.1:5055'
npm.cmd run build
if ($LASTEXITCODE -eq 0) { npm.cmd start }
```

此命令在当前窗口运行，按 Ctrl+C 可停止页面。需要远程访问时，使用反代入口并配置该入口的 `API_URL` 和教学前端的笔记本地址。 `-Lan` 只控制教学前端的监听地址。 [Lite 局域网反代](../notebook/overview.md#局域网反代)

## 四、日常运维

```powershell
# 在项目根目录查看日志
Get-Content .\backend\logs\runtime\basic-agent.err.log -Tail 50 -Wait
Get-Content .\backend\logs\runtime\watchdog.log -Tail 30

# 手动触发一次启动
Start-ScheduledTask -TaskName 'TAgent-Start' -TaskPath '\TAgent\'

# 暂时关掉看门狗（比如要停服务做维护）
Disable-ScheduledTask -TaskName 'TAgent-Watchdog' -TaskPath '\TAgent\'
Enable-ScheduledTask  -TaskName 'TAgent-Watchdog' -TaskPath '\TAgent\'
```

> 停机维护前先停用看门狗，避免它在下一个检查周期拉起平台。长期停用可运行卸载脚本。

看门狗日志超过 1 MB 会自动滚成 `watchdog.log.1`，不会无限长下去。

## 五、卸载

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\deploy\windows\uninstall.ps1
```

卸载脚本先移除看门狗，再移除启动任务并停止记录在本项目 PID 文件中的进程。`-KeepServices` 只移除任务。`-KeepNotebook` 保留 Lite 页面进程，basic-agent 停止期间该页面无法访问由它提供的 API。卸载保留代码、依赖、密钥和笔记数据。

旧版笔记本部署切换到原生 Lite 的一次性步骤见[旧部署迁移](legacy-notebook-migration.md)。

## 六、常见问题

| 现象 | 原因 / 处理 |
|---|---|
| 注册任务报「拒绝访问」 | 用「以管理员身份运行」打开 PowerShell 再跑 |
| 任务状态是 Ready 但服务没起来 | 看项目根目录下的 `backend\logs\runtime\basic-agent.err.log`；也在任务计划程序里看「上次运行结果」 |
| 登录后要等很久才能用 | 首次启动要下嵌入模型、建向量索引，属正常；看门狗的 2 分钟延迟也是为了避开这段 |
| 停不掉服务，总被拉回来 | 看门狗还开着。先 `Disable-ScheduledTask -TaskName 'TAgent-Watchdog' -TaskPath '\TAgent\'` |
| 页面全 502 | basic-agent 没起来，或端口与 `AGENT_API_TARGET` 不一致（代理默认访问 5001） |
| `uv sync` 卡住超时 | `--frozen` 无视镜像设置，见运行指南的[国内网络说明](../getting-started/overview.md#国内网络pypi-镜像有个坑)；`start.ps1` 会自动换镜像重试 |
| 想不登录也运行 | 两条路：① 在任务计划程序里把任务改成「不管用户是否登录都要运行」并输入密码；② 用 NSSM 把 `start.ps1` 包成真正的 Windows 服务。两者都要自己保管凭据，本脚本不代劳 |
| 没有 ScheduledTasks 模块（Win7） | 退路：把 `start.bat` 的快捷方式丢进「启动」文件夹（`Win+R` → `shell:startup`），没有看门狗 |

## 七、文件说明

| 文件 | 作用 |
|---|---|
| `install.ps1` | 注册两个计划任务，装之前先跑依赖准备 |
| `uninstall.ps1` | 删任务 + 停服务 |
| `watchdog.ps1` | 健康检查 + 自愈；由 `TAgent-Watchdog` 每 N 分钟调用，也可手动跑 |

`watchdog.ps1` 重启前会先跑 `stop.ps1`：半死不活的残留进程占着 5001/5173 的话，
`start.ps1` 会因为端口被占直接失败。若 `-SkipInstall` 模式仍起不来，它会退一步
做一次完整安装（`uv sync` / `npm install` 都是幂等的）再试。
