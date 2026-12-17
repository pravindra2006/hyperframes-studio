"""Generate compositions/captions.html from words.json (output-timeline word timings)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import json, re, html

W = str(ROOT / "pipeline/work")
OUT = str(ROOT / "compositions/captions.html")
DUR = 68.4
words = json.load(open(f"{W}/words.json"))

# Snap word starts to measured speech onsets (a word that starts within 0.25 s after an onset begins at that onset)
import wave, numpy as np
_w = wave.open(f"{W}/dialogue_proc.wav"); _x = np.frombuffer(_w.readframes(_w.getnframes()), "<i2").astype(float) / 32768
_h = _w.getframerate() // 100; _n = len(_x) // _h
_sp = 20 * np.log10(np.sqrt((_x[:_n * _h].reshape(_n, _h) ** 2).mean(1)) + 1e-9) > -38
ONSETS = [i / 100 for i in range(12, _n) if _sp[i] and not _sp[i - 12:i].any()]
for i, w in enumerate(words):
    prev_end = words[i - 1]["end"] if i else -1
    cands = [o for o in ONSETS if w["start"] - 0.25 <= o < w["start"] and o > prev_end - 0.02]
    if cands:
        w["start"] = cands[-1]
        if i: words[i - 1]["end"] = min(words[i - 1]["end"], w["start"])

POWER = {"KAAL", "SARP", "DOSH", "RAHU", "KETU", "BHAVISHYA", "ATEET", "VARTAMAN", "CAREER", "VYAPAR", "RISHTON",
         "LAKSHYON", "UPAAY", "GURUDEV", "KUNDALI", "GRAH", "COMMENT", "DM", "REMEDY", "PARIBHASHA"}
KEEP_WITH_NEXT = {("KAAL", "SARP"), ("SARP", "DOSH"), ("SAAT", "GRAH"), ("EK", "TARAF"), ("JAI", "GURUDEV")}

def clean(t):
    t = t.upper()
    return re.sub(r"[.,]", "", t)

groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    txt = " ".join(clean(x["text"]) for x in cur)
    brk = nxt is None
    if not brk:
        gap = nxt["start"] - w["end"]
        pair = (clean(w["text"]).rstrip("?"), clean(nxt["text"]).rstrip("?"))
        punct = w["text"].endswith((",", ".", "?"))
        nxt_len = len(txt) + 1 + len(clean(nxt["text"]))
        if pair[1] == "KAAL" and len(txt) + len(" KAAL SARP DOSH") > 20:
            brk = True
        elif pair in KEEP_WITH_NEXT and nxt_len <= 22:
            brk = False
        elif punct or gap >= 0.15 or len(cur) >= 4 or nxt_len > 18:
            brk = True
    if brk:
        groups.append(cur); cur = []

# merge single short-word orphans into a neighbour
def gtxt(g): return " ".join(clean(x["text"]) for x in g)
changed = True
while changed:
    changed = False
    for i, g in enumerate(groups):
        if len(g) != 1 or len(clean(g[0]["text"])) > 6 or clean(g[0]["text"]) == "UPAAY":
            continue
        prev = groups[i - 1] if i > 0 else None
        nxt = groups[i + 1] if i + 1 < len(groups) else None
        if prev and not prev[-1]["text"].endswith((".", "?", ",")) and g[0]["start"] - prev[-1]["end"] < 0.5 and len(gtxt(prev + g)) <= 24:
            groups[i - 1] = prev + g; del groups[i]; changed = True; break
        if nxt and not g[0]["text"].endswith((".", "?", ",")) and nxt[0]["start"] - g[0]["end"] < 0.5 and len(gtxt(g + nxt)) <= 22:
            groups[i + 1] = g + nxt; del groups[i]; changed = True; break

def font_size(text):
    # Montserrat ExtraBold caps ≈ 0.70 em per glyph; fit within 820 px (leaves the right-side UI rail clear)
    fs = 76
    while fs > 50 and len(text) * 0.70 * fs * 1.08 > 780:
        fs -= 2
    return fs

rows, js = [], []
for gi, g in enumerate(groups):
    start = max(0.04, g[0]["start"] - 0.06)
    nxt_start = groups[gi + 1][0]["start"] - 0.06 if gi + 1 < len(groups) else DUR
    end = min(nxt_start, g[-1]["end"] + 0.45, DUR - 0.02)
    end = max(end, g[-1]["end"] + 0.02) if nxt_start > g[-1]["end"] else nxt_start
    text = " ".join(clean(w["text"]) for w in g)
    fs = font_size(text)
    spans = []
    for wi, w in enumerate(g):
        c = clean(w["text"])
        cls = "pw" if c.rstrip("?") in POWER else "nw"
        wid = f"cw{gi}_{wi}"
        spans.append(f'<span id="{wid}" class="{cls}">{html.escape(c)}</span>')
        ws = min(w["start"], end - 0.1)
        room = end - 0.08 - ws
        if cls == "pw":
            d1 = max(0.04, min(0.12, room * 0.45)); d2 = max(0.04, min(0.18, room - d1))
            js.append(f'tl.fromTo("#{wid}", {{scale:1, color:"#ffffff"}}, {{scale:1.12, color:"#ffb800", duration:{d1:.3f}, ease:"power2.out"}}, {ws:.3f});')
            js.append(f'tl.to("#{wid}", {{scale:1.07, duration:{d2:.3f}, ease:"power2.inOut"}}, {ws + d1:.3f});')
        else:
            js.append(f'tl.fromTo("#{wid}", {{color:"#cfc4e0"}}, {{color:"#ffffff", duration:{max(0.03, min(0.08, room)):.3f}, ease:"none"}}, {ws:.3f});')
    gid = f"cg{gi}"
    rows.append(f'    <div id="{gid}" class="cg clip" data-start="{start:.3f}" data-duration="{end - start:.3f}" style="font-size:{fs}px"><div class="cgi" id="{gid}i">{" ".join(spans)}</div></div>')
    js.append(f'tl.fromTo("#{gid}i", {{opacity:0, y:14, scale:0.96}}, {{opacity:1, y:0, scale:1, duration:0.14, ease:"power3.out"}}, {start:.3f});')
    js.append(f'tl.to("#{gid}i", {{opacity:0, duration:0.08, ease:"power2.in"}}, {end - 0.08:.3f});')
    js.append(f'tl.set("#{gid}i", {{opacity:0}}, {end:.3f});')

doc = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: visible; pointer-events: none; }}
    .cg {{
      position: absolute; left: 0; top: 896px; width: 1080px; height: 110px; overflow: visible;
      display: flex; align-items: center; justify-content: center;
    }}
    .cgi {{
      width: 1080px; text-align: center; white-space: nowrap; line-height: 1.05;
      font-family: "Montserrat", sans-serif; font-weight: 800; letter-spacing: 0.01em; text-transform: uppercase;
    }}
    .cgi span {{
      display: inline-block; margin: 0 0.06em; color: #ffffff;
      -webkit-text-stroke: 0.15em #14051f; paint-order: stroke fill;
      text-shadow: 0 0.07em 0.12em rgba(0, 0, 0, 0.85), 0 0 0.5em rgba(0, 0, 0, 0.45);
    }}
    .cgi span.pw {{ text-shadow: 0 0.07em 0.12em rgba(0, 0, 0, 0.85), 0 0 0.45em rgba(255, 150, 0, 0.55); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(rows)}
  </div>
  <script>
    (() => {{
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join('      ' + j for j in js).lstrip()}
      tl.to({{}}, {{ duration: {DUR} }}, 0);
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
open(OUT, "w").write(doc)
for g in groups:
    print(f"{g[0]['start']:6.2f}  " + " ".join(clean(w["text"]) for w in g))
print(len(groups), "groups")
