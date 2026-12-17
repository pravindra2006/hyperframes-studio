"""Speech-region finder: 25 ms RMS envelope of work/audio16.wav.
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
Prints every region louder than -38 dBFS (gaps < 150 ms merged, regions < 75 ms dropped) with its peak.
These boundaries are what the EDL cut points are chosen against: a cut always sits inside a gap,
~0.12-0.2 s before an onset and ~0.15-0.2 s after an offset (so no syllable or breath tail is clipped)."""
import json, math, wave, array

W = str(ROOT / "pipeline/work")
TH, HOP_S, MERGE, MINLEN = -38.0, 0.025, 6, 3   # dB, s, bins (6*25ms=150ms), bins

w = wave.open(f"{W}/audio16.wav"); sr = w.getframerate()
a = array.array("h", w.readframes(w.getnframes())); hop = int(sr * HOP_S)
db = []
for i in range(0, len(a) - hop, hop):
    s = sum(x * x for x in a[i:i + hop]) / hop
    db.append(10 * math.log10(s / 32768 ** 2 + 1e-12))
json.dump(db, open(f"{W}/env.json", "w"))

regs, on = [], None
for i, v in enumerate(db):
    if v > TH and on is None: on = i
    if v <= TH and on is not None: regs.append([on, i]); on = None
merged = []
for r in regs:
    if merged and r[0] - merged[-1][1] < MERGE: merged[-1][1] = r[1]
    else: merged.append(r)
for s, e in merged:
    if e - s < MINLEN: continue
    print(f"{s * HOP_S:7.3f}-{e * HOP_S:7.3f}  dur {(e - s) * HOP_S:5.2f}  peak {max(db[s:e]):5.1f} dB")
