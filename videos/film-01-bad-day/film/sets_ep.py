"""Декорации и предметы второй серии: кухня, ресторан, букет, телефон."""
from .stage import *
from . import town as tw
from .sets import wainscot, wall_with_holes

def kitchen(her=False, evening=False):
    """Маленькая кухня: окно с городом, шкафчики, стол."""
    S_ = sets.NS(); World(0xf6e2c4, 0xbcd3e6, .75); wp = plaster(0xf0d9d2 if her else 0xe4dcc4); CAB = wood(0xd98f86 if her else 0x7fa394, 'z', .55); BY = 3.2
    plank_floor(-5, 5, -7, BY + .2, [0xcfa678, 0xd8b084, 0xc49a6c], .6, 3.).obj('floor')
    b = wall_with_holes(-5, 5, 7.4, BY, wp, [(-1.9, 1.9, 2.55, 5.3)]); window(b, -1.9, 1.9, 2.55, 5.3, BY + .02, 0xf4ead6, 3, 2); b.obj('back')
    g = Build().box(3.8, .02, 2.75, glass(0xf4fbff, .94), 0, BY + .08, 2.55, .002).obj('glass'); g.visible_shadow = False
    for x, sd in ((-2.25, 1), (2.25, -1)): curtain(x, BY - .2, 2.2, 5.6, .75, 0xf6e3c2 if her else 0xd98f7f, sd)
    [house(x, 9.5, w, h, c, 40 + i, 0, rf) for i, (x, w, h, c, rf) in enumerate(((-4.2, 4., 4.6, 0xf0dfba, 0xb8694c), (.2, 4.2, 3.9, 0xd9b7a4, 0x9a5f4a), (4.6, 4., 5., 0xc4d0c4, 0xa86a50)))]; tree(-2.4, 7.4, 0, .9, 5); tree(2.6, 7.8, 0, 1., 6)
    o = Build().box(30, .1, 14, glow(0xffb37a if evening else 0xcfe6f6, 1.), 0, 14, -2).obj('sky'); o.visible_diffuse = False
    b = Build()
    for x in (-3.6, -2.3, 2.3, 3.6): b.box(1.25, .9, 1.5, CAB, x, BY - .5, 0, .04); b.box(1.0, .05, 1.1, CAB, x, BY - .97, .2, .04); b.ball(.045, metal(0xc99a4a, .3), x, BY - 1.03, 1.1)
    b.box(9., 1.05, .12, wood(0xd9b27c, 'x', .5), 0, BY - .52, 1.5, .03)
    for i in range(22):
        for j in range(3): b.box(.4, .03, .26, enamel(0xf4ecdc if (i + j) % 2 else (0xe9b9a4 if her else 0x9fbfc4)), -4.4 + i * .42, BY - .02, 1.66 + j * .28, .008) if abs(-4.4 + i * .42) > 2.0 else None
    b.box(2.2, .34, .07, wood(0x8a6040, 'x'), -3.5, BY - .18, 3.5, .02); b.box(2.2, .34, .07, wood(0x8a6040, 'x'), 3.5, BY - .18, 3.5, .02)
    r = random.Random(4 + her)
    for sx in (-4.3, -3.7, -3.1, 2.9, 3.5, 4.1): b.add(g_lathe([(0, 0), (.13, 0), (.15, .3), (.1, .34), (.1, .38), (0, .4)], 18), enamel(r.choice([0xf4ead6, 0xd98a6f, 0x7fa0a8, 0xe8c56a, 0x9fb8a8])), T(sx, BY - .18, 3.57))
    b.box(.8, .5, .55, enamel(0xd98a6f if her else 0x7fa0a8), -3., BY - .5, 1.62, .12); b.cyl(.2, .4, metal(0xd9d0c0, .15), 3., BY - .5, 1.62, .06); b.obj('cabinets')
    plant(3.9, BY - .5, 1.62, .55, 8, kind='flower'); plant(-4.2, BY - .5, 1.62, .6, 9); plant(.9, BY - .12, 2.6, .35, 12, kind='flower')
    # стол, стул, ковёр
    S_.tz = 1.66; b = Build(); W = wood(0xc99a62, 'x', .32); b.add(g_cyl(1.25, .09, None, .03, 56), W, T(0, .1, S_.tz - .09)); b.add(g_lathe([(0, 0), (.45, 0), (.4, .07), (.09, .2), (.07, 1.3), (.2, 1.57), (0, 1.57)], 28), wood(0x8a6040, 'z'), T(0, .1, 0)); b.obj('table')
    b = Build(); C = wood(0x9a6a44, 'z'); b.add(g_cyl(.46, .08, None, .03, 32), wood(0xc99a62, 'x'), T(0, 1.5, .96)); [b.tube([(q * .3, 1.5 + p * .3, 1.0), (q * .38, 1.5 + p * .4, 0)], .04, C, n=8) for q in (-1, 1) for p in (-1, 1)]; [b.tube([(q * .34, 1.86, 1.), (q * .3, 1.92, 2.35)], .04, C, n=8) for q in (-1, 1)]; b.box(.72, .08, .2, C, 0, 1.92, 2.1, .03); b.obj('chair')
    frame(-3.2, BY - .04, 4.5, 1.1, .8, (0xbfd4de, [(-.2, .3, .4, 0x9fb27a), (.3, .7, .12, 0xf4d58a)])); frame(3.2, BY - .04, 4.5, .8, 1., (0xf0dcc0, [(0, .45, .24, 0xd98f8f)]))
    for sx in (-1.3, 1.3): b = Build(); b.tube([(sx, 1.2, 7.), (sx, 1.2, 5.55)], .012, 0x3a2a20, n=6); b.add(g_lathe([(.34, 0), (.3, .1), (.14, .22), (.0, .26)], 28), enamel(0xd9b27c), T(sx, 1.2, 5.35)); b.ball(.09, glow(0xffdf9e, 5.), sx, 1.2, 5.38); b.obj('lamp'); point(0xffc67c, 30, (sx, 1.2, 5.15), .12)
    sun(0xff9a5c if evening else 0xffd49a, 2.2 if evening else 3.4, (-.45, -.8, -.45), 3.); area(0xffe6c4, 300, (3.5, -4, 5.5), (0, 1, 2), 3.); area(0xbcd3f0, 70, (-4, -3, 4), (0, 1, 2), 3.); area(0xffe0b8, 500, (0, 7, 8), (0, 9.5, 2), 4.)
    S_.steam = Steam(8, .09, 3); S_.rays = sets.rays((1.2, BY - .1, 4.9), (-.9, .2, 1.7), 1.8, power=.05); S_.motes = sets.Motes(24, (-2, 0, 2), (2.5, 2.8, 4.8)); return S_

