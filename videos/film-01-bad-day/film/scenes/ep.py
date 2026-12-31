"""Серия «Один день. Две истории. Одна встреча»."""
import bpy
from ..stage import *
from .. import town as tw, sets_ep as se
from .part2 import passer, vis, seated, crowd

def eyes(A): return A.F['head'] @ V((0, .3, A.headC + .01))
def around(p, ang, d, dz=0.): """Камера на расстоянии d от точки; ang=0 — со стороны -Y."""; return V(p) + V((math.sin(ang) * d, -math.cos(ang) * d, dz))
def aim(o, p, to, axis='Y'): o.rotation_mode = 'QUATERNION'; o.location = p; o.rotation_quaternion = (V(to) - V(p)).to_track_quat(axis, 'Z')
def hand(A, n, p, d=(0, 1, 0), palm=(0, 0, -1), curl=.35, k=1.):
    """Кисть в точке p (мир); d — куда смотрят пальцы."""
    base = V(A.hands[n]) if A.hands[n] is not None else A.hang(n); A.hands[n] = base.lerp(V(p), clamp(k))
    if k > .02: A.hdir[n] = V((0, 0, -1)).lerp(V(d), clamp(k)); A.palm[n] = V((1 if n == 'L' else -1, .2, 0)).lerp(V(palm), clamp(k)); A.curl[n] = lerp(.35, curl, clamp(k))
def rel(A, x, y, z): """Направление в системе тела."""; return A.b(x, y, z) - A.b(0, 0, 0)
def sx_(n): return -1 if n == 'L' else 1
def chat(A, t, k, seed=0.):
    """Живые жесты рассказчика: кисти чуть двигаются, голова кивает."""
    A.head[0] += .045 * math.sin(t * 4.3 + seed) * k; A.head[1] += .06 * math.sin(t * 1.9 + seed) * k
    hand(A, 'R', A.b(.32 + .08 * math.sin(t * 3.1 + seed), .58, .78 + .1 * math.sin(t * 4.7 + seed)), rel(A, -.3, .8, .35), rel(A, -.3, 0, 1), .2, k)
def say(A, scene, who, t): laugh(A, scene, who, t); talk(A, scene, who, t)
def sit_at(A, x, y, h, seat=1.06, z=0.): A.sit(x, y, h, seat); A.hip.z += z; A.ground = z; [A.feet.__setitem__(n, A.fl(sx_(n) * .17, .66)) for n in 'LR']
def mirror_fill(): """Мягкий свет на лицо со стороны зеркала."""; area(0xffe4cc, 55, (-.6, 2.5, 4.0), (0, 1.3, 3.3), 1.0).visible_glossy = False
def evening(k=.75):
    """Тёплый вечерний свет поверх дневной декорации."""
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT':
            l = o.data
            if l.type == 'SUN': l.color = (1., .42, .18); l.energy *= .8
            elif l.type == 'AREA' and l.energy > 80: l.energy *= k; l.color = (1., .62, .42)

# ================================================================= книга
class E_BOOK(Scene):
    def __init__(s):
        p = f'{ROOT}/out/frames/s1/00056.jpg'; s.S = sets.book(p if os.path.exists(p) else None, (('Один день.', .4), ('Две истории.', .36), ('Одна', .5), ('встреча', .5))); s.c = Cam()
        s.sheets = [Sheet(24, 6, paint(0xf4e6c8, .9, .05, 1.5), .006, name='page') for _ in range(3)]
    def at(s, t):
        from .part1 import S0; S0.at(s, t); s.c.shot = 0
    SFX = [(0, 'music_box', .0), (1.6, 'page', .9), (2.3, 'page', .7)]

# ================================================================= завтрак
class E_BREAK(Scene):
    """Он завтракает, смеётся над видео и пишет ей."""
    def __init__(s):
        S = s.S = se.kitchen(); s.A = Actor('hero'); s.c = Cam(); z = S.tz
        b = Build(); se.plate(b, -.02, .72, z, 'toast'); b.obj('plate'); se.glass_of(.68, .72, z, 0xf2a22c, 'juice')
        s.cup, _ = cup(); s.sauc = saucer(); s.sauc.location = (-.6, .9, z); s.toast = Build().box(.22, .2, .05, paint(0xd99a55, .7, .2, 7.), 0, 0, 0, .025).obj('slice'); s.ph = se.phone()
    def at(s, t):
        S, A = s.S, s.A; z = S.tz; A.reset(); A.mess = .3; sit_at(A, 0, 1.5, pi, .99); S.motes.at(t)
        A.spine = [.12 - .05 * pulse(t, 8.9, 11.0, .5), 0, 0]
        for n in 'LR': hand(A, n, V((-sx_(n) * .42, 1.02, z + .07)), (sx_(n) * .25, -1, -.05), (0, 0, -1), .25)
        bite = pulse(t, .5, 2.0, .45); tp = V((-.3, .9, z + .08)).lerp(A.b(.02, .42, 1.0), bite); hand(A, 'R', tp + V((-.14, .03, -.02)), (1, -.1, .25), (0, -.3, .9), .55, pulse(t, .1, 2.45, .35))
        sip = pulse(t, 1.9, 3.0, .35) + pulse(t, 9.5, 11.6, .5); home = V((-.6, .9, z + .03)); cp = home.lerp(A.b(-.02, .42, 1.02), sip)
        if t > 1.55 and (t < 3.05 or t > 9.2): hand(A, 'L', cp + V((.2, .0, .09)), (-1, -.15, 0), (-.1, 1, 0), .6, pulse(t, 1.6, 3.1, .3) + ease(t, 9.2, 9.6))
        look = pulse(t, 2.7, 9.3, .4); pp = V((-.55, .75, z)).lerp(A.b(.1, .55, .86), ease(t, 2.6, 3.1) * (1 - ease(t, 8.9, 9.4)))
        hand(A, 'R', pp + V((-.13, .06, -.06)), (.6, -.5, .65), (.3, -.5, .8), .55, look)
        if 5.7 < t < 7.1: hand(A, 'L', pp + V((.14, .03, .02 + .012 * math.sin(t * 17))), (-.8, -.3, .3), (-.3, .5, -.6), .55, pulse(t, 5.7, 7.1, .3))
        A.look = lp(V((-.3, -2, 2.6)), pp + V((0, 0, .08)), look); A.lookw = .5 + .3 * look
        A.face = faces(t, (0, 'content'), (.6, 'smile'), (1.9, 'content'), (2.7, 'interest'), (3.0, 'grin'), (5.7, 'smile'), (7.0, 'love'), (9.5, 'content'), (10.4, 'love'), trans=.35)
        if .9 < t < 2.3: A.face = dict(A.face); A.face['open'] = max(0, math.sin((t - .9) * 9)) * .28
        say(A, 'e_break', 'hero', t); A.apply(t)
        hp = A.palm_at('R', .12) + V((0, -.02, .1)); (aim(s.ph, hp.lerp(V((-.55, .75, z + .02)), 1 - ease(t, 2.6, 3.1) + ease(t, 9.0, 9.4)), eyes(A)) )
        if .15 < t < 2.3: s.toast.location = A.palm_at('R', .1) + V((.06, -.02, .04)); s.toast.rotation_euler = (1.1 * bite, 0, .3); show(s.toast, True)
        else: show(s.toast, False)
        held = ease(t, 1.75, 1.95) * (1 - ease(t, 2.9, 3.0)) + ease(t, 9.55, 9.7); p = home.lerp(A.palm_at('L', .1) + V((-.13, -.02, -.1)), clamp(held)); put(s.cup, T(*p) @ R('X', -22 * sip)); S.steam.at(t, p + V((0, 0, .26)), .55, .5, .4)
        e = eyes(A); s.cam(t, [
            (0, [(0, (.5, -5.0, 3.9), (0, 1.0, 2.35), 38), (2.6, (.3, -4.4, 3.75), (0, 1.05, 2.4), 40)], dict(f=9)),
            (2.6, [(2.6, around(e, .32, 3.5, .35), e + V((0, -.1, -.42)), 50), (6.6, around(e, .18, 3.0, .25), e + V((0, -.1, -.36)), 54)], dict(f=6, focus=lambda t: e)),
            (6.6, [(6.6, (-2.8, -2.4, 3.5), (0, 1.2, 2.65), 52), (11, (-2.1, -2.7, 3.45), (0, 1.25, 2.7), 57)], dict(f=7, focus=lambda t: e)),
        ])
    SFX = [(0, 'room', .5), (.2, 'cup', .4), (1.0, 'click', .4), (2.3, 'cup', .7), (2.8, 'beep', .5), (5.9, 'click', .5), (6.3, 'click', .5), (6.7, 'click', .5), (9.45, 'beep', .7)]

# ================================================================= её утро
def lie(A, t):
    """Лежит на спине в кровати."""
    A.hip = V((-.95, 2.42, 1.4)); A.heading = pi; A.pitch = pi / 2
    for n in 'LR': A.feet[n] = A.b(sx_(n) * .17, 0, -HIP + .12); A.hands[n] = A.b(sx_(n) * .2, .3, .22 + .08 * sx_(n)); A.curl[n] = .3; A.palm[n] = rel(A, 0, -1, 0)
def her_room(night=False):
    S = sets.bedroom(her=True); S.phone.location = (1.14, 3.95, S.top); S.phone.rotation_euler.z = .3; [setattr(h, 'location', (2.2 + i * .3, 4.46, 4.13)) for i, h in enumerate(S.hang)]; S.keys.location = S.hook; show(S.keys, False)
    S.clock.set((.74, 4.18, S.top), (0, 0, .2)); S.door.set(0); [show(o, False) for o in S.slip]; return S

