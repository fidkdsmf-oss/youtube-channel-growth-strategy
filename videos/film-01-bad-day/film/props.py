"""Реквизит: ткани, окна, двери с петлями и ручкой, часы, посуда, растения, дома."""
from .core import *
from .core import _m

class Sheet:
    """Гибкая поверхность (одеяло, шторы, вода): fn(u, v) → (x, y, z), u, v ∈ [0, 1]."""
    def __init__(s, nu, nv, mat, thick=.03, sub=0, name='sheet'):
        s.nu, s.nv = nu, nv; me = bpy.data.meshes.new(name); s.U, s.W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')
        me.from_pydata([(0, 0, 0)] * (nu * nv), [], [[i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1] for i in range(nu - 1) for j in range(nv - 1)]); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        s.o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o); s.key = None
        if thick: m = s.o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = 0
    def set(s, fn, key=None):
        if key is not None and key == s.key: return s
        s.key = key; P = np.stack(np.broadcast_arrays(*fn(s.U, s.W)), -1).astype(np.float32); s.o.data.vertices.foreach_set('co', P.ravel()); s.o.data.update(); return s

def curtain(x, y, z0, z1, w, c, side=1, axis='x', gather=.5):
    """Штора с мягкими складками, собранная подхватом."""
    s = Sheet(40, 24, cloth(c, .12), .025, name='curtain')
    def f(u, v, sway=0.):
        g = 1 - gather * np.exp(-((v - .42) / .22) ** 2); X = (u if side > 0 else 1 - u) * w * g; X = X if side > 0 else X - w * g
        Y = np.sin(u * 26 + v * 2) * .07 * (1 - .4 * v) + sway * (1 - v) * np.sin(v * 5 + u * 3) * .3; Z = z0 + (z1 - z0) * v
        return (x + X, y + Y, Z) if axis == 'x' else (y + Y, x + X, Z)
    s.fn = f; s.set(lambda u, v: f(u, v)); return s

def window(b, x0, x1, z0, z1, y, c=0xf4ead6, nx=2, nz=3, d=.22):
    w, h = x1 - x0, z1 - z0; cx = (x0 + x1) / 2; W = wood(c, 'z', .6); t = .12
    for x in (x0, x1): b.box(t, d, h + t, W, x, y, z0 - t / 2, .03)
    for z in (z0, z1): b.box(w + t, d, t, W, cx, y, z - t / 2, .03)
    for i in range(1, nx): b.box(.05, .09, h, W, x0 + w * i / nx, y, z0, .02)
    for i in range(1, nz): b.box(w, .09, .05, W, cx, y, z0 + h * i / nz - .025, .02)
    b.box(w + .5, .45, .09, W, cx, y - .16, z0 - .15, .03)

