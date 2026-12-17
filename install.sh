#!/usr/bin/env bash
# Install the accounting assistant on this server.
# English output only. Safe to run again: the virtualenv is recreated and
# database/media files are preserved.
set -Eeuo pipefail
IFS=$'\n\t'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
# shellcheck source=scripts/common.sh
source "$SCRIPT_DIR/scripts/common.sh"

usage() {
    cat <<'EOF'
Usage: sudo ./install.sh [options]

Options:
  --port PORT        Listen port (default: 8002)
  --user USER        Run the service as USER (default: sudo user)
  --no-systemd       Do not install a systemd unit; use nohup + @reboot cron
  --no-firewall      Do not open the port in ufw/firewalld
  --reset-admin      Accepted for compatibility (install always ensures admin)
  -h, --help         Show this help

Examples:
  sudo ./install.sh
  sudo ./install.sh --port 8002
  ./install.sh --no-systemd
EOF
}

PORT_FLAG=""
NO_SYSTEMD=0
NO_FIREWALL=0
APP_USER="${APP_USER:-${SUDO_USER:-$(id -un)}}"

while [ "$#" -gt 0 ]; do
    case "$1" in
        --port)
            [ "$#" -ge 2 ] || { log_error "--port requires a value"; exit 2; }
            PORT_FLAG="$2"
            shift 2
            ;;
        --user)
            [ "$#" -ge 2 ] || { log_error "--user requires a value"; exit 2; }
            APP_USER="$2"
            shift 2
            ;;
        --no-systemd)
            NO_SYSTEMD=1
            shift
            ;;
        --no-firewall)
            NO_FIREWALL=1
            shift
            ;;
        --reset-admin)
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            log_error "Unknown option: $1"
            usage
            exit 2
            ;;
    esac
done

if [ -n "$PORT_FLAG" ]; then
    PORT="$PORT_FLAG"
fi

if [ ! -f "$APP_DIR/manage.py" ]; then
    log_error "manage.py was not found in $APP_DIR"
    exit 1
fi

if [ "$(id -u)" -ne 0 ] && [ "$NO_SYSTEMD" -eq 0 ]; then
    log_error "Root is required to install the systemd service."
    log_error "Run: sudo ./install.sh"
    log_error "Or use: ./install.sh --no-systemd"
    exit 1
fi

if ! id "$APP_USER" >/dev/null 2>&1; then
    log_error "User '$APP_USER' does not exist."
    exit 1
fi
APP_GROUP="$(id -gn "$APP_USER")"

mkdir -p "$APP_DIR/logs"
LOG_FILE="$APP_DIR/logs/install.log"
# shellcheck disable=SC2094
exec > >(tee -a "$LOG_FILE") 2>&1

