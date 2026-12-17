#!/usr/bin/env python3
"""Transcribe audio/video with faster-whisper into HyperFrames word-level JSON + SRT."""

import argparse
import json
import os
import sys
from pathlib import Path


def format_srt_time(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def load_model(model_name: str, device: str):
    from faster_whisper import WhisperModel

    if device == "auto":
        # Prefer CUDA when NVIDIA GPU is active (Hybrid mode), otherwise fall back to CPU int8.
        try:
            import ctypes
            ctypes.CDLL("libcuda.so.1")
            return WhisperModel(model_name, device="cuda", compute_type="float16"), "cuda"
        except Exception:
            return WhisperModel(model_name, device="cpu", compute_type="int8"), "cpu"

    compute_type = "float16" if device == "cuda" else "int8"
    return WhisperModel(model_name, device=device, compute_type=compute_type), device


def main() -> int:
    parser = argparse.ArgumentParser(description="Transcribe media with faster-whisper for HyperFrames.")
    parser.add_argument("input", help="Path to audio or video file")
    parser.add_argument("-o", "--output", default="transcript.json", help="Output JSON path (default: transcript.json)")
    parser.add_argument("--srt", default=None, help="Optional SRT output path")
    parser.add_argument("--silences", default=None, help="Optional JSON path for detected speech gaps")
    parser.add_argument("-m", "--model", default="small", help="Whisper model name (default: small)")
    parser.add_argument("-l", "--language", default=None, help="Language code, e.g. en, hi (default: auto-detect)")
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"], help="Inference device")
    parser.add_argument("--min-silence", type=float, default=0.6, help="Minimum gap (seconds) to log in silences JSON")
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Error: file not found: {input_path}", file=sys.stderr)
        return 1

    model, used_device = load_model(args.model, args.device)
    print(f"Transcribing {input_path.name} using faster-whisper ({args.model}, device={used_device})...", file=sys.stderr)

    segments, info = model.transcribe(
        str(input_path),
        language=args.language,
        word_timestamps=True,
        vad_filter=True,
    )

    words = []
    srt_lines = []
    seg_idx = 0

    for seg in segments:
        seg_text = seg.text.strip()
        if seg_text:
            seg_idx += 1
            srt_lines.append(
                f"{seg_idx}\n{format_srt_time(seg.start)} --> {format_srt_time(seg.end)}\n{seg_text}\n"
            )
        for w in seg.words or []:
            token = w.word.strip()
            if not token:
                continue
            words.append({
                "text": token,
                "start": round(float(w.start), 3),
                "end": round(float(w.end), 3),
            })

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(words, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if args.srt:
        srt_path = Path(args.srt)
        srt_path.parent.mkdir(parents=True, exist_ok=True)
        srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    if args.silences:
        gaps = []
        for prev, curr in zip(words, words[1:]):
            gap = round(curr["start"] - prev["end"], 3)
            if gap >= args.min_silence:
                gaps.append({"start": prev["end"], "end": curr["start"], "duration": gap})
        sil_path = Path(args.silences)
        sil_path.parent.mkdir(parents=True, exist_ok=True)
        sil_path.write_text(json.dumps(gaps, indent=2) + "\n", encoding="utf-8")

    print(
        f"Done: language={info.language} (prob={info.language_probability:.2f}), "
        f"words={len(words)}, output={out_path}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
