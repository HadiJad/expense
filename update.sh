#!/usr/bin/env bash
# Update an existing installation from GitHub.
#
# Data safety rules:
#   - .env, db.sqlite3 and media/ (plus logs/ and backups/) are ignored by git;
#     the script verifies this and refuses to continue if any is tracked.
#   - A timestamped backup of the database, media and .env is created first.
#   - Tracked local modifications or local commits are never overwritten; the
#     script stops and asks you to commit/stash them instead.
#   - Updates are fast-forward only (no reset, no force-push, no history
#     rewrite). Database changes are applied only through Django migrations.
#   - On failure the backup is kept and the exact restore paths are printed.
set -Eeuo pipefail
IFS=$'\n\t'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
# shellcheck source=scripts/common.sh
source "$SCRIPT_DIR/scripts/common.sh"

usage() {
    cat <<'EOF'
Usage: sudo ./update.sh [options]

Options:
  --branch NAME    Git branch to deploy (default: current branch)
  --no-backup      Skip backing up db.sqlite3, media/ and .env
  --no-pull        Skip git fetch/merge (deploy the current checkout)
  --rebuild-venv   Recreate .venv before installing dependencies
  --reset-admin    Reset the admin password from ADMIN_PASSWORD in .env
  -h, --help       Show this help

By default the script fetches the latest origin branch, fast-forwards the
checkout, backs up data, installs dependencies, runs migrations, collects
static files, restarts the service and waits for /health. Recorded data in
db.sqlite3, media/ and .env is never overwritten or deleted by git.
EOF
}

NO_BACKUP=0
NO_PULL=0
REBUILD_VENV=0
RESET_ADMIN=0
BRANCH=""

while [ "$#" -gt 0 ]; do
    case "$1" in
        --branch)
            [ "$#" -ge 2 ] || { log_error "--branch requires a value"; exit 2; }
            BRANCH="$2"
            shift 2
            ;;
        --no-backup) NO_BACKUP=1; shift ;;
        --no-pull) NO_PULL=1; shift ;;
        --rebuild-venv) REBUILD_VENV=1; shift ;;
        --reset-admin) RESET_ADMIN=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) log_error "Unknown option: $1"; usage; exit 2 ;;
    esac
done

load_env
require_installed

# Restarting a system service requires root. Fail before changing the checkout.
if is_systemd && unit_exists && [ "$(id -u)" -ne 0 ]; then
    log_error "Root is required to restart ${SERVICE_NAME}.service."
    log_error "Run: sudo ./update.sh"
    exit 1
fi

mkdir -p "$APP_DIR/logs"
LOG_FILE="$APP_DIR/logs/update.log"
# shellcheck disable=SC2094
exec > >(tee -a "$LOG_FILE") 2>&1

TS="$(date +%Y%m%d-%H%M%S)"
BK="$APP_DIR/backups/$TS"
if [ -e "$BK" ]; then
    BK="${BK}-$$"
fi
BACKUP_CREATED=0
SERVICE_STOPPED=0
PREVIOUS_REVISION=""

on_error() {
    local code=$?
    trap - ERR
    log_error "Update failed (exit ${code})."
    if [ -n "$PREVIOUS_REVISION" ]; then
        log_error "Revision before update: $PREVIOUS_REVISION"
    fi
    if [ "$BACKUP_CREATED" -eq 1 ] && [ -d "$BK" ]; then
        log_error "Backup kept at: $BK"
        log_error "Restore db.sqlite3, media/ and .env from there only if you need to roll back."
    fi
    if [ "$SERVICE_STOPPED" -eq 1 ]; then
        log_error "The application service is stopped. Fix the error, then start it with:"
        if is_systemd && unit_exists; then
            log_error "  sudo systemctl start ${SERVICE_NAME}"
        else
            log_error "  ./start.sh"
        fi
    fi
    log_error "Check $APP_DIR/logs/error.log and $LOG_FILE for details."
    exit "$code"
}
trap on_error ERR

