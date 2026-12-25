"""Audio for 'Pick a Room. Nana Destroys 6.': voice lines + synthesized SFX + original music.
All sounds are generated here (no third-party samples). Writes audio/mix_raw.wav (48 kHz)."""
import json
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly

SR = 48000
DUR = 30.0
N = int(SR * DUR)
rng = np.random.default_rng(3)

VOICE = [  # (key, start)
    ("pick", 0.15), ("six", 1.05), ("c3", 3.0), ("c2", 3.8), ("c1", 4.6),
    ("h1", 6.0), ("h2", 8.35), ("h3", 10.35), ("h4", 13.85), ("h5", 16.25),
    ("h6", 18.2), ("surv", 21.2), ("twist", 24.0), ("cta", 26.6),
]


def bp(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=4):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=4):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def place(buf, sig, t, gain=1.0):
    i = int(t * SR)
    j = min(N, i + len(sig))
    if j > i:
        buf[i:j] += sig[: j - i] * gain


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def tone(freq, dur, tau=None):
    t = np.arange(int(dur * SR)) / SR
    if callable(freq):
        ph = 2 * np.pi * np.cumsum(freq(t)) / SR
    else:
        ph = 2 * np.pi * freq * t
    s = np.sin(ph)
    return s * (env_exp(len(s), tau) if tau else 1)


# ------------------------------------------------------------------ voice
voice = np.zeros(N)
spans = []
for key, t in VOICE:
    a, sr = sf.read(f"audio/{key}.wav")
    a = resample_poly(a, 2, 1) if sr == 24000 else a
    place(voice, a, t)
    spans.append((t, t + len(a) / SR))
voice /= np.max(np.abs(voice)) + 1e-9

# ------------------------------------------------------------------ sfx
sfx = np.zeros(N)


def boom(t, g=1.0):
    s = tone(lambda x: 70 * np.exp(-x * 3) + 30, 0.9, 0.25)
    nz = lp(rng.standard_normal(int(0.4 * SR)), 900) * env_exp(int(0.4 * SR), 0.06)
    place(sfx, s * 0.9, t, g)
    place(sfx, nz * 0.5, t, g)


def whoosh(t0, t1, g=0.5, up=True):
    n = int((t1 - t0) * SR)
    nz = rng.standard_normal(n)
    lo = bp(nz, 250, 900, 2)
    hi = bp(nz, 1200, 4000, 2)
    x = np.linspace(0, 1, n)
    mixw = x if up else 1 - x
    shape = np.sin(np.linspace(0, np.pi, n)) ** 1.5 * (0.4 + 0.6 * (x if up else 1 - x))
    place(sfx, (lo * (1 - mixw) + hi * mixw) * shape, t0, g)


def impact(t):
    boom(t, 1.0)
    crack = hp(rng.standard_normal(int(0.3 * SR)), 1500) * env_exp(int(0.3 * SR), 0.05)
    place(sfx, crack * 0.6, t)
    wood = bp(rng.standard_normal(int(0.25 * SR)), 300, 1200) * env_exp(int(0.25 * SR), 0.04)
    place(sfx, wood * 0.9, t + 0.01)
    for _ in range(14):  # debris rattle
        dt = rng.uniform(0.15, 1.1)
        n = int(0.05 * SR)
        click = bp(rng.standard_normal(n), rng.uniform(600, 2500), 4000, 2) * env_exp(n, 0.008)
        place(sfx, click * rng.uniform(0.15, 0.4), t + dt)


def tick(t, g=0.5):
    n = int(0.06 * SR)
    s = tone(1800, 0.06, 0.01) + bp(rng.standard_normal(n), 2000, 6000) * env_exp(n, 0.005)
    place(sfx, s, t, g)


def quack(t):
    for k in range(2):
        s = tone(lambda x: 950 - 1800 * x, 0.12, 0.08)
        s = np.sign(s) * np.abs(s) ** 0.5  # buzzy
        place(sfx, bp(s, 400, 3000, 2) * 0.35, t + k * 0.16)


