#!/usr/bin/env bash
# Start the application (systemd when installed, nohup otherwise).
set -Eeuo pipefail
IFS=$'\n\t'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
# shellcheck source=scripts/common.sh
source "$SCRIPT_DIR/scripts/common.sh"

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
    echo "Usage: ./start.sh"
    exit 0
fi

load_env
require_installed
mkdir -p "$APP_DIR/logs" "$APP_DIR/run"

if is_systemd && unit_exists; then
    log_info "Starting ${SERVICE_NAME}.service..."
    systemctl start "$SERVICE_NAME"
else
    if [ -f "$APP_DIR/run/expense.pid" ]; then
        OLD_PID="$(cat "$APP_DIR/run/expense.pid" 2>/dev/null || true)"
        if [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
            log_ok "Application is already running (PID $OLD_PID)."
            exit 0
        fi
        rm -f "$APP_DIR/run/expense.pid"
    fi
    log_info "Starting gunicorn in the background..."
    nohup "$GUNICORN" config.wsgi:application \
        --chdir "$APP_DIR" \
        --bind "0.0.0.0:${PORT}" \
        --workers 3 \
        --timeout 120 \
        --access-logfile "$APP_DIR/logs/access.log" \
        --error-logfile "$APP_DIR/logs/error.log" \
        >>"$APP_DIR/logs/app.log" 2>&1 &
    echo "$!" >"$APP_DIR/run/expense.pid"
fi

if wait_health 30; then
    log_ok "Application is running on port ${PORT}."
else
    log_error "Health check failed. See $APP_DIR/logs/error.log"
    [ -f "$APP_DIR/logs/error.log" ] && tail -n 40 "$APP_DIR/logs/error.log" || true
    exit 1
fi
