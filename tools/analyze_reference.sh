#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 <reference-video> [out-dir]" >&2
  exit 1
fi

VIDEO="$1"
OUT_DIR="${2:-input/ref_frames}"

if [ ! -f "$VIDEO" ]; then
  echo "Error: video not found: $VIDEO" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
rm -f "$OUT_DIR"/frame_*.jpg "$OUT_DIR"/contact_sheet.jpg "$OUT_DIR"/probe.json

ffprobe -v quiet -print_format json -show_format -show_streams "$VIDEO" > "$OUT_DIR/probe.json"

# Extract 1 frame per second (capped at 45 frames) plus a 4-column contact sheet for quick visual review.
ffmpeg -y -i "$VIDEO" -vf "fps=1,scale=640:-2" -frames:v 45 -q:v 3 "$OUT_DIR/frame_%03d.jpg" -loglevel error
ffmpeg -y -i "$VIDEO" -vf "fps=1,scale=320:-2,tile=4x4" -frames:v 3 -q:v 3 "$OUT_DIR/contact_sheet_%02d.jpg" -loglevel error

echo "Extracted metadata and frames to $OUT_DIR"
ls -1 "$OUT_DIR"
