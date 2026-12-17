# Jyotish / Astrology 9:16 Reel Prompt (Template)

Use this prompt inside `hyperframes-studio` with Claude Code (or another coding agent) to turn a raw 4K talking-head video into a 9:16 split-screen Jyotish reel using the battle-tested `templates/jyotish-reel/` ecosystem.

```text
You are building a high-retention 9:16 Jyotish reel at the exact quality level documented in
templates/jyotish-reel/PLAYBOOK.md. Read the whole playbook first, especially §17 (bugs and fixes).

Source: <path to new 4K landscape MP4>. Logo: <path to brand logo.png>.
Output: 1080×1920 and 2160×3840, 50 fps, H.264 + AAC 48 kHz, −14 LUFS / −1 dBTP.

Follow the pipeline in §4 in order, reusing templates/jyotish-reel/pipeline/scripts and the
composition structure in templates/jyotish-reel/compositions. Specifically:
1. Analyse: whisper-cli medium, -l hi, -dtw medium -nfa -ojf; re-transcribe unclear regions as isolated chunks;
   25 ms loudness envelope at −38 dB; face contact sheets at every cut. Keep only confident, camera-facing
   delivery; remove fumbles, crew talk, and pauses longer than ~0.4 s.
2. Build the EDL and the Hinglish word map; video and audio from the same EDL; 80 ms equal-power crossfades.
3. Speaker feed: full-height crop around the face, the exact grade chain in §7.2, head-top at canvas y≈1030.
4. Layout §8 (cosmic stage 0–860, alpha-masked seam, speaker 860–1920), punch-ins §9 (instant scale change at
   every jump cut, eased pushes on emphasis words, strongest 1.14 on the key rhetorical question).
5. One motion-graphics scene per idea, each element entering on its spoken word (times from words.json), gold
   on deep indigo, tokens in §18. Reuse bg.html, broll.html, outro.html; regenerate captions with
   gen_captions.py.
6. Audio §14: dialogue chain, synthesized tanpura bed with sidechain ducking, SFX on visual beats, two-pass
   linear loudnorm.
7. QA §16: hyperframes check must pass; snapshot and inspect frames; verify loudness, dead air and caption sync;
   fix and re-render until clean. Then render 1080p and 4K and remux the master audio (§15).
Report every measured number at the end.
```