def plate(b, x, y, z, food='pasta', seed=1):
    r = random.Random(seed); b.add(g_lathe([(0, 0), (.3, 0), (.42, .05), (.41, .065), (.29, .022), (0, .022)], 40), enamel(0xfaf4e6), T(x, y, z))
    if food == 'pasta':
        for _ in range(26): b.add(g_torus(r.uniform(.05, .11), .018, 14, 6), paint(r.choice([0xf0cf7a, 0xe9c066, 0xf4d992]), .45, .15), T(x + r.gauss(0, .07), y + r.gauss(0, .07), z + .05 + r.random() * .07) @ R('X', r.uniform(-30, 30)) @ R('Y', r.uniform(-30, 30)))
        for _ in range(9): b.ball(r.uniform(.025, .045), paint(0xc8402c, .3, .1, coat=.6), x + r.gauss(0, .08), y + r.gauss(0, .08), z + .13 + r.random() * .04, n=10)
        for _ in range(6): b.add(g_ball(1, 8), paint(0x5c8a3a, .5), T(x + r.gauss(0, .06), y + r.gauss(0, .06), z + .17) @ R('Z', r.random() * 360) @ S(.05, .028, .008))
    elif food == 'toast':
        for q in (-1, 1): b.box(.24, .26, .05, paint(0xd99a55, .7, .2, 7.), x + q * .13, y, z + .03 + (q > 0) * .03, .03)
        b.ball(.09, paint(0xfbf6ea, .4), x, y - .16, z + .05, sc=(1.2, 1.1, .35)); b.ball(.04, paint(0xf2b02c, .2, coat=1.), x, y - .16, z + .08)
    elif food == 'cake':
        b.add(g_lathe([(0, 0), (.17, 0), (.16, .13), (0, .14)], 24), paint(0xf6dcc0, .7), T(x, y, z + .03)); b.ball(.19, paint(0xf2b8c0, .5), x, y, z + .17, sc=(.9, .9, .25)); b.ball(.05, paint(0xc8402c, .15, coat=1.), x, y, z + .25)

def glass_of(x, y, z, c=0xf4cf5a, name='lemonade'):
    b = Build(); b.add(g_lathe([(.0, .0), (.1, 0), (.12, .36), (.11, .36), (.095, .02)], 24), glass(0xf4fbff, .9)); b.cyl(.095, .27, paint(c, .1, .1, coat=1.), 0, 0, .02, .01); b.tube([(.02, 0, .05), (.11, 0, .52)], .012, 0xd9574a, n=6); o = b.obj(name); o.location = (x, y, z); return o

