#!/usr/bin/env bash
# Restart the application and wait for /health.
set -Eeuo pipefail
IFS=$'\n\t'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
# shellcheck source=scripts/common.sh
source "$SCRIPT_DIR/scripts/common.sh"

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
    echo "Usage: ./restart.sh"
    exit 0
fi

load_env
require_installed

if is_systemd && unit_exists; then
    log_info "Restarting ${SERVICE_NAME}.service..."
    systemctl restart "$SERVICE_NAME"
else
    "$APP_DIR/stop.sh"
    "$APP_DIR/start.sh"
fi

if wait_health 30; then
    log_ok "Application restarted on port ${PORT}."
else
    log_error "Health check failed after restart."
    exit 1
fi
