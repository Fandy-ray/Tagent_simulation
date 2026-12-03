#!/usr/bin/env bash
# 卸载 TAgent 教学平台的 systemd 服务。
#
# 只处理 /etc/systemd/system 下的 TAgent 单元，保留代码、依赖、密钥和笔记数据。
#
#   sudo ./uninstall.sh                停止 + 禁用 + 删除单元
#   sudo ./uninstall.sh --stop-only    只停不删（保留开机自启配置）

set -uo pipefail

STOP_ONLY=0
while [ $# -gt 0 ]; do
    case "$1" in
        --stop-only)     STOP_ONLY=1 ;;
        -h|--help)      sed -n '2,7p' "$0"; exit 0 ;;
        *) printf '未知参数: %s\n' "$1" >&2; exit 1 ;;
    esac
    shift
done

UNIT_DIR='/etc/systemd/system'
step() { printf '\n==> %s\n' "$1"; }
ok()   { printf '    %s\n' "$1"; }
warn() { printf '    [!] %s\n' "$1"; }

command -v systemctl >/dev/null 2>&1 || { printf '\n[错误] 没有 systemctl。\n\n' >&2; exit 1; }
[ "$(id -u)" -eq 0 ] || { printf '\n[错误] 需要 root：sudo %s\n\n' "$0" >&2; exit 1; }

# 先停前端再停后端：反过来的话前端会有一小段时间对着已死的后端刷 502 日志
UNITS='tagent-frontend.service tagent-basic-agent.service tagent-notebook.service'
FAILED=0

step '停止服务'
for u in $UNITS; do
    if [ ! -f "$UNIT_DIR/$u" ] && [ ! -L "$UNIT_DIR/$u" ]; then
        continue
    fi
    if ! systemctl stop "$u"; then
        warn "$u : 停止失败，保留单元"
        FAILED=1
        continue
    fi
    ok "$u : 已停止"
    if [ "$STOP_ONLY" = "0" ]; then
        if systemctl disable "$u" && rm -f "$UNIT_DIR/$u"; then
            ok "已删除 $UNIT_DIR/$u"
        else
            warn "$u : 禁用或删除失败"
            FAILED=1
        fi
    fi
done

if [ "$STOP_ONLY" = "1" ]; then
    printf '\n--stop-only：单元保留，开机仍会自启。要彻底卸载请去掉该参数重跑。\n\n'
    exit "$FAILED"
fi

systemctl daemon-reload || FAILED=1
if [ "$FAILED" != "0" ]; then
    printf '\n有单元未能卸载，请检查上述错误后重试。\n'
    exit "$FAILED"
fi

printf '\n卸载完成。代码、依赖、.env.runtime 密钥、笔记数据都原样保留。\n'
printf '想手动跑：cd 项目根目录 && bash backend/scripts/start.sh\n\n'
