#!/usr/bin/env bash
# 停止 TAgent 教学平台（macOS：在访达里双击本文件即可运行）。
#
# 停 basic-agent (5001)、frontend (5173)，以及启动脚本拉起的 Lite 笔记本页面 (8502)。
# 只停主前后端，保留 Lite 笔记本页面：./stop.command --keep-notebook
#
# 双击没反应？先 chmod +x stop.command，详见 start.command 里的说明。
#
# 放在项目根目录或 backend 目录里都能用。

HERE="$(cd "$(dirname "$0")" && pwd)"

SH="$HERE/backend/scripts/stop.sh"
if [ ! -f "$SH" ]; then
    SH="$HERE/scripts/stop.sh"
fi

if [ ! -f "$SH" ]; then
    printf '[错误] 在 %s 下找不到 backend/scripts/stop.sh 或 scripts/stop.sh。\n' "$HERE"
    printf '请把本文件放在项目根目录或 backend 目录。\n\n'
    printf '按回车键关闭本窗口...'
    read -r _
    exit 1
fi

bash "$SH" "$@"
RC=$?

printf '\n按回车键关闭本窗口...'
read -r _
exit $RC
