# 账号与课程

[知识库首页](../README.md)

| 任务 | 先读 | 代码与测试入口 |
| --- | --- | --- |
| 修改注册、登录、会话或请求鉴权 | [开发交付清单](delivery.md) | [登录接口](../../backend/basic-agent/app/api/auth.py) · [身份闸门](../../backend/basic-agent/app/api/auth_gate.py) · [账号服务](../../backend/basic-agent/app/auth/service.py) · [登录接口测试](../../backend/basic-agent/tools/test_auth_http.py) |
| 修改课程权限、个人数据同步、导出或注销 | [开发交付清单](delivery.md) · [账号与课程部署验收记录](../testing/account-course-acceptance.md) | [身份接口](../../backend/basic-agent/app/api/identity.py) · [个人数据服务](../../backend/basic-agent/app/auth/personal.py) · [前端账号客户端](../../frontend/src/lib/apis/auth.ts) · [学习记录测试](../../backend/basic-agent/tools/test_auth_learning.py) |
| 修改完整版笔记本接入或跨服务账号操作 | [OpenNotebook 账号隔离设计](notebook-isolation-design-20261109.md) · [笔记本导航](../notebook/README.md) | [账号生命周期客户端](../../backend/basic-agent/app/auth/notebook_lifecycle.py) · [账号模式边界测试](../../backend/basic-agent/tests/test_auth_full_notebook_boundary.py) · [笔记本生命周期测试](../../backend/basic-agent/tools/test_notebook_lifecycle.py) |
| 部署账号模式并完成跨端验收 | [上线核对清单](release-checklist.md) · [HTTP 部署记录](../deployment/http-account-record.md) | [环境配置模板](../../backend/.env.auth.example) · [身份库初始化](../../backend/basic-agent/tools/init_auth_db.py) · [管理员创建](../../backend/basic-agent/tools/bootstrap_admin.py) |

TAgent 提供登录、课程和会话核验。账号模式对接独立部署的完整版 OpenNotebook。匿名模式可以使用本仓库的共享 Notebook Lite。 [笔记本接入说明](../notebook/README.md)
