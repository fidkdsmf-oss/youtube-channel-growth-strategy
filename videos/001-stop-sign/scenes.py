"""Scenes for video 001 - Stop Signs Used to Be Yellow."""
import math, random
import skia
from gfx import *

US = None; WORLD = None
def maps():
    global US, WORLD
    if US is None: US = USMap(); WORLD = WorldMap()
    return US, WORLD

def sent_t(ctx, i):
    """local start time of sentence i in this scene"""
    ss = ctx["sentences"]
    return ss[min(i, len(ss) - 1)]["start"] - ctx["scene_start"]

def caption_title(c, s, y=150, a=1.0, size=64, color=INK):
    text(c, s, W / 2, y, size, color, font="Inter-Black", a=a)

# ---------------- HOOK ----------------
def hook_sign(c, t, D, ctx):
    background(c); dotted_grid(c)
    k = eback(prog(t, 0.0, 0.8))
    sign(c, "octagon", W / 2, H / 2 - 20, 250 * k, rot=(1 - k) * -25)
    t1 = sent_t(ctx, 1)
    for i, (w, col_, dx) in enumerate([("RED", RED, -520), ("WHITE", INK2, 0), ("8 SIDES", INK, 520)]):
        a = eo(prog(t, t1 + i * 0.6, t1 + i * 0.6 + 0.35))
        if a > 0:
            label_box(c, w, W / 2 + dx, H / 2 + 330 - 20 * (1 - a), 44, WHITE if i != 1 else INK, col_ if i != 1 else WHITE, a)
    ae = prog(t, t1 + 1.2, t1 + 2.0)
    if ae > 0:
        pts = octagon_pts(W / 2, H / 2 - 20, 250 / math.cos(math.pi / 8) * 1.13)
        for i, (x, y) in enumerate(pts):
            ai = eo(prog(ae, i / 9, i / 9 + .2))
            if ai > 0:
                c.drawCircle(x, y, 26 * ai, paint(INK, .95)); text(c, str(i + 1), x, y + 11, 30 * ai, WHITE)

def hook_yellow(c, t, D, ctx):
    background(c); dotted_grid(c)
    cx, cy, s = W / 2, H / 2 - 20, 250
    sign(c, "octagon", cx, cy, s)
    k = eio(prog(t, sent_t(ctx, 1) - 0.3, sent_t(ctx, 1) + 0.6))
    if k > 0:  # paint wipe from top
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, cy - s * 1.2, W, cy - s * 1.2 + k * s * 2.4))
        sign(c, "octagon", cx, cy, s, fill=YEL, lcolor=BLACK, border=BLACK, shadow_on=False)
        c.restore()
    a = eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .5))
    if a > 0:
        stamp(c, "1924 – 1954", W / 2 + 470, 250, 64, INK, a, rot=-6, scale=0.8 + .2 * a)
    if t < sent_t(ctx, 1):
        q = eo(prog(t, 0.2, 0.8))
        label_box(c, "~30 YEARS", W / 2 - 480, H / 2 + 60, 44, WHITE, INK, q)

def hook_code(c, t, D, ctx):
    background(c); dotted_grid(c)
    m = eio(prog(t, 0, 0.9))
    sx = lerp(W / 2, 420, m); ss = lerp(250, 190, m)
    sign(c, "octagon", sx, H / 2 - 60, ss, fill=YEL, lcolor=BLACK, border=BLACK)
    shapes = [("circle", "∞"), ("octagon", "8"), ("diamond", "4"), ("rect", "4")]
    for i, (k, lab) in enumerate(shapes):
        a = eback(prog(t, 1.2 + i * .35, 1.7 + i * .35))
        if a <= 0: continue
        x = 900 + i * 250; y = 380
        c.save(); c.translate(x, y); c.scale(a, a)
        p = shape_path(k, 0, 0, 80); shadow(c, p, 5, 7, 8, .2)
        c.drawPath(p, paint(WHITE)); c.drawPath(p, paint(INK, 1, stroke=7))
        text(c, lab, 0, 22, 62, INK, font="Inter-Black")
        c.restore()
    a = eo(prog(t, 3.0, 3.6))
    if a > 0:
        # danger bar under shapes
        x0, x1 = 820, 1700
        sh = skia.GradientShader.MakeLinear([(x0, 0), (x1, 0)], [col(RED), col(YEL), col(GREY)])
        p = skia.Paint(AntiAlias=True, Shader=sh); p.setAlphaf(a)
        c.drawRoundRect(skia.Rect.MakeLTRB(x0, 520, lerp(x0, x1, a), 548), 14, 14, p)
        text(c, "MORE DANGER", x0, 600, 30, RED, align="left", a=a)
        text(c, "LESS DANGER", x1, 600, 30, INK2, align="right", a=a)
    # road trip car
    a = prog(t, sent_t(ctx, 2), D)
    if a > 0:
        y = 860
        c.drawLine(0, y + 40, W, y + 40, paint(INK, .35, stroke=4))
        for xx in range(0, W, 80):
            c.drawLine(xx, y + 70, xx + 40, y + 70, paint(INK, .25, stroke=4))
        old_car_side(c, lerp(-200, W + 200, a), y + 12, 0.8, INK, 1, a * 40)
        label_box(c, "1922", 1720, 720, 44, WHITE, RED, eo(prog(t, sent_t(ctx, 2), sent_t(ctx, 2) + .4)))

def hook_promise(c, t, D, ctx):
    background(c)
    # signs streaming past on a conveyor road
    c.drawRect(skia.Rect.MakeLTRB(0, 720, W, 800), paint(ROAD))
    for xx in range(-200, W + 200, 120):
        off = (t * 420) % 120
        c.drawLine(xx - off, 760, xx - off + 60, 760, paint(ROAD_LINE, 1, stroke=6))
    kinds = [("circle", YEL, "RR", BLACK, BLACK), ("octagon", RED, "STOP", WHITE, WHITE), ("diamond", YEL, "", BLACK, BLACK),
             ("triangle_down", WHITE, "YIELD", RED, RED), ("pentagon", YEL, "", BLACK, BLACK), ("rect", WHITE, "35", BLACK, BLACK)]
    n = len(kinds); spacing = 420
    for i in range(n * 2):
        k, f, lg, lc, bd = kinds[i % n]
        x = W + 200 + i * spacing - t * 420
        if -300 < x < W + 300:
            post(c, x, 560, 740, 12)
            if k == "triangle_down":
                sign(c, k, x, 460, 120, fill=WHITE, legend="YIELD", lcolor=RED, border=RED, lsize=36)
            elif k == "circle":
                sign(c, k, x, 460, 120, fill=YEL, legend="R R", lcolor=BLACK, border=None, outline=BLACK, lsize=58)
            elif k == "rect":
                sign(c, k, x, 460, 120, fill=WHITE, legend="SPEED", legend2="35", lcolor=BLACK, border=BLACK, lsize=40)
            else:
                sign(c, k, x, 460, 120, fill=f, legend=lg, lcolor=lc, border=bd)
    a = eo(prog(t, 0.3, 0.9))
    caption_title(c, "THE CODE IS EVERYWHERE", 190, a, 70)

