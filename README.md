# HyperFrames AI Video & Motion Graphics Studio

Programmatic video editing and motion-graphics studio powered by **Claude Code + HyperFrames + Faster-Whisper + FFmpeg** on Linux.

Instead of manual timeline editing in heavy GUI NLEs, this workspace lets Claude Code analyze reference reels, transcribe raw footage with word-level timestamps, author seekable **HTML / CSS / GSAP** motion-graphics compositions, verify visual quality via snapshots & automated lint/layout/contrast checks, and render deterministic MP4s via headless Chrome + FFmpeg.

---

## Architecture & Pipeline

```text
  input/raw.mp4 + Reference URLs (or MP4)
         │
         ├──► yt-dlp + tools/analyze_reference.sh + hyperframes measure
         │      └─► Keyframes, contact sheets, cuts, pacing & color look
         │
         ├──► tools/run_whisper.sh (Faster-Whisper)
         │      └─► transcript.json (word-level) + raw.srt + silences.json
         │
         ▼
  Claude Code (with HyperFrames skills + CLAUDE.md context)
         │
         ├──► index.html + compositions/*.html (GSAP timelines, kinetic captions, SFX, grade)
         ├──► npx hyperframes check       (lint, runtime, layout, motion, contrast)
         ├──► npx hyperframes snapshot    (visual PNG verification at key beats)
         │
         ▼
  npx hyperframes render -o output/final_edit.mp4
```

---

## Stack

| Layer | Tool | Purpose |
| --- | --- | --- |
| **AI Editor** | Claude Code + HyperFrames Skills | Authored compositions, transitions, motion graphics, sound mixing |
| **Render Engine** | `hyperframes` (`v0.10.46`) + `chrome-headless-shell` | HTML/CSS/GSAP → deterministic MP4 rendering |
| **Speech / Timestamps** | `faster-whisper` (`tools/transcribe_faster_whisper.py`) | Local word-level `transcript.json`, `.srt`, and silence detection |
| **Video / Audio Core** | `ffmpeg` / `ffprobe` + `yt-dlp` | Reference downloads, frame extraction, cutting, audio normalization |

---

## Quick Start (Fresh Machine or Existing Setup)

### 1. Bootstrap Environment
```bash
git clone <your-repo-url> hyperframes-studio
cd hyperframes-studio
chmod +x setup.sh
./setup.sh
```
`setup.sh` verifies `node`, `ffmpeg`, `ffprobe`, installs/checks `hyperframes` CLI, ensures `chrome-headless-shell`, updates HyperFrames Claude skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`), and sets up a local `.venv` with `faster-whisper` if one is not already present.

### 2. Optional: Enable Dedicated NVIDIA GPU on ASUS Hybrid Laptops (Omarchy / Arch)
If your laptop is running in `Integrated` mode (`supergfxctl -g`), switch to `Hybrid` and re-login/reboot for faster Whisper CUDA inference and hardware-accelerated encoding:
```bash
supergfxctl -m Hybrid
```

---

## Daily Workflow (Raw Video + Reference -> Final Edit)

1. Place your source media in `input/`:
   - `input/raw.mp4` (raw talking-head or footage)
   - `input/logo.png` (optional brand outro logo)
2. Start Claude Code inside this repo:
   ```bash
   cd ~/hyperframes-studio
   claude
   ```
3. Paste or adapt the prompt from [`prompts/raw-to-reel.md`](prompts/raw-to-reel.md) with your reference YouTube Shorts / video links.
4. Preview interactively or render final MP4:
   ```bash
   npx hyperframes preview   # Live browser studio
   npx hyperframes check     # Lint + runtime + layout + motion + contrast gate
   npx hyperframes render -o output/final_edit.mp4
   ```

---

## Repository Structure

```text
hyperframes-studio/
├── CLAUDE.md                        # Claude Code instructions, rules & local pipeline commands
├── AGENTS.md                        # Generic agent guidelines for HyperFrames
├── README.md                        # Studio architecture, setup & workflow guide
├── setup.sh                         # One-command environment bootstrapper
├── requirements.txt                 # Python dependencies (faster-whisper)
├── package.json                     # NPM preview/check/render/share scripts
├── hyperframes.json                 # HyperFrames paths, registry & media config
├── hyperframes.lock.json            # Pinned HyperFrames registry items
├── meta.json                        # Project metadata
├── prompts/
│   ├── raw-to-reel.md               # Reusable master prompt for Raw + Reference edits
│   └── jyotish-reel.md              # Ready prompt for Jyotish 9:16 split-screen reels
├── templates/
│   └── jyotish-reel/                # Complete 9:16 Jyotish Reel ecosystem (50fps, 1080p/4K)
│       ├── PLAYBOOK.md              # Full production playbook, measured QA & §17 bug fixes
│       ├── index.html               # Root HyperFrames composition (layout, punch-ins, z-order)
│       ├── compositions/            # Cosmic bg, broll, captions, outro + 6 Jyotish GSAP scenes
│       └── pipeline/
│           ├── scripts/             # whisper.cpp DTW + envelope + EDL + NumPy tanpura synth + -14 LUFS mix
│           └── sfx/                 # Bundled Pixabay SFX + CREDITS.md
├── tools/
│   ├── run_whisper.sh               # Auto-selects Faster-Whisper venv and transcribes
│   ├── transcribe_faster_whisper.py # Outputs HyperFrames word-level JSON, SRT & silences
│   └── analyze_reference.sh         # Extracts metadata, keyframes & 4x4 contact sheets
├── index.html                       # Working example root composition (9:16 reel)
├── compositions/                    # Modular scene compositions (hook, problem, soul, solution, captions, outro)
├── assets/                          # Working example fonts, SFX, music & graphics (heavy footage excluded via .gitignore)
├── input/                           # Drop raw.mp4 / logo.png here (ignored by git)
└── output/                          # Rendered final MP4 exports (ignored by git)
```

---

## Useful Helper Commands

```bash
# Transcribe raw video to HyperFrames word-level JSON + SRT + silences
bash tools/run_whisper.sh input/raw.mp4 -o transcript.json --srt input/raw.srt --silences input/silences.json

# Extract reference frames and contact sheets for visual style analysis
bash tools/analyze_reference.sh input/reference.mp4 input/ref_frames
npx hyperframes measure input/reference.mp4

# Validate composition & inspect rendered frames before final export
npx hyperframes check
npx hyperframes snapshot --at 0.5,3,8,15
```
