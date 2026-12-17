#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ -x "$ROOT_DIR/.venv/bin/python" ]; then
  PY="$ROOT_DIR/.venv/bin/python"
elif [ -x "$HOME/VideoStudio/.venv/bin/python" ]; then
  PY="$HOME/VideoStudio/.venv/bin/python"
else
  PY="python3"
fi

exec "$PY" "$SCRIPT_DIR/transcribe_faster_whisper.py" "$@"
