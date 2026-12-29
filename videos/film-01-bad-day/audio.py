"""Звук фильма: музыка и шумы синтезируются в numpy, реплики — из audio/voice. Результат: out/audio.wav
   Все события берутся из списков SFX сцен и из film/cues.py, поэтому звук всегда совпадает с картинкой."""
import os, re, ast, math
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from film import cues

SR = 48000; ROOT = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(7)
N = int((cues.TOTAL + .1) * SR); START = cues.starts()
tt = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: rng.standard_normal(int(d * SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR * .49)], 'band', fs=SR, output='sos'), x)
def lpf(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hpf(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def dec(d, k): return np.exp(-tt(d) * k)
def fade(x, a=.01, b=.03):
    a, b = max(1, int(a * SR)), max(1, int(b * SR)); x = x.copy(); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
def tone(f, d, k=4., h=(1,)): t = tt(d); return sum(a * np.sin(2 * np.pi * f * (i + 1) * t) * np.exp(-t * k * (1 + i * .5)) for i, a in enumerate(h))
def modes(fs, d, k): t = tt(d); return sum(a * np.sin(2 * np.pi * f * t + i) * np.exp(-t * k * (1 + i * .25)) for i, (f, a) in enumerate(fs))
def norm(x, p=1.): return x / (np.abs(x).max() + 1e-9) * p
def add(b, x, t, g=1.):
    i = int(t * SR); j = max(0, -i); i = max(0, i); n = min(len(x) - j, len(b) - i)
    if n > 0: b[i:i + n] += x[j:j + n] * g
def swell(d, a=.5): x = tt(d) / d; return np.sin(np.pi * x ** a) ** 1.2

# ------------------------------------------------------------- шумы
def loop(d, f): return fade(f(d), .6, .8)
def birds(d):
    o = np.zeros(int(d * SR)); t = .2
    while t < d - .5:
        f0 = rng.uniform(2600, 4200)
        for i in range(rng.integers(2, 6)): q = tt(rng.uniform(.05, .11)); add(o, fade(np.sin(2 * np.pi * (f0 * q + rng.uniform(-6000, 7000) * q * q)), .01, .02), t + i * .12, rng.uniform(.3, 1))
        t += rng.uniform(.6, 1.5)
    return o * .16
def murmur(d):
    o = np.zeros(int(d * SR))
    for _ in range(9): f = rng.uniform(170, 420); e = np.clip(np.interp(np.arange(len(o)), np.arange(0, len(o) + SR, SR // 6), rng.random(len(o) // (SR // 6) + 8)[:len(np.arange(0, len(o) + SR, SR // 6))]) - .35, 0, 1); o += bp(rng.standard_normal(len(o)), f, f * 2.4) * e
    return norm(o)
def cafe(d):
    o = murmur(d) * .3 + lpf(noise(d), 300) * .1; t = .4
    while t < d - .3: add(o, modes([(rng.uniform(2600, 4200), 1), (rng.uniform(5000, 7000), .5)], .25, 22), t, rng.uniform(.02, .06)); t += rng.uniform(.5, 1.6)
    return o
def street(d):
    r = lpf(noise(d), 180) * (1 + .4 * np.sin(tt(d) * .8)); return r * .5 + murmur(d) * .1 + birds(d) * .5
def wind(d): t = tt(d); return bp(noise(d), 250, 900) * (.5 + .5 * np.sin(t * 1.3) * np.sin(t * .7 + 1)) * .4 + lpf(noise(d), 200) * .2
def alarm(d=6.95):
    t = tt(d); hit = np.zeros(len(t)); b = modes([(2093, 1), (2790, .8), (4186, .6), (5600, .4), (7050, .2)], .16, 14)
    for q in np.arange(0, d, 1 / 23): add(hit, b, q, rng.uniform(.8, 1.))
    return fade(hit, .005, .03) * .5
def thud(): return norm(modes([(58, 1), (92, .6), (150, .3)], .5, 9) + lpf(noise(.5) * dec(.5, 26), 700) * .8)
def smash():
    o = np.zeros(int(1.4 * SR)); add(o, hpf(noise(.12) * dec(.12, 30), 900), 0, .8); add(o, modes([(1900, 1), (2800, .7), (4400, .5)], .7, 7), 0, .5)
    for i in range(22): add(o, modes([(rng.uniform(1800, 7000), 1), (rng.uniform(3000, 9000), .5)], .2, 26), .03 + rng.random() ** 1.7 * 1.1, rng.uniform(.1, .5))
    return norm(o)
def spring(): t = tt(.7); return np.sin(2 * np.pi * (260 * t + 24 * np.sin(2 * np.pi * 13 * t))) * np.exp(-t * 5)
def whoosh(d=.35): x = noise(d); return bp(x, 400, 2600) * swell(d)
def cloth(d=.3): return bp(noise(d), 700, 5000) * swell(d, .6) * .5
def creak(d=.6): t = tt(d); f = 160 + 90 * np.sin(t * 5) + 40 * np.sin(t * 17); ph = np.cumsum(f) / SR; return bp((np.sign(np.sin(2 * np.pi * ph)) * .5 + .5) * np.sin(2 * np.pi * ph * 3), 250, 2600) * swell(d) * .5
def pat(): return norm(modes([(150, 1), (330, .5)], .15, 34) + lpf(noise(.15) * dec(.15, 60), 2500) * .5)
def clockhit(): return norm(modes([(880, 1), (2093, .8), (3300, .4)], .4, 12) + noise(.4) * dec(.4, 80) * .4)
def step(f=95): return norm(modes([(f, 1), (f * 2.3, .5)], .16, 34) + bp(noise(.16) * dec(.16, 55), 300, 3500) * .5)
def heel(): return norm(modes([(420, 1), (1250, .6), (2600, .3)], .09, 60) + noise(.09) * dec(.09, 120) * .5)
def cap(): return norm(bp(noise(.08) * dec(.08, 70), 1500, 6000))
def squeeze(d=.9): return bp(noise(d), 500, 1700) * swell(d) * (1 + .6 * np.sin(tt(d) * 60)) * .5
def brush(d=2.15): t = tt(d); return bp(noise(d), 2500, 8000) * np.abs(np.sin(t * 19)) ** .7 * fade(np.ones(len(t)), .1, .1) * .5
def clack(): return norm(modes([(1500, 1), (2350, .7), (3900, .4)], .12, 42))
def sigh(d=.9): return bp(noise(d), 500, 2400) * swell(d, .7) * .35
def tap(): t = tt(.4); return bp(np.sin(2 * np.pi * np.cumsum(900 + 500 * t) / SR) * np.sin(t * 90), 500, 4000) * swell(.4) * .5
def water(d=.36): return (bp(noise(d), 900, 7000) + bp(noise(d), 250, 700) * .8) * fade(np.ones(int(d * SR)), .02, .08) * .5
def gurgle(d=.7): t = tt(d); f = 170 + 130 * np.abs(np.sin(t * 24)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.abs(np.sin(t * 24)) * np.exp(-t * 3)
def drip(): t = tt(.16); return np.sin(2 * np.pi * (700 * t + 3800 * t * t)) * np.exp(-t * 26)
def wardrobe(): return norm(creak(.8) + np.pad(pat() * .5, (0, int(.65 * SR))))
def hanger(d=.45): return (bp(noise(d), 3000, 9000) * swell(d) * .4 + np.pad(modes([(3100, 1), (4700, .6)], .2, 20) * .3, (int(.2 * SR), int(.05 * SR) + 1))[:int(d * SR)])
def click(): return norm(bp(noise(.03) * dec(.03, 160), 1200, 6000))
def handle(): o = np.zeros(int(.35 * SR)); add(o, clack(), 0, .5); add(o, modes([(420, 1), (980, .6)], .12, 40), .13, .9); return norm(o)
def door(d=.7): return creak(d) * .5 + bp(noise(d), 120, 500) * swell(d) * .3
def slam(): return norm(modes([(75, 1), (130, .8), (260, .4)], .5, 12) + bp(noise(.5) * dec(.5, 34), 200, 3000))
def doorsoft(): return slam() * .4
def keys():
    o = np.zeros(int(.7 * SR)); [add(o, modes([(rng.uniform(3500, 7500), 1), (rng.uniform(6000, 9500), .6)], .16, 24), rng.random() * .45, rng.uniform(.3, 1)) for _ in range(12)]; return norm(o)
def splash(d=.9):
    o = bp(noise(d), 400, 6500) * dec(d, 7); [add(o, drip(), .1 + rng.random() * .6, .25) for _ in range(9)]; return norm(o)
def bigsplash(): d = 1.5; o = bp(noise(d), 250, 7000) * (swell(d, .3) ** 1.5) + lpf(noise(d), 400) * dec(d, 5); [add(o, drip(), .4 + rng.random(), .3) for _ in range(16)]; return norm(o)
def squelch(): t = tt(.35); return bp(noise(.35), 300, 1800) * np.abs(np.sin(t * 34)) * swell(.35)
def carpass(d=2.4):
    t = tt(d); c = .87; e = 1 / (1 + ((t - c) * 4.2) ** 2); f = 95 * (1 + .12 * np.tanh((c - t) * 5)); ph = np.cumsum(f) / SR; eng = sum(np.sin(2 * np.pi * ph * k) / k for k in range(1, 9)); return norm((lpf(eng, 700) * .5 + bp(noise(d), 200, 2600) * .9) * e)
def horn(): t = tt(.5); return fade(lpf(np.sign(np.sin(2 * np.pi * 392 * t)) + np.sign(np.sin(2 * np.pi * 494 * t)), 2200), .02, .08) * .4
def bell(): o = np.zeros(int(1.6 * SR)); [add(o, modes([(2350, 1), (3950, .6), (6300, .4)], 1.2, 5), q, g) for q, g in ((0, 1), (.13, .7), (.29, .4))]; return norm(o)
def tower(): return fade(norm(modes([(262, 1), (524, .7), (622, .5), (786, .45), (1048, .3), (1390, .16)], 4., 1.1)), .004, .6)      # колокол нижнего города
def bikebell(): o = np.zeros(int(.9 * SR)); [add(o, modes([(2790, 1), (5200, .4)], .6, 8), i * .055, 1 - i * .07) for i in range(8)]; return norm(o)
def beep(): return fade(np.sin(2 * np.pi * 1760 * tt(.12)), .005, .02) * .4
def grind(d=.45): t = tt(d); return bp(noise(d) * (1 + np.sin(t * 700)), 300, 4500) * swell(d, .4) * .6
def pour(d=1.5): t = tt(d); return (bp(noise(d), 350 + 0, 1500) * (1 + .4 * np.sin(t * 40)) * .5 + np.sin(2 * np.pi * np.cumsum(300 + 160 * t) / SR) * .06) * fade(np.ones(len(t)), .1, .25)
def steam(d=1.1): return hpf(noise(d), 2800) * swell(d, .5) * .35
def cup(): return norm(modes([(2250, 1), (3650, .7), (5400, .4)], .35, 17))
def spill(): return norm(splash(.7) * .8 + np.pad(cup() * .4, (0, int(.7 * SR) - int(.35 * SR))))
def chair(d=.5): return bp(noise(d), 140, 900) * np.abs(np.sin(tt(d) * 45)) * swell(d)
def heart(): o = np.zeros(int(.6 * SR)); [add(o, modes([(52, 1), (78, .5)], .25, 15), q, g) for q, g in ((0, 1), (.2, .7))]; return norm(o)
def shimmer():
    o = np.zeros(int(2.6 * SR)); [add(o, tone(f, 1.6, 3.2, (1, .2)), i * .07, .5) for i, f in enumerate((1047, 1319, 1568, 1976, 2093, 2637, 3136, 3951))]; return norm(o)
BEDS = {'birds': birds, 'cafe': cafe, 'street': street, 'wind': wind, 'streetwarm': lambda d: birds(d) + street(d) * .4}
LEVEL = dict(tower=.10, bikebell=.07, birds=.5, cafe=.28, street=.4, wind=.35, streetwarm=.4, alarm=.34, thud=.95, smash=.6, bell=.22, shimmer=.12, heart=.5, slam=.7, carpass=.6, bigsplash=.75, splash=.5, brush=.22, cup=.2, keys=.35, spill=.5, heel=.22, step=.3, drip=.4, clack=.35, horn=.3, doorsoft=.5, steam=.25, pour=.3, grind=.3, creak=.35, whoosh=.3, cloth=.3, sigh=.3)

EP = os.environ.get('EP')
def sfx_lists(files, pat):
    out = []
    for f in files:
        for c in ast.parse(open(f'{ROOT}/film/scenes/{f}.py', encoding='utf8').read()).body:
            if isinstance(c, ast.ClassDef) and re.fullmatch(pat, c.name):
                for a in c.body:
                    if isinstance(a, ast.Assign) and a.targets[0].id == 'SFX': out += [(c.name.lower(), *e) for e in ast.literal_eval(a.value)]
    return out
def events_ep():
    """Звуки второй серии: новые сцены + куски из первого фильма со сдвигом."""
    out = sfx_lists(('ep',), r'E_\w+'); old = sfx_lists(('part1',), r'S\d')
    for clip, (src, off) in cues.CLIPS.items():
        out += [(clip, t - off, n, g) for sc, t, n, g in old if sc == src and -3 < t - off < cues.DUR[clip] - .2]
    return out + [('e_book', .2, 'birds', .5), ('e_book', 1.75, 'creak', .4), ('e_book', 3.4, 'shimmer', 1.)]
def events():
    """Читает списки SFX из исходников сцен, не запуская Blender."""
    if EP: return events_ep()
    out = []
    for f in ('part1', 'part2'):
        for c in ast.parse(open(f'{ROOT}/film/scenes/{f}.py', encoding='utf8').read()).body:
            if isinstance(c, ast.ClassDef) and re.fullmatch(r'S\d', c.name):
                for a in c.body:
                    if isinstance(a, ast.Assign) and a.targets[0].id == 'SFX': out += [(c.name.lower(), *e) for e in ast.literal_eval(a.value)]
    return out + [('s0', .2, 'birds', .0), ('s0', 1.75, 'creak', .4), ('s0', 2.1, 'page', 1.), ('s0', 2.5, 'page', .8), ('s0', 2.85, 'page', .8), ('s0', 3.4, 'shimmer', 1.)]
def page(d=.55): t = tt(d); return (bp(noise(d), 900, 7000) * swell(d, .7) * .6 + bp(noise(d), 200, 900) * swell(d, 1.6) * .3) * (1 + .5 * np.sin(t * 60 + 9 * t * t))
LEVEL['page'] = .3
def room(d): return lpf(noise(d), 160) * .12 + birds(d) * .12
def restaurant(d): return cafe(d) * .8 + lpf(noise(d), 120) * .05
def washing(d): return water(min(d, 2.1)) if d < 2.2 else np.pad(water(2.1), (0, int(d * SR) - int(2.1 * SR)))
def jump(): t = tt(.55); return np.sin(2 * np.pi * np.cumsum(220 + 900 * t) / SR) * swell(.55, .6) * .4 + whoosh(.55) * .7
def ding(): return norm(modes([(1568, 1), (2350, .5), (3136, .3)], 1.1, 4.5))
def pop(): t = tt(.14); return np.sin(2 * np.pi * np.cumsum(350 + 3200 * t) / SR) * np.exp(-t * 22)
BEDS.update(room=room, restaurant=restaurant, washing=washing)
LEVEL.update(room=.5, restaurant=.3, washing=.4, jump=.4, ding=.2, pop=.3)

# ------------------------------------------------------------- музыка
A4 = 440.; m2f = lambda m: A4 * 2 ** ((m - 69) / 12)
def piano(m, d=1.6, v=1.): f = m2f(m); t = tt(d); return fade(sum(a * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.6 + k * .9)) for k, a in ((1, 1), (2, .45), (3, .22), (4, .12), (5, .06))) * v, .004, .08)
def pizz(m, v=1.): f = m2f(m); t = tt(.45); return fade(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 * np.exp(-t * (9 + 5 * k)) for k in range(1, 7)) * v, .003, .05)
def pad(ms, d, v=1.):
    t = tt(d); o = 0
    for m in ms:
        for dt in (-.06, 0, .07): f = m2f(m + dt); o = o + sum(np.sin(2 * np.pi * f * k * t + k * m + 4 * np.sin(t * 4.8) * .02 * k) / k ** 1.7 for k in range(1, 7))
    return fade(lpf(o, 2400), min(.9, d * .3), min(1.2, d * .35)) * v / len(ms) / 3
def flute(m, d, v=1.): t = tt(d); f = m2f(m); vib = np.sin(t * 5.3 * 2 * np.pi) * np.clip(t * 2, 0, 1) * .006; ph = np.cumsum(f * (1 + vib)) / SR; return fade((np.sin(2 * np.pi * ph) + .22 * np.sin(4 * np.pi * ph) + .06 * np.sin(6 * np.pi * ph) + bp(noise(d), f, f * 3) * .03) * v, .07, .14)
def celesta(m, v=1.): return tone(m2f(m), 1.4, 3.4, (1, 0, .0, .28)) * v
C = dict(C=(48, 60, 64, 67), Am=(45, 60, 64, 69), F=(41, 60, 65, 69), G=(43, 59, 62, 67), Dm=(50, 62, 65, 69), Em=(40, 59, 64, 67), E=(40, 59, 64, 68), D=(50, 62, 66, 69), Fm=(41, 60, 65, 68), G7=(43, 59, 65, 67))
THEME = [(76, 1.5), (79, .5), (77, 1), (76, 1), (74, 1.5), (72, .5), (74, 2), (72, 1.5), (76, .5), (81, 1), (79, 1), (77, 1), (76, 1), (74, 2)]
def music():
    b = np.zeros(N); s = START; c = cues
    def comic(t0, t1, bpm, prog, v=1., mel=True):
        q = 60 / bpm; t = t0; i = 0; mm = [0, 4, 7, 4, 9, 7, 4, 2]
        while t < t1 - q:
            ch = C[prog[(i // 4) % len(prog)]]; add(b, pizz(ch[0] + (0 if i % 2 == 0 else 7 if i % 4 == 1 else 12), 1.), t, .3 * v)
            if i % 2: [add(b, pizz(n + 0, .6), t, .12 * v) for n in ch[1:]]
            if mel and i % 8 in (0, 2, 3, 5, 6): add(b, pizz(ch[1] + 12 + mm[i % 8] % 12, .8), t, .16 * v); add(b, celesta(ch[1] + 24 + mm[i % 8] % 12, .5), t, .05 * v)
            t += q; i += 1
    def lyric(t0, t1, bpm, prog, v=1., mel=None, pads=True, arp=True):
        q = 60 / bpm; bars = int(math.ceil((t1 - t0) / (4 * q)))
        for i in range(bars):
            ch = C[prog[i % len(prog)]]; t = t0 + i * 4 * q
            if t > t1 - .3: break
            d = min(4 * q + .9, t1 - t + .8)
            if pads: add(b, pad([ch[0] + 0, *ch[1:]], d), t, .32 * v)
            if arp:
                for j, n in enumerate((ch[0], ch[1], ch[2], ch[3], ch[1] + 12, ch[3], ch[2], ch[1])):
                    if t + j * q / 2 < t1: add(b, piano(n, 1.7), t + j * q / 2, .14 * v)
        if mel:
            t = t0
            for n, l in mel * 3:
                if t + l * q > t1: break
                if n: add(b, flute(n, l * q * .97), t, .12 * v); add(b, piano(n, 1.6), t, .13 * v)
                t += l * q
    lyric(.1, s['s1'] + 1.2, 84, ['C', 'F'], .8, [(76, 1), (79, 1), (84, 2), (81, 1), (79, 3)]); [add(b, celesta(n, 1), .3 + i * .16, .09) for i, n in enumerate((72, 76, 79, 84, 88, 91))]
    comic(s['s1'] + 3.75, s['s1'] + 8.3, 112, ['C', 'G7'], .55, False); comic(s['s1'] + 10.7, s['s2'] - .1, 104, ['Am', 'E'], .6)
    comic(s['s2'] + .3, s['s2'] + 6.0, 116, ['C', 'Am', 'F', 'G7'], .85); comic(s['s2'] + 7.4, s['s2'] + 9.9, 108, ['C', 'G7'], .7); lyric(s['s2'] + 12.75, s['s3'] + .2, 66, ['Am'], .5, None, True, False)
    comic(s['s3'] + .4, s['s3'] + 3.3, 118, ['F', 'C'], .8); comic(s['s3'] + 4.5, s['s3'] + 11.6, 124, ['C', 'F', 'G7', 'C'], 1.); comic(s['s3'] + 13.9, s['s4'] - .1, 124, ['Am', 'G7'], .7, False)
    comic(s['s4'] + .3, s['s4'] + 6.5, 116, ['C', 'F', 'G7', 'C'], .8); lyric(s['s4'] + 7.7, s['s5'] + .4, 63, ['Am', 'Em'], .8, [(76, 2), (74, 1), (72, 1), (71, 3)], True, True)
    lyric(s['s5'] + 1.0, s['s6'] + 1.6, 78, ['F', 'C', 'Dm', 'G7'], .55, None, True, True)
    lyric(s['s6'] + 3.9, s['s6'] + 9.9, 66, ['F', 'G', 'Em', 'Am'], 1.15, [(81, 2), (79, 1), (77, 1), (79, 2), (76, 2)]); [add(b, celesta(n, 1), s['s6'] + 3.9 + i * .12, .08) for i, n in enumerate((77, 81, 84, 88, 93))]
    comic(s['s6'] + 10.8, s['s7'] + .2, 108, ['F', 'G7'], .55)
    lyric(s['s7'] + .7, s['s7'] + 17.5, 76, ['C', 'Em', 'F', 'G', 'Am', 'F', 'C', 'G7'], .72, None); lyric(s['s7'] + 3.1, s['s7'] + 3.9, 76, ['C'], .4, [(84, 2)], False, False)
    lyric(s['s8'] - .1, c.TOTAL - .4, 72, ['C', 'G', 'Am', 'F', 'C', 'F', 'C'], 1.25, THEME); [add(b, celesta(n, 1), c.TOTAL - 2.6 + i * .17, .1) for i, n in enumerate((72, 76, 79, 84, 88))]
    return b

def music_ep():
    b = np.zeros(N); s = START; T = cues.TOTAL
    def comic(t0, t1, bpm, prog, v=1., mel=True):
        q = 60 / bpm; t = t0; i = 0; mm = [0, 4, 7, 4, 9, 7, 4, 2]
        while t < t1 - q:
            ch = C[prog[(i // 4) % len(prog)]]; add(b, pizz(ch[0] + (0 if i % 2 == 0 else 7 if i % 4 == 1 else 12), 1.), t, .3 * v)
            if i % 2: [add(b, pizz(n + 0, .6), t, .12 * v) for n in ch[1:]]
            if mel and i % 8 in (0, 2, 3, 5, 6): add(b, pizz(ch[1] + 12 + mm[i % 8] % 12, .8), t, .16 * v); add(b, celesta(ch[1] + 24 + mm[i % 8] % 12, .5), t, .05 * v)
            t += q; i += 1
    def lyric(t0, t1, bpm, prog, v=1., mel=None):
        q = 60 / bpm; bars = int(math.ceil((t1 - t0) / (4 * q)))
        for i in range(bars):
            ch = C[prog[i % len(prog)]]; t = t0 + i * 4 * q
            if t > t1 - .3: break
            add(b, pad([ch[0], *ch[1:]], min(4 * q + .9, t1 - t + .8)), t, .32 * v)
            for j, n in enumerate((ch[0], ch[1], ch[2], ch[3], ch[1] + 12, ch[3], ch[2], ch[1])):
                if t + j * q / 2 < t1: add(b, piano(n, 1.7), t + j * q / 2, .14 * v)
        if mel:
            t = t0
            for n, l in mel * 8:
                if t + l * q > t1: break
                if n: add(b, flute(n, l * q * .97), t, .12 * v); add(b, piano(n, 1.6), t, .13 * v)
                t += l * q
    def run(t, notes, g=.09, dt=.12): [add(b, celesta(n, 1), t + i * dt, g) for i, n in enumerate(notes)]
    LOVE = [(81, 2), (79, 1), (77, 1), (79, 2), (76, 2)]; WALK = [(76, 1), (79, 1), (84, 2), (81, 1), (79, 3)]
    lyric(.1, s['m1'] + 1.2, 84, ['C', 'F'], .8, WALK); run(.3, (72, 76, 79, 84, 88, 91), .09, .16)
    comic(s['m1'] + 1.4, s['m1'] + 6.0, 112, ['C', 'G7'], .5, False); comic(s['m1'] + 8.4, s['m2'] - .1, 104, ['Am', 'E'], .6)
    comic(s['m2'] + .2, s['e_break'] - .1, 116, ['C', 'Am', 'F', 'G7'], .8)
    lyric(s['e_break'], s['m3'], 84, ['C', 'Em', 'F', 'G'], .65, WALK)
    comic(s['m3'] + .2, s['e_wake'] - .2, 124, ['C', 'F', 'G7', 'C'], .85)
    lyric(s['e_wake'] + .4, s['e_wash'] + .2, 66, ['F', 'C', 'Dm', 'G7'], .8, LOVE)
    comic(s['e_wash'] + .3, s['e_tea'], 100, ['C', 'Am', 'F', 'G7'], .6); run(s['e_dress'] + 3.6, (79, 84, 88, 91))
    lyric(s['e_tea'], s['e_shop'] + .2, 76, ['C', 'Em', 'F', 'G'], .7, WALK)
    comic(s['e_shop'] + .3, s['e_shop'] + 6.0, 120, ['C', 'F', 'G7', 'C'], .85); lyric(s['e_shop'] + 6.0, s['e_shop'] + 17.6, 80, ['F', 'C', 'Dm', 'G7'], .5); run(s['e_shop'] + 17.0, (76, 81, 84, 88))
    comic(s['e_shop'] + 18.0, s['e_shop'] + 22.3, 126, ['Am', 'G7'], .75); run(s['e_shop'] + 23.25, (72, 79, 84, 91), .11, .08); comic(s['e_shop'] + 24.0, s['e_cafe'] - .1, 112, ['C', 'F'], .65)
    lyric(s['e_cafe'], s['e_cafe'] + 20.0, 78, ['F', 'C', 'Dm', 'G7'], .55); comic(s['e_cafe'] + 20.0, s['e_ready'] - .1, 118, ['C', 'F', 'G7', 'C'], .8)
    lyric(s['e_ready'] + .1, s['e_r1'] + .2, 70, ['Am', 'F', 'C', 'G'], .75, THEME)
    lyric(s['e_r1'] + .2, s['e_r1'] + 8.0, 68, ['C', 'Em', 'F', 'G'], .55); run(s['e_r1'] + 8.0, (77, 81, 84, 88, 93), .09)
    lyric(s['e_r1'] + 8.4, s['e_r2'] + .2, 66, ['F', 'G', 'Em', 'Am'], 1.0, LOVE)
    lyric(s['e_r2'] + .2, s['e_r2'] + 23.4, 76, ['C', 'Em', 'F', 'G', 'Am', 'F', 'C', 'G7'], .55); lyric(s['e_r2'] + 23.4, s['e_r2'] + 29.8, 60, ['F', 'Fm', 'C', 'G7'], .85, LOVE); run(s['e_r2'] + 28.2, (84, 88, 91, 96), .07, .18)
    lyric(s['e_r2'] + 29.8, s['e_end'] + .2, 84, ['C', 'G', 'Am', 'F'], .65, WALK)
    lyric(s['e_end'] + .2, T - .4, 72, ['C', 'G', 'Am', 'F', 'C', 'F', 'C'], 1.25, THEME); run(T - 2.6, (72, 76, 79, 84, 88), .1, .17)
    return b

def ir(d, k): x = noise(d) * dec(d, k); return lpf(x, 5200) / np.sqrt((x ** 2).sum())
def wet(x, d, k, g): L = fftconvolve(x, ir(d, k))[:len(x)]; R = fftconvolve(x, ir(d, k))[:len(x)]; return np.stack([x + L * g, x + R * g], 1)

def main():
    fx, bed, vo = np.zeros(N), np.zeros(N), np.zeros(N)
    for sc, t, name, g in events():
        if g <= 0: continue
        cut = max(0., -t); t += cut; t0 = START[sc] + t; lv = g * LEVEL.get(name, .4)
        if name in BEDS: d = cues.DUR[sc] - t if name != 'birds' or sc != 's1' else 5.; add(bed, loop(d, BEDS[name]), t0, lv)
        else: x = globals()[name]()[int(cut * SR):]; add(fx, x, t0, lv) if len(x) else None
    for s_ in cues.ORDER[1:]:
        if s_ not in cues.SOFT and s_ != 's1': add(fx, page(), START[s_] + .02, .3)                  # перелистывание между сценами
    duck = np.zeros(N)
    for sc, t, f, a, b_, who, _ in cues.VOICE:
        x, sr = sf.read(f'{ROOT}/audio/voice/{f}.mp3'); x = x if x.ndim == 1 else x.mean(1); x = x[int(a * sr):int(b_ * sr)]; x = resample_poly(x, SR // 100, sr // 100) if sr != SR else x
        x = hpf(fade(x, .015, .05), 90); lvl = np.sqrt(np.mean(x[np.abs(x) > np.abs(x).max() * .08] ** 2)); x = np.tanh(x / lvl * .17 * (1.05 if who == 'narr' else 1.)); add(vo, x, START[sc] + t); i = int((START[sc] + t) * SR); duck[max(0, i - SR // 8):i + len(x) + SR // 5] = 1
    for sc, t, f, a, b_, who, st in cues.LAUGH:                # живой смех и возгласы — тише речи, с естественной динамикой
        x, sr = sf.read(f'{ROOT}/audio/voice/{f}.mp3'); x = x if x.ndim == 1 else x.mean(1); x = x[int(a * sr):int(b_ * sr)]; x = resample_poly(x, SR // 100, sr // 100) if sr != SR else x
        x = hpf(fade(x, .02, .18), 90); lvl = np.sqrt(np.mean(x[np.abs(x) > np.abs(x).max() * .08] ** 2)); add(vo, np.tanh(x / lvl * .15) * dict(gasp=.75, giggle=.75, chuckle=.7).get(st, .95), START[sc] + t); i = int((START[sc] + t) * SR); duck[max(0, i - SR // 8):i + len(x)] = np.maximum(duck[max(0, i - SR // 8):i + len(x)], .5)
    k = np.ones(SR // 5) / (SR // 5); duck = fftconvolve(duck, k, 'same'); mus = music_ep() if EP else music()
    mix = wet(mus * .62, 2.2, 2.8, .5) * (1 - .52 * duck)[:, None] + wet(bed, .6, 8, .2) * (1 - .35 * duck)[:, None] + wet(fx * .75, .9, 6.5, .22) + wet(vo, .5, 11, .10) * 1.5
    n = int(1.6 * SR); mix[-n:] *= (np.linspace(1, 0, n) ** 1.3)[:, None]; mix = np.tanh(mix * 1.15) / np.tanh(1.15); mix *= .89 / np.abs(mix).max(); os.makedirs(f'{ROOT}/out', exist_ok=True); sf.write(f"{ROOT}/out/{'audio_ep' if EP else 'audio'}.wav", mix.astype(np.float32), SR)
    r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print('длительность', round(len(mix) / SR, 2), 'RMS дБ', round(r(mix), 1), 'голос', round(r(vo[duck > .5]), 1), 'музыка под голосом', round(r(mus[duck > .5] * .62 * .48), 1))
if __name__ == '__main__': main()
