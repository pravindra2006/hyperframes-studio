"""Synthesize a mystical devotional bed (tanpura + pad + sub + sparkles) and a temple bell. Deterministic."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import wave, numpy as np

W = str(ROOT / "pipeline/work")
SR = 48000
DUR = 70.5
rng = np.random.default_rng(108)
N = int(DUR * SR)
t = np.arange(N) / SR

def save(name, x):
    x = np.atleast_2d(x)
    if x.shape[0] in (1, 2) and x.shape[0] < x.shape[1]:
        x = x.T
    x = x / (np.abs(x).max() + 1e-9) * 0.89
    pcm = (x * 32767).astype("<i2")
    with wave.open(f"{W}/{name}", "w") as f:
        f.setnchannels(pcm.shape[1]); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())

def reverb(x, secs=3.2, mix=0.35, seed=1):
    r = np.random.default_rng(seed)
    L = int(secs * SR)
    tt = np.arange(L) / SR
    out = []
    for ch in range(2):
        ir = r.standard_normal(L) * np.exp(-tt * 6.9 / secs)
        # darken the tail (one-pole lowpass)
        for _ in range(2):
            ir = np.convolve(ir, np.ones(6) / 6, mode="same")
        ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
        ir /= np.sqrt((ir ** 2).sum())
        n = len(x) + L
        nfft = 1 << (n - 1).bit_length()
        wet = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
        out.append((1 - mix) * x + mix * wet * 3.0)
    return np.stack(out)

# ---------- Tanpura (Pa, Sa, Sa, low Sa) in D ----------
SA = 146.83
strings = [SA * 0.75, SA, SA, SA / 2]          # A2, D3, D3, D2
tan = np.zeros(N)
note_len = int(7.0 * SR)
nt = np.arange(note_len) / SR
cycle = 2.8
k = 0
while k * cycle < DUR:
    for j, f0 in enumerate(strings):
        start = k * cycle + j * (cycle / 4) + rng.uniform(-0.015, 0.015)
        s = int(start * SR)
        if s >= N:
            continue
        f = f0 * (1 + rng.uniform(-0.0006, 0.0006))
        env = (1 - np.exp(-nt / 0.012)) * np.exp(-nt / 3.2)
        c = 2.5 + 14 * np.clip(nt / 1.8, 0, 1)        # jawari: spectral bump sweeping up the harmonics
        sig = np.zeros(note_len)
        for n in range(1, 34):
            if f * n > 9000:
                break
            g = (1 / n ** 0.85) * (0.35 + 1.1 * np.exp(-((n - c) / 4.5) ** 2))
            sig += g * np.sin(2 * np.pi * f * n * nt + rng.uniform(0, 6.28))
        seg = (sig * env)[: N - s]
        tan[s: s + len(seg)] += seg * (0.85 if j < 3 else 0.7)
    k += 1

# ---------- Warm pad: D sus2 voicing with detuned partials and slow swell ----------
pad = np.zeros(N)
for f0, amp in [(SA / 2, 0.55), (SA * 0.75, 0.45), (SA, 0.5), (SA * 1.125 * 2 / 2, 0.22), (SA * 1.5, 0.3), (SA * 2, 0.18)]:
    for det in (-0.0025, 0.0, 0.0028):
        f = f0 * (1 + det)
        ph = rng.uniform(0, 6.28)
        for n in range(1, 9):
            pad += amp * (1 / n ** 1.6) * np.sin(2 * np.pi * f * n * t + ph * n)
pad *= 0.55 + 0.45 * np.sin(2 * np.pi * 0.045 * t - 1.2) ** 2

# ---------- Sub drone ----------
sub = np.sin(2 * np.pi * (SA / 2) * t) * 0.6 + np.sin(2 * np.pi * (SA / 4) * t) * 0.25

# ---------- Sparse sparkle pings (D major pentatonic, high) ----------
spark = np.zeros(N)
scale = [SA * 4 * r for r in (1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2)]
tt = np.arange(int(3.5 * SR)) / SR
pos = 1.3
while pos < DUR - 1:
    f = scale[rng.integers(0, len(scale))]
    s = int(pos * SR)
    tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 3)) * np.exp(-tt / 0.9)
    tone[:120] *= np.linspace(0, 1, 120)
    seg = tone[: N - s]
    spark[s: s + len(seg)] += seg * rng.uniform(0.25, 0.5)
    pos += rng.uniform(2.6, 4.8)

mix = 0.95 * tan / np.abs(tan).max() + 0.55 * pad / np.abs(pad).max() + 0.30 * sub + 0.16 * spark / np.abs(spark).max()
# gentle fade in/out
fi = int(1.2 * SR); mix[:fi] *= np.linspace(0, 1, fi) ** 2
fo = int(2.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo) ** 1.5
st = reverb(mix, 3.4, 0.38, 7)
# slight stereo width on tanpura
st[0] = np.roll(st[0], 0); st[1] = np.roll(st[1], int(0.011 * SR))
save("bgm.wav", st)

# ---------- Temple bell ----------
BL = int(6.5 * SR)
bt = np.arange(BL) / SR
f0 = 523.0
bell = np.zeros(BL)
for ratio, amp, dec in [(0.5, 0.55, 5.5), (1.0, 1.0, 4.0), (1.183, 0.6, 3.2), (1.506, 0.5, 2.6), (2.0, 0.45, 2.2),
                        (2.514, 0.3, 1.6), (2.662, 0.28, 1.4), (3.011, 0.2, 1.1), (4.166, 0.14, 0.8), (5.433, 0.1, 0.5)]:
    for split in (-0.9, 0.9):   # beating doublets
        bell += amp * 0.5 * np.sin(2 * np.pi * (f0 * ratio + split) * bt + rng.uniform(0, 6.28)) * np.exp(-bt / dec)
strike = rng.standard_normal(BL) * np.exp(-bt / 0.004) * 0.6
bell += strike
bell[:48] *= np.linspace(0, 1, 48)
save("bell.wav", reverb(bell, 2.5, 0.3, 3))
print("ok")
