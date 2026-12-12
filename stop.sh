#!/usr/bin/env bash
# Stop the application gracefully.
set -Eeuo pipefail
IFS=$'\n\t'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
# shellcheck source=scripts/common.sh
source "$SCRIPT_DIR/scripts/common.sh"

FORCE=0
case "${1:-}" in
    -h|--help)
        echo "Usage: ./stop.sh [--force]"
        exit 0
        ;;
    --force)
        FORCE=1
        ;;
    "") ;;
    *)
        log_error "Unknown option: $1"
        exit 2
        ;;
esac

load_env

if is_systemd && unit_exists; then
    log_info "Stopping ${SERVICE_NAME}.service..."
    systemctl stop "$SERVICE_NAME"
    log_ok "Service stopped."
    exit 0
fi

PID_FILE="$APP_DIR/run/expense.pid"
if [ ! -f "$PID_FILE" ]; then
    log_ok "Application is not running (no PID file)."
    exit 0
fi
PID="$(cat "$PID_FILE" 2>/dev/null || true)"
if [ -z "$PID" ] || ! kill -0 "$PID" 2>/dev/null; then
    rm -f "$PID_FILE"
    log_ok "Application is not running."
    exit 0
fi

log_info "Stopping process $PID..."
kill -TERM "$PID" 2>/dev/null || true
i=0
while [ "$i" -lt 10 ] && kill -0 "$PID" 2>/dev/null; do
    sleep 1
    i=$((i + 1))
done
if kill -0 "$PID" 2>/dev/null; then
    if [ "$FORCE" -eq 1 ]; then
        log_warn "Process did not stop; sending SIGKILL."
        kill -KILL "$PID" 2>/dev/null || true
    else
        log_error "Process is still running. Use ./stop.sh --force"
        exit 1
    fi
fi
rm -f "$PID_FILE"
log_ok "Application stopped."
