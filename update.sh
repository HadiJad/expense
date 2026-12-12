#!/usr/bin/env bash
# Update an existing installation: backup, pull, dependencies, migrate,
# collectstatic, restart, health check.
set -Eeuo pipefail
IFS=$'\n\t'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
# shellcheck source=scripts/common.sh
source "$SCRIPT_DIR/scripts/common.sh"

usage() {
    cat <<'EOF'
Usage: ./update.sh [options]

Options:
  --no-backup    Skip backing up db.sqlite3 and media/
  --no-pull      Skip git pull (deploy an already-updated checkout)
  -h, --help     Show this help
EOF
}

NO_BACKUP=0
NO_PULL=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --no-backup) NO_BACKUP=1; shift ;;
        --no-pull) NO_PULL=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) log_error "Unknown option: $1"; usage; exit 2 ;;
    esac
done

load_env
require_installed

if [ "$NO_BACKUP" -eq 0 ]; then
    TS="$(date +%Y%m%d-%H%M%S)"
    BK="$APP_DIR/backups/$TS"
    mkdir -p "$BK/media"
    if [ -f "$APP_DIR/db.sqlite3" ]; then
        cp -a "$APP_DIR/db.sqlite3" "$BK/db.sqlite3"
    fi
    if [ -d "$APP_DIR/media" ]; then
        cp -a "$APP_DIR/media/." "$BK/media/" 2>/dev/null || true
    fi
    log_ok "Backup created: $BK"
    prune_backups 5
fi

if [ "$NO_PULL" -eq 0 ] && [ -d "$APP_DIR/.git" ]; then
    if git -C "$APP_DIR" remote get-url origin >/dev/null 2>&1; then
        log_info "Pulling the latest changes (fast-forward only)..."
        git -C "$APP_DIR" pull --ff-only
    else
        log_warn "No git remote 'origin'; skipping pull."
    fi
fi

install_requirements

log_info "Applying database migrations..."
"$VENV_PY" "$APP_DIR/manage.py" migrate --noinput

log_info "Collecting static files..."
"$VENV_PY" "$APP_DIR/manage.py" collectstatic --noinput

log_info "Restarting the application..."
if is_systemd && unit_exists; then
    systemctl restart "$SERVICE_NAME"
else
    "$APP_DIR/stop.sh" || true
    "$APP_DIR/start.sh"
fi

if wait_health 30; then
    log_ok "Update completed; the application is healthy on port ${PORT}."
else
    log_error "Update finished but the health check failed."
    log_error "Check $APP_DIR/logs/error.log and restore the backup if needed."
    exit 1
fi