# ---------------- CHAOS ----------------
def intersection(c, cx=W / 2, cy=H / 2, rw=220):
    c.drawRect(skia.Rect.MakeLTRB(0, cy - rw / 2, W, cy + rw / 2), paint(ROAD))
    c.drawRect(skia.Rect.MakeLTRB(cx - rw / 2, 0, cx + rw / 2, H), paint(ROAD))
    for xx in range(0, W, 70):
        if abs(xx - cx) > rw / 2 + 10: c.drawLine(xx, cy, xx + 36, cy, paint(ROAD_LINE, 1, stroke=5))
    for yy in range(0, H, 70):
        if abs(yy - cy) > rw / 2 + 10: c.drawLine(cx, yy, cx, yy + 36, paint(ROAD_LINE, 1, stroke=5))

def chaos(c, t, D, ctx):
    background(c, PAPER2, .12)
    intersection(c)
    cx, cy = W / 2, H / 2
    # vehicles: (axis, dir, lane offset, speed, phase, kind, color)
    vs = [("x", 1, 50, 300, 0.0, "car", BLUE), ("x", -1, -50, 240, 2.0, "cart", BROWN), ("y", 1, -50, 260, 1.0, "car", RED),
          ("y", -1, 50, 200, 3.2, "bike", INK), ("x", 1, 50, 300, 5.0, "trolley", GRN), ("y", 1, -50, 260, 6.4, "car", GRN),
          ("x", -1, -50, 330, 4.1, "car", YEL), ("y", -1, 50, 230, 7.5, "car", BLUE),
          ("x", 1, 50, 280, 9.3, "bike", RED), ("x", -1, -50, 260, 8.0, "cart", BROWN), ("y", 1, -50, 240, 10.2, "trolley", BLUE),
          ("y", -1, 50, 300, 11.0, "car", RED), ("x", 1, 50, 260, 12.6, "car", INK)]
    for ax, d, lane, sp, ph, kind, colr in vs:
        L = (W + 400) if ax == "x" else (H + 400)
        pos = ((t + ph) * sp) % L - 200
        if d < 0: pos = L - 400 - pos
        if ax == "x": x, y, ang = pos, cy + lane, 0 if d > 0 else 180
        else: x, y, ang = cx + lane, pos, 90 if d > 0 else -90
        if kind == "car": car(c, x, y, ang, colr, 1.25)
        elif kind == "trolley":
            c.save(); c.translate(x, y); c.rotate(ang)
            c.drawRoundRect(skia.Rect.MakeXYWH(-90, -26, 180, 52), 10, 10, paint(colr))
            for k in range(-3, 4): c.drawRect(skia.Rect.MakeXYWH(k * 24 - 8, -18, 16, 36), paint(PAPER, .7))
            c.restore()
        elif kind == "cart":
            c.save(); c.translate(x, y); c.rotate(ang)
            c.drawRoundRect(skia.Rect.MakeXYWH(-60, -24, 70, 48), 6, 6, paint(colr))
            c.drawOval(skia.Rect.MakeXYWH(22, -13, 48, 26), paint(BROWN))
            c.drawCircle(76, 0, 9, paint(BROWN))
            c.restore()
        else:
            c.save(); c.translate(x, y); c.rotate(ang)
            c.drawLine(-22, 0, 22, 0, paint(colr, 1, stroke=5)); c.drawCircle(-22, 0, 9, paint(colr, 1, stroke=4)); c.drawCircle(22, 0, 9, paint(colr, 1, stroke=4))
            c.restore()
    a = eo(prog(t, 0.2, 0.8))
    stamp(c, "1910s", 260, 170, 64, INK, a, rot=-6)
    t3 = sent_t(ctx, 3)
    q = eback(prog(t, t3, t3 + 0.6))
    if q > 0:
        c.drawCircle(cx, cy, 150 * q, paint(RED, .9))
        text(c, "?", cx, cy + 60 * q, 170 * q, WHITE, font="Inter-Black")
        label_box(c, "NO RULES", cx, cy + 230, 46, WHITE, INK, q)

def detroit(c, t, D, ctx):
    background(c); dotted_grid(c)
    us, _ = maps()
    T = us.fit(90, 140, 760, 800, ["Michigan", "Ohio", "Indiana", "Wisconsin"])
    a = eo(prog(t, 0, .8))
    us.draw(c, T, a=a, only=["Michigan", "Ohio", "Indiana", "Wisconsin", "Illinois"], highlight={"Michigan": .5 * a})
    x, y = us.proj(-83.05, 42.33, T)
    pa = eback(prog(t, .6, 1.2))
    if pa > 0: pin(c, x, y, "DETROIT, c. 1915", pa, size=pa)
    # the sign
    sa = eback(prog(t, sent_t(ctx, 1) - .2, sent_t(ctx, 1) + .5))
    if sa > 0:
        sx, sy = 1340, 440
        post(c, sx, sy + 120, 980, 16)
        c.save(); c.translate(sx, sy); c.scale(sa, sa)
        r = skia.Rect.MakeXYWH(-200, -200, 400, 400)
        pth = skia.Path(); pth.addRect(r); shadow(c, pth, 10, 14, 12, .25)
        c.drawRect(r, paint(WHITE)); c.drawRect(r, paint(INK, 1, stroke=6))
        text(c, "STOP", 0, 50, 140, BLACK, font="sign")
        c.restore()
        da = eo(prog(t, sent_t(ctx, 1) + .6, sent_t(ctx, 1) + 1.2))
        if da > 0:
            yy = sy + 245
            c.drawLine(sx - 200, yy, sx + 200, yy, paint(RED, da, stroke=4))
            for e in (-1, 1):
                c.drawLine(sx + e * 200, yy - 14, sx + e * 200, yy + 14, paint(RED, da, stroke=4))
            label_box(c, "≈ 2 FT", sx, yy + 50, 34, WHITE, RED, da)
    t3 = sent_t(ctx, 3)
    for i, s in enumerate(["NO SPECIAL SHAPE", "NO SPECIAL COLOR", "JUST A WORD"]):
        a2 = eo(prog(t, t3 + i * .7, t3 + i * .7 + .35))
        if a2 > 0: label_box(c, s, 1340, 130 + i * 0 - 0, 34, WHITE, INK if i < 2 else RED, a2) if False else None
    # stacked notes on the right top
    for i, s in enumerate(["NO SPECIAL SHAPE", "NO SPECIAL COLOR", "JUST A WORD"]):
        a2 = eo(prog(t, t3 + i * .75, t3 + i * .75 + .35))
        if a2 > 0: label_box(c, s, 1720, 760 + i * 70, 30, WHITE, INK if i < 2 else RED, a2)