def bouquet():
    """Букет пионов в крафтовой бумаге; точка хвата — начало координат, цветы вверх."""
    b = Build(); r = random.Random(17); paper = paint(0xc9a77a, .85, .12, 6.)
    b.add(g_lathe([(.05, -.2), (.09, -.05), (.24, .36), (.22, .37), (.075, -.04)], 16), paper); b.add(g_torus(.095, .018, 24, 8), cloth(0xd98f8f), T(0, 0, -.02))
    tw.leaves(b, [(0, 0, .42, .2)], 90, .13, 5, tw.GREENS)
    for i in range(11):
        a = i * 2.4; q = .03 + .016 * i; x, y, z = q * math.cos(a), q * math.sin(a), .55 - q * .45 + r.uniform(-.02, .03); c = paint([0xf2a0b4, 0xf6c4cf, 0xfbeee4, 0xe5788a][i % 4], .7, .12)
        b.ball(.075, c, x, y, z, n=14); [b.add(g_ball(1, 8), c, T(x + .055 * math.cos(k * 1.26), y + .055 * math.sin(k * 1.26), z - .015) @ R('Z', k * 72) @ S(.05, .065, .022)) for k in range(5)]
    return b.obj('bouquet')

def phone():
    return Build().box(.15, .03, .29, 0x2c2a30, 0, 0, -.145, .012).box(.125, .006, .25, glow(0xbfe0ee, .8), 0, .018, -.125, .002).obj('phone_p')

