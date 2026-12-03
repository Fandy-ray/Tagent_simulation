# TAgent 开发知识库

从任务对应的领域入口进入，再按说明定位当前代码。各级 README 提供下一层路由，历史记录保留日期和适用背景。

| 开发任务 | 入口 | 主要内容 |
| --- | --- | --- |
| 首次运行、配置模型、认识目录 | [快速开始](getting-started/README.md) | 启动说明、环境准备、项目总览 |
| 理解模块和请求链路 | [架构](architecture/README.md) | 当前组件、分层边界、代码入口 |
| 修改检索、模型和批改后端 | [后端开发](backend/README.md) | Flask / LangGraph、参考文献、批改设计 |
| 修改教学界面和范例 | [前端开发](frontend/README.md) | SvelteKit、API 代理、范文格式 |
| 修改精简笔记本和配色 | [Notebook Lite](notebook/README.md) | Next.js、来源组件、主题脚本 |
| 修改账号、课程和完整笔记本对接 | [账号与权限](accounts/README.md) | 身份边界、账号生命周期、上线核对 |
| 安装服务、切换部署方式 | [部署与运维](deployment/README.md) | Linux、macOS、Windows、部署记录 |
| 验证功能、定位性能问题 | [测试与性能](testing/README.md) | 测试命令、验收记录、压测证据 |
| 追溯旧架构和变更原因 | [历史记录](history/README.md) | 旧版手册、升级轮次、汇报、协作约定 |

## 资料维护

新增文档放入相应领域目录，并在该层 README 添加用途和链接。新的子目录也提供 README，并由上层索引链接。

运行命令注明工作目录，源码引用使用相对链接。图片和附件与所属文档一起管理，记录测试结果时保留日期和环境。

文档迁移时同步更新 Markdown 链接、脚本提示和部署模板的文档地址。历史方案通过归档提示链接到当前领域入口。