check_data_safety() {
    if ! git -C "$APP_DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        log_warn "Not a git checkout; skipping the data-ignore check."
        return 0
    fi
    local path
    for path in .env db.sqlite3 db.sqlite3-wal db.sqlite3-shm media/ logs/ backups/; do
        if ! git -C "$APP_DIR" check-ignore --no-index -q -- "$path"; then
            log_error "$path is not ignored by git; refusing to update so data cannot be overwritten."
            log_error "Add $path to .gitignore (or move it outside the repository) and retry."
            return 1
        fi
        if [ -n "$(git -C "$APP_DIR" ls-files -- "$path" | head -n 1)" ]; then
            log_error "$path is tracked by git; refusing to update so recorded data cannot be overwritten."
            log_error "Remove it from git tracking (git rm --cached ...) and keep a backup first."
            return 1
        fi
    done
}

create_backup() {
    if [ "$NO_BACKUP" -eq 1 ]; then
        log_warn "Skipping the data backup (--no-backup)."
        return 0
    fi

    umask 077
    mkdir -p "$BK/media"

    if [ -f "$APP_DIR/db.sqlite3" ]; then
        if "$VENV_PY" - "$APP_DIR/db.sqlite3" "$BK/db.sqlite3" <<'PY'
import sqlite3
import sys

source = sqlite3.connect(sys.argv[1])
target = sqlite3.connect(sys.argv[2])
try:
    source.backup(target)
finally:
    target.close()
    source.close()
PY
        then
            log_info "SQLite backup written with the online backup API."
        else
            rm -f "$BK/db.sqlite3"
            cp -a "$APP_DIR/db.sqlite3" "$BK/db.sqlite3"
            log_warn "SQLite online backup failed; copied the database file instead."
            local suffix
            for suffix in -wal -shm; do
                if [ -f "$APP_DIR/db.sqlite3$suffix" ]; then
                    cp -a "$APP_DIR/db.sqlite3$suffix" "$BK/db.sqlite3$suffix"
                fi
            done
        fi
    fi

    if [ -d "$APP_DIR/media" ]; then
        cp -a "$APP_DIR/media/." "$BK/media/"
    fi

    if [ -f "$APP_DIR/.env" ]; then
        cp -a "$APP_DIR/.env" "$BK/.env"
    fi

    chmod -R go-rwx "$BK" 2>/dev/null || true
    BACKUP_CREATED=1
    log_ok "Backup created: $BK"
}

update_from_git() {
    if [ "$NO_PULL" -eq 1 ]; then
        log_info "Skipping git update (--no-pull)."
        return 0
    fi
    if ! git -C "$APP_DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        log_error "Not a git checkout; cannot update from GitHub."
        log_error "Clone the repository, or use --no-pull to deploy the current checkout."
        return 1
    fi
    if ! git -C "$APP_DIR" remote get-url origin >/dev/null 2>&1; then
        log_error "No git remote 'origin'; cannot update from GitHub."
        return 1
    fi

    local current_branch
    if ! current_branch="$(git -C "$APP_DIR" symbolic-ref --quiet --short HEAD)"; then
        log_error "Detached HEAD; checkout a branch (for example main) before updating."
        return 1
    fi

    local branch="${BRANCH:-$current_branch}"
    if [ "$branch" != "$current_branch" ]; then
        log_error "--branch '$branch' differs from the checked out branch '$current_branch'."
        log_error "Checkout '$branch' first; update.sh never switches branches automatically."
        return 1
    fi

    if ! git -C "$APP_DIR" diff --quiet || ! git -C "$APP_DIR" diff --cached --quiet; then
        log_error "Tracked files have local modifications; refusing to update or overwrite them."
        log_error "Commit or stash your changes, then run ./update.sh again."
        return 1
    fi

    PREVIOUS_REVISION="$(git -C "$APP_DIR" rev-parse --short HEAD)"
    log_info "Fetching the latest changes from origin..."
    if ! GIT_TERMINAL_PROMPT=0 git -C "$APP_DIR" fetch --prune origin; then
        log_error "Could not fetch from origin. Check the network connection and Git access."
        return 1
    fi

    if ! git -C "$APP_DIR" rev-parse --verify --quiet "refs/remotes/origin/$branch^{commit}" >/dev/null; then
        log_error "Branch '$branch' does not exist on origin."
        return 1
    fi

    local current target
    current="$(git -C "$APP_DIR" rev-parse HEAD)"
    target="$(git -C "$APP_DIR" rev-parse "refs/remotes/origin/$branch")"

    if [ "$current" = "$target" ]; then
        log_ok "Already up to date: $branch @ $(git -C "$APP_DIR" rev-parse --short HEAD)."
        return 0
    fi

    if ! git -C "$APP_DIR" diff --quiet || ! git -C "$APP_DIR" diff --cached --quiet; then
        log_error "Tracked files changed during the update; refusing to overwrite them."
        return 1
    fi

    if ! git -C "$APP_DIR" merge-base --is-ancestor "$current" "$target"; then
        log_error "Branch '$branch' has diverged from origin/$branch (local commits)."
        log_error "Rebase or merge manually; update.sh never rewrites history."
        return 1
    fi

    log_info "Updating $branch: $(git -C "$APP_DIR" rev-parse --short "$current") -> $(git -C "$APP_DIR" rev-parse --short "$target")"
    git -C "$APP_DIR" merge --ff-only "$target"
    log_ok "Repository updated to $(git -C "$APP_DIR" rev-parse --short HEAD)."
}