def restaurant():
    """Ресторан «Лаванда»: тёплый зал, большие окна в вечерний город, свечи."""
    S_ = sets.NS(); World(0x2a2340, 0x141a3a, .55); BY, LX, RX = 5., -6.4, 6.4; wp = plaster(0x6e4a56); WD = wood(0x5a3a28, 'z', .5)
    plank_floor(LX - .4, RX + .4, -9, BY + .2, [0x7a5236, 0x84593a, 0x6e4a30], .55, 2.8).obj('floor')
    wins = [(-5.5, -2.1, 1.35, 5.4), (-1.7, 1.7, 1.35, 5.4), (2.1, 5.5, 1.35, 5.4)]
    b = wall_with_holes(LX - .3, RX + .3, 7.6, BY, wp, wins); wainscot(b, LX, RX, BY, 1.25, 0x4e3228)
    for x0, x1, z0, z1 in wins: window(b, x0, x1, z0, z1, BY + .02, 0x3a2418, 3, 2)
    b.box(RX - LX + .4, .2, .14, metal(0xc99a4a, .35), 0, BY - .06, 5.75, .03); b.obj('back')
    for x0, x1, z0, z1 in wins:
        g = Build().box(x1 - x0, .02, z1 - z0, glass(0xdfeaf8, .96), (x0 + x1) / 2, BY + .08, z0, .002).obj('glass'); g.visible_shadow = False
    for x in (-5.85, -1.9, 1.9, 5.85): curtain(x, BY - .24, 1.0, 5.9, .5, 0x8a3a48, 1)
    for x, a in ((LX, pi / 2), (RX, -pi / 2)):
        w = wall_with_holes(-BY, 9, 7.6, 0, wp) if x < 0 else wall_with_holes(-9, BY, 7.6, 0, wp); o = w.obj('side', (x, 0, 0)); o.rotation_euler.z = a
    b = Build(); [b.box(RX - LX + .6, .34, .34, wood(0x3f281c, 'x', .6), 0, -5 + i * 2.8, 7.2, .06) for i in range(4)]; b.box(RX - LX + 1, 15, .1, plaster(0x4a3038), 0, -1.5, 7.55); b.obj('beams')
    # вечерний город за окнами
    b = Build(); b.box(60, 8, .1, stone(0x4a4458), 0, BY + 5, -.12); b.obj('pave'); r = random.Random(31)
    for i, (x, k) in enumerate(((-11, 2), (-5.6, 6), (.2, 4), (6., 7), (11.6, 10))):
        tw.inst(sets.house_mesh(k), (x, 14.5, 0), 0, 1., 'h')
        for _ in range(9): o = Build().box(r.uniform(.34, .5), .02, r.uniform(.5, .75), glow(r.choice([0xffc870, 0xffdc9a, 0xffb060]), r.uniform(1.6, 3.)), 0, 0, 0, .005).obj('lit', (x + r.uniform(-2.2, 2.2), 13.6, r.choice([1.2, 2.9, 4.6]) + r.uniform(-.2, .2))); o.visible_diffuse = o.visible_shadow = False
    for x in (-7.5, -2.9, 3.2, 8.2): tw.inst(tw.lib('lamp', tw.lamp_b), (x, 8.2, 0), 0, 1.0, 'lamp'); point(0xffc67c, 90, (x, 7.8, 3.3), .18)
    tw.garland((-12, 9.5, 5.2), (0, 9.5, 5.2), .7, 26, 3); tw.garland((0, 9.5, 5.2), (12, 9.5, 5.2), .7, 26, 4)
    S_.cars = [sets.car(0xc9705a), sets.car(0x8fb0b8)]; sets.drive(S_.cars[0], -9., 10.2, 1, 0., True); sets.drive(S_.cars[1], 8.5, 11.8, -1, 0., True)
    # столы
    CL = cloth(0xfbf4ea, .05); S_.tz = 1.72
    def table(x, y, r_, candle=True, seed=1):
        b = Build(); b.add(g_lathe([(0, S_.tz), (r_, S_.tz), (r_ + .02, S_.tz - .03), (r_ + .05, S_.tz - .34), (r_ + .03, S_.tz - .35), (r_ - .03, S_.tz - .06), (0, S_.tz - .06)], 56), CL); b.add(g_lathe([(0, 0), (.4, 0), (.36, .07), (.08, .2), (.07, 1.5), (.2, 1.66), (0, 1.66)], 24), WD)
        o = b.obj('rtable', (x, y, 0))
        if candle:
            b = Build(); br = metal(0xd9ac55, .3)
            for q, h in ((-.1, .3), (.1, .22)): b.add(g_lathe([(0, 0), (.07, 0), (.06, .02), (.02, .05), (.02, .1), (.045, .12), (0, .12)], 16), br, T(q, 0, 0)); b.cyl(.024, h, paint(0xfbf0dc, .5), q, 0, .12); b.add(g_ball(1, 12), glow(0xffb43c, 14.), T(q, 0, .17 + h) @ S(.02, .02, .045))
            b.obj('candles', (x, y + .12, S_.tz)); point(0xffa850, 14, (x, y + .12, S_.tz + .62), .09)
    S_.table = table; table(0, 0, .95)
    def chair(x, y, a, c=0x8a3a48):
        b = Build(); W = wood(0x3f281c, 'z'); b.add(g_cyl(.46, .09, None, .03, 32), W, T(0, 0, .96)); b.add(g_ball(1, 24), cloth(c, .12), T(0, 0, 1.06) @ S(.4, .4, .06)); [b.tube([(q * .29, p * .29, 1.0), (q * .37, p * .39, 0)], .04, W, n=8) for q in (-1, 1) for p in (-1, 1)]
        [b.tube([(q * .34, -.34, 1.), (q * .31, -.42, 2.3)], .04, W, n=8) for q in (-1, 1)]; b.box(.7, .09, .46, cloth(c, .12), 0, -.41, 1.75, .04); o = b.obj('chair', (x, y, 0)); o.rotation_euler.z = a; return o
    S_.chairs = [chair(-1.3, 0, -pi / 2), chair(1.3, 0, pi / 2)]
    for i, (x, y) in enumerate(((-4.2, 3.0), (4.2, 3.1), (-4.4, -.9))): table(x, y, .78, True, i); chair(x - 1.05, y, -pi / 2); chair(x + 1.05, y, pi / 2)
    for x, y in ((0, 0), (-4.2, 3.), (4.2, 3.1), (0, 3.6)):
        b = Build(); b.tube([(0, 0, 7.4), (0, 0, 5.3)], .012, 0x3a2a20, n=6); b.add(g_lathe([(.42, 0), (.37, .12), (.16, .28), (.05, .36), (0, .36)], 32), cloth(0xd9a86a, .1)); b.ball(.12, glow(0xffd28a, 6.), 0, 0, .04); b.obj('lamp', (x, y, 5.05)); point(0xffb870, 48, (x, y, 4.85), .16)
    plant(-5.7, 4.3, 0, 2., 31); plant(5.7, 4.3, 0, 1.9, 32); plant(5.6, -1.4, 0, 1.7, 9)
    frame(LX + .05, 1.4, 3.2, 1.3, 1.5, (0xf0dcc0, [(0, .8, .4, 0xd98f8f), (.2, .4, .3, 0x9fb27a)]), 'left')
    b = Build(); b.box(2.6, .08, .6, wood(0x3f281c, 'x'), 0, 0, 0, .04); b.obj('plaque', (0, BY - .1, 5.95)); text('«Лаванда»', .36, metal(0xf0c868, .3), (0, BY - .17, 6.27), depth=.02, font=SERIF)
    area(0xffe4cc, 430, (-3.5, -5, 5.5), (0, 0, 2.3), 3.); area(0xffd4b4, 170, (4.5, -3, 4.5), (0, 0, 2.3), 2.5); area(0x8fa8e0, 120, (0, BY - .4, 4.5), (0, -1, 2), 4.)
    S_.motes = sets.Motes(20, (-2.5, -1, 2), (2.5, 2, 4.5)); S_.steam = Steam(9, .12, 4); return S_
