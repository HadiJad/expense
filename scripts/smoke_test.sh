#!/usr/bin/env bash
# Minimal smoke test for a running installation.
set -Eeuo pipefail
IFS=$'\n\t'

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
# shellcheck source=scripts/common.sh
source "$APP_DIR/scripts/common.sh"
load_env
require_installed

if ! wait_health 15; then
    log_error "Health check failed on port ${PORT}."
    exit 1
fi
log_ok "Health endpoint is OK."

CODE="$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:${PORT}/accounts/login/" || true)"
if [ "$CODE" != "200" ]; then
    log_error "Login page returned HTTP $CODE (expected 200)."
    exit 1
fi
log_ok "Login page is reachable."

CODE="$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:${PORT}/static/css/styles.css" || true)"
if [ "$CODE" != "200" ]; then
    log_error "Static CSS returned HTTP $CODE (expected 200). Run collectstatic."
    exit 1
fi
log_ok "Static files are served."

SMOKE_USER="${ADMIN_USERNAME:-admin}"
SMOKE_PASS="${ADMIN_PASSWORD:-admin+123456}"
SMOKE_USER="$SMOKE_USER" SMOKE_PASS="$SMOKE_PASS" "$VENV_PY" "$APP_DIR/manage.py" shell -c "
import os
from django.test import Client
c = Client()
host = {'HTTP_HOST': '127.0.0.1'}
assert c.get('/accounts/login/', **host).status_code == 200
r = c.post('/accounts/login/', {'username': os.environ['SMOKE_USER'], 'password': os.environ['SMOKE_PASS']}, **host)
assert r.status_code in (302, 303), r.status_code
assert c.get('/', **host).status_code == 200
" >/dev/null
log_ok "Login flow and dashboard are working."
log_ok "Smoke test passed."