class E_WAKE(Scene):
    """Она просыпается и читает сообщение."""
    def __init__(s): s.S = her_room(); s.A = Actor('girl'); s.A.wear('home'); s.c = Cam(); s.ph = se.phone(); show(s.S.phone, False)
    def at(s, t):
        S, A = s.S, s.A; A.reset(); S.motes.at(t); A.mess = .45; up = ease(t, 8.9, 10.1); lie(A, t); A.breath = 1.5
        stretch = pulse(t, 3.3, 5.3, .6); buzz = ease(t, 5.0, 5.7)
        for n in 'LR': A.hands[n] = lp(A.hands[n], A.b(sx_(n) * .52, .12, 1.95), stretch); A.palm[n] = lp(A.palm[n], rel(A, 0, 1, 0), stretch)
        if stretch > .05: A.spine[0] -= .08 * stretch; A.head[0] += .12 * stretch
        if up: A.pitch = lerp(pi / 2, .08, up); A.hip = V((-.95, 2.42 - .1 * up, lerp(1.4, 1.5, up)))
        if up > .01:
            for n in 'LR': A.feet[n] = A.feet[n].lerp(V((-.95 - sx_(n) * .2, 2.34 - HIP * .99, 1.08)), up)
        A.head[0] += -.3 * (1 - up) * ease(t, 5.4, 6)
        e0 = V((-.95, 4.05, 1.75)).lerp(V((-.95, 2.2, 3.15)), up)
        pp = V((-1.15, 3.5, 2.45)).lerp(V((-.95, 1.72, 2.55)), up); k = buzz
        if k > .02:
            hand(A, 'R', pp + V((.02 if up < .5 else -.14, .02, -.12)), lp((0, .75, .65), (.6, -.5, .6), up), lp((0, .55, -.8), (.4, -.4, .8), up), .55, k)
            if up > .3: hand(A, 'L', pp + V((.16, .0, -.08 + (.012 * math.sin(t * 15) if 10.0 < t < 11.0 else 0))), (-.7, -.4, .5), (-.5, .5, -.5), .5, up)
        A.look = pp if t > 5.3 else None; A.lookw = .7
        A.face = faces(t, (0, 'sleep'), (3.0, 'oneeye'), (3.8, 'effort'), (4.7, 'content'), (5.1, 'interest'), (5.9, 'smile'), (8.3, 'love'), (10.0, 'love'), (13.2, 'content'), trans=.4)
        if 3.4 < t < 4.6: y = pulse(t, 3.4, 4.6, .45); A.face = dict(A.face); A.face['open'] = .7 * y; A.face['rnd'] = .6 * y; A.face['lid'] *= 1 - y
        say(A, 'e_wake', 'girl', t); A.apply(t)
        sets.blanket(S, .0, 1 - .65 * up, math.sin(t * 1.9) if t < 8.9 else 0, -.95); S.pillow.location = (-.95, 4.12, 1.33); S.pillow.rotation_euler = (.12, 0, 0)
        show(s.ph, k > .5); aim(s.ph, A.palm_at('R', .12) + (V((0, 0, .12)) if up > .5 else V((0, -.1, .02))), eyes(A))
        e = eyes(A); s.cam(t, [
            (0, [(0, (3.7, -4.4, 4.5), (-.55, 3.1, 1.9), 36), (3.0, (2.9, -3.1, 4.1), (-.7, 3.35, 1.9), 40)], dict(f=9)),
            (3.0, [(3.0, e0 + V((1.5, -1.9, 2.3)), e0 + V((0, -.25, 0)), 52), (5.6, e0 + V((1.3, -1.7, 2.1)), e0 + V((0, -.2, .0)), 55)], dict(f=6, focus=lambda t: e)),
            (5.6, [(5.6, (1.6, 2.0, 3.9), (-.95, 3.75, 2.05), 44), (8.8, (1.3, 2.3, 3.7), (-.95, 3.8, 2.1), 48)], dict(f=6, focus=lambda t: e)),
            (8.8, [(8.8, (1.5, -2.4, 3.7), (-.9, 2.4, 2.55), 42), (10.2, (.6, -2.3, 3.45), (-.95, 2.3, 2.75), 48), (14, (.1, -1.9, 3.35), (-.95, 2.3, 2.85), 54)], dict(f=7, focus=lambda t: e)),
        ])
    SFX = [(0, 'room', .5), (.3, 'birds', .5), (3.4, 'cloth', .5), (5.0, 'beep', .8), (5.25, 'beep', .8), (9.0, 'cloth', .6), (10.3, 'click', .5), (10.8, 'click', .5), (13.3, 'beep', .6)]

def her_bathroom():
    S = sets.bathroom(); show(S.blob, False); put(S.paste, mat((1, 0, 0), (0, 1, 0), (0, 0, 1), (-.45, 2.3, 1.92))); put(S.brush, mat((0, 0, 1), (-1, 0, 0), (0, -1, 0), (.62, 2.35, 1.9))); show(S.stream, False); show(S.drip, False); S.drops.off(); return S

class E_WASH(Scene):
    """Умывается и расчёсывается."""
    def __init__(s):
        s.S = her_bathroom(); mirror_fill(); s.A = Actor('girl'); s.A.wear('home'); s.c = Cam(); b = Build(); b.box(.13, .3, .09, enamel(0xd98a8f), 0, .02, -.045, .035); [b.box(.012, .012, .09, 0x4a3026, x * .03, -.1 + j * .045, -.13, .003) for x in (-1, 0, 1) for j in range(6)]; b.tube([(0, -.13, 0), (0, -.4, 0)], .028, enamel(0xd98a8f)); s.br = b.obj('hairbrush')
    def at(s, t):
        S, A = s.S, s.A; A.reset(); S.motes.at(t); A.mess = .25; wash = pulse(t, -.6, 2.3, .55); A.stand(0, 1.28, 0); A.feet = {'L': V((-.18, 1.28, 0)), 'R': V((.18, 1.28, 0))}
        A.spine = [.1 + .42 * wash, 0, 0]; A.hip.y -= .12 * wash; A.pelv = [-.25 * wash, 0, 0]
        rub = math.sin(t * 9)
        for n in 'LR':
            if wash > .02: hand(A, n, A.F['head'] @ V((sx_(n) * .14, .42, A.headC - .22 + .1 * rub)) if 'head' in A.F else A.b(sx_(n) * .14, .6, 1.05), (-sx_(n) * .25, -.1, 1), (0, -1, 0), .2, wash * ease(t, .1, .5))
        br = ease(t, 2.35, 2.9); st = (t * 1.3) % 1
        if br > .02:
            top = A.b(.36, .14, 1.82 - .5 * ease(st, 0, .75)); hand(A, 'R', top + V((.04, -.06, -.14)), (-.3, .2, 1), (-1, 0, 0), .75, br); A.head[1] = .14 * br; A.head[0] += .03 * math.sin(t * 8) * br
            hand(A, 'L', A.b(-.34, .16, 1.15), (0, .2, 1), (1, 0, 0), .4, br)
        A.face = faces(t, (0, 'content'), (2.3, 'smile'), (3.8, 'love'), trans=.35)
        say(A, 'e_wash', 'girl', t); A.apply(t)
        show(S.stream, t < 2.1); S.stream.scale = (1, 1, 1); (S.drops.burst((t * 1.7) % 1 * .45, (0, 2.42, 1.9), .7, 1.6, floor=1.87) if t < 2.1 else S.drops.off())
        if br > .02: A.hold(s.br, 'R', R('X', 90) @ T(0, -.05, .02), .1)
        show(s.br, br > .5); [show(o, True) for o in (S.mirror, S.sconce, S.front)]
        s.cam(t, [
            (0, [(0, (2.5, -.2, 3.7), (0, 2.0, 2.8), 40), (2.4, (2.3, .1, 3.6), (0, 2.0, 2.85), 43)], dict(f=9, focus=lambda t: eyes(A))),
            (2.4, [(2.4, (-1.6, -1.6, 4.0), (-.2, 3.0, 3.55), 62), (5.0, (-1.4, -1.25, 3.9), (-.2, 3.0, 3.55), 68)], dict(f=10)),
        ])
    SFX = [(0, 'washing', .7), (.5, 'drip', .5), (1.1, 'drip', .5), (1.8, 'drip', .5), (2.9, 'cloth', .3), (3.7, 'cloth', .3), (4.4, 'cloth', .3)]

def dress_prop(c, name):
    """Платье на плечиках; начало координат — крючок."""
    b = Build(); m = cloth(c, .14); b.add(g_lathe([(.001, -.18), (.26, -.2), (.3, -.3), (.19, -.62), (.2, -.7), (.46, -1.42), (.44, -1.46), (.0, -1.46)], 40), m, S(1, .34, 1)); b.tube([(0, 0, -.2), (0, 0, -.04), (0, .03, .01), (0, .0, .05)], .012, metal(), n=6); b.tube([(-.3, 0, -.24), (0, 0, -.1), (.3, 0, -.24)], .02, wood(0xc99a62, 'x'), n=8); b.add(g_torus(.2, .025, 30, 8), cloth(0x6b4030), T(0, 0, -.66) @ S(1, .36, 1)); return b.obj(name)

