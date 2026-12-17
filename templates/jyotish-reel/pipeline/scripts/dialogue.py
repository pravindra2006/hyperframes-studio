"""Assemble dialogue from the EDL with equal-power crossfades centred on each cut (output length == video length)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import json, wave, numpy as np

W = str(ROOT / "pipeline/work")
SR = 48000
XF = 0.080  # crossfade length (s)

w = wave.open(f"{W}/audio48.wav")
raw = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float32) / 32768
mono = raw.mean(axis=1)
e = json.load(open(f"{W}/edl.json"))
N = int(round(e["duration"] * SR))
out = np.zeros(N + SR, np.float32)
h = int(XF * SR / 2)
t = np.linspace(0, np.pi / 2, 2 * h, dtype=np.float32)
fin, fout = np.sin(t), np.cos(t)
pcs = e["pieces"]
for i, p in enumerate(pcs):
    a, b = int(round(p["src_in"] * SR)), int(round(p["src_out"] * SR))
    o = int(round(p["out_in"] * SR))
    pre = h if i > 0 else 0
    post = h if i < len(pcs) - 1 else 0
    seg = mono[a - pre: b + post].copy()
    if i > 0:
        seg[: 2 * h] *= fin
    else:  # gentle 30 ms fade-in at the very start
        k = int(0.03 * SR); seg[:k] *= np.linspace(0, 1, k)
    if i < len(pcs) - 1:
        seg[-2 * h:] *= fout
    else:
        k = int(0.25 * SR); seg[-k:] *= np.linspace(1, 0, k)
    out[o - pre: o - pre + len(seg)] += seg
out = out[:N]
pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
with wave.open(f"{W}/dialogue_raw.wav", "w") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
print("dialogue samples", N, N / SR)
