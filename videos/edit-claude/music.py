"""Оригинальный тёмный бит 149 BPM (half-time, соль минор) + звуки под склейки -> out/music.wav"""
import os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from timeline import *

SR = 48000
N = int(SR * DUR)
rng = np.random.default_rng(4)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def T(d):
    return np.arange(int(d * SR)) / SR


def filt(x, f, kind='low', order=2):
    return sosfilt(butter(order, np.array(f) / (SR / 2), kind, output='sos'), x)


def add(bus, x, at, gain=1., pan=0.):
    i = int(at * SR)
    if i >= N or i + len(x) <= 0:
        return
    x = x[max(0, -i):]; i = max(0, i); n = min(len(x), N - i)
    bus[i:i + n, 0] += x[:n] * gain * min(1, 1 - pan); bus[i:i + n, 1] += x[:n] * gain * min(1, 1 + pan)


def noise(d):
    return rng.uniform(-1, 1, int(d * SR))


def kick():
    t = T(.45); f = 46 + 120 * np.exp(-t * 34)
    return np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)) + filt(noise(.45), 3000, 'high') * np.exp(-t * 300) * .2


def snare():
    t = T(.4); body = np.sin(2 * np.pi * 186 * t) * np.exp(-t * 22) * .5
    env = np.exp(-t * 15) + .7 * np.exp(-np.abs(t - .012) * 500) + .5 * np.exp(-np.abs(t - .024) * 500)
    return body + filt(noise(.4), [900, 7800], 'bandpass') * env * .75


def hat(d=.07):
    t = T(d); return filt(noise(d), 8200, 'high', 4) * np.exp(-t * 70)


def sub(m, d, slide=0.):
    t = T(d); f = hz(m) * (1 + .5 * np.exp(-t * 40)) * 2 ** (slide * np.clip((t - d * .6) / (d * .4), 0, 1) / 12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(1.5 * (np.sin(ph) + .12 * np.sin(2 * ph))) * np.minimum(1, t * 200) * np.clip((d - t) * 14, 0, 1) * np.exp(-t * .9)


def saw(f, t, ph=0.):
    return 2 * ((f * t + ph) % 1) - 1


def pad(notes, d, cut=900):
    t = T(d); x = np.zeros((len(t), 2))
    for k, m in enumerate(notes):
        for j, det in enumerate((-.09, 0., .1)):
            v = saw(hz(m + det), t, rng.random())
            x[:, 0] += v * (.5 + .5 * (j != 2)); x[:, 1] += v * (.5 + .5 * (j != 0))
    env = np.clip(t / .25, 0, 1) * np.clip((d - t) / .3, 0, 1)
    return np.stack([filt(x[:, c], cut) for c in (0, 1)], 1) * env[:, None] / len(notes) / 2


def bell(m, d=1.4):
    t = T(d); f = hz(m)
    return (np.sin(2 * np.pi * f * t + 2.2 * np.exp(-t * 7) * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t * 3.4) + .25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 7)) * np.minimum(1, t * 600)


def boom(d=2.4):
    t = T(d); f = 34 + 70 * np.exp(-t * 5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.0) + filt(noise(d), 500) * np.exp(-t * 4) * .9 + filt(noise(d), 4000, 'high') * np.exp(-t * 9) * .12


def riser(d):
    t = T(d); u = t / d; n = noise(d); out = np.zeros_like(n)
    for i in range(24):                                # фильтр открывается ступенями
        a, z = int(i * len(n) / 24), int((i + 1) * len(n) / 24)
        out[a:z] = filt(n, [min(200 + 90 * i ** 1.6, 9000), min(700 + 260 * i ** 1.6, 18000)], 'bandpass')[a:z]
    f = 110 * 2 ** (u * 2.6)
    return (out * .9 + .16 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * u ** 2.2


def whoosh(d=.42):
    t = T(d); u = t / d
    return filt(noise(d), [350, 3800], 'bandpass') * np.sin(np.pi * u ** 1.6) ** 3


def click():
    t = T(.03); return (filt(noise(.03), [1800, 6000], 'bandpass') * np.exp(-t * 260) + np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 400) * .3)


def splash():
    t = T(.9); return filt(noise(.9), [700, 7000], 'bandpass') * np.exp(-t * 4.5) * (1 + .5 * np.sin(2 * np.pi * 23 * t))


drums, music, fx, wet = (np.zeros((N, 2)) for _ in range(4))
CH = {'Gm': ([55, 58, 62, 67], 31), 'Eb': ([55, 58, 63, 67], 27), 'Bb': ([53, 58, 62, 65], 34), 'F': ([53, 57, 60, 65], 29)}
# (начало, длина в долях, аккорд, яркость пэда, громкость)
PROG = [(0, 12, 'Gm', 500, .45), (12, 4, 'Gm', 1100, .55), (16, 4, 'Eb', 1200, .55), (20, 4, 'Bb', 800, .6), (24, 4, 'F', 1000, .6),
        (28, 4, 'Gm', 1500, .5), (32, 4, 'Eb', 1600, .5), (36, 4, 'Bb', 1700, .5), (40, 4, 'F', 1800, .5), (44, 2, 'F', 2000, .5), (46, 8, 'Gm', 900, .7)]
for at, ln, c, cut, g in PROG:
    notes, root = CH[c]
    x = pad(notes, b(ln) + .25, cut); i = int(b(at) * SR); n = min(len(x), N - i)
    music[i:i + n] += x[:n] * g; wet[i:i + n] += x[:n] * g * .35

