# 旧版容器笔记本的退出与迁移

[返回部署指南](README.md)

本页仅用于从旧版容器部署切换到当前原生进程。已经使用 Notebook Lite 的环境无需执行。当前安装器不检测 Docker，也不创建或启动容器。

## 切换前

1. 记录旧部署的位置、服务名、端口和数据卷，备份原数据库、上传文件及私有配置。保留旧部署文件，直到数据核对与切换完成。
2. 先暂停会拉起旧服务的自动启动任务。Linux 停止并禁用旧的 `tagent-notebook.service`，macOS 卸载旧的 `com.tagent.notebook`。Windows 按下文步骤停用看门狗。若旧服务已脱离启动器在后台运行，还需要在下一步显式停止旧服务。
3. 在**旧部署**的 Compose 文件目录，用 `docker compose ps --all` 核对服务，用 `docker compose ps --all -q` 列出该项目的容器 ID。确认归属后，对需要退出的旧容器逐个运行 `docker update --restart=no 容器ID`，然后执行 `docker compose stop`。这会避免设置了 `restart: always` 的容器在引擎重启后重新占用端口，同时保留容器、数据卷和绑定目录。使用其他方式部署的旧版本，按原工具关闭自动重启和停止进程。
4. 确认原笔记本接口和页面端口已释放。默认是 `5055` 和 `8502`，自定义部署应检查对应端口。macOS/Linux 安装了 `lsof` 时可执行：

   ```bash
   lsof -nP -iTCP:5055 -iTCP:8502 -sTCP:LISTEN
   ```

   没有监听记录后再启动 Notebook Lite，避免连接到旧页面或让新接口因端口占用启动失败。

Linux 如果停止旧 unit 时因缺少原 Compose 文件而失败，应先按 `systemctl cat tagent-notebook.service` 中记录的位置恢复原部署文件，或使用原部署工具确认旧服务已停止，再重试清理。当前安装器遇到停止失败会保留旧 unit 并报错，便于排查。

## Windows 的一次性切换

先在当前项目根目录打开 PowerShell，停用既有的 `TAgent-Watchdog`，并停止它正在执行的检查。然后运行 `stop.bat`，停止本项目已记录的服务进程。

```powershell
$watch = Get-ScheduledTask -TaskPath '\TAgent\' -TaskName 'TAgent-Watchdog' -ErrorAction SilentlyContinue
if ($watch) {
    Disable-ScheduledTask -TaskPath '\TAgent\' -TaskName 'TAgent-Watchdog'
    Stop-ScheduledTask -TaskPath '\TAgent\' -TaskName 'TAgent-Watchdog' -ErrorAction SilentlyContinue
}
.\stop.bat
```

按上文第 3 步，在旧部署所在目录核对容器并关闭其重启策略，再停止旧的笔记本服务。回到项目根目录，检查是否还有进程监听原端口。

```powershell
Get-NetTCPConnection -LocalPort 5055,8502 -State Listen -ErrorAction SilentlyContinue |
    Select-Object LocalAddress, LocalPort, OwningProcess
```

出现监听记录时，先按 `OwningProcess` 核实进程归属，再使用相应部署的停止方式。端口释放后运行新版 `start.bat`，按 Windows 部署指南确认 `5055` 和 `8502`，再重新安装任务计划。切换完成后可恢复需要的看门狗。 [Windows 部署指南](windows.md)

## 当前版本的安装与数据边界

重新运行 [Linux 安装器](linux.md)或 [macOS 安装器](macos.md)后，只会注册教学前后端，并清理准确命名的旧 unit / LaunchAgent。Notebook Lite 页面按[原生启动步骤](../notebook/overview.md#跑起来)单独运行，或使用项目的一键启动脚本。

Windows 的启动任务沿用原任务名称，使用本机 basic-agent 和 Next.js 进程。可以用[新版安装脚本](windows.md#二安装)更新现有任务的路径和参数。

旧版 SurrealDB 与上传目录不能直接作为 Lite 的 SQLite 数据目录。退出旧容器集成不会转换或删除这些数据；需要保留原内容时，先核对旧系统导出与目标系统导入能力。账号模式仍对接独立部署的完整版 OpenNotebook，见[账号上线核对](../accounts/release-checklist.md)。