def patchwork(c, t, D, ctx):
    background(c); dotted_grid(c)
    rnd = random.Random(3)
    kinds = ["square", "circle", "diamond", "rect", "hrect", "square", "circle", "rect", "diamond", "square", "hrect", "circle"]
    fills = [WHITE, YEL, BLACK, GRN, BLUE, RED, WHITE, YEL, BROWN, WHITE, BLACK, GRN]
    words = ["STOP", "HALT", "SLOW", "STOP", "DANGER", "GO SLOW", "STOP", "HALT", "CAUTION", "STOP", "STOP", "SLOW"]
    split = eio(prog(t, sent_t(ctx, 2) - .2, sent_t(ctx, 2) + .6))
    for i in range(12):
        r_, c_ = divmod(i, 4)
        x = 420 + c_ * 360 + (split * 60 if c_ >= 2 else -split * 60); y = 260 + r_ * 270
        a = eback(prog(t, .1 + i * .18, .5 + i * .18))
        if a <= 0: continue
        f = fills[i]; lc = WHITE if f in (BLACK, GRN, BLUE, RED, BROWN) else BLACK
        sign(c, kinds[i], x, y, 95 * a, fill=f, legend=words[i], lcolor=lc, border=None, outline=INK,
             rot=rnd.uniform(-8, 8), lsize=34 if len(words[i]) > 4 else 46)
    if split > 0:
        for yy in range(60, H - 60, 40):
            c.drawLine(W / 2, yy, W / 2, yy + 22, paint(RED, split, stroke=6))
        label_box(c, "STATE LINE", W / 2, 70, 34, WHITE, RED, split)

def cta(c, t, D, ctx):
    background(c, INK, .3)
    a = eback(prog(t, 0.1, 0.6))
    c.save(); c.translate(W / 2, H / 2 - 40); c.scale(a, a)
    r = skia.Rect.MakeXYWH(-270, -70, 540, 140)
    c.drawRoundRect(r, 70, 70, paint(RED))
    text(c, "SUBSCRIBE", 0, 24, 66, WHITE, font="Inter-Black")
    c.restore()
    k = prog(t, 1.4, 2.0)
    if k > 0:  # cursor click
        cx = lerp(W / 2 + 420, W / 2 + 160, eo(k)); cy = lerp(H / 2 + 200, H / 2 + 0, eo(k))
        p = poly_path([(cx, cy), (cx, cy + 60), (cx + 16, cy + 46), (cx + 30, cy + 74), (cx + 40, cy + 68), (cx + 27, cy + 42), (cx + 46, cy + 42)])
        c.drawPath(p, paint(WHITE)); c.drawPath(p, paint(BLACK, 1, stroke=3))
        if k >= 1:
            ring = prog(t, 2.0, 2.5)
            c.drawCircle(cx, cy, 20 + 60 * ring, paint(WHITE, 1 - ring, stroke=4))
    text(c, "The hidden stories behind ordinary things", W / 2, H / 2 + 150, 40, PAPER, font="Inter-Medium", a=eo(prog(t, .5, 1.0)))

# ---------------- ROAD TRIP & CODE ----------------
def roadtrip(c, t, D, ctx):
    background(c); dotted_grid(c)
    us, _ = maps()
    T = us.fit(120, 120, 1680, 830)
    hl = {}
    for i, n in enumerate(["Minnesota", "Wisconsin", "Indiana"]):
        hl[n] = eo(prog(t, sent_t(ctx, 0) + 2.0 + i * .5, sent_t(ctx, 0) + 2.5 + i * .5))
    us.draw(c, T, highlight=hl, a=eo(prog(t, 0, .6)))
    for n, (lo, la) in {"MINNESOTA": (-94.3, 46.3), "WISCONSIN": (-89.8, 44.6), "INDIANA": (-86.2, 39.9)}.items():
        a = hl[n.title()]
        if a > 0:
            x, y = us.proj(lo, la, T); label_box(c, n, x, y, 24, WHITE, INK, a)
    # illustrative dashed route
    route = [(-93.3, 44.9), (-89.4, 43.1), (-87.7, 41.9), (-86.2, 39.8), (-84.5, 39.1), (-83.0, 40.0), (-85.6, 42.3)]
    pts = [us.proj(lo, la, T) for lo, la in route]
    k = prog(t, sent_t(ctx, 0) + 3.5, D - 1.0)
    if k > 0:
        segs = len(pts) - 1; upto = k * segs
        p = skia.Path(); p.moveTo(*pts[0])
        for i in range(1, len(pts)):
            if i <= upto: p.lineTo(*pts[i])
            else:
                f = upto - (i - 1); p.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)); break
        pp = paint(RED, 1, stroke=7); pp.setPathEffect(skia.DashPathEffect.Make([22, 14], 0))
        c.drawPath(p, pp)
        i = min(int(upto), segs - 1); f = upto - i
        hx, hy = lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)
        car(c, hx, hy, math.degrees(math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])), RED, .5)
        text(c, "Route illustrative", 1780, 1010, 24, INK2, font="Inter-Medium", align="right", a=k)
    stamp(c, "FALL 1922", 330, 160, 60, RED, eo(prog(t, .3, .9)), rot=-5)
    if t > sent_t(ctx, 1):
        label_box(c, "GOAL: ORDER", 1550, 160, 40, WHITE, INK, eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .4)))

def shapes_idea(c, t, D, ctx):
    background(c, PAPER2, .12)
    # perspective road
    hz = 380
    road = poly_path([(W / 2 - 40, hz), (W / 2 + 40, hz), (W / 2 + 700, H), (W / 2 - 700, H)])
    c.drawPath(road, paint(ROAD))
    for i in range(12):
        z = ((i / 12) + t * .18) % 1.0; y0 = hz + (H - hz) * z ** 2; y1 = hz + (H - hz) * min(1, (z + .04)) ** 2
        c.drawLine(W / 2, y0, W / 2, y1, paint(ROAD_LINE, 1, stroke=2 + 10 * z))
    k = eio(prog(t, 0.2, D - 1.0))
    s = lerp(40, 230, k); x = lerp(W / 2 + 70, W / 2 + 470, k); y = lerp(hz - 10, 420, k)
    post(c, x, y + s, lerp(hz + 30, H, k), lerp(4, 18, k))
    word_a = prog(k, .55, .8)
    sign(c, "octagon", x, y, s, fill=YEL, legend="STOP" if word_a > 0 else None, lcolor=mixc(YEL, BLACK, word_a), border=BLACK)
    a = eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .4))
    label_box(c, "1. SEE THE SHAPE", 330, 150, 40, WHITE, RED, a)
    a2 = eo(prog(t, sent_t(ctx, 1) + 1.6, sent_t(ctx, 1) + 2.0))
    label_box(c, "2. READ THE WORD", 330, 230, 40, WHITE, INK, a2)

