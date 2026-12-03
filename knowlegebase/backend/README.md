# 后端开发

[知识库首页](../README.md)

| 任务 | 先读 | 代码与测试入口 |
| --- | --- | --- |
| 修改答疑、模型路由或流式响应 | [架构导航](../architecture/README.md) | [Agent 路由](../../backend/basic-agent/app/api/agent.py) · [OpenAI 兼容路由](../../backend/basic-agent/app/api/openai_compat.py) · [Agent 图](../../backend/basic-agent/app/agent/graphs/) · [模型路由测试](../../backend/basic-agent/tests/test_exam_model_routing.py) |
| 修改出题、整卷、闪卡或论文批改 | [论文批改原始设计](essay-grading-design.md) · [前端范例格式](../frontend/essay-samples.md) | [测评及论文接口](../../backend/basic-agent/app/api/exam.py) · [论文批改服务](../../backend/basic-agent/app/service/essay_service.py) · [论文批改测试](../../backend/basic-agent/tests/test_essay_service.py) · [整卷持久化测试](../../backend/basic-agent/tests/test_exam_persistence.py) |
| 更新教材、参考文献、向量检索或引用 | [参考文献维护](references.md) · [Notebook Lite](../notebook/README.md) | [配置](../../backend/basic-agent/app/config.py) · [检索](../../backend/basic-agent/app/rag/) · [参考文献测试](../../backend/basic-agent/tests/test_references.py) · [引用测试](../../backend/basic-agent/tests/test_citations.py) |
| 修改学习记录、反馈或学情后台 | [数据库选型](../testing/database-selection.md) · [账号与课程](../accounts/README.md) | [提交反馈](../../backend/basic-agent/app/api/feedback.py) · [学情及反馈管理](../../backend/basic-agent/app/api/learning_admin.py) · [学习记录仓储](../../backend/basic-agent/app/repository/learning_store.py) · [学习记录测试](../../backend/basic-agent/tests/test_learning_store.py) · [后台接口测试](../../backend/basic-agent/tests/test_admin_backend.py) |
| 修改后台模型或知识库配置 | [架构导航](../architecture/README.md) · [参考文献维护](references.md) | [模型登记接口](../../backend/basic-agent/app/api/admin.py) · [知识库管理接口](../../backend/basic-agent/app/api/knowledge_admin.py) · [后台接口测试](../../backend/basic-agent/tests/test_admin_backend.py) |

本地教材位于 `backend/basic-agent/book1.md`，参考文献默认位于同级的 `references/`。如通过 `TAGENT_REFERENCES_DIR` 配置了其他论文目录，一键启动的下载步骤仍使用默认位置。从 `backend/basic-agent` 运行 `uv run python -m tools.fetch_references --dir /path/to/references` 可向实际使用的目录下载或在其中抽取全文。请把示例路径换成 `TAGENT_REFERENCES_DIR` 指向的已存在目录，按清单下载时将 `manifest.json` 放在其中。 [教材](../../backend/basic-agent/book1.md) · [论文清单](../../backend/basic-agent/references/manifest.json) · [下载工具](../../backend/basic-agent/tools/fetch_references.py)
