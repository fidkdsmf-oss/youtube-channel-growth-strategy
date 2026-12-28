"""Проверка движения без рендера: рывки, провалы стоп, кисти далеко от цели. python check.py s1 s2 …"""
import sys, os, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film.core import *
from film import cues
for sn in sys.argv[1:]:
    reset_scene(); S_ = getattr(importlib.import_module('film.scenes.part1' if sn < 's4' else 'film.scenes.part2'), sn.upper())(); from film.actor import Actor
    acts = {k: v for k, v in vars(S_).items() if isinstance(v, Actor)}; prev = {}; cam = None; cuts = []; orig = S_.cam
    S_.cam = lambda t, shots, **k: (cuts.__setitem__(slice(None), [x[0] for x in shots]), orig(t, shots, **k)); bad = {}
    for f in range(round(cues.DUR[sn] * FPS)):
        t = f / FPS; S_.at(t); cut = any(0 <= t - c < 1.01 / FPS for c in cuts); cp = S_.c.o.location.copy()
        if cam is not None and not cut and (cp - cam).length > .45: bad.setdefault('камера', []).append((round(t, 2), round((cp - cam).length, 2)))
        cam = cp
        for n, A in acts.items():
            for b in ('pelvis', 'head', 'handL', 'handR', 'footL', 'footR'):
                p = A.F[b].translation.copy(); q = prev.get((n, b))
                if q is not None and not cut and (p - q).length > (.34 if 'hand' in b else .26): bad.setdefault(f'{n}.{b} рывок', []).append((round(t, 2), round((p - q).length, 2)))
                if 'foot' in b and A.pitch == 0 and p.z < getattr(A, 'ground', 0) + .1: bad.setdefault(f'{n}.{b} ниже пола', []).append((round(t, 2), round(p.z, 2)))
                prev[n, b] = p
    print(sn, 'OK' if not bad else ''); [print('  ', k, v[:8], len(v)) for k, v in bad.items()]
