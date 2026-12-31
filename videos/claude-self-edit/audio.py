"""Original score and sound design, synthesised sample by sample. 120 BPM, D minor."""
import wave
import numpy as np

SR = 48000
DUR = 39.5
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


def kick():
    n = int(.45 * SR)
    t = np.arange(n) / SR
    f = 45 + 120 * np.exp(-t / .03)
    return np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .16))


def clap():
    x = noise(.25, 900, 6000) * env(int(.25 * SR), .001, .07)
    for k in (.012, .024):
        i = int(k * SR)
        x[i:] += .6 * x[:-i]
    return x * .6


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


CHORDS = [(38, [62, 65, 69]), (34, [58, 62, 65]), (41, [60, 65, 69]), (36, [60, 64, 67])]  # Dm Bb F C


def build(path, events):
    n = int(DUR * SR)
    drums, music, fx = (np.zeros((n, 2)) for _ in range(3))
    k, cl = kick(), clap()
    # pads + bass, one chord per bar (2 s)
    for bar in range(int(DUR // 2) + 1):
        t = bar * 2.0
        root, notes = CHORDS[bar % 4]
        if t >= 35:
            root, notes = 38, [62, 65, 69, 74]
        level = .035 if t < 4 else .05 if t < 24.5 else .065
        length = 4.5 if t >= 36 else 2.25
        if t >= 37:
            continue
        ln = int(length * SR)
        e = np.minimum(1, np.arange(ln) / (.25 * SR)) * np.minimum(1, (ln - np.arange(ln)) / (.4 * SR))
        for i, m in enumerate(notes):
            add(music, tone(midi(m), length, 'saw') * e, t, level, (i - 1) * .5)
            add(music, tone(midi(m) * 1.006, length, 'saw') * e, t, level * .7, -(i - 1) * .5)
        add(music, tone(midi(root), length) * e, t, .22)
        # eighth-note bass pulse once the beat is in
        if 4 <= t < 35:
            for j in range(8):
                add(music, np.tanh(2 * tone(midi(root), .2)) * env(int(.2 * SR), .004, .09), t + j * .25,
                    .16 if j % 2 else .07)
        # arpeggio, denser as it builds
        if 9.5 <= t < 35:
            step = .25 if t < 24.5 else .125
            for j in range(int(2 / step)):
                m = notes[[0, 1, 2, 1][j % 4]] + (12 if t < 24.5 or j % 8 < 4 else 24)
                add(music, blip(midi(m)), t + j * step, .05, .6 if j % 2 else -.6)
    # drums
    beats = []
    t = 4.0
    while t < 35.0:
        if not (32.5 <= t < 33.0):
            add(drums, k, t, .85)
            beats.append(t)
            if t >= 9.5 and int(round((t - 4) * 2)) % 2 == 1:
                add(drums, cl, t, .4)
            if t >= 15:
                add(drums, noise(.05, 7000) * env(int(.05 * SR), .001, .015), t + .25, .16, .3)
            if t >= 24.5:
                for q in (.125, .375):
                    add(drums, noise(.04, 8000) * env(int(.04 * SR), .001, .01), t + q, .09, -.3)
        t += .5
    for q in range(16):  # fill into the finale
        add(drums, cl, 34 + q / 16, .08 + .02 * q)
    # sidechain: music ducks on every kick
    duck = np.ones(n)
    for b in beats:
        i = int(b * SR)
        ln = min(int(.3 * SR), n - i)
        duck[i:i + ln] = np.minimum(duck[i:i + ln], .35 + .65 * np.linspace(0, 1, ln) ** .7)
    music *= duck[:, None]
    for kind, at, *arg in events:
        if kind == 'impact':
            add(fx, impact(), at, .75)
        elif kind == 'riser':
            add(fx, riser(arg[0]), at, .22)
        elif kind == 'whoosh':
            add(fx, whoosh(), at - .22, .3)
        elif kind == 'click':
            add(fx, click(), at, .28, rng.uniform(-.3, .3))
        elif kind == 'blip':
            add(fx, blip(midi(arg[0])), at, .2)
    mix = drums * .8 + music + fx
    for d, g in ((.375, .22), (.75, .1)):  # echo
        i = int(d * SR)
        mix[i:] += (music + fx)[:-i, ::-1] * g
    mix = np.tanh(mix * 1.1)
    mix[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None] ** 1.5
    mix *= .93 / np.abs(mix).max()
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype('<i2').tobytes())