class E_DRESS(Scene):
    """Голубое или розовое?"""
    def __init__(s): s.S = her_room(); s.A = Actor('girl'); s.A.wear('home'); s.c = Cam(); s.blue = dress_prop(0x8fb4d8, 'blue'); s.pink = dress_prop(0xe08c98, 'pink')
    def at(s, t):
        S, A = s.S, s.A; A.reset(); S.motes.at(t); A.mess = .1; A.stand(2.0, 1.6, pi, 0); A.hip.x += .04 * math.sin(t * 1.4)
        pick = ease(t, 3.5, 4.2); ub = pulse(t, .5, 2.0, .35); up = pulse(t, 1.4, 3.2, .35)
        bl = A.b(-.62 + .1 * ub, .42 + .12 * ub, .78 + .22 * ub).lerp(A.b(-.8, .1, .25), pick); pk = A.b(.62 - .1 * up, .42 + .12 * up, .78 + .22 * up).lerp(A.b(.08, .42, .95), pick)
        hand(A, 'L', bl, rel(A, .2, .3, 1), rel(A, 1, 0, 0), .8); hand(A, 'R', pk, rel(A, -.2, .3, 1), rel(A, -1, 0, 0), .8)
        A.look = lp(bl, pk, ease(t, 1.3, 1.8)) + V((0, 0, -.5)) if t < 2.6 else V((2.0, -2.0, 3.3)); A.lookw = .7; A.head[1] = .12 * pulse(t, .6, 2.0, .4) - .12 * pulse(t, 2.0, 3.4, .4) + .1 * pick
        A.face = faces(t, (0, 'interest'), (2.4, 'smile'), (3.5, 'grin'), (4.8, 'love'), trans=.35)
        if t > 4.6: A.spine[2] = .1 * math.sin((t - 4.6) * 5) * (1 - ease(t, 5.5, 6))
        say(A, 'e_dress', 'girl', t); A.apply(t)
        for o, n, k in ((s.blue, 'L', 0), (s.pink, 'R', pick)):
            p = A.palm_at(n, .08) + V((0, 0, .06)); o.location = p; o.rotation_euler = (0, .05 * math.sin(t * 3 + k), 0)
        sets.blanket(S, .25, 0, 0, -.95); e = eyes(A)
        s.cam(t, [
            (0, [(0, (2.5, -4.2, 3.4), (2.0, 1.6, 2.5), 40), (3.4, (2.25, -3.8, 3.35), (2.0, 1.6, 2.55), 43)], dict(f=9, focus=lambda t: e)),
            (3.4, [(3.4, around(e, -.2, 3.7, .2), e + V((0, 0, -.6)), 46), (6, around(e, -.1, 3.3, .15), e + V((0, 0, -.5)), 50)], dict(f=7, focus=lambda t: e)),
        ])
    SFX = [(0, 'room', .5), (.5, 'cloth', .5), (1.6, 'cloth', .5), (3.6, 'cloth', .6), (4.6, 'pop', .4)]

class E_TEA(Scene):
    """Чай у окна и выход из дома."""
    def __init__(s):
        s.S = se.kitchen(her=True); s.A = Actor('girl'); s.c = Cam(); s.cup, _ = cup(0xf2d4d8, 0xd98f8f); s.w = Walk([(1.7, 1.15), (2.6, .3), (4.9, -.2)], 3.9, 7.4, step=.82)
        b = Build(); se.plate(b, -.1, .5, s.S.tz, 'cake'); b.obj('plate')
    def at(s, t):
        S, A = s.S, s.A; A.reset(); S.motes.at(t); A.mess = .06; go = ease(t, 3.7, 4.2)
        if t < 3.9: A.stand(1.7, 1.15, -1.35, 0)
        else: s.w.do(A, t, arms=1.)
        sip = pulse(t, 1.0, 2.6, .5); c = A.b(0, .46, .82).lerp(A.b(0, .33, 1.3), sip)
        for n in 'LR': hand(A, n, c + rel(A, sx_(n) * .17, -.04, .06), rel(A, -sx_(n), .25, .05), rel(A, -sx_(n), 0, 0), .5, 1 - go)
        A.look = V((4.5, 2.3, 3.4)) if t < 2.9 else (V((4.0, .2, 3.3)) if t < 3.9 else None); A.lookw = .65
        A.face = faces(t, (0, 'smile'), (1.0, 'content'), (2.6, 'love'), (3.4, 'smile'), (4.6, 'grin'), trans=.4)
        say(A, 'e_tea', 'girl', t); A.apply(t)
        m = lp(A.palm_at('L', .1), A.palm_at('R', .1), .5) + V((0, 0, -.1)); p = m.lerp(V((1.0, .55, S.tz + .02)), go); put(s.cup, T(*p) @ R('X', 14 * sip)); S.steam.at(t, p + V((0, 0, .26)), .55, .55, .4); e = eyes(A)
        s.cam(t, [
            (0, [(0, (4.6, .7, 3.7), (1.5, 1.3, 2.9), 44), (3.7, (4.2, 1.0, 3.55), (1.55, 1.25, 3.0), 50)], dict(f=7, focus=lambda t: e)),
            (3.7, [(3.7, (.2, -4.6, 3.6), (2.3, .8, 2.3), 38), (6.5, (.6, -4.8, 3.6), (3.4, .4, 2.3), 38)], dict(f=10)),
        ])
    SFX = [(0, 'room', .5), (.2, 'birds', .4), (1.6, 'cup', .5), (4.1, 'cup', .6), (4.5, 'step', .4), (5.1, 'step', .4), (5.7, 'step', .4), (6.2, 'door', .6)]

# ================================================================= полдень
def clear_view(x0, x1):
    """Убирает зонтики, деревья и фонари у бордюра, которые заслоняют героев."""
    for o in list(bpy.context.scene.collection.objects):
        x, y = o.location.x, o.location.y
        if (o.name.startswith('parasol') and 7 < x < 12) or (o.name.startswith(('tree', 'lamp', 'basket')) and .8 < y < 1.9 and x0 < x < x1): show(o, False)