def ladder(c, t, items, x=W / 2, y0=200, gap=190, size=70, highlight=None, appear=None):
    for i, (kind, fill, lab, sub) in enumerate(items):
        a = 1.0 if appear is None else eback(prog(t, appear[i], appear[i] + .45))
        if a <= 0: continue
        y = y0 + i * gap
        hl = highlight == i
        c.save(); c.translate(x - 260, y); c.scale(a * (1.15 if hl else 1), a * (1.15 if hl else 1))
        p = shape_path(kind, 0, 0, size); shadow(c, p, 4, 6, 8, .2)
        c.drawPath(p, paint(fill)); c.drawPath(p, paint(INK, 1, stroke=5))
        c.restore()
        text(c, lab, x - 130, y + 14, 50, RED if hl else INK, font="Inter-Black", align="left", a=a)
        text(c, sub, x - 130, y + 58, 28, INK2, font="Inter-Medium", align="left", a=a)

LADDER = [("circle", WHITE, "CIRCLE", "∞ sides · highest danger"), ("octagon", WHITE, "OCTAGON", "8 sides · next level"),
          ("diamond", WHITE, "DIAMOND", "warning"), ("rect", WHITE, "SQUARE / RECTANGLE", "information")]

def shapes_ladder(c, t, D, ctx):
    background(c); dotted_grid(c)
    caption_title(c, "MORE SIDES = MORE DANGER", 200, eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .4)), 66)
    ladder(c, t, LADDER, x=W / 2 + 60, y0=300, gap=180, size=62, appear=[.3, .7, 1.1, 1.5])
    # danger meter
    a = eo(prog(t, 1.8, 2.6))
    x = 470
    sh = skia.GradientShader.MakeLinear([(0, 300), (0, 840)], [col(RED), col(YEL), col(GREY)])
    p = skia.Paint(AntiAlias=True, Shader=sh); p.setAlphaf(a)
    c.drawRoundRect(skia.Rect.MakeLTRB(x - 16, 300, x + 16, lerp(300, 840, a)), 16, 16, p)
    text(c, "DANGER", x, 270, 26, RED, a=a)

def circle_rr(c, t, D, ctx):
    background(c); dotted_grid(c)
    k = eio(prog(t, sent_t(ctx, 1) - .3, sent_t(ctx, 1) + .7))
    cx, cy = lerp(W / 2, 560, k), 430
    s = 200
    if k < 1:
        c.save(); c.translate(cx, cy)
        p = shape_path("circle", 0, 0, s); shadow(c, p, 8, 10, 12, .2)
        c.drawPath(p, paint(mixc(WHITE, YEL, k))); c.drawPath(p, paint(INK, 1, stroke=8))
        text(c, "∞", 0, 60, 170, INK, font="Inter-Black", a=1 - k)
        c.restore()
    if k > 0:
        c.save(); c.translate(cx, cy)
        p = shape_path("circle", 0, 0, s); c.drawPath(p, paint(YEL)); c.drawPath(p, paint(BLACK, 1, stroke=8))
        q = eo(prog(k, .3, 1))
        c.drawLine(-s * .62 * q, -s * .62 * q, s * .62 * q, s * .62 * q, paint(BLACK, 1, stroke=26, cap=skia.Paint.kButt_Cap))
        c.drawLine(s * .62 * q, -s * .62 * q, -s * .62 * q, s * .62 * q, paint(BLACK, 1, stroke=26, cap=skia.Paint.kButt_Cap))
        text(c, "R", -s * .55, 30, 90 * q, BLACK, font="sign"); text(c, "R", s * .55, 30, 90 * q, BLACK, font="sign")
        c.restore()
    # train passing
    tr = prog(t, sent_t(ctx, 1), D)
    if tr > 0:
        y = 900
        c.drawRect(skia.Rect.MakeLTRB(0, y - 6, W, y + 6), paint(INK, .6))
        for xx in range(0, W, 40): c.drawRect(skia.Rect.MakeXYWH(xx, y + 6, 14, 18), paint(BROWN, .7))
        train(c, lerp(-300, W + 900, tr), y - 4, 1.0, 1, 4)
    a = eo(prog(t, sent_t(ctx, 2), sent_t(ctx, 2) + .5))
    if a > 0:
        label_box(c, "RAILROAD CROSSING", 1300, 330, 46, WHITE, RED, a)
        label_box(c, "STILL ROUND TODAY", 1300, 430, 40, BLACK, YEL, eo(prog(t, sent_t(ctx, 2) + .8, sent_t(ctx, 2) + 1.2)))

def octagon_rank(c, t, D, ctx):
    background(c); dotted_grid(c)
    k = eback(prog(t, 0, .6))
    cx, cy = 600, 470
    sign(c, "octagon", cx, cy, 230 * k)
    ae = prog(t, .6, 2.6)
    pts = octagon_pts(cx, cy, 230 / math.cos(math.pi / 8))
    for i in range(8):
        f = eo(prog(ae, i / 8, (i + 1) / 8))
        if f <= 0: continue
        a0, a1 = pts[i], pts[(i + 1) % 8]
        c.drawLine(a0[0], a0[1], lerp(a0[0], a1[0], f), lerp(a0[1], a1[1], f), paint(YEL, 1, stroke=14))
    if ae > 0:
        text(c, str(min(8, int(ae * 8 + .999))), 1250, 540, 260, INK, font="Inter-Black", a=eo(prog(ae, 0, .1)))
        text(c, "SIDES", 1250, 620, 50, INK2, a=eo(prog(ae, 0, .1)))
    a = eo(prog(t, sent_t(ctx, 1) + 1.0, sent_t(ctx, 1) + 1.5))
    label_box(c, "LEVEL 2 · COMPLETE STOP", 1250, 760, 40, WHITE, RED, a)

