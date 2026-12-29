"""Сцены 4–8: улица, кофейня, встреча, знакомство, закат."""
from ..stage import *
from .. import town as tw
Y1, X1 = V((0, 1, 0)), V((1, 0, 0))

def passer(A, W, t, face='smile', look=None, arms=1.):
    vis(A, True); A.reset(); W.do(A, t, arms); A.face = FACES[face]; A.look = look; A.lookw = .8; A.apply(t)
def vis(A, on):
    for o in A.arm.children_recursive: show(o, on)
    if on: A.wear(A.outfit)
def seated(A, x, y, h, t, seat=.98, z=.13, look=None, face='smile', talk_=0., hands=None):
    """Посетитель за столиком или на лавочке: беседует, кивает, держит чашку."""
    vis(A, True); A.reset(); A.hip = V((x, y, z + seat + .15)); A.heading = h; A.ground = z; A.feet = {n: A.fl(q * .17, .62) for n, q in (('L', -1), ('R', 1))}; A.spine = [.1, 0, .05 * math.sin(t * .6 + x)]; A.look = look; A.lookw = .85; g = talk_ * (.5 + .5 * math.sin(t * 1.1 + x * 3)); m = max(0, math.sin(t * 1.1 + x * 3)) * talk_
    A.face = mix_face(FACES[face], FACES['grin'], .7 * m); A.face['open'] = max(A.face['open'] * .3, m * .3 * (.5 + .5 * math.sin(t * 17 + x)))
    for n, q in (('L', -1), ('R', 1)):
        A.hands[n] = A.b(q * .2, .52, .52) if hands == 'table' else A.b(q * .17, .42, .2); A.hdir[n] = A.b(-q * .4, .9, -.05) - A.b(0, 0, 0); A.palm[n] = V((0, 0, -1)); A.curl[n] = .3
    if talk_: A.hands['R'] = lp(A.hands['R'], A.b(.34, .5, .95 + .06 * math.sin(t * 5)), g * .8); A.palm['R'] = lp(A.palm['R'], A.b(-.3, 0, 1) - A.b(0, 0, 0), g * .8); A.head[0] += .05 * math.sin(t * 4.1) * g
    A.apply(t)
def crowd(s, names):
    """Жители города + неподвижные гости в глубине кофейни и булочной."""
    for i, q in enumerate(names): setattr(s, q, Actor(q, lite=True))
    s.bike = tw.Bike(); tw.FACES_.update(FACES); a, b = getattr(s, names[0]), getattr(s, names[1]); M = []
    for A, h in ((a, -pi / 2), (b, pi / 2)): seated(A, 0, 0, h, 1., z=0, hands='table'); M.append(tw.bake(A))
    a.reset(); a.stand(0, 0, pi); a.face = FACES['smile']; [a.hands.__setitem__(n, a.b(q * .3, .45, .5)) for n, q in (('L', -1), ('R', 1))]; a.apply(1.); M.append(tw.bake(a)); hx = 2.6
    tw.place(M[0], (hx - 2.75, 7.35, .1), 0, .9); tw.place(M[1], (hx - 1.15, 7.35, .1), 0, .9); tw.place(M[2], (8.7, 7.25, .08), 0, .74); tw.place(M[1], (14.3, 7.4, .08), pi / 2, .74); s.names = names; [vis(getattr(s, q), False) for q in names]

