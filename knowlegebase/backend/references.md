# 参考文献

出题、答疑和论文批改会检索本地教材及参考文献。服务默认从 `backend/basic-agent/references/` 加载论文，清单收录《系统仿真学报》上与课程相关的 14 篇文章。 [后端开发导航](README.md) · [教材](../../backend/basic-agent/book1.md) · [论文清单](../../backend/basic-agent/references/manifest.json)

## 全文不进仓库

仓库是公开的，期刊论文版权在期刊（官网写的是「版权所有 © 北京仿真中心 中国仿真学会」），
不能转载。所以仓库里**只有篇目清单**，全文在每个人自己的电脑上：

- **一键启动会自动下载**：`start.sh` / `start.ps1` 启动 basic-agent 之前运行
  `tools/fetch_references.py`，从期刊官网把还没有的论文下载到 `backend/basic-agent/references/`，并把 PDF 里的文字抽成同名 `.md`。
  已经有的直接跳过，所以只有第一次要等（14 篇约 23MB，4 篇并发约半分钟）。连不上期刊官网时十秒内放弃、照常启动，下次启动再补。
- 也可以进入 `backend/basic-agent/` 手动执行 `uv run python tools/fetch_references.py`。 [下载工具](../../backend/basic-agent/tools/fetch_references.py)
- Git 只跟踪 `references/manifest.json`，下载及抽取的论文文件保留在本机。 [忽略规则](../../backend/basic-agent/.gitignore)

## 表格和公式怎么处理

- **官网有网页版全文的**（`manifest.json` 里填了 `html`，目前是 2022 年以后的 3 篇）：用网页版。表格转成行列整齐的
  Markdown 表格，公式转成 LaTeX（行内 `\(…\)`、单独成行 `\[…\]`），图只留图题。
- **只有 PDF 的**：PDF 里表格的行列、公式的上下标都抽不回来，所以表格换成一行
  「（原文表 N：表题，涉及：表里出现的中文项目名称，数据见原文）」，成串的公式碎片去掉，图题单独成段。
  数字不留——拆开以后对不上行列，留着会误导。
- 抽取规则一升级（`app/rag/references.py` 的 `EXTRACT_VERSION`），下次启动时用本机已有的 PDF / 网页重新抽，不重新下载。

## 加论文

- **期刊上的**：在 `manifest.json` 里照格式加一项（`key` 用英文和连字符，`pdf` 是官网「PDF」按钮的地址；
  官网有「RichHTML」网页版的，把它的地址填进 `html`），
  下次启动自动下载。这一项会进仓库，别人拉代码后启动也会下到。
- **手头的 PDF / 文字稿**：把 `.pdf`、`.md` 或 `.txt` 放进 `backend/basic-agent/references/`。PDF 会在下次启动时抽成 `.md`；
  `.md` 第一行写 `# 题目`、第二段写 `> 来源：……` 会被当成题目和出处，没写就用文件名。只在你自己电脑上生效。

加了或改了论文，下次启动时只给新内容算向量（加一篇不到 1 秒），没变的内容直接复用。
