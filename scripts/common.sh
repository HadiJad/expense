#!/usr/bin/env bash
# Shared helpers for install/start/stop/restart/update/uninstall.
# This file is sourced; callers enable strict mode.

APP_DIR="${EXPENSE_APP_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)}"
SERVICE_NAME="${SERVICE_NAME:-expense}"
DEFAULT_PORT="${DEFAULT_PORT:-8002}"
PORT="${PORT:-$DEFAULT_PORT}"
ENV_FILE="$APP_DIR/.env"
VENV_PY="$APP_DIR/.venv/bin/python"
GUNICORN="$APP_DIR/.venv/bin/gunicorn"

log_info() { printf '[INFO] %s\n' "$*"; }
log_ok() { printf '[OK]   %s\n' "$*"; }
log_warn() { printf '[WARN] %s\n' "$*"; }
log_error() { printf '[ERROR] %s\n' "$*" >&2; }

load_env() {
    if [ -f "$ENV_FILE" ]; then
        set -a
        # shellcheck disable=SC1090
        . "$ENV_FILE"
        set +a
    fi
    PORT="${PORT:-$DEFAULT_PORT}"
}

is_systemd() {
    [ -d /run/systemd/system ] && command -v systemctl >/dev/null 2>&1
}

unit_exists() {
    [ -f "/etc/systemd/system/${SERVICE_NAME}.service" ]
}

require_installed() {
    if [ ! -x "$VENV_PY" ] || [ ! -f "$APP_DIR/manage.py" ]; then
        log_error "Project is not installed. Run ./install.sh first."
        exit 1
    fi
}

health_check() {
    local url="http://127.0.0.1:${PORT}/health"
    if command -v curl >/dev/null 2>&1; then
        curl -fsS --max-time 2 "$url" >/dev/null 2>&1
        return $?
    fi
    if command -v wget >/dev/null 2>&1; then
        wget -q -T 2 -O /dev/null "$url" >/dev/null 2>&1
        return $?
    fi
    "$VENV_PY" - "$url" <<'PY' >/dev/null 2>&1
import sys, urllib.request
urllib.request.urlopen(sys.argv[1], timeout=2).read()
PY
}

wait_health() {
    local timeout="${1:-30}"
    local i=0
    while [ "$i" -lt "$timeout" ]; do
        if health_check; then
            return 0
        fi
        sleep 1
        i=$((i + 1))
    done
    return 1
}

install_requirements() {
    local -a find_links=()
    local dir
    if [ -d "$APP_DIR/wheels" ]; then
        while IFS= read -r dir; do
            find_links+=("--find-links" "$dir")
        done < <(find "$APP_DIR/wheels" -maxdepth 2 -type d 2>/dev/null | sort)
    fi

    # Best effort: refresh pip from local wheels, then online.
    "$VENV_PY" -m pip install --upgrade pip --no-index "${find_links[@]+"${find_links[@]}"}" >/dev/null 2>&1 \
        || "$VENV_PY" -m pip install --upgrade pip >/dev/null 2>&1 \
        || true

    log_info "Installing Python dependencies (offline wheels first)..."
    if "$VENV_PY" -m pip install --no-index "${find_links[@]+"${find_links[@]}"}" -r "$APP_DIR/requirements.txt"; then
        return 0
    fi
    log_warn "Offline dependency install failed; retrying with the package index..."
    if "$VENV_PY" -m pip install -r "$APP_DIR/requirements.txt"; then
        return 0
    fi
    log_error "Dependency installation failed."
    log_error "For offline installs, build matching wheels on this machine:"
    log_error "  bash scripts/build_wheels.sh"
    return 1
}

prune_backups() {
    local keep="${1:-5}"
    [ -d "$APP_DIR/backups" ] || return 0
    # Keep the newest N backup directories.
    find "$APP_DIR/backups" -mindepth 1 -maxdepth 1 -type d -printf '%T@ %p\n' 2>/dev/null \
        | sort -rn \
        | awk -v keep="$keep" 'NR > keep {print $2}' \
        | while IFS= read -r old; do
            [ -n "$old" ] && rm -rf "$old"
        done
}
