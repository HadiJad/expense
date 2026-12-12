#!/usr/bin/env bash
# Download binary wheels for the current platform (for offline installs).
# Run this once on a machine with internet access, then copy wheels/ to the
# offline server. For cross-architecture downloads see the developer guide.
set -Eeuo pipefail
IFS=$'\n\t'

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
OUT_DIR="${1:-$APP_DIR/wheels}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

mkdir -p "$OUT_DIR"
echo "[INFO] Downloading wheels for $(uname -m) into $OUT_DIR"
"$PYTHON_BIN" -m pip download \
    --only-binary=:all: \
    --dest "$OUT_DIR" \
    -r "$APP_DIR/requirements.txt"
echo "[OK]   Wheels downloaded. Commit/copy the wheels directory for offline installs."