class Door:
    """Дверь: коробка, филёнки, петли, поворотная ручка с язычком защёлки, замочная скважина."""
    def __init__(s, x, y, w=1.6, h=4.7, c=0x7fa0a8, glassy=False, hinge=1, trim=0xf1e4c8, sgn=1):
        s.w, s.hinge = w, hinge; b = Build(); W = wood(trim, 'z', .6)
        for q in (-1, 1): b.box(.2, .34, h + .06, W, x + q * (w / 2 + .1), y, 0, .04)
        b.box(w + .42, .37, .2, W, x, y, h + .04, .04); b.box(w, .34, .04, wood(0x8a6038), x, y, 0, .01); b.obj('frame')
        s.o = empty('door', (x + hinge * w / 2, y, .05)); b = Build(); D = wood(c, 'z', .5); m = T(-hinge * w / 2, 0, 0); hh = h - .04
        if glassy:
            for q in (-1, 1): b.box(.2, .1, hh, D, q * (w / 2 - .1), 0, 0, .025, m=m)
            for z, k in ((0, 1.1), (hh - .22, .22)): b.box(w - .3, .1, k, D, 0, 0, z, .025, m=m)
            b.box(w - .7, .13, .6, wood(c, 'x', .5), 0, 0, .25, .04, m=m); b.box(w - .38, .025, hh - 1.3, glass(), 0, 0, 1.08, .005, m=m); b.box(.045, .06, hh - 1.3, D, 0, 0, 1.08, .01, m=m); b.box(w - .38, .06, .045, D, 0, 0, 2.7, .01, m=m)
        else:
            b.box(w, .1, hh, D, 0, 0, 0, .025, m=m)
            for q in (-1, 1):
                for z, k in ((.3, 1.4), (2.55, 1.7)): b.box(w / 2 - .22, .15, k, D, q * w / 4, 0, z, .05, m=m); 
        br = metal(0xc99a4a, .3)
        for z in (.5, 2.4, 4.1): b.cyl(.045, .24, br, hinge * .0, -sgn * .07, z)
        hx = -hinge * (w - .15); b.box(.12, .13, .42, br, hx, 0, 1.92, .03); b.cyl(.018, .14, paint(0x1a1210), 0, 0, -.07, m=T(hx, 0, 2.0) @ R('X', 90)); b.obj('leaf', parent=s.o)
        s.lever = empty('lever', (hx, 0, 2.2), s.o); b = Build()
        for q in (-1, 1): b.cyl(.03, .16, br, 0, 0, 0, m=R('X', 90 * q)); b.add(capsule([(0, -q * .15, 0), (hinge * .12, -q * .17, .0), (hinge * .3, -q * .155, .01)], .034), br)
        b.obj('leverm', parent=s.lever); s.latch = Build().box(.1, .05, .07, br, 0, 0, 0, .01).obj('latch', (-hinge * (w + .0), 0, 2.16), parent=s.o); s.lx = -hinge * w
    def set(s, ang=0., press=0.):
        """ang > 0 — открыта к зрителю (−Y); press — нажатие ручки."""
        s.o.rotation_euler.z = s.hinge * ang; s.lever.rotation_euler.y = s.hinge * press * .7; s.latch.location.x = s.lx * (1 - .03 * press) + s.hinge * .0
    def handle(s, side=1, k=.2):
        bpy.context.view_layer.update(); return s.lever.matrix_world @ V((s.hinge * k, -side * .16, 0))

def cup(c=0xf6f0e2, band=0x7fa8b8, r=.15, liquid=True, name='cup'):
    b = Build(); m = enamel(c); b.add(g_lathe([(0, .01), (r * .5, 0), (r * .62, .02), (r * .95, .12), (r, .24), (r * .94, .245), (r * .88, .13), (r * .5, .04), (0, .035)], 32), m); b.add(g_tube([(r * .9, 0, .19), (r * 1.4, 0, .2), (r * 1.5, 0, .13), (r * 1.2, 0, .07), (r * .82, 0, .07)], .022, 10), m); b.add(g_torus(r * .985, .008, 32, 6), enamel(band), T(0, 0, .2))
    o = b.obj(name)
    q = Build().cyl(r * .9, .012, paint(0x5a3018, .1, .3, 9., coat=1.), 0, 0, 0).ball(r * .4, paint(0xe8cfa4, .4), 0, 0, .006, sc=(1, 1, .1)).obj('coffee', (0, 0, .19), parent=o); return o, q
def saucer(): return Build().add(g_lathe([(0, 0), (.12, 0), (.24, .035), (.245, .045), (.12, .018), (0, .015)], 36), enamel(0xf6f0e2)).add(g_ball(1, 12), metal(), T(.17, .02, .045) @ S(.045, .028, .01)).tube([(.13, .02, .045), (.02, .1, .05), (-.08, .17, .06)], .008, metal(), n=6).obj('saucer')

