"""Soundtrack: a music track you supply (88 BPM, 12 bars) plus effects synthesised here."""
import subprocess
import wave
import numpy as np

SR = 48000
BEAT = 60 / 88
OFFSET = .045                       # first downbeat in the track
SPLICE = OFFSET + 24 * BEAT         # bar line where the track jumps back...
BACK = 8 * BEAT                     # ...by two bars
DUR = 56 * BEAT
rng = np.random.default_rng(7)


def env(n, a=.005, d=.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def tone(f, dur, wavef='sine'):
    t = np.arange(int(dur * SR)) / SR
    p = f * t
    if wavef == 'saw':
        # band-limited enough for pads
        return sum(np.sin(2 * np.pi * p * k) / k for k in range(1, 9)) * .6
    return np.sin(2 * np.pi * p)


def noise(dur, lo=None, hi=None):
    x = rng.standard_normal(int(dur * SR))
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    if lo:
        X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        X *= 1 / (1 + (f / hi) ** 4)
    y = np.fft.irfft(X, len(x))
    return y / (np.abs(y).max() + 1e-9)


def impact():
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * np.cumsum(36 + 60 * np.exp(-t / .08)) / SR) * env(n, .002, .7)
    return np.tanh(1.4 * sub) + .45 * noise(2.2, 200, 3000) * env(n, .001, .35)


def riser(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    u = t / d
    sweep = np.sin(2 * np.pi * np.cumsum(180 + 1400 * u ** 3) / SR)
    return (noise(d, 1500, 9000) * .8 + sweep * .25) * u ** 3


def whoosh(d=.45):
    n = int(d * SR)
    return noise(d, 500, 5000) * np.sin(np.pi * np.arange(n) / n) ** 3


def click():
    return noise(.03, 2000, 9000) * env(int(.03 * SR), .0005, .006)


def blip(f):
    n = int(.18 * SR)
    return tone(f, .18) * env(n, .002, .05) + .3 * tone(f * 2, .18) * env(n, .002, .03)


def add(buf, x, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= buf.shape[0] or i < 0:
        return
    x = x[:buf.shape[0] - i]
    buf[i:i + len(x), 0] += x * gain * min(1, 1 - pan)
    buf[i:i + len(x), 1] += x * gain * min(1, 1 + pan)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def load(track):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', track, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


def looped(x):
    """track[0:SPLICE] then track[SPLICE - BACK:], joined with a short equal-power crossfade."""
    n, a, b, f = int(DUR * SR), int(SPLICE * SR), int((SPLICE - BACK) * SR), int(.03 * SR)
    u = np.linspace(0, np.pi / 2, f)[:, None]
    head, tail = x[:a + f // 2].copy(), x[b - f // 2:].copy()
    head[-f:] = head[-f:] * np.cos(u) + tail[:f] * np.sin(u)
    y = np.concatenate([head, tail[f:]])[:n]
    return np.pad(y, ((0, n - len(y)), (0, 0)))


def build(path, events, track):
    music = looped(load(track))
    music *= .8 / np.abs(music).max()
    n = len(music)
    fx = np.zeros((n, 2))
    for kind, at, *arg in events:
        if kind == 'impact':
            add(fx, impact(), at, .3)
        elif kind == 'whoosh':
            add(fx, whoosh(), at - .22, .22)
        elif kind == 'click':
            add(fx, click(), at, .2, rng.uniform(-.3, .3))
        elif kind == 'blip':
            add(fx, blip(midi(arg[0])), at, .09)
    mix = np.tanh((music + fx) * 1.05)
    mix[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]
    mix *= .93 / np.abs(mix).max()
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype('<i2').tobytes())
