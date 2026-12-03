# 架构

[知识库首页](../README.md)

| 任务 | 先读 | 当前代码入口 |
| --- | --- | --- |
| 理解服务如何启动、读取配置和装配依赖 | [本地启动](../getting-started/README.md) · [部署](../deployment/README.md) | [进程入口](../../backend/basic-agent/main.py) · [配置](../../backend/basic-agent/app/config.py) · [Flask 工厂](../../backend/basic-agent/app/factory.py) · [容器装配](../../backend/basic-agent/app/container.py) |
| 调整后端分层或定位请求调用链 | [分层重构方案](backend-layering-plan.md) · [后端开发](../backend/README.md) | [蓝图注册](../../backend/basic-agent/app/api/__init__.py) · [业务服务](../../backend/basic-agent/app/service/) · [分层守卫](../../backend/basic-agent/tools/check_architecture.py) |
| 串联浏览器、代理和后端 | [前端开发](../frontend/README.md) · [账号边界](../accounts/README.md) · [笔记本](../notebook/README.md) | [前端路由](../../frontend/src/routes/) · [开发及预览代理](../../frontend/vite.config.ts) · [身份闸门](../../backend/basic-agent/app/api/auth_gate.py) |

想了解分层迁移当时的取舍和测量结果，可查阅重构报告。 [历史重构报告](../history/refactor-report.html)
