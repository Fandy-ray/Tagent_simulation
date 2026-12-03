# TAgent 校园网部署记录（116.56.143.182）

[返回部署指南](README.md)

部署时间：2026-11-04
服务器：Ubuntu 22.04 / x86_64 / 32 核 / 62G 内存
账号：`hmzhang`，**无 sudo**，所有东西都装在 `/home/hmzhang` 下。

本文保留 2026-11-04 的部署现场，包括当时使用的 udocker 容器；当前版本的本地启动与常驻安装流程已使用原生进程，操作以[部署指南](README.md)为准。
下文维护命令使用当前仓库目录布局。维护旧部署时，需一并更新服务器上的 `run-server.sh` 等自定义脚本中的前后端路径。

## 一、访问入口

| 用途 | 地址 | 说明 |
|---|---|---|
| **主站（给师生用）** | <http://116.56.143.182:5173> | 答疑 / 出题 / 判卷 / 闪卡 |
| 笔记本页面 | <http://116.56.143.182:8502/notebooks> | OpenNotebook UI，要口令 |
| 笔记本接口 | `http://116.56.143.182:5055/api/*` | 要口令，日常不用直接开 |
| 后端健康检查 | <http://116.56.143.182:5001/health> | 仅本机监听 |
| 知识源自检 | <http://116.56.143.182:5001/knowledge> | `notebook_reachable` 应为 true |

主站通过 Vite preview 的反向代理访问后端：`/agent-api/*` → `127.0.0.1:5001`，
`/opennotebook-api/*` → `127.0.0.1:5055`（浏览器侧不出现 5055，也不用带口令）。

## 二、凭据（都在服务器上，权限 600）

| 凭据 | 值 | 位置 |
|---|---|---|
| 管理 token（模型管理页用） | 见服务器 `~/tagent/backend/.env.runtime` 的 `AGENT_ADMIN_TOKEN`（不写入仓库） | 同左 |
| 笔记本口令 | 见服务器 `~/tagent/opennotebook/.env` 的 `OPEN_NOTEBOOK_PASSWORD`（不写入仓库） | 同左 |
| DeepSeek Key（明文） | 见服务器 `~/tagent/backend/basic-agent/config/model_providers.json`（不写入仓库） | 同左 |

查看管理 token：`bash ~/tagent/backend/scripts/show-admin-token.sh`

## 三、服务与端口

| 服务 | 端口 | 监听 | 进程 / 托管方式 |
|---|---|---|---|
| 前端生产包 | 5173 | 0.0.0.0 | `node vite preview`，`setsid` 脱离终端 |
| basic-agent（RAG 后端） | 5001 | 127.0.0.1 | `.venv/bin/python main.py` |
| OpenNotebook API | 5055 | 0.0.0.0 | udocker 容器内 supervisord + uvicorn |
| OpenNotebook UI | 8502 | 0.0.0.0 | udocker 容器内 Next.js |
| SurrealDB | 8000 | 127.0.0.1 | 原生二进制 `components/surreal/surreal` |

前端与后端由 `run-server.sh` 拉起（内部调用仓库自带的 `backend/scripts/start.sh --lan --skip-notebook`）；
笔记本由 `run-notebook.sh` 拉起（SurrealDB + udocker 容器）。

## 四、目录

```text
/home/hmzhang/tagent/
├── backend/                 后端与脚本（.venv 已装好，Python 3.12）
├── frontend/                前端（node_modules 已装好，生产包已构建）
├── opennotebook/            笔记本配置与数据
│   ├── .env                 加密密钥 / 口令
│   ├── notebook_data/       笔记文件（容器内 /app/data）
│   └── surreal_data/        数据库文件（RocksDB）
├── components/surreal/      SurrealDB 2.7.0 二进制
├── .src/                    镜像导出包、OpenNotebook 源码（可删，省 2G）
├── logs/                    各服务日志
├── run-server.sh            起前端 + 后端
├── run-notebook.sh          起数据库 + 笔记本容器
└── healthcheck.sh           健康检查（cron 每 5 分钟）
```

运行时：Node v22.23.4（`~/.local/node`）、uv 0.13.7（`~/.local/bin`）、Python 3.12.12（uv 自建 venv）、
udocker 1.3.17（`~/.local/udocker-venv`）、crane 0.22.1（`~/.local/bin`）。

## 五、日常操作

```bash
# 看状态
ss -tln | grep -E ':(5173|5001|5055|8502|8000)'
curl -s http://127.0.0.1:5001/knowledge

# 重启整套（前端 + 后端）
bash ~/tagent/backend/scripts/stop.sh
setsid nohup bash ~/tagent/run-server.sh >> ~/tagent/logs/deploy-$(date +%F).log 2>&1 &

# 重启笔记本（幂等：已在跑就跳过，残留半死进程会先清理再起）
bash ~/tagent/run-notebook.sh

# 日志
tail -f ~/tagent/logs/deploy-$(date +%F).log
tail -f ~/tagent/backend/logs/runtime/basic-agent.err.log
tail -f ~/tagent/logs/opennotebook.log
tail -f ~/tagent/logs/surreal.log

# 换 DeepSeek Key（不用重启，保存后下一次请求生效；也可以直接开 5173/models 用管理 token 改）
vi ~/tagent/backend/basic-agent/config/model_providers.json

```