class S4(Scene):
    """Улица: ветер, лужа, машина, разговор с небом."""
    def __init__(s):
        S = s.S = sets.street(); A = s.A = Actor('hero'); A.wear('suit'); s.c = Cam(); s.w = Walk([(-6.3, 2.75), (2.02, 2.75)], -.9, 4.55, step=.97, z=.14, ease_out=.5); s.wet = Wet(A); crowd(s, ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7'])
        s.pw = [Walk([(6.9, 4.4), (-10, 4.3)], -1.5, 11, step=.92, z=.14), Walk([(-7.5, 4.5), (6.2, 4.4), (8.2, 3.1), (13, 3.2)], -3, 11.5, step=.86, z=.14), Walk([(15, 3.4), (7, 3.2), (3.8, 4.3), (-3, 4.5)], -.5, 12.6, step=.95, z=.14), Walk([(-17, 3.0), (-8, 3.05)], -1, 5.2, step=.84, z=.14), Walk([(-17, 3.95), (-8, 4.0)], -1, 5.2, step=.88, z=.14)]
        n = s.w.n; s.hit = next(t for t in np.arange(3.5, 4.6, .01) if s.w.dist(t) / s.w.step >= n - 1 + .0); s.wall = Drops(150, water(0xd4e6ee), (.025, .075), 21)
    def at(s, rt):
        t = rt + .6 * ease(rt, 7.3, 9.0); S, A = s.S, s.A; TS = 6.75; gust = .55 + .35 * math.sin(t * 1.3) * math.sin(t * .7 + 1); wind = gust * (1 - .55 * ease(t, 8, 9.5)); sets.weather(S, .42, t, wind); S.motes = None
        A.reset(); A.ground = .14; A.wind = wind; A.windir = -1.; A.mess = .15 + .3 * ease(t, TS, TS + .3); hit = self_hit = s.hit
        if t < 4.75: s.w.do(A, t)
        else: A.stand(2.02, 2.75, -pi / 2, .14)
        turn = ease(t, 5.0, 5.7) * .75; A.heading = (A.heading if t < 4.75 else -pi / 2) - turn; bump = clamp(1 - (t - TS) / .7) if t > TS else 0; sq = pulse(t, 4.7, 6.2, .4)
        A.hip.z -= .1 * sq + .12 * bump; A.spine[0] += .3 * sq + .25 * bump; A.head[0] -= .35 * sq + .25 * bump
        if t > 4.7: A.feet['L'] = A.fl(-.2, 0) + V((0, 0, .32 * pulse(t, 4.9, 6.1, .3))); A.fpitch['L'] = .25 * math.sin(t * 24) * pulse(t, 5.1, 6.0, .15); A.feet['R'] = A.fl(.19, .02)
        arms = ease(t, TS - .12, TS + .08) * (1 - ease(t, 8.0, 8.6)); 
        for n, sx in (('L', -1), ('R', 1)):
            if t > 4.6: A.hands[n] = A.hang(n, .05, .22 * sq)
            A.hands[n] = lp(A.hands[n] if A.hands[n] is not None else A.hang(n), A.b(sx * .72, .32, .55), arms); A.curl[n] = lerp(.35, .08, arms); lo = pulse(t, 8.35, 9.6, .35); A.hands[n] = lp(A.hands[n], A.b(sx * .48, .42, .32), lo); A.hdir[n] = lp(A.hands[n] - A.b(sx * .4, 0, .6), A.b(sx * .5, .8, .05) - A.b(0, 0, 0), lo) if t > 4.7 else None; A.palm[n] = lp((0, 0, -1) if arms > .3 else A.b(-sx, .2, 0) - A.b(0, 0, 0), (0, 0, 1), lo) if t > 4.7 else None
        A.face = faces(t, (0, 'cool'), (s.hit, 'surprise'), (4.9, 'annoyed'), (6.35, 'surprise'), (TS - .02, 'pain'), (7.7, 'surprise'), (8.4, 'annoyed'), (9.1, 'tired'), (11.75, 'defeat'), trans=.22)
        A.head[0] -= .45 * pulse(t, 8.2, 9.15, .35); A.head[0] += .62 * ease(t, 9.0, 9.7) - .75 * ease(t, 11.75, 12.3); A.spine[0] -= .1 * ease(t, 9., 9.7); A.gaze = [-.2 * pulse(t, 6.2, 6.7, .1), .5 * ease(t, 9.0, 9.4) * (1 - ease(t, 11.7, 12)) - .5 * pulse(t, 8.2, 9.1, .3)]
        A.shrug = .05 * ease(t, TS, TS + .15) * (1 - .6 * ease(t, 8.2, 9.2)) + .012 * math.sin(t * 38) * pulse(t, TS + .3, 9., .4); talk(A, 's4', 'hero', rt); A.apply(t); s.wet.at(ease(t, TS, TS + .25) * 1., t, 1.)
        fo = V((S.pud.x, S.pud.y - .15, .16)); sets.puddle(S, t, [(s.hit, 1.), (TS, .7)]); q = t - s.hit; (S.splash.burst(q, (2.0, 2.65, .17), 2.2, 4.6, floor=.15, sy=.7) if 0 < q < 1.4 else S.splash.off())
        cx = -34 + (t - 1.55) * 0; vx = 13.; cx = 1.2 + (t - TS + .02) * vx; sets.drive(S.car, cx, -.55, 1, t, -30 < cx < 40 and t > 5); sets.drive(S.car2, 1.2 - t * 4.6, -3., -1, t, t < 4.8)
        q = t - TS + .28; (S.splash2.burst(q, (1.7, .8, .1), 4.8, 9.6, spread=1.7, ang=pi / 2, floor=.13) if 0 < q < 1.4 else S.splash2.off()); (s.wall.burst(q - .03, (2.0, 1.0, .15), 4.4, 11.5, spread=1.1, ang=pi / 2, floor=.13) if .03 < q < 1.4 else s.wall.off())
        if s.extras:
            for a, w, fc in zip((s.p1, s.p2, s.p3), s.pw, ('smile', 'neutral', 'interest')): passer(a, w, rt, fc, A.head_pos() if 6.9 < t < 9.5 and abs(w.at(w.dist(rt)).x - 2) < 6 else None)
            if t < 4.75: passer(s.p4, s.pw[3], t, 'smile', s.p5.head_pos()); passer(s.p5, s.pw[4], t, 'smile', s.p4.head_pos())
            else: seated(s.p4, 7.38, 4.75, -pi / 2, t, look=s.p5.head_pos(), talk_=1., hands='table'); seated(s.p5, 9.22, 4.75, pi / 2, t, look=s.p4.head_pos(), hands='table')
            seated(s.p6, -6.6, 5.2, pi, t, seat=.8, look=V((-2, 1, 2.5))); s.bike.ride(s.p7, -9 + t * 3.4, .1, 1, t, on=t < 5.2)
        S.door.set(0); f = A.eye_pos(); hx = A.hip.x
        s.cam(t, [
            (0, [(0, (5.2, -1.9, 1.75), (-4.6, 3.3, 3.5), 27), (3.3, (5.0, -1.5, 2.15), (-.6, 3.0, 2.75), 33)], dict(f=16, focus=lambda t: f)),
            (3.3, [(3.3, (3.6, .7, .75), (1.75, 2.7, .42), 40), (4.75, (3.5, .75, .7), (1.9, 2.7, .5), 44)], dict(f=6)),
            (4.75, [(4.75, (3.7, -3.4, 2.6), (1.95, 2.75, 2.1), 38), (6.4, (3.8, -4.2, 2.5), (1.8, 2.7, 2.1), 36), (7.75, (3.7, -3.7, 2.6), (1.9, 2.7, 2.2), 38)], dict(f=11, shake=.04 * bump)),
            (7.75, [(7.75, (3.35, -.35, 3.35), (2.02, 2.75, 3.25), 46), (9.2, (3.3, -.2, 3.3), (2.02, 2.75, 3.45), 50), (12.4, (3.05, .15, 3.15), (2.02, 2.75, 3.62), 54)], dict(f=6, focus=lambda t: f)),
        ])
    SFX = [(0, 'street', .8), (0, 'wind', .6), (1.5, 'bikebell', .8), (.4, 'step', .5), (1.0, 'step', .5), (1.6, 'step', .5), (2.2, 'step', .5), (2.8, 'step', .5), (3.4, 'step', .5), (4.02, 'splash', 1.), (5.2, 'squelch', .6), (5.9, 'horn', .6), (5.9, 'carpass', 1.), (6.65, 'bigsplash', 1.), (7.5, 'drip', .6), (8.0, 'drip', .5), (8.7, 'drip', .5), (11.15, 'sigh', .5)]

class Cafe(Scene):
    """Общее для сцен 5–7."""
    def base(s, who):
        S = s.S = sets.cafe(); s.c = Cam(); A = s.A = Actor('hero'); A.wear('suit'); s.wet = Wet(A); s.B = Actor('barista', lite=True) if 'b' in who else None; s.G = Actor('girl') if 'g' in who else None
        s.stain = [A.attach(Build().add(g_ball(1, 14), paint(0x5a3018, .5), S_(*z)).obj('stain'), 'chest') for z in ((.075, .012, .1), (.05, .012, .06), (.035, .012, .045))]
        for o, (x, z) in zip(s.stain, ((.03, .52), (-.06, .42), (.08, .38))): o.location = (x, A._chest_y(x, z) + .012, z); show(o, False)
        s.cloth = S.napkin; show(s.cloth.o, False)
    def life(s, t, bell=0):
        S = s.S; S.motes.at(t); S.msteam.at(t, S.mach + V((-.3, .62, .5)), .9, .5, .4); S.bell.rotation_euler.x = .5 * math.exp(-bell * 2) * math.sin(bell * 16) if bell > 0 else 0
    def coffee(s, t, m=None, steam=1., lvl=1.):
        S = s.S; put(S.cup, m or T(*S.tb) @ T(0, 0, .03)); p = S.cup.matrix_world.translation if False else (m or T(*S.tb)).translation; S.steam.at(t, p + V((0, 0, .26)), .62, steam * .6, .5); S.liq.location.z = .06 + .13 * lvl; S.liq.scale = (.7 + .3 * lvl,) * 2 + (1,)
S_ = S

class S5(Cafe):
    """Заказ, приготовление кофе, столик у окна."""
    def __init__(s):
        s.base('b'); s.w = Walk([(2.12, 7.4), (2.12, 5.0), (2.4, 4.2)], .35, 2.75, step=.92); S = s.S; s.CP = S.nozzle + V((0, 0, -.45 + .0)); s.CP.z = S.cz + .3
        s.card = Build().box(.26, .165, .012, 0x7fa0a8, 0, 0, -.006, .012).box(.05, .04, .014, 0xe6bf6a, -.07, .02, -.007, .004).obj('card')
    def at(s, t):
        S, A, B = s.S, s.A, s.B; s.life(t, t - .75); A.reset(); B.reset(); A.mess = .45; s.wet.at(.85, t, .8); talkb = t; S.door.set(1.5 * ease(t, .45, 1.05) * (1 - ease(t, 1.75, 2.5)) * -1, pulse(t, .2, .55, .1)); show(s.card, False); cup = T(s.CP.x, s.CP.y, s.CP.z - .02); lvl = 0.; st = 0.
        B.stand(6.42, 1.5, pi / 2); B.face = FACES['smile']; show(S.pour, False)
        for n, sx in (('L', -1), ('R', 1)): B.hands[n] = V((5.75, 1.5 - sx * .45, S.cz + .1)); B.hdir[n] = V((-1, 0, -.15)); B.palm[n] = V((0, 0, -1)); B.curl[n] = .15
        if t < 2.75:
            s.w.do(A, t); A.face = faces(t, (0, 'tired'), (1.6, 'groggy')); A.look = V((4.8, 2.2, 3.2)) if t > 1.5 else None; k = pulse(t, .1, 1.05, .25); h = S.door.handle(-1, .15) if k > 0 else V(); A.reach('L' if False else 'R', h + V((0, .03, .03)), k, (.3, -.9, -.1), (0, 0, -1), .7, A.hands['R'])
        elif t < 8.05:
            A.stand(3.95, 1.55, -pi / 2); A.look = B.eye_pos() if t > 2.8 else None; A.face = faces(t, (2.7, 'tired'), (4.3, 'groggy'), (5.6, 'sad'), (6.4, 'smile'), trans=.3); A.spine = [.1 + .12 * pulse(t, 3.0, 6.3, .5), 0, 0]; A.hands['L'] = V((4.55, 1.95, S.cz + .1)); A.hdir['L'] = V((1, 0, -.2)); A.palm['L'] = V((0, 0, -1)); A.curl['L'] = .2
            g = pulse(t, 3.2, 4.9, .4); A.hands['R'] = lp(A.hang('R', .1), A.b(.32, .62, .55 + .04 * math.sin(t * 7)), g); A.hdir['R'] = lp((0, 0, -1), A.b(-.1, .8, .5) - A.b(0, 0, 0), g); A.palm['R'] = lp(A.b(-1, .2, 0) - A.b(0, 0, 0), (0, 0, 1), g); A.curl['R'] = .2
            pay = ease(t, 5.3, 5.8) * (1 - ease(t, 6.7, 7.2)); cp = V((4.85, 1.3, 2.62)); A.hands['R'] = lp(A.hands['R'], cp + V((-.17, 0, -.02)), pay); A.hdir['R'] = lp(A.hdir['R'], (1, 0, .1), pay); A.palm['R'] = lp(A.palm['R'], (0, 0, 1), pay); A.curl['R'] = lerp(A.curl['R'], .42, pay)
            B.look = A.eye_pos(); B.face = faces(t, (2.7, 'smile'), (3.9, 'interest'), (6.2, 'smile'), (6.8, 'grin'), trans=.3); tk = ease(t, 6.0, 6.35); B.hands['R'] = lp(B.hands['R'], cp + V((.34, 0, 0)), tk * (1 - ease(t, 6.7, 7.1))); B.hdir['R'] = lp(B.hdir['R'], (-1, 0, -.05), tk); B.palm['R'] = lp((0, 0, -1), (0, -1, -.2), tk); B.curl['R'] = .3 + .3 * tk
            nod = pulse(t, 6.7, 8.3, .4); B.head[0] += -.12 * nod * abs(math.sin(t * 6)); B.hands['L'] = lp(B.hands['L'], B.b(-.45, .4, .95), nod); B.hdir['L'] = lp(B.hdir['L'], (-.3, 0, 1), nod); B.palm['L'] = lp(B.palm['L'], (-1, 0, 0), nod)
            show(s.card, 5.45 < t < 7.1); q = ease(t, 6.5, 7.0); s.card.location = lp(cp, B.hands['R'] + V((-.15, 0, 0)), q); s.card.rotation_euler = (0, -.1, .1)
        elif t < 11.75:
            B.stand(6.3, 2.75, pi / 2 - .1) if t < 10.3 else B.stand(6.22, 2.15, pi / 2); B.spine[0] = .28 * ease(t, 10.3, 10.9); B.look = V((5.2, 2.7, 3.)); B.face = FACES['content'] if t > 9.6 else FACES['smile']; pr = pulse(t, 8.1, 8.65, .18); A.stand(3.9, 1.8, -pi / 2 - .2); A.look = S.nozzle; A.face = faces(t, (8, 'interest'), (10.2, 'smile'))
            B.hands['L'] = V((5.75, 2.05, S.cz + .1)); B.hands['R'] = lp((5.75, 3.4, S.cz + .12), S.btn + V((.12, .0, .2)), pr * 0); pour = pulse(t, 8.65, 10.15, .12); lvl = ease(t, 8.7, 10.2); st = ease(t, 8.9, 9.6); show(S.pour, pour > .02); S.pour.location = (s.CP.x, s.CP.y, s.CP.z + .05); S.pour.scale = (pour, pour, .75 + .1 * pour)
            # чашку передают через стойку
            g = ease(t, 10.35, 10.7); mv = ease(t, 10.75, 11.3); en = V((4.92, 1.75, S.cz + .16)); p = lp((s.CP.x, s.CP.y, s.CP.z - .02), en, mv) + V((-.0, 0, .22 * math.sin(mv * pi))); cup = T(*p); B.hands['R'] = lp(B.hands['R'], p + V((.24, .06, .13)), g * (1 - ease(t, 11.35, 11.75))); B.hdir['R'] = lp((-1, 0, -.15), (-1, -.15, -.1), g); B.palm['R'] = lp((0, 0, -1), (0, -.7, -.5), g); B.curl['R'] = .15 + .35 * g
            for n, sx in (('L', -1), ('R', 1)): k = ease(t, 10.95, 11.35); A.hands[n] = lp(A.hang(n, .1), en + V((-.12, -sx * .2, .1)), k); A.hdir[n] = lp((0, 0, -1), (.9, sx * .35, .05), k); A.palm[n] = lp((0, sx, 0), (.1, sx, 0), k); A.curl[n] = .35
            if t > 11.4: cup = T(*(en + V((-.1, 0, .06)) * ease(t, 11.4, 11.75)))
        else:
            A.sit(-3.5, 4.0, -pi / 2, 1.08); A.face = faces(t, (11, 'tired'), (12.6, 'content'), (13.3, 'tired'), trans=.4); dr = pulse(t, 12.0, 13.4, .4); c = lp(S.tb + V((-.25, 0, .06)), A.b(0, .46, 1.12), dr); cup = T(*c) @ R('Y', -28 * pulse(t, 12.3, 13.2, .3)); lvl = 1.; st = 1.; A.spine = [.12, 0, 0]; A.head = [-.1, 0, 0]
            for n, sx in (('L', -1), ('R', 1)): A.hands[n] = c + V((-.14, -sx * .16, .08)); A.hdir[n] = V((.9, sx * .3, .15)); A.palm[n] = V((.15, sx, 0)); A.curl[n] = .42
            k = ease(t, 13.3, 13.9); A.look = lp((-1, 4, 2.4), (-1.5, 9, 3.6), k); A.lookw = .7
        if t > 11.75:                                         # пьёт: локти опущены вниз и чуть вперёд
            k = ease(t, 11.9, 12.15) * (1 - ease(t, 13.2, 13.45)); [A.poles.__setitem__(n, A.b(sx * lerp(.5, .45, k), lerp(-1, .1, k), lerp(-.45, -1., k)) - A.b(0, 0, 0)) for n, sx in (('L', -1), ('R', 1))]
        laugh(B, 's5', 'barista', t); talk(A, 's5', 'hero', t); talk(B, 's5', 'barista', t); A.apply(t); B.apply(t); s.coffee(t, cup, st, lvl); S.sauc.location = S.tb + V((-.25, 0, .012)) if t > 11.75 else (4.7, 1.75, S.cz - 5)
        fa, fb = A.eye_pos(), B.eye_pos()
        s.cam(t, [
            (0, [(0, (.7, -.6, 3.2), (2.1, 5.8, 2.6), 36), (2.75, (1.0, .3, 3.2), (2.25, 4.8, 2.7), 38)], dict(f=11)),
            (2.75, [(2.75, (5.9, .45, 3.8), (3.95, 1.55, 3.25), 34), (6.3, (5.75, .6, 3.75), (3.95, 1.55, 3.35), 39)], dict(f=9, focus=lambda t: fa)),
            (6.3, [(6.3, (3.3, .2, 3.6), (6.1, 1.5, 3.15), 44), (8.05, (3.5, .35, 3.6), (6.1, 1.5, 3.2), 48)], dict(f=9, focus=lambda t: fb)),
            (8.05, [(8.05, (3.2, 3.75, 3.3), (5.1, 2.62, 2.8), 48), (10.3, (3.55, 3.55, 3.1), (5.1, 2.58, 2.72), 54)], dict(f=6, focus=S.nozzle + V((0, 0, -.2)))),
            (10.3, [(10.3, (5.0, -2.9, 3.9), (5.0, 2.1, 2.85), 33), (11.75, (4.9, -2.5, 3.8), (4.85, 2.1, 2.9), 35)], dict(f=9)),
            (11.75, [(11.75, (-1.2, .3, 3.0), (-3.0, 4.2, 2.35), 44), (14.2, (-1.35, .7, 2.95), (-3.05, 4.2, 2.4), 48)], dict(f=9, focus=lambda t: fa)),
        ])
    SFX = [(0, 'cafe', .8), (.3, 'handle', .7), (.7, 'bell', .9), (.9, 'step', .5), (1.5, 'step', .5), (2.1, 'step', .5), (2.5, 'doorsoft', .7), (5.5, 'cloth', .4), (6.4, 'beep', .5), (8.2, 'click', .7), (8.3, 'grind', .8), (8.7, 'pour', 1.), (9.3, 'steam', .8), (10.6, 'cup', .6), (11.35, 'cup', .7), (11.9, 'cup', .8), (13.4, 'cup', .7)]

def slowmo(t, a=3.9, b=8.2, r=.32):
    """Локальное время девушки: между a и b мир замедляется."""
    return t if t < a else (a + (t - a) * r if t < b else a + (b - a) * r + (t - b))
def cup_hands(A, c, tilt=0., k=1.):
    for n, sx in (('L', -1), ('R', 1)): p = c + V((-.14, -sx * .16, .08)); A.hands[n] = lp(A.hands[n] if A.hands[n] is not None else A.b(sx * .3, .5, .4), p, k); A.hdir[n] = V((.9, sx * .3, .15)); A.palm[n] = V((.15, sx, 0)); A.curl[n] = .42

class S6(Cafe):
    """Она входит. Время замедляется. Кофе — на рубашке."""
    def __init__(s):
        s.base('bg'); s.w = Walk([(2.1, 7.6), (2.1, 4.9), (2.7, 3.6), (3.7, 2.3)], .75, 6.6, step=.86, heading_end=-pi / 2); s.w2 = Walk([(3.7, 2.3), (2.2, 2.75), (.6, 3.2)], 11.7, 14.2, step=.84)
    def at(s, t):
        S, A, G, B = s.S, s.A, s.G, s.B; u = slowmo(t); s.life(u, u - .95); slow = pulse(t, 3.9, 8.2, .5); s.wet.at(.6, t, 0); A.reset(); G.reset(); B.reset(); SP = 10.05
        B.stand(6.42, 1.9, pi / 2); B.look = G.eye_pos() if t > .1 else None; B.face = faces(t, (0, 'smile'), (2.4, 'grin'), (4, 'smile'))
        for n, sx in (('L', -1), ('R', 1)): B.hands[n] = V((5.75, 1.9 - sx * .42, S.cz + .1)); B.hdir[n] = V((-1, 0, -.15)); B.palm[n] = V((0, 0, -1)); B.curl[n] = .15
        # девушка
        S.door.set(-1.5 * ease(t, .6, 1.25) * (1 - ease(t, 2.3, 3.1)), pulse(t, .35, .7, .1)); wv = pulse(t, 2.7, 3.9, .35)
        if t < 11.7:
            s.w.do(G, u if t < 8.2 else max(u, 0)); k = pulse(t, .4, 1.25, .25); h = S.door.handle(-1, .15) if k > 0 else V(); G.reach('R', h + V((0, .03, .03)), k, (.3, -.9, -.1), (0, 0, -1), .7, G.hands['R'])
            G.look = lp(V((5.5, 2, 3.4)), A.head_pos() if t > 6 else (5.5, 2, 3.4), ease(t, 10.35, 10.8)); G.lookw = ease(t, 1.4, 2.0)
            G.hands['L'] = lp(G.hands['L'], G.b(-.5, .3, 1.35), wv); G.hdir['L'] = lp((0, 0, -1), G.b(-.25 + .35 * math.sin(t * 11), .1, 1) - G.b(0, 0, 0), wv); G.palm['L'] = lp(G.b(1, .2, 0) - G.b(0, 0, 0), G.b(0, 1, .1) - G.b(0, 0, 0), wv); G.curl['L'] = lerp(.35, .1, wv)
            q = ease(t, 6.7, 7.2) * (1 - ease(t, 7.7, 8.2)) if False else 0
            if t > 8.4: gs = ease(t, 8.6, 9.2) * (1 - ease(t, 10.2, 10.6)); G.hands['R'] = lp(G.hands['R'], (4.55, 1.95, S.cz + .1), gs); G.hdir['R'] = lp((0, 0, -1), (1, 0, -.2), gs); G.palm['R'] = lp((0, 1, 0), (0, 0, -1), gs); G.heading += 2.5 * ease(t, 10.3, 11.05)
            cv = pulse(t, 10.5, 12.2, .45); G.hands['L'] = lp(G.hands['L'], G.b(-.2, .44, 1.2), cv); G.hdir['L'] = lp(G.hdir['L'], G.b(.4, .0, .9) - G.b(0, 0, 0), cv); G.palm['L'] = lp(G.palm['L'], G.b(0, -1, 0) - G.b(0, 0, 0), cv)
        else: s.w2.do(G, t); G.look = A.head_pos()
        G.face = faces(t, (0, 'neutral'), (1.5, 'smile'), (2.6, 'grin'), (3.9, 'smile'), (6.6, 'love'), (8.6, 'smile'), (10.35, 'surprise'), (10.8, 'smile'), (11.6, 'shy'), (12.4, 'smile'), trans=.35); G.wind = .22 + .4 * slow + .3 * pulse(t, .7, 2.2); G.windir = 1.; G.blink_off = 0
        nap = t >= 11.69; show(s.cloth.o, nap)
        # он
        A.sit(-3.5, 4.0, -pi / 2, 1.08); A.spine = [.1 - .06 * slow, 0, 0]; tr = G.head_pos() if False else (V((G.hip.x, G.hip.y, 3.45))); A.look = lp((-1.5, 9, 3.6), tr, ease(t, 1.5, 2.1)); A.lookw = .7 + .3 * ease(t, 2, 4)
        A.face = faces(t, (0, 'tired'), (1.9, 'surprise'), (3.0, 'interest'), (4.6, 'interest'), (5.4, 'awe'), (7.1, 'love'), (8.5, 'cool'), (9.4, 'love'), (SP + .05, 'panic'), (11.2, 'shy'), (12.4, 'panic'), (13.0, 'shy'), trans=.45)
        fx = pulse(t, 8.35, 9.35, .3); lift = ease(t, 9.35, 9.85); c0 = S.tb + V((-.25, 0, .06)); c = lp(c0, A.b(.0, .52, .78), lift * (1 - ease(t, 11.0, 11.5))); tilt = 62 * ease(t, 9.8, SP + .12) * (1 - ease(t, 10.5, 10.9)); cup_hands(A, c, tilt, 1.)
        if fx: A.hands['R'] = lp(A.hands['R'], A.b(.27, .12 + .08 * math.sin(t * 9), 2.0), fx); A.hdir['R'] = lp(A.hdir['R'], A.b(-.55, -.2, .7) - A.b(0, 0, 0), fx); A.palm['R'] = lp(A.palm['R'], A.b(-.4, -.3, -.8) - A.b(0, 0, 0), fx); A.curl['R'] = lerp(.42, .25, fx); A.poles['R'] = lp(A.b(.5, -1, -.45) - A.b(0, 0, 0), A.b(1, .2, -.4) - A.b(0, 0, 0), fx); A.mess = .4 * (1 - ease(t, 8.6, 9.2)); A.head[1] += .08 * fx
        if fx: A.hands['R'] += (A.b(.55, .15, -.1) - A.b(0, 0, 0)) * 3.2 * fx * (1 - fx)       # рука обходит лицо стороной
        else: A.mess = .4 if t < 8.6 else 0
        jolt = pulse(t, SP + .02, SP + .8, .15); A.hip.z += .1 * jolt; A.spine[0] -= .22 * jolt; A.gaze = [0, -.75 * pulse(t, SP + .2, 11.2, .15)]; A.head[0] -= .4 * pulse(t, SP + .2, 11.1, .2); wipe = pulse(t, 11.45, 13.6, .3)
        if wipe: A.hands['R'] = lp(A.hands['R'], A.b(.05 + .07 * math.sin(t * 13), .36, .72 + .06 * math.cos(t * 13)), wipe); A.hdir['R'] = lp(A.hdir['R'], A.b(-.9, .2, .2) - A.b(0, 0, 0), wipe); A.palm['R'] = lp(A.palm['R'], A.b(0, -1, 0) - A.b(0, 0, 0), wipe); A.curl['R'] = .2
        laugh(G, 's6', 'girl', t); laugh(A, 's6', 'hero', t); talk(G, 's6', 'girl', t); A.apply(t); G.apply(t); B.apply(t)
        if t >= 11.7: G.hands['R'] = G.b(.3, .5, .72); G.hdir['R'] = G.b(-.1, 1, .2) - G.b(0, 0, 0); G.palm['R'] = V((0, 0, 1)) + (G.b(-.6, 0, 0) - G.b(0, 0, 0)); G.curl['R'] = .5; G.apply(t)
        if nap: napkin(s.cloth, G.palm_at('R', .13), t)
        s.coffee(t, T(*c) @ T(0, 0, .12) @ R('Y', -tilt) @ T(0, 0, -.12), 1 - .7 * ease(t, SP, SP + .3), 1 - .75 * ease(t, SP - .05, SP + .3)); S.sauc.location = c0 - V((0, 0, .048))
        q = t - SP + .06; (S.cap.burst(q, c + V((-.12, 0, .2)), 1.6, 2.4, spread=2.2, ang=pi, floor=1.1) if 0 < q < 1.2 else S.cap.off()); [show(o, t > SP + .12) for o in s.stain]
        fa, fg = A.eye_pos(), G.eye_pos(); e = A.F['head'] @ V((0, .3, A.headC + .02))
        s.cam(t, [
            (0, [(0, (-2.6, .2, 3.1), (-2.7, 4.3, 2.5), 38), (.55, (-2.3, .1, 3.1), (-1.6, 4.6, 2.6), 38), (1.55, (.2, -.5, 3.2), (2.1, 5.6, 2.7), 38), (3.9, (1.5, -.2, 3.25), (2.65, 3.9, 2.95), 44)], dict(f=11, focus=lambda t: lp(fa, fg, ease(t, .5, 1.3)))),
            (3.9, [(3.9, (-1.75, 3.35, 3.0), e - V((0, 0, .04)), 56), (6.2, (-1.95, 3.45, 3.0), e - V((0, 0, .05)), 62)], dict(f=5, focus=lambda t: fa)),
            (6.2, [(6.2, (4.55, .55, 3.35), fg - V((0, 0, .16)), 56), (8.25, (4.5, .75, 3.35), fg - V((0, 0, .1)), 64)], dict(f=6, focus=lambda t: fg)),
            (8.25, [(8.25, (-1.0, 2.0, 3.1), (-3.2, 4.0, 2.65), 50), (10.4, (-1.1, 2.2, 3.05), (-3.15, 4.0, 2.55), 54)], dict(f=8, focus=lambda t: fa)),
            (10.4, [(10.4, (1.1, .6, 3.4), (3.5, 2.6, 2.95), 50), (11.6, (1.0, .9, 3.35), (3.45, 2.6, 3.), 56)], dict(f=8, focus=lambda t: fg)),
            (11.7, [(11.7, (-5.2, 3.3, 3.55), (2.0, 2.75, 2.75), 34), (13.6, (-5.15, 3.35, 3.5), (.6, 3.15, 2.8), 34)], dict(f=11, focus=lambda t: fg)),
        ])
    SFX = [(0, 'cafe', .7), (.5, 'handle', .6), (.95, 'bell', 1.), (1.4, 'heel', .5), (2.0, 'heel', .5), (2.6, 'heel', .5), (3.0, 'doorsoft', .5), (3.9, 'shimmer', .9), (4.4, 'heart', .7), (5.4, 'heart', .7), (6.4, 'heart', .7), (7.4, 'heart', .7), (9.4, 'cup', .5), (10.05, 'spill', 1.), (10.15, 'gasp', .0), (11.2, 'cup', .8), (11.9, 'heel', .5), (12.45, 'heel', .5), (13.0, 'heel', .5)]
def napkin(sh, p, t, fwd=V((-1, 0, 0)), k=1.):
    sd = V((-fwd.y, fwd.x, 0))
    def f(u, v): a = (u - .5) * .42; b = (v - .3) * .42; z = .02 - .28 * np.maximum(0, np.abs(b) - .04) * k - .2 * np.maximum(0, np.abs(a) - .07) + .008 * np.sin(u * 14 + t * 3); return p.x + sd.x * a + fwd.x * b, p.y + sd.y * a + fwd.y * b, p.z + .03 + z
    sh.set(f, (round(t, 3), round(k, 3), *(round(c, 4) for c in p), *fwd))

class S7(Cafe):
    """Салфетка, первое касание, разговор, общий смех."""
    def __init__(s): s.base('bg'); s.c.fk = 5.; s.w = Walk([(.3, 3.0), (-1.35, 3.12)], -.9, .75, step=.8, heading_end=pi / 2 - .75)
    def at(s, rt):
        t = rt if rt < 12 else max(12., rt - 1.)      # на общий смех сценическое время на секунду замирает
        S, A, G, B = s.S, s.A, s.G, s.B; s.life(rt); s.wet.at(.4, rt, 0); A.reset(); G.reset(); B.reset(); [show(o, True) for o in s.stain]; B.stand(6.5, 2.4, pi / 2); B.hands['R'] = V((5.75, 2.2 + .15 * math.sin(rt * 5), S.cz + .1)); B.hdir['R'] = V((-1, 0, -.15)); B.palm['R'] = V((0, 0, -1)); B.look = V((5.2, 2.2, 2.2)) if t < 11 else V((-2, 4, 3)); B.face = mix_face(FACES['smile'], FACES['chuckle'], .8 * pulse(rt, 11.6, 14, .5)); B.apply(rt)
        TK = 3.15; meet = V((-2.45, 3.62, 2.42)); sitk = ease(t, 15.2, 16.2); lau = pulse(rt, 11.45, 13.3, .35)
        # она: стоит у столика, протягивает салфетку, потом садится напротив
        if t < 1.1: s.w.do(G, t)
        else:
            G.stand(-1.35, 3.12, pi / 2 - .75)
        st = ease(t, 15.05, 15.6); G.hip.z += 0
        if t > 15.0: G.hip = lp((-1.35, 3.12, HIP - .03), (-.95, 3.95, 1.24), sitk); G.heading = lerp(pi / 2 - .75, pi / 2, st); G.feet = {n: lp(V((-1.35 + sx * -.12, 3.12 + sx * .14, 0)), V((-1.72, 3.95 + sx * .17, 0)), ease(t, 15.05 + (n == 'R') * .3, 15.6 + (n == 'R') * .3)) + V((0, 0, .1 * math.sin(pi * seg(t, 15.05 + (n == 'R') * .3, 15.6 + (n == 'R') * .3)))) for n, sx in (('L', -1), ('R', 1))}; G.spine[0] += .3 * math.sin(sitk * pi)
        of = ease(t, .7, 1.5) * (1 - ease(t, TK + .35, TK + .9)); G.spine[0] += .2 * of; G.pelv = [-.08 * of, 0, 0]
        G.hands['R'] = lp(G.b(.3, .5, .72) if t < TK else G.hang('R', .1), meet + V((.17, -.04, -.02)), of); G.hdir['R'] = lp((0, 0, -1) if t > TK else G.b(-.1, 1, .2) - G.b(0, 0, 0), (-.95, .2, .1), of); G.palm['R'] = lp(G.b(-1, .2, 0) - G.b(0, 0, 0), (0, 0, 1), of); G.curl['R'] = .45 - .2 * ease(t, TK, TK + .3)
        hair = pulse(t, 5.6, 7.2, .4); G.hands['L'] = lp(G.hang('L', .05), G.b(-.24, .2, 1.72), hair); G.hdir['L'] = lp((0, 0, -1), G.b(.3, -.3, .9) - G.b(0, 0, 0), hair); G.palm['L'] = lp(G.b(1, .2, 0) - G.b(0, 0, 0), G.b(.8, -.3, 0) - G.b(0, 0, 0), hair)
        if t > 7.6: q = pulse(t, 7.7, 9.0, .3); G.hands['R'] = lp(G.hands['R'], G.b(.38, .42, .75), q); G.hdir['R'] = lp(G.hdir['R'], G.b(.3, .8, .3) - G.b(0, 0, 0), q); G.palm['R'] = lp(G.palm['R'], (0, 0, 1), q); G.head[1] += .14 * q
        cv = lau; G.hands['R'] = lp(G.hands['R'], G.b(.13, .4, .98), cv); G.hdir['R'] = lp(G.hdir['R'], G.b(-.4, .0, .9) - G.b(0, 0, 0), cv); G.palm['R'] = lp(G.palm['R'], G.b(0, -1, 0) - G.b(0, 0, 0), cv)
        pt = pulse(t, 12.7, 14.4, .35); G.hands['R'] = lp(G.hands['R'], (-1.5, 3.7, 2.45), pt); G.hdir['R'] = lp(G.hdir['R'], (.3, .5, -.25), pt); G.palm['R'] = lp(G.palm['R'], (0, 0, 1), pt); G.look = A.head_pos() if t > 0 else None
        if t > 15.6: tb = ease(t, 15.9, 16.4); [(G.hands.__setitem__(n, lp(G.hands[n], (-1.95, 4.0 + sx * -.0 + sx * .16, 1.86), tb)), G.hdir.__setitem__(n, lp(G.hdir[n], (-.6, -sx * .7, -.1), tb)), G.palm.__setitem__(n, lp(G.palm[n], (0, 0, -1), tb))) for n, sx in (('L', -1), ('R', 1))]
        G.face = faces(t, (0, 'smile'), (.8, 'grin'), (2.6, 'smile'), (TK + .1, 'love'), (4.2, 'smile'), (7.6, 'interest'), (8.8, 'smile'), (11.0, 'grin'), (12.1, 'shy'), (13.0, 'smile'), (14.6, 'love'), (16.1, 'smile'), trans=.35); G.wind = .1; bob = 0; laugh(G, 's7', 'girl', rt); nod(G, rt, 5.0, 6.6, 9.9); G.gaze = [.3 * pulse(t, 12.4, 13.1), -.4 * pulse(t, 12.4, 13.1)]
        # он
        A.sit(-3.5, 4.0, -pi / 2, 1.08); A.spine = [.12 - bob, 0, 0]; A.look = G.head_pos() if False else lp((-1.35, 3.12, 3.5), (-1.1, 3.95, 2.85), sitk); sh = pulse(t, 3.6, 5.6, .4); A.lookw = 1 - .8 * sh; A.head[2] += .35 * sh; A.head[0] += -.22 * sh
        rc = ease(t, 2.35, TK) ; back = ease(t, TK + .35, TK + 1.1); c0 = S.tb + V((-.25, 0, .06)); ta = V((-2.95, 3.7, 1.86)); A.hands['L'] = c0 + V((-.3, .4, .03)); A.hdir['L'] = V((1, -.2, -.06)); A.palm['L'] = V((0, 0, -1)); A.curl['L'] = .22
        A.hands['R'] = lp(lp(ta, meet + V((-.16, .0, .05)), rc), A.b(.05 + .05 * math.sin(t * 9) * (t < 7.2), .38, .66), back); A.hdir['R'] = lp(lp((.9, .1, -.1), (.95, -.25, -.05), rc), A.b(-.9, .2, .1) - A.b(0, 0, 0), back); A.palm['R'] = lp(lp((0, 0, -1), (0, .0, -1), rc), A.b(0, -1, 0) - A.b(0, 0, 0), back); A.curl['R'] = .2 + .3 * ease(t, TK, TK + .25)
        ge = pulse(t, 7.3, 9.0, .4) * 0 + pulse(t, 9.0, 11.2, .4) + pulse(t, 14.5, 16.4, .35); A.hands['R'] = lp(A.hands['R'], A.b(.45, .62, .75 + .05 * math.sin(t * 6)) if t < 13 else V((-2.3, 3.5, 2.35)), ge); A.hdir['R'] = lp(A.hdir['R'], (.8, -.35, .35) if t < 13 else (1, .1, 0), ge); A.palm['R'] = lp(A.palm['R'], (0, .2, 1), ge); A.curl['R'] = lerp(A.curl['R'], .15, ge)
        A.face = faces(t, (0, 'shy'), (1.2, 'awe'), (2.7, 'interest'), (TK, 'surprise'), (TK + .45, 'shy'), (6.0, 'smile'), (7.7, 'interest'), (8.8, 'smile'), (11.2, 'grin'), (12.2, 'love'), (13.6, 'awe'), (14.4, 'panic'), (15.2, 'grin'), (16.0, 'love'), trans=.35)
        laugh(A, 's7', 'hero', rt); nod(A, rt, 2.2, 14.6); talk(A, 's7', 'hero', rt); talk(G, 's7', 'girl', rt); A.apply(rt); G.apply(rt); s.coffee(t, T(*c0), .5, .3); S.sauc.location = c0 - V((0, 0, .048)); show(s.cloth.o, t < 11.2 or True)
        p = G.palm_at('R', .13) if t < TK + .1 else A.palm_at('R', .12); fold = t > TK + .1
        if t < TK + .5: napkin(s.cloth, lp(G.palm_at('R', .13), A.palm_at('R', .13) - V((0, 0, .06)), ease(t, TK - .1, TK + .4)), t)
        else: b_ = ease(t, TK + .5, TK + 1.1); rest = ease(t, 8.6, 9.0); q = lp(A.palm_at('R', .12) + V((.0, 0, -.03)), (-2.75, 3.62, 1.76), rest); napkin(s.cloth, q - V((0, 0, .03)), 3., k=1 - rest * .9)
        fa, fg = A.eye_pos(), G.eye_pos(); two = (-2.35, 3.7, 2.75)
        s.cam(rt, [
            (0, [(0, (-4.3, 1.5, 3.35), (-1.75, 3.6, 2.95), 40), (2.35, (-4.1, 1.7, 3.35), (-1.8, 3.6, 3.0), 44)], dict(f=9, focus=lambda t: fg)),
            (2.35, [(2.35, (-2.2, 1.65, 3.15), meet, 58), (3.75, (-2.3, 1.8, 3.05), meet, 66)], dict(f=6, focus=meet)),
            (3.75, [(3.75, (-1.85, 1.55, 3.15), fa - V((0, 0, .26)), 50), (7.7, (-1.95, 1.75, 3.1), fa - V((0, 0, .2)), 58)], dict(f=6, focus=lambda t: fa)),
            (7.7, [(7.7, (-3.7, 2.35, 3.0), fg - V((-.2, .16, .2)), 55), (8.95, (-3.6, 2.42, 3.0), fg - V((-.2, .16, .16)), 59)], dict(f=6, focus=lambda t: fg)),
            (8.95, [(8.95, (-2.3, -1.9, 3.1), two, 32), (11.4, (-2.25, -1.45, 3.05), two, 33)], dict(f=11)),
            (11.4, [(11.4, (-3.75, 2.55, 2.98), fg - V((-.2, .16, .2)), 46), (12.35, (-3.68, 2.62, 2.98), fg - V((-.2, .16, .16)), 49)], dict(f=7, focus=lambda t: fg)),
            (12.35, [(12.35, (-1.75, 1.6, 3.1), fa - V((0, 0, .22)), 49), (13.3, (-1.85, 1.75, 3.05), fa - V((0, 0, .18)), 53)], dict(f=7, focus=lambda t: fa)),
            (13.3, [(13.3, (-3.65, 2.4, 3.0), fg - V((-.2, .16, .2)), 52), (15.45, (-3.5, 2.5, 3.0), fg - V((-.2, .16, .16)), 62)], dict(f=6, focus=lambda t: fg)),
            (15.45, [(15.45, (-2.3, -1.5, 3.0), (-2.25, 3.8, 2.5), 33), (18.0, (-2.35, -2.3, 3.1), (-2.25, 3.8, 2.6), 33)], dict(f=11)),
        ])
    SFX = [(0, 'cafe', .6), (.2, 'heel', .5), (.7, 'heel', .4), (1.2, 'cloth', .3), (3.15, 'shimmer', .5), (3.3, 'cloth', .4), (11.0, 'heart', .0), (16.1, 'chair', .7), (16.5, 'cloth', .4), (17.2, 'cloth', .3)]

class S8(Scene):
    """Закат. Двое уходят по улице, держась за руки."""
    def __init__(s):
        S = s.S = sets.street(True, sunset=True); S.lx = 6; A = s.A = Actor('hero'); A.wear('suit'); s.G = Actor('girl'); s.c = Cam(); DX = 9; crowd(s, ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7'])
        s.wa, s.wa2 = [Walk([(x + d, y) for x, y in ((-.41, 4.6), (3.2, 4.5), (6., 3.4), (8, 3.2), (34, 3.2))], -1.2, 19.5, step=.93, z=.14) for d in (0, DX)]; s.wg, s.wg2 = [Walk([(x + d, y) for x, y in ((-1.73, 3.95), (3.2, 3.8), (5.8, 2.65), (8, 2.42), (33.2, 2.42))], -1.2, 19.5, step=.93 * .98, z=.14) for d in (0, DX)]
        s.pw = [Walk([(-1.5, 4.4), (-13, 4.5)], -1, 7.4, step=.92, z=.14), Walk([(-15, 3.2), (-2, 3.3)], -1, 7.4, step=.86, z=.14), Walk([(44, 4.3), (29, 4.4)], 8, 18.5, step=.92, z=.14), Walk([(29, -6.7), (40, -6.7)], 8, 18.5, step=.86, z=.14), Walk([(29, -7.55), (40, -7.55)], 8, 18.5, step=.88, z=.14)]
        s.rim = area(0xffd9a8, 260, (8, -4, 6), (8, 3, 2), 4.); s.birds = [Build().add(g_ball(1, 8), paint(0x6b5a58), T(0, 0, 0) @ S_(.12, .3, .06)).obj('bird') for _ in range(7)]
        s.wing = [[Build().add(g_box(.62, .22, .03, .01, 1), paint(0x7a6660), T(sx * .3, 0, 0)).obj('wing', parent=b) for sx in (-1, 1)] for b in s.birds]
    def at(s, t):
        S, A, G = s.S, s.A, s.G; HL = 6.9; sets.weather(S, 1., t, .12, (62, 3.9, 8.)); sets.puddle(S, t); A.reset(); G.reset(); S.door.set(0); EN = 9.9; (s.wa if t < EN else s.wa2).do(A, t, 1., .8); (s.wg if t < EN else s.wg2).do(G, t, 1., .8)
        k = ease(t, HL - .55, HL + .1); mid = lp(A.hip, G.hip, .5) + V((.04, 0, -.13 + .03 * math.sin(t * 3))); sgn = 1 if A.hip.y > G.hip.y else -1            # она справа от него (−Y)
        if k: 
            A.hands['R'] = lp(A.hands['R'], mid + V((-.02, .035, .17)), k); G.hands['L'] = lp(G.hands['L'], mid + V((-.02, -.035, .17)), k); A.hdir['R'] = lp((0, 0, -1), (.12, -.1, -1), k); G.hdir['L'] = lp((0, 0, -1), (.12, .1, -1), k); A.palm['R'] = lp((0, -1, 0), (0, -1, .0), k); G.palm['L'] = lp((0, 1, 0), (0, 1, 0), k); A.curl['R'] = lerp(.3, .5, k); G.curl['L'] = lerp(.3, .55, k)
        la = pulse(t, 3.0, 5.0, .4) + pulse(t, 7.5, 9.9, .4) + pulse(t, 12.4, 14.2, .5); lg = pulse(t, 2.2, 3.4, .4) + pulse(t, 4.4, 6.4, .4) + pulse(t, 8.4, 10.4, .4) + pulse(t, 12.6, 14.4, .5); A.look, A.lookw = G.head_pos(), la * .85; G.look, G.lookw = A.head_pos(), lg * .85
        ge = pulse(t, 3.3, 5.2, .4); A.hands['L'] = lp(A.hands['L'], A.b(-.42, .5, .75 + .07 * math.sin(t * 7)), ge); A.hdir['L'] = lp((0, 0, -1), A.b(-.1, .9, .4) - A.b(0, 0, 0), ge); A.palm['L'] = lp(A.b(1, .2, 0) - A.b(0, 0, 0), (0, 0, 1), ge)
        A.face = faces(t, (0, 'smile'), (3.2, 'grin'), (5.0, 'smile'), (HL + .15, 'surprise'), (HL + .9, 'shy'), (8.6, 'love'), trans=.4); G.face = faces(t, (0, 'smile'), (3.6, 'grin'), (5.7, 'smile'), (6.3, 'shy'), (8.0, 'love'), trans=.4)
        if 3.4 < t < 4.7: v = .5 + .5 * math.sin(t * 19) * math.sin(t * 5.3); A.face['open'] = .3 * v; A.face['teeth'] = .6
        laugh(G, 's8', 'girl', t); laugh(A, 's8', 'hero', t); A.gaze[1] -= .7 * pulse(t, HL + .2, HL + 1.0, .2); q = pulse(t, .3, 1.5, .3); A.gaze[1] -= .6 * q; A.head[0] -= .25 * q; A.head[2] -= .35 * q      # косится на ту самую лужу
        A.head[0] -= .2 * pulse(t, HL + .2, HL + 1.0, .25); A.wind = .07 + .05 * math.sin(t * .9); G.wind = .22 + .1 * math.sin(t * .8 + 1); A.windir = G.windir = -1; A.mess = .0
        lean = ease(t, 12.2, 13.4); G.head[1] += .16 * lean; A.head[1] -= .1 * lean; A.apply(t); G.apply(t)
        if s.extras:
            if t < 7.9:
                passer(s.p1, s.pw[0], t); passer(s.p2, s.pw[1], t); hd_ = lp(A.head_pos(), G.head_pos(), .5)
                seated(s.p4, 7.38, 4.75, -pi / 2, t, look=s.p5.head_pos(), talk_=1., hands='table'); seated(s.p5, 9.22, 4.75, pi / 2, t, look=s.p4.head_pos(), hands='table', face='content' if t < 1 else 'smile')
                seated(s.p6, 9.58, 4.8, -pi / 2, t, look=hd_ if 3.6 < t < 6 else s.p3.head_pos(), hands='table'); seated(s.p3, 11.42, 4.8, pi / 2, t + 2, look=s.p6.head_pos(), talk_=1., hands='table'); s.bike.ride(s.p7, -15 + t * 2.9, -.6, 1, t)
            else:
                passer(s.p4, s.pw[3], t, 'smile', s.p5.head_pos()); passer(s.p5, s.pw[4], t, 'smile', s.p4.head_pos()); seated(s.p6, 30.5, 5.2, pi, t, seat=.8, look=s.p3.head_pos()); seated(s.p3, 31.4, 5.2, pi, t, seat=.8, look=s.p6.head_pos(), talk_=1.); s.bike.ride(s.p7, 42 - (t - EN) * 2.2, -1.5, -1, t)
                for P, y_, o_ in ((s.p2, -2.9, s.p1), (s.p1, -3.95, s.p2)):                  # двое у перил смотрят на закат и переговариваются
                    vis(P, True); P.reset(); P.stand(45.25, y_, -pi / 2, .14); P.spine[0] = .16; [(P.hands.__setitem__(n, V((45.95, y_ - q * .42, 1.42))), P.hdir.__setitem__(n, V((1, q * .3, -.1))), P.palm.__setitem__(n, V((0, 0, -1)))) for n, q in (('L', -1), ('R', 1))]; P.wind = .15; P.windir = -1; P.look = o_.head_pos(); P.lookw = .9 * pulse(t, 11.5 + (P is s.p1) * .6, 14.5, .5); P.face = FACES['smile']; P.apply(t)
        sets.drive(S.car, 15.5 - (t - 3.1) * 4.2, -2.35, -1, t, 3.05 < t < 6.4); sets.drive(S.car2, 60, -2, -1, t, False)
        for i, (b, w) in enumerate(zip(s.birds, s.wing)): b.location = (56 + i % 4 * 1.9 - t * .5, -9 + (i % 3) * 2.6 + t * .6, 11.5 + (i * 7 % 5) * .8 + math.sin(t + i) * .2); b.rotation_euler.z = 1.2; f = math.sin(t * 9 + i * 1.7) * .6; w[0].rotation_euler.y = f; w[1].rotation_euler.y = -f
        s.rim.location = (A.hip.x + (6 if t < 9.9 else -6), 0, 5.); s.rim.rotation_euler = (V((A.hip.x, 2.8, 2.6)) - s.rim.location).to_track_quat('-Z', 'Y').to_euler(); s.rim.data.energy = 420 if t < 9.9 else 200; fa, fg = A.eye_pos(), G.eye_pos(); m = lp(A.hip, G.hip, .5); x = m.x
        s.cam(t, [
            (0, [(0, (6.6, -3.9, 3.3), (1.2, 4.6, 3.3), 27), (3.1, (9.2, -2.3, 1.45), (4.4, 3.7, 2.75), 29)], dict(f=15, focus=lambda t: fa)),
            (3.1, [(3.1, (x + 4.9, 2.55, 3.3), (x, 2.83, 2.98), 41), (6.35, (x + 4.4, 2.7, 3.3), (x, 2.83, 3.02), 43)], dict(f=8, focus=lambda t: lp(fa, fg, .5))),
            (6.35, [(6.35, (x + 1.2, .5, 2.0), mid + V((.0, 0, .05)), 50), (7.9, (x + 1.0, .7, 1.95), mid + V((0, 0, .05)), 54)], dict(f=5)),
            (7.9, [(7.9, (x + 3.0, 1.75, 3.5), lp(fa, fg, .12) - V((0, 0, .15)), 46), (9.9, (x + 2.8, 1.85, 3.5), lp(fa, fg, .2) - V((0, 0, .15)), 50)], dict(f=7, focus=lambda t: fa)),
            (9.9, [(9.9, (x - 4.0, 2.75, 2.7), (x + 4, 2.75, 3.15), 34), (12.6, (x - 5.4, 2.9, 3.6), (x + 6, 2.4, 3.3), 30), (17.4, (x - 9.6, 3.1, 6.0), (x + 7, 1.3, 2.9), 27)], dict(f=22, focus=lambda t: lp(fa, fg, .5))),
        ])
    SFX = [(0, 'streetwarm', .7), (.3, 'step', .4), (.85, 'step', .4), (1.4, 'step', .4), (1.95, 'step', .4), (2.5, 'step', .4), (6.9, 'shimmer', .8), (7.4, 'heart', .6), (10.2, 'birds', .5), (10.5, 'tower', 1.), (12.7, 'tower', .8), (14.9, 'tower', .7)]
