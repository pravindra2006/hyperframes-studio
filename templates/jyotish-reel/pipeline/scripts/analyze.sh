#!/usr/bin/env bash
# Step 1: analysis of the raw source. Writes into pipeline/work.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="${1:-$ROOT/../../input/raw.mp4}"
W="$ROOT/pipeline/work"
MODEL=$HOME/.cache/hyperframes/whisper/models/ggml-medium.bin   # downloaded by `hyperframes transcribe --model medium`
mkdir -p "$W/chunks"; cd "$W"
# 1. audio: 48 kHz master copy + 16 kHz mono for whisper
ffmpeg -v error -y -i "$SRC" -vn -map 0:a:0 -c:a pcm_s16le -ar 48000 audio48.wav
ffmpeg -v error -y -i audio48.wav -ac 1 -ar 16000 audio16.wav
# 2. silence map (pauses >= 0.35 s below -38 dB)
ffmpeg -hide_banner -i audio48.wav -af silencedetect=noise=-38dB:d=0.35 -f null - 2>&1 | grep -E "silence_(start|end)"
# 3. contact sheet of the whole source (1 frame / 4 s)
ffmpeg -v error -y -i "$SRC" -vf "fps=1/4,scale=480:-1,tile=8x4" -frames:v 1 contact.jpg
# 4. full-length transcription with DTW word timing (flash-attn MUST be off for DTW: -nfa)
whisper-cli -m "$MODEL" -f audio16.wav -l hi -dtw medium -nfa -ojf -of dtw2 -t 10
# 5. re-transcribe trouble regions in isolation (better words + timing); offsets are added back in edl.py
for r in "5.0 18.6" "62.4 72.4" "82.8 90.6" "104.0 117.6" "117.5 128.16"; do
  set -- $r; n=c_$1
  ffmpeg -v error -y -ss $1 -to $2 -i audio16.wav chunks/$n.wav
  whisper-cli -m "$MODEL" -f chunks/$n.wav -l hi -dtw medium -nfa -ojf -of chunks/$n -t 10
done
# 6. eye-contact check around a cut (example: retake at 118.5 s, 2 fps, 12 frames)
ffmpeg -v error -y -ss 118.5 -t 6 -i "$SRC" -vf "fps=2,crop=1400:1100:1220:150,scale=280:-1,drawtext=text='%{pts\:hms\:118.5}':x=4:y=4:fontsize=16:fontcolor=yellow,tile=6x2" -frames:v 1 cs_retake.jpg
