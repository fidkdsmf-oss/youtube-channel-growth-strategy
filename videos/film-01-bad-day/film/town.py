"""Город: библиотека переиспользуемых зданий, витрин, деревьев, дороги, мебели улицы, велосипеда и неба.
Каждая модель строится один раз (lib) и расставляется копиями (inst), поэтому улица одинакова во всех сценах."""
from .core import *
from .core import _m
from .props import *

_lib = {}
def lib(key, fn=None):
    """Сетка из библиотеки: строится при первом обращении."""
    if key not in _lib: _lib[key] = fn().mesh(key if isinstance(key, str) else str(key[0]))
    return _lib[key]
def inst(me, loc, rz=0., sc=1., name='inst'):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler.z = rz; o.scale = (sc,) * 3 if not isinstance(sc, tuple) else sc; return o

# ------------------------------------------------------------- материалы
def lit(c, k=.5, var=.12):
    """Краска, освещённая изнутри тёплым светом (интерьеры витрин)."""
    key = ('lit', c, k)
    if key not in _lib:
        m, nt, b = bpy.data.materials.new('lit'), None, None; m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; q = np.array(rgb(c)); b.inputs['Base Color'].default_value = (*q, 1); b.inputs['Roughness'].default_value = .7
        b.inputs['Emission Color'].default_value = (*(q * np.array([1., .8, .52])), 1); b.inputs['Emission Strength'].default_value = k; m.cycles.emission_sampling = 'NONE'; _lib[key] = m
    return _lib[key]
def leafmat(c):
    """Лист: рассеянный свет + просвечивание на солнце."""
    key = ('leaf', c)
    if key not in _lib:
        m = bpy.data.materials.new('leaf'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; q = np.array(rgb(c)); b.inputs['Base Color'].default_value = (*q, 1); b.inputs['Roughness'].default_value = .55
        tr = N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*np.minimum(1, q * np.array([1.9, 1.55, .7])), 1); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .38; L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); _lib[key] = m
    return _lib[key]