def plant(x, y, z=0., s=1., seed=1, pot=0xc77b55, kind='leaf'):
    r = random.Random(seed); b = Build(); b.add(g_lathe([(0, 0), (.2, 0), (.28, .36), (.31, .36), (.31, .43), (.27, .43), (.25, .38), (0, .38)], 28), paint(pot, .8, .2, 4.)); g = [paint(q, .6, .2, 5.) for q in (0x6f9a5a, 0x86ad66, 0x5b864f)]
    for i in range(18 if kind == 'leaf' else 12):
        a = r.random() * 6.28; q = r.uniform(.25, .6); h = r.uniform(.35, .95); p = [(0, 0, .38), (math.cos(a) * q * .4, math.sin(a) * q * .4, .38 + h * .7), (math.cos(a) * q, math.sin(a) * q, .38 + h * .75)]
        b.tube(p, .012, g[2], n=5); b.add(g_ball(1, 12), r.choice(g), T(*p[2]) @ R('Z', math.degrees(a)) @ R('Y', r.uniform(10, 60)) @ T(.1, 0, 0) @ S(.18, .09, .015))
        if kind == 'flower': b.ball(.065, [0xf2b8b5, 0xf6e3b0, 0xe58f8f][i % 3], p[2][0], p[2][1], p[2][2] + .03, sc=(1, 1, .7))
    o = b.obj('plant', (x, y, z)); o.scale = (s, s, s); return o
def books(b, x, y, z, n, seed=1, m=None):
    r = random.Random(seed)
    for i in range(n): w, h = r.uniform(.07, .13), r.uniform(.42, .62); b.box(w, .36, h, paint(r.choice([0xb5654a, 0x7f9f8a, 0xd9b26a, 0x7a94ac, 0xd9a0a0, 0x8a6a4c]), .7, .15, 5.), x + w / 2, y, z, .012, m=m); x += w + .008
    return x
def frame(x, y, z, w, h, art, wall='back'):
    b = Build(); W = wood(0x9a6b3c, 'x'); b.box(w + .16, .07, h + .16, W, 0, 0, -.08, .025); b.box(w, .08, h, paint(art[0], .8, .3, 2.5), 0, -.006, 0, .005)
    for (q, qz, qr, c) in art[1]: b.ball(qr, paint(c, .8, .2, 4.), q, -.045, qz, sc=(1, .04, .8))
    o = b.obj('picture', (x, y, z)); o.rotation_euler.z = {'back': 0, 'left': pi / 2, 'right': -pi / 2}[wall]; return o

