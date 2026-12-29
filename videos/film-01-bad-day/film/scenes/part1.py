"""Сцены 0–3: книга, спальня, ванная, сборы."""
from ..stage import *

class S0(Scene):
    """Книга на столе открывается, камера ныряет в картинку."""
    def __init__(s):
        p = f'{ROOT}/out/first.jpg'; s.S = sets.book(p if os.path.exists(p) else None); s.c = Cam()
        s.sheets = [Sheet(24, 6, paint(0xf4e6c8, .9, .05, 1.5), .006, name='page') for _ in range(3)]
    def at(s, t):
        S = s.S; k = ease(t, 1.7, 3.1); S.cover.rotation_euler.y = -pi * .985 * k; S.motes.at(t)
        for i, sh in enumerate(s.sheets):
            q = ease(t, 2.05 + i * .28, 3.35 + i * .22)
            def f(u, v, q=q, i=i):
                a = pi * .97 * q - .0; bend = math.sin(q * pi) * 1.0 * (u - .3); an = a - bend * u; return 3.04 * u * np.cos(an), (v - .5) * 4.5, .6 + .012 * (3 - i) * (1 - q) + .02 * q * i + 3.04 * u * np.sin(an) * (1 if q < 1 else 1)
            sh.set(f, round(q, 4))
        art = S.art; end = art + V((0, 0, 1)); h = S.arth
        P = kf(t, (0, (2.6, -7.4, 6.4)), (1.8, (1.75, -4.9, 7.2)), (3.4, (1.58, -1.6, 7.)), (5.2, (1.55, -.02, .58 + h / 2 / math.tan(math.atan(18 / 50)) * .97))); T_ = kf(t, (0, (1.0, .3, .3)), (1.8, (1.5, 0, .4)), (3.4, (1.55, -.0, .5)), (5.2, (1.55, 0, .58)))
        s.c.set(P, T_, 50, 9, t=t, hand=.012 * (1 - ease(t, 3.6, 5.)))