更新这套旧部署时，先将待发布的改动提交到 Git，再从本机项目根目录执行下列命令。发布源只包含 `HEAD` 中的受版本控制文件，避免把本机 `.env.runtime`、`model_providers.json`、前端 `.env`、数据库、上传文件和依赖传到服务器。服务器上的私有配置与自定义脚本保留。

下面默认只预览。核对传输清单后，移除 `rsync` 行中的 `--dry-run`，重新执行整段代码才会实际同步。

```bash
(
  set -eu
  release_dir="$(mktemp -d)"
  trap 'rm -rf "$release_dir"' EXIT
  git archive --format=tar --output="$release_dir/source.tar" HEAD
  mkdir "$release_dir/source"
  tar -xf "$release_dir/source.tar" -C "$release_dir/source"

  # 不同步源端权限和属主，不删除目的端文件。
  rsync -ai --dry-run --no-perms --no-owner --no-group -e ssh \
    "$release_dir/source/" hmzhang@116.56.143.182:/home/hmzhang/tagent/
)
```

同步后重启前后端，`start.sh` 会重新构建前端。未提交的修改、忽略文件和未跟踪文件不会进入此次发布；首次部署的私有配置应在服务器单独准备。

## 六、开机自启与守护（crontab）

```cron
@reboot sleep 20; bash /home/hmzhang/tagent/run-notebook.sh >> /home/hmzhang/tagent/logs/notebook-boot.log 2>&1
@reboot sleep 45; bash /home/hmzhang/tagent/run-server.sh   >> /home/hmzhang/tagent/logs/server-boot.log   2>&1
*/5 * * * * bash /home/hmzhang/tagent/healthcheck.sh >> /home/hmzhang/tagent/logs/healthcheck-cron.log 2>&1
```

**想彻底停掉服务**：先 `crontab -e` 注释掉 `*/5` 那行，否则 5 分钟内会被健康检查拉回来。

## 七、与标准 Docker 部署的差异（重要）

这台机器**没有 sudo**，装不了 docker daemon，`apt` 也用不了。为了把 OpenNotebook 原样跑起来：

1. **容器运行时**：用 udocker（PRoot 用户态）直接跑官方镜像 `lfnovo/open_notebook:v1-latest`，
   镜像经 `crane` 从 daocloud 镜像站导出后导入，数据卷映射 `opennotebook/notebook_data → /app/data`。
   所以**没有 `docker` / `docker compose` 命令**，`docker-compose.yml` 在这台机器上不适用。
2. **数据库**：镜像本身不带 SurrealDB，改为原生运行 SurrealDB 2.7.0（与 compose 里 `surrealdb:v2` 同大版本），
   监听 127.0.0.1:8000，数据沿用本机搬来的 `surreal_data/mydatabase.db`。
3. **镜像补丁**：v1-latest 镜像里 Next.js 的 `dist/server/dev/` 目录被裁掉了，`next start` 会报
   `Cannot find module '../dev/browser-logs/file-logger'`。已用同版本 `next@16.3.8` 的 npm 包补齐整个
   `node_modules/next/dist/`（原目录备份在 `.udocker/containers/on/ROOT/app/frontend/node_modules/next/dist.bak`）。
   换镜像/重建容器后需要重新补。
4. 笔记本口令（`OPEN_NOTEBOOK_PASSWORD`）保护 5055/8502，TAgent 后端与前端代理自动携带；直接开 8502 时要手动输一次。
5. 参考文献已启用并入库：`run-server.sh` 里 `TAGENT_REFERENCES=1`，仓库自带的 14 篇
   《系统仿真学报》论文（`references/*.md`）与教材一起建进了检索索引，
   `/knowledge` 里可以看到 `references: 14`。首次带论文重建索引约 5–8 分钟，之后走缓存。

## 八、排障

- **主站打不开**：`ss -tln | grep 5173`；没有就 `bash ~/tagent/run-server.sh`，看 `logs/deploy-*.log`。
- **答疑报「没有可用模型」**：看 `5173/models` 或 `curl http://127.0.0.1:5001/v1/models`；
  空就说明 `model_providers.json` 丢了或被改坏。
- **笔记本连不上**：`curl -s http://127.0.0.1:5001/knowledge` 看 `notebook_reachable`；
  再看 `logs/opennotebook.log`、`logs/surreal.log`，以及 `pgrep -af 'udocker run|surreal start'`。
- **嵌入模型下载失败**：`run-server.sh` 已设 `HF_ENDPOINT=https://hf-mirror.com`；
  仍失败就把本机 `~/.cache/huggingface` 里 `shibing624/text2vec-base-chinese` 拷到服务器同名目录。

## 九、部署验证（2026-11-04 完成）

- 公网访问：`5173`、`5173/qa`、`5173/models`、`5173/notebook`、`5173/agent-api/health`、
  `5173/opennotebook-api/api/notebooks`、`8502/notebooks` 全部 200。
- `/knowledge`：`source=composite`、`notebook_reachable=true`、`references=14`、教材已索引。
- 答疑实测（经公网 5173，走教材+论文检索）：5.1 秒返回，带 4 条引用。
- 流式（SSE）实测：`data:` 分块逐条到达，未被缓冲。
- 模型实测：`deepseek`（deepseek-chat）经登记的 Key 正常返回。
- 守护演练：手动杀掉前端进程后，`healthcheck.sh` 先把前后端一起停掉再重启，约 3 分钟恢复。