class AlarmClock:
    """Будильник: корпус, циферблат, стрелки, звонки, молоточек, кнопки, ножки; разбивается на детали."""
    def __init__(s):
        s.root = empty('clock'); s.parts = {}; red, br, dk = enamel(0xd98a6f), metal(0xd8b060, .25), paint(0x3a2a22, .5)
        up = R('X', 90)                                      # ось корпуса — к зрителю (−Y)
        def P(n, b, loc=(0, 0, 0), rest=.05, rot=(0, 0, 0)): o = b.obj('clk_' + n, loc, parent=s.root); s.parts[n] = (o, V(loc), rest, rot); return o
        P('body', Build().cyl(.27, .2, red, 0, 0, -.1, m=up, b=.05, n=40), (0, 0, .36), .1, (90, 0, 20))
        d = Build().cyl(.235, .02, paint(0xfbf3df, .6), 0, 0, 0, m=up, n=40)
        for i in range(12): a = i * pi / 6; d.box(.014, .008, .045 if i % 3 == 0 else .025, dk, 0, -.022, .185, .002, m=R('Y', math.degrees(a)))
        P('dial', d, (0, -.1, .36), .02, (-90, 0, 40)); text('12', .075, dk, (0, -.024, .15), parent=s.parts['dial'][0], depth=.002); text('6', .075, dk, (0, -.024, -.155), parent=s.parts['dial'][0], depth=.002); text('3', .075, dk, (.155, -.024, 0), parent=s.parts['dial'][0], depth=.002); text('9', .075, dk, (-.155, -.024, 0), parent=s.parts['dial'][0], depth=.002)
        P('hour', Build().box(.026, .01, .12, dk, 0, 0, -.12, .004), (0, -.132, .36), .02, (90, 0, 0)); P('min', Build().box(.018, .01, .175, dk, 0, 0, 0, .004), (0, -.142, .36), .02, (90, 0, 70)); P('ring', Build().add(g_torus(.245, .026, 40, 10), br, up), (0, -.11, .36), .03, (90, 0, 0))
        for n, q in (('bellL', -1), ('bellR', 1)): P(n, Build().add(g_lathe([(.13, 0), (.12, .06), (.07, .11), (0, .125), (0, .115), (.06, .1), (.11, .055), (.12, 0)], 28), br).cyl(.02, .05, dk, 0, 0, .12), (q * .17, 0, .64), .03, (0, 0, 0)); s.parts[n][0].rotation_euler.y = q * .5
        P('hammer', Build().cyl(.012, .14, dk).ball(.035, dk, 0, 0, .15), (0, 0, .62), .03, (90, 0, 30))
        for n, q in (('legL', -1), ('legR', 1)): P(n, Build().tube([(0, 0, .14), (q * .08, -.0, 0)], .025, br), (q * .13, 0, .0), .03, (90, 0, 0))
        P('btn1', Build().cyl(.03, .05, 0x7fa8b8, m=R('X', -90)), (-.08, .1, .4), .03); P('btn2', Build().cyl(.03, .05, 0xe8c56a, m=R('X', -90)), (.08, .1, .4), .03)
        s.inner = []
        for i in range(7):
            b = Build(); r = .05 + i % 3 * .022; b.add(g_torus(r, .012, 24, 6), br); [b.box(.018, .018, .02, br, r + .014, 0, -.01, .003, m=R('Z', k * 40)) for k in range(9)]; b.cyl(r * .3, .02, br, 0, 0, -.01); s.inner.append(b.obj('gear', parent=s.root))
        s.spring = Build().tube([(math.cos(a) * .045, math.sin(a) * .045, a * .011) for a in np.linspace(0, 40, 120)], .008, metal(), n=5).obj('spring', parent=s.root)
        r = random.Random(4); s.falls = {}
        for n, (o, l, h, rot) in s.parts.items(): s.falls[n] = Fall((l.x * .6, l.y, .25), (r.uniform(-.8, .7), r.uniform(-.8, .4), r.uniform(1.5, 3.6)), (r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(-6, 6)), h, rot)
        for i, g in enumerate(s.inner + [s.spring]): s.falls[g.name] = Fall((r.uniform(-.1, .1), 0, .3), (r.uniform(-1., .9), r.uniform(-1.2, .3), r.uniform(2, 5)), (r.uniform(-9, 9), r.uniform(-9, 9), 5), .02, (0, 0, r.uniform(0, 90)) if g is not s.spring else (90, 0, 30))
    def set(s, loc, rot=(0, 0, 0), ring=0., t=0., broken=None):
        if broken is None:
            s.root.location = V(loc) + V((math.sin(t * 90) * .012, 0, abs(math.sin(t * 60)) * .018)) * ring; s.root.rotation_euler = (rot[0], rot[1] + math.sin(t * 75) * .07 * ring, rot[2])
            for n, (o, l, h, r_) in s.parts.items(): o.rotation_mode = 'XYZ'; o.location = l; o.rotation_euler = (0, 0, 0)
            s.parts['hammer'][0].rotation_euler.y = math.sin(t * 70) * .75 * ring
            for q, n in ((-1, 'bellL'), (1, 'bellR')): s.parts[n][0].rotation_euler.y = q * .5 + math.sin(t * 95 + q) * .06 * ring
            for g in s.inner + [s.spring]: show(g, False)
        else:
            s.root.location = loc; s.root.rotation_euler = (0, 0, 0)
            for n, (o, *_) in s.parts.items(): s.falls[n].put(o, broken)
            for g in s.inner + [s.spring]: show(g, True); s.falls[g.name].put(g, broken)