def diamond_rect(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eback(prog(t, 0, .5))
    if a > 0:
        c.save(); c.translate(560, 380); c.scale(a, a)
        sign(c, "diamond", 0, 0, 160, fill=YEL, legend=None, border=BLACK)
        pp = paint(BLACK, 1, stroke=24); p = skia.Path(); p.moveTo(-30, 110); p.cubicTo(-30, 0, 50, 20, 50, -60)
        c.drawPath(p, pp); c.drawPath(poly_path([(50, -105), (90, -50), (10, -50)]), paint(BLACK))
        c.restore()
        text(c, "WARNING", 560, 640, 46, INK, font="Inter-Black", a=a)
    b = eback(prog(t, 2.3, 2.8))
    if b > 0:
        c.save(); c.translate(1360, 380); c.scale(b, b)
        sign(c, "rect", 0, 0, 170, fill=WHITE, legend="SPEED", legend2="LIMIT", lcolor=BLACK, border=BLACK, lsize=56)
        c.restore()
        text(c, "INFORMATION", 1360, 640, 46, INK, font="Inter-Black", a=b)
    d = eo(prog(t, sent_t(ctx, 2) - .2, sent_t(ctx, 2) + .5))
    if d > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(260, 720 + 40 * (1 - d), 1400, 230), 18, 18, paint(INK, .96 * d))
        text(c, "1923 · ADOPTED", W / 2, 800 + 40 * (1 - d), 52, YEL, font="Inter-Black", a=d)
        text(c, "Mississippi Valley Association of State Highway Departments", W / 2, 875 + 40 * (1 - d), 36, PAPER, font="Inter-Medium", a=d)

def night(c, t, D, ctx):
    background(c, NIGHT, .45)
    rnd = random.Random(5)
    for i in range(70):
        c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 300), rnd.uniform(.8, 2.2), paint(WHITE, .5))
    hz = 430
    c.drawPath(poly_path([(W / 2 - 30, hz), (W / 2 + 30, hz), (W / 2 + 760, H), (W / 2 - 760, H)]), paint((32, 36, 48)))
    sx, sy, s = 1260, 380, 170
    post(c, sx, sy + s, 820, 14, (40, 44, 56))
    # headlight cone
    sweep = math.sin(t * 0.6) * 60
    cone = poly_path([(W / 2 - 40, H), (W / 2 + 40, H), (sx + 260 + sweep, sy - 260), (sx - 330 + sweep, sy - 160)])
    sh = skia.GradientShader.MakeLinear([(W / 2, H), (sx, sy)], [col((255, 244, 210), .35), col((255, 244, 210), .05)])
    p = skia.Paint(AntiAlias=True, Shader=sh); c.drawPath(cone, p)
    # sign: dim, letters barely visible -> outline clearly reads
    lit = .55 + .1 * math.sin(t * 2)
    sign(c, "octagon", sx, sy, s, fill=mixc(NIGHT, YEL, lit * .6), legend="STOP", lcolor=mixc(NIGHT, BLACK, .5), border=None, shadow_on=False)
    t3 = sent_t(ctx, 3)
    snow = prog(t, t3 - .5, t3 + 2)
    if snow > 0:
        rs = random.Random(9)
        for i in range(260):
            x = rs.uniform(0, W); y = (rs.uniform(0, H) + t * rs.uniform(60, 140)) % H
            c.drawCircle(x, y, rs.uniform(1.5, 4), paint(WHITE, .7 * snow))
        # snow covering letters
        c.drawRoundRect(skia.Rect.MakeXYWH(sx - 140, sy - 50, 280 * snow, 90), 40, 40, paint((235, 238, 245), .92 * snow))
    o = eo(prog(t, sent_t(ctx, 4) - .3, sent_t(ctx, 4) + .3))
    if o > 0:
        pts = octagon_pts(sx, sy, s / math.cos(math.pi / 8) * 1.06)
        c.drawPath(poly_path(pts), paint(YEL, o, stroke=8))
        label_box(c, "THE SHAPE STILL READS", 600, 200, 44, NIGHT, YEL, o)
    a = eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .4))
    label_box(c, "NOT REFLECTIVE", 600, 200, 36, WHITE, RED, a * (1 - o))

def behind(c, t, D, ctx):
    background(c, PAPER2, .12)
    cx, cy = 700, H / 2
    intersection(c, cx, cy, 200)
    # stop sign at SE corner facing south traffic: we show symbol
    sxp, syp = cx + 150, cy + 150
    k = eo(prog(t, .2, .8))
    sign(c, "octagon", sxp, syp, 46 * k, shadow_on=False)
    # car from south approaching (sees front)
    car(c, cx + 50, lerp(H + 60, cy + 210, eo(prog(t, .5, 3.0))), -90, BLUE, .8)
    # car from east (sees back)
    car(c, lerp(W + 60, cx + 220, eo(prog(t, 1.2, 4.0))), cy - 50, 180, RED, .8)
    sl = eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .8))
    if sl > 0:
        pp = paint(RED, sl, stroke=5); pp.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
        c.drawLine(cx + 220, cy - 50, lerp(cx + 220, sxp, sl), lerp(cy - 50, syp, sl), pp)
    # panel: the back of the sign
    pa = eback(prog(t, sent_t(ctx, 1) + .4, sent_t(ctx, 1) + 1.0))
    if pa > 0:
        px, py = 1500, 430
        c.drawRoundRect(skia.Rect.MakeXYWH(px - 300, py - 330, 600, 720), 24, 24, paint(WHITE, .96 * pa))
        sign(c, "octagon", px, py - 40, 170 * pa, fill=(176, 180, 188), legend=None, border=None)
        c.drawRect(skia.Rect.MakeXYWH(px - 12, py - 40 - 120 * pa, 24, 330 * pa), paint((120, 124, 132), pa))
        for dy in (-90, 90): c.drawCircle(px, py - 40 + dy * pa, 8 * pa, paint(INK, pa))
        text(c, "THE BACK", px, py + 230, 44, INK, font="Inter-Black", a=pa)
        text(c, "still an octagon", px, py + 285, 32, INK2, font="Inter-Medium", a=pa)
    d = eo(prog(t, sent_t(ctx, 3), sent_t(ctx, 3) + .4))
    if d > 0: label_box(c, "PLANNED OR HAPPY ACCIDENT? (DEBATED)", 700, 200, 32, WHITE, INK, d)

# ---------------- WHY YELLOW ----------------
def red_question(c, t, D, ctx):
    background(c); dotted_grid(c)
    # railroad signal lamp
    a = eo(prog(t, 0, .6))
    x, y = 560, 450
    c.drawRect(skia.Rect.MakeXYWH(x - 10, y + 120, 20, 400), paint(INK, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 90, y - 160, 180, 300), 30, 30, paint(INK, a))
    glow = .6 + .4 * math.sin(t * 5)
    pg = paint(RED, .35 * glow * a); pg.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))
    c.drawCircle(x, y - 70, 90, pg); c.drawCircle(x, y - 70, 55, paint(RED, a)); c.drawCircle(x, y + 60, 55, paint((60, 64, 70), a))
    label_box(c, "RED = STOP (RAILROADS)", x, 870, 38, WHITE, RED, eo(prog(t, .5, 1.0)))
    b = eback(prog(t, sent_t(ctx, 2) - .2, sent_t(ctx, 2) + .4))
    if b > 0:
        sign(c, "octagon", 1330, 430, 210 * b, fill=YEL, lcolor=BLACK, border=BLACK)
        c.drawCircle(1530, 230, 70 * b, paint(RED)); text(c, "?", 1530, 262 * 1 + 0, 100 * b, WHITE, font="Inter-Black")
        label_box(c, "SO WHY YELLOW?", 1330, 800, 46, WHITE, INK, b)

