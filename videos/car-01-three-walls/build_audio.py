"""Mix narration + Epidemic Sound SFX (licensed via Higgsfield) + synthesized beat -> audio/mix_raw.wav"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, lfilter
HERE = os.path.dirname(os.path.abspath(__file__)); AU = os.path.join(HERE, "audio")
SFX = sys.argv[1]      # dir with the downloaded mp3s (not committed: licensed files)
SR = 48000; DUR = 31.0; N = int(SR * DUR)
voice = np.zeros(N); sfx = np.zeros((N, 2)); mus = np.zeros(N)

def load(p):
    if p.endswith(".mp3"):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    a, sr = sf.read(p)
    if a.ndim > 1: a = a.mean(1)
    return resample_poly(a, SR, sr) if sr != SR else a

def put(buf, a, t, g=1.0, fade_out=None, max_len=None):
    i = int(t * SR)
    if max_len: a = a[:int(max_len * SR)].copy()
    if fade_out:
        n = min(len(a), int(fade_out * SR)); a = a.copy()
        a[-n:] *= np.linspace(1, 0, n)[:, None] if a.ndim > 1 else np.linspace(1, 0, n)
    j = min(len(buf), i + len(a)); buf[i:j] += a[:j - i] * g

VO = {"hook": .2, "wood": 3.4, "brick": 4.8, "conc": 6.0, "pick": 7.0, "c3": 7.9, "c2": 8.5, "c1": 9.05,
      "go": 9.6, "w1": 15.6, "out": 20.3, "truck": 23.1, "bus": 24.5, "cta": 27.8}
for k, t in VO.items(): put(voice, load(os.path.join(AU, k + ".wav")), t)

S = {n: load(os.path.join(SFX, n + ".mp3")) for n in
     ["crash01", "crash03", "bricks_small", "collapse_big", "revs", "gasp", "cheer"]}
def seg(a, t0, t1): return a[int(t0 * SR):int(t1 * SR)]
# engines idling under the intro, big rev at GO
put(sfx, seg(S["revs"], 0, 9.6), 0.0, 0.25, fade_out=0.6)
put(sfx, seg(S["revs"], 14, 19), 9.4, 0.7, fade_out=1.5)
# wood wall (14.7-14.9)
put(sfx, S["crash03"], 14.7, 0.6, fade_out=1.5, max_len=3.0)
put(sfx, S["bricks_small"], 14.8, 0.8, fade_out=1.0, max_len=2.5)
# brick wall (17.3-18.9)
put(sfx, S["crash01"], 17.3, 0.9, fade_out=2.0, max_len=4.0)
put(sfx, S["bricks_small"], 17.85, 0.9, fade_out=1.0)
put(sfx, S["crash03"], 18.85, 0.5, fade_out=1.0, max_len=2.0)
# concrete (22.43)
put(sfx, S["crash01"], 22.4, 1.0, fade_out=2.0, max_len=4.0)
put(sfx, S["collapse_big"], 22.45, 0.9, fade_out=2.0, max_len=5.5)
# crowd
put(sfx, seg(S["gasp"], 0, 3.0), 20.9, 0.55, fade_out=1.0)
put(sfx, S["cheer"], 23.9, 0.7, fade_out=2.5, max_len=7.0)

# synthesized whooshes for camera moves + countdown ticks
rng = np.random.default_rng(3)
def whoosh(t, d=0.5, g=0.25):
    n = int(d * SR); x = rng.standard_normal(n)
    b, a = butter(2, [400 / (SR / 2), 3000 / (SR / 2)], "band"); x = lfilter(b, a, x)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2; put(mus, x * env * g, t)
for t in (3.1, 4.5, 5.7, 6.9): whoosh(t)
def tick(t, f=1200, g=0.3):
    n = int(0.08 * SR); tt = np.arange(n) / SR; put(mus, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 40) * g, t)
for t in (7.9, 8.5, 9.05): tick(t)
tick(9.6, 1800, 0.4)
# driving beat 128 bpm, stops for the concrete drop and the ending
bpm = 128; beat = 60 / bpm; t = 9.6
kick_n = int(0.25 * SR); tk = np.arange(kick_n) / SR
kick = np.sin(2 * np.pi * (55 + 90 * np.exp(-tk * 25)) * tk) * np.exp(-tk * 9)
hat = rng.standard_normal(int(0.05 * SR)); hb, ha = butter(2, 7000 / (SR / 2), "high"); hat = lfilter(hb, ha, hat) * np.exp(-np.arange(len(hat)) / SR * 70)
while t < 27.5:
    if not (22.0 < t < 23.9):
        put(mus, kick * 0.5, t); put(mus, hat * 0.12, t + beat / 2)
    t += beat
# duck beat/sfx under voice
env = np.convolve(np.abs(voice), np.ones(2400) / 2400, "same"); duck = 1 - 0.45 * np.clip(env * 12, 0, 1)
mix = sfx * duck[:, None] * 0.8 + (mus * duck)[:, None] * 0.5 + voice[:, None] * 1.0
mix /= max(1e-9, np.abs(mix).max()) / 0.9
sf.write(os.path.join(AU, "mix_raw.wav"), mix.astype(np.float32), SR)
print("ok", DUR)