class S1(Scene):
    """06:00. Будильник, промах, падение, разбитые часы."""
    def __init__(s):
        S = s.S = sets.bedroom(); s.A = Actor('hero'); s.c = Cam(); S.keys.location = S.hook; [setattr(h, 'location', (2.2 + i * .3, 4.46, 4.13)) for i, h in enumerate(S.hang)]; S.phone.location = (1.14, 3.95, S.top); S.phone.rotation_euler.z = .3; show(S.shirt.o, False)
        s.pil = Fall((-.5, 3.9, 1.5), (3.6, -3.4, 5.2), (3, 5, 2), .17, (0, 0, 40)); s.pilr = Fall((-.95, 4.12, 1.4), (0, 0, 0), (0, 0, 0), .1)
    def at(s, t):
        S, A = s.S, s.A; A.reset(); S.door.set(0); S.motes.at(t, k=1.); A.mess = .55
        ring = float(1.5 < t < 8.45); push = ease(t, 8.05, 8.45)
        # часы: стоят → сдвинуты рукой → летят → разбиваются
        TL = 9.5
        if t < TL:
            q = clamp((t - 8.55) / (TL - 8.55)); p = V((.74 + push * .42, 4.18 - push * .18, S.top)); e = V((1.95, 3.05, .0)); p = V((lerp(p.x, e.x, q), lerp(p.y, e.y, q), lerp(p.z, e.z, q) + 2.2 * q * (1 - q))); S.clock.set(p, (q * 5.5, q * 1.5, -.25 + push * .5 + q), ring * (1 + .6 * (t < 3.7)) if t < 8.45 else 0, t)
        else: S.clock.set((1.95, 3.05, .02), broken=t - TL)
        # тело: спит на спине → приподнимается → тянется → скатывается → падает ничком → переворачивается
        side = ease(t, 6.5, 7.4); lean = ease(t, 7.5, 8.3); f = clamp((t - 8.42) / .5); ff = f * f; roll = ease(t, 10.35, 11.05); wake = ease(t, 4.2, 4.7) * (1 - ease(t, 6.0, 6.5))
        x = lerp(-.95, -.36, side) + lean * .18; y = 2.42 - side * .3 - lean * .1; z = 1.38 + side * .1
        A.heading = pi; A.pitch = pi / 2; A.spin = math.radians(68 * side + 14 * lean)
        if f > 0: bn = .12 * math.exp(-(t - 8.92) * 6) * abs(math.sin((t - 8.92) * 14)) if t > 8.92 else 0; x = lerp(x, .72, min(1, f * 1.05)); y = lerp(y, 1.5, f); z = lerp(z, .3, ff) + bn; A.spin = lerp(A.spin, pi, f)
        if roll: x = lerp(.72, 1.22, roll); z = .3 + .17 * math.sin(roll * pi); A.spin = pi + pi * roll
        A.hip = V((x, y, z)); A.breath = 1.6; hit = clamp(1 - (t - 8.92) / .5) if t > 8.92 else 0
        up = side * (1 - f); A.spine = [.25 * up + .1 * wake, 0, 0]; A.head = [-.35 * up - .12 * wake - .35 * (f > 0) * (1 - roll) + .3 * hit, 0, .15 * math.sin(t * 1.1) * (1 - side)]
        if t < 6.5: A.head[2] += .28 * math.sin(clamp((t - 4.4) / 1.4) * pi)
        for n, sx in (('L', -1), ('R', 1)):
            bend = .28 * side * (1 - f); A.feet[n] = A.b(sx * .19 + .05 * math.sin(t * 11 + sx) * pulse(t, 8.4, 9.1), bend + (.28 if n == 'R' else 0) * lean * (1 - f) + (-.35 * abs(math.sin((t - 8.6) * 7 + sx)) * pulse(t, 8.45, 9.1, .15)), -HIP + .05 + bend * .5); A.fpitch[n] = -.5 * (1 - roll)
            rest = A.b(sx * .2, .33, .2 + .1 * (sx > 0)); floor = A.b(sx * .72, .06 if roll < .5 else -.02, 1.35 - .75 * roll)
            A.hands[n] = lp(rest, floor, ease(t, 8.45, 8.9)); A.curl[n] = .3 + .25 * roll; A.poles[n] = A.body().to_3x3() @ V((sx * 1., -.15, -.3)); A.palm[n] = (A.body().to_3x3() @ V((0, -1 if t < 8.9 else (1 if roll < .5 else 1), 0)))
            A.hdir[n] = A.body().to_3x3() @ V((-sx * .8, .1, -.4)) if t < 8.6 else A.body().to_3x3() @ V((sx * .3, 0, 1 - 1.6 * roll))
        if 6.5 < t < 8.75:                                    # нижняя (левая) рука тянется перед лицом: шарит по тумбочке, мажет, потом сбивает часы
            pat = kf(t, (6.5, tuple(A.b(-.2, .33, .2))), (7.05, (.62, 3.25, 1.75)), (7.35, (.8, 3.64, 1.42)), (7.6, (.76, 3.58, 1.64)), (7.8, (.86, 3.68, 1.42)), (8.05, (.8, 3.6, 1.8)), (8.3, (.88, 3.84, 1.55)), (8.75, (1.0, 3.5, 1.2)))
            A.hands['L'] = lp(A.hands['L'], pat, ease(t, 6.5, 6.9) * (1 - ease(t, 8.5, 8.75))); A.hdir['L'] = V((.35, .85, -.3)); A.palm['L'] = V((-.2, 0, -1)); A.curl['L'] = .12; A.poles['L'] = V((.6, -.8, .45))
        if t > 12.5: k = pulse(t, 12.6, 14.9, .3); A.hands['R'] = lp(A.hands['R'], A.b(.16, .52, 1.32), k * 0)
        A.face = faces(t, (0, 'sleep'), (2.0, {**FACES['sleep'], 'brow': -.7, 'ang': -.3, 'smile': -.4}), (4.75, 'oneeye'), (6.6, 'groggy'), (7.4, 'effort'), (8.35, 'surprise'), (8.9, 'pain'), (11.15, 'surprise'), (11.75, 'annoyed'), (14.2, 'defeat'), trans=.22); A.blink = t > 11.3
        if t > 11.1: A.head[2] += -.35 * pulse(t, 11.15, 12.0, .25); A.head[1] += .05 * math.sin(t * 2)
        A.gaze = [.75 * pulse(t, 11.15, 12.0, .15), -.2 * pulse(t, 11.15, 12., .15)]
        talk(A, 's1', 'hero', t); A.apply(t)
        sets.blanket(S, ease(t, 8.3, 9.3), 1 - ease(t, 7.4, 8.4), math.sin(t * 1.9) if t < 6.5 else 0, lerp(-.95, -.45, side))
        if t < 8.5: S.pillow.rotation_mode = 'XYZ'; S.pillow.location = (lerp(-.95, -.7, side), 4.12, 1.33); S.pillow.rotation_euler = (.12, 0, 0)
        else: s.pil.put(S.pillow, t - 8.5)
        for o, (px, py, a) in zip(S.slip, ((1.75, .5, 20), (2.15, .25, -35))): o.location = (px, py, .05); show(o, False)
        face = A.eye_pos()
        s.cam(t, [
            (0, [(0, (3.9, -4.6, 4.4), (-.4, 3.0, 2.4), 34), (2.35, (3.2, -3.5, 3.9), (-.25, 3.2, 2.1), 37)], dict(f=9)),
            (2.35, [(2.35, (1.25, 1.5, 2.35), (.72, 4.15, 1.72), 74), (3.6, (1.05, 1.75, 2.2), (.72, 4.15, 1.7), 80)], dict(f=4, shake=.006)),
            (3.6, [(3.6, (.75, 2.35, 3.05), (-.93, 4.05, 1.62), 62), (6.4, (.45, 2.6, 2.95), (-.93, 4.05, 1.62), 68)], dict(f=5, focus=lambda t: face)),
            (6.4, [(6.4, (3.3, -.3, 3.7), (.2, 3.5, 1.6), 44), (8.1, (3.0, .0, 3.3), (.38, 3.5, 1.55), 46), (8.8, (3.2, -.9, 2.8), (.45, 2.4, .8), 42), (9.3, (3.2, -.9, 2.7), (.6, 2.3, .6), 42)], dict(f=8, shake=.05 * hit)),
            (9.3, [(9.3, (2.75, .6, 1.7), (1.8, 2.95, .35), 46), (10.4, (2.6, .75, 1.6), (1.8, 2.9, .2), 50)], dict(f=6, shake=.03 * pulse(t, 9.48, 9.75, .06))),
            (10.4, [(10.4, (1.35, 1.35, 3.6), (1.1, 3.05, .4), 46), (11.4, (1.4, 1.75, 3.25), (1.2, 3.1, .45), 56), (14.8, (1.35, 2.0, 2.75), (1.22, 3.13, .5), 60)], dict(f=6, focus=lambda t: face)),
        ])
    SFX = [(0, 'birds', .5), (1.5, 'alarm', 1.), (4.3, 'creak', .5), (6.5, 'cloth', .6), (7.05, 'creak', .6), (7.36, 'pat', .7), (7.8, 'pat', .8), (8.15, 'creak', .9), (8.3, 'clockhit', .8), (8.45, 'whoosh', .6), (8.92, 'thud', 1.), (9.1, 'cloth', .6), (9.5, 'smash', 1.), (9.95, 'spring', .6), (10.4, 'cloth', .6)]