def fade(c, t, D, ctx):
    background(c); dotted_grid(c)
    t1, t2, t3, t4 = (sent_t(ctx, i) for i in range(1, 5))
    # sun
    sa = eo(prog(t, t1, t1 + .5))
    sx, sy = 280, 220
    for i in range(12):
        ang = t * .4 + i * math.pi / 6
        c.drawLine(sx + 80 * math.cos(ang), sy + 80 * math.sin(ang), sx + 120 * math.cos(ang), sy + 120 * math.sin(ang), paint(YEL, sa, stroke=10))
    c.drawCircle(sx, sy, 62, paint(YEL, sa))
    f = eio(prog(t, t2, t2 + 4.0))
    yel_phase = prog(t, t4 - .3, t4 + .5)
    x = lerp(W / 2, 560, eio(yel_phase))
    sign(c, "octagon", x, 500, lerp(220, 180, eio(yel_phase)), fill=mixc(RED, PINK, f), lcolor=mixc(WHITE, (250, 236, 232), f), border=mixc(WHITE, (250, 236, 232), f))
    if f > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 220, 790, 440, 16), 8, 8, paint(INK, .15))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 220, 790, 440 * f, 16), 8, 8, paint(INK, .7))
        text(c, "MONTHS IN THE SUN →", x, 850, 28, INK2, font="Inter-Bold")
        if f > .7: label_box(c, "FADED", x + 230, 300, 40, WHITE, INK, eo(prog(f, .7, 1)))
    if yel_phase > 0:
        y1 = eback(prog(t, t4, t4 + .5)); y2 = eback(prog(t, t4 + .4, t4 + .9))
        sign(c, "octagon", 1150, 470, 170 * y1, fill=YEL, lcolor=BLACK, border=BLACK)
        sign(c, "octagon", 1560, 470, 170 * y2, fill=YEL, lcolor=RED, border=BLACK)
        text(c, "black letters", 1150, 700, 30, INK2, font="Inter-Medium", a=y1)
        text(c, "red letters", 1560, 700, 30, INK2, font="Inter-Medium", a=y2)
        label_box(c, "STANDARD · MID-1920s → 1954", 1355, 820, 38, WHITE, INK, eo(prog(t, t4 + .6, t4 + 1.0)))

def manual1935(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eback(prog(t, 0, .6))
    bx, by = 560, 520
    c.save(); c.translate(bx, by); c.scale(a, a); c.rotate(-4)
    r = skia.Rect.MakeXYWH(-230, -310, 460, 620)
    pth = skia.Path(); pth.addRoundRect(r, 12, 12); shadow(c, pth, 14, 18, 16, .3)
    c.drawRoundRect(r, 12, 12, paint((40, 70, 110)))
    c.drawRect(skia.Rect.MakeXYWH(-230, -310, 30, 620), paint((28, 50, 82)))
    for i, line in enumerate(["MANUAL", "ON UNIFORM", "TRAFFIC", "CONTROL", "DEVICES"]):
        text(c, line, 15, -170 + i * 62, 50, PAPER, font="Inter-Black")
    text(c, "1935", 15, 230, 60, YEL, font="Inter-Black")
    c.restore()
    p = eo(prog(t, sent_t(ctx, 1) - .2, sent_t(ctx, 1) + .4))
    if p > 0:
        px = 1330
        c.drawRoundRect(skia.Rect.MakeXYWH(px - 330, 180, 660, 700), 14, 14, paint(WHITE, p))
        sign(c, "octagon", px, 430, 150 * p, fill=YEL, lcolor=BLACK, border=BLACK, shadow_on=False)
        for i, (k, v) in enumerate([("SHAPE", "Octagon"), ("COLOR", "Yellow")]):
            text(c, k, px - 250, 690 + i * 70, 34, INK2, font="Inter-Bold", align="left", a=p)
            text(c, v, px + 250, 690 + i * 70, 40, INK, font="Inter-Black", align="right", a=p)
        text(c, "Illustration", px, 860, 22, INK2, font="Inter-Medium", a=p)

def california(c, t, D, ctx):
    background(c); dotted_grid(c)
    us, _ = maps()
    T = us.fit(120, 120, 640, 860, ["California"])
    us.draw(c, T, only=["California", "Nevada", "Oregon", "Arizona"], highlight={"California": eo(prog(t, .3, 1.0))}, hl_color=RED, a=eo(prog(t, 0, .5)))
    a = eback(prog(t, sent_t(ctx, 1) - .2, sent_t(ctx, 1) + .4))
    if a > 0:
        cx, cy, s = 1350, 460, 220 * a
        sign(c, "octagon", cx, cy, s)
        # glossy sweep (porcelain enamel)
        k = prog(t, sent_t(ctx, 1) + .8, sent_t(ctx, 1) + 2.0)
        c.save(); c.clipPath(shape_path("octagon", cx, cy, s), skia.ClipOp.kIntersect, True)
        gx = lerp(cx - 400, cx + 400, k)
        c.drawPath(poly_path([(gx - 40, cy - 300), (gx + 40, cy - 300), (gx - 60, cy + 300), (gx - 140, cy + 300)]), paint(WHITE, .35))
        c.restore()
        label_box(c, "PORCELAIN ENAMEL", cx, 800, 42, WHITE, INK, eo(prog(t, sent_t(ctx, 1) + .6, sent_t(ctx, 1) + 1.0)))
        text(c, "holds its color", cx, 870, 32, INK2, font="Inter-Medium", a=eo(prog(t, sent_t(ctx, 1) + 1.0, sent_t(ctx, 1) + 1.4)))

def typewriter(c, s, x, y, size, k, color=INK, font="Inter-Medium", maxw=1300, lh=1.35):
    n = int(len(s) * clamp(k)); s = s[:n]
    words = s.split(" "); lines, cur = [], ""
    for w_ in words:
        tt = (cur + " " + w_).strip()
        if text_w(tt, size, font) > maxw and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur)
    for i, ln in enumerate(lines):
        text(c, ln, x, y + i * size * lh, size, color, font=font, align="left")