class E_SHOP(Scene):
    """Он гуляет, покупает цветы и перепрыгивает лужу."""
    def __init__(s):
        S = s.S = sets.street(); clear_view(4., 18.); A = s.A = Actor('hero'); A.wear('suit'); s.c = Cam(); crowd(s, ['p1', 'p2', 'p3', 'p4', 'p6', 'p7']); s.F_ = Actor('p5'); s.bq = se.bouquet()
        s.w = Walk([(5.6, 3.1), (9.5, 3.4), (11.9, 4.45)], -.7, 5.6, step=.97, z=.14, ease_out=.6); s.w2 = Walk([(8.6, 2.75), (3.3, 2.75)], 18.0, 21.9, step=.95, z=.14, ease_in=.05); s.w3 = Walk([(.55, 2.75), (-3.5, 2.8)], 25.6, 30, step=.92, z=.14)
        s.pw = [Walk([(7.5, 2.3), (-6, 2.3)], -.5, 13, step=.92, z=.14), Walk([(2.5, 3.9), (17, 3.3)], 1.5, 15, step=.86, z=.14), Walk([(-6, 3.9), (9, 3.9)], 17, 29, step=.9, z=.14)]
    def at(s, t):
        S, A, F = s.S, s.A, s.F_; wind = .25 + .15 * math.sin(t); sets.weather(S, .15, t, wind); S.motes = None; A.reset(); A.ground = .14; A.wind = wind * .5; A.mess = .12; F.reset(); vis(F, t < 17.9); S.door.set(0)
        if t >= 17.9: F.stand(13.55, 4.45, pi / 2, .14); F.apply(t); vis(F, False)
        J0, J1 = 22.45, 23.2
        if t < 5.8: s.w.do(A, t)
        elif t < 17.9: A.stand(11.9, 4.45, -pi / 2, .14)
        elif t < 21.9: s.w2.do(A, t)
        elif t < 25.6:
            q = seg(t, J0, J1); x = lerp(3.3, .55, q); h = math.sin(q * pi); crouch = pulse(t, 21.9, J0 + .12, .3) + pulse(t, J1 - .06, J1 + .5, .14)
            A.stand(x, 2.75, pi / 2, .14); A.hip.z += h * .85 - .3 * crouch; A.spine[0] = .28 * crouch + .12 * h
            for n in 'LR': A.feet[n] = V((x + .02 - .25 * h * sx_(n), 2.75 + sx_(n) * .17, .14 + h * (1.0 if n == 'R' else .8))); A.fpitch[n] = -.3 * h
        else: s.w3.do(A, t)
        # букет: продавец берёт из ведра и отдаёт
        give = ease(t, 16.2, 17.2); has = t > 16.9
        if t < 17.9:
            F.stand(13.55, 4.45, pi / 2, .14); turn = pulse(t, 14.2, 15.9, .5); F.heading = pi / 2 - 1.9 * turn; F.spine[0] = .22 * turn
            F.look = V((11.9, 4.45, 3.4)) if turn < .5 else V((13.7, 5.5, 1.2)); F.face = faces(t, (0, 'smile'), (9.3, 'interest'), (11.5, 'smile'), (13.6, 'grin'), (16.0, 'smile'))
            hold = ease(t, 15.2, 16.0) * (1 - ease(t, 16.9, 17.4))
            fp = F.b(.05, .5, .72).lerp(V((12.72, 4.4, 2.3)), give); hand(F, 'R', fp, rel(F, -.2, .9, .2), rel(F, -1, 0, .1), .7, max(turn, hold))
            chat(F, t, .5 * (pulse(t, 9.3, 11.4, .3) + pulse(t, 14.9, 16.0, .3)), 2.)
            say(F, 'e_shop', 'florist', t); F.apply(t)
        if 6.0 < t < 16.6:
            chat(A, t, pulse(t, 6.2, 8.7, .3) + pulse(t, 11.5, 14.0, .35), .5); shy = pulse(t, 11.4, 14.4, .4); A.head[0] -= .12 * shy
        if has:
            k = ease(t, 16.9, 17.6); hp = A.b(.05, .48, .7).lerp(A.b(.02, .42, .92), pulse(t, 17.4, 18.0, .3))
            if 16.9 <= t < 17.9: hp = V((12.62, 4.4, 2.28)).lerp(hp, k)
            if t > 22.0: hp = hp.lerp(A.b(.3, .5, .9), pulse(t, 22.2, 23.3, .2))
            hand(A, 'R', hp + rel(A, .08, 0, -.04), rel(A, -.9, .3, .1), rel(A, -.2, -1, 0), .85)
            if 22.3 < t < 23.35: hand(A, 'L', A.b(-.85, .1, .75), rel(A, -1, .1, 0), (0, 0, -1), .1)
        elif 15.8 < t: hand(A, 'R', V((12.55, 4.4, 2.25)), (1, -.1, 0), (0, -1, 0), .5, ease(t, 15.8, 16.8))
        A.look = F.head_pos() if 5.4 < t < 17 else (V((1.9, 2.7, .1)) if 21.2 < t < 22.4 else None); A.lookw = .7
        A.face = faces(t, (0, 'content'), (2.0, 'smile'), (6.0, 'grin'), (9.3, 'smile'), (11.4, 'shy'), (14.8, 'interest'), (16.6, 'grin'), (18.0, 'content'), (21.3, 'interest'), (21.9, 'effort'), (22.45, 'surprise'), (23.35, 'grin'), (25.6, 'content'), trans=.35)
        say(A, 'e_shop', 'hero', t); A.apply(t)
        if has: s.bq.location = A.palm_at('R', .1) + V((0, -.02, .02)); s.bq.rotation_euler = (.18, -.1, 0); show(s.bq, True)
        elif t > 15.2: s.bq.location = F.palm_at('R', .1) + V((0, -.02, .02)); s.bq.rotation_euler = (.1, 0, 0); show(s.bq, True)
        else: show(s.bq, False)
        sets.puddle(S, t, [(-9, .1)]); (S.splash.off()); (S.splash2.off()); (S.wall.off() if hasattr(S, 'wall') else None)
        sets.drive(S.car, -18 + (t - 1) * 5.5, -.55, 1, t, 1 < t < 9); sets.drive(S.car2, 24 - (t - 19) * 5.0, -3., -1, t, 19 < t < 28)
        if s.extras:
            for i, (a, wk) in enumerate(zip((s.p1, s.p3, s.p2), s.pw)):
                if (i < 2 and t < 5.9) or (i == 2 and t >= 17.9): passer(a, wk, t, 'smile')
                else: vis(a, False)
            seated(s.p4, 7.38, 4.75, -pi / 2, t, look=V((9.2, 4.75, 2.6)), talk_=1., hands='table'); seated(s.p6, 9.22, 4.75, pi / 2, t, look=V((7.4, 4.75, 2.6)), hands='table')
            s.bike.ride(s.p7, 20 - t * 3.6, .1, -1, t, on=t < 5.8)
        e = eyes(A); ef = V((13.45, 4.4, 3.45)); jx = A.hip.x
        s.cam(t, [
            (0, [(0, (3.4, -3.4, 3.7), (7.6, 3.5, 2.4), 36), (3.0, (7.2, -2.6, 3.4), (9.4, 3.7, 2.45), 40), (5.9, (10.4, -2.4, 3.3), (11.9, 4.4, 2.5), 40)], dict(f=11)),
            (5.9, [(5.9, (12.7, -1.9, 3.3), (12.72, 4.45, 2.6), 42), (9.2, (12.7, -1.3, 3.25), (12.72, 4.45, 2.65), 44)], dict(f=9)),
            (9.2, [(9.2, around(ef, -.85, 3.6, .15), ef + V((0, 0, -.35)), 52), (11.4, around(ef, -.8, 3.3, .1), ef + V((0, 0, -.32)), 54)], dict(f=6)),
            (11.4, [(11.4, around(V((11.9, 4.45, 3.45)), .85, 3.6, .15), (11.9, 4.45, 3.1), 52), (14.6, around(V((11.9, 4.45, 3.45)), .75, 3.2, .1), (11.9, 4.45, 3.15), 55)], dict(f=6, focus=lambda t: e)),
            (14.6, [(14.6, (11.9, -1.6, 3.4), (12.9, 4.45, 2.55), 42), (17.9, (12.3, -1.2, 3.2), (12.5, 4.45, 2.6), 46)], dict(f=9)),
            (17.9, [(17.9, (2.0, -1.6, 3.2), (6.4, 2.8, 2.5), 40), (20.4, (1.6, -1.8, 3.0), (4.8, 2.75, 2.3), 40)], dict(f=9, focus=lambda t: e)),
            (20.4, [(20.4, (1.9, -4.4, 1.7), (2.4, 2.75, 1.75), 36), (23.3, (1.7, -4.6, 2.0), (1.4, 2.75, 1.9), 36)], dict(f=11)),
            (23.3, [(23.3, around(V((.55, 2.75, 3.4)), -.75, 3.9, .0), (.55, 2.75, 2.85), 46), (25.6, around(V((.55, 2.75, 3.4)), -.7, 3.5, .0), (.55, 2.75, 2.9), 50)], dict(f=7, focus=lambda t: e)),
            (25.6, [(25.6, (2.6, -2.6, 3.3), (-.6, 2.8, 2.5), 40), (28, (3.4, -3.6, 4.0), (-1.8, 2.8, 2.4), 38)], dict(f=10)),
        ])
    SFX = [(0, 'street', .8), (.4, 'bikebell', .6), (.5, 'step', .4), (1.1, 'step', .4), (1.7, 'step', .4), (2.3, 'step', .4), (2.9, 'step', .4), (3.5, 'step', .4), (4.1, 'step', .4), (4.7, 'step', .4), (16.9, 'cloth', .6), (18.6, 'step', .4), (19.2, 'step', .4), (19.8, 'step', .4), (20.4, 'step', .4), (21.0, 'step', .4), (22.45, 'jump', .7), (23.2, 'thud', .6), (24.0, 'ding', .6), (24.5, 'carpass', .5)]

def bag(c):
    b = Build(); b.box(.34, .2, .4, paint(c, .6, .1), 0, 0, -.55, .02); b.tube([(-.09, 0, -.16), (-.06, 0, 0), (.06, 0, 0), (.09, 0, -.16)], .012, 0x6b4030, n=6); return b.obj('bag')

