"""Декорации: книга, спальня, ванная, улица, кофейня."""
from .props import *
from .core import _m

class NS:
    pass

def wall_with_holes(x0, x1, h, y, mat, holes=(), d=.25, z0=0.):
    """Стена вдоль X, лицо в плоскости y (толщина уходит в +Y); holes: (x0, x1, z0, z1)."""
    b = Build(); xs = sorted({x0, x1, *[q for hh in holes for q in hh[:2]]})
    for a, e in zip(xs, xs[1:]):
        zs = [(z0, h)]
        for hx0, hx1, hz0, hz1 in holes:
            if a >= hx0 - 1e-6 and e <= hx1 + 1e-6: zs = [q for p, w in zs for q in ((p, min(w, hz0)), (max(p, hz1), w)) if q[1] - q[0] > .01]
        for p, q in zs: b.box(e - a + .002, d, q - p, mat, (a + e) / 2, y + d / 2, p, .003, k=1)
    return b
def wainscot(b, x0, x1, y, h=1.5, c=0xe9dcc2, skip=()):
    W = wood(c, 'z', .65); x = x0
    while x < x1 - .05:
        if not any(a - .05 < x + .2 < e + .05 for a, e in skip): b.box(.39, .05, h, W, x + .2, y - .025, 0, .015, k=1)
        x += .4
    a = x0
    for e in sorted([*skip, (x1, x1)]):
        if e[0] - a > .1: b.box(e[0] - a, .11, .1, wood(c, 'x'), (a + e[0]) / 2, y - .055, h, .03); b.box(e[0] - a, .09, .24, wood(c, 'x'), (a + e[0]) / 2, y - .045, 0, .03)
        a = e[1]