def red1954(c, t, D, ctx):
    background(c); dotted_grid(c)
    t1 = sent_t(ctx, 1); t2 = sent_t(ctx, 2)
    fl = prog(t, t1 - .4, t1 + .6)
    sx = abs(math.cos(fl * math.pi))
    yellow = fl < .5
    cx = lerp(W / 2, 430, eio(prog(t, t2 - .5, t2 + .3)))
    sign(c, "octagon", cx, 470, 220, fill=YEL if yellow else RED, lcolor=BLACK if yellow else WHITE, border=BLACK if yellow else WHITE, sx=max(.02, sx))
    a = eo(prog(t, 0, .6))
    stamp(c, "1954", cx, 820, 70, RED if not yellow else INK, a * (1 if fl < .01 or fl > .99 else .6), rot=-4)
    q = prog(t, t2, D - 1.2)
    if q > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(800, 230, 1000, 560), 18, 18, paint(WHITE, eo(prog(t, t2, t2 + .3))))
        text(c, "“", 850, 360, 150, RED, font="Inter-Black")
        quote = "The Stop sign shall be octagonal in shape, shall have red background, and shall carry the word STOP in white letters at least one-third the height of the sign."
        typewriter(c, quote, 870, 390, 52, q * 1.15, maxw=880)
        text(c, "— MUTCD, 1954 revision", 1720, 750, 28, INK2, font="Inter-Bold", align="right", a=prog(q, .85, 1))