def house(x, y, w, h, c, seed, face=0., roof=0xb8694c, shop=None, d=4., lod=0):
    """Сказочный домик: штукатурка, фахверк, ставни, цветы, черепица рядами, труба. face — поворот фасада (0 → −Y)."""
    r = random.Random(seed); r2 = random.Random(seed + 100); b = Build(); W = plaster(c); B = wood(0x7a5232, 'z', .7); BX = wood(0x7a5232, 'x', .7); st = stone(0xb3a694)
    f2 = 3.1
    if shop: b.box(w, d - 2.05, h, W, 0, d / 2 + 1.03, 0, .08); b.box(w, 2.2, h - 3.15, W, 0, 1.1, 3.15, .06)        # первый этаж пустой: там настоящий интерьер
    else: b.box(w, d, h, W, 0, d / 2, 0, .08); b.box(w + .16, d + .1, .6, st, 0, d / 2, 0, .1)
    b.box(w + .5, d + .3, h - f2, W, 0, d / 2 - .1, f2, .07); yf = -.27
    for z in (f2, h - .22): b.box(w + .56, .16, .24, BX, 0, yf, z - .02, .04)
    n = max(2, round(w / 1.9)); xs = [-(w + .3) / 2 + (w + .3) * i / n for i in range(n + 1)]
    for q in xs: b.box(.2, .14, h - f2, B, clamp(q, -(w + .28) / 2 + .06, (w + .28) / 2 - .06), yf, f2, .04)
    sh = paint(r.choice([0x7f9f8a, 0x7a94ac, 0xb87f6a, 0x8f86a8]), .75, .15, 4.); wins = []
    for z in np.arange(f2 + .75, h - 1.7, 2.3):
        for i in range(n): wins.append(((xs[i] + xs[i + 1]) / 2, z, yf, .85, 1.25))
    if not shop: wins += [(q, 1.1, -.02, .85, 1.3) for q in ([-w / 2 + 1.] if w < 5 else [-w / 2 + 1., w / 2 - 1.])]
    for q, z, yy, ww, hh in wins:
        lit = r.random() < .25; b.box(ww, .06, hh, glow(0xffd68a, .9) if lit else paint(0x8fb0c4, .12, .3, 1.5, coat=1.), q, yy - .0, z, .01); fr = paint(0xf6ecd8, .7)
        for k in (-1, 1): b.box(.07, .12, hh + .1, fr, q + k * ww / 2, yy - .03, z - .05, .02); b.box(.36, .07, hh, sh, q + k * (ww / 2 + .24), yy - .04, z, .02); [b.box(.28, .1, .05, sh, q + k * (ww / 2 + .24), yy - .05, z + .14 + j * .2, .015) for j in range(6)]
        for k in (0, 1): b.box(ww + .1, .12, .07, fr, q, yy - .03, z - .04 + k * hh, .02)
        b.box(.04, .09, hh, fr, q, yy - .02, z, .01); b.box(ww, .09, .04, fr, q, yy - .02, z + hh * .6, .01)
        cu = glow(0xf3d9a8, .55) if lit else paint(r2.choice([0xf4ead6, 0xead9d2, 0xdfe6e2]), .9, .08); [b.add(g_cyl(.036, hh * .93, None, .01, 8), cu, T(q + k * (ww / 2 - .07 - j * .058), yy - .034, z + .03)) for k in (-1, 1) for j in range(3)]
        if r.random() < .75 and not shop:
            b.box(ww + .2, .26, .2, wood(0x8a5f3a, 'x'), q, yy - .2, z - .3, .03)
            for j in range(9): b.ball(r.uniform(.06, .1), paint([0xe58f8f, 0xf4d58a, 0x7fa06a, 0xf2c4c4, 0x6f925c][j % 5], .8, .1, 6.), q + (j - 4) * .115, yy - .22 - r.random() * .08, z - .06 + r.random() * .1)
    if not shop:
        dx = 0 if w < 5 else r.choice([-.6, .6]); dc = r.choice([0x8a5a3c, 0x6f8f80, 0xa8604a]); b.box(1.25, .14, 2.75, wood(0xe9dcc0, 'z'), dx, -.02, .1, .05); b.box(1.02, .16, 2.55, wood(dc, 'z'), dx, -.05, .1, .04); b.ball(.05, metal(0xc99a4a, .3), dx + .38, -.17, 1.3); b.box(1.5, .7, .16, st, dx, -.3, 0, .05)
    else: shop(b)
    # двускатная крыша конёк вдоль X, черепица рядами
    ov, rh = .45, min(w, d + 1.2) * .52 + r.random() * .4; L = d / 2 + .15 + ov; tl = [paint(q, .8, .22, 3.) for q in (roof, int(roof) - 0x100c08, min(0xffffff, int(roof) + 0x120e0a))]; rows = 9; sl = math.hypot(L, rh)
    P = np.array([(-w / 2 - .25, -.25, h), (w / 2 + .25, -.25, h), (w / 2 + .25, d + .1, h), (-w / 2 - .25, d + .1, h), (-w / 2 - .25, d / 2, h + rh * .93), (w / 2 + .25, d / 2, h + rh * .93)], float)
    for poly in ([0, 3, 4], [1, 5, 2], [0, 1, 5, 4], [3, 4, 5, 2]): q = P[poly]; nn = np.cross(q[1] - q[0], q[2] - q[0]); nn /= np.linalg.norm(nn); nn = nn * (1 if nn[1] * (q[:, 1].mean() - d / 2) + nn[0] * q[:, 0].mean() >= 0 else -1); fl = np.dot(np.cross(q[1] - q[0], q[2] - q[0]), nn) < 0; b.add((q, np.tile(nn, (len(q), 1)), [list(range(len(q)))[::-1] if fl else list(range(len(q)))]), W)
    tw = .42; nt = int((w + 2 * ov) / tw); tw = (w + 2 * ov) / nt; g = g_box(tw * .97, sl / rows * 1.45, .09, .04, 1)
    for sd in (-1, 1):
        an = math.degrees(math.atan2(rh, L))
        for k in range(rows):
            q = (k + .5) / rows; cy, cz = d / 2 + sd * L * (1 - q), h - .12 + rh * q + math.sin(q * pi) * -.1
            for j in range(nt): b.add(g, r.choice(tl), T(-w / 2 - ov + (j + .5) * tw + (tw / 2 if k % 2 else 0) * .0, cy, cz + r.uniform(-.012, .012)) @ R('X', -sd * an + r.uniform(-1.5, 1.5) + sd * 3))
    for j in range(int((w + .9) / .5)): b.add(g_ball(1, 14), tl[1], T(-w / 2 - .3 + j * .5, d / 2, h + rh - .06) @ S(.32, .16, .14))
    cx = r.uniform(-w / 4, w / 4); b.box(.7, .7, 1.9, stone(0xb5785e), cx, d / 2 + .8, h + rh * .45, .06); b.box(.86, .86, .16, st, cx, d / 2 + .8, h + rh * .45 + 1.85, .05)
    o = b.obj('house', (x, y, 0)); o.rotation_euler.z = face; o['chim'] = (cx, d / 2 + .8, h + rh * .45 + 2.); return o

