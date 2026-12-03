#!/usr/bin/env bash
# 卸载 TAgent 教学平台的 launchd 服务（macOS）。
#
# 只处理当前用户的 TAgent LaunchAgent，保留代码、依赖、密钥和笔记数据。
#
#   ./uninstall.sh                  停止 + 卸载 + 删除 plist
#   ./uninstall.sh --stop-only      只停不删（保留登录自启配置）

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

AGENT_DIR="$HOME/Library/LaunchAgents"
DOMAIN="gui/$(id -u)"

step() { printf '\n==> %s\n' "$1"; }
ok()   { printf '    %s\n' "$1"; }
warn() { printf '    [!] %s\n' "$1"; }

[ "$(uname -s)" = "Darwin" ] || { printf '\n[错误] 本脚本只用于 macOS。\n\n' >&2; exit 1; }

# 先停前端再停后端，最后清理旧版 job。
LABELS='com.tagent.frontend com.tagent.basic-agent com.tagent.notebook'
FAILED=0

step '停止并卸载 job'
for label in $LABELS; do
    if launchctl print "$DOMAIN/$label" >/dev/null 2>&1; then
        # bootout 会先 SIGTERM 再 SIGKILL，KeepAlive 也不会把它拉回来
        if ! launchctl bootout "$DOMAIN/$label" >/dev/null 2>&1 && [ -f "$AGENT_DIR/$label.plist" ]; then
            launchctl unload "$AGENT_DIR/$label.plist" >/dev/null 2>&1 || true
        fi
        # bootout 是异步的：确认真的退干净了再说"已卸载"，否则紧接着重装会失败
        waited=0
        while launchctl print "$DOMAIN/$label" >/dev/null 2>&1 && [ "$waited" -lt 20 ]; do
            sleep 1
            waited=$((waited + 1))
        done
        if launchctl print "$DOMAIN/$label" >/dev/null 2>&1; then
            warn "$label : 停止失败，保留 plist。请检查 launchctl print ${DOMAIN}/${label}"
            FAILED=1
            continue
        fi
        ok "$label : 已卸载"
    else
        warn "$label : 未加载，跳过"
    fi
    if [ "$STOP_ONLY" = "0" ] && { [ -f "$AGENT_DIR/$label.plist" ] || [ -L "$AGENT_DIR/$label.plist" ]; }; then
        if rm -f "$AGENT_DIR/$label.plist"; then
            ok "已删除 $AGENT_DIR/$label.plist"
        else
            warn "$label : 删除 plist 失败"
            FAILED=1
        fi
    fi
done

if [ "$STOP_ONLY" = "1" ]; then
    printf '\n--stop-only：plist 保留，下次登录仍会自启。要彻底卸载请去掉该参数重跑。\n\n'
    exit "$FAILED"
fi

step '检查端口'
for p in 5001 5173; do
    if lsof -nP -iTCP:"$p" -sTCP:LISTEN >/dev/null 2>&1; then
        warn "端口 $p 仍被占用（可能是手动跑的 start.command）。本脚本不结束未确认的进程："
        warn "    lsof -nP -iTCP:$p -sTCP:LISTEN"
    else
        ok "端口 $p 已释放"
    fi
done

if [ "$FAILED" != "0" ]; then
    printf '\n有 job 未能卸载，请检查上述错误后重试。\n'
    exit "$FAILED"
fi
printf '\n卸载完成。代码、依赖、.env.runtime 密钥、笔记数据都原样保留。\n'
printf '想手动跑：双击 start.command，或 bash backend/scripts/start.sh\n\n'
