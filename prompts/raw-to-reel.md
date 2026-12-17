# Master Prompt: Raw Video + Reference Shorts -> High-Retention Reel

Use this prompt inside `claude` (launched from `~/hyperframes-studio`). Replace the reference URLs and notes as needed.

```text
You are editing a high-retention vertical (9:16, 1080x1920) motion-graphics video in this HyperFrames project.

First, read and follow the `/hyperframes`, `/hyperframes-cli`, `/hyperframes-registry`, and `/media-use` skills (including `references/grading.md`, `references/media-treatments.md`, and `references/mixing.md`).

### 1. Inputs & Missing File Check
- Raw video: Check `input/` for the raw video file (e.g., `input/raw.mp4`). If no raw video is present or if I haven't specified its path yet, STOP and ask me for the exact raw video path before doing anything else.
- End logo: Look for `input/logo.png` (or `assets/logo.png`). If `logo.png` is missing or ambiguous, ask me where it is before building the outro.

### 2. Analyze Reference Videos (Style, Pacing, Color, Motion, SFX)
Download any provided reference URLs into `input/references/` using `yt-dlp`:
1. <REFERENCE_URL_1>
2. <REFERENCE_URL_2>
3. <REFERENCE_URL_3>

For each reference:
- Run `bash tools/analyze_reference.sh <ref.mp4> <out_dir>` and `npx hyperframes measure <ref.mp4>`.
- Visually inspect the extracted frames/contact sheets to build a unified style blueprint: cut frequency, punch-in/zoom behavior, camera movement, caption typography & animation style, motion-graphic overlays, color grading mood, and SFX timing.

### 3. Transcribe & Break Down the Raw Video
- Run Faster-Whisper on the raw video:
  `bash tools/run_whisper.sh <raw_video> -o transcript.json --srt input/raw.srt --silences input/silences.json`
- Read `transcript.json` and `input/silences.json` completely.
- Plan tight, smooth editing: remove awkward dead air/pauses cleanly (smooth J/L cuts and subtle punch-ins/reframes between cuts).

### 4. Visual Storytelling & Motion Graphics (Matched to What Is Spoken)
Build a fluid HyperFrames composition (`1080x1920`, `30fps` or source fps):
- **Speech-synced visual elements:** For every key point, number, metaphor, or concept the speaker says in `transcript.json`, design matching on-screen motion graphics (kinetic typography, animated callout cards, clean vector/SVG icons, data/highlight popups, or layered visual metaphors). Check `npx hyperframes catalog` (`/hyperframes-registry`) first for high-craft blocks/transitions.
- **Continuous smooth motion:** No static dead frames. Use smooth GSAP easing, subtle camera drift/scale movement, smooth whip/slide/blur-dissolve transitions between beats, and high-impact animated captions synced word-for-word with `transcript.json`.
- **Color Grading:** Follow `/media-use` (`references/grading.md` and `references/media-treatments.md`). Use `npx hyperframes grade-compare` / `npx hyperframes media-treatment` on the raw footage so skin tones, contrast, and color mood look cinematic and match the references.
- **Sound Design & Mixing:** Layer crisp SFX (whooshes on transitions, subtle pops/ticks on reveals, risers/impacts on key moments) and subtle background music if it fits. Mix levels with ducking + loudness normalization (`references/mixing.md`, `npx hyperframes normalize-audio`).
- **Branded Outro:** Finish with a clean animated end-card featuring `logo.png` (smooth reveal + subtle audio hit).

### 5. Quality Gate, Visual Review & Final Render
1. Run `npx hyperframes check` and fix every error/warning.
2. Take snapshots across the hook, middle beats, transitions, and logo outro with `npx hyperframes snapshot --at ...` and inspect the rendered PNG frames yourself.
3. Start `npx hyperframes preview --background` so I can preview and tweak anything interactively if needed.
4. Render the final high-quality video to `output/final_edit.mp4` (`npx hyperframes render -o output/final_edit.mp4`).
```
