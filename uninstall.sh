#!/usr/bin/env bash
# Remove the application, its systemd service and optional autostart rules.
# The script re-executes itself from /tmp so it can delete its own directory.
set -Eeuo pipefail
IFS=$'\n\t'

BOOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
if [ "${EXPENSE_UNINSTALL_REEXEC:-0}" != "1" ]; then
    APP_DIR="${EXPENSE_APP_DIR:-$BOOT_DIR}"
    TMP_SCRIPT="$(mktemp /tmp/expense-uninstall.XXXXXX.sh)"
    cp "$BOOT_DIR/uninstall.sh" "$TMP_SCRIPT"
    chmod +x "$TMP_SCRIPT"
    EXPENSE_UNINSTALL_REEXEC=1 EXPENSE_APP_DIR="$APP_DIR" exec "$TMP_SCRIPT" "$@"
fi

# Re-executed copy: load helpers from the real project directory.
APP_DIR="${EXPENSE_APP_DIR:?missing EXPENSE_APP_DIR}"
# shellcheck source=scripts/common.sh
source "$APP_DIR/scripts/common.sh"
SELF_TMP="$0"
trap 'rm -f "$SELF_TMP"' EXIT

usage() {
    cat <<'EOF'
Usage: ./uninstall.sh [options]

Options:
  --yes          Do not ask for confirmation
  --keep-data    Move db.sqlite3, media/ and backups/ to a safe location
  -h, --help     Show this help
EOF
}

ASSUME_YES=0
KEEP_DATA=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --yes) ASSUME_YES=1; shift ;;
        --keep-data) KEEP_DATA=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) log_error "Unknown option: $1"; usage; exit 2 ;;
    esac
done

load_env

if [ "$APP_DIR" = "/" ] || [ -z "$APP_DIR" ] || [ ! -f "$APP_DIR/manage.py" ]; then
    log_error "Refusing to uninstall: '$APP_DIR' does not look like this project."
    exit 1
fi

if unit_exists && [ "$(id -u)" -ne 0 ]; then
    log_error "Root is required to remove the systemd unit."
    log_error "Run: sudo ./uninstall.sh --yes"
    exit 1
fi

if [ "$ASSUME_YES" -eq 0 ]; then
    printf '%s\n' "This will remove:"
    printf '  - %s\n' "$APP_DIR"
    printf '  - %s.service (if installed)\n' "$SERVICE_NAME"
    printf '  - the firewall rule for port %s (if added)\n' "$PORT"
    printf '  - the @reboot cron entry (if added)\n'
    if [ "$KEEP_DATA" -eq 1 ]; then
        printf '%s\n' "Database, media and backups will be moved to a backup directory."
    else
        printf '%s\n' "Database, media and backups will be DELETED."
    fi
    printf 'Type YES to continue: '
    read -r ANSWER
    if [ "$ANSWER" != "YES" ]; then
        log_info "Uninstall cancelled."
        exit 1
    fi
fi

if is_systemd && unit_exists; then
    log_info "Stopping and disabling ${SERVICE_NAME}.service..."
    systemctl stop "$SERVICE_NAME" 2>/dev/null || true
    systemctl disable "$SERVICE_NAME" 2>/dev/null || true
    rm -f "/etc/systemd/system/${SERVICE_NAME}.service"
    systemctl daemon-reload || true
    systemctl reset-failed "$SERVICE_NAME" 2>/dev/null || true
fi

PID_FILE="$APP_DIR/run/expense.pid"
if [ -f "$PID_FILE" ]; then
    PID="$(cat "$PID_FILE" 2>/dev/null || true)"
    if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
        log_info "Stopping process $PID..."
        kill -TERM "$PID" 2>/dev/null || true
        sleep 2
        kill -KILL "$PID" 2>/dev/null || true
    fi
    rm -f "$PID_FILE"
fi

if command -v ufw >/dev/null 2>&1 && ufw status 2>/dev/null | grep -q "Status: active"; then
    log_info "Removing ufw rule for ${PORT}/tcp..."
    ufw delete allow "${PORT}/tcp" >/dev/null 2>&1 || true
elif command -v firewall-cmd >/dev/null 2>&1 && firewall-cmd --state >/dev/null 2>&1; then
    log_info "Removing firewalld rule for ${PORT}/tcp..."
    firewall-cmd --permanent --remove-port="${PORT}/tcp" >/dev/null 2>&1 || true
    firewall-cmd --reload >/dev/null 2>&1 || true
fi

if command -v crontab >/dev/null 2>&1; then
    CURRENT_CRON="$(crontab -l 2>/dev/null || true)"
    if printf '%s\n' "$CURRENT_CRON" | grep -q "# expense-autostart"; then
        log_info "Removing @reboot cron entry..."
        printf '%s\n' "$CURRENT_CRON" | grep -v "# expense-autostart" | crontab - 2>/dev/null || true
    fi
fi

if [ "$KEEP_DATA" -eq 1 ]; then
    TS="$(date +%Y%m%d-%H%M%S)"
    if [ -w /var/backups ] || [ "$(id -u)" -eq 0 ]; then
        DEST="/var/backups/expense-${TS}"
    else
        DEST="$HOME/expense-backup-${TS}"
    fi
    mkdir -p "$DEST"
    [ -f "$APP_DIR/db.sqlite3" ] && cp -a "$APP_DIR/db.sqlite3" "$DEST/" || true
    [ -d "$APP_DIR/media" ] && cp -a "$APP_DIR/media" "$DEST/" || true
    [ -d "$APP_DIR/backups" ] && cp -a "$APP_DIR/backups" "$DEST/" || true
    log_ok "Data preserved at: $DEST"
fi

cd /
log_info "Removing $APP_DIR ..."
rm -rf "$APP_DIR"
log_ok "Uninstall completed. The service, port rule and project files are gone."