log_info "Project directory: $APP_DIR"
log_info "Service name: $SERVICE_NAME"
log_info "Port: $PORT"
log_info "Run as user: $APP_USER"
case "$APP_DIR" in
    /root/*)
        log_warn "The project is under /root; the service user may not be able to read it."
        log_warn "Prefer a location such as /opt/expense."
        ;;
esac

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    log_error "Python 3 was not found. Install Python 3.10+ first."
    exit 1
fi
if ! "$PYTHON_BIN" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
    log_error "Python 3.10 or newer is required."
    "$PYTHON_BIN" --version || true
    exit 1
fi
ARCH="$(uname -m)"
PYVER="$("$PYTHON_BIN" -c 'import platform; print(platform.python_version())')"
log_info "Architecture: $ARCH, Python: $PYVER"

if [ -e "$APP_DIR/.venv" ]; then
    log_info "Removing existing virtual environment..."
    rm -rf "$APP_DIR/.venv"
fi

log_info "Creating a new virtual environment..."
if ! "$PYTHON_BIN" -m venv "$APP_DIR/.venv"; then
    log_warn "python -m venv failed; trying vendor/virtualenv.pyz..."
    if [ -f "$APP_DIR/vendor/virtualenv.pyz" ]; then
        "$PYTHON_BIN" "$APP_DIR/vendor/virtualenv.pyz" "$APP_DIR/.venv"
    else
        log_error "Could not create a virtual environment."
        log_error "On Debian/Ubuntu install the venv package, for example:"
        log_error "  apt install python3-venv"
        exit 1
    fi
fi

if [ ! -x "$VENV_PY" ]; then
    log_error "Virtual environment is missing $VENV_PY"
    exit 1
fi

install_requirements

SERVER_IP="$(hostname -I 2>/dev/null | awk '{print $1}' || true)"
if [ -z "$SERVER_IP" ] && command -v ip >/dev/null 2>&1; then
    SERVER_IP="$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for (i=1;i<=NF;i++) if ($i=="src") {print $(i+1); exit}}' || true)"
fi
SERVER_HOST="$(hostname 2>/dev/null || true)"

ENV_CREATED=0
if [ -f "$ENV_FILE" ]; then
    log_info "Using existing .env file."
    load_env
    if [ "${DEBUG:-0}" != "0" ]; then
        log_warn "DEBUG is not 0; forcing DEBUG=0 in .env for production."
        sed -i 's/^DEBUG=.*/DEBUG=0/' "$ENV_FILE"
        load_env
    fi
    if [ -n "$PORT_FLAG" ] && [ "$PORT" != "$PORT_FLAG" ]; then
        log_warn "Existing .env keeps PORT=$PORT; edit it to change the port."
        PORT="$PORT"
    fi
else
    log_info "Generating .env file..."
    SECRET="$("$PYTHON_BIN" -c 'import secrets; print(secrets.token_urlsafe(48))')"

    ALLOWED="localhost,127.0.0.1"
    ORIGINS="http://localhost:${PORT},http://127.0.0.1:${PORT}"
    if [ -n "$SERVER_IP" ]; then
        ALLOWED="${ALLOWED},${SERVER_IP}"
        ORIGINS="${ORIGINS},http://${SERVER_IP}:${PORT}"
    fi
    if [ -n "$SERVER_HOST" ] && [ "$SERVER_HOST" != "localhost" ]; then
        ALLOWED="${ALLOWED},${SERVER_HOST}"
        ORIGINS="${ORIGINS},http://${SERVER_HOST}:${PORT}"
    fi

    umask 077
    cat > "$ENV_FILE" <<EOF
# Generated by install.sh on $(date -u +%Y-%m-%dT%H:%M:%SZ)
DEBUG=0
SECRET_KEY=${SECRET}
ALLOWED_HOSTS=${ALLOWED}
CSRF_TRUSTED_ORIGINS=${ORIGINS}
PORT=${PORT}
SITE_TIMEZONE=Asia/Tehran
IDLE_TIMEOUT_SECONDS=900
HTTPS=0
TRUST_PROXY=0
GEOIP_MODE=local
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin+123456
ADMIN_EMAIL=admin@example.com
EOF
    umask 022
    chmod 600 "$ENV_FILE"
    ENV_CREATED=1
    load_env
fi

mkdir -p "$APP_DIR/logs" "$APP_DIR/media" "$APP_DIR/staticfiles" "$APP_DIR/run"

log_info "Applying database migrations..."
"$VENV_PY" "$APP_DIR/manage.py" migrate --noinput

log_info "Collecting static files..."
"$VENV_PY" "$APP_DIR/manage.py" collectstatic --noinput

log_info "Ensuring admin user '${ADMIN_USERNAME:-admin}'..."
"$VENV_PY" "$APP_DIR/manage.py" ensure_admin

if [ "$(id -u)" -eq 0 ] && [ "$APP_USER" != "root" ]; then
    chown -R "$APP_USER:$APP_GROUP" "$APP_DIR" 2>/dev/null || true
fi

if [ "$NO_SYSTEMD" -eq 0 ] && ! is_systemd; then
    log_warn "systemd was not detected; using nohup + @reboot fallback."
    NO_SYSTEMD=1
fi

if [ "$NO_SYSTEMD" -eq 0 ]; then
    UNIT="/etc/systemd/system/${SERVICE_NAME}.service"
    log_info "Installing systemd service: $UNIT"
    cat > "$UNIT" <<EOF