def rays(p0, p1, w, c=0xffdca0, n=4, power=.12):
    """Мягкие лучи: полупрозрачные полотна с градиентом."""
    k = f'ray{c}{power}'; m = bpy.data.materials.new(k); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; tc = N.new('ShaderNodeUVMap'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs[0], sp.inputs[0])
    def curve(sock, kind): r = N.new('ShaderNodeValToRGB'); L.new(sock, r.inputs[0]); e = r.color_ramp.elements; e[0].color = (0, 0, 0, 1); e[1].color = (0, 0, 0, 1); q = r.color_ramp.elements.new(.5 if kind else .12); q.color = (1, 1, 1, 1); r.color_ramp.interpolation = 'EASE'; return r.outputs[0]
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(curve(sp.outputs['X'], 1), mu.inputs[0]); L.new(curve(sp.outputs['Y'], 0), mu.inputs[1]); m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = power; L.new(mu.outputs[0], m2.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*rgb(c), 1); L.new(m2.outputs[0], em.inputs[1]); tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], N['Material Output'].inputs[0]); m.cycles.emission_sampling = 'NONE'
    p0, p1 = V(p0), V(p1); d = p1 - p0; out = []
    for i in range(n):
        q = (i + .5) / n - .5; sd = V((0, 1, 0)) if abs(d.normalized().y) < .7 else V((1, 0, 0)); a = p0 + sd * q * w; e = p1 + sd * q * w * 1.3; u = sd * w / n * .75; me = bpy.data.meshes.new('ray'); me.from_pydata([a - u, a + u, e + u * 1.3, e - u * 1.3], [], [[0, 1, 2, 3]]); uv = me.uv_layers.new(); [setattr(uv.data[j], 'uv', z) for j, z in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
        me.materials.append(m); o = bpy.data.objects.new('ray', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; out.append(o)
    return out
class Motes:
    """Пылинки в луче света."""
    def __init__(s, n, lo, hi, c=0xffe9c0, size=.0045, power=3., seed=3):
        r = random.Random(seed); m = glow(c, power); s.o = [Build().add(g_ball(1, 6), m, S(size * r.uniform(.5, 1.5))).obj('mote') for _ in range(n)]; s.p = [[r.uniform(a, b) for a, b in zip(lo, hi)] + [r.random() * 6] for _ in range(n)]
        for o in s.o: o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; NEAR.append(o)
    def at(s, t, vis=True, k=1.):
        for o, (x, y, z, ph) in zip(s.o, s.p): o.location = (x + math.sin(t * .4 + ph) * .3 * k, y + math.cos(t * .33 + ph * 2) * .3 * k, z + math.sin(t * .27 + ph * 3) * .25 * k); show(o, vis)

# ================================================================= книга
def book(page_img=None):
    S_ = NS(); World(0xe0b98c, 0x8f98b8, .55); b = Build()
    for i in range(7): b.box(12, 1.5, .3, wood(0x8a5a34, 'x', .45), 0, -4 + i * 1.52, -.3, .03)
    b.obj('desk'); C = cloth(0x5b8494, .2); gold = metal(0xd9ac55, .3); W, H, TH = 3.1, 4.6, .5
    paper = paint(0xf4e6c8, .9, .06, 1.5, .05); b = Build(); b.box(W + .1, H + .16, .07, C, W / 2, 0, 0, .03); b.box(W - .04, H - .06, TH, paper, W / 2 - .01, 0, .07, .02)
    for i in range(14): b.box(W - .02, H - .04, .006, paint(0xdcc9a2, .9), W / 2, 0, .1 + i * .034, .002, k=1)
    b.add(g_tube([(0, -H / 2 - .08, .3), (0, H / 2 + .08, .3)], .33, 20), C); b.obj('block')
    S_.cover = empty('cover', (0, 0, TH + .1)); b = Build(); b.box(W + .1, H + .16, .08, C, W / 2, 0, 0, .03)
    for m_ in (.2, .28): 
        for q in (-1, 1): b.box(W - 2 * m_, .02, .012, gold, W / 2, q * (H / 2 - m_), .078, .004); b.box(.02, H - 2 * m_, .012, gold, W / 2 + q * (W / 2 - m_), 0, .078, .004)
    for qx in (-1, 1):
        for qy in (-1, 1): b.add(g_tube([(W / 2 + qx * (W / 2 - .42 - .16 * math.cos(a) * (1 - a / 9)), qy * (H / 2 - .5 - .16 * math.sin(a) * (1 - a / 9)), .085) for a in np.linspace(0, 7, 40)], .014, 6), gold)
    b.add(g_tube([(W / 2 + .3 * math.sin(a) ** 3, -1.3 + .28 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16, .088) for a in np.linspace(0, 2 * pi, 48)], .02, 8), gold); b.box(W - .1, H - .1, .02, paper, W / 2, 0, -.02, .005); b.obj('coverm', parent=S_.cover)
    for i, (s_, sz) in enumerate((('День,', .5), ('который', .42), ('изменил', .42), ('мою жизнь', .4))): text(s_, sz, paint(0xf2cf7a, .35, .1, 4.), (W / 2, 1.25 - i * .52, .085), (0, 0, 0), .012, font=SERIF, parent=S_.cover)
    if page_img:
        im = bpy.data.images.load(page_img); m = bpy.data.materials.new('art'); m.use_nodes = True; N = m.node_tree.nodes; tx = N.new('ShaderNodeTexImage'); tx.image = im; m.node_tree.links.new(tx.outputs[0], N['Principled BSDF'].inputs['Base Color']); m.node_tree.links.new(tx.outputs[0], N['Principled BSDF'].inputs['Emission Color']); N['Principled BSDF'].inputs['Emission Strength'].default_value = .45; N['Principled BSDF'].inputs['Roughness'].default_value = .9
        h = 3.9; w = h * 9 / 16; me = bpy.data.meshes.new('art'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [[0, 1, 2, 3]]); uv = me.uv_layers.new(); [setattr(uv.data[j], 'uv', z) for j, z in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = bpy.data.objects.new('art', me); bpy.context.scene.collection.objects.link(o); o.location = (W / 2, 0, TH + .078); S_.art = V((W / 2, 0, TH + .08)); S_.arth = h
    c, q = cup(); c.location = (4.3, 1.9, 0); c.scale = (2.6,) * 3; plant(-2.6, 2.6, 0, 1.6, 7, kind='flower')
    b = Build(); b.tube([(-1.6, -2.4, .08), (-1.1, -1.6, .1), (-.75, -.7, .16)], .035, paint(0xf3e9d6)); b.obj('quill')
    area(0xffd9a8, 520, (-3.5, 4.5, 6), (1, 0, 0), 2.); area(0xffe8cc, 260, (4, -5, 7), (1, 0, 0), 3.); S_.motes = Motes(40, (-3, -3, .8), (5, 3, 4)); return S_

# ================================================================= спальня
def bedroom():
    S_ = NS(); S_.world = World(0xf6dcb6, 0xaec2de, .8); BY, LX, RX = 5., -5.2, 6.7
    plank_floor(LX - .3, RX + .3, -7, BY + .3, [0xcfa678, 0xd8b084, 0xc49a6c], .6, 3.4).obj('floor')
    wp = plaster(0xd9cdb0); S_.back = wall_with_holes(LX - .3, RX + .3, 7.6, BY, wp, [(4.55, 6.15, -.01, 4.72)]); wainscot(S_.back, LX, RX, BY, 1.5, 0xf0e6d0, [(4.3, 6.4)])
    r = random.Random(8)
    for i in range(9):                                      # обои с веточками
        for j in range(6):
            x, z = LX + .5 + i * 1.3 + (j % 2) * .65, 2.1 + j * .95
            if 4.1 < x < 6.6 and z < 5.1: continue
            for k, q in ((-1, 0xb9bd92), (1, 0xb9bd92)): S_.back.add(g_ball(1, 8), paint(q, .9), T(x + k * .055, BY - .008, z + .05) @ R('Y', k * 38) @ S(.028, .005, .07))
            S_.back.add(g_ball(1, 10), paint(0xe0a596, .9), T(x, BY - .01, z + .17) @ S(.05, .006, .05)); S_.back.add(g_ball(1, 8), paint(0xf4dc9a, .9), T(x, BY - .014, z + .17) @ S(.018, .006, .018))
    S_.back.box(.16, .04, .24, enamel(0xf7efdf), 4.02, BY - .02, 2.45, .02); S_.back.box(.06, .06, .1, enamel(0xf7efdf), 4.02, BY - .05, 2.52, .015); S_.back.box(.24, .04, .24, enamel(0xf7efdf), 1.62, BY - .07, .5, .02); [S_.back.cyl(.02, .02, 0x3a2a20, m=T(1.62 + q * .045, BY - .1, .62) @ R('X', 90)) for q in (-1, 1)]
    S_.back = S_.back.obj('back')
    lw = wall_with_holes(-BY, 7, 7.6, 0, wp, [(-3.6, -1., 2.1, 5.6)]); wainscot(lw, -BY, 7, 0, 1.5, 0xf0e6d0); lo = lw.obj('left', (LX, 0, 0)); lo.rotation_euler.z = pi / 2; lo.scale.x = 1       # x' = −y… (см. поворот)
    lo.rotation_euler.z = pi / 2; W = Build(); window(W, -3.6, -1., 2.1, 5.6, .06, nx=2, nz=3); wo = W.obj('win', (LX, 0, 0)); wo.rotation_euler.z = pi / 2
    # после поворота на 90°: мир (x, y) = (LX − y', x'); проём по y от −3.6 до −1 → сдвигаем к кровати
    for o in (lo, wo): o.location.y = 4.6
    g = Build().box(.02, 2.6, 3.5, glass(), LX - .06, 2.3, 2.1, .002).obj('glass'); g.visible_shadow = False
    S_.cur = [curtain(y, LX + .32, 1.3, 6.1, 1.0, 0xe9b9a4, sd, 'y') for y, sd in ((.75, 1), (3.85, -1))]; Build().tube([(LX + .32, .5, 6.12), (LX + .32, 4.1, 6.12)], .05, wood(0x8a6038, 'y')).obj('rod')
    b = Build()
    for i in range(4): b.box(RX - LX + .6, .34, .36, wood(0x8f6640, 'x', .7), .7, -4 + i * 2.9, 7.1, .06)
    b.box(RX - LX + 1, 13, .1, plaster(0xf3e8d2), .7, -1, 7.5); b.obj('beams')
    out = Build(); out.box(.1, 30, 20, glow(0xffdcae, 1.1), LX - 16, 2, -4); [out.ball(r.uniform(2, 3.5), paint(q, .9, .15), LX - 11, y, -1.5) for y, q in ((-4, 0x9fb27a), (0, 0xb4c08a), (4, 0x8fa670), (8, 0xa9b880))]; o = out.obj('outside'); o.visible_diffuse = False; o.visible_shadow = False
    # кровать: каркас, матрас, подушки
    b = Build(); WZ, WX = wood(0xa06f42, 'z'), wood(0xa06f42, 'x'); cx = -1.6
    for x in (-1.42, 1.42):
        for y, h in ((4.7, 2.5), (.02, 1.45)): b.cyl(.1, h, WZ, cx + x, y, 0, .08); b.ball(.14, WZ, cx + x, y, h + .08)
        b.box(.1, 4.6, .34, wood(0xa06f42, 'y'), cx + x, 2.35, .45, .03)
    for y, h, a in ((4.7, 2.2, .55), (.02, 1.15, .3)):
        b.add(g_tube([(cx + q * 1.4, y, h + a * (1 - q * q)) for q in np.linspace(-1, 1, 17)], .085, 12), WX); [b.cyl(.042, h - .5 + a * (1 - q * q), WZ, cx + q * 1.4, y, .55) for q in np.linspace(-.82, .82, 7)]
    b.box(2.7, 4.5, .12, WX, cx, 2.35, .6); b.add(g_box(2.72, 4.5, .5, .16, 4), cloth(0xf6eedd, .05), T(cx, 2.36, .94)); b.obj('bed')
    def pillow(c, nm): c_ = Clay().ell((0, 0, 0), (.62, .36, .17), .05).ell((.4, .2, 0), (.2, .15, .1), .12).ell((-.4, .2, 0), (.2, .15, .1), .12).ell((.4, -.2, 0), (.2, .15, .1), .12).ell((-.4, -.2, 0), (.2, .15, .1), .12); return Build().add(c_.mesh(.03), cloth(c, .06)).obj(nm)
    S_.pillow = pillow(0xfbf4e6, 'pillow'); S_.pillow2 = pillow(0xe9c1ae, 'pillow2'); S_.pillow2.location = (cx - .75, 4.25, 1.4); S_.pillow2.rotation_euler = (.5, 0, .1)
    S_.blanket = Sheet(64, 60, cloth(0x9dbccb, .16), .07, name='blanket'); S_.cx = cx
    # тумбочка с ящиком, лампа, телефон
    b = Build(); nx, ny = .72, 4.25; N_ = wood(0xb07c4a, 'x'); b.box(1.05, .9, .98, N_, nx, ny, .2, .04); [b.cyl(.05, .24, WZ, nx + q * .42, ny + p * .34, 0) for q in (-1, 1) for p in (-1, 1)]; b.box(1.2, 1.02, .08, N_, nx, ny, 1.18, .03); b.box(.86, .05, .34, wood(0xc08d5a, 'x'), nx, ny - .47, .76, .03); b.box(.86, .05, .4, wood(0xc08d5a, 'x'), nx, ny - .47, .3, .03); [b.ball(.045, metal(0xc99a4a, .3), nx, ny - .53, z) for z in (.93, .5)]; b.obj('stand')
    b = Build(); b.add(g_lathe([(0, 0), (.17, 0), (.18, .03), (.05, .08), (.07, .2), (.04, .32), (.03, .46), (0, .46)], 28), enamel(0x7fa0a8)); b.add(g_lathe([(.27, .42), (.15, .78), (.14, .78), (.26, .42)], 32), paint(0xf6dfae, .8)); b.obj('lamp', (nx - .32, ny + .22, 1.26)); S_.top = 1.26; S_.nx, S_.ny = nx, ny
    S_.phone = Build().box(.17, .34, .025, 0x2c2a30, 0, 0, 0, .012).box(.15, .3, .004, glow(0xbfe0ee, .8), 0, 0, .024, .002).obj('phone')
    S_.clock = AlarmClock()
    # шкаф с двумя дверцами и вешалками
    w0, w1, yb = 1.95, 3.95, 4.96; wc = (w0 + w1) / 2; WW = wood(0x93b0a4, 'z', .6); S_.wback = Build().box(2., .06, 4.6, WW, wc, yb, .15, .01).obj('wback'); b = Build()
    for x in (w0, w1): b.box(.09, .95, 4.7, WW, x, yb - .5, .1, .02)
    for z in (.1, 4.72): b.box(2.12, 1.02, .12, wood(0x93b0a4, 'x', .6), wc, yb - .5, z, .03)
    b.box(2.3, 1.12, .14, wood(0x93b0a4, 'x', .6), wc, yb - .5, 4.84, .05); [b.ball(.1, WW, wc + q, yb - .85, .06) for q in (-.9, .9)]; b.cyl(.03, 1.9, metal(0xb9a27a), 0, 0, -.95, m=T(wc, yb - .5, 4.15) @ R('Y', 90)); b.box(1.9, .8, .06, WW, wc, yb - .5, .8, .01)
    for i, q in enumerate((0xd9a0a0, 0xe8cf9a, 0x9fb7c4)): b.box(.52, .6, .16, cloth(q), w0 + .42 + i * .6, yb - .5, .87 + 0, .06)
    b.obj('wardrobe'); S_.wd = []
    for sd, x in ((-1, w0), (1, w1)):
        o = empty('wdoor', (x, yb - .98, .22)); b = Build(); b.box(.97, .06, 4.44, WW, -sd * .49, 0, 0, .02); [b.box(.7, .09, h, WW, -sd * .49, 0, z, .04) for z, h in ((.2, 1.8), (2.2, 2.)) ]; b.add(capsule([(-sd * .88, -.08, 1.95), (-sd * .88, -.1, 2.1), (-sd * .88, -.08, 2.25)], .025), metal(0xc99a4a, .3)); b.obj('wd', parent=o); S_.wd.append((sd, o))
    def garment(c, tie=None, coat=True, L=1.45):
        g_ = empty('hanger'); k = Clay(); k.cone((-.0, 0, -.12), (.0, 0, -L), .16, .2, .1).cone((-.06, 0, -.1), (-.06, .33, -.2), .075, .07, .08).cone((-.06, 0, -.1), (-.06, -.33, -.2), .075, .07, .08); [k.cone((0, q * .36, -.22), (.0, q * .44, -1.15), .075, .055, .05) for q in (-1, 1)]; k.wrinkle(lambda P: .012 * np.sin(P[:, 1] * 24 + np.sin(P[:, 2] * 6)))
        m_ = k.mesh(.028); b = Build(); b.add(m_, cloth(c, .14), S(.42, 1, 1)); b.tube([(0, -.38, -.17), (0, 0, -.05), (0, .38, -.17)], .022, wood(0xc99a62, 'y'), n=8); b.tube([(0, 0, -.05), (0, 0, .04), (.0, .05, .08), (0, .02, .13), (0, -.03, .1)], .01, metal(), n=6); b.obj('garment', parent=g_); return g_
    S_.hang = [garment(c, L=l) for c, l in ((0xb5654a, 1.3), (0xe8d9b8, 1.5), (0x55657f, 1.4), (0x7f9f8a, 1.35), (0x8a6a4c, 1.6), (0xc9a0a8, 1.3))]; S_.wc, S_.wy = wc, yb - .5
    S_.shirt = Sheet(26, 22, cloth(0xf4efe2, .06), .03, name='dropshirt')
    # дверь, вид за дверью, крючки с ключами, полка
    S_.door = Door(5.35, BY + .05, 1.6, 4.7, 0x7f9fa6, hinge=1); o = Build().box(9, .1, 8, glow(0xffe8c0, .9), 5.35, BY + 5, -.2).obj('hall'); o.visible_diffuse = False; Build().box(4, 5, .1, stone(0xc9bda4), 5.35, BY + 2.7, -.1).obj('step'); plant(6.2, BY + 1.6, 0, 1.6, 12, kind='flower')
    b = Build(); b.box(.5, .07, .16, WX, 4.18, BY - .04, 3.22, .03); [b.tube([(4.18 + q, BY - .07, 3.32), (4.18 + q, BY - .16, 3.27), (4.18 + q, BY - .17, 3.35)], .014, metal(0xc99a4a, .3), n=6) for q in (-.13, .13)]; b.obj('hooks')
    S_.keys = empty('keys'); b = Build(); b.add(g_torus(.05, .008, 20, 6), metal(0xd9b060, .3), R('X', 90)); [b.box(.03, .008, .2, metal(0xd9b060, .3), q * .035, 0, -.27, .004, m=R('Y', q * 16)) for q in (-1, 0, 1)]; b.ball(.035, 0xd98a6f, .06, -.01, -.13); b.obj('k', parent=S_.keys); S_.hook = V((4.31, BY - .16, 3.24))
    rw = wall_with_holes(-7, BY, 7.6, 0, wp); wainscot(rw, -7, BY, 0, 1.5, 0xf0e6d0); ro = rw.obj('right', (RX, 0, 0)); ro.rotation_euler.z = -pi / 2; ro.location.y = 0; ro.scale.x = -1 if False else 1
    # стул с одеждой, тапочки, ковёр, картины, книги, растение
    b = Build(); CH = wood(0xa06f42, 'z'); qx, qy = -4.2, -.9
    for x in (-.4, .4):
        for y in (-.38, .38): b.cyl(.045, 1., CH, qx + x, qy + y, 0)
        b.cyl(.045, 1.35, CH, qx + x, qy + .4, 1.)
    b.box(.95, .9, .08, WX, qx, qy, 1., .03); [b.box(.8, .05, .16, WX, qx, qy + .4, z, .03) for z in (1.5, 1.85, 2.2)]; b.obj('chair')
    c1 = Sheet(20, 26, cloth(0xb5654a, .15), .035, name='sweater'); c1.set(lambda u, v: (qx - .36 + u * .72 + np.sin(v * 9) * .02, qy + .4 + np.where(v < .5, -.06, .07) * np.minimum(1, np.abs(v - .5) * 12) + np.sin(u * 14 + v * 4) * .025, 2.42 - np.abs(v - .5) * 1.7))
    S_.slip = []
    for i, (x, y, a) in enumerate(((.55, .7, 20), (.95, .45, -35))): o = Build().add(Clay().ell((0, 0, .03), (.1, .26, .035), .02).ell((0, .1, .08), (.105, .15, .07), .03).mesh(.018, clip=lambda P: .0 - P[:, 2]), cloth(0x9fb7c4, .1)).obj('slipper', (x, y, 0)); o.rotation_euler.z = math.radians(a)
    b = Build(); b.add(g_lathe([(0, 0), (1.9, 0), (1.93, .03), (1.9, .05), (0, .05)], 60), cloth(0xe3b8a0, .15), T(2.1, .9, 0)); [b.add(g_torus(q, .035, 60, 6), cloth(c), T(2.1, .9, .045) @ S(1, 1, .5)) for q, c in ((1.8, 0xf4e6cc), (1.35, 0x9dbccb), (.9, 0xf4e6cc), (.45, 0xb5654a))]; b.obj('rug')
    frame(-1.6, BY - .05, 3.7, 1.5, 1.05, (0xbfd4de, [(-.4, .3, .5, 0x9fb27a), (.35, .22, .45, 0x86a06a), (.3, .75, .13, 0xf4d58a)])); frame(.75, BY - .05, 3.3, .7, .9, (0xf0dcc0, [(0, .45, .24, 0xd98f8f), (.02, .45, .1, 0xf4d58a)]))
    b = Build(); b.box(1.5, .36, .07, WX, -3.9, BY - .2, 3.3, .02); books(b, -4.55, BY - .2, 3.37, 7, 3); b.obj('shelf'); plant(-3.35, BY - .22, 3.37, .5, 5, kind='leaf'); plant(-4.5, 4.3, 0, 1.7, 9); o = Build(); books(o, 0, 0, 0, 3, 5, m=R('Y', 90)); o.obj('bookpile', (-3.9, .2, .3))
    S_.sun = sun(0xffc98a, 4.2, (1, -.12, -.52), 3.); area(0xffdfba, 330, (4.5, -5.5, 6), (0, 2.5, 1.2), 4.); area(0xa9c4e8, 40, (-4.5, -5, 4), (0, 2, 2), 3.); S_.rays = rays((LX + .1, 2.3, 4.4), (1.2, 1.4, .4), 2.2, power=.09); S_.motes = Motes(46, (-4.5, 0, .8), (2, 3.6, 4.5)); return S_
def blanket(S_, k, body=1., breath=0., bx=-.95):
    """k — насколько одеяло сползло на пол; body — тело под ним."""
    cx = S_.cx
    def f(u, v):
        x = cx + (u - .5) * 3.7 + k * 1.15 * (.55 + .45 * v); y = -.05 + v * 3.3 - k * .9 * u; dx = np.abs(x - cx) - 1.42; over = np.maximum(0, dx)
        X = np.where(dx > 0, cx + np.sign(x - cx) * (1.44 + np.minimum(over, .1) + .03 * np.sin(y * 9)), x); fl = np.maximum(0, over - 1.1); X = X + np.sign(x - cx) * fl; Z = 1.22 - np.minimum(over, 1.16) * .99 + .02
        b_ = body * np.exp(-(np.abs(x - bx) / .5) ** 2.6) * (1 / (1 + np.exp((y - 2.75) * 14))) * (.45 + .1 / (1 + np.exp((y - 2.1) * 9)) + .1 * np.exp(-((y - 1.25) / .4) ** 2) + .1 * np.exp(-((y - .15) / .35) ** 2) + breath * .02 * np.exp(-((y - 2.3) / .4) ** 2)); fo = .035 * np.sin(x * 7 + y * 5 + np.sin(y * 3) * 2) + .02 * np.sin(y * 13 - x * 4) + .03 * np.sin(x * 3 - y * 8)
        Z = Z + np.where(dx < 0, b_, b_ * .3) + fo * (1 + k) * np.where(dx < 0, 1, .4); Z = np.maximum(Z, .05 + .03 * np.sin(x * 9 + y * 7)); y = y + np.where(dx > 0, .05 * np.sin(over * 8 + y * 6), 0); Z = Z + .07 * np.exp(-((v - .97) / .03) ** 2); return X, y, Z
    S_.blanket.set(f, (round(k, 3), round(body, 3), round(breath, 2), round(bx, 3)))

# ================================================================= ванная
def bathroom():
    S_ = NS(); World(0xf6e2c4, 0xb4cfe0, .5); BY, LX, RX = 3., -3.6, 3.8; tc = [enamel(c) for c in (0xbfd8d6, 0xc9dfdc, 0xb4d0cf)]; r = random.Random(3); wp = plaster(0xf3e6cf)
    b = Build()
    for i in range(10):
        for j in range(12): b.box(.785, .785, .1, enamel(0xf4ecdc if (i + j) % 2 else 0x9fbfc4), LX + .4 + i * .8, -5.6 + j * .8, -.1, .02, k=1)
    b.box(12, 12, .1, stone(0xcfc4ae), 0, 0, -.16); b.obj('floor')
    def tiled(x0, x1, h=2.9, skip=None):
        b = Build(); n = round((x1 - x0) / .42)
        for i in range(n):
            for j in range(round(h / .42)): b.box(.41, .05, .41, r.choice(tc), x0 + (i + .5) * .42, -.025, j * .42, .018, k=1)
        b.box(x1 - x0, .03, h, paint(0xe8e0cc, .9), (x0 + x1) / 2, 0.0, 0); b.box(x1 - x0, .1, .12, enamel(0x7fa8b0), (x0 + x1) / 2, -.04, h, .03); b.box(x1 - x0 + .3, .2, 7, wp, (x0 + x1) / 2, .11, 0, .01); return b
    S_.back = tiled(LX, RX, 2.52).obj('back', (0, BY, 0)); o = tiled(-7, 6, 2.52).obj('left', (LX, 0, 0)); o.rotation_euler.z = pi / 2; S_.front = tiled(LX, RX, 2.52); S_.front.box(1.6, .1, 4.6, wood(0x8fb0a8, 'z'), 1.6, -.1, 0, .03).add(capsule([(1., -.2, 2.1), (1.25, -.24, 2.1)], .035), metal(0xc99a4a, .3)).box(.16, .04, .24, enamel(0xf7efdf), .5, -.1, 2.7, .02); S_.front = S_.front.obj('front', (0, -4.6, 0)); S_.front.rotation_euler.z = pi
    # тумба, раковина, кран
    V_ = wood(0xe6d3ae, 'z', .55); b = Build(); b.box(1.9, .95, 1.62, V_, 0, BY - .55, .12, .05); [b.box(.8, .05, 1.2, V_, q * .44, BY - 1.04, .32, .04) for q in (-1, 1)]; [b.ball(.04, metal(0xc99a4a, .3), q * .1, BY - 1.1, 1.0) for q in (-1, 1)]; ST = enamel(0xfaf4e6); b.box(2.05, 1.08, .12, ST, 0, BY - .56, 1.74, .05)
    b.add(g_lathe([(.0, -.02), (.2, .0), (.37, .1), (.42, .2), (.46, .22), (.47, .19), (.42, .1), (.26, -.0)], 44), ST, T(0, BY - .62, 1.86) @ S(1.15, .85, 1)); b.cyl(.05, .015, metal(), 0, BY - .62, 1.855); S_.sy = BY - .62
    ch = metal(0xe8dcc0, .1); b.cyl(.055, .3, ch, 0, BY - .16, 1.86); b.add(g_tube([(0, BY - .16, 2.12), (0, BY - .17, 2.38), (0, BY - .28, 2.5), (0, BY - .46, 2.5), (0, BY - .56, 2.42), (0, BY - .58, 2.33)], .042, 14), ch); b.cyl(.05, .03, ch, 0, BY - .58, 2.31); S_.spout = V((0, BY - .58, 2.31)); [b.cyl(.05, .14, ch, q * .3, BY - .18, 1.86) for q in (-1, 1)]; b.obj('vanity')
    S_.tap = []
    for q in (-1, 1): o = empty('tap', (q * .3, BY - .18, 2.02)); t_ = Build().cyl(.045, .05, ch); [t_.add(capsule([(0, 0, .05), (.11 * math.cos(a), .11 * math.sin(a), .055)], .02), ch) for a in np.arange(4) * pi / 2]; t_.cyl(.03, .02, enamel(0xc9705a if q < 0 else 0x6f94b0), 0, 0, .065); t_.obj('t', parent=o); S_.tap.append(o)
    S_.stream = Build().add(g_lathe([(.018, 0), (.024, .2), (.02, .43), (.026, .5)], 12), water()).obj('stream', (0, BY - .58, 1.82)); S_.drops = Drops(14, water(), (.012, .022)); S_.drip = Build().add(g_lathe([(0, -.03), (.022, -.012), (.022, .008), (.008, .035), (0, .05)], 14), water()).obj('drip'); r2 = random.Random(6); b = Build(); [b.ball(r2.uniform(.012, .03), water(), r2.uniform(-.85, .85), BY - r2.uniform(.12, 1.0), 1.862, sc=(1, 1, .4), n=10) for _ in range(26)]; b.obj('wet')
    # зеркало (настоящее отражение)
    mz = 3.55; b = Build(); b.add(g_lathe([(0, 0), (1., 0), (1., .02), (0, .02)], 60), mirror(), T(0, BY - .06, mz) @ R('X', 90) @ S(.82, 1.0, 1)); b.add(g_tube([(.86 * math.cos(a), BY - .09, mz + 1.05 * math.sin(a)) for a in np.linspace(0, 2 * pi, 60, endpoint=False)], .075, 12, closed=True), wood(0xb98a52, 'x')); [b.ball(.09, wood(0xb98a52, 'x'), .86 * math.cos(a), BY - .13, mz + 1.05 * math.sin(a)) for a in (pi / 2, -pi / 2)]; S_.mirror = b.obj('mirror')
    b = Build()
    for q in (-1, 1): b.tube([(q * 1.25, BY - .05, 3.7), (q * 1.25, BY - .2, 3.72), (q * 1.25, BY - .24, 3.85)], .025, metal(0xc99a4a, .3)); b.ball(.14, glow(0xffe2ac, 2.2), q * 1.25, BY - .24, 4.02)
    S_.sconce = b.obj('sconce')
    # стакан, паста, щётка со щетинками
    b = Build(); b.add(g_lathe([(0, 0), (.09, 0), (.1, .24), (.092, .24), (.083, .015), (0, .015)], 24), enamel(0xe9b9a4)); b.obj('glasscup', (-.72, BY - .3, 1.86)); b = Build().box(.26, .16, .07, 0xf2c4c0, 0, 0, 0, .035).ball(.03, 0xffffff, .05, 0, .07); b.obj('soap', (.74, BY - .3, 1.86))
    S_.paste = empty('paste'); b = Build(); P, N, F = g_box(.13, .5, .1, .045, 4); P = P.copy(); q = (P[:, 1] / .5 + .5); P[:, 2] *= .25 + .75 * q; P[:, 0] *= 1.15 - .3 * q; b.add((P, N, F), paint(0xf4efe2, .4)); b.box(.12, .2, .002, 0x6fa3b0, 0, 0, .045, .001); b.cyl(.03, .05, 0xf4efe2, m=T(0, .25, 0) @ R('X', -90)); b.obj('tube', parent=S_.paste); S_.cap = Build().cyl(.036, .06, 0xd98a6f, b=.01).obj('cap')
    S_.brush = empty('brush'); b = Build(); b.add(capsule([(0, -.42, 0), (0, -.1, .012), (0, .15, 0), (0, .32, .01)], .021, flat=.7), enamel(0x6fa3b0)); [b.add(g_cyl(.0065, .07, .005, .001, 5), paint(0xfbf6ea if (i + j) % 3 else 0xe9a0a0), T((i - 1.5) * .0125, .2 + j * .016, .012)) for i in range(4) for j in range(9)]; b.obj('b', parent=S_.brush); S_.blob = Build().tube([(0, .2, .09), (.006, .24, .098), (-.004, .29, .093), (0, .32, .1)], .017, 0xf4fbfa, n=8).obj('blob', parent=S_.brush)
    # ванна, полотенце, полка, коврик, уточка, окно
    b = Build(); c_ = Clay().ell((0, 0, .85), (.85, 1.55, .85), .05); m_ = c_.mesh(.05, clip=lambda P: np.maximum(P[:, 2] - 1.35, 0 - ((P[:, 0] / .74) ** 2 + (P[:, 1] / 1.42) ** 2 + ((P[:, 2] - .95) / .75) ** 2 - 1) * .5 * 0 - 1)); b.add(m_, ST); b.add(g_tube([(.7 * math.cos(a), 1.27 * math.sin(a), 1.36) for a in np.linspace(0, 2 * pi, 50, endpoint=False)], .08, 12, closed=True), ST); b.add(g_lathe([(0, 0), (1, 0), (1, .02), (0, .02)], 40), paint(0xbfdde4, .1, .1, coat=1), T(0, 0, 1.22) @ S(.68, 1.24, 1)); [b.ball(r.uniform(.08, .17), 0xffffff, r.uniform(-.4, .4), r.uniform(-.9, .6), 1.26, n=14) for _ in range(22)]; [b.ball(.13, metal(0xc99a4a, .3), x, y, .1) for x in (-.5, .5) for y in (-1, 1)]; b.obj('tub', (-2.6, .1, 0))
    b = Build(); b.ball(.14, 0xf4cf5a, sc=(1, 1.25, .8)).ball(.09, 0xf4cf5a, 0, -.1, .15).box(.07, .08, .03, 0xe88a3c, 0, -.2, .12, .012); b.obj('duck', (-2.3, .85, 1.38))
    tw = Sheet(20, 20, cloth(0xe9b9a4, .1), .05, name='towel'); tw.set(lambda u, v: (1.55 + u * .75 + .02 * np.sin(v * 8), BY - .17 - .05 * np.sin(u * 13) * (1 - v) - .02, 1.75 + v * 1.45)); b = Build(); b.tube([(1.4, BY - .06, 3.2), (1.4, BY - .18, 3.2), (2.45, BY - .18, 3.2), (2.45, BY - .06, 3.2)], .03, metal(0xc99a4a, .3)); b.obj('rail')
    b = Build(); b.box(1.5, .4, .07, wood(0xb98a52, 'x'), -2.4, BY - .2, 3.3, .02); b.obj('shelf'); [Build().add(g_lathe([(0, 0), (.1, 0), (.11, h * .7), (.05, h * .85), (.05, h), (0, h)], 20), paint(c, .2, .1, coat=.6)).obj('jar', (x, BY - .2, 3.37)) for x, c, h in ((-2.95, 0xc9908a, .4), (-2.7, 0x8fb0a0, .5), (-2.45, 0xe8c56a, .34))]; plant(-2.0, BY - .22, 3.37, .55, 4)
    b = Build(); b.add(g_box(1.5, .95, .07, .03, 2), cloth(0xe9c1ae, .15), T(0, 1.35, .03)); [b.tube([(q * .75, .9 + i * .1, .03), (q * .85, .9 + i * .1, .02)], .012, 0xf4e6cc, n=5) for q in (-1, 1) for i in range(10)]; b.obj('mat')
    area(0xffe6c0, 150, (3.4, -1.8, 5.5), (0, 2, 2), 2.5); area(0xcfe4f4, 60, (-3, -3, 5), (0, 2, 2), 3.); area(0xffe9d2, 45, (.3, 2.75, 5.6), (0, 1.1, 3.3), 1.2); sun(0xffe2b4, 1.7, (-.75, .8, -.75), 4.); S_.motes = Motes(18, (-2, 0, 2), (2, 2.5, 4.5)); return S_

# ================================================================= улица
def street(opposite=False, detail=True):
    S_ = NS(); S_.world = World(0xdfe4e6, 0x9fb2c4, .8); r = random.Random(5); b = Build(); st = [stone(c) for c in (0xbfb2a0, 0xb2a592, 0xcabfae, 0xa99c8b)]
    for i in range(88):                                       # брусчатка дороги и плиты тротуара
        for j in range(11): b.add(g_box(.56, .46, .16, .07, 2), r.choice(st), T(-20 + i * .58 + (j % 2) * .29, -4.6 + j * .5, -.14 + r.uniform(-.012, .012)) @ R('Z', r.uniform(-4, 4)))
    b.box(90, 40, .1, stone(0x8f8474), 10, 0, -.24); lt = [stone(c) for c in (0xd6c9b2, 0xcdbfa6, 0xdfd3bd)]
    for i in range(36):
        for j in range(3): b.box(1.43, 1.42, .14, r.choice(lt), -20 + i * 1.45, 1.75 + j * 1.44, 0, .04, k=1)
        b.box(1.43, .3, .2, st[i % 4], -20 + i * 1.45, .88, -.05, .05, k=1)
    if opposite: b.box(60, 4.5, .15, lt[0], 8, -7.2, -.02, .05)
    b.obj('ground'); S_.gz = .14
    def shop(cx=1.7):
        def f(b):
            T_ = wood(0x5f7f78, 'z'); X = wood(0x5f7f78, 'x'); b.box(4.2, .2, 2.95, T_, -1.35, -.03, .05, .04); b.box(3.7, .1, 1.75, glow(0xffdc9c, 1.), -1.35, -.12, .85, .01); [b.box(.09, .16, 1.75, T_, -3.2 + i * 1.23, -.14, .85, .02) for i in range(4)]; b.box(3.8, .16, .09, X, -1.35, -.14, 2.0, .02); [b.box(1.05, .12, .5, X, -2.6 + i * 1.23, -.12, .2, .04) for i in range(3)]
            for i in range(5): b.add(g_lathe([(0, 0), (.1, 0), (.13, .16), (0, .16)], 14), enamel([0xf4ead6, 0xd98a6f, 0x7fa0a8][i % 3]), T(-2.9 + i * .75, -.22, .86))
            cols = [cloth(0xd98a6f, .1), cloth(0xf6ead2, .06)]
            for i in range(12): b.add(g_box(.36, 1.25, .05, .02, 1), cols[i % 2], T(-3.3 + i * .355, -.72, 3.2) @ R('X', 24)); b.add(g_cyl(.178, .05, None, .015, 18), cols[i % 2], T(-3.3 + i * .355, -1.31, 2.93) @ R('X', 90))
        return f
    H = [(-15.5, 5.2, 7.8, 0xe9d3b0, 0xa86a50), (-9.8, 5.6, 6.6, 0xd9b7a4, 0x8f6a5a), (-3.9, 5.4, 8.4, 0xf0dfba, 0xb8694c), (2.6, 6.4, 6.8, 0xf4e3c4, 0x9a5f4a), (9.2, 5.6, 8., 0xc4d0c4, 0xb0705a), (15., 5., 6.6, 0xecc9b0, 0x8f6a5a), (20.6, 5.4, 8.6, 0xe6d8b8, 0xb8694c), (26.5, 5.4, 7.2, 0xd4c4d0, 0xa86a50), (32.5, 5.6, 8.2, 0xf0dcb8, 0x9a5f4a)]
    for i, (x, w, h, c, rf) in enumerate(H): house(x, 6.2, w, h, c, 11 + i, 0, rf, shop=shop() if i == 3 else None)
    S_.door = Door(4.55, 6.12, 1.25, 2.95, 0x5f7f78, glassy=True, hinge=1); S_.door.o.location.z = .16; Build().box(1.25, .1, 2.9, glow(0xffdc9c, .8), 4.55, 6.3, .15).obj('inside'); b = Build(); b.box(2., .75, .16, st[2], 4.55, 5.8, .0, .05); b.obj('stoop')
    b = Build(); b.box(3.6, .14, .62, wood(0x4f6a64, 'x'), 1.6, 5.72, 3.62, .06); b.obj('signboard'); text('Кофейня', .5, metal(0xe6bf6a, .35), (1.6, 5.63, 3.92), depth=.02, font=SERIF); b = Build(); b.tube([(5.6, 5.9, 3.6), (5.6, 5., 3.7)], .03, 0x3a3a3a); b.cyl(.4, .07, wood(0x9a6b3c, 'x'), m=T(5.6, 5.1, 3.1) @ R('Y', 90)); b.tube([(5.6, 5.1, 3.7), (5.6, 5.1, 3.5)], .012, 0x3a3a3a); b.obj('hangsign')
    if opposite:
        for i, (x, w, h, c, rf) in enumerate(((-6, 5.4, 7, 0xe6cdb0, 0xa86a50), (.2, 5.8, 8.2, 0xd8c0b8, 0x9a5f4a), (6.6, 5.6, 6.8, 0xf0dfba, 0xb8694c), (12.8, 5.4, 8.4, 0xc9d2c0, 0x8f6a5a), (18.8, 5.6, 7, 0xeccdb4, 0xb0705a), (25, 5.6, 8.2, 0xe6d8b8, 0xa86a50), (31.5, 5.6, 7.4, 0xd4c4d0, 0x9a5f4a))): house(x, -9.6, w, h, c, 41 + i, pi, rf)
    S_.trees = [tree(x, 1.4, .1, s, 60 + i, up=2.1) for i, (x, s) in enumerate(((-12, 1.15), (-5.6, 1.), (8.2, 1.1), (14.5, 1.2), (21, 1.05), (27, 1.2))) if not (opposite and x in (8.2, 14.5))]
    if opposite: [tree(x, -5.6, .1, 1.1, 70 + i) for i, x in enumerate((3, 10, 17, 24, 30))]
    b = Build()                                               # фонари, скамейка, знак, ящики
    for x in ((-8.6, -1.2, 23.5) if opposite else (-8.6, -1.2, 6.3, 12, 18)): b.cyl(.13, .3, 0x4a5550, x, 1.35, .1, .09); b.cyl(.05, 3.4, 0x4a5550, x, 1.35, .3); b.tube([(x, 1.35, 3.6), (x + .2, 1.35, 3.95), (x + .45, 1.35, 3.9)], .03, 0x4a5550); b.add(g_lathe([(.06, 0), (.15, .1), (.17, .34), (.12, .36), (0, .52)], 8), glow(0xffe2a4, 1.3), T(x + .45, 1.35, 3.4)); b.add(g_lathe([(.2, 0), (0, .2)], 8), _m(0x4a5550), T(x + .45, 1.35, 3.76))
    for z, y in ((.75, 0), (.75, .2), (1.05, .36), (1.3, .4)): b.box(1.9, .15 if z < 1 else .05, .05 if z < 1 else .15, wood(0xa8743f, 'x'), -7, 5.2 + y, z, .015)
    [b.box(.08, .5, .7, 0x4a5550, -7 + q, 5.35, .1, .03) for q in (-.8, .8)]; b.cyl(.04, 2.9, metal(0xb9b9b0, .4), -9.9, 1.25, .1); b.add(g_cyl(.34, .04, None, .01, 32), enamel(0x5f86a8), T(-9.9, 1.2, 2.75) @ R('X', 90)); b.add(g_box(.36, .02, .09, .02, 1), _m(0xffffff), T(-9.9, 1.15, 2.78)); b.add(capsule([(-9.8, 1.15, 2.88), (-9.73, 1.15, 2.78), (-9.8, 1.15, 2.68)], .035), _m(0xffffff)); b.obj('furniture')
    [plant(x, y, .12, s, 80 + i, kind='flower') for i, (x, y, s) in enumerate(((-.7, 5.6, 1.3), (5.75, 5.7, 1.4), (-5.2, 5.6, 1.2), (7.2, 5.6, 1.3), (11.8, 5.6, 1.3)))]
    # лужа, капли, холмы, облака, солнце
    S_.pud = V((1.9, 2.7, .15)); S_.puddle = Sheet(44, 44, paint(0x6f8494, .02, .1, 1., coat=1.), 0, name='puddle'); S_.splash = Drops(46, water(), (.018, .045), 2); S_.splash2 = Drops(60, water(), (.02, .05), 9)
    b = Build(); [b.ball(1, paint(c, .95, .15, .08), x, y, z, sc=(sx, sx * .7, sz), n=36) for x, y, z, sx, sz, c in ((-30, 60, -4, 30, 14, 0x9fb488), (10, 75, -5, 36, 19, 0x8fa9a0), (45, 62, -4, 30, 13, 0xa9ba8a), (75, 10, -5, 28, 12, 0x9fb488), (85, -22, -5, 26, 15, 0x8fa9a0))]; b.obj('hills')
    cm = paint(0xffffff, 1., .04, .3); S_.clouds = []
    for i in range(9): b = Build(); [b.ball(r.uniform(1.6, 3.2), cm, k * 2.2 - 5, r.uniform(-1, 1), r.uniform(-.3, .9), sc=(1.2, 1, .7), n=18) for k in range(5)]; o = b.obj('cloud', (-45 + i * 15 + r.uniform(-4, 4), 55 + r.uniform(0, 15), 20 + r.uniform(0, 14))); o.visible_shadow = False; S_.clouds.append((o, o.location.x))
    S_.leaves = []; [S_.leaves.append((Build().add(g_ball(1, 8), paint(r.choice([0xd9a24a, 0xc97a4a, 0x9fae5a, 0xe0bf6a]), .8), S(.1, .07, .012)).obj('leaf'), r.random() * 16, r.uniform(.3, 4.2), r.uniform(1.2, 5.6), r.random() * 6, r.uniform(4, 7))) for _ in range(34)]
    S_.smoke = Steam(9, .5, 5); S_.smokep = (4.2, 9., 10.2); S_.car = car(0xd9a05a); S_.car2 = car(0x8fb0b8)
    S_.sun = sun(0xfff0dc, 1.2, (.3, .75, -.8), 8.); S_.sunball = Build().add(g_ball(1, 32), glow(0xffd890, 9.)).obj('sunball'); S_.sunball.visible_shadow = S_.sunball.visible_diffuse = False; return S_
def car(c):
    o = empty('car'); b = Build(); m = enamel(c); cr = enamel(0xf6ead2); k = Clay().ell((0, 0, .72), (1.75, .76, .42), .1).ell((.0, 0, .8), (1.3, .74, .36), .15).ell((1.05, 0, .8), (.68, .68, .34), .15).ell((-1.1, 0, .8), (.62, .68, .36), .15)
    for x in (-1.05, 1.05): [k.cut((x, y, .4), (.44, .3, .44), .04) for y in (-.75, .75)]
    b.add(k.mesh(.05), m); g = paint(0x9fc0cc, .06, .1, coat=1.); cab = lambda e: Clay().ell((-.12, 0, 1.15), (.92 + e, .64 + e, .62 + e), .02)
    b.add(cab(0.).mesh(.05), g); b.add(cab(.03).mesh(.045, clip=lambda P: 1.53 - P[:, 2]), cr); b.add(cab(.03).mesh(.045, clip=lambda P: np.abs(P[:, 0] + .15) - .055), cr); [b.add(cab(.025).mesh(.045, clip=lambda P, q=q: np.abs((P[:, 0] + .12) * q - .55 + (P[:, 2] - 1.15) * .35) - .05), cr) for q in (-1, 1)]
    b.tube([(-1.5, -.74, .78), (0, -.79, .8), (1.5, -.72, .78)], .025, cr); b.box(.16, .04, .035, metal(), .2, -.79, .92, .01); [b.ball(.13, glow(0xffeab8, 1.5), 1.68, y, .82) for y in (-.45, .45)]; b.tube([(1.78, -.6, .5), (1.9, 0, .48), (1.78, .6, .5)], .05, metal()); b.obj('body', parent=o); W = []
    for x in (-1.05, 1.05):
        for y in (-.68, .68): w = Build().add(g_torus(.29, .1, 30, 12), paint(0x2c2826, .8), R('X', 90)).cyl(.22, .12, metal(0xe6dcc8, .3), 0, 0, -.06, m=R('X', 90)); [w.cyl(.03, .14, 0xc9705a, .13 * math.cos(a), .13 * math.sin(a), -.07, m=R('X', 90)) for a in np.arange(5) * 1.257]; W.append(w.obj('wheel', (x, y, .4), parent=o))
    return o, W
def drive(cr, x, y, d=1, t=0., vis=True):
    o, W = cr; o.location = (x, y, .0 + math.sin(t * 13) * .012); o.rotation_euler.z = 0 if d > 0 else pi; show(o, vis)
    for w in W: w.rotation_euler.y = x / .39 * d
def puddle(S_, t, hits=()):
    """Лужа неровной формы; hits: [(время удара, сила)] — расходящиеся круги."""
    def f(u, v):
        a = u * 2 * pi; R0 = 1.05 * (1 + .12 * np.sin(a * 3 + 1) + .08 * np.sin(a * 5)); rr = v * R0; X, Y = np.cos(a) * rr * 1.15, np.sin(a) * rr * .68; z = .003 * np.sin(X * 14 + t * 2) * (1 - v)
        for h, k in hits:
            q = t - h
            if 0 < q < 2.5: d = np.hypot(X, Y); z = z + k * .07 * np.exp(-q * 2) * np.sin(d * 24 - q * 24) * np.exp(-((d - q * 1.3) / .4) ** 2) * (1 - v ** 6)
        return X + S_.pud.x, Y + S_.pud.y, S_.pud.z + z + .012 * (1 - v ** 8)
    S_.puddle.set(f, round(t, 3))
def weather(S_, k, t=0., wind=0., sunpos=None):
    """k: 0 — пасмурно, 1 — тёплое солнце / закат."""
    mx = lambda a, b: tuple(lerp(rgb(a), rgb(b), k)); S_.world.set(mx(0xe0e3e2, 0xffbd80), mx(0x9fb0c0, 0xc3b2d2), lerp(.85, .75, k)); S_.sun.data.energy = lerp(.7, 4.6, k); S_.sun.data.color = mx(0xe8eef4, 0xffc27a); S_.sun.data.angle = math.radians(lerp(20, 2.5, k)); show(S_.sunball, k > .3 and sunpos is not None)
    if sunpos: S_.sunball.location = sunpos; S_.sunball.scale = (3.2,) * 3; S_.sun.rotation_euler = (V((3, -.5, 0)) - V(sunpos)).to_track_quat('-Z', 'Y').to_euler()
    for o, x in S_.clouds: o.location.x = x + t * .3
    for i, tr in enumerate(S_.trees): tr.rotation_euler = (math.sin(t * 1.3 + i) * .01, (.05 + .03 * math.sin(t * 5 + i)) * wind + math.sin(t * 1.1 + i) * .008, 0)
    for o, x, y, z, ph, sp in S_.leaves:
        show(o, wind > .03); X = (x + t * sp) % 16 - 7; o.location = (S_.lx + X if hasattr(S_, 'lx') else X, y + math.sin(t * 2 + ph) * .4, z * .8 + math.sin(t * 3 + ph) * .4); o.rotation_euler = (t * 6 + ph, t * 4, t * 5)
    S_.smoke.at(t, S_.smokep, 3., .8, .16, (1.5 + wind * 2, 0))

# ================================================================= кофейня
def cafe():
    S_ = NS(); S_.world = World(0xf6e6cc, 0xccd8e0, 1.05); BY, LX, RX = 6., -5.6, 7.8; plank_floor(LX - .2, RX + .2, -8, BY + .2, [0xc2946a, 0xcca076, 0xb6875c], .6, 3.).obj('floor'); wp = plaster(0xeadfc6)
    b = wall_with_holes(LX - .3, RX + .3, 7.6, BY, wp, [(-4.4, -.4, 1.75, 5.9), (1.25, 2.95, -.01, 4.72)]); wainscot(b, LX, RX, BY, 1.6, 0x8fa99c, [(1.0, 3.2)]); window(b, -4.4, -.4, 1.75, 5.9, BY + .02, 0x7a5232, 4, 3); b.obj('back'); g = Build().box(4., .02, 4.15, glass(0xf4fbff, .92), -2.4, BY + .08, 1.75, .002).obj('glass'); g.visible_shadow = False
    b = wall_with_holes(-BY, 8, 7.6, 0, wp); wainscot(b, -BY, 8, 0, 1.6, 0x8fa99c); o = b.obj('left', (LX, 0, 0)); o.rotation_euler.z = pi / 2; b = wall_with_holes(-8, BY, 7.6, 0, wp); o = b.obj('right', (RX, 0, 0)); o.rotation_euler.z = -pi / 2; o.scale.x = 1; o.location.y = 0
    b = Build(); [b.box(RX - LX + .4, .34, .36, wood(0x7a5232, 'x', .7), 1.1, -5 + i * 2.8, 7.1, .06) for i in range(4)]; b.box(RX - LX + 1, 15, .1, plaster(0xf3e4c6), 1.1, -1, 7.5); b.obj('beams'); S_.cur = [curtain(x, BY - .28, 1.5, 6.3, .95, 0xd98f7f, sd) for x, sd in ((-4.75, 1), (-.05, -1))]
    S_.door = Door(2.1, BY + .05, 1.7, 4.7, 0x7a9a90, glassy=True, hinge=1); S_.bell = empty('bell', (2.4, BY - .35, 5.05)); Build().add(g_lathe([(.13, 0), (.1, .06), (.07, .15), (0, .18), (0, .17), (.06, .13), (.09, .05), (.12, 0)], 24), metal(0xd8b060, .22), T(0, 0, -.18)).ball(.03, metal(), 0, 0, -.2).obj('b', parent=S_.bell); Build().tube([(2.4, BY, 5.15), (2.4, BY - .35, 5.1)], .02, metal(0xc99a4a, .3)).obj('barm')
    # улица за окном
    [house(x, 13.5, w, h, c, 21 + i, 0, rf) for i, (x, w, h, c, rf) in enumerate(((-9.5, 5, 7., 0xf0dfba, 0xb8694c), (-3.6, 5.4, 6., 0xd9b7a4, 0x9a5f4a), (2.4, 5.2, 7.6, 0xc4d0c4, 0xa86a50), (8.4, 5.2, 6.4, 0xecc9b0, 0x8f6a5a)))]; b = Build(); b.box(40, 9, .1, stone(0xcfc2aa), 0, 10.6, -.1); b.box(80, .1, 40, glow(0xf4e6cf, 1.), 0, 40, -5); o = b.obj('out'); tree(-5.4, 10, 0, 1.2, 5); tree(5.2, 10.4, 0, 1.1, 6)
    # стойка, кофемашина, кофемолка, витрина, полки, меню
    b = Build(); cxx = 5.25; CZ = wood(0x8a6040, 'z'); b.box(1.0, 5.4, 2.1, CZ, cxx, 1.6, 0, .05); [b.box(.06, .8, 1.5, wood(0x9fb8a8, 'z'), cxx - .52, -.7 + i * .92, .32, .05) for i in range(6)]; b.box(1.3, 5.7, .13, wood(0xd9b27c, 'y', .62), cxx, 1.6, 2.1, .05); b.obj('counter'); S_.cz = 2.23; S_.cxx = cxx
    cr, br = metal(0xd9d0c0, .12), metal(0xc98f55, .22); b = Build(); b.box(.75, 1.35, .22, enamel(0xb5654a), 0, 0, .05, .07); b.box(.55, 1.3, .5, enamel(0xb5654a), .1, 0, .58, .12, k=3); b.box(.28, 1.2, .5, enamel(0x9a5440), .22, 0, .2, .05); b.box(.7, 1.36, .07, cr, 0.03, 0, 1.06, .03); b.add(g_lathe([(.22, 0), (.24, .1), (.18, .26), (.06, .34), (.05, .4), (0, .46)], 28), br, T(.08, 0, 1.12)); b.ball(.05, br, .08, 0, 1.6); b.box(.42, 1.1, .02, cr, -.2, 0, .27, .005)
    for q in (-.32, .32): b.cyl(.085, .12, cr, -.2, q, .55); b.cyl(.095, .06, br, -.2, q, .5); b.add(capsule([(-.28, q, .53), (-.55, q, .51)], .032), wood(0x4a2e1d, 'x')); b.tube([(-.2, q - .03, .5), (-.2, q - .03, .45)], .014, cr, n=6)
    for i in range(4): b.cyl(.032, .03, [enamel(0xf4ead6), enamel(0x7fa0a8), enamel(0xe8c56a), glow(0x9fe0a0, 1.5)][i], m=T(-.18, -.3 + i * .2, .85) @ R('Y', -90))
    b.cyl(.09, .03, 0xfbf3df, m=T(-.19, .52, .84) @ R('Y', -90)); [b.tube([(-.1, y, .75), (-.32, y * 1.02, .72), (-.34, y * 1.02, .4)], .016, cr, n=8) for y in (-.62, .62)]; b.obj('machine', (cxx + .05, 2.9, S_.cz)); S_.mach = V((cxx + .05, 2.9, S_.cz)); S_.nozzle = V((cxx - .15, 2.55, S_.cz + .45)); S_.btn = V((cxx - .16, 2.8, S_.cz + .85))
    S_.pour = Build().add(g_lathe([(.012, 0), (.014, .1), (.011, .2), (.014, .24)], 10), paint(0x5a3018, .08, coat=1.)).obj('pour')
    b = Build(); b.box(.32, .36, .55, enamel(0x7fa0a8), 0, 0, 0, .06); b.add(g_lathe([(.08, 0), (.2, .32), (.21, .34), (.19, .34), (.07, .02)], 24), glass(0xf6efe0, .85), T(0, 0, .55)); rr = random.Random(2); [b.ball(.028, paint(0x5a3820, .4), rr.gauss(0, .07), rr.gauss(0, .07), .66 + rr.random() * .16, sc=(1, .7, .6), n=8) for _ in range(70)]; b.cyl(.21, .03, wood(0x7a5232, 'x'), 0, 0, .89); b.obj('grinder', (cxx + .15, 3.95, S_.cz))
    b = Build(); b.box(.9, 1.5, .05, wood(0x8a6040, 'y'), 0, 0, 0, .02); b.box(.85, 1.45, .7, glass(0xf6fbff, .93), 0, 0, .05, .02); [b.box(.035, .035, .74, br, x, y, 0, .01) for x in (-.44, .44) for y in (-.74, .74)]; [b.box(.92, .04, .04, br, 0, y, .73, .01) for y in (-.74, .74)]; [b.box(.04, 1.52, .04, br, x, 0, .73, .01) for x in (-.44, .44)]
    for i in range(4):
        for j in range(2): b.add(g_torus(.09, .055, 20, 10) if (i + j) % 2 else g_ball(.12, 16), paint([0xd99a55, 0xc98048, 0xe9b87a, 0xd98f8f][i], .6, .25, 8.), T(-.2 + j * .4, -.5 + i * .34, .11) @ S(1, 1, .8))
    b.obj('vitrine', (cxx, -.1, S_.cz)); b = Build(); SW = wood(0x7a5232, 'y'); [b.box(.42, 4.6, .08, SW, RX - .24, 1.8, z, .02) for z in (3.1, 4.1, 5.1)]; rr = random.Random(12)
    for z in (3.18, 4.18, 5.18):
        y = -.2
        while y < 4: k = rr.random(); b.add(g_lathe([(0, 0), (.13, 0), (.15, .26), (.1, .3), (.1, .34), (0, .36)] if k < .5 else [(0, 0), (.08, 0), (.15, .22), (.14, .22), (0, .03)], 18), enamel(rr.choice([0xf4ead6, 0xd98a6f, 0x7fa0a8, 0xe8c56a, 0x9fb8a8, 0x6b4630])), T(RX - .25, y, z)); y += rr.uniform(.32, .48)
    b.obj('shelves'); b = Build(); b.box(.08, 2.7, 1.9, wood(0x7a5232, 'y'), 0, 0, 0, .04); b.box(.09, 2.5, 1.7, paint(0x35423c, .95, .15), -.01, 0, .1, .01); mo = b.obj('menu', (3.35, BY - .06, 3.4)); mo.rotation_euler.z = pi / 2; mo.location.x = 4.75
    for i, (s_, p) in enumerate((('Меню', ''), ('капучино', '220'), ('латте', '240'), ('какао', '190'), ('круассан', '150'))): text(s_, .3 if i == 0 else .22, paint(0xf6ead2, .9), (4.75 if i == 0 else 3.65, BY - .12, 4.98 - i * .32 - (.05 if i else 0)), depth=.002, align='CENTER' if i == 0 else 'LEFT', font=SERIF); p and text(p, .22, paint(0xe8c56a, .9), (5.85, BY - .12, 4.93 - i * .32), depth=.002, align='RIGHT', font=SERIF)
    # столики, стулья, лампы, растения, картины
    def table(x, y, r_=.72): b = Build(); b.add(g_lathe([(0, 0), (.38, 0), (.36, .06), (.08, .14), (.06, .9), (.1, 1.5), (.2, 1.66), (0, 1.66)], 28), wood(0x7a5232, 'z')); b.add(g_cyl(r_, .09, None, .03, 48), wood(0xc99a62, 'x', .32), T(0, 0, 1.66)); b.obj('table', (x, y, 0))
    def chair(x, y, a):
        b = Build(); W = wood(0x7a9a90, 'z'); b.add(g_cyl(.44, .08, None, .03, 32), wood(0xc99a62, 'x'), T(0, 0, 1.0)); b.add(g_ball(1, 24), cloth(0xd98f7f, .1), T(0, 0, 1.09) @ S(.38, .38, .055)); [b.tube([(q * .28, p * .28, 1.02), (q * .36, p * .38, 0)], .038, W, n=8) for q in (-1, 1) for p in (-1, 1)]
        b.add(g_tube([(.4 * math.sin(q), -.3 - .14 * math.cos(q), 1.04 + 1.25 * math.cos(q) ** .5 if abs(q) < 1.5 else 1.05) for q in np.linspace(-1.52, 1.52, 21)], .036, 10), W); [b.tube([(q, -.4, 1.05), (q * .9, -.43, 2.2 - abs(q) * .5)], .02, W, n=6) for q in (-.2, 0, .2)]; o = b.obj('chair', (x, y, 0)); o.rotation_euler.z = a; return o
    S_.tb = V((-2.4, 4.0, 1.75)); table(-2.4, 4.0); chair(-3.62, 4.0, -pi / 2); S_.her = chair(-1.18, 4.0, pi / 2); table(.6, -1.2); chair(-.5, -1.2, -pi / 2); chair(1.7, -1.2, pi / 2); table(-3.9, -.6); chair(-3.9, -1.7, 0); v_ = Build().add(g_lathe([(0, 0), (.07, 0), (.1, .1), (.05, .2), (.06, .24), (0, .24)], 20), enamel(0x7fa0a8)); [v_.tube([(0, 0, .2), (.05 * math.cos(a), .05 * math.sin(a), .45 + .05 * (i % 2))], .008, 0x6f925c, n=5).ball(.05, [0xf2b8b5, 0xf6e3b0, 0xffffff][i % 3], .06 * math.cos(a), .06 * math.sin(a), .5 + .05 * (i % 2)) for i, a in enumerate(np.arange(7) * .9)]; v_.obj('vase', (-2.4, 4.42, 1.75))
    for x, y in ((-2.4, 3.4), (1.2, 1.2), (5.1, .4), (5.1, 3.4)): b = Build(); b.tube([(0, 0, 0), (0, 0, 1.6)], .012, 0x3a2a20, n=6); b.add(g_lathe([(.4, 0), (.36, .1), (.16, .26), (.05, .34), (.0, .34)], 32), enamel(0x7a9a90)); b.ball(.11, glow(0xffdf9e, 5.), 0, 0, .03); b.obj('lamp', (x, y, 5.35)); point(0xffc67c, 42, (x, y, 5.15), .14)
    plant(-4.9, 5.2, 0, 2.1, 31); plant(.45, 5.4, 0, 1.8, 32); plant(3.45, 5.5, 0, 1.4, 33, kind='flower'); plant(-.8, BY - .25, 1.62, .55, 34, kind='flower'); frame(LX + .05, 2.2, 3., 1.2, 1.5, (0xf0dcc0, [(0, .8, .4, 0xd98f8f), (.2, .4, .3, 0x9fb27a)]), 'left'); frame(LX + .05, .4, 3.3, .9, .7, (0xbfd4de, [(0, .3, .3, 0xf4d58a)]), 'left')
    S_.sun = sun(0xffd6a0, 3.2, (.35, -.9, -.62), 3.); S_.key = area(0xffeedd, 300, (-1, -5, 6.2), (-1, 3, 2.2), 4.); area(0xffe6c4, 1500, (-1.5, 8.2, 9.5), (-1.5, 13.6, 3.), 5.); area(0xffe8cf, 260, (3, -3, 5), (5.5, 2, 2.5), 2.5); S_.rays = rays((-2.4, BY - .1, 5.2), (-.6, 1.4, .3), 3.4, power=.055); S_.motes = Motes(46, (-4.5, 1, 1), (3, 5.5, 5)); S_.steam = Steam(8, .11, 3); S_.msteam = Steam(9, .22, 4); S_.cup, S_.liq = cup(); S_.sauc = saucer(); S_.cap = Drops(40, paint(0x6b3c1c, .1, coat=1.), (.015, .035), 6)
    S_.napkin = Sheet(12, 12, cloth(0xfffaf0, .03), .012, name='napkin'); S_.stain = None; return S_
