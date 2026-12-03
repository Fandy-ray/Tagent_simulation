# 测试与性能

[返回知识库](../README.md)

## 按问题查资料

| 任务 | 文档 |
| --- | --- |
| 了解数据库选型和性能依据 | [数据库方案选型与压测报告](database-selection.md) |
| 排查并发、断网和重试行为 | [稳定性升级记录](stability.md) |
| 核对登录及课程部署的验收方法 | [账号与课程验收记录](account-course-acceptance.md) |
| 查看登录突发负载的历史结果 | [2026-11-08 登录突发测试](auth-burst-20261108.md) |
| 查看数据库对比的原始采样 | [压测证据索引](benchmarks/README.md) |
| 核对账号模式上线边界 | [账号与权限](../accounts/README.md) |

上述报告记录各自注明日期的环境与结论。当前测试入口位于代码目录，以下命令均从项目根目录开始。

## 后端

```bash
cd backend/basic-agent
uv run --locked pytest -q
```

入口包括 [tests/](../../backend/basic-agent/tests/) 和 [tools/](../../backend/basic-agent/tools/) 下的账号集成测试。

## 教学前端

```bash
cd frontend
npm run check
npm test
npm run build
node scripts/auth-proxy-smoke.mjs
```

代理冒烟脚本使用刚生成的构建产物与本地测试服务。

## Notebook Lite

```bash
cd notebook-lite/frontend
npm test
npm run build
```

Node.js 26 的原生 Web Storage 会影响现有 jsdom 测试。该环境下使用 `NODE_OPTIONS=--no-experimental-webstorage npm test`，由 jsdom 提供测试存储。

主题脚本位于 [notebook-lite/theme/](../../notebook-lite/theme/)，用法见 [主题说明](../notebook/theme.md)。