[Unit]
Description=Expense accounting web application
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=${APP_USER}
Group=${APP_GROUP}
WorkingDirectory=${APP_DIR}
EnvironmentFile=${APP_DIR}/.env
ExecStart=${APP_DIR}/.venv/bin/gunicorn config.wsgi:application --bind 0.0.0.0:${PORT} --workers 3 --timeout 120 --access-logfile ${APP_DIR}/logs/access.log --error-logfile ${APP_DIR}/logs/error.log
Restart=always
RestartSec=3
UMask=0077
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ReadWritePaths=${APP_DIR}

[Install]
WantedBy=multi-user.target
EOF
    systemctl daemon-reload
    systemctl enable "$SERVICE_NAME" >/dev/null
    systemctl restart "$SERVICE_NAME"
else
    log_info "Starting the application without systemd..."
    chmod +x "$APP_DIR/start.sh" "$APP_DIR/stop.sh" "$APP_DIR/restart.sh" 2>/dev/null || true
    "$APP_DIR/start.sh"
    if command -v crontab >/dev/null 2>&1; then
        CURRENT_CRON="$(crontab -l 2>/dev/null || true)"
        if ! printf '%s\n' "$CURRENT_CRON" | grep -q "# expense-autostart"; then
            {
                printf '%s\n' "$CURRENT_CRON"
                printf '@reboot %s/start.sh >> %s/logs/start.log 2>&1 # expense-autostart\n' "$APP_DIR" "$APP_DIR"
            } | crontab - 2>/dev/null || log_warn "Could not install the @reboot cron entry."
            log_info "Installed @reboot cron entry."
        fi
    fi
fi

if [ "$NO_FIREWALL" -eq 0 ]; then
    if command -v ufw >/dev/null 2>&1 && ufw status 2>/dev/null | grep -q "Status: active"; then
        log_info "Opening port ${PORT}/tcp in ufw..."
        ufw allow "${PORT}/tcp" >/dev/null 2>&1 || log_warn "ufw rule could not be added."
    elif command -v firewall-cmd >/dev/null 2>&1 && firewall-cmd --state >/dev/null 2>&1; then
        log_info "Opening port ${PORT}/tcp in firewalld..."
        firewall-cmd --permanent --add-port="${PORT}/tcp" >/dev/null 2>&1 || true
        firewall-cmd --reload >/dev/null 2>&1 || true
    else
        log_info "No active ufw/firewalld detected; skipping firewall changes."
    fi
fi

log_info "Waiting for the health endpoint..."
if ! wait_health 30; then
    log_error "Health check failed."
    if [ "$NO_SYSTEMD" -eq 0 ] && is_systemd; then
        journalctl -u "$SERVICE_NAME" -n 40 --no-pager 2>/dev/null || true
    fi
    [ -f "$APP_DIR/logs/error.log" ] && tail -n 40 "$APP_DIR/logs/error.log" || true
    exit 1
fi

if [ -n "${SERVER_IP:-}" ]; then
    LAN_URL="http://${SERVER_IP}:${PORT}/"
else
    LAN_URL="http://<server-ip>:${PORT}/"
fi

printf '\n'
log_ok "Installation completed successfully."
printf '%s\n' "------------------------------------------------------------"
printf '%s\n' "Expense accounting assistant is running:"
printf '  Local:  %s\n' "http://127.0.0.1:${PORT}/"
printf '  LAN:    %s\n' "$LAN_URL"
printf '  Admin:  %s / %s\n' "${ADMIN_USERNAME:-admin}" "${ADMIN_PASSWORD:-admin+123456}"
printf '  Logs:   %s\n' "$APP_DIR/logs/"
printf '  Service:%s\n' " ${SERVICE_NAME}.service"
printf '%s\n' "------------------------------------------------------------"
if [ "$ENV_CREATED" -eq 1 ]; then
    printf '%s\n' "A new .env file was generated with a random SECRET_KEY."
fi
log_warn "Change the default admin password after the first login."
exit 0