def rumble(t0, t1, g=0.4):
    n = int((t1 - t0) * SR)
    nz = lp(rng.standard_normal(n), 140)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(n) / SR)
    place(sfx, nz * am * np.sin(np.linspace(0, np.pi, n)), t0, g * 6)


def chime(t):
    for i, m in enumerate([72, 76, 79, 84]):
        f = 440 * 2 ** ((m - 69) / 12)
        s = tone(f, 1.2, 0.35) + 0.3 * tone(2 * f, 1.2, 0.2)
        place(sfx, s * 0.18, t + i * 0.09)


def drone(t0, t1):
    n = int((t1 - t0) * SR)
    x = np.arange(n) / SR
    s = np.sin(2 * np.pi * 49 * x) + 0.7 * np.sin(2 * np.pi * 51.5 * x) + 0.25 * np.sin(2 * np.pi * 147 * x)
    sw = np.minimum(1, x / 0.8) * np.minimum(1, (x[-1] - x) / 0.3)
    place(sfx, s * sw * 0.35, t0)


def sting(t):
    for m in (38, 45, 50, 53):
        f = 440 * 2 ** ((m - 69) / 12)
        x = np.arange(int(1.6 * SR)) / SR
        saw = 2 * ((x * f) % 1) - 1
        place(sfx, lp(saw, 1400) * env_exp(len(x), 0.5) * 0.12, t)


boom(0.0, 1.1)
rumble(0.9, 2.4, 0.5)
boom(2.2, 0.6)
for t in (3.0, 3.8, 4.6):
    tick(t, 0.6)
HITS = [6.4, 8.7, 12.0, 14.3, 16.6, 19.9]
for t in HITS:
    whoosh(t - 0.5, t, 0.45)
    impact(t)
whoosh(17.8, 18.3, 0.35)  # feint hover
rumble(10.2, 11.6, 0.35)   # washer trying to run
quack(14.75)
whoosh(21.6, 23.0, 0.3, up=False)
chime(21.35)
drone(23.0, 26.3)
sting(26.6)
rumble(27.0, 28.3, 0.35)
sfx /= np.max(np.abs(sfx)) + 1e-9

# ------------------------------------------------------------------ music (original, procedural)
music = np.zeros(N)
BPM = 108
beat = 60 / BPM


def pluck(freq, dur=0.5):
    n = int(dur * SR)
    p = int(SR / freq)
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.994
    return out


cache = {}
notes = [50, 57, 53, 57, 50, 58, 53, 58, 48, 55, 52, 55, 49, 57, 52, 57]  # D minor tick-tock
bass = [38, 38, 34, 33]
t = 0.0
i = 0
while t < DUR:
    m = notes[i % len(notes)]
    if m not in cache:
        cache[m] = pluck(440 * 2 ** ((m - 69) / 12), 0.45)
    place(music, cache[m] * 0.5, t)
    if i % 4 == 0:
        bm = bass[(i // 16) % len(bass)]
        x = np.arange(int(beat * 2 * SR)) / SR
        place(music, np.sin(2 * np.pi * 440 * 2 ** ((bm - 69) / 12) * x) * env_exp(len(x), 0.4) * 0.5, t)
    if i % 2 == 1:
        n = int(0.03 * SR)
        place(music, hp(rng.standard_normal(n), 5000) * env_exp(n, 0.006) * 0.25, t)
    t += beat / 2
    i += 1
music /= np.max(np.abs(music)) + 1e-9
# silence the music for the twist, bring it back for the CTA
gate = np.ones(N)
a, b, c = int(22.9 * SR), int(23.3 * SR), int(26.6 * SR)
gate[a:b] = np.linspace(1, 0, b - a)
gate[b:c] = 0
gate[c:] = 1
# duck under voice
duck = np.ones(N)
for s0, s1 in spans:
    duck[int(s0 * SR):int(s1 * SR)] = 0.45
k = int(0.08 * SR)
duck = np.convolve(duck, np.ones(k) / k, mode="same")
music *= gate * duck

mix = voice * 1.0 + sfx * 0.55 + music * 0.16
fade = int(0.4 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.9
sf.write("audio/mix_raw.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"voice": VOICE}, open("audio/cues.json", "w"))
print("ok", round(len(mix) / SR, 2))