class E_CAFE(Scene):
    """Она с подругой: кафе и покупки."""
    def __init__(s):
        S = s.S = sets.street(); clear_view(2., 20.); s.A = Actor('girl'); s.B = Actor('p4'); s.c = Cam(); crowd(s, ['p1', 'p2', 'p3', 'p5', 'p6', 'p7'])
        s.cups = [cup(0xf6f0e2, 0xd98f8f)[0], cup(0xf6f0e2, 0x7fa8b8)[0]]; [setattr(o, 'location', (x, 4.62, 1.7)) for o, x in zip(s.cups, (8.02, 8.6))]
        b = Build(); se.plate(b, 8.3, 4.95, 1.69, 'cake'); b.obj('cake'); s.bags = [bag(0xf2d4a0), bag(0x9fc4c8), bag(0xe9a9b4)]
        s.wa = Walk([(7.0, 3.3), (10.2, 3.4), (12.5, 4.25)], 20.0, 25.8, step=.86, z=.14, ease_in=.05); s.wb = Walk([(5.7, 3.7), (9.2, 3.9), (11.2, 4.4)], 20.0, 26.0, step=.86, z=.14, ease_in=.05)
        s.pw = [Walk([(17, 2.3), (-2, 2.3)], -1, 19, step=.92, z=.14), Walk([(-2, 3.0), (15, 3.0)], 2, 22, step=.86, z=.14)]
    def at(s, t):
        S, A, B = s.S, s.A, s.B; sets.weather(S, .15, t, .2); S.motes = None; A.reset(); B.reset(); A.mess = .05; S.door.set(0)
        W = t >= 20.0
        if not W:
            sit_at(A, 7.38, 4.75, -pi / 2, .98, .13); sit_at(B, 9.22, 4.75, pi / 2, .98, .13); A.spine = [.1, 0, .03 * math.sin(t * .7)]; B.spine = [.13, 0, .03 * math.sin(t * .9 + 1)]
            for X, O in ((A, B), (B, A)):
                for n in 'LR': hand(X, n, X.b(sx_(n) * .2, .52, .52), rel(X, -sx_(n) * .4, .9, -.05), (0, 0, -1), .25)
                X.look = O.head_pos() if O.F else None; X.lookw = .8
            sip = pulse(t, -.2, 1.6, .5); cp = A.b(0, .34, 1.15); hand(A, 'R', A.hands['R'].lerp(cp, sip), rel(A, -.4, .6, .2), rel(A, -1, 0, 0), .5, sip)
            chat(B, t, pulse(t, .9, 3.4, .35) + pulse(t, 14.5, 17.0, .35), 1.3); chat(A, t, pulse(t, 4.0, 7.0, .4) + pulse(t, 9.2, 11.2, .3), .4)
            dream = pulse(t, 3.6, 7.4, .5); hand(A, 'L', A.b(-.2, .36, 1.12), rel(A, .4, -.1, 1), rel(A, 1, 0, 0), .4, dream); A.head[1] += .16 * dream; A.head[0] -= .06 * dream
            A.face = faces(t, (0, 'smile'), (3.6, 'love'), (7.6, 'smile'), (9.1, 'grin'), (14.4, 'smile'), (19.0, 'grin'), trans=.35)
            B.face = faces(t, (0, 'smile'), (.9, 'grin'), (3.6, 'interest'), (7.6, 'gasp'), (9.2, 'smile'), (10.6, 'grin'), (14.4, 'grin'), trans=.3)
            nod(B, t, 5.2, 6.7); 
        else:
            s.wa.do(A, t); s.wb.do(B, t)
            st = ease(t, 25.6, 26.3)
            if t >= 26.0: A.stand(12.5, 4.25, -1.6 + 3.15 * ease(t, 27.9, 28.6), .14); B.stand(11.2, 4.4, -1.6, .14)
            pt = pulse(t, 26.4, 28.3, .4); hand(A, 'R', A.b(.45, .72, 1.0), rel(A, .15, 1, -.1), (0, 0, -1), .15, pt)
            A.look = V((13.6, 5.3, 2.2)) if 26 < t < 26.6 else (B.head_pos() if t > 27.9 else None); B.look = V((13.6, 5.3, 2.2)) if 26.3 < t < 27.3 else (A.head_pos() if t > 28.3 else None); A.lookw = B.lookw = .75
            A.face = faces(t, (19, 'grin'), (21.5, 'smile'), (26.0, 'awe'), (27.2, 'grin'), (28.6, 'shy'), (30.5, 'love'), trans=.35)
            B.face = faces(t, (19, 'smile'), (23, 'grin'), (26.4, 'interest'), (28.5, 'giggle'), (30.6, 'smile'), trans=.35)
            if t > 29.6: hand(A, 'R', A.b(.26, .36, .95), rel(A, -.6, .4, .6), rel(A, -1, -.3, 0), .3, pulse(t, 29.6, 33.6, .5))
        say(A, 'e_cafe', 'girl', t); say(B, 'e_cafe', 'friend', t); A.apply(t); B.apply(t)
        show(s.cups[0], True)
        if not W and pulse(t, -.2, 1.6, .5) > .3: s.cups[0].location = A.palm_at('R', .1) + V((.08, 0, -.1))
        else: s.cups[0].location = (8.02, 4.62, 1.7)
        for i, (o, X, n) in enumerate(zip(s.bags, (A, A, B), ('L', 'R', 'L'))):
            if not W: o.location = (7.1 + i * .25 if i < 2 else 9.6, 4.3, .72); o.rotation_euler = (0, 0, .3 * i)
            else:
                show(o, not (i == 1 and t > 26.3)); o.location = X.palm_at(n, .08); o.rotation_euler = (0, 0, X.heading)
        sets.puddle(S, t, [(-9, .1)]); S.splash.off(); S.splash2.off()
        sets.drive(S.car, -20 + (t - 20) * 5.5, -.55, 1, t, 20 < t < 28); sets.drive(S.car2, 30 - (t - 1) * 4.0, -3., -1, t, 1 < t < 10)
        if s.extras:
            vis(s.p1, False); vis(s.p3, False)
            seated(s.p5, 10.02, 4.8, -pi / 2, t, look=V((11, 4.8, 2.6)), talk_=1., hands='table') if not W else vis(s.p5, False)
            seated(s.p6, -6.6, 5.2, pi, t, seat=.8, look=V((-2, 1, 2.5))); s.bike.ride(s.p7, -6 + t * 3.2, .1, 1, t, on=t < 8); vis(s.p2, False)
        ea, eb = eyes(A), eyes(B); mid = (ea + eb) / 2
        TWO = [(0, (8.3, -1.2, 3.55), (8.3, 4.75, 2.45), 40), (3.6, (8.3, -.6, 3.4), (8.3, 4.75, 2.55), 43)]
        CA = lambda a, b: [(a, around(ea, .78, 3.3, .2), ea + V((0, 0, -.3)), 52), (b, around(ea, .68, 2.9, .15), ea + V((0, 0, -.26)), 55)]
        CB = lambda a, b: [(a, around(eb, -.78, 3.3, .2), eb + V((0, 0, -.3)), 52), (b, around(eb, -.68, 2.9, .15), eb + V((0, 0, -.26)), 55)]
        s.cam(t, [
            (0, TWO, dict(f=11)),
            (3.6, CA(3.6, 7.5), dict(f=6, focus=lambda t: ea)),
            (7.5, CB(7.5, 9.0), dict(f=6, focus=lambda t: eb)),
            (9.0, CA(9.0, 11.3), dict(f=6, focus=lambda t: ea)),
            (11.3, [(11.3, (8.3, -.4, 3.3), (8.3, 4.75, 2.6), 46), (14.4, (8.3, .1, 3.3), (8.3, 4.75, 2.65), 49)], dict(f=9)),
            (14.4, CB(14.4, 17.0), dict(f=6, focus=lambda t: eb)),
            (17.0, [(17.0, (7.2, -.3, 3.4), (8.3, 4.75, 2.6), 46), (20, (7.6, 0, 3.4), (8.3, 4.75, 2.65), 49)], dict(f=9)),
            (20.0, [(20.0, (11.6, -1.4, 3.4), (7.2, 3.6, 2.45), 38), (23.2, (13.4, -1.0, 3.3), (9.4, 3.6, 2.45), 40), (26.0, (13.9, -.6, 3.3), (11.6, 4.3, 2.5), 42)], dict(f=10, focus=lambda t: ea)),
            (26.0, [(26.0, (15.2, 4.6, 3.6), (11.9, 4.3, 3.05), 36), (28.0, (14.9, 4.55, 3.55), (11.9, 4.3, 3.1), 39)], dict(f=9, focus=lambda t: ea)),
            (28.0, [(28.0, (12.0, -.3, 3.35), (11.9, 4.35, 2.75), 48), (33, (12.1, .5, 3.35), (11.95, 4.35, 2.8), 52)], dict(f=7, focus=lambda t: ea)),
        ])
    SFX = [(0, 'street', .7), (0, 'cafe', .4), (1.4, 'cup', .6), (8.8, 'cup', .4), (20.2, 'step', .4), (20.8, 'step', .4), (21.4, 'step', .4), (22.0, 'step', .4), (22.6, 'step', .4), (23.2, 'step', .4), (23.8, 'step', .4), (24.4, 'step', .4), (25.0, 'step', .4), (25.6, 'step', .4), (30.0, 'ding', .4)]

# ================================================================= вечер
class E_READY(Scene):
    """Он собирается: галстук, зеркало, волнение."""
    def __init__(s): s.S = her_bathroom(); mirror_fill(); evening(); s.A = Actor('hero'); s.A.wear('suit'); s.c = Cam(); s.ph = se.phone()
    def at(s, t):
        S, A = s.S, s.A; A.reset(); S.motes.at(t); A.mess = .04; A.stand(0, 1.28, 0); A.feet = {'L': V((-.2, 1.28, 0)), 'R': V((.2, 1.28, 0))}
        tie = pulse(t, -.6, 4.6, .6); ph = pulse(t, 5.6, 9, .5)
        for n in 'LR': hand(A, n, A.b(sx_(n) * .08, .34, .76 + .03 * math.sin(t * 6) * sx_(n)), rel(A, -sx_(n), .1, .35), rel(A, -sx_(n), -.2, 0), .65, tie)
        if ph > .02: hand(A, 'R', A.b(.14, .52, .85), rel(A, -.3, .7, .6), rel(A, -.4, -.3, .9), .55, ph)
        breathe = pulse(t, 4.7, 6.0, .5); A.shrug = .06 * breathe; A.spine[0] -= .05 * breathe; A.head[1] = .09 * math.sin(t * 1.3) * tie
        A.look = V((0, .5, 2.4)) if ph > .5 else None
        A.face = faces(t, (0, 'interest'), (1.5, 'shy'), (3.0, 'smile'), (4.8, 'content'), (5.7, 'interest'), (6.5, 'love'), trans=.35)
        say(A, 'e_ready', 'hero', t); A.apply(t); show(s.ph, ph > .4); aim(s.ph, A.palm_at('R', .12) + V((0, 0, .1)), eyes(A))
        front = t >= 4.6; [show(o, not front) for o in (S.mirror, S.sconce)]; e = eyes(A)
        s.cam(t, [
            (0, [(0, (-1.6, -1.6, 4.0), (-.2, 3.0, 3.5), 58), (4.6, (-1.4, -1.2, 3.9), (-.2, 3.0, 3.5), 66)], dict(f=10)),
            (4.6, [(4.6, (.55, 2.93, 3.75), (.0, 1.3, 3.2), 30), (8, (.4, 2.93, 3.7), (.0, 1.3, 3.3), 33)], dict(f=7, focus=lambda t: e)),
        ])
    SFX = [(0, 'room', .5), (.5, 'cloth', .5), (1.3, 'cloth', .4), (5.8, 'beep', .5), (7.2, 'click', .4)]

