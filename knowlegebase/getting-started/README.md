# 快速开始

[返回知识库](../README.md)

| 需要做的事 | 文档 |
| --- | --- |
| 准备环境、首次启动、登记模型 | [项目总览与运行指南](overview.md) |
| 按步骤启动并检查端口 | [启动说明](启动说明.txt) |
| 安装常驻服务 | [部署与运维](../deployment/README.md) |
| 进入代码前了解组件关系 | [当前架构](../architecture/README.md) |

## 实际入口

- macOS 使用项目根目录的 [start.command](../../start.command)。
- Windows 使用项目根目录的 [start.bat](../../start.bat)。
- Linux 和终端入口为 [backend/scripts/start.sh](../../backend/scripts/start.sh)。
- 教学界面位于 [frontend/](../../frontend/)，精简笔记本界面位于 [notebook-lite/frontend/](../../notebook-lite/frontend/)。

本节命令默认从项目根目录执行，进入子目录的命令会显式写出 `cd`。

## 应用内教学资料

下面列出应用使用的资料与教材配套文件，入口用于查找实际资源和调用位置。

| 资料 | 文件 | 调用位置 |
| --- | --- | --- |
| RAG 教材 | [book1.md](../../backend/basic-agent/book1.md)（运行时加载）；[book1.txt](../../backend/basic-agent/book1.txt)（配套文本，默认配置不加载） | [默认知识库配置](../../backend/basic-agent/app/config.py) |
| 论文篇目清单 | [manifest.json](../../backend/basic-agent/references/manifest.json) | [参考文献维护](../backend/references.md) |
| 论文助手范文 | [排队论与银行窗口](../../frontend/src/lib/samples/01-排队论与银行窗口.txt) | [范文加载器](../../frontend/src/lib/data/samples.ts) |
| 航天学习参考资料 | [USGS Circular 1525](../../frontend/static/resources/usgs-circular-1525.pdf) | [学习助手页面](../../frontend/src/routes/space-assistant/+page.svelte) |
