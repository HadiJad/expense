#!/usr/bin/env bash
# Fail if templates/static load an external http(s) resource.
# XML namespaces and comments are not network requests; this check targets
# actual asset/fetch references.
set -Eeuo pipefail
IFS=$'\n\t'

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$APP_DIR"

PATTERN='(src|href)[[:space:]]*=[[:space:]]*["'"'"']https?://|url\([[:space:]]*["'"'"']?https?://|@import[[:space:]]+(url\([[:space:]]*)?["'"'"']?https?://|fetch\([[:space:]]*["'"'"']https?://|import[[:space:]].*["'"'"']https?://'

MATCHES="$(grep -RInE "$PATTERN" templates static \
    --include='*.html' --include='*.css' --include='*.js' --include='*.json' \
    | grep -vE 'www\.w3\.org|schema\.org|localhost|127\.0\.0\.1' || true)"

if [ -n "$MATCHES" ]; then
    echo "[ERROR] External asset references found (offline mode requires local assets):"
    printf '%s\n' "$MATCHES"
    exit 1
fi
echo "[OK]   No external asset references found."