class S2(Scene):
    """Ванная: паста, щётка, упавшая щётка, пропавшая вода, зеркало."""
    def __init__(s):
        S = s.S = sets.bathroom(); A = s.A = Actor('hero'); s.c = Cam(); s.f = Fall((.55, 1.75, 3.2), (.5, -.6, .8), (6, 3, 4), .05, (90, 0, 55), (0, 0, 0)); s.end = s.f.at(1.6)
    def at(s, t):
        S, A = s.S, s.A; A.reset(); A.mess = .5; A.ground = 0; bend = pulse(t, 7.75, 9.35, .55); lean = pulse(t, 9.3, 11.3, .4)
        A.stand(0, 1.28 - .12 * bend, 0); A.hip.z -= .62 * bend; A.hip.y -= .18 * bend; A.pelv = [-.55 * bend - .1 * lean, 0, 0]; A.spine = [.75 * bend + .12 * lean + .08, 0, -.12 * pulse(t, 9.4, 11.1)]; A.head = [-.1 * lean, 0, 0]
        if 7.7 <= t < 9.4: A.stand(-.45, .75, -1.2); A.hip.z -= .62 * bend
        else: A.feet = {'L': V((-.2, 1.28, 0)), 'R': V((.2, 1.28, 0))}
        A.face = faces(t, (0, 'tired'), (2.0, 'effort'), (3.7, 'brush'), (5.95, 'surprise'), (7.0, 'sigh'), (7.7, 'tired'), (9.4, 'tired'), (10.75, 'surprise'), (12.7, 'annoyed'), (13.0, 'sad'), (13.9, 'defeat'), trans=.3)
        # головные движения
        A.head[0] += -.28 * pulse(t, 1.6, 3.7, .4) - .35 * pulse(t, 6.2, 7.7, .3) - .25 * pulse(t, 9.4, 10.9, .35) - .32 * ease(t, 13.2, 14.6); A.head[1] += .1 * pulse(t, 3.7, 6., .4) * math.sin(t * 1.4) + .12 * pulse(t, 11.1, 12.7, .3)
        A.hip.z -= .05 * ease(t, 13.0, 14.4); A.spine[0] += .14 * ease(t, 13.0, 14.6); A.shr = 0
        A.gaze = [0, -.5 * pulse(t, 10.7, 11.7, .2) - .3 * pulse(t, 1.8, 3.6)]
        talk(A, 's2', 'hero', t); A.apply(t)
        mouth = A.F['head'] @ V((0, .4, A.headC - .185)); osc = math.sin(t * 19) * .055; bk = pulse(t, 3.75, 6.05, .3)
        ph = V((.1, 1.86, 2.62)); br_h = ph + V((.12, 0, .02))                   # щётка в руках над раковиной
        slip = 6.05; got = 8.55; e_p, e_q = s.end
        # матрицы щётки: у раковины (ось Y влево, щетина вверх) и у рта (щетина к зубам)
        m0 = mat((0, 1, 0), (-1, 0, 0), (0, 0, 1), br_h + V((.12, 0, 0))); m1 = mat((0, 0, 1), (-1, 0, 0), (0, -1, 0), mouth + V((.25 + osc, .055, .0)))
        k = ease(t, 3.55, 3.95); q0, q1 = m0.to_quaternion(), m1.to_quaternion(); M = Matrix.Translation(m0.translation.lerp(m1.translation, k)) @ q0.slerp(q1, max(0., min(1., k))).to_matrix().to_4x4()
        if t >= slip: s.f.put(S.brush, t - slip); 
        else: put(S.brush, M)
        hr = M @ V((0, -.3, 0))
        if t < slip:
            A.reach('R', hr + V((.0, -.02, .0)), ease(t, .0, .1), (-.55, .45, .35) if k > .5 else (-.6, .75, .1), (-.2, .2, 1) if k < .5 else (-.6, -.6, .3), .75)
        else:
            A.hands['R'] = lp(hr, A.hang('R', .12), ease(t, 6.1, 6.7)); A.curl['R'] = lerp(.2, .4, ease(t, 6.1, 6.7))
            if t > 7.7:
                rb = e_p + V((0, 0, .1)); A.hands['R'] = lp(A.hands['R'], rb + V((-.05, -.05, .13)), pulse(t, 7.75, 9.3, .55) if t > got else ease(t, 7.8, 8.45)); A.hdir['R'] = V((.1, .2, -1)); A.palm['R'] = V((-.6, .5, 0)); A.curl['R'] = .3 + .5 * ease(t, 8.4, 8.6)
        # тюбик: левая рука выдавливает
        sq = pulse(t, 2.0, 3.5, .35); tp = m0 @ V((0, .27, .1)); pas = mat((1, 0, 0), (.25, -.45, -.86), (0, .86, -.45), tp + V((-.09, .16, .36))); rest = mat((1, 0, 0), (0, 1, 0), (0, 0, 1), (-.45, 2.3, 1.92)); kp = ease(t, 1.1, 1.9) * (1 - ease(t, 3.5, 4.0)); qa, qb = rest.to_quaternion(), pas.to_quaternion(); PM = Matrix.Translation(rest.translation.lerp(pas.translation, kp)) @ qa.slerp(qb, max(0., min(1., kp))).to_matrix().to_4x4(); put(S.paste, PM); S.paste.scale = (1 + .1 * sq, 1, 1 - .25 * sq); S.cap.location = (-.3, 2.12, 1.86) if t > .9 else (-.45, 2.6, 1.86)
        if t < 4.0: A.reach('L', PM @ V((0, -.12, .02)), ease(t, .5, 1.1) * (1 - ease(t, 3.6, 4.0)), (.55, .8, -.1), (.5, -.3, .2), .55 + .25 * sq)
        elif t < 9.4: A.hands['L'] = lp(A.hang('L'), (-.62, 1.86, 1.98), pulse(t, 4.0, 7.6, .4)); A.hdir['L'] = lp((0, .2, -1), (0, 1, -.1), pulse(t, 4., 7.6, .4)); A.palm['L'] = lp((1, .2, 0), (0, 0, -1), pulse(t, 4., 7.6, .4)); A.curl['L'] = .15
        show(S.blob, 2.15 < t < 7); S.blob.scale = (1, max(.02, ease(t, 2.15, 3.3)), 1); S.blob.location = (0, .2 * (1 - max(.02, ease(t, 2.15, 3.3))), 0); show(S.brush, not (got < t < 99))
        # щётка в кулаке после подъёма
        if t > got: show(S.brush, True); A.apply(t); (A.hold(S.brush, 'R', R('Z', 90) @ T(0, .1, 0)) if t < 9.35 else put(S.brush, mat((0, 0, 1), (-1, 0, 0), (0, -1, 0), (.62, 2.35, 1.9))))
        # кран
        th = V((.3, 2.82, 2.06)); tk = pulse(t, 9.45, 11.0, .35)
        if t > 9.35: A.hands['R'] = lp(A.hands['R'], th + V((.08, -.2, .06)), tk); A.hdir['R'] = lp((0, .1, -1), (-.2, .95, -.12), tk); A.palm['R'] = lp((-1, .2, 0), (-.2, .1, -1), tk); A.curl['R'] = lerp(.3, .55, tk); A.hands['L'] = lp(A.hang('L'), (-.62, 1.86, 1.98), ease(t, 9.4, 9.9)); A.hdir['L'] = V((0, 1, -.1)); A.palm['L'] = V((0, 0, -1)); A.curl['L'] = .15
        S.tap[1].rotation_euler.z = -1.6 * ease(t, 9.85, 10.25) - .5 * ease(t, 10.5, 10.7) + .4 * ease(t, 10.7, 10.85); S.tap[0].rotation_euler.z = 0
        show(S.stream, 10.0 < t < 10.32); S.stream.scale = (lerp(1, .5, seg(t, 10.1, 10.3)), lerp(1, .5, seg(t, 10.1, 10.3)), 1); (S.drops.burst(t - 10.05, (0, 2.42, 1.9), .7, 1.6, floor=1.87) if t < 11 else S.drops.off())
        dr = 0; show(S.drip, False)
        for h in (10.55, 10.95, 11.7):
            if h - .25 < t < h + .2: q = max(0, t - h); show(S.drip, True); S.drip.location = (0, 2.42, 2.28 - 11 * q * q); S.drip.scale = [clamp((t - h + .25) / .25, .2, 1)] * 3
        A.apply(t); show(S.front, t >= 11.05 or t < 11.05); show(S.mirror, not (2.0 <= t < 3.6 or 11.05 <= t < 12.75)); show(S.sconce, not (2.0 <= t < 3.6 or 11.05 <= t < 12.75)); S.motes.at(t)
        for q in A.sets['home']: pass
        s.cam(t, [
            (0, [(0, (-2.3, -2.6, 4.3), (.1, 3.0, 3.3), 46), (2.0, (-1.8, -1.9, 4.15), (.05, 3.0, 3.45), 54)], dict(f=9)),
            (2.0, [(2.0, (.95, 2.8, 3.75), (.06, 1.8, 2.72), 46), (3.6, (.85, 2.7, 3.55), (.04, 1.82, 2.72), 52)], dict(f=11)),
            (3.6, [(3.6, (-1.6, -1.6, 4.0), (-.2, 3.0, 3.6), 66), (6.15, (-1.45, -1.3, 3.95), (-.22, 3.0, 3.6), 74)], dict(f=9, focus=(-.1, 4.5, 3.6))),
            (6.15, [(6.15, (2.5, -.9, 1.15), (.45, 1.3, .7), 34), (7.7, (2.35, -.8, 1.0), (.5, 1.3, .5), 36)], dict(f=6)),
            (7.7, [(7.7, (3.3, -1.3, 2.9), (.1, 1.4, 2.0), 38), (9.4, (3.1, -1.1, 3.1), (.1, 1.45, 2.5), 40)], dict(f=9)),
            (9.4, [(9.4, (-1.55, 1.15, 3.0), (.1, 2.6, 2.12), 58), (11.05, (-1.35, 1.35, 2.75), (.08, 2.55, 2.15), 66)], dict(f=6)),
            (11.05, [(11.05, (.45, 2.93, 3.75), (.0, 1.3, 3.42), 25), (12.75, (.36, 2.9, 3.7), (.0, 1.3, 3.46), 29)], dict(f=9, focus=lambda t: A.eye_pos())),
            (12.75, [(12.75, (-1.35, -1.25, 3.95), (-.2, 3.0, 3.55), 60), (15.0, (-1.1, -.6, 3.85), (-.16, 3.0, 3.52), 74)], dict(f=9, focus=(-.05, 4.5, 3.5))),
        ])
    SFX = [(1.0, 'cap', .6), (2.2, 'squeeze', .6), (3.8, 'brush', .8), (6.05, 'whoosh', .3), (6.5, 'clack', .9), (6.8, 'clack', .5), (7.0, 'sigh', .6), (7.8, 'cloth', .5), (9.85, 'tap', .8), (10.0, 'water', .9), (10.32, 'gurgle', .8), (10.7, 'drip', .8), (11.1, 'drip', .8), (11.85, 'drip', .7), (13.2, 'sigh', .5)]