def pane(warm=False):
    """Оконное стекло: тёмная глубина или тёплый свет, поверх — отражение неба."""
    key = ('pane', warm)
    if key not in _lib:
        m = bpy.data.materials.new('pane'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .06; b.inputs['Specular IOR Level'].default_value = .9; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .03
        tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.1; L.new(tc.outputs['Object'], nz.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = .35, .68
        a, c = ((0xffb45a, 0xffe2a8) if warm else (0x4f6a80, 0x9dbccc)); e[0].color = (*rgb(a), 1); e[1].color = (*rgb(c), 1); L.new(r.outputs[0], b.inputs['Base Color'])
        if warm: L.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.15; m.cycles.emission_sampling = 'NONE'
        _lib[key] = m
    return _lib[key]
IRON = lambda: paint(0x2f3a3a, .5, .1, 3., coat=.2)

# ------------------------------------------------------------- листва
def leaves(b, C, n, size, seed, cols, flat=.0):
    """Кроны и кусты: n листьев вокруг комков C=[(x, y, z, r)]. Нормали смотрят наружу — листва пушистая, но мягкая."""
    r = np.random.default_rng(seed); C = np.array(C, float); w = C[:, 3] ** 2; k = r.choice(len(C), n, p=w / w.sum()); d = r.normal(size=(n, 3)); d[:, 2] += .15; d /= np.linalg.norm(d, axis=1, keepdims=True)
    p = C[k, :3] + d * (C[k, 3] * r.uniform(.72, 1.1, n))[:, None] * np.array([1, 1, .88]); ax = np.cross(d, r.normal(size=(n, 3))); ax /= np.linalg.norm(ax, axis=1, keepdims=True); ax = ax + d * r.uniform(-.1, .5, n)[:, None] + np.array([0, 0, -.35]); ax /= np.linalg.norm(ax, axis=1, keepdims=True)
    sd = np.cross(ax, d); sd /= np.linalg.norm(sd, axis=1, keepdims=True); up = np.cross(sd, ax); s_ = (size * r.uniform(.7, 1.25, n))[:, None]
    V5 = np.stack([p - ax * s_ * .55, p - sd * s_ * .34 + up * s_ * .1, p + ax * s_ * .6 - up * s_ * .06, p + sd * s_ * .34 + up * s_ * .1, p + ax * s_ * .02], 1); NN = d[:, None] * .8 + up[:, None] * .35 + np.array([0, 0, .15]); NN = np.repeat(NN / np.linalg.norm(NN, axis=2, keepdims=True), 5, 1); col = r.integers(0, len(cols), n)
    for i, c in enumerate(cols):
        q = np.where(col == i)[0]
        if len(q): m = len(q); b.add((V5[q].reshape(-1, 3), NN[q].reshape(-1, 3), [[j * 5 + x for x in f] for j in range(m) for f in ((0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0))]), leafmat(c))
    return b
GREENS = (0x6f9a4c, 0x86ad5a, 0x5a8442, 0x9fbb62); GOLD = (0xd9a03e, 0xc9803a, 0xb7b04c, 0x8fa850)
def tree_b(seed=1, up=1.9, cols=GREENS, n=6800):
    r = random.Random(seed); b = Build(); bark = wood(0x7a5a40, 'z', .9); b.tube([(0, 0, -.1), (.05, .02, .9), (-.04, 0, 1.5 + up * .5), (.03, 0, 2.3 + up)], .15, bark, n=14); b.add(g_lathe([(.3, 0), (.2, .12), (.155, .4), (.15, .5)], 16), bark); C = [(0, 0, up + 3.5, 1.15)]
    for i in range(7):
        a = i * .9 + r.random() * .5; q = r.uniform(.75, 1.15); z = up + r.uniform(2.6, 4.1); b.tube([(0, 0, up + 1.5 + i * .08), (math.cos(a) * q * .5, math.sin(a) * q * .5, z - .5), (math.cos(a) * q, math.sin(a) * q, z)], [.075, .055, .03], bark, n=7) if False else b.tube([(0, 0, up + 1.5 + i * .08), (math.cos(a) * q * .5, math.sin(a) * q * .5, z - .5), (math.cos(a) * q, math.sin(a) * q, z)], .05, bark, n=7); C.append((math.cos(a) * q, math.sin(a) * q, z + .1, r.uniform(.6, .85)))
    for i in range(4): a = i * 1.57 + r.random(); C.append((math.cos(a) * .55, math.sin(a) * .55, up + r.uniform(4.1, 4.7), r.uniform(.5, .7)))
    for x, y, z, q in C: b.ball(q * .8, leafmat(cols[2]), x, y, z, n=12)
    return leaves(b, C, n, .165, seed, cols)
def bush_b(seed=1, w=1., cols=GREENS, fl=None):
    r = random.Random(seed); b = Build(); C = [(r.uniform(-.35, .35) * w, r.uniform(-.12, .12), r.uniform(.22, .38), r.uniform(.2, .3)) for _ in range(6)]
    for x, y, z, q in C: b.ball(q * .8, leafmat(cols[2]), x, y, z, n=10)
    leaves(b, C, 420, .11, seed, cols)
    if fl:
        for _ in range(22): x, y, z, q = r.choice(C); a, e = r.random() * 6.28, r.uniform(.0, 1.4); b.ball(.04, paint(r.choice(fl), .7, .05), x + math.cos(a) * math.cos(e) * q * 1.08, y + math.sin(a) * math.cos(e) * q * 1.08, z + math.sin(e) * q * 1.05, n=8)
    return b
def flowerbox(b, x, y, z, w, seed):
    r = random.Random(seed); b.box(w, .28, .22, wood(0x7a5232, 'x'), x, y, z, .03); C = [(x + (i / 4 - .5) * w * .85, y - .03, z + .26, .15) for i in range(5)]; leaves(b, C, 130, .095, seed, GREENS)
    pal = r.choice([(0xe5788a, 0xf6c9cf), (0xf3c64e, 0xf6ead0), (0xd9574a, 0xf0a08a), (0xb993d6, 0xf0e2f6)])
    for _ in range(20): c = r.choice(C); a, e = r.uniform(3.3, 6.1), r.uniform(-.3, 1.3); b.ball(r.uniform(.035, .05), paint(r.choice(pal), .7, .06), c[0] + math.cos(a) * math.cos(e) * .17, c[1] + math.sin(a) * math.cos(e) * .17, c[2] + math.sin(e) * .16, n=8)

# ------------------------------------------------------------- дома
def win(b, x, z, y, ww, hh, r, sh=None, arch=False, box=.6, fr=0xf6ecd8, lit_=.3):
    """Окно: рама, переплёт, подоконник, занавески, свет внутри; снаружи ставни и ящик с цветами."""
    warm = r.random() < lit_; F = paint(fr, .65, .06); b.box(ww, .05, hh, pane(warm), x, y, z, .005)
    if arch: b.add(g_cyl(ww / 2, .05, None, .005, 24), pane(warm), T(x, y, z + hh) @ R('X', 90) @ T(0, 0, -.025)); b.add(g_tube([(x + (ww / 2 + .05) * math.cos(a), y - .05, z + hh + (ww / 2 + .05) * math.sin(a)) for a in np.linspace(0, pi, 13)], .06, 8), F); b.box(.18, .16, .28, F, x, y - .06, z + hh + ww / 2 - .04, .03); [b.box(.035, .08, ww / 2, F, 0, 0, 0, .01, m=T(x, y - .02, z + hh) @ R('Y', q)) for q in (-45, 0, 45)]
    cu = lit(0xf6e2bd, .55) if warm else paint(r.choice([0xf4ead6, 0xe9d8d0, 0xdfe6e2]), .9, .08)
    for k in (-1, 1): b.box(.08, .14, hh + .08, F, x + k * ww / 2, y - .04, z - .04, .02); [b.add(g_cyl(.035, hh * .94, None, .01, 8), cu, T(x + k * (ww / 2 - .06 - j * .055), y - .035, z + .03)) for j in range(3)]
    b.box(ww + .14, .15, .08, F, x, y - .04, z + hh - .02, .02) if not arch else b.box(ww + .06, .1, .05, F, x, y - .03, z + hh - .02, .01)
    b.box(ww + .3, .26, .08, F, x, y - .09, z - .09, .025); b.box(.045, .1, hh, F, x, y - .03, z, .01); b.box(ww, .1, .045, F, x, y - .03, z + hh * .62, .01)
    if sh:
        for k in (-1, 1): b.box(.36, .06, hh, sh, x + k * (ww / 2 + .25), y - .04, z, .02); [b.box(.27, .1, .045, sh, x + k * (ww / 2 + .25), y - .05, z + .1 + j * (hh - .15) / 7, .015) for j in range(7)]
    if r.random() < box: flowerbox(b, x, y - .22, z - .32, ww + .15, r.randrange(999))
def roof(b, w, d, h, rh, c, r, ov=.42, m=None, wall=None, rows=8):
    """Двускатная крыша, конёк вдоль X; черепица рядами, коньковые плитки."""
    m = m or Matrix(); tl = [paint(q, .8, .22, 3.) for q in (c, max(0, int(c) - 0x100c08), min(0xffffff, int(c) + 0x120e0a))]; L = d / 2 + ov; sl = math.hypot(L, rh); an = math.degrees(math.atan2(rh, L))
    P = np.array([(-w / 2, 0, h), (w / 2, 0, h), (w / 2, d, h), (-w / 2, d, h), (-w / 2, d / 2, h + rh * .93), (w / 2, d / 2, h + rh * .93)], float)
    for poly, nn in (([0, 4, 3], (-1, 0, 0)), ([1, 2, 5], (1, 0, 0)), ([0, 1, 5, 4], (0, -.7, .7)), ([3, 4, 5, 2], (0, .7, .7))): b.add((P[poly], np.tile(np.array(nn, float), (len(poly), 1)), [list(range(len(poly)))]), wall or tl[0], m)
    nt = max(4, round((w + 2 * ov) / .44)); tw = (w + 2 * ov) / nt; g = g_box(tw * .97, sl / rows * 1.45, .08, .035, 1)
    for sd in (-1, 1):
        for k in range(rows):
            q = (k + .5) / rows; cy, cz = d / 2 + sd * L * (1 - q), h - .1 + rh * q - math.sin(q * pi) * .1
            for j in range(nt): b.add(g, r.choice(tl), m @ T(-w / 2 - ov + (j + .5) * tw, cy, cz + r.uniform(-.012, .012)) @ R('X', -sd * an + r.uniform(-1.5, 1.5) + sd * 3))
    for j in range(int((w + 2 * ov) / .5) + 1): b.add(g_ball(1, 12), tl[1], m @ T(-w / 2 - ov + j * .5, d / 2, h + rh - .04) @ S(.31, .15, .13))
def chimney(b, x, y, z, r): b.box(.6, .6, 1.5, stone(0xb5785e), x, y, z, .05); b.box(.76, .76, .14, stone(0xb3a694), x, y, z + 1.45, .04); [b.cyl(.1, .3, paint(0xb8694c), x + q, y, z + 1.58) for q in (-.15, .15)]
def awning(b, x, y, z, w, c1, c2, d=1.05, drop=.42):
    n = max(6, round(w / .32)); u = w / n; an = math.degrees(math.atan2(drop, d)); g = g_box(u * 1.01, math.hypot(d, drop), .045, .015, 1)
    for i in range(n): c = cloth(c1 if i % 2 else c2, .08); X = x - w / 2 + (i + .5) * u; b.add(g, c, T(X, y - d / 2, z - drop / 2) @ R('X', an)); b.add(g_cyl(u / 2, .045, None, .012, 14), c, T(X, y - d, z - drop - .02) @ R('X', 90))
def sign(b, x, y, z, w, c, h=.52): b.box(w, .12, h, wood(c, 'x'), x, y, z, .05); [b.box(w + .06, .15, .05, metal(0xd8ab5a, .35), x, y, z + q, .015) for q in (0, h - .05)]
GOODS = {}
def shopfront(b, w, kind, c, r, x=0., dw=1.15):
    """Витрина с настоящей глубиной: пол, задняя стена, полки с товаром, лампы, стекло; сбоку дверь. Проём 0…2,85 по высоте."""
    X = wood(c, 'x', .5); Z = wood(c, 'z', .5); W2 = w - dw - .5; wx = x - (w - W2) / 2 + .12; dx = x + w / 2 - dw / 2 - .16; D = 1.9; wall = lit({'flowers': 0xb9cfae, 'books': 0xc99a6a, 'bakery': 0xf0d3a0, 'clock': 0xc9b6d0, 'cafe': 0xe9c792}.get(kind, 0xe9cf9e), .62)
    b.box(w, .08, 2.9, wall, x, D, .05, .01); b.box(w, D, .1, lit(0xb58450, .38), x, D / 2, .02, .01); b.box(w, D, .08, lit(0xf6e6c4, .55), x, D / 2, 2.86, .01); [b.box(.08, D, 2.9, wall, x + k * w / 2, D / 2, 0, .01) for k in (-1, 1)]
    b.box(W2, .26, .62, Z, wx, -.02, .02, .04); [b.box(W2 / 3 - .16, .1, .36, X, wx + (i - 1) * W2 / 3, -.15, .15, .03) for i in range(3)]; b.box(W2 + .1, .4, .07, X, wx, -.05, .64, .02)
    for q in (wx - W2 / 2, wx + W2 / 2, x + w / 2 - .06): b.box(.16, .26, 2.92, Z, q, -.02, .02, .04)
    b.box(w + .1, .3, .22, X, x, -.03, 2.72, .04); [b.box(.05, .1, 2.02, Z, wx - W2 / 2 + W2 * i / 3, -.02, .7, .015) for i in (1, 2)]; b.box(W2, .1, .05, X, wx, -.02, 2.25, .015); b.box(W2, .012, 2.05, glass(0xf2fbff, .93), wx, .02, .7, .002)
    b.box(dw, .1, 2.7, Z, dx, .04, .06, .03) if False else None; [b.box(.14, .1, 2.62, Z, dx + k * (dw / 2 - .07), .04, .06, .03) for k in (-1, 1)]; b.box(dw, .1, .85, Z, dx, .04, .06, .03); b.box(dw, .1, .16, X, dx, .04, 2.54, .03); b.box(dw - .28, .012, 1.68, glass(0xf2fbff, .9), dx, .04, .9, .002); b.ball(.045, metal(0xd8ab5a, .3), dx - dw / 2 + .1, -.06, 1.2); b.box(dw + .3, .6, .12, stone(0xb3a694), dx, -.3, 0, .04)
    b.box(.5, .015, .3, paint(0xf6ead2, .8), dx, .0, 1.75, .01)
    for i in range(3): qx = wx + (i - 1) * W2 / 3; b.tube([(qx, .75, 2.86), (qx, .75, 2.45)], .012, 0x3a2a20, n=5); b.add(g_lathe([(.2, 0), (.17, .07), (.05, .18), (0, .2)], 16), enamel(c), T(qx, .75, 2.3)); b.ball(.075, glow(0xffdf9e, 7.), qx, .75, 2.31, n=12)
    B = lit(0x8a5a34, .3)
    for z in (1.05, 1.6, 2.15): b.box(W2 * .96, .3, .05, B, wx, D - .2, z, .01)
    b.box(W2 * .94, .5, .06, B, wx, .4, .72, .01); g = random.Random(r.randrange(999)); L_ = lambda q, k=.45: lit(q, k)
    for z in (.78, 1.1, 1.65, 2.2):
        q = -W2 * .44; front = z < 1; Y = .4 if front else D - .22
        while q < W2 * .44:
            s_ = g.uniform(.85, 1.15); X_ = wx + q
            if kind == 'bakery': k = g.random(); c_ = L_(g.choice([0xd99a4c, 0xc27f38, 0xe6b56a, 0xb86f34])); b.add(g_ball(1, 12), c_, T(X_, Y, z + .07) @ R('Z', g.uniform(-25, 25)) @ S(.16 * s_, .1, .085)) if k < .55 else b.add(g_torus(.075, .04, 14, 8), c_, T(X_, Y, z + .04)) if k < .75 else b.add(capsule([(0, 0, 0), (.02, .02, .42)], .05), c_, T(X_, Y + .05, z + .03) @ R('Y', g.uniform(-14, 14))); q += .3
            elif kind == 'books' or kind == 'clock' and False: w_ = g.uniform(.05, .1); b.box(w_, .2, g.uniform(.26, .4), L_(g.choice([0xb5503e, 0x5f8f7a, 0xd9a84a, 0x4f7296, 0xc98a94, 0x7a5a3c, 0xe9dcb8])), X_, Y, z, .008); q += w_ + .008 + (.12 if g.random() < .08 else 0)
            elif kind == 'clock': rr = g.uniform(.11, .17); b.add(g_cyl(rr, .06, None, .015, 20), L_(g.choice([0xb5803e, 0x7a4a2c, 0x5f7f78])), T(X_, Y, z + rr + .02) @ R('X', 90)); b.add(g_cyl(rr * .8, .01, None, .002, 20), L_(0xfbf3df, .8), T(X_, Y - .062, z + rr + .02) @ R('X', 90)); a = g.random() * 360; [b.box(.012, .008, rr * k_, 0x1e1613, 0, 0, 0, .002, m=T(X_, Y - .075, z + rr + .02) @ R('Y', a * v)) for k_, v in ((.65, 1), (.45, 3.3))]; q += .42
            elif kind == 'flowers': b.add(g_lathe([(0, 0), (.07, 0), (.095, .17), (0, .17)], 12), L_(g.choice([0x9fb0a8, 0xd98a6f, 0xe9dcb8])), T(X_, Y, z)); fc = g.choice([0xe5788a, 0xf3c64e, 0xf6ead0, 0xb993d6, 0xd9574a]); [b.ball(g.uniform(.035, .055), L_(fc if j < 7 else 0x6f9a4c, .4), X_ + g.gauss(0, .07), Y + g.gauss(0, .05), z + .25 + g.gauss(0, .045), n=8) for j in range(11)]; q += .3
            else: b.add(g_lathe([(0, 0), (.06, 0), (.09, .13), (.085, .13), (0, .02)] if g.random() < .6 else [(0, 0), (.09, 0), (.1, .2), (.06, .24), (0, .26)], 14), L_(g.choice([0xf4ead6, 0xd98a6f, 0x7fa0a8, 0xe8c56a, 0x9fb8a8]), .5), T(X_, Y, z)); q += .27
def patterns(style, w, h, c, rc, seed, shop=None, d=4.4):
    """Дом стиля villa (лепнина, балкон, арочные окна) или gable (щипец на улицу, кирпич и балки)."""
    r = random.Random(seed); b = Build(); W = plaster(c); st = stone(0xc2b49c); F = 3.05; sh = paint(r.choice([0x6f9a88, 0x6f8fae, 0xb5705a, 0x8a7fa6, 0x9a8f5a]), .75, .15, 4.); TR = paint(0xf3e8d2, .8, .08)
    if shop: k, sc_ = shop; b.box(w, d - 2., F, W, 0, 1 + d / 2, 0, .06); shopfront(b, w - .1, k, sc_, r); [b.box(.3, .5, F, st, q * (w / 2), .2, 0, .05) for q in (-1, 1)]
    else:
        b.box(w, d, F, W, 0, d / 2, 0, .06); b.box(w + .14, d + .1, .55, st, 0, d / 2, 0, .06); dx = r.choice([-1, 1]) * w * .27; dc = r.choice([0x8a4a3c, 0x4f7a72, 0x5a6a90]); b.box(1.35, .16, 2.75, TR, dx, -.03, .1, .05); b.box(1.05, .14, 2.5, wood(dc, 'z'), dx, -.08, .12, .04); [b.box(.36, .08, k_, wood(dc, 'x'), dx + q * .25, -.15, z, .03) for q in (-1, 1) for z, k_ in ((.35, .7), (1.2, .9))]; b.add(g_cyl(.42, .1, None, .01, 24), pane(True), T(dx, -.02, 2.55) @ R('X', 90)); b.ball(.05, metal(0xd8ab5a, .3), dx + .4, -.2, 1.25); b.box(1.6, .75, .16, st, dx, -.35, 0, .05)
        [win(b, q, 1.05, -.03, .85, 1.3, r, sh, False) for q in np.linspace(-w / 2 + .95, w / 2 - .95, 3) if abs(q - dx) > 1.2]
    n = max(2, round(w / 1.95)); xs = [(-w / 2 + w * (i + .5) / n) for i in range(n)]
    if style == 'villa':
        b.box(w, d, h - F, W, 0, d / 2, F, .06); [b.box(w + q * 2, d + q, k, TR, 0, d / 2 - .0, z, .03) for z, k, q in ((F - .02, .16, .12), (F + .12, .08, .07), (h - .22, .14, .1), (h - .08, .16, .22))]
        [b.box(.34 if i % 2 else .46, .12, .3, st, k * (w / 2 - (.15 if i % 2 else .2)), -.03, F + .3 + i * .42, .03) for k in (-1, 1) for i in range(int((h - F - .7) / .42))]; [b.box(.1, .18, .12, TR, -w / 2 + .2 + i * (w - .4) / 17, -.1, h - .3, .02) for i in range(18)]
        zs = list(np.arange(F + .75, h - 1.7, 2.25)); bal = n // 2
        for iz, z in enumerate(zs):
            for i, x in enumerate(xs):
                if iz == 0 and i == bal and n > 2 or iz == 0 and n == 2: continue
                win(b, x, z, -.03, .82, 1.15, r, sh if iz % 2 == 0 else None, True, .55)
        bx = xs[bal] if n > 2 else 0.; bw = 1.9 if n > 2 else w * .8; z = zs[0] - .45; b.box(bw, .85, .12, st, bx, -.42, z, .03); [b.box(.14, .6, .22, st, bx + q * bw * .38, -.35, z - .22, .05) for q in (-1, 1)]; I = IRON()
        for q in ([bx] if n > 2 else xs): b.box(.95, .06, 1.75, pane(True), q, -.03, z + .12, .005); [b.box(.09, .14, 1.8, TR, q + k * .5, -.06, z + .1, .02) for k in (-1, 0, 1)]; b.box(1.15, .16, .12, TR, q, -.06, z + 1.85, .03)
        rail = lambda p, q, m_: [b.tube([V(p).lerp(V(q), i / m_) + V((0, 0, .02)), V(p).lerp(V(q), i / m_) + V((0, 0, .62))], .014, I, n=5) for i in range(m_ + 1)]
        a_, b_ = bx - bw / 2 + .05, bx + bw / 2 - .05; rail((a_, -.8, z + .1), (b_, -.8, z + .1), int(bw / .13)); [rail((q, -.8, z + .1), (q, -.05, z + .1), 5) for q in (a_, b_)]; [b.tube([(a_, -.05, z + k), (a_, -.8, z + k), (b_, -.8, z + k), (b_, -.05, z + k)], .025, I, n=6) for k in (.14, .74)]; flowerbox(b, bx, -.95, z + .42, bw * .8, seed)
        rh = 1.7; roof(b, w + .1, d, h, rh, rc, r); [(b.box(.95, 1.3, 1.05, W, q, .85, h + .1, .04), win(b, q, h + .3, .17, .6, .7, r, None, False, 0), roof(b, 1.1, 1.05, h + 1.1, .45, rc, r, .12, T(q, 1.55, 0) @ R('Z', 90) @ T(0, -.52, 0), W, 3)) for q in ((-w / 4, w / 4) if w > 5 else (0,))]; chimney(b, r.uniform(-w / 3, w / 3), d / 2 + .7, h + rh * .5, r)
    else:
        BZ, BX = wood(0x6f4a2e, 'z', .7), wood(0x6f4a2e, 'x', .7); b.box(w + .3, d + .1, h - F, W, 0, d / 2 - .1, F, .05); yf = -.18; [b.box(w + .4, .16, .22, BX, 0, yf, z, .04) for z in (F, h - .1)]
        for i in range(n + 1): b.box(.17, .12, h - F, BZ, -w / 2 - .02 + (w + .04) * i / n, yf, F, .03)
        zs = list(np.arange(F + .8, h - 1.5, 2.2))
        for z in zs: [win(b, x, z, yf, .85, 1.2, r, sh, False, .7) for x in xs]; [b.box(.13, .1, 1.05, BZ, 0, 0, 0, .03, m=T(x + k * .62, yf, z - .95) @ R('Y', k * 34)) for x in xs for k in (-1, 1) if z == zs[0]]
        rh = w * .62; M = T(0, d / 2 - .1, 0) @ R('Z', 90) @ T(0, -w / 2 - .15, 0); roof(b, d, w + .3, h, rh, rc, r, .38, M, W, 9); an = math.degrees(math.atan2(rh, w / 2 + .15))
        for k in (-1, 1): b.box(math.hypot(rh, w / 2 + .5), .14, .2, BX, 0, 0, 0, .04, m=T(k * (w / 4 + .12), -.52, h + rh * .46) @ R('Y', k * an))
        b.box(.17, .1, rh * .85, BZ, 0, yf - .02, h, .03) if rh < 2.6 else [b.box(.15, .1, rh * .45, BZ, k * .75, yf - .02, h, .03) for k in (-1, 1)]; b.box(w * .5, .1, .16, BX, 0, yf - .02, h + rh * .45, .03); win(b, 0, h + .35, yf - .03, .8, .9, r, sh, False, 1., lit_=.7); chimney(b, w / 4, d * .65, h + rh * .3, r)
    return b
def house_t(w, h, c, seed, rc, shop=None):
    """Фахверковый дом прежнего вида (props.house), как библиотечная сетка."""
    o = house(0, 0, w, h, c, seed, 0, rc, shop=shop); me = o.data; bpy.data.objects.remove(o); return me

# ------------------------------------------------------------- дорога и тротуар
def ground(x0=-34, x1=46.5):
    r = random.Random(5); rd = [stone(c) for c in (0xa3968a, 0x978a7c, 0xb0a394, 0x8b8072)]; wh = paint(0xf0ebe0, .7, .16, 3., .2, 'stone'); b = Build(); nx = int((x1 - x0) / .56); g = [g_box(.53, .43, .16, .06, 1), g_box(.5, .43, .16, .07, 1)]
    Z = [(-7.4, -5.0), (8.6, 11.0)]                          # переходы: полосы выложены белым камнем
    for i in range(nx):
        for j in range(12):
            x, y = x0 + i * .56 + (j % 2) * .28, -4.72 + j * .465; m = wh if any(a < x < q for a, q in Z) and (j // 2) % 2 == 0 or j == 6 and i % 7 < 4 and not any(a - 1 < x < q + 1 for a, q in Z) else r.choice(rd); b.add(g[j % 2], m, T(x, y, -.14 + r.uniform(-.014, .014) - .02 * abs(j - 5.5) / 5) @ R('Z', r.uniform(-4, 4)) @ R('X', r.uniform(-1.5, 1.5)))
    b.box(x1 - x0 + 2, 34, .1, stone(0x7f7466), (x0 + x1) / 2, 0, -.24); lt = [stone(c) for c in (0xd9ccb6, 0xcdbfa8, 0xe2d6c2, 0xc6b7a0)]; pk = stone(0xc99a84)
    for (ya, yb, sd) in ((1.02, 6.25, 1), (-9.45, -5.1, -1)):  # плитка рядами поперёк улицы вразбежку; у бордюра — полоса тёплого камня
        q = ya if sd > 0 else yb - .47
        for i in range(int((x1 - x0) / .78)): b.add(g_box(.755, .445, .14, .025, 1), pk, T(x0 + i * .78, q + .23, .07 + r.uniform(-.004, .004)))
        lo, hi = (ya + .47, yb) if sd > 0 else (ya, yb - .47)
        for i in range(int((x1 - x0) / .5)):
            y = lo - (i % 2) * .4
            while y < hi:
                a, e = max(y, lo), min(y + .8, hi)
                if e - a > .1: b.add(g_box(.478, e - a - .025, .14, .025, 1), r.choice(lt), T(x0 + i * .5, (a + e) / 2, .07 + r.uniform(-.005, .005)) @ R('Y', r.uniform(-.4, .4)))
                y += .8
    for y in (.86, -4.98):
        for i in range(int((x1 - x0) / 1.1)): b.box(1.08, .28, .24, lt[3] if i % 2 else lt[1], x0 + i * 1.1, y, -.08, .05, k=2)
    I = metal(0x5c5f5e, .45)
    for x, y in ((-2.6, -1.6), (14.2, -1.9), (24, -1.4)): b.add(g_cyl(.46, .05, None, .015, 36), I, T(x, y, -.03)); b.add(g_torus(.4, .018, 36, 6), I, T(x, y, .025)); [b.box(.3 if abs(k) > 1 else .62, .04, .02, I, x, y + k * .11, .015, .006) for k in range(-3, 4)]
    for x in (-8.8, .6, 6.8, 17.5, 28): b.box(.84, .36, .05, I, x, .52, -.035, .01); [b.box(.045, .28, .02, paint(0x17191a, .9), x - .33 + i * .083, .52, .002, .004) for i in range(9)]
    return b
def lamp_b():
    b = Build(); I = IRON(); b.add(g_lathe([(.19, 0), (.19, .12), (.13, .2), (.11, .55), (.075, .65), (.06, .75), (.045, 1.6), (.06, 1.65), (.04, 1.75), (.035, 3.5), (.07, 3.55), (.03, 3.65), (0, 3.7)], 16), I)
    for k in (-1, 1):
        b.add(g_tube([(0, 0, 3.2), (k * .18, 0, 3.42), (k * .42, 0, 3.5), (k * .52, 0, 3.4)], .022, 8), I); b.add(g_torus(.07, .014, 16, 6), I, T(k * .2, 0, 3.28) @ R('X', 90)); b.add(g_lathe([(0, 0), (.07, .02), (.15, .3), (.14, .32), (0, .32)], 6), glow(0xffd98a, 3.2), T(k * .52, 0, 2.98)); b.add(g_lathe([(.19, 0), (.12, .08), (.03, .16), (0, .2)], 6), I, T(k * .52, 0, 3.3)); [b.tube([(k * .52 + .075 * math.cos(a), .075 * math.sin(a), 2.99), (k * .52 + .155 * math.cos(a), .155 * math.sin(a), 3.31)], .01, I, n=4) for a in np.arange(6) * pi / 3]
    return b
def basket_b():
    b = Build(); C = [(0, 0, 0, .2), (.12, .03, -.04, .15), (-.12, 0, -.04, .15), (0, .1, -.05, .14)]; b.ball(.17, paint(0x6b4a30), 0, 0, -.08, n=12); leaves(b, C, 260, .1, 5, GREENS); r = random.Random(4)
    for _ in range(36): a, e = r.random() * 6.28, r.uniform(-.5, 1.3); b.ball(r.uniform(.03, .045), paint(r.choice([0xe5788a, 0xf6c9cf, 0xf3c64e, 0xd9574a]), .7, .05), math.cos(a) * math.cos(e) * .24, math.sin(a) * math.cos(e) * .22, math.sin(e) * .2 - .02, n=8)
    return b
def bench_b():
    b = Build(); I = IRON(); W = wood(0xa8703c, 'x')
    for y, z in ((-.18, .74), (0, .75), (.18, .74)): b.box(1.9, .15, .05, W, 0, y, z, .015)
    for y, z in ((.3, 1.0), (.36, 1.2), (.41, 1.4)): b.box(1.9, .05, .14, W, 0, y, z, .015)
    for x in (-.8, .8): b.add(g_tube([(x, -.3, 0), (x, -.24, .4), (x, -.26, .7), (x, .2, .72), (x, .32, 1.1), (x, .44, 1.55)], .03, 8), I); b.add(g_tube([(x, .3, 0), (x, .2, .4), (x, .2, .72)], .03, 8), I); b.add(g_tube([(x, .33, 1.08), (x, .0, 1.12), (x, -.24, 1.05), (x, -.26, .72)], .022, 8), I)
    return b
def bin_b(): b = Build(); b.add(g_lathe([(0, .06), (.2, .06), (.24, .75), (.21, .75), (.18, .15), (0, .15)], 20), paint(0x4f6f62, .5, .1, coat=.3)); [b.box(.03, .02, .66, wood(0xa8703c, 'z'), .235 * math.cos(a), .235 * math.sin(a), .08, .006) for a in np.arange(14) * .449]; b.add(g_torus(.25, .02, 24, 6), IRON(), T(0, 0, .76)); return b
def stop_b():
    """Остановка: навес, скамья, табличка с расписанием."""
    b = Build(); I = paint(0x4f7a72, .5, .1, coat=.3); [b.box(.09, .09, 2.75, I, x, y, 0, .02) for x in (-1.45, 1.45) for y in (-.45, .5)]; b.box(3.3, 1.45, .1, I, 0, 0, 2.75, .04); b.box(3.1, 1.25, .1, wood(0x8a5f3a, 'x'), 0, 0, 2.66, .02); b.box(2.8, .015, 1.7, glass(0xeaf6f6, .86), 0, .5, .75, .003); [b.box(2.9, .06, .07, I, 0, .5, z, .02) for z in (.7, 2.45)]; b.box(2.3, .4, .06, wood(0xa8703c, 'x'), 0, .25, .72, .02); [b.box(.07, .3, .7, I, x, .25, 0, .02) for x in (-.9, .9)]; b.box(.75, .05, 1., enamel(0xf4ead6), -.8, .46, 1.3, .02); [b.box(.55 - .1 * (i % 3), .02, .03, paint(0x7a6a5a), -.82, .42, 2.1 - i * .11, .004) for i in range(7)]; b.box(.5, .06, .5, enamel(0x3f6f9a), 1.45, -.5, 2.2, .06); b.box(.26, .02, .15, paint(0xffffff), 1.45, -.55, 2.4, .02); return b
def table_b(cl=0xd98a6f):
    b = Build(); I = IRON(); b.add(g_lathe([(.3, 0), (.28, .04), (.05, .1), (.035, 1.42), (.1, 1.5)], 16), I); b.add(g_cyl(.62, .06, None, .02, 36), wood(0xc99a62, 'x', .4), T(0, 0, 1.5)); b.add(g_lathe([(0, 0), (.055, 0), (.08, .11), (.074, .11), (0, .02)], 14), enamel(0xf6f0e2), T(-.28, .08, 1.57)); b.add(g_lathe([(0, 0), (.055, 0), (.08, .11), (.074, .11), (0, .02)], 14), enamel(0xf6f0e2), T(.28, -.06, 1.57)); b.add(g_lathe([(0, 0), (.05, 0), (.07, .1), (.035, .17), (0, .17)], 12), enamel(cl), T(0, .22, 1.57)); [b.ball(.04, [0xf2b8b5, 0xf6e3b0, 0xe58f8f][i % 3], .05 * math.cos(i * 2.1), .22 + .05 * math.sin(i * 2.1), 1.84 + .02 * i, n=8) for i in range(4)]; return b
def chair_b():
    b = Build(); I = paint(0x5f8f82, .5, .1, coat=.3); b.add(g_cyl(.38, .05, None, .02, 24), wood(0xb98a54, 'x'), T(0, 0, .93)); b.add(g_ball(1, 16), cloth(0xe0a08c, .1), T(0, 0, .99) @ S(.33, .33, .05)); [b.tube([(q * .24, p * .24, .95), (q * .33, p * .34, 0)], .028, I, n=6) for q in (-1, 1) for p in (-1, 1)]; b.add(g_tube([(.35 * math.sin(q), -.26 - .13 * math.cos(q), .95 + 1.05 * max(0, math.cos(q)) ** .5) for q in np.linspace(-1.52, 1.52, 17)], .026, 8), I); [b.tube([(q, -.36, .96), (q * .9, -.38, 1.92 - abs(q) * .5)], .015, I, n=5) for q in (-.17, 0, .17)]; return b
def parasol_b(c1=0xd98a6f, c2=0xf6ead2):
    b = Build(); b.cyl(.035, 3.5, wood(0x9a6b3c, 'z'), 0, 0, 0); b.add(g_lathe([(.3, 0), (.3, .1), (.1, .14), (0, .14)], 20), stone(0xb3a694)); n = 8
    for i in range(n):
        a0, a1 = i * 2 * pi / n, (i + 1) * 2 * pi / n; P, F = [], []; m = 7
        for k in range(m + 1):
            q = k / m; rr = 1.55 * q; z = 3.45 - .75 * q ** 1.4; P += [(rr * math.cos(lerp(a0, a1, u)), rr * math.sin(lerp(a0, a1, u)), z - .1 * q * math.sin(u * pi) - (.16 * (.6 + .4 * math.sin(u * pi)) if k == m else 0)) for u in np.linspace(0, 1, 5)]
        P = np.array(P); F = [[k * 5 + j, (k + 1) * 5 + j, (k + 1) * 5 + j + 1, k * 5 + j + 1] for k in range(m) for j in range(4)]; am = (a0 + a1) / 2; N_ = np.tile(np.array([math.cos(am) * .45, math.sin(am) * .45, .85]), (len(P), 1)); b.add((P, N_ / np.linalg.norm(N_, axis=1, keepdims=True), F), cloth(c1 if i % 2 else c2, .08))
    b.ball(.06, wood(0x9a6b3c, 'z'), 0, 0, 3.5); return b
def garland(p, q, sag=.9, n=15, seed=1):
    """Гирлянда тёплых лампочек между домами."""
    p, q = V(p), V(q); f = lambda u: p.lerp(q, u) - V((0, 0, sag * 4 * u * (1 - u))); b = Build(); b.add(g_tube([f(u) for u in np.linspace(0, 1, 26)], .014, 5), paint(0x2a2622)); G = [glow(c, 6.) for c in (0xffd27a, 0xffb85c, 0xffe6b0)]
    for i in range(1, n): c = f(i / n); b.cyl(.022, .06, 0x2a2622, c.x, c.y, c.z - .06, n=8); b.ball(.055, G[i % 3], c.x, c.y, c.z - .11, sc=(1, 1, 1.25), n=10)
    o = b.obj('garland'); o.visible_shadow = False; return o
def bunting(p, q, sag=.7, n=18):
    p, q = V(p), V(q); f = lambda u: p.lerp(q, u) - V((0, 0, sag * 4 * u * (1 - u))); b = Build(); b.add(g_tube([f(u) for u in np.linspace(0, 1, 22)], .012, 5), paint(0xf0e6d2)); d = (q - p).normalized(); C = [cloth(c, .08) for c in (0xd98a6f, 0xf3d58a, 0x8fb0a4, 0xf6ead2, 0xc98a9a)]
    for i in range(n): c = f((i + .5) / n); u = d * .15; P = np.array([c - u, c + u, c - V((0, 0, .34))]); n_ = np.array(d.cross(V((0, 0, 1)))); b.add((P, np.tile(n_, (3, 1)), [[0, 2, 1]]), C[i % 5])
    return b.obj('bunting')

# ------------------------------------------------------------- велосипед, посетители
class Bike:
    def __init__(s, c=0x5f9a8c):
        s.o = empty('bike'); b = Build(); m = enamel(c); cr = metal(0xd8d4c8, .25); b.tube([(-.05, 0, 1.18), (.62, 0, 1.28), (.2, 0, .5), (-.05, 0, 1.18), (-.62, 0, .56), (.2, 0, .5)], .035, m); b.tube([(.6, 0, 1.45), (.63, 0, 1.2), (.72, 0, .9), (.86, 0, .56)], .032, m); b.tube([(.56, -.36, 1.62), (.66, -.2, 1.72), (.62, 0, 1.68), (.66, .2, 1.72), (.56, .36, 1.62)], .024, cr); [b.tube([(.56, q * .36, 1.62), (.44, q * .4, 1.6)], .034, wood(0x7a4a2c, 'x')) for q in (-1, 1)]; b.tube([(-.05, 0, 1.1), (-.1, 0, 1.38)], .025, cr); b.add(g_ball(1, 16), paint(0x7a4a2c, .5), T(-.14, 0, 1.44) @ S(.22, .13, .07))
        for x in (-.62, .86): b.add(g_tube([(x + .5 * math.cos(a), 0, .56 + .5 * math.sin(a)) for a in np.linspace(.35, 2.6, 14)], .05, 8, .5), m)
        W = wood(0xb98a54, 'x'); b.box(.42, .5, .3, W, 1.02, 0, 1.2, .06); [b.box(.45, .53, .03, wood(0x9a6b3c, 'x'), 1.02, 0, 1.24 + i * .09, .01) for i in range(3)]; leaves(b, [(1.0 + q * .1, p * .12, 1.56, .14) for q in (-1, 1) for p in (-1, 1)], 160, .09, 3, GREENS); rr = random.Random(2); [b.ball(.05, paint(rr.choice([0xe5788a, 0xf3c64e, 0xf6ead0]), .7), 1.0 + rr.gauss(0, .13), rr.gauss(0, .14), 1.68 + rr.random() * .08, n=8) for _ in range(18)]; b.obj('frame', parent=s.o); s.w = []
        for x in (-.62, .86):
            w = Build().add(g_torus(.44, .035, 36, 8), paint(0x2c2826, .8), R('X', 90)).add(g_torus(.405, .014, 36, 6), cr, R('X', 90)); [w.tube([(0, 0, 0), (.4 * math.cos(a), 0, .4 * math.sin(a))], .006, cr, n=4) for a in np.arange(12) * pi / 6]; w.ball(.045, cr, n=10); s.w.append(w.obj('wheel', (x, 0, .48), parent=s.o))
        s.cr = empty('crank', (.2, 0, .5), s.o); b = Build(); b.add(g_cyl(.13, .02, None, .005, 24), cr, T(0, -.07, 0) @ R('X', 90)); [b.box(.03, .03, .22, cr, 0, q * .11, 0 if q > 0 else -.22, .01) or b.box(.12, .16, .03, paint(0x2c2826), 0, q * .2, .2 * q, .01) for q in (1, -1)]; b.obj('crankm', parent=s.cr)
    def ride(s, A, x, y, d, t, z=.02, v=3.2, face='content', on=True):
        """Велосипедист едет вдоль X: педали, колёса, посадка."""
        for o in [s.o, *s.o.children_recursive]: o.hide_render = not on
        for o in A.arm.children_recursive: o.hide_render = not on
        if not on: return
        A.wear(A.outfit); s.o.location = (x, y, z); hd = -pi / 2 if d > 0 else pi / 2; s.o.rotation_euler.z = 0 if d > 0 else pi; roll = math.sin(t * 3.2) * .02; s.o.rotation_euler.x = roll; a = -x * d / .48; [setattr(w.rotation_euler, 'y', -a) for w in s.w]; p = -a * .42; s.cr.rotation_euler.y = p
        W = T(x, y, z) @ Matrix.Rotation(0 if d > 0 else pi, 4, 'Z'); A.reset(); A.hip = W @ V((-.12, 0, 1.62)); A.heading = hd; A.spine[0] = .28; A.head[0] = .18; A.ground = z
        for n, sx in (('L', -1), ('R', 1)):
            yy = -sx * .2; q = p + (0 if yy > 0 else pi); A.feet[n] = W @ V((.2 + .2 * math.sin(q) - .1, yy, .5 + .2 * math.cos(q) - .05)); A.fpitch[n] = -.2 * math.sin(q); A.hands[n] = W @ V((.36, -sx * .4, 1.68)); A.hdir[n] = W.to_3x3() @ V((1, 0, -.15)); A.palm[n] = V((0, 0, -1)); A.curl[n] = .8
        A.kpole = W.to_3x3() @ V((1, 0, .4)); A.face = FACES_[face]; A.wind = .5; A.windir = -d; A.apply(t)
FACES_ = {}
def bake(A):
    """Застывшая копия персонажа (посетители в глубине кафе): одна сетка на позу, много копий."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); out = []
    for o in A.arm.children_recursive:
        if o.type != 'MESH' or o.hide_render: continue
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); out.append(me)
    return out
def place(ms, loc, rz=0., sc=1.): return [inst(m, loc, rz, sc, 'patron') for m in ms]

# ------------------------------------------------------------- небо и воздух
class Sky:
    """Небо: градиент из трёх цветов, сияние вокруг солнца, перистые облака. Интерфейс World.set сохранён."""
    def __init__(s, low, mid, high, sun=(1, 0, .15), glowc=0xffd9a0, gk=1., cloud=0xffffff, ck=.6, power=1., cs=1.):
        w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); L.new(sp.outputs['Z'], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0.; e[0].color = (*rgb(low), 1); e[1].position = .62; e[1].color = (*rgb(high), 1); q = e.new(.2); q.color = (*rgb(mid), 1)
        def math_(op, a, b_, cl=False):
            m = N.new('ShaderNodeMath'); m.operation = op; m.use_clamp = cl
            for i, x in enumerate((a, b_)): (L.new(x, m.inputs[i]) if hasattr(x, 'links') else setattr(m.inputs[i], 'default_value', x))
            return m.outputs[0]
        def mix(a, col, k):
            m = N.new('ShaderNodeMixRGB'); L.new(k, m.inputs[0]); L.new(a, m.inputs[1]); m.inputs[2].default_value = (*rgb(col), 1); return m.outputs[0]
        z = math_('ADD', math_('MAXIMUM', sp.outputs['Z'], .0), .12); cb = N.new('ShaderNodeCombineXYZ'); L.new(math_('DIVIDE', sp.outputs['X'], z), cb.inputs[0]); L.new(math_('DIVIDE', sp.outputs['Y'], z), cb.inputs[1]); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.42 * cs, .8 * cs, 1); L.new(cb.outputs[0], mp.inputs[0]); s.mp = mp
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = .55; nz.inputs['Distortion'].default_value = .5; L.new(mp.outputs[0], nz.inputs['Vector']); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; L.new(nz.outputs['Fac'], mr.inputs[0]); [setattr(mr.inputs[i], 'default_value', v) for i, v in ((1, .47), (2, .7), (3, 0.), (4, ck))]
        fade_ = N.new('ShaderNodeMapRange'); L.new(sp.outputs['Z'], fade_.inputs[0]); [setattr(fade_.inputs[i], 'default_value', v) for i, v in ((1, .03), (2, .2), (3, 0.), (4, 1.))]; c = mix(r.outputs[0], cloud, math_('MULTIPLY', mr.outputs[0], fade_.outputs[0]))
        dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(tc.outputs['Generated'], dt.inputs[0]); dt.inputs[1].default_value = V(sun).normalized(); d = math_('MAXIMUM', dt.outputs['Value'], 0.); g = math_('ADD', math_('MULTIPLY', math_('POWER', d, 10.), .45 * gk), math_('MULTIPLY', math_('POWER', d, 160.), .55 * gk), True); c = mix(c, glowc, g); L.new(c, N['Background'].inputs[0]); N['Background'].inputs[1].default_value = power; s.bg = N['Background']
    def set(s, *a): pass
def aerial(col, k=.012, d0=6., cap=.8, st=1.):
    """Воздушная перспектива: далёкое светлеет и окрашивается цветом воздуха (к солнцу — теплее). Добавляется во все материалы сцены."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith(('smoke', 'drop', 'glass', 'water')): continue
        N, L = m.node_tree.nodes, m.node_tree.links; out = N.get('Material Output')
        if not out or not out.inputs[0].links or 'air' in N: continue
        src = out.inputs[0].links[0].from_socket; cd = N.new('ShaderNodeCameraData'); cd.name = 'air'; a = N.new('ShaderNodeMath'); a.operation = 'SUBTRACT'; L.new(cd.outputs['View Distance'], a.inputs[0]); a.inputs[1].default_value = d0; b = N.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; L.new(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = -k; e = N.new('ShaderNodeMath'); e.operation = 'EXPONENT'; L.new(b.outputs[0], e.inputs[0]); f = N.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.use_clamp = True; f.inputs[0].default_value = 1.; L.new(e.outputs[0], f.inputs[1]); g = N.new('ShaderNodeMath'); g.operation = 'MINIMUM'; L.new(f.outputs[0], g.inputs[0]); g.inputs[1].default_value = cap
        lp = N.new('ShaderNodeLightPath'); h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; L.new(g.outputs[0], h.inputs[0]); L.new(lp.outputs['Is Camera Ray'], h.inputs[1]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*rgb(col), 1); em.inputs[1].default_value = st; mx = N.new('ShaderNodeMixShader'); L.new(h.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'
