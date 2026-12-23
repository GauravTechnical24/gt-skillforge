#!/usr/bin/env bash
# Thin wrapper: ./install.sh --stacks react,nextjs --tools agents,claude --instructions --target /path/to/app
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$(command -v python3 || command -v python || true)"
[ -n "$PY" ] || { echo "Python 3 is required (https://www.python.org/downloads/)"; exit 1; }
exec "$PY" "$DIR/scripts/install.py" "$@"
