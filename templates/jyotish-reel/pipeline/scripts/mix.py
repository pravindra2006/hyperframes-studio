"""Dialogue chain + ducked devotional bed + SFX → two-pass linear loudnorm master (-14 LUFS, -1 dBTP)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import json, re, subprocess

W = str(ROOT / "pipeline/work")
FX = str(ROOT / "pipeline/sfx")
OUT = str(ROOT / "assets/master_mix.wav")
DUR = 68.4

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); raise SystemExit(1)
    return r.stderr

# 1. Dialogue: HPF 80, light denoise, de-mud, presence +2 dB @ 4k, air, de-ess, 3:1 compression
run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/dialogue_raw.wav", "-af",
     "highpass=f=80:poles=2,afftdn=nr=12:nf=-48:tn=1,equalizer=f=280:t=q:w=1.2:g=-1.5,"
     "equalizer=f=4000:t=q:w=0.9:g=2,equalizer=f=10500:t=h:w=2000:g=1,deesser=i=0.35:m=0.5:f=0.5,"
     "acompressor=threshold=-21dB:ratio=3:attack=8:release=140:makeup=3dB:knee=4,"
     "alimiter=limit=0.89:attack=2:release=40:level=false",
     "-ar", "48000", "-ac", "1", f"{W}/dialogue_proc.wav"])

# (file, place_at_seconds, gain_dB, seek_into_file)
SFX = [
    (f"{W}/bell.wav", 0.06, -9, 0),
    (f"{FX}/whoosh-cinematic.mp3", 0.0, -15, 0.18),      # rise peaks on "KAAL" (2.37)
    (f"{FX}/impact-bass-1.mp3", 2.31, -7, 0),            # sub hit on the reveal
    (f"{FX}/whoosh.mp3", 9.56, -16, 0),                  # zoom-through into the kundali
    (f"{FX}/whoosh-short.mp3", 9.95, -20, 0),            # chart stroke draw
    *[(f"{FX}/click-soft.mp3", 13.06 + i * 0.15, -15, 0) for i in range(7)],   # seven grah
    (f"{FX}/sparkle.mp3", 15.13, -15, 0),                # = KAAL SARP DOSH
    (f"{FX}/whoosh.mp3", 16.92, -18, 0),                 # chart recedes
    (f"{FX}/sparkle.mp3", 18.58, -17, 0),                # ek andekha pehlu
    (f"{FX}/whoosh.mp3", 23.74, -16, 0),                 # RAHU card
    (f"{FX}/whoosh.mp3", 32.46, -16, 0),                 # KETU card
    (f"{FX}/whoosh.mp3", 39.1, -17, 0),                  # Ab zara sochiye
    (f"{FX}/impact-bass-1.mp3", 39.27, -15, 0),          # weight on the rhetorical question
    (f"{FX}/whoosh-short.mp3", 41.1, -21, 0),            # pendulum → future
    (f"{FX}/whoosh-short.mp3", 43.05, -21, 0),           # pendulum → past
    (f"{FX}/ping.mp3", 45.5, -6, 0),                     # the "?" on the present
    (f"{FX}/whoosh.mp3", 47.16, -18, 0),                 # impact header
    *[(f"{FX}/pop.mp3", t - 0.1, -10, 0) for t in (49.32, 50.22, 51.12, 52.64)],   # life cards
    (f"{FX}/glitch-3.mp3", 54.32, -24, 0),               # cards shaken
    (f"{FX}/whoosh.mp3", 55.46, -17, 0),                 # CTA emblem
    (f"{FX}/whoosh.mp3", 59.92, -17, 0),                 # comment pill
    *[(f"{FX}/key-press.mp3", 60.55 + i * 0.09, -16, 0) for i in range(5)],    # typing U-P-A-A-Y
    (f"{FX}/click.mp3", 61.4, -10, 0),                   # tap send
    (f"{FX}/pop.mp3", 61.42, -12, 0),
    (f"{FX}/notification.mp3", 62.16, -3, 0),            # DM badge
    (f"{FX}/sparkle.mp3", 62.95, -16, 0),                # badge shine
    (f"{FX}/whoosh.mp3", 64.05, -20, 0),                 # CTA lifts away
    (f"{W}/bell.wav", 64.66, -11, 0),                    # logo blooms on the temple bell
    (f"{FX}/sparkle.mp3", 65.55, -16, 0),                # golden shimmer across the logo
]

inputs = ["-i", f"{W}/dialogue_proc.wav", "-i", f"{W}/bgm.wav"]
fc = []
# music: -17 dB base with swells on the hook and the CTA hold, ducked under speech
fc.append("[1:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,volume=-17dB,"
          "volume='if(lt(t,3.2),1.45,if(gt(t,62.9),1.0+0.5*min(1,(t-62.9)/0.8),1))':eval=frame[bgm]" % (DUR + 0.5))
fc.append(f"[0:a]apad=whole_dur={DUR},asplit=2[dlg][key]")
fc.append("[bgm][key]sidechaincompress=threshold=0.03:ratio=5:attack=60:release=450:makeup=1[bgmd]")
labels = []
for i, (f, at, g, seek) in enumerate(SFX):
    inputs += ["-i", f]
    k = i + 2
    ms = int(round(at * 1000))
    trim = f"atrim=start={seek}," if seek else ""
    fc.append(f"[{k}:a]{trim}asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{i}]")
    labels.append(f"[s{i}]")
fc.append("[dlg]aformat=channel_layouts=stereo[dlgs]")
fc.append(f"[dlgs][bgmd]{''.join(labels)}amix=inputs={2 + len(labels)}:normalize=0:duration=first,atrim=0:{DUR},"
          f"afade=t=out:st={DUR - 1.9}:d=1.9:curve=qsin[mix]")
pre = f"{W}/mix_pre.wav"
run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[mix]", "-ar", "48000", pre])

# 2-pass linear loudnorm
st = run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"])
js = st[st.rindex("{"):]; m = json.loads(js[: js.index("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.0:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:print_format=summary")
st = run(["ffmpeg", "-hide_banner", "-y", "-i", pre, "-af", af + ",alimiter=limit=0.86:attack=1:release=30:level=false", "-ar", "48000", OUT])
print("pass1:", m["input_i"], m["input_tp"])
st = run(["ffmpeg", "-hide_banner", "-i", OUT, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"])
print(st[st.index("Summary"):])