class E_GO(Scene):
    """Она выходит из дома."""
    def __init__(s):
        s.S = her_room(); evening(); s.A = Actor('girl'); s.c = Cam(); s.ph = se.phone(); show(s.S.phone, False); s.w = Walk([(2.3, 2.0), (3.9, 2.9), (5.1, 4.3)], 5.0, 7.7, step=.82)
    def at(s, t):
        S, A = s.S, s.A; A.reset(); S.motes.at(t); A.mess = .03
        if t < 5.0: A.stand(2.3, 2.0, pi - .2, 0); A.hip.x += .03 * math.sin(t * 2)
        else: s.w.do(A, t)
        ph = pulse(t, -.6, 2.6, .5); heart = pulse(t, 2.5, 4.9, .5)
        if ph > .02: hand(A, 'R', A.b(.16, .5, .8), rel(A, -.3, .7, .6), rel(A, -.4, -.3, .9), .55, ph)
        hand(A, 'L', A.b(-.02, .3, .72), rel(A, 1, 0, .4), rel(A, 0, -1, 0), .2, heart); A.shrug = .05 * pulse(t, 3.6, 4.6, .4)
        if t > 6.6: hand(A, 'R', S.door.handle(-1, .1) if hasattr(S.door, 'handle') else A.b(.3, .6, .7), rel(A, -.2, 1, 0), (0, 0, -1), .6, ease(t, 6.6, 7.2))
        A.look = A.b(.1, .6, .6) if ph > .5 else (V((1.0, -3, 3.4)) if t < 5 else None); A.lookw = .7
        A.face = faces(t, (0, 'interest'), (1.2, 'love'), (2.5, 'shy'), (4.4, 'smile'), (6.0, 'grin'), trans=.35)
        say(A, 'e_go', 'girl', t); A.apply(t); show(s.ph, ph > .4); aim(s.ph, A.palm_at('R', .12) + V((0, 0, .1)), eyes(A))
        S.door.set(-1.4 * ease(t, 7.1, 7.9)); sets.blanket(S, .15, 0, 0, -.95); e = eyes(A)
        s.cam(t, [
            (0, [(0, around(V((2.3, 2.0, 3.45)), -.3, 4.2, .1), (2.3, 2.0, 2.85), 46), (4.9, around(V((2.3, 2.0, 3.45)), -.18, 3.4, .1), (2.3, 2.0, 2.95), 50)], dict(f=7, focus=lambda t: e)),
            (4.9, [(4.9, (1.2, -3.4, 3.8), (3.9, 3.2, 2.3), 36), (8, (1.6, -3.0, 3.6), (4.9, 4.2, 2.4), 40)], dict(f=10)),
        ])
    SFX = [(0, 'room', .5), (.4, 'beep', .5), (5.3, 'step', .4), (5.9, 'step', .4), (6.5, 'step', .4), (7.2, 'handle', .7), (7.5, 'door', .7)]

# ================================================================= ресторан
def guests(s):
    """Гости за боковыми столиками (неподвижные сетки) и официант."""
    tw.FACES_.update(FACES); M = []
    for q, h in (('p3', -pi / 2), ('p6', pi / 2), ('p1', -pi / 2), ('p2', pi / 2), ('p5', -pi / 2), ('p4', pi / 2)):
        A = Actor(q, lite=True); seated(A, 0, 0, h, 1.0 + len(M), z=0, look=V((2 if h < 0 else -2, 0, 3.0)), face='smile' if len(M) % 3 else 'grin', talk_=1. if len(M) % 2 else 0, hands='table'); M.append(tw.bake(A)); vis(A, False)
    for i, (x, y) in enumerate(((-4.2, 3.0), (4.2, 3.1), (-4.4, -.9))): tw.place(M[2 * i], (x - 1.05, y, -.08), 0, 1.); tw.place(M[2 * i + 1], (x + 1.05, y, -.08), 0, 1.)

class E_R1(Scene):
    """Ожидание, встреча, цветы, объятие."""
    def __init__(s):
        S = s.S = se.restaurant(); guests(s); s.A = Actor('hero'); s.A.wear('suit'); s.G = Actor('girl'); s.W = Actor('p7'); s.c = Cam(); s.bq = se.bouquet()
        b = Build(); W_ = wood(0x3f281c, 'z', .6); b.box(.08, 2.1, 4.3, W_, 6.36, -1.0, 0, .02).box(.05, 1.6, 3.7, wood(0x5a3a28, 'z', .5), 6.3, -1.0, .2, .02).ball(.08, metal(0xc99a4a, .3), 6.24, -1.55, 2.0); b.obj('door')
        s.w = Walk([(6.0, -1.0), (2.6, -1.3), (.55, -1.35)], 7.4, 11.3, step=.86, heading_end=pi / 2, ease_out=.6); s.ww = Walk([(-6.2, 1.9), (6.2, 1.9)], 0, 13, step=.9)
    def at(s, t):
        S, A, G, Wt = s.S, s.A, s.G, s.W; A.reset(); G.reset(); Wt.reset(); S.motes.at(t); A.mess = .03; G.mess = .03
        rise = ease(t, 8.6, 9.6); hug = ease(t, 22.4, 23.3); step = ease(t, 9.3, 10.4)
        if t < 8.6: sit_at(A, -1.3, 0, -pi / 2, 1.06); A.spine = [.08, 0, 0]
        else:
            sit_at(A, -1.3, 0, -pi / 2, 1.06); h0, f0 = V(A.hip), {n: V(A.feet[n]) for n in 'LR'}
            A.stand(lerp(-1.3, -.55, step) + .3 * hug, lerp(0, -1.35, step), -pi / 2, 0)
            A.hip = V((lerp(h0.x, A.hip.x, rise), lerp(h0.y, A.hip.y, rise), lerp(h0.z, A.hip.z, rise))); A.hip.z += .05 * math.sin(step * pi * 2)
            if rise < 1 or step < 1:
                for n in 'LR': q = clamp((step - (.1 if n == 'L' else .4)) / .55); A.feet[n] = f0[n].lerp(V((-.55, -1.35 - sx_(n) * .17, 0)), q) + V((0, 0, .15 * math.sin(q * pi)))
            A.spine = [.2 * pulse(t, 8.6, 9.7, .4), 0, 0]
        for n in 'LR':
            if t < 8.8: hand(A, n, A.b(sx_(n) * .2, .55, .5), rel(A, -sx_(n) * .4, .9, -.05), (0, 0, -1), .25, 1 - ease(t, 8.6, 8.9))
        watch = pulse(t, 2.9, 5.6, .5); hand(A, 'L', A.b(-.06, .5, .82), rel(A, 1, .15, .05), (0, 0, -1), .4, watch); A.head[0] -= .22 * watch * (1 - .7 * pulse(t, 4.6, 5.6, .3))
        if t < 7.4: G.stand(6.0, -1.0, pi / 2, 0); gv = False
        else:
            gv = True; vis(G, True)
            if t < 11.3: s.w.do(G, t)
            else: G.stand(.55 - .34 * hug, -1.35, pi / 2, 0)
        # букет
        give = ease(t, 16.3, 17.4); bk_his = t < 17.4
        if 9.8 < t < 17.9:
            bp = A.b(.08, .46, .72).lerp(V((-.02, -1.4, 2.55)), pulse(t, 15.9, 18.2, .7)); hand(A, 'R', bp, rel(A, -.6, .7, .2), rel(A, -.7, -.3, 0), .8, ease(t, 9.8, 10.4) * (1 - ease(t, 17.6, 18.2)))
        if gv and t > 16.7:
            gp = V((.14, -1.42, 2.5)).lerp(G.b(.04, .4, .82), ease(t, 17.4, 18.3)); smell = pulse(t, 18.0, 19.6, .5); gp = gp.lerp(G.b(.04, .34, 1.12), smell)
            k = ease(t, 16.7, 17.4) * (1 - hug); hand(G, 'R', gp + rel(G, .06, 0, -.03), rel(G, -.9, .4, .1), rel(G, -.3, -1, 0), .8, k); G.head[0] -= .14 * smell
        if hug > .01:
            for X, O, side in ((A, G, 1), (G, A, -1)):
                for n in 'LR':
                    tg = O.b(sx_(n) * .12, -.15, .72 if n == 'R' else .45) if O.F else X.b(sx_(n) * .3, .6, .7)
                    hand(X, n, tg, V((side, 0, 0)), V((-side, 0, 0)), .2, hug)
                X.head[1] += .22 * hug; X.head[0] += .05 * hug
        A.look = (G.head_pos() if G.F else None) if t > 9 else (V((6, -1.5, 3.2)) if t > 6.2 else V((3.5, -1, 3.0))); A.lookw = .8 * (1 - watch) * (1 - .5 * hug)
        A.face = faces(t, (0, 'smile'), (2.2, 'interest'), (4.2, 'shy'), (5.8, 'interest'), (8.4, 'awe'), (11.6, 'love'), (13.0, 'awe'), (15.4, 'love'), (18.7, 'grin'), (22.4, 'content'), trans=.35)
        if gv:
            G.look = A.head_pos() if A.F else None; G.lookw = .8 * (1 - .7 * hug)
            G.face = faces(t, (7, 'smile'), (11.2, 'grin'), (13.2, 'shy'), (16.0, 'awe'), (17.6, 'love'), (19.0, 'smile'), (21.0, 'grin'), (22.4, 'content'), trans=.35)
            chat(A, t, .6 * pulse(t, 18.8, 21.4, .3), 1.)
            if 11.4 < t < 12.6: hand(G, 'L', G.b(-.42, .4, 1.05 + .08 * math.sin(t * 9)), rel(G, 0, .2, 1), rel(G, 0, 1, 0), .1, pulse(t, 11.4, 12.6, .3))
            say(G, 'e_r1', 'girl', t)
        say(A, 'e_r1', 'hero', t); A.apply(t)
        G.apply(t)
        if not gv: vis(G, False)
        if t < 9.8: s.bq.location = (-.62, -.4, S.tz + .14); s.bq.rotation_euler = (1.45, 0, .9)
        elif t < 17.2: s.bq.location = A.palm_at('R', .1) + V((0, -.02, .02)); s.bq.rotation_euler = (.15, .1, 0)
        else: s.bq.location = G.palm_at('R', .1) + V((0, -.02, .02)) if hug < .5 else V(G.palm_at('R', .1)); s.bq.rotation_euler = (.15, -.1, 0)
        S.steam.at(t, (0, 0, -3), .5, 0, .4)
        if True:
            s.ww.do(Wt, t); Wt.face = FACES['smile']; hand(Wt, 'R', Wt.b(.45, .4, .85), rel(Wt, -.3, .9, 0), (0, 0, 1), .2); Wt.apply(t); vis(Wt, t < 13)
        e = eyes(A); eg = eyes(G) if gv and G.F else V((.55, -1.35, 3.4)); mid = V((0, -1.35, 3.0))
        s.cam(t, [
            (0, [(0, (2.8, -7.4, 4.9), (-.2, 1.0, 2.6), 32), (2.9, (.6, -5.6, 3.9), (-.6, .2, 2.6), 40)], dict(f=11)),
            (2.9, [(2.9, around(e, .95, 3.6, .3), e + V((.1, 0, -.45)), 48), (7.4, around(e, .85, 3.1, .25), e + V((.1, 0, -.38)), 52)], dict(f=6, focus=lambda t: e)),
            (7.4, [(7.4, (-3.4, -3.2, 3.7), (3.9, -1.05, 2.45), 40), (9.0, (-3.4, -3.2, 3.65), (3.1, -1.15, 2.5), 40), (11.4, (-2.7, -4.6, 3.55), (.6, -1.3, 2.55), 42)], dict(f=9)),
            (11.4, [(11.4, around(eg, -.85, 3.2, .15), eg + V((0, 0, -.28)), 54), (12.9, around(eg, -.8, 3.0, .12), eg + V((0, 0, -.26)), 56)], dict(f=6, focus=lambda t: eg)),
            (12.9, [(12.9, around(e, .85, 3.2, .15), e + V((0, 0, -.28)), 54), (16.0, around(e, .75, 2.9, .12), e + V((0, 0, -.26)), 57)], dict(f=6, focus=lambda t: e)),
            (16.0, [(16.0, (.0, -6.2, 3.3), (0, -1.35, 2.65), 46), (18.7, (.0, -5.6, 3.25), (0, -1.35, 2.7), 48)], dict(f=9)),
            (18.7, [(18.7, around(eg, -.6, 3.3, .2), eg + V((-.1, 0, -.4)), 50), (21.2, around(eg, -.55, 3.1, .18), eg + V((-.1, 0, -.36)), 52)], dict(f=6, focus=lambda t: eg)),
            (21.2, [(21.2, (-.9, -5.6, 3.4), (0, -1.35, 2.8), 48), (25.5, (1.4, -5.0, 3.55), (0, -1.35, 2.95), 52)], dict(f=8)),
        ])
    SFX = [(0, 'restaurant', .7), (1.0, 'cup', .3), (6.8, 'bell', .6), (7.7, 'step', .4), (8.3, 'step', .4), (8.9, 'step', .4), (9.0, 'chair', .5), (9.5, 'step', .4), (10.1, 'step', .4), (10.7, 'step', .4), (17.0, 'cloth', .6), (22.6, 'cloth', .5)]

