# OpenNotebook 配色

[返回 Notebook Lite](README.md)

[`space.css`](../../notebook-lite/theme/space.css) 提供 OpenNotebook 工作区使用的 TAgent 配色。可将它追加到 OpenNotebook 前端的全局 CSS 后重新构建。已有独立 Next.js 产物时，也可以在项目根目录执行以下命令以更新构建样式。

```sh
python3 notebook-lite/theme/apply-space-theme.py 'notebook-lite/frontend/.next/standalone/.next'
```

脚本会更新样式文件名和构建引用，让浏览器重新获取主题。重新构建后需要再次应用。官方 Docker 镜像仍自带原主题，部署时需要使用包含此样式的前端构建。
