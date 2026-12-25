"""Original procedural music bed + transition SFX, ducked under narration.
Usage: mix.py VIDEO_DIR  -> audio/mix.wav (48 kHz stereo, pre-loudnorm)
Everything here is synthesized from scratch (no samples), so it is fully original.
"""
import sys, os, json
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt

VDIR = sys.argv[1]
SR = 48000
TL = json.load(open(os.path.join(VDIR, "audio/timeline.json")))
_SCJ = json.load(open(os.path.join(VDIR, "script.json"))) if os.path.exists(os.path.join(VDIR, "script.json")) else {}
END_HOLD = float(_SCJ.get("end_hold", 8.0))
TOTAL = TL["duration"] + END_HOLD
N = int(TOTAL * SR)
rng = np.random.default_rng(7)

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

# ---------- voice ----------
v, vsr = sf.read(os.path.join(VDIR, "audio/narration.wav"), dtype="float32")
if v.ndim > 1: v = v.mean(1)
v = resample_poly(v, SR // 1000 * 1, vsr // 1000 * 1).astype(np.float32)  # 24k -> 48k
voice = np.zeros(N, np.float32); voice[:min(N, len(v))] = v[:N]

# ---------- music ----------
BPM = 92; beat = 60 / BPM; bar = beat * 4
# I - vi - IV - V style progression in C (warm, curious): Cmaj9, Am7, Fmaj7, G6
prog = [[48, 55, 64, 71, 74], [45, 52, 60, 67, 71], [41, 53, 57, 64, 69], [43, 50, 59, 64, 69]]
_sc = os.path.join(VDIR, "script.json")
if os.path.exists(_sc) and json.load(open(_sc)).get("music") == "nautical":
    # minor, nautical feel: Am9, Fmaj7, Dm9, E7sus
    BPM = 84; beat = 60 / BPM; bar = beat * 4
    prog = [[45, 52, 60, 67, 71], [41, 48, 57, 64, 67], [38, 50, 57, 64, 65], [40, 52, 57, 59, 62]]
if _SCJ.get("music") == "playful":
    # bright and bouncy for the town series: Cmaj, Gmaj/B, Am7, Fmaj9
    BPM = 112; beat = 60 / BPM; bar = beat * 4
    prog = [[48, 55, 64, 67, 72], [47, 55, 62, 67, 71], [45, 52, 60, 67, 72], [41, 53, 57, 64, 67]]
t = np.arange(N) / SR
pad = np.zeros(N, np.float32)
nbars = int(TOTAL / bar) + 2
for b in range(nbars):
    ch = prog[b % 4]
    s0 = int(b * bar * SR); s1 = min(N, int((b + 1) * bar * SR + 0.6 * SR))
    if s0 >= N: break
    tt = np.arange(s1 - s0) / SR
    env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (bar + 0.6 - tt) / 0.9))
    seg = np.zeros(s1 - s0, np.float32)
    for m in ch:
        f = midi(m)
        for det in (-0.12, 0.12):
            ff = f * 2 ** (det / 12)
            seg += (np.sin(2 * np.pi * ff * tt) + 0.25 * np.sin(4 * np.pi * ff * tt)).astype(np.float32)
    pad[s0:s1] += seg * env / (len(ch) * 2)
sos = butter(2, 1800, "low", fs=SR, output="sos"); pad = sosfilt(sos, pad).astype(np.float32)

# soft plucked arpeggio (8th notes) on the chord tones, up an octave
arp = np.zeros(N, np.float32)
pat = [0, 2, 1, 3, 2, 4, 3, 1]
step = beat / 2
k = 0
while k * step < TOTAL:
    b = int(k * step / bar); ch = prog[b % 4]
    m = ch[pat[k % 8] % len(ch)] + 12
    s0 = int(k * step * SR); L = int(0.9 * SR); s1 = min(N, s0 + L)
    tt = np.arange(s1 - s0) / SR; f = midi(m)
    note = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5.5) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 9)).astype(np.float32)
    vel = 0.7 + 0.3 * ((k % 4) == 0)
    arp[s0:s1] += note * vel
    k += 1
# light kick + shaker for gentle pulse
perc = np.zeros(N, np.float32)
k = 0
while k * beat < TOTAL:
    s0 = int(k * beat * SR); L = int(0.25 * SR); s1 = min(N, s0 + L); tt = np.arange(s1 - s0) / SR
    if k % 2 == 0:
        perc[s0:s1] += (np.sin(2 * np.pi * (50 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)).astype(np.float32) * 0.6
    s0h = int((k + .5) * beat * SR); L = int(0.06 * SR); s1h = min(N, s0h + L)
    if s0h < N:
        tt = np.arange(s1h - s0h) / SR
        perc[s0h:s1h] += (rng.standard_normal(s1h - s0h) * np.exp(-tt * 70)).astype(np.float32) * 0.08
    k += 1
sos_hp = butter(2, 5000, "high", fs=SR, output="sos")

music = 0.55 * pad + 0.22 * arp + 0.35 * perc
# intro swell, outro fade
music *= np.minimum(1, t / 2.0).astype(np.float32)
music *= np.clip((TOTAL - t) / 4.0, 0, 1).astype(np.float32)

# ---------- ducking from the voice envelope ----------
env = np.abs(voice)
win = int(0.05 * SR)
env = np.convolve(env, np.ones(win) / win, mode="same")
active = (env > 0.01).astype(np.float32)
# smooth gain: attack 80 ms, release 500 ms
g = np.empty(N, np.float32); cur = 0.0
a_att = np.exp(-1 / (0.08 * SR)); a_rel = np.exp(-1 / (0.5 * SR))
# vectorized-ish: process in 10 ms blocks
blk = int(0.01 * SR)
for i in range(0, N, blk):
    tgt = active[i:i + blk].max() if i < N else 0
    co = a_att ** blk if tgt > cur else a_rel ** blk
    cur = tgt + (cur - tgt) * co
    g[i:i + blk] = cur
duck_db = -22.0 * g          # music sits ~22 dB lower under speech
music_gain = 10 ** ((duck_db - 11) / 20)  # base level -11 dB
music = music * music_gain

# ---------- SFX: soft whooshes at scene boundaries ----------
sfx = np.zeros(N, np.float32)
bounds = [s["start"] for s in TL["segments"][1:]] + [TL["duration"]]
for bt in bounds:
    L = int(0.6 * SR); s0 = int((bt - 0.35) * SR); s1 = min(N, s0 + L)
    if s0 < 0: continue
    n = rng.standard_normal(s1 - s0).astype(np.float32)
    tt = np.arange(s1 - s0) / (s1 - s0)
    # band sweep: lowpass then highpass blend over time
    lo = sosfiltfilt(butter(2, 900, "low", fs=SR, output="sos"), n)
    hi = sosfiltfilt(butter(2, 3500, "high", fs=SR, output="sos"), n)
    w = (lo * (1 - tt) + hi * tt) * np.sin(np.pi * tt) ** 2
    sfx[s0:s1] += (w * 0.09).astype(np.float32)

mono_bg = music + sfx
# stereo: slight width on music via short delay
d = int(0.012 * SR)
L = voice + mono_bg
R = voice + np.concatenate([np.zeros(d, np.float32), mono_bg[:-d]])
out = np.stack([L, R], 1)
out /= max(1e-6, np.abs(out).max() / 0.95)
sf.write(os.path.join(VDIR, "audio/mix.wav"), out, SR, subtype="PCM_24")
print("mix written", TOTAL, "s")