class E_R2(Scene):
    """Ужин: меню, лимонад, истории, смех, паста."""
    def __init__(s):
        S = s.S = se.restaurant(); guests(s); s.A = Actor('hero'); s.A.wear('suit'); s.G = Actor('girl'); s.W = Actor('p7'); s.c = Cam(); z = S.tz
        s.bq = se.bouquet(); s.menu = [Build().box(.34, .46, .025, paint(0x7a2c3a, .5), 0, 0, -.23, .01).box(.28, .4, .004, paint(0xf6ead2, .9), 0, .016, -.2, .002).obj('menu') for _ in range(2)]
        s.lem = se.glass_of(0, 0, z); s.lem2 = se.glass_of(.55, .3, z, 0xf2a0b4, 'berry')
        s.plates = []
        for x in (-.48, .48):
            b = Build(); se.plate(b, 0, 0, 0, 'pasta', 3 if x < 0 else 9); o = b.obj('pasta', (x, -.22, z)); s.plates.append(o)
        s.wi = Walk([(4.6, 2.6), (1.9, 1.5), (.05, 1.3)], -.8, .9, step=.9, heading_end=pi); s.wo = Walk([(.05, 1.3), (1.9, 1.5), (5.4, 2.8)], 8.8, 11.4, step=.9); s.wi2 = Walk([(5.4, 2.8), (1.9, 1.5), (.05, 1.3)], 27.8, 29.9, step=.9, heading_end=pi)
    def at(s, t):
        S, A, G, Wt = s.S, s.A, s.G, s.W; z = S.tz; A.reset(); G.reset(); Wt.reset(); S.motes.at(t); A.mess = .03; G.mess = .03
        sit_at(A, -1.3, 0, -pi / 2, 1.06); sit_at(G, 1.3, 0, pi / 2, 1.06)
        for X, O, sd in ((A, G, 0.), (G, A, 1.7)):
            X.spine = [.12 + .04 * math.sin(t * .8 + sd), 0, .03 * math.sin(t * .6 + sd)]
            for n in 'LR': hand(X, n, X.b(sx_(n) * .2, .56, .5), rel(X, -sx_(n) * .4, .9, -.05), (0, 0, -1), .25)
            X.look = O.head_pos() if O.F else None; X.lookw = .8
        waiter = t < 11.4 or t > 27.8
        if waiter:
            if t < .9: s.wi.do(Wt, t)
            elif t < 8.8: Wt.stand(.05, 1.3, pi, 0)
            elif t < 11.4: s.wo.do(Wt, t)
            elif t < 29.9: s.wi2.do(Wt, t)
            else: Wt.stand(.05, 1.3, pi, 0)
            Wt.face = faces(t, (0, 'smile'), (3, 'grin'), (7.4, 'surprise'), (8.4, 'smile'), (30, 'grin'))
        # меню
        mk = ease(t, 1.6, 2.6) * (1 - ease(t, 3.8, 4.4))
        if waiter and t < 8.8:
            give = pulse(t, 1.3, 3.0, .6); hand(Wt, 'R', V((.3, .55, z + .7)).lerp(V((.75, .25, z + .45)), give), (.3, -1, 0), (0, 0, 1), .4, 1 - ease(t, 3.1, 3.7))
            pl = pulse(t, 4.3, 6.4, .5); back = pulse(t, 7.5, 8.8, .4); lp_ = V((-.45, .1, z)).lerp(V((-.2, .55, z)), ease(t, 7.6, 8.4)); hand(Wt, 'L', V((-.45, .65, z + .8)).lerp(lp_ + V((0, .12, .28)), max(pl, back)), (-.1, -1, -.2), (.8, 0, .4), .6, ease(t, 3.6, 4.2) * (1 - ease(t, 8.5, 8.9)))
        serve = ease(t, 30.2, 31.2)
        if t > 27.8:
            for n, x in (('L', .48), ('R', -.48)):
                hi = V((x * .9, .7, z + .75)); hand(Wt, n, hi.lerp(V((x, .12, z + .12)), pulse(t, 30.0, 32.0, .8)), (0, -1, 0), (0, 0, 1), .3, 1 - ease(t, 31.4, 32.2))
        if waiter: say(Wt, 'e_r2', 'waiter', t)
        # его жесты
        stop = pulse(t, 7.3, 9.0, .3)
        for n in 'LR': hand(A, n, A.b(sx_(n) * .42, .6, .92 + .04 * math.sin(t * 16)), rel(A, 0, .2, 1), rel(A, 0, 1, 0), .12, stop)
        j = pulse(t, 13.9, 16.6, .4)
        if j > .02: q = (t - 14.2) % 1.2 / 1.2; hand(A, 'R', A.b(.35 - .7 * ease(q, .15, .8), .62, .72 + .28 * math.sin(ease(q, .15, .8) * pi)), rel(A, -.4, .8, -.2), (0, 0, -1), .45, j)
        chat(G, t, pulse(t, 11.6, 13.4, .3) + pulse(t, 18.8, 20.8, .3), .7); chat(A, t, pulse(t, 21.4, 23.0, .3), 2.2)
        shy = pulse(t, 24.0, 27.4, .6); G.head[1] += .14 * shy; G.head[0] -= .1 * shy; hand(G, 'R', G.b(.26, .4, 1.05), rel(G, -.3, .1, 1), rel(G, -1, 0, 0), .5, shy)
        hands_ = pulse(t, 27.2, 29.6, .6)
        hand(A, 'R', V((-.14, -.18, z + .09)), (1, .1, -.05), (0, 0, -1), .2, hands_); hand(G, 'L', V((.14, -.18, z + .06)), (-1, .1, -.05), (0, 0, -1), .2, hands_)
        eat = ease(t, 33.2, 34.0)
        A.face = faces(t, (0, 'smile'), (4.4, 'interest'), (7.2, 'panic'), (8.8, 'grin'), (11.6, 'smile'), (13.8, 'cool'), (16.4, 'grin'), (18.8, 'interest'), (21.4, 'shy'), (24.2, 'awe'), (27.0, 'love'), (30.2, 'grin'), trans=.35)
        G.face = faces(t, (0, 'smile'), (4.4, 'smile'), (7.4, 'gasp'), (8.8, 'grin'), (11.6, 'interest'), (13.8, 'smile'), (16.6, 'grin'), (18.8, 'smile'), (22.6, 'shy'), (24.0, 'love'), (27.4, 'awe'), (29.0, 'love'), (30.6, 'grin'), trans=.35)
        nod(G, t, 15.0, 20.0, 22.0)
        say(A, 'e_r2', 'hero', t); say(G, 'e_r2', 'girl', t); A.apply(t); G.apply(t)
        if not waiter: Wt.stand(5.4, 2.8, pi, 0)
        Wt.apply(t); vis(Wt, waiter)
        # предметы
        for i, (o, X) in enumerate(zip(s.menu, (A, G))):
            lie_ = (V((-.45 if i == 0 else .45, -.25, z + .02)), (-pi / 2, 0, 0))
            if 2.6 < t < 27.0: o.location = lie_[0]; o.rotation_euler = lie_[1]; show(o, t < 9.5)
            elif t <= 2.6 and i == 0 and waiter: o.location = Wt.palm_at('R', .1) + V((0, -.1, .05)); o.rotation_euler = (-.5, 0, 0); show(o, True)
            else: show(o, False)
        if t < 4.0: s.lem.location = (0, 0, -5)
        elif t < 6.2: s.lem.location = Wt.palm_at('L', .1) + V((0, -.08, -.2))
        elif t < 7.6: s.lem.location = (-.45, .1, z)
        else: s.lem.location = V((-.45, .1, z)).lerp(V((-.1, .55, z)), ease(t, 7.6, 8.4))
        s.lem2.location = (.5, .32, z)
        for i, o in enumerate(s.plates):
            x = -.48 if i == 0 else .48
            if t < 30.0 and t > 27.8 and waiter: o.location = Wt.palm_at('R' if i == 0 else 'L', .12) + V((0, -.05, .06))
            elif t >= 30.0: o.location = (Wt.palm_at('R' if i == 0 else 'L', .12) + V((0, -.05, .06))).lerp(V((x, -.22, z)), serve)
            else: o.location = (x, -.22, -5)
        s.bq.location = (1.45, -1.0, .9); s.bq.rotation_euler = (.3, -.4, 0); S.steam.at(t, V((-.48, -.22, z + .15)), .55, .7 * ease(t, 31, 32), .35)
        ea, eg, ew = eyes(A), eyes(G), eyes(Wt)
        TWO = lambda a, b: [(a, (.0, -6.2, 3.7), (0, .1, 2.5), 34), (b, (.0, -5.6, 3.55), (0, .1, 2.55), 36)]
        CA = lambda a, b: [(a, around(ea, .95, 3.4, .25), ea + V((.05, 0, -.36)), 52), (b, around(ea, .82, 3.0, .2), ea + V((.05, 0, -.3)), 55)]
        CG = lambda a, b: [(a, around(eg, -.95, 3.4, .25), eg + V((-.05, 0, -.36)), 52), (b, around(eg, -.82, 3.0, .2), eg + V((-.05, 0, -.3)), 55)]
        WW = lambda a, b: [(a, (.5, -5.4, 4.1), (0, .7, 2.9), 42), (b, (.3, -4.9, 3.95), (0, .7, 2.9), 44)]
        s.cam(t, [
            (0, WW(0, 4.2), dict(f=10)),
            (4.2, [(4.2, (1.6, -4.2, 3.8), (-.3, .4, 2.6), 46), (7.3, (1.2, -3.9, 3.7), (-.3, .4, 2.6), 49)], dict(f=8)),
            (7.3, CA(7.3, 9.0), dict(f=6, focus=lambda t: ea)),
            (9.0, TWO(9.0, 11.5), dict(f=10)),
            (11.5, CG(11.5, 13.7), dict(f=6, focus=lambda t: eg)),
            (13.7, CA(13.7, 16.8), dict(f=6, focus=lambda t: ea)),
            (16.8, CG(16.8, 18.7), dict(f=6, focus=lambda t: eg)),
            (18.7, TWO(18.7, 21.3), dict(f=10)),
            (21.3, CA(21.3, 23.9), dict(f=6, focus=lambda t: ea)),
            (23.9, CG(23.9, 26.9), dict(f=5, focus=lambda t: eg)),
            (26.9, CA(26.9, 29.3), dict(f=5, focus=lambda t: ea)),
            (29.3, [(29.3, (.3, -4.6, 4.2), (0, .5, 2.6), 42), (30.9, (.2, -4.4, 4.1), (0, .4, 2.4), 44)], dict(f=9)),
            (30.9, [(30.9, (-.2, -2.3, 3.5), (-.42, -.22, z + .05), 52), (32.5, (-.1, -2.1, 3.35), (-.42, -.22, z + .05), 58)], dict(f=4)),
            (32.5, TWO(32.5, 35), dict(f=10)),
        ])
    SFX = [(0, 'restaurant', .7), (.4, 'step', .3), (2.6, 'cloth', .3), (6.2, 'cup', .7), (8.0, 'cup', .5), (16.0, 'pop', .3), (31.1, 'cup', .7), (31.3, 'ding', .5), (33.4, 'cup', .4)]

