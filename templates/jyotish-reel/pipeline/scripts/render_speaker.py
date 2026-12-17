"""Cut + crop + grade the speaker feed from the 4K source according to work/edl.json.
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
Usage: python3 render_speaker.py [1080|4k]   (1080 -> 1080x1060, 4k -> 2160x2120)"""
import json, subprocess, sys
W = str(ROOT / "pipeline/work")
SRC = str(ROOT.parent / "input/raw.mp4")
OUT = str(ROOT / "assets/speaker.mp4")
mode = sys.argv[1] if len(sys.argv) > 1 else "4k"
size, sharpen, crf = ("2160:2120", "unsharp=7:7:0.45", "15") if mode == "4k" else ("1080:1060", "unsharp=5:5:0.5", "14")
GRADE = (f"crop=2200:2160:780:0,scale={size}:flags=lanczos,"
         "eq=contrast=1.07:saturation=0.97:gamma=0.97,"
         "colorbalance=rs=0.05:gs=-0.01:bs=-0.02:rm=0.015:bm=-0.025:rh=0.0:bh=-0.015,"
         "curves=master='0/0 0.06/0.04 0.25/0.22 0.5/0.5 0.78/0.80 1/0.98',"
         f"vignette=angle=0.55,{sharpen}")
e = json.load(open(f"{W}/edl.json"))
args, fc = ["ffmpeg", "-v", "error", "-y"], []
for i, p in enumerate(e["pieces"]):
    args += ["-ss", f"{p['src_in']:.3f}", "-t", f"{p['src_out'] - p['src_in']:.3f}", "-an", "-i", SRC]
    fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=25[v{i}]")
n = len(e["pieces"])
fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{GRADE},format=yuv420p[out]")
args += ["-filter_complex", ";".join(fc), "-map", "[out]", "-c:v", "libx264", "-preset", "slow", "-crf", crf,
         "-g", "25", "-movflags", "+faststart", OUT]
subprocess.run(args, check=True)
print("wrote", OUT)