# мелодия: колокольчик
for start, seq in [(12, [(0, 79), (1.5, 74), (3, 82), (4, 79), (5.5, 75), (7, 74)]),
                   (20, [(0, 77), (2, 74), (4, 81), (6, 77)]),
                   (28, [(0, 79), (.75, 82), (1.5, 74), (4, 79), (4.75, 82), (5.5, 75), (8, 77), (8.75, 81), (9.5, 74), (12, 77), (12.75, 81), (13.5, 84), (16, 86), (17, 84)]),
                   (46, [(0, 91), (0, 79), (1.5, 86), (3, 82), (5, 79)])]:
    for off, m in seq:
        x = bell(m); add(music, x, b(start + off), .17, .25 if m % 2 else -.25); add(wet, x, b(start + off), .2)
        add(music, x, b(start + off + .75), .05, -.5 if m % 2 else .5)     # эхо

K, S = kick(), snare()
duck = np.ones(N)


def hit_kick(at, g=.9):
    add(drums, K, b(at), g)
    i = int(b(at) * SR); e = 1 - .65 * np.exp(-T(.35) * 11); n = min(len(e), N - i); duck[i:i + n] = np.minimum(duck[i:i + n], e[:n])


for bar in (12, 16):                                     # «читаю»
    for o in (0, 1.75, 2.5):
        hit_kick(bar + o, .8 if o == 0 else .55)
    add(drums, S, b(bar + 2), .5); add(wet, S, b(bar + 2), .22)
    for i in range(8):
        add(drums, hat(), b(bar + i * .5), .13 if i % 2 else .2, .2)
for at in (20, 22, 24, 26):                              # «думаю»: только пульс
    hit_kick(at, .5); hit_kick(at + .5, .3)
for i in range(16):
    add(drums, hat(.04), b(24 + i * .25), .03 + .006 * i, -.3)
for bar in (28, 32, 36, 40):                             # «создаю»: полный бит
    for o in (0, .75, 2.5, 3.25 if bar % 8 == 4 else 2.5):
        hit_kick(bar + o, .95 if o == 0 else .65)
    add(drums, S, b(bar + 2), .72); add(wet, S, b(bar + 2), .25)
    for i in range(8):
        add(drums, hat(), b(bar + i * .5), .2 if i % 2 == 0 else .14, .25)
    if bar % 8 == 4:
        for i in range(6):
            add(drums, hat(.04), b(bar + 3 + i / 6), .12 + .02 * i, -.25)
hit_kick(44, .9); hit_kick(45, .7); add(drums, S, b(45), .6)
for i in range(8):
    add(drums, S[: int(.09 * SR)], b(45 + i / 8), .12 + .05 * i)
hit_kick(46, 1.)
# бас
for at, ln, c, *_ in PROG:
    if 12 <= at < 20 or 28 <= at < 46:
        root = CH[c][1]
        add(music, sub(root, b(2.4)), b(at), .5)
        if ln >= 4:
            add(music, sub(root, b(1.4), slide=-2 if at % 8 else 3), b(at + 2.5), .42)
add(music, sub(31, b(6)), b(46), .45); add(music, sub(34, b(7)), b(20), .2)

# звуки под картинку
q = '> сделай эдит себе'; prev = 0
for i in range(int(b(5) * 200)):
    t = i / 200; n = int(min(max((t - .12) / (b(4.6) - .12), 0), 1) * len(q) + .5)
    if n != prev:
        add(fx, click(), t, .34 + .1 * rng.random(), rng.uniform(-.2, .2)); prev = n
for k in range(4):
    add(fx, K * np.linspace(1, .3, len(K)), b(k * 2), .22)
add(fx, bell(91, 1.), b(5), .12); add(wet, bell(91, 1.), b(5), .2)
add(fx, riser(b(4)), b(8), .55)
for at, g in ((12, .85), (20, .55), (28, .9), (46, .95)):
    add(fx, boom(), b(at), g * .7); add(wet, boom(1.2), b(at), g * .18)
for at in (19, 27, 45):
    add(fx, riser(b(1)), b(at), .3)
acc = MAKE
for n, sh in enumerate(SHOTS):
    add(fx, whoosh(), b(acc) - .24, .3 if sh[5] != 'flash' else .2, .5 if n % 2 else -.5)
    if sh[0] == 's4':
        add(fx, splash(), b(acc) + .2, .42)
    if sh[0] == 's1':
        add(fx, bell(98, .5), b(acc) + .08, .1); add(fx, splash(), b(acc) + .06, .14)
    acc += sh[3]

# реверберация
t = T(2.2); ir = [filt(noise(2.2), 5200) * np.exp(-t * 2.8) for _ in range(2)]
rev = np.stack([fftconvolve(wet[:, c], ir[c])[:N] for c in (0, 1)], 1) * .022
mix = drums * .85 + (music + rev) * duck[:, None] + fx * .8
mix = np.stack([filt(mix[:, c], 28, 'high') for c in (0, 1)], 1)
mix *= .2 / np.sqrt((mix ** 2).mean())
mix = np.tanh(mix * 1.15) / 1.15
mix *= np.minimum(1, (DUR - np.arange(N) / SR) / b(1.4))[:, None]
mix *= .89 / np.abs(mix).max()
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), exist_ok=True)
wavfile.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'music.wav'), SR, (mix * 32767).astype(np.int16))
print('ok', round(DUR, 2), 's')
