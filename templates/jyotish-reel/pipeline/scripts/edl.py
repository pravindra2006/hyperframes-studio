"""Edit decision list + Romanized word timings mapped onto the output timeline."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import json, os

W = str(ROOT / "pipeline/work")
FPS = 25.0

def fr(t):  # snap to source frame grid
    return round(t * FPS) / FPS

# (source_in, source_out, label). Boundaries sit in pauses, verified on the loudness envelope.
PIECES = [
    (6.96, 8.16, "jai"),         # Namaste + "Jai Gurudev"
    (8.88, 11.12, "hook1"),      # Kya aapki kundali mein bhi Kaal Sarp Dosh hai?
    (11.40, 14.88, "hook2"),     # aur kya aap jaante hain ... prabhavit kar sakta hai?
    (15.20, 18.04, "hook3"),     # To chaliye, pehle iski hum paribhasha samjhenge.
    (23.00, 30.04, "def1"),      # Jab kundali mein Rahu aur Ketu ... kaha jaata hai.
    (30.64, 35.96, "def2"),      # Lekin aaj main aapko ... dhyan nahi diya hoga.
    (42.12, 59.12, "psych"),     # Jyotish drishtikon se ... uljha reh sakta hai.
    (63.16, 70.92, "present"),   # Ab zara sochiye ... vartaman par dhyan kaise dega?
    (74.60, 83.24, "impact"),    # Aur jab vartaman ... kaam kaise kar payega?
    (83.52, 87.68, "cta1"),      # Yadi aapki kundali mein ... upaay jaanna chahte hain,
    (119.60, 125.00, "cta2"),    # To comment karein upaay, remedy aapke DM mein direct pahunch jayegi.
]
PIECES = [(fr(a), fr(b), l) for a, b, l in PIECES]

def out_map():
    m, t = [], 0.0
    for a, b, l in PIECES:
        m.append({"src_in": a, "src_out": b, "out_in": round(t, 3), "out_out": round(t + b - a, 3), "label": l})
        t += b - a
    return m, round(t, 3)

def src_to_out(ts, m):
    for p in m:
        if p["src_in"] - 1e-6 <= ts <= p["src_out"] + 1e-6:
            return p["out_in"] + ts - p["src_in"]
    return None

def dtw_words(path, off, lo=-1, hi=1e9):
    d = json.load(open(path))
    words = []
    for s in d["transcription"]:
        cur = None
        for k in s["tokens"]:
            if k["text"].startswith("[_"):
                continue
            t = k["t_dtw"] / 100 + off
            if k["text"].startswith(" ") or cur is None:
                cur = {"hi": k["text"].strip(), "t0": t, "t1": t}
                words.append(cur)
            else:
                cur["hi"] += k["text"]
                cur["t1"] = t
    return [w for w in words if lo <= w["t0"] < hi]

# Romanized text aligned 1:1 with whisper words; "" merges into previous word, "a b" splits evenly.
REGIONS = [
    ("c_5.0.json", 5.0, -1, 1e9, (7.075, 17.85),
     "Jai | Gurudev. | Kya | aapki | kundali | mein | bhi | Kaal | Sarp | Dosh | hai? | Aur | kya | aap | jaante | hain | ki | aapke | jeevan | ko | kis_tarah | prabhavit | kar | sakta | hai? | To | chaliye, | pehle | iski | hum | paribhasha | samjhenge."),
    ("dtw2.json", 0.0, 22.5, 59.3, (23.175, 58.925),
     "Jab | kundali | mein | Rahu | aur | Ketu | ke | ek | taraf | sabhi | saat | grah | aa | jaate | hain, | to | ise | Kaal | Sarp | Dosh | ki | kundali | kaha | jaata | hai. | "
     "Lekin | aaj | main | aapko | iska | ek | aisa | pehlu | batane | ja | raha | hoon, | jis | par | shayad | aapne | kabhi | dhyan | nahi | diya | hoga. | "
     "Jyotish | ~ | drishtikon | ~ | se, | Rahu | ke | nikat | adhik | grah | hone | par | vyakti | ki | soch | bhavishya | ki | chintaon, | anishchitataon | aur | mahatva | ~kankshaon | mein | adhik | ulajh | sakti | hai. | "
     "Vahi | Ketu | ke | nikat | adhik | grah | hone | par | vyakti | ateet | ki | ghatnaon, | purani | yaadon | aur | anubhavon | mein | uljha | reh | sakta | hai."),
    ("c_62.4.json", 62.4, -1, 1e9, (63.35, 70.675),
     "Ab | zara | sochiye, | jo | vyakti | kabhi | bhavishya | ki | chinta | mein | aur | kabhi | ateet | ki | yaadon | mein | uljha | rahega, | woh | apne | vartaman | par | dhyan | kaise | dega?"),
    ("dtw2.json", 0.0, 74.0, 83.3, (74.775, 83.0),
     "Aur | jab | vartaman | par | dhyan | nahi | hoga, | to | apne | career, | vyapar, | rishton | aur | jeevan | ke | lakshyon | par | sahi | tarike | se | kaam | kaise | kar | payega?"),
    ("c_82.8.json", 82.8, -1, 87.9, (83.70, 87.55),
     "Yadi | aapki | kundali | mein | Kaal | Sarp | Dosh | hai | aur | aap | iske | upaay | jaanna | chahte | hain,"),
    ("c_117.5.json", 117.5, -1, 1e9, (119.80, 123.30),
     "To | comment | karein | UPAAY, | remedy | aapke | DM | mein | direct | pahunch | jayegi."),
]

def build_words():
    allw = []
    for fn, off, lo, hi, (on, offt), roman in REGIONS:
        ws = dtw_words(os.path.join(W, fn if fn.startswith("dtw") else "chunks/" + fn), off, lo, hi)
        rs = [r.strip() for r in roman.split("|")]
        assert len(ws) == len(rs), (fn, len(ws), len(rs), [w["hi"] for w in ws])
        # start ~ first-token time minus DTW lag, clamped to the region's measured onset/offset
        LAG = 0.15
        starts = [max(on, w["t0"] - LAG) for w in ws]
        starts[0] = on
        for i in range(1, len(starts)):
            starts[i] = max(starts[i], starts[i - 1] + 0.06)
        ends = [min(starts[i + 1], ws[i]["t1"] + 0.05) if i + 1 < len(ws) else offt for i in range(len(ws))]
        ends = [max(e, s + 0.08) for s, e in zip(starts, ends)]
        for (s, e, w, r) in zip(starts, ends, ws, rs):
            if r in ("~",) or r.startswith("~"):
                allw[-1]["text"] += r.lstrip("~")
                allw[-1]["end"] = e
                continue
            parts = r.replace("_", " ").split()
            n = len(parts)
            for j, p in enumerate(parts):
                allw.append({"text": p, "start": s + (e - s) * j / n, "end": s + (e - s) * (j + 1) / n})
    return allw

if __name__ == "__main__":
    m, total = out_map()
    words = build_words()
    out = []
    for w in words:
        a = src_to_out(w["start"], m)
        pc = next((p for p in m if p["src_in"] - 1e-6 <= w["start"] <= p["src_out"]), None)
        b = src_to_out(min(w["end"], pc["src_out"]) - 0.01, m) if pc else None
        if a is None or b is None:
            print("DROP (outside cut)", w)
            continue
        out.append({"id": f"w{len(out)}", "text": w["text"], "start": round(a, 3), "end": round(b + 0.01, 3),
                    "src": round(w["start"], 3)})
    json.dump({"pieces": m, "duration": total}, open(os.path.join(W, "edl.json"), "w"), indent=1)
    json.dump(out, open(os.path.join(W, "words.json"), "w"), indent=1, ensure_ascii=False)
    for p in m:
        print(p)
    print("TOTAL", total, "words", len(out))
    for w in out:
        print(f"{w['start']:6.2f}-{w['end']:6.2f} (src {w['src']:6.2f}) {w['text']}")