class E_END(Scene):
    """Камера отъезжает от столика через окно — над вечерним городом."""
    def __init__(s):
        S = s.S = se.restaurant(); guests(s); s.A = Actor('hero'); s.A.wear('suit'); s.G = Actor('girl'); s.c = Cam(); z = S.tz
        for x, k in ((-.48, 3), (.48, 9)): b = Build(); se.plate(b, x, -.22, z, 'pasta', k); b.obj('pasta')
        se.glass_of(-.1, .55, z); se.glass_of(.55, .3, z, 0xf2a0b4, 'berry')
        r = random.Random(5); G_ = glow(0xfff1d0, 5.)
        for _ in range(160): o = Build().add(g_ball(1, 6), G_, Matrix.Scale(r.uniform(.03, .07), 4)).obj('star', (r.uniform(-40, 40), r.uniform(34, 48), r.uniform(9, 34))); o.visible_shadow = o.visible_diffuse = False
        text('«Лаванда»', .9, metal(0xf0c868, .3), (0, 5.45, 6.5), (90, 0, 180), .05, font=SERIF)
        for x in (-4.6, 4.6): point(0xffc67c, 160, (x, 7.0, 4.6), .25)
        b = Build(); b.box(14, .2, 7.8, plaster(0x6e4a56), 0, -8.6, 0); b.box(14, .26, 1.25, wood(0x4e3228, 'z', .5), 0, -8.55, 0); b.obj('front_wall'); frame(-3., -8.45, 3.6, 1.6, 1.2, (0xf0dcc0, [(0, .5, .34, 0xd98f8f)])); frame(2.6, -8.45, 3.8, 1.2, 1.5, (0xbfd4de, [(-.2, .3, .4, 0x9fb27a)])); point(0xffc67c, 120, (0, -7.4, 4.6), .2)
    def at(s, t):
        S, A, G = s.S, s.A, s.G; z = S.tz; A.reset(); G.reset(); S.motes.at(t); A.mess = .03; G.mess = .03; sit_at(A, -1.3, 0, -pi / 2, 1.06); sit_at(G, 1.3, 0, pi / 2, 1.06)
        for X, O, sd in ((A, G, 0.), (G, A, 1.7)):
            X.spine = [.12 + .05 * math.sin(t * .9 + sd), 0, .03 * math.sin(t * .6 + sd)]
            for n in 'LR': hand(X, n, X.b(sx_(n) * .2, .56, .5), rel(X, -sx_(n) * .4, .9, -.05), (0, 0, -1), .25)
            X.look = O.head_pos() if O.F else None; X.lookw = .8
        chat(A, t, pulse(t, .1, 1.9, .3) + pulse(t, 7.0, 9.5, .4), .2); chat(G, t, pulse(t, 4.4, 6.8, .4) + pulse(t, 9.4, 11.5, .4), 1.9)
        A.face = faces(t, (0, 'grin'), (4.0, 'smile'), (8.0, 'love')); G.face = faces(t, (0, 'grin'), (4.4, 'smile'), (8.4, 'love'))
        say(A, 'e_end', 'hero', t); say(G, 'e_end', 'girl', t); A.apply(t); G.apply(t); S.steam.at(t, V((-.48, -.22, z + .15)), .55, .5, .35)
        sets.drive(S.cars[0], -14 + t * 2.6, 10.2, 1, t, True); sets.drive(S.cars[1], 15 - t * 2.2, 11.8, -1, t, True)
        k = ease(t, 2.2, 10.4)
        P = kf(t, (0, (0, -5.6, 3.5)), (2.4, (.2, -5.2, 3.6)), (4.4, (1.2, -2.6, 4.9)), (6.2, (.5, 2.4, 4.75)), (7.3, (.0, 5.1, 4.5)), (8.6, (.3, 7.8, 5.9)), (11.0, (1.6, 12.6, 8.6)))
        Tg = kf(t, (0, (0, .1, 2.55)), (4.4, (0, .1, 2.5)), (6.2, (0, -.2, 2.3)), (11.0, (0, .6, 3.0)))
        s.c.shot = 0; s.c.set(P, Tg, kf(t, (0, 36), (4.4, 32), (11, 28)), lerp(8, 30, k), t=t, hand=.01)
    SFX = [(0, 'restaurant', .6), (6.6, 'whoosh', .5), (7.6, 'street', .5)]