def yellow_lives(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eo(prog(t, 0, .5))
    sign(c, "octagon", 380, 300, 120, fill=YEL, lcolor=BLACK, border=BLACK, a=.35 * a + .3)
    # arrow down
    k = eo(prog(t, .5, 1.4))
    c.drawLine(380, 460, 380, lerp(460, 700, k), paint(INK, a, stroke=10))
    if k > .9: c.drawPath(poly_path([(350, 690), (410, 690), (380, 740)]), paint(INK))
    icons = ["curve", "cross", "hill"]
    for i, ic in enumerate(icons):
        b = eback(prog(t, 1.4 + i * .5, 1.9 + i * .5))
        if b <= 0: continue
        x = 900 + i * 360; y = 520
        c.save(); c.translate(x, y); c.scale(b, b)
        sign(c, "diamond", 0, 0, 130, fill=YEL, legend=None, border=BLACK)
        pp = paint(BLACK, 1, stroke=20)
        if ic == "curve":
            p = skia.Path(); p.moveTo(-20, 90); p.cubicTo(-20, 0, 40, 10, 40, -50); c.drawPath(p, pp)
            c.drawPath(poly_path([(40, -95), (75, -45), (5, -45)]), paint(BLACK))
        elif ic == "cross":
            c.drawLine(0, -90, 0, 90, pp); c.drawLine(-90, 0, 90, 0, pp)
        else:
            p = skia.Path(); p.moveTo(-90, 50); p.lineTo(-20, -40); p.lineTo(50, 50); c.drawPath(p, pp)
        c.restore()
    label_box(c, "SAME YELLOW, NEW JOB", 1260, 830, 44, WHITE, INK, eo(prog(t, 3.0, 3.5)))

def yield_(c, t, D, ctx):
    background(c); dotted_grid(c)
    us, _ = maps()
    T = us.fit(80, 160, 760, 700, ["Oklahoma", "Kansas", "Texas", "Arkansas", "Missouri"])
    us.draw(c, T, only=["Oklahoma", "Kansas", "Texas", "Arkansas", "Missouri", "Colorado", "New Mexico"], highlight={"Oklahoma": .5}, a=eo(prog(t, 0, .5)))
    x, y = us.proj(-95.99, 36.15, T)
    pa = eback(prog(t, .4, 1.0))
    if pa > 0: pin(c, x, y, "TULSA, 1950", pa, size=pa)
    t1, t2, t3 = sent_t(ctx, 1), sent_t(ctx, 2), sent_t(ctx, 3)
    cx, cy = 1360, 470
    m = eio(prog(t, t3 + .5, t3 + 2.0))
    if t >= t1:
        a = eback(prog(t, t1, t1 + .5))
        if m < .5:
            sign(c, "keystone", cx, cy, 200 * a * (1 - m * 2 * .3), fill=YEL, legend="YIELD", legend2="RIGHT OF WAY", lcolor=BLACK, border=BLACK, lsize=56)
        else:
            mm = (m - .5) * 2
            sign(c, "triangle_down", cx, cy - 20, 200 * (0.7 + .3 * mm), fill=mixc(YEL, WHITE, eo(prog(t, t3 + 3.0, t3 + 4.0))),
                 legend="YIELD", lcolor=mixc(BLACK, RED, eo(prog(t, t3 + 3.0, t3 + 4.0))), border=mixc(BLACK, RED, eo(prog(t, t3 + 3.0, t3 + 4.0))), lsize=60)
    if t > t2 and m < .5:
        label_box(c, "KEYSTONE SHAPE", cx, 790, 40, WHITE, INK, eo(prog(t, t2, t2 + .4)))
    if m >= .5:
        label_box(c, "1954 MANUAL  →  TODAY'S TRIANGLE", cx, 790, 38, WHITE, RED, eo(prog(m, .5, .8)))
    label_box(c, "OFFICER CLINTON RIGGS", 440, 900, 36, WHITE, INK, eo(prog(t, 1.4, 1.9)))

def world(c, t, D, ctx):
    background(c); dotted_grid(c)
    _, wm = maps()
    t1, t2, t3 = sent_t(ctx, 1), sent_t(ctx, 2), sent_t(ctx, 3)
    move = eio(prog(t, t3 - .4, t3 + .4))
    a = 1 - move * .75
    rnd = random.Random(11)
    lit = {}
    for name, _r in wm.countries:
        if rnd.random() < .6: lit[name] = eo(prog(t, t1 + rnd.uniform(0, 3), t1 + rnd.uniform(3, 5))) * .7
    P = wm.draw(c, 140, 140, 1640, 760, a=a, lit=lit)
    stamp(c, "1968 · VIENNA CONVENTION", W / 2, 150, 52, INK, eo(prog(t, .3, .8)) * a, rot=-3)
    if t > t2 and move < .5:
        label_box(c, "THE MOST COMMON STOP SIGN ON EARTH", W / 2, 960, 38, WHITE, RED, eo(prog(t, t2, t2 + .4)))
    if move > 0:
        for i, (lg, place) in enumerate([("ALTO", "MEXICO"), ("PARE", "BRAZIL"), ("ARRÊT", "QUEBEC")]):
            b = eback(prog(t, t3 + i * .9, t3 + i * .9 + .5))
            if b <= 0: continue
            x = 480 + i * 480
            sign(c, "octagon", x, 480, 170 * b, legend=lg, lsize=72 if len(lg) <= 4 else 60)
            text(c, place, x, 740, 40, INK, font="Inter-Black", a=b)
        label_box(c, "SAME EIGHT SIDES", W / 2, 880, 42, WHITE, INK, eo(prog(t, D - 1.6, D - 1.2)))

def irony(c, t, D, ctx):
    background(c); dotted_grid(c)
    us, _ = maps()
    T = us.fit(220, 170, 1480, 760)
    us.draw(c, T, a=eo(prog(t, 0, .5)))
    a = eback(prog(t, sent_t(ctx, 1) - .2, sent_t(ctx, 1) + .4))
    if a > 0:
        stamp(c, "NEVER RATIFIED", W / 2, H / 2, 110, RED, a, rot=-10, scale=1.6 - .6 * a)
    text(c, "The octagon's birthplace", W / 2, 120, 44, INK, font="Inter-Black", a=eo(prog(t, .2, .7)))

def ending(c, t, D, ctx):
    background(c); dotted_grid(c)
    t1, t2, t3, t4 = (sent_t(ctx, i) for i in range(1, 5))
    items = [("circle", YEL, "A TRAIN", t2), ("diamond", YEL, "BE CAREFUL", t3), ("octagon", RED, "STOP", t4)]
    for i, (k, f, lab, ts) in enumerate(items):
        b = eback(prog(t, ts - .1, ts + .4))
        if b <= 0: continue
        x = 400 + i * 560
        big = 1.25 if (i == 2 and t > ts + .8) else 1.0
        if k == "circle":
            sign(c, k, x, 450, 150 * b, fill=YEL, legend="R R", lcolor=BLACK, border=None, outline=BLACK, lsize=70)
        elif k == "diamond":
            sign(c, k, x, 450, 130 * b, fill=YEL, legend=None, border=BLACK)
        else:
            sign(c, k, x, 450, 160 * b * big)
        text(c, lab, x, 740, 56, RED if i == 2 else INK, font="Inter-Black", a=b)
    a = eo(prog(t, 0, .5))
    caption_title(c, "LOOK AT THE SHAPE", 150, a * (1 - eo(prog(t, t2 - .3, t2))), 64)

def ending2(c, t, D, ctx):
    background(c); dotted_grid(c)
    a1 = eback(prog(t, .1, .6)); a2 = eback(prog(t, .9, 1.4)); a3 = eback(prog(t, 1.7, 2.2))
    if a1 > 0: old_car_side(c, 420, 470, .9 * a1, INK, 1, t)
    if a2 > 0:
        for i, k in enumerate(["circle", "octagon", "diamond", "rect"]):
            c.save(); c.translate(870 + (i % 2) * 140, 380 + (i // 2) * 160); c.scale(a2, a2)
            p = shape_path(k, 0, 0, 55); c.drawPath(p, paint(WHITE)); c.drawPath(p, paint(INK, 1, stroke=5)); c.restore()
    if a3 > 0:
        f = (math.sin(t * 2) + 1) / 2
        c.save(); c.translate(1500, 460); c.scale(a3, a3)
        c.drawRoundRect(skia.Rect.MakeXYWH(-110, -120, 220, 250), 20, 20, paint(mixc(RED, PINK, f)))
        c.drawRoundRect(skia.Rect.MakeXYWH(-120, -140, 240, 40), 14, 14, paint(INK))
        c.drawArc(skia.Rect.MakeXYWH(-80, -230, 160, 180), 180, 180, False, paint(INK, 1, stroke=10))
        c.restore()
    for i, s in enumerate(["A ROAD TRIP", "A RANKING OF SHAPES", "A RED THAT WOULDN'T STAY RED"]):
        text(c, s, [420, 940, 1500][i], 730, 34, INK, font="Inter-Black", a=[a1, a2, a3][i])
    fa = eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .5))
    if fa > 0:
        c.drawRect(skia.Rect.MakeXYWH(0, 790, W, 110), paint(INK, .95 * fa))
        text(c, "WHY THE STOP SIGN LOOKS THE WAY IT DOES", W / 2, 862, 50, YEL, font="Inter-Black", a=fa)

def outro(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eback(prog(t, 0, .6)); b = eback(prog(t, sent_t(ctx, 1) - .2, sent_t(ctx, 1) + .4))
    sign(c, "diamond", 650, 470, 170 * a, fill=YEL, legend=None, border=BLACK)
    if b > 0:
        sign(c, "octagon", 1270, 470, 180 * b, fill=YEL, lcolor=BLACK, border=BLACK, a=.9)
        c.drawLine(860, 470, 1060, 470, paint(INK, b, stroke=8))
        text(c, "=", 960, 450, 120, INK, font="Inter-Black", a=b)
        label_box(c, "SAME YELLOW", 960, 820, 46, WHITE, INK, b)

def endcard(c, t, D, ctx):
    background(c, INK, .3)
    a = eo(prog(t, 0, .6))
    text(c, "THANKS FOR WATCHING", W / 2, 200, 62, PAPER, font="Inter-Black", a=a)
    for i, x in enumerate([560, 1360]):
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 340, 330, 680, 383), 18, 18, paint(PAPER, .12 * a))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 340, 330, 680, 383), 18, 18, paint(PAPER, .35 * a, stroke=3))
    text(c, "A new hidden story every week", W / 2, 860, 40, YEL, font="Inter-Bold", a=a)

SCENES = {k: v for k, v in dict(
    hook_sign=hook_sign, hook_yellow=hook_yellow, hook_code=hook_code, hook_promise=hook_promise, chaos=chaos,
    detroit=detroit, patchwork=patchwork, cta=cta, roadtrip=roadtrip, shapes_idea=shapes_idea, shapes_ladder=shapes_ladder,
    circle_rr=circle_rr, octagon_rank=octagon_rank, diamond_rect=diamond_rect, night=night, behind=behind,
    red_question=red_question, fade=fade, manual1935=manual1935, california=california, red1954=red1954,
    yellow_lives=yellow_lives, yield_=yield_, world=world, irony=irony, ending=ending, ending2=ending2,
    outro=outro, endcard=endcard).items()}
SCENES["yield"] = yield_

CHAPTERS = [("hook_sign", "The stop sign's secret"), ("chaos", "Chaos on early roads"), ("roadtrip", "The 1922 road trip"),
            ("shapes_ladder", "The code of shapes"), ("night", "Built for the dark"), ("red_question", "Why yellow?"),
            ("red1954", "1954: red at last"), ("yield", "The yield sign"), ("world", "The octagon goes global"),
            ("ending", "The code, decoded")]
DARK_SCENES = {"cta", "night", "endcard"}