class S3(Scene):
    """Шкаф, рубашка, костюм, телефон, дверь и забытые ключи."""
    def __init__(s):
        S = s.S = sets.bedroom(); s.A = Actor('hero'); s.c = Cam(); show(S.clock.root, False); S.clock.set((1.9, 3, .02), broken=4.); S.pillow.location = (-1.2, 4.15, 1.4); S.pillow.rotation_euler = (.15, 0, .3); sets.blanket(S, 0, 0)
        s.lit = area(0xffe6c8, 38, (2.95, 4.9, 2.6), (2.95, 3., 3.4), 1.2)
        s.w1 = Walk([(3.6, 2.5), (4.2, 3.2), (4.95, 3.75)], 8.55, 9.95, heading_end=0); s.w2 = Walk([(4.95, 3.75), (5.0, 5.9)], 10.4, 11.6, step=.85)
        for o in s.kids(S.clock.root): show(o, False)
    @staticmethod
    def kids(o): return list(o.children_recursive)
    def at(s, t):
        S, A = s.S, s.A; A.reset(); suit = t >= 4.45; A.wear('suit' if suit else 'home'); A.mess = .5 * (1 - ease(t, 6.3, 6.9)); S.motes.at(t); wx, wy = S.wc, S.wy; P = S.phone; inside = t < 2.3
        for sd, o in S.wd: o.rotation_euler.z = sd * 1.95 * ease(t, .25, .95) * (1 - ease(t, 4.45, 4.46))
        s.lit.data.energy = 38 if inside else 0; S.wback.visible_camera = not inside; S.back.visible_camera = not inside
        # вешалки раздвигаются руками
        g = ease(t, 1.1, 1.5), ease(t, 1.7, 2.1)
        for i, h in enumerate(S.hang):
            x0 = 2.18 + i * .31; L_ = x0 - (.28 - i * .1 if i < 3 else 0) * 0; tgt = (2.12 + i * .16) if i < 3 else (3.78 - (5 - i) * .16); x = lerp(x0, tgt, g[0] if i < 3 else g[1]); h.location = (x, wy, 4.13); h.rotation_euler = (math.sin(t * 7 + i) * .1 * math.exp(-max(0, t - (1.5 if i < 3 else 2.1)) * 2) * (t > 1.1), 0, .12 * math.sin(i * 2)); show(h, True); [show(c, not (i == 1 and t > 2.3)) for c in h.children]
        S.keys.location = S.hook; S.keys.rotation_euler = (0, .02 * math.sin(t * 2) + .5 * math.exp(-max(0, t - 11.62) * 1.3) * math.sin((t - 11.62) * 9) * (t > 11.62), 0)
        P.location = (1.14, 3.95, S.top); P.rotation_euler = (0, 0, .3); dr = 0.; press = 0.; show(S.shirt.o, False)
        if t < 4.45:                                         # у шкафа, рубашка падает
            A.stand(2.95, 2.95 + .0, 0); A.face = faces(t, (0, 'tired'), (1.1, 'annoyed'), (2.1, 'interest'), (3.0, 'smile'), (3.35, 'surprise'), (3.85, 'defeat'), trans=.25); fall = clamp((t - 3.25) / .55); ho = ease(t, 2.35, 2.75)
            for n, sx in (('L', -1), ('R', 1)):
                hd = (wx + sx * .1, wy - .55, 2.35); op = lp(hd, (wx + sx * 1.25, wy - 1.25, 2.5), ease(t, .25, .95)); A.hands[n] = lp(op, A.hang(n, .1), ease(t, .95, 1.4)); q = g[0] if n == 'L' else g[1]; st = 1.0 if n == 'L' else 1.6
                k = pulse(t, st - .3 + .15 * (n == 'L'), st + .8, .36); A.hands[n] = lp(A.hands[n], (wx + sx * lerp(.08, .55, q), wy - .3, 3.45), k); A.hdir[n] = V((sx * .1, 1, .15)); A.palm[n] = V((sx, .2, 0)); A.curl[n] = .35
                if t > 1.95: hh = V((wx + sx * .3, lerp(wy - .35, 3.5, ho), lerp(3.7, 2.92, ho))); A.hands[n] = lp(A.hands[n], hh, ease(t, 1.95, 2.4)); A.hdir[n] = lp(A.hdir[n], (-sx * .2, .9, .3), ho); A.palm[n] = V((-sx, 0, -.3)); A.curl[n] = .7 - .5 * ease(t, 3.2, 3.35)
                A.hands[n] = lp(A.hands[n], A.hang(n, .1), ease(t, 3.6, 4.1))
            A.head[0] += -.5 * pulse(t, 3.4, 4.6, .3) + .05; A.head[2] += .25 * math.sin(t * 2.6) * pulse(t, .9, 2.3, .3); A.spine[0] = .06 + .1 * ease(t, 3.8, 4.3)
            if t > 2.3:
                show(S.shirt.o, True); cy = lerp(wy - .3, 3.72, ho); cz = lerp(3.62, 3.0, ho); qf = fall * fall
                def f(u, v): X = wx + (u - .5) * (.75 - .1 * v * 0) + .04 * np.sin(v * 9 + t * 3); Z = cz - (1 - v) * 1.15; Y = cy + .05 * np.sin(u * 11 + v * 3) + .05 * np.sin(v * 5 + t * 5) * (1 - v); hx = wx + (u - .5) * .8 + .1 * np.sin(v * 9); hy = 3.62 + (v - .5) * .62 + .08 * np.sin(u * 8); hz = .06 + .11 * np.abs(np.sin(u * 9 + v * 4) * np.cos(v * 8 - u * 3)); k = np.clip(qf * 1.25 - .25 * v, 0, 1); return X * (1 - k) + hx * k, Y * (1 - k) + hy * k + .12 * np.sin(u * 6 + t * 9) * np.sin(k * pi), Z * (1 - k) + hz * k
                S.shirt.set(f, round(t, 3))
        elif t < 7.45:                                       # застёгивает пиджак, поправляет волосы — «в зеркало»
            A.stand(2.0, 1.9, pi + .12); A.pelv = [0, .03 * math.sin(t * 2), 0]; A.face = faces(t, (4.4, 'tired'), (5.0, 'effort'), (6.1, 'interest'), (6.75, 'cool'), trans=.3); bt = seg(t, 4.5, 5.9)
            for n, sx in (('L', -1), ('R', 1)): A.hands[n] = A.b(sx * (.1 + .02 * math.sin(t * 13)), .43, lerp(.5, .22, bt) + .015 * math.sin(t * 15 + sx) - .02); A.hdir[n] = A.b(-sx * .8, .55, .25) - A.b(0, 0, 0); A.palm[n] = A.b(-sx * .3, -1, 0) - A.b(0, 0, 0); A.curl[n] = .55 + .15 * math.sin(t * 13 + sx)
            A.head[0] += -.38 * (1 - ease(t, 5.7, 6.1)); q = ease(t, 5.95, 6.35); com = ease(t, 6.35, 6.95); hp = A.b(lerp(.2, .32, com), lerp(.42, .02, com) + .45 * math.sin(q * pi), lerp(1.98, 2.02, com)); A.hands['R'] = lp(A.hands['R'], hp + V((0, 0, -.05)), q * (1 - ease(t, 7.0, 7.4))); A.hdir['R'] = lp(A.hdir['R'], A.b(-.6, -.25, .7) - A.b(0, 0, 0), q); A.palm['R'] = lp(A.palm['R'], A.b(-.4, -.4, -.8) - A.b(0, 0, 0), q); A.curl['R'] = lerp(A.curl['R'], .3, q); A.poles['R'] = A.b(1, .2, -.4) - A.b(0, 0, 0)
            A.hands['L'] = lp(A.hands['L'], A.b(-.03, .42, .78), pulse(t, 6.0, 7.2, .3)); A.head[1] += .1 * pulse(t, 6.2, 7.3, .3)
        elif t < 8.55:                                       # берёт телефон
            A.stand(1.15, 2.95, 0); k = pulse(t, 7.45, 8.05, .25); A.spine = [.32 * k, 0, 0]; A.pelv = [-.12 * k, 0, 0]; A.look = V((1.14, 3.95, 1.4)) if t < 8.1 else None; A.face = faces(t, (7, 'neutral'), (8.0, 'cool'), trans=.25); A.hands['R'] = lp(A.hang('R', .3), (1.2, 3.72, 1.42), ease(t, 7.4, 7.72)); A.hdir['R'] = V((-.1, .95, -.4)); A.palm['R'] = V((-.2, 0, -1)); A.curl['R'] = .3 + .3 * ease(t, 7.65, 7.8)
            if t > 7.8: q = ease(t, 7.85, 8.4); A.hands['R'] = lp(A.hands['R'], A.b(.42, .1, .12), q); A.hdir['R'] = lp((-.1, .95, -.4), (0, .1, -1), q); A.palm['R'] = lp((-.2, 0, -1), (-1, .2, 0), q)
            A.heading = -.9 * ease(t, 8.1, 8.6)
        else:                                                # дверь
            out = t > 11.55
            if t < 10.6: s.w1.do(A, t); A.look = V((4.8, 5, 2.9))
            elif t < 12.6: s.w2.do(A, t); A.heading += -2.8 * ease(t, 11.25, 11.6)
            else:
                k = ease(t, 12.75, 13.1); ex = ease(t, 14.45, 14.95); A.stand(5.02, lerp(6.3, 5.75, k) + ex * .5, pi - .1); A.spine = [.32 * k * (1 - ex), 0, 0]; A.pelv = [-.15 * k * (1 - ex), 0, 0]
            hk = pulse(t, 9.75, 10.75, .25); dr = 1.35 * ease(t, 10.15, 10.75) * (1 - ease(t, 11.3, 11.62)) + 1.35 * ease(t, 12.6, 12.95) * (1 - ease(t, 14.75, 15.2)); press = pulse(t, 9.95, 10.35, .12) + pulse(t, 12.5, 12.75, .1); S.door.set(-dr, press)
            if t < 11: h = S.door.handle(1, .18); A.reach('R', h + V((0, -.03, .02)), hk, (-.35, .92, -.1), (0, .15, -1), .75, A.hands['R'])
            A.face = faces(t, (8.5, 'cool'), (12.7, 'panic'), (13.75, 'annoyed'), trans=.2)
            if t > 12.6:
                k = pulse(t, 13.45, 14.6, .35); kp = S.hook + V((.0, -.06, -.22)); A.look = A.b(-.3, 3, 1.4) if t < 13.35 else S.hook; A.lookw = 1 - ease(t, 14.3, 14.7) * .6; tapk = pulse(t, 12.7, 13.5, .2)
                A.hands['L'] = A.b(-.42, .22 + .05 * math.sin(t * 16), .02 + .04 * math.sin(t * 16)) if tapk > .01 else A.hang('L'); A.hands['R'] = lp(A.hang('R', .15), kp + V((.17, .02, .03)), k); A.hdir['R'] = lp((0, 0, -1), (-1, -.1, -.05), k); A.palm['R'] = lp((1, 0, 0), (0, 1, .1), k); A.curl['R'] = .25 + .55 * ease(t, 13.85, 14.0)
        talk(A, 's3', 'hero', t); A.apply(t)
        if 7.78 < t < 8.42: A.hold(P, 'R', R('X', 90) @ T(0, -.08, -.02))
        else: P.rotation_mode = 'XYZ'; P.location = (1.14, 3.95, S.top); P.rotation_euler = (0, 0, .3); P.scale = (1, 1, 1)
        show(P, t <= 8.42)
        for o in s.kids(S.keys): show(o, t < 14.6)
        if t > 13.95: S.keys.location = A.palm_at('R', .1) + V((0, 0, .06))
        face = A.eye_pos()
        s.cam(t, [
            (0, [(0, (3.0, 5.75, 3.35), (2.93, 3.0, 3.25), 27), (2.3, (2.93, 5.5, 3.4), (2.93, 3.0, 3.35), 31)], dict(f=9, focus=lambda t: face)),
            (2.3, [(2.3, (.2, -.6, 3.3), (2.9, 3.4, 2.7), 42), (3.3, (.25, -.4, 3.2), (2.9, 3.4, 2.6), 44), (4.45, (.35, -.2, 2.9), (2.9, 3.35, 2.1), 44)], dict(f=9)),
            (4.45, [(4.45, (1.75, -.9, 2.75), (2.0, 1.9, 2.55), 62), (5.6, (1.7, -.9, 2.8), (2.0, 1.9, 2.55), 62), (6.2, (1.65, -1.1, 3.6), (2.0, 1.9, 3.4), 44), (7.45, (1.7, -.95, 3.65), (2.0, 1.9, 3.45), 47)], dict(f=6, focus=lambda t: lp(A.b(0, .3, .4), face, ease(t, 5.6, 6.2)))),
            (7.45, [(7.45, (3.7, 1.0, 2.9), (1.0, 3.5, 2.2), 42), (8.55, (3.8, .7, 3.0), (1.2, 3.3, 2.5), 42)], dict(f=8)),
            (8.55, [(8.55, (1.4, -1.6, 3.4), (4.2, 3.6, 2.5), 38), (10.2, (2.0, -1.0, 3.3), (4.9, 4.8, 2.5), 42), (11.75, (2.3, -.6, 3.2), (5.1, 5.0, 2.5), 44)], dict(f=11)),
            (11.75, [(11.75, (5.3, 1.7, 3.4), (4.45, 4.8, 3.1), 60), (12.65, (5.2, 2.0, 3.35), (4.4, 4.8, 3.08), 68)], dict(f=6, focus=(4.31, 4.7, 3.0))),
            (12.65, [(12.65, (4.15, .8, 3.6), (4.72, 5.1, 3.2), 46), (15.4, (4.2, 1.2, 3.55), (4.68, 5.1, 3.22), 50)], dict(f=9)),
        ])
    SFX = [(.25, 'wardrobe', .8), (1.1, 'hanger', .7), (1.75, 'hanger', .7), (2.4, 'cloth', .6), (3.3, 'cloth', .8), (3.8, 'pat', .5), (4.6, 'cloth', .5), (5.2, 'click', .4), (5.7, 'click', .4), (6.4, 'cloth', .4), (7.75, 'pat', .4), (8.2, 'cloth', .4), (8.8, 'step', .7), (9.2, 'step', .7), (9.6, 'step', .7), (9.98, 'handle', .9), (10.2, 'door', .8), (10.9, 'step', .6), (11.6, 'slam', 1.), (11.75, 'keys', .5), (12.55, 'handle', .8), (12.65, 'door', .7), (13.9, 'keys', 1.), (15.15, 'slam', .8)]
