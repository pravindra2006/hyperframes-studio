#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "==> Checking prerequisites..."
for cmd in node npm ffmpeg ffprobe; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Missing required command: $cmd" >&2
    exit 1
  fi
done

if ! command -v yt-dlp >/dev/null 2>&1; then
  echo "Warning: yt-dlp not found. Install yt-dlp if you want to download YouTube reference videos."
fi

if ! command -v claude >/dev/null 2>&1; then
  echo "Warning: claude CLI not found. Install Claude Code to run agentic video editing."
fi

echo "==> Ensuring HyperFrames CLI..."
if ! command -v hyperframes >/dev/null 2>&1; then
  npm install -g hyperframes
fi

echo "==> Ensuring headless Chrome for rendering..."
hyperframes browser ensure

echo "==> Updating HyperFrames skills for Claude Code / AI agents..."
npx --yes hyperframes skills update

echo "==> Ensuring Faster-Whisper Python runtime..."
if [ -x "$HOME/VideoStudio/.venv/bin/python" ] && $HOME/VideoStudio/.venv/bin/python -c "import faster_whisper" 2>/dev/null; then
  echo "Using existing Faster-Whisper venv at $HOME/VideoStudio/.venv"
elif [ -x "$ROOT_DIR/.venv/bin/python" ] && "$ROOT_DIR/.venv/bin/python" -c "import faster_whisper" 2>/dev/null; then
  echo "Using local Faster-Whisper venv at $ROOT_DIR/.venv"
else
  python3 -m venv "$ROOT_DIR/.venv"
  "$ROOT_DIR/.venv/bin/pip" install --upgrade pip
  "$ROOT_DIR/.venv/bin/pip" install -r "$ROOT_DIR/requirements.txt"
fi

mkdir -p "$ROOT_DIR/input" "$ROOT_DIR/output"
chmod +x "$ROOT_DIR/tools/"*.sh "$ROOT_DIR/tools/"*.py

echo "==> Running HyperFrames doctor..."
hyperframes doctor || true

echo ""
echo "Setup complete. Drop raw.mp4 into input/ and run 'claude' inside $ROOT_DIR."