rebuild_virtualenv() {
    local python_bin="${PYTHON_BIN:-python3}"
    if ! command -v "$python_bin" >/dev/null 2>&1; then
        log_error "Python 3 was not found; cannot rebuild the virtual environment."
        return 1
    fi
    log_info "Rebuilding the virtual environment..."
    rm -rf "$APP_DIR/.venv"
    if ! "$python_bin" -m venv "$APP_DIR/.venv"; then
        if [ -f "$APP_DIR/vendor/virtualenv.pyz" ]; then
            log_warn "python -m venv failed; trying vendor/virtualenv.pyz..."
            "$python_bin" "$APP_DIR/vendor/virtualenv.pyz" "$APP_DIR/.venv"
        else
            log_error "Could not create the virtual environment (install python3-venv)."
            return 1
        fi
    fi
    if [ ! -x "$VENV_PY" ]; then
        log_error "Virtual environment is missing $VENV_PY"
        return 1
    fi
    log_ok "Virtual environment recreated."
}

stop_application() {
    log_info "Stopping the application before database migrations..."
    if is_systemd && unit_exists; then
        systemctl stop "$SERVICE_NAME"
    else
        "$APP_DIR/stop.sh"
    fi
    SERVICE_STOPPED=1
}

start_application() {
    log_info "Starting the application..."
    SERVICE_STOPPED=0
    if is_systemd && unit_exists; then
        systemctl restart "$SERVICE_NAME"
    else
        "$APP_DIR/start.sh"
    fi
}

check_data_safety
create_backup
update_from_git

if [ "$REBUILD_VENV" -eq 1 ]; then
    rebuild_virtualenv
fi

install_requirements

stop_application

log_info "Applying database migrations (existing rows are preserved)..."
"$VENV_PY" "$APP_DIR/manage.py" migrate --noinput

if [ "$RESET_ADMIN" -eq 1 ]; then
    log_warn "Resetting the admin password from ADMIN_PASSWORD in .env (--reset-admin)."
    "$VENV_PY" "$APP_DIR/manage.py" ensure_admin
fi

log_info "Collecting static files..."
"$VENV_PY" "$APP_DIR/manage.py" collectstatic --noinput

start_application

if wait_health 30; then
    if [ "$BACKUP_CREATED" -eq 1 ]; then
        prune_backups 5
    fi
    log_ok "Update completed; the application is healthy on port ${PORT}."
    log_ok "Version: $(git -C "$APP_DIR" describe --tags --always 2>/dev/null || echo unknown)"
else
    log_error "Update finished but the health check failed."
    if [ "$BACKUP_CREATED" -eq 1 ]; then
        log_error "Backup: $BK"
    fi
    log_error "Check $APP_DIR/logs/error.log; restore the backup only if data was affected."
    exit 1
fi