def tree(x, y, z=0., s=1., seed=1, cols=(0x7fa05c, 0x93b169, 0x6c8f52), up=0.):
    r = random.Random(seed); b = Build(); bark = wood(0x8a6444, 'z', .9); b.tube([(0, 0, 0), (.06, .02, .9 + up * .4), (-.03, 0, 1.8 + up * .8), (.05, 0, 2.8 + up)], .17, bark); c = [paint(q, .85, .25, 2.) for q in cols]
    for i in range(5): a = i * 1.26; b.tube([(0, 0, up + 1.7 + i * .1), (math.cos(a) * .5, math.sin(a) * .5, up + 2.3 + i * .1), (math.cos(a) * .9, math.sin(a) * .9, up + 2.7)], .06, bark, n=6)
    for i in range(300):
        a, e = r.random() * 6.28, math.asin(r.uniform(-.75, 1)); k = r.uniform(.8, 1.06); p = V((math.cos(a) * math.cos(e) * 1.45 * k, math.sin(a) * math.cos(e) * 1.45 * k, up + 3.3 + math.sin(e) * 1.35 * k)); b.add(g_ball(1, 8), r.choice(c), T(*p) @ R('Z', math.degrees(a)) @ R('Y', 90 - math.degrees(e) + r.uniform(-30, 30)) @ S(.2, .15, .05))
    for q in ((0, 0, 3.3, 1.25), (.5, .2, 3.0, .85), (-.5, -.1, 3.1, .9)): b.ball(q[3], c[2], q[0], q[1], q[2] + up, sc=(1, 1, .95), n=18)
    o = b.obj('tree', (x, y, z)); o.scale = (s, s, s); return o
