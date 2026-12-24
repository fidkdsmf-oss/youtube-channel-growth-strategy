"""Scenes for video 002 - Pirates Stole America's Kilogram. That's Not Why the US Isn't Metric.
All artwork is procedural and original."""
import math, random, re
import skia
from gfx import *

COPPER = (184, 115, 51)
COPPER2 = (222, 150, 92)
SEA = (40, 74, 110)
SEA2 = (58, 98, 138)
MARS = (190, 92, 52)

_W = None
def wmap():
    global _W
    if _W is None: _W = WorldMap()
    return _W

def sent_t(ctx, i):
    ss = ctx["sentences"]
    return ss[min(i, len(ss) - 1)]["start"] - ctx["scene_start"]

def title(c, s, y=150, a=1.0, size=64, color=INK):
    text(c, s, W / 2, y, size, color, font="Inter-Black", a=a)

HL = re.compile(r"^(\d[\d,.s–-]*|metric|meter|meters|kilogram|kilograms|pirates|lock-in|voluntary|twist|exactly|copper|Dombey|grave|2-liter|newton-seconds|pound-force)[.,?!]?$", re.I)

# ---------------- props ----------------
def copper_rod(c, x, y, L, a=1.0, ticks=True):
    r = skia.Rect.MakeXYWH(x - L / 2, y - 14, L, 28)
    sh = skia.Path(); sh.addRoundRect(r, 8, 8); shadow(c, sh, 6, 10, 10, .25 * a)
    g = skia.GradientShader.MakeLinear([(0, y - 14), (0, y + 14)], [col(COPPER2, a), col(COPPER, a), col((120, 70, 30), a)])
    c.drawRoundRect(r, 8, 8, skia.Paint(AntiAlias=True, Shader=g))
    if ticks:
        for i in range(11):
            xx = x - L / 2 + 10 + (L - 20) * i / 10
            c.drawLine(xx, y - 14, xx, y - (2 if i % 5 else -6), paint((90, 50, 20), a, stroke=2))

def copper_cyl(c, x, y, s=1.0, a=1.0):
    w, h = 120 * s, 130 * s
    sh = skia.Path(); sh.addRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h)); shadow(c, sh, 8 * s, 12 * s, 12 * s, .25 * a)
    g = skia.GradientShader.MakeLinear([(x - w / 2, 0), (x + w / 2, 0)],
                                       [col((120, 70, 30), a), col(COPPER2, a), col(COPPER, a), col((110, 62, 26), a)], [0, .35, .7, 1])
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), skia.Paint(AntiAlias=True, Shader=g))
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y + h / 2 - 16 * s, w, 32 * s), skia.Paint(AntiAlias=True, Shader=g))
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2 - 16 * s, w, 32 * s), paint(COPPER2, a))
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2 - 16 * s, w, 32 * s), paint((120, 70, 30), a, stroke=2))

def ship(c, x, y, s=1.0, a=1.0, rock=0.0, flag=None, sails=PAPER):
    c.save(); c.translate(x, y); c.rotate(rock); c.scale(s, s)
    hull = poly_path([(-150, -10), (150, -10), (115, 50), (-120, 50)])
    c.drawPath(hull, paint(BROWN, a)); c.drawPath(hull, paint(INK, .6 * a, stroke=3))
    c.drawRect(skia.Rect.MakeXYWH(-140, -18, 280, 10), paint((100, 66, 40), a))
    for mx, mh in ((-50, 190), (55, 160)):
        c.drawRect(skia.Rect.MakeXYWH(mx - 4, -10 - mh, 8, mh), paint(INK, a))
        sail = skia.Path(); sail.moveTo(mx - 60, -mh + 10); sail.quadTo(mx, -mh * .55, mx - 60, -40)
        sail.lineTo(mx + 60, -40); sail.quadTo(mx + 80, -mh * .55, mx + 60, -mh + 10); sail.close()
        c.drawPath(sail, paint(sails, a)); c.drawPath(sail, paint(INK, .5 * a, stroke=2))
    if flag:
        fx, fy = -50, -200
        c.drawRect(skia.Rect.MakeXYWH(fx - 2, fy - 40, 4, 40), paint(INK, a))
        if flag == "fr":
            for i, cc in enumerate([BLUE, WHITE, RED]):
                c.drawRect(skia.Rect.MakeXYWH(fx + 2 + i * 22, fy - 40, 22, 40), paint(cc, a))
        else:
            c.drawRect(skia.Rect.MakeXYWH(fx + 2, fy - 40, 66, 40), paint(BLACK, a))
            skull(c, fx + 35, fy - 22, .28, a)
    c.restore()

def skull(c, x, y, s=1.0, a=1.0, color=WHITE):
    c.save(); c.translate(x, y); c.scale(s, s)
    for ang in (35, -35):
        c.save(); c.rotate(ang)
        c.drawRoundRect(skia.Rect.MakeXYWH(-95, -9, 190, 18), 9, 9, paint(color, a))
        for ex in (-95, 95):
            c.drawCircle(ex, -8, 11, paint(color, a)); c.drawCircle(ex, 8, 11, paint(color, a))
        c.restore()
    c.drawCircle(0, -18, 50, paint(color, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(-30, 10, 60, 36), 10, 10, paint(color, a))
    c.drawCircle(-19, -18, 13, paint(BLACK, a)); c.drawCircle(19, -18, 13, paint(BLACK, a))
    c.drawPath(poly_path([(0, -2), (-7, 10), (7, 10)]), paint(BLACK, a))
    for tx in (-14, 0, 14):
        c.drawLine(tx, 30, tx, 46, paint(BLACK, a, stroke=3))
    c.restore()

def pirate_flag(c, x, y, s=1.0, a=1.0, t=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-230, -170, 12, 420), paint(INK, a))
    p = skia.Path(); N = 24
    top = [(-218 + 440 * i / N, -170 + 10 * math.sin(t * 3 + i * .5) * i / N) for i in range(N + 1)]
    bot = [(-218 + 440 * i / N, 110 + 10 * math.sin(t * 3 + i * .5) * i / N) for i in reversed(range(N + 1))]
    pts = top + bot; p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); shadow(c, p, 8, 12, 12, .3 * a)
    c.drawPath(p, paint(BLACK, a))
    skull(c, 6, -40 + 5 * math.sin(t * 3 + 6), .9, a)
    c.restore()

def waves(c, y, t, color=SEA, a=1.0, amp=14, speed=1.0, k=0.012):
    p = skia.Path(); p.moveTo(0, H)
    for x in range(0, W + 21, 20):
        p.lineTo(x, y + amp * math.sin(x * k + t * speed * 2) + amp * .5 * math.sin(x * k * 2.3 - t * speed * 3))
    p.lineTo(W, H); p.close(); c.drawPath(p, paint(color, a))

def ruler(c, x, y, L, units="in", n=12, a=1.0, h=90, label=True, fill=YEL):
    r = skia.Rect.MakeXYWH(x, y, L, h)
    sh = skia.Path(); sh.addRect(r); shadow(c, sh, 6, 9, 8, .22 * a)
    c.drawRect(r, paint(fill, a)); c.drawRect(r, paint(INK, .7 * a, stroke=2))
    sub = 4 if units == "in" else 10
    for i in range(n * sub + 1):
        xx = x + L * i / (n * sub)
        major = i % sub == 0
        mid = (units == "in" and i % 2 == 0) or (units == "cm" and i % 5 == 0)
        hh = h * (.5 if major else .32 if mid else .2)
        c.drawLine(xx, y, xx, y + hh, paint(INK, a, stroke=2.5 if major else 1.5))
        if major and label and 0 < i < n * sub:
            text(c, str(i // sub), xx, y + h - 12, 22, INK, a=a)
    text(c, units, x + L - 26, y + h - 12, 20, INK2, font="Inter-Medium", a=a)

def parchment(c, x, y, w, h, a=1.0):
    r = skia.Rect.MakeXYWH(x, y, w, h)
    sh = skia.Path(); sh.addRect(r); shadow(c, sh, 10, 14, 14, .25 * a)
    c.drawRect(r, paint((238, 224, 190), a))
    c.drawRect(skia.Rect.MakeXYWH(x + 14, y + 14, w - 28, h - 28), paint(BROWN, .45 * a, stroke=2))

def typewriter(c, s, x, y, size, k, color=INK, font="Inter-Medium", maxw=1300, lh=1.35, align="left"):
    n = int(len(s) * clamp(k)); vis = s[:n]
    words = vis.split(" "); lines, cur = [], ""
    for wd in words:
        if text_w((cur + " " + wd).strip(), size, font) > maxw: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur)
    for i, ln in enumerate(lines):
        text(c, ln, x, y + i * size * lh, size, color, font=font, align=align)

def gear(c, x, y, r, teeth, rot, color=INK, a=1.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    pts = []
    for i in range(teeth * 2):
        ang = math.pi * i / teeth
        rr = r if i % 2 == 0 else r * .82
        pts += [(rr * math.cos(ang - math.pi / teeth * .45), rr * math.sin(ang - math.pi / teeth * .45)),
                (rr * math.cos(ang + math.pi / teeth * .45), rr * math.sin(ang + math.pi / teeth * .45))]
    c.drawPath(poly_path(pts), paint(color, a))
    c.drawCircle(0, 0, r * .3, paint(PAPER, a))
    c.restore()

def bottle(c, x, y, s=1.0, a=1.0, label="2 L"):
    c.save(); c.translate(x, y); c.scale(s, s)
    p = skia.Path(); p.moveTo(-22, -260); p.lineTo(22, -260); p.lineTo(24, -220); p.cubicTo(80, -170, 80, -140, 80, -110)
    p.lineTo(80, 150); p.quadTo(80, 190, 40, 190); p.lineTo(-40, 190); p.quadTo(-80, 190, -80, 150); p.lineTo(-80, -110)
    p.cubicTo(-80, -140, -80, -170, -24, -220); p.close()
    shadow(c, p, 10, 14, 14, .25 * a)
    c.drawPath(p, paint((120, 60, 40), .85 * a)); c.drawPath(p, paint(INK, .6 * a, stroke=3))
    c.drawRect(skia.Rect.MakeXYWH(-26, -290, 52, 32), paint(RED, a))
    c.drawRect(skia.Rect.MakeXYWH(-80, -40, 160, 110), paint(RED, a))
    text(c, label, 0, 34, 60, WHITE, font="Inter-Black", a=a)
    c.drawRoundRect(skia.Rect.MakeXYWH(-62, -160, 14, 100), 7, 7, paint(WHITE, .35 * a))
    c.restore()

# ---------------- HOOK ----------------
def hook_map(c, t, D, ctx):
    background(c); dotted_grid(c)
    wm = wmap()
    t3 = sent_t(ctx, 2)
    fill_k = eo(prog(t, .3, 2.6))
    rnd = random.Random(3)
    holdouts = {"United States of America": t3 + 2.6, "Liberia": t3 + 1.4, "Myanmar": t3 + .4}
    lit = {}
    for name, _r in wm.countries:
        if name in holdouts: continue
        lit[name] = clamp(fill_k * 1.6 - rnd.uniform(0, .6))
    P = wm.draw(c, 140, 150, 1640, 760, lit=lit, lit_color=GRN)
    for name, ts in holdouts.items():
        k = eo(prog(t, ts, ts + .4))
        if k <= 0: continue
        wm.draw  # noqa
        pos = {"United States of America": (-98, 39), "Liberia": (-9.4, 6.4), "Myanmar": (96, 21)}[name]
        x, y = P(*pos)
        lab = {"United States of America": "UNITED STATES"}.get(name, name.upper())
        pin(c, x, y, lab, k, RED, 1.2)
    a = eo(prog(t, .2, .7))
    title(c, "METERS & KILOGRAMS", 120, a * (1 - eo(prog(t, t3 - .4, t3))), 56, GRN)
    b = eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .4))
    if b > 0:
        label_box(c, "THE HOLDOUTS", W / 2, 120, 48, WHITE, RED, b)

def hook_pirates(c, t, D, ctx):
    background(c, NIGHT, .3)
    waves(c, 860, t, SEA, 1, 18); waves(c, 900, t + 1, SEA2, 1, 12)
    k = eback(prog(t, sent_t(ctx, 1) - .2, sent_t(ctx, 1) + .5))
    if k > 0: pirate_flag(c, W / 2 - 420, 450, .9 * k, 1, t)
    b = eback(prog(t, sent_t(ctx, 1) + .8, sent_t(ctx, 1) + 1.4))
    if b > 0: copper_cyl(c, W / 2 + 350, 470, 1.6 * b)
    a = eo(prog(t, 0, .5))
    stamp(c, "1794", W / 2 + 350, 190, 90, YEL, a, rot=-6)
    if b > 0: label_box(c, "AMERICA'S KILOGRAM?", W / 2 + 350, 720, 40, INK, YEL, b)

def hook_promise(c, t, D, ctx):
    background(c); dotted_grid(c)
    items = [("storm", 0.3), ("prisoner", 1.4), ("copper", 2.5)]
    for i, (k, ts) in enumerate(items):
        b = eback(prog(t, ts, ts + .5))
        if b <= 0: continue
        x = 420 + i * 540; y = 430
        c.save(); c.translate(x, y); c.scale(b, b)
        c.drawCircle(0, 0, 170, paint(INK if i != 2 else PAPER2))
        if k == "storm":
            for j in range(3):
                c.drawOval(skia.Rect.MakeXYWH(-120 + j * 60, -90 + (j % 2) * 20, 130, 80), paint(GREY))
            c.drawPath(poly_path([(10, -10), (-30, 60), (0, 60), (-20, 130), (50, 30), (18, 30), (40, -10)]), paint(YEL))
        elif k == "prisoner":
            c.drawRect(skia.Rect.MakeXYWH(-100, -100, 200, 200), paint(PAPER2))
            c.drawCircle(0, -10, 40, paint(INK)); c.drawRoundRect(skia.Rect.MakeXYWH(-60, 30, 120, 80), 30, 30, paint(INK))
            for bx in range(-90, 100, 36): c.drawRect(skia.Rect.MakeXYWH(bx, -100, 10, 200), paint(GREY))
        else:
            copper_cyl(c, 0, 10, 1.0)
        c.restore()
        text(c, ["A STORM", "A PRISONER", "A COPPER WEIGHT"][i], x, 690, 40, INK, font="Inter-Black", a=b)
    t1, t3 = sent_t(ctx, 1), sent_t(ctx, 3)
    m = eo(prog(t, t1, t1 + .4))
    if m > 0 and t < t3:
        stamp(c, "NOT THE WHOLE TRUTH", W / 2, 860, 64, RED, m, rot=-4, scale=1.3 - .3 * m)
    z = eo(prog(t, t3, t3 + .5))
    if z > 0:
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), paint(PAPER, .92 * z))
        ruler(c, W / 2 - 600, 420, 1200, "cm", 30, z)
        title(c, "AMERICA IS ALREADY METRIC?", 300, z, 64, INK)

# ---------------- EARLY AMERICA ----------------
def chaos(c, t, D, ctx):
    background(c); dotted_grid(c)
    words = [("FOOT", 0), ("POUND", .4), ("GALLON", .8), ("BUSHEL", 1.2), ("PECK", 1.6), ("ROD", 2.0), ("OUNCE", 2.4), ("YARD", 2.8), ("PINT", 3.2)]
    rnd = random.Random(5)
    t2 = sent_t(ctx, 2)
    for i, (wd, ts) in enumerate(words):
        b = eback(prog(t, t2 - 1 + ts * .5, t2 - .6 + ts * .5))
        if b <= 0: continue
        x = rnd.uniform(260, W - 260); y = rnd.uniform(260, 680); r = rnd.uniform(-12, 12)
        x += 20 * math.sin(t * .8 + i); y += 14 * math.cos(t * .7 + i)
        c.save(); c.translate(x, y); c.rotate(r); c.scale(b, b)
        label_box(c, wd, 0, 0, 52, WHITE if i % 2 else INK, INK if i % 2 else YEL)
        c.restore()
    a = eo(prog(t, 0, .5))
    stamp(c, "1780s", W / 2, 150, 80, RED, a, rot=-4)
    t3 = sent_t(ctx, 3)
    if t > t3:
        k = eo(prog(t, t3, t3 + .5))
        for i, (st, val) in enumerate([("STATE A", "1 BUSHEL"), ("STATE B", "1 BUSHEL?")]):
            x = 640 + i * 640
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 230, 780, 460, 120), 18, 18, paint(INK, .92 * k))
            text(c, st, x, 830, 30, YEL, a=k); text(c, val, x, 880, 40, WHITE, font="Inter-Black", a=k)

def constitution(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eo(prog(t, 0, .6))
    parchment(c, 360, 170 + 30 * (1 - a), 1200, 560, a)
    text(c, "ARTICLE I, SECTION 8", W / 2, 260, 44, BROWN, font="Inter-Black", a=a)
    typewriter(c, "The Congress shall have Power ... To coin Money, regulate the Value thereof, and of foreign Coin, and fix the Standard of Weights and Measures", 450, 350, 44, prog(t, .6, sent_t(ctx, 1) - .2), INK, "Inter-Medium", 1020)
    k = eo(prog(t, sent_t(ctx, 0) + 2.5, sent_t(ctx, 0) + 3.2))
    if k > 0:
        c.drawRect(skia.Rect.MakeXYWH(450, 556, 980 * k, 10), paint(YEL, .8))
    b = eback(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .5))
    if b > 0:
        stamp(c, "1790", 1500, 820, 80, RED, b, rot=-8)
        label_box(c, "CONGRESS ASKS JEFFERSON FOR A PLAN", 760, 840, 40, WHITE, INK, b)

def jefferson(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eo(prog(t, 0, .5))
    stamp(c, "1790 REPORT", 420, 170, 56, INK, a, rot=-5)
    text(c, "BASE 10", W / 2 + 300, 190, 72, RED, font="Inter-Black", a=a)
    t2, t3 = sent_t(ctx, 2), sent_t(ctx, 3)
    fade_d = 1 - eo(prog(t, t2 - .4, t2))
    for i, n in enumerate(["1", "10", "100", "1,000"]):
        k = eback(prog(t, .4 + i * .7, .9 + i * .7))
        if k > 0 and fade_d > 0:
            x = 360 + i * 400
            c.save(); c.translate(x, 520); c.scale(k, k)
            c.drawRoundRect(skia.Rect.MakeXYWH(-150, -90, 300, 180), 24, 24, paint(INK, fade_d))
            text(c, n, 0, 30, 84, YEL, font="Inter-Black", a=fade_d)
            c.restore()
            if i < 3: text(c, "× 10", x + 200, 440, 34, RED, font="Inter-Black", a=k * fade_d)
    for i, (n, lab) in enumerate([("10¢", "= 1 DIME"), ("10 DIMES", "= $1")]):
        b = eback(prog(t, t2 + i * 1.1, t2 + i * 1.1 + .5))
        if b <= 0: continue
        x = 560 + i * 800
        c.save(); c.translate(x, 430); c.scale(b, b)
        c.drawCircle(0, 0, 120, paint((200, 200, 205))); c.drawCircle(0, 0, 120, paint(INK, .6, stroke=5))
        text(c, n, 0, 18, 50 if len(n) < 4 else 40, INK, font="Inter-Black")
        c.restore()
        text(c, lab, x, 610, 48, INK, font="Inter-Black", a=b)
    k = eo(prog(t, t3, t3 + .6))
    if k > 0:
        ruler(c, W / 2 - 560, 720, 1120, "in", 10, k, 100, True, YEL)
        label_box(c, "10 INCHES = 1 FOOT?", W / 2, 900, 48, WHITE, RED, k)

def france(c, t, D, ctx):
    background(c); dotted_grid(c)
    cx, cy, R = 600, 520, 330
    a = eo(prog(t, 0, .6))
    c.drawCircle(cx, cy, R, paint(SEA2, a)); c.drawCircle(cx, cy, R, paint(INK, a, stroke=4))
    for la in (-60, -30, 0, 30, 60):
        yy = cy - R * math.sin(math.radians(la)); hw = R * math.cos(math.radians(la))
        c.drawLine(cx - hw, yy, cx + hw, yy, paint(WHITE, .25 * a, stroke=2))
    t1 = sent_t(ctx, 1)
    k = eio(prog(t, t1 + 1.5, t1 + 4.5))
    path = skia.Path(); path.addArc(skia.Rect.MakeXYWH(cx - R * .25, cy - R, R * .5, R * 2), -90, 90 * k)
    c.drawPath(path, paint(YEL, a, stroke=9))
    c.drawCircle(cx, cy - R, 10, paint(RED, a))
    text(c, "NORTH POLE", cx, cy - R - 30, 30, INK, a=a)
    if k > .98:
        text(c, "EQUATOR", cx + R + 20, cy + 10, 30, INK, align="left", a=1)
    m = eo(prog(t, t1, t1 + .5))
    if m > 0:
        text(c, "1 METER", 1350, 330, 90, RED, font="Inter-Black", a=m)
        text(c, "= 1/10,000,000", 1350, 430, 56, INK, font="Inter-Black", a=m)
        text(c, "of pole → equator", 1350, 490, 40, INK2, font="Inter-Medium", a=m)
    t2 = sent_t(ctx, 2)
    g = eback(prog(t, t2, t2 + .6))
    if g > 0:
        copper_cyl(c, 1200, 740, 1.0 * g)
        text(c, "\u201cGRAVE\u201d", 1450, 730, 56, BROWN, font="Inter-Black", a=g, align="left")
        k2 = eo(prog(t, t2 + 2.2, t2 + 2.8))
        text(c, "→ KILOGRAM", 1450, 800, 48, INK, font="Inter-Black", a=k2, align="left")

def cta(c, t, D, ctx):
    background(c, INK, .3)
    a = eback(prog(t, 0.1, 0.6))
    c.save(); c.translate(W / 2, H / 2 - 40); c.scale(a, a)
    c.drawRoundRect(skia.Rect.MakeXYWH(-270, -70, 540, 140), 70, 70, paint(RED))
    text(c, "SUBSCRIBE", 0, 24, 66, WHITE, font="Inter-Black")
    c.restore()
    k = prog(t, 1.4, 2.0)
    if k > 0:
        cx = lerp(W / 2 + 420, W / 2 + 160, eo(k)); cy = lerp(H / 2 + 200, H / 2, eo(k))
        p = poly_path([(cx, cy), (cx, cy + 60), (cx + 16, cy + 46), (cx + 30, cy + 74), (cx + 40, cy + 68), (cx + 27, cy + 42), (cx + 46, cy + 42)])
        c.drawPath(p, paint(WHITE)); c.drawPath(p, paint(BLACK, 1, stroke=3))
        if k >= 1:
            ring = prog(t, 2.0, 2.5)
            c.drawCircle(cx, cy, 20 + 60 * ring, paint(WHITE, 1 - ring, stroke=4))
    text(c, "The hidden stories behind ordinary things", W / 2, H / 2 + 150, 40, PAPER, font="Inter-Medium", a=eo(prog(t, .5, 1.0)))

# ---------------- THE VOYAGE ----------------
def atlantic_map(c, a=1.0, lit=None):
    wm = wmap()
    d = W / 105.0  # px per degree; lon -95..10, lat 58..~-1
    return wm.draw(c, -85 * d, -(84 - 63) * d, 360 * d, 142 * d, fill=PAPER2, a=a, lit=lit or {}, lit_color=YEL)

def voyage(c, t, D, ctx):
    background(c, SEA2, .2)
    P = atlantic_map(c)
    LH = P(0.1, 49.5); PH = P(-75.2, 39.95)
    pin(c, *LH, None, eo(prog(t, .5, 1.0)), BLUE)
    label_box(c, "LE HAVRE", LH[0] - 40, LH[1] - 60, 30, WHITE, BLUE, eo(prog(t, .5, 1.0)))
    pin(c, *PH, "PHILADELPHIA", eo(prog(t, 1.4, 1.9)), RED)
    k = eio(prog(t, sent_t(ctx, 1) - 1, D - 1))
    # planned route (dashed)
    p = skia.Path(); p.moveTo(*LH); p.quadTo((LH[0] + PH[0]) / 2, min(LH[1], PH[1]) - 160, *PH)
    pd = paint(INK, .5, stroke=4); pd.setPathEffect(skia.DashPathEffect.Make([18, 14], 0)); c.drawPath(p, pd)
    meas = skia.PathMeasure(p, False); L = meas.getLength()
    pos, tan = meas.getPosTan(L * k * .55)
    ship(c, pos.x(), pos.y() - 20, .55, 1, .05 * math.sin(t * 2), "fr")
    b = eo(prog(t, sent_t(ctx, 0) + 2.2, sent_t(ctx, 0) + 2.8))
    label_box(c, "JOSEPH DOMBEY · JANUARY 1794", W / 2 - 200, 140, 42, WHITE, INK, b)
    t2 = sent_t(ctx, 2)
    for i, ts in enumerate([sent_t(ctx, 3), sent_t(ctx, 4)]):
        g = eback(prog(t, ts, ts + .5))
        if g <= 0: continue
        bx = 1180 + i * 360; by = 780
        c.drawRoundRect(skia.Rect.MakeXYWH(bx - 160, by - 150, 320, 260), 20, 20, paint(PAPER, .95 * g))
        if i == 0:
            copper_rod(c, bx, by - 30, 260 * g); text(c, "1 METER ROD", bx, by + 70, 30, INK, a=g)
        else:
            copper_cyl(c, bx, by - 30, .8 * g); text(c, "MASS STANDARD", bx, by + 70, 30, INK, a=g)

def storm(c, t, D, ctx):
    background(c, (20, 28, 44), .35)
    flash = 0
    for ft in (1.2, 4.6, 7.9):
        flash = max(flash, clamp(1 - abs(t - ft) / .12))
    if flash > 0: c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), paint(WHITE, .35 * flash))
    rnd = random.Random(2)
    for i in range(140):
        x = (rnd.uniform(0, W) + t * 900) % W; y = (rnd.uniform(0, H) + t * 1400 + i * 37) % H
        c.drawLine(x, y, x - 14, y + 40, paint(PAPER, .25, stroke=2))
    t1 = sent_t(ctx, 1)
    pirate = t > t1 + 1.8
    rock = .14 * math.sin(t * 1.8)
    sx = lerp(700, 900, eio(prog(t, 0, D)))
    ship(c, sx, 640 + 20 * math.sin(t * 1.8), .9, 1, rock, "fr")
    if pirate:
        k = eo(prog(t, t1 + 1.8, t1 + 2.8))
        ship(c, lerp(W + 300, 1450, k), 660 + 16 * math.sin(t * 1.6 + 1), .95, 1, -rock, "pirate", (210, 200, 180))
    waves(c, 700, t, SEA, 1, 30, 1.6); waves(c, 760, t + 2, SEA2, .95, 22, 2.0)
    a = eo(prog(t, .3, .8))
    label_box(c, "BLOWN SOUTH TO THE CARIBBEAN", W / 2, 110, 42, WHITE, INK, a * (1 - eo(prog(t, t1 - .3, t1))))
    b = eback(prog(t, t1 + 2.6, t1 + 3.1))
    if b > 0: stamp(c, "CAPTURED", W / 2, 200, 100, RED, b, rot=-7, scale=1.4 - .4 * b)
    t3 = sent_t(ctx, 3)
    m = eo(prog(t, t3, t3 + .4))
    if m > 0: label_box(c, "PRIVATEERS = PIRATES WITH PERMISSION", W / 2, 320, 38, INK, YEL, m)

def montserrat(c, t, D, ctx):
    background(c, SEA2, .25)
    # stylized island
    a = eo(prog(t, 0, .6))
    p = skia.Path(); rnd = random.Random(9)
    pts = []
    for i in range(40):
        ang = 2 * math.pi * i / 40
        r = 260 + 40 * math.sin(ang * 3) + rnd.uniform(-12, 12)
        pts.append((W / 2 - 200 + r * .75 * math.cos(ang), H / 2 + 40 + r * math.sin(ang)))
    isl = poly_path(pts); shadow(c, isl, 10, 14, 14, .3 * a)
    c.drawPath(isl, paint((196, 182, 140), a)); c.drawPath(isl, paint(INK, .6 * a, stroke=3))
    c.drawPath(poly_path([(W / 2 - 300, H / 2 + 60), (W / 2 - 200, H / 2 - 120), (W / 2 - 100, H / 2 + 60)]), paint(GRN, a))
    stamp(c, "MONTSERRAT, 1794", W / 2 + 430, 200, 60, INK, eo(prog(t, .4, .9)), rot=-5)
    t1, t2 = sent_t(ctx, 1), sent_t(ctx, 2)
    # Spanish disguise
    b = eo(prog(t, .6, 1.1)) * (1 - eo(prog(t, t1 + .4, t1 + .8)))
    if b > 0: label_box(c, "\u201cI'M SPANISH\u201d", W / 2 + 430, 470, 52, INK, YEL, b)
    k = eback(prog(t, t2, t2 + .5))
    if k > 0:
        c.save(); c.translate(W / 2 + 430, 520); c.scale(k, k)
        c.drawRect(skia.Rect.MakeXYWH(-160, -140, 320, 280), paint(INK))
        c.drawCircle(0, -20, 50, paint(GREY)); c.drawRoundRect(skia.Rect.MakeXYWH(-80, 30, 160, 110), 40, 40, paint(GREY))
        for bx in range(-150, 160, 42): c.drawRect(skia.Rect.MakeXYWH(bx, -140, 12, 280), paint((110, 115, 125)))
        c.restore()
    t3 = sent_t(ctx, 3)
    m = eo(prog(t, t3, t3 + .5))
    if m > 0:
        label_box(c, "NEVER REACHED PHILADELPHIA", W / 2, 860, 44, WHITE, RED, m)

def auction(c, t, D, ctx):
    background(c); dotted_grid(c)
    t1, t2 = sent_t(ctx, 1), sent_t(ctx, 2)
    a = eo(prog(t, 0, .5)) * (1 - eo(prog(t, t2 - .4, t2)))
    if a > 0:
        copper_cyl(c, 700, 520, 1.6, a); copper_rod(c, 1200, 520, 500, a)
        k = eback(prog(t, t1, t1 + .5))
        if k > 0: stamp(c, "SOLD", W / 2, 300, 120, RED, k * a, rot=-10, scale=1.5 - .5 * k)
    m = eo(prog(t, t2, t2 + .6))
    if m > 0:
        # museum display case
        c.drawRect(skia.Rect.MakeXYWH(W / 2 - 300, 700, 600, 120), paint(INK, m))
        c.drawRect(skia.Rect.MakeXYWH(W / 2 - 260, 300, 520, 400), paint((200, 225, 235), .35 * m))
        c.drawRect(skia.Rect.MakeXYWH(W / 2 - 260, 300, 520, 400), paint(INK, .7 * m, stroke=4))
        copper_cyl(c, W / 2, 560, 1.3, m)
        text(c, "NIST MUSEUM", W / 2, 775, 40, PAPER, font="Inter-Black", a=m)
        label_box(c, "COPPER MASS STANDARD, 1790s", W / 2, 200, 40, WHITE, INK, m)
    q = eback(prog(t, sent_t(ctx, 3), sent_t(ctx, 3) + .5))
    if q > 0:
        text(c, "?", W / 2 + 380, 520, 260 * q, RED, font="Inter-Black")
        label_box(c, "DOMBEY'S? STILL A MYSTERY", W / 2, 880, 42, INK, YEL, q)

# ---------------- MYTH vs REALITY ----------------
def myth(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eo(prog(t, 0, .5))
    title(c, "DID PIRATES STOP METRIC?", 150, a, 66)
    t1 = sent_t(ctx, 1)
    k = eback(prog(t, t1, t1 + .4))
    if k > 0: stamp(c, "PROBABLY NOT", W / 2, 290, 80, RED, k, rot=-4, scale=1.3 - .3 * k)
    rows = [(sent_t(ctx, 2), "JEFFERSON LEFT THE CABINET", "END OF 1793"), (sent_t(ctx, 3), "CONGRESS STALLED FOR YEARS", "1790 →"),
            (sent_t(ctx, 4), "HISTORIANS DOUBT IT MATTERED", "")]
    for i, (ts, s, tag) in enumerate(rows):
        b = eo(prog(t, ts, ts + .5))
        if b <= 0: continue
        y = 450 + i * 150
        c.drawRoundRect(skia.Rect.MakeXYWH(360 - 40 * (1 - b), y - 55, 1200, 110), 18, 18, paint(INK, .93 * b))
        c.drawCircle(430, y, 26, paint(YEL, b)); text(c, str(i + 1), 430, y + 11, 32, INK, a=b)
        text(c, s, 490, y + 16, 46, WHITE, font="Inter-Black", align="left", a=b)
        if tag: text(c, tag, 1520, y + 14, 34, YEL, align="right", a=b)

def lockin(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eo(prog(t, 0, .5))
    stamp(c, "1800s", 300, 160, 64, INK, a, rot=-6)
    for i, (x, y, r, n, d) in enumerate([(700, 520, 170, 14, 1), (930, 400, 100, 9, -1), (1010, 640, 120, 10, -1)]):
        b = eback(prog(t, .3 + i * .3, .8 + i * .3))
        if b > 0: gear(c, x, y, r * b, n, d * t * 25 * (14 / n), INK if i else INK2)
    t1 = sent_t(ctx, 1); t2 = sent_t(ctx, 2)
    for i, s in enumerate(["FACTORIES", "RAILROADS", "LAND SURVEYS"]):
        b = eo(prog(t, t1 + 1 + i * .7, t1 + 1.4 + i * .7))
        if b > 0: label_box(c, s + " IN INCHES", 1500, 340 + i * 120, 38, WHITE, INK, b)
    # rising cost bar
    k = eo(prog(t, t2, t2 + 4))
    if k > 0:
        c.drawRect(skia.Rect.MakeXYWH(1240, 820 - 170 * k, 520, 170 * k), paint(RED, .9))
        text(c, "COST OF SWITCHING ↑", 1500, 870, 36, RED, font="Inter-Black")
    t3 = sent_t(ctx, 3)
    m = eback(prog(t, t3, t3 + .5))
    if m > 0: stamp(c, "LOCK-IN", 760, 830, 96, RED, m, rot=-6, scale=1.4 - .4 * m)

def twist(c, t, D, ctx):
    background(c); dotted_grid(c)
    t1, t2, t3 = sent_t(ctx, 1), sent_t(ctx, 2), sent_t(ctx, 3)
    a = eback(prog(t, 0, .5))
    if t < t3:
        stamp(c, "PLOT TWIST", W / 2, 170, 80, RED, a * (1 - eo(prog(t, t1 + 2, t1 + 2.4))), rot=-5)
        b = eo(prog(t, t1, t1 + .5))
        if b > 0:
            label_box(c, "1893 · MENDENHALL ORDER", W / 2, 170, 48, WHITE, INK, eo(prog(t, t1 + 2.2, t1 + 2.6)))
            copper_rod(c, 620, 500, 520, b); text(c, "METER", 620, 590, 44, INK, font="Inter-Black", a=b)
            copper_cyl(c, 1300, 470, 1.1, b); text(c, "KILOGRAM", 1300, 590, 44, INK, font="Inter-Black", a=b)
        k = eo(prog(t, t2, t2 + .5))
        if k > 0:
            for i, (s, x) in enumerate([("YARD", 620), ("POUND", 1300)]):
                c.drawLine(x, 640, x, 740, paint(INK, k, stroke=6))
                c.drawPath(poly_path([(x - 16, 730), (x + 16, 730), (x, 756)]), paint(INK, k))
                label_box(c, "THE " + s, x, 810, 46, INK, YEL, k)
            text(c, "defined by", W / 2, 720, 40, INK2, font="Inter-Medium", a=k)
    else:
        z = eo(prog(t, t3, t3 + .6))
        ruler(c, W / 2 - 700, 360, 1400, "in", 4, z, 110, True, YEL)
        ruler(c, W / 2 - 700, 520, 1400 * 1.0, "cm", 10, z, 110, True, PAPER2)
        # 1 inch = 2.54 cm highlight
        ipx = 1400 / 4; cpx = 1400 / 10
        k = eo(prog(t, t3 + .8, t3 + 1.4))
        c.drawRect(skia.Rect.MakeXYWH(W / 2 - 700, 340, ipx * k, 310), paint(RED, .18))
        c.drawLine(W / 2 - 700 + ipx, 340, W / 2 - 700 + ipx, 650, paint(RED, k, stroke=5))
        label_box(c, "1 INCH = 2.54 CM · EXACTLY", W / 2, 790, 56, WHITE, RED, k)
        text(c, "SINCE 1959", W / 2, 900, 44, INK, font="Inter-Black", a=k)

def act1975(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eo(prog(t, 0, .5))
    stamp(c, "METRIC CONVERSION ACT · 1975", W / 2, 160, 52, INK, a, rot=-3)
    t1, t2, t3 = sent_t(ctx, 1), sent_t(ctx, 2), sent_t(ctx, 3)
    # road sign in km
    b = eback(prog(t, .4, 1.0))
    gone = eio(prog(t, t3 + 1.6, t3 + 2.4))
    if b > 0:
        y = 520 + 700 * gone
        post(c, 700, y, y + 500, 16)
        c.drawRoundRect(skia.Rect.MakeXYWH(460, y - 130, 480, 230), 20, 20, paint(GRN))
        c.drawRoundRect(skia.Rect.MakeXYWH(474, y - 116, 452, 202), 14, 14, paint(WHITE, 1, stroke=5))
        text(c, "PHILADELPHIA", 700, y - 40, 48, WHITE, font="sign")
        text(c, "56 km", 700, y + 50, 70, WHITE, font="sign")
    k = eback(prog(t, t2, t2 + .5))
    if k > 0: stamp(c, "VOLUNTARY", 1380, 470, 90, RED, k, rot=-8, scale=1.4 - .4 * k)
    m = eo(prog(t, t3, t3 + .5))
    if m > 0:
        label_box(c, "MOST PEOPLE SHRUGGED", 1380, 680, 44, INK, YEL, m)
        label_box(c, "METRIC BOARD CLOSED · 1982", 1380, 860, 40, WHITE, INK, eo(prog(t, t3 + 2, t3 + 2.5)))

def mars(c, t, D, ctx):
    background(c, NIGHT, .3)
    rnd = random.Random(4)
    for i in range(160):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        c.drawCircle(x, y, rnd.uniform(.8, 2.2), paint(WHITE, rnd.uniform(.3, .9)))
    # Mars
    c.drawCircle(1500, 1250, 760, paint(MARS)); c.drawCircle(1500, 1250, 790, paint(MARS, .2, stroke=40))
    a = eo(prog(t, 0, .5))
    stamp(c, "1999", 260, 150, 70, YEL, a, rot=-6)
    label_box(c, "MARS CLIMATE ORBITER", W / 2 + 200, 150, 44, INK, YEL, eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .4)))
    t2, t3, t4 = sent_t(ctx, 2), sent_t(ctx, 3), sent_t(ctx, 4)
    for i, (ts, s, clr) in enumerate([(t2, "lbf·s", RED), (t3, "N·s", BLUE)]):
        b = eback(prog(t, ts, ts + .5))
        if b <= 0: continue
        x = 420 + i * 560
        c.save(); c.translate(x, 430); c.scale(b, b)
        c.drawRoundRect(skia.Rect.MakeXYWH(-200, -120, 400, 240), 24, 24, paint(PAPER))
        text(c, s, 0, 30, 96, clr, font="Inter-Black")
        c.restore()
        text(c, ["SENT", "EXPECTED"][i], x, 610, 40, PAPER, font="Inter-Black", a=b)
    if t > t3 + .8:
        text(c, "≠", 700, 460, 120, YEL, font="Inter-Black", a=eo(prog(t, t3 + .8, t3 + 1.2)))
    # orbiter path
    k = eio(prog(t, t4 - .5, t4 + 3.5))
    if k > 0:
        x = lerp(1000, 1320, k); y = lerp(620, 860, k * k)
        c.save(); c.translate(x, y); c.rotate(30)
        c.drawRect(skia.Rect.MakeXYWH(-24, -20, 48, 40), paint(YEL))
        c.drawRect(skia.Rect.MakeXYWH(-90, -8, 60, 16), paint(BLUE)); c.drawRect(skia.Rect.MakeXYWH(30, -8, 60, 16), paint(BLUE))
        c.restore()
        if k > .6:
            g = prog(k, .6, 1)
            c.drawCircle(x, y, 30 + 50 * g, paint(YEL, .6 * (1 - g)))
        p = skia.Path(); p.moveTo(1000, 620); p.quadTo(1180, 640, x, y)
        pd = paint(PAPER, .5, stroke=3); pd.setPathEffect(skia.DashPathEffect.Make([12, 10], 0)); c.drawPath(p, pd)
    m = eo(prog(t, t4 + 2.5, t4 + 3))
    if m > 0: label_box(c, "TOO LOW · LOST", 1500, 880, 44, WHITE, RED, m)

def ending(c, t, D, ctx):
    background(c); dotted_grid(c)
    t1, t2, t3, t4 = (sent_t(ctx, i) for i in range(1, 5))
    b1 = eback(prog(t, t2 - .2, t2 + .4))
    if b1 > 0: bottle(c, 480, 560, b1)
    b2 = eback(prog(t, t3 - .2, t3 + .4))
    if b2 > 0:
        c.save(); c.translate(960, 560); c.scale(b2, b2)
        c.drawRoundRect(skia.Rect.MakeXYWH(-110, -150, 220, 300), 30, 30, paint(WHITE)); c.drawRoundRect(skia.Rect.MakeXYWH(-110, -150, 220, 300), 30, 30, paint(INK, 1, stroke=5))
        c.drawRect(skia.Rect.MakeXYWH(-125, -190, 250, 60), paint(BLUE))
        text(c, "500", 0, 10, 80, INK, font="Inter-Black"); text(c, "mg", 0, 80, 56, RED, font="Inter-Black")
        c.restore()
    b3 = eback(prog(t, t4 - .2, t4 + .4))
    if b3 > 0:
        c.save(); c.translate(1440, 560); c.scale(b3, b3)
        c.drawPath(poly_path([(-50, -170), (50, -170), (50, -60), (130, 150), (-130, 150), (-50, -60)]), paint(PAPER2))
        c.drawPath(poly_path([(-95, 50), (95, 50), (130, 150), (-130, 150)]), paint(GRN, .8))
        c.drawPath(poly_path([(-50, -170), (50, -170), (50, -60), (130, 150), (-130, 150), (-50, -60)]), paint(INK, 1, stroke=5))
        text(c, "mL", 0, -10, 50, INK, font="Inter-Black")
        c.restore()
    for i, (s, b) in enumerate([("SODA", b1), ("MEDICINE", b2), ("SCIENCE", b3)]):
        if b > 0: text(c, s, [480, 960, 1440][i], 860, 44, INK, font="Inter-Black", a=b)
    a = eo(prog(t, .1, .6))
    title(c, "LOOK AROUND", 150, a * (1 - eo(prog(t, t2 - .3, t2))), 64)
    t5 = sent_t(ctx, 5)
    f = eo(prog(t, t5, t5 + .5))
    if f > 0:
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), paint(PAPER, .93 * f))
        copper_cyl(c, 600, 520, 1.5, f)
        copper_rod(c, 1300, 520, 600, f)
        text(c, "TAKEN", 600, 760, 56, RED, font="Inter-Black", a=f)
        g = eo(prog(t, sent_t(ctx, 6), sent_t(ctx, 6) + .5))
        text(c, "STILL HERE", 1300, 760, 56, GRN, font="Inter-Black", a=g)

def outro(c, t, D, ctx):
    background(c); dotted_grid(c)
    a = eback(prog(t, 0, .6))
    c.save(); c.translate(W / 2, 470); c.scale(a, a)
    c.drawRoundRect(skia.Rect.MakeXYWH(-520, -150, 1040, 300), 40, 40, paint(INK))
    text(c, "WHAT SHOULD WE", 0, -20, 72, WHITE, font="Inter-Black")
    text(c, "DECODE NEXT?", 0, 80, 72, YEL, font="Inter-Black")
    c.restore()
    label_box(c, "TELL US IN THE COMMENTS", W / 2, 780, 44, WHITE, RED, eo(prog(t, sent_t(ctx, 1), sent_t(ctx, 1) + .4)))

def endcard(c, t, D, ctx):
    background(c, INK, .3)
    a = eo(prog(t, 0, .6))
    text(c, "THANKS FOR WATCHING", W / 2, 200, 62, PAPER, font="Inter-Black", a=a)
    for i, x in enumerate([560, 1360]):
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 340, 330, 680, 383), 18, 18, paint(PAPER, .12 * a))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 340, 330, 680, 383), 18, 18, paint(PAPER, .35 * a, stroke=3))
    text(c, "A new hidden story every week", W / 2, 860, 40, YEL, font="Inter-Bold", a=a)

SCENES = dict(hook_map=hook_map, hook_pirates=hook_pirates, hook_promise=hook_promise, chaos=chaos, constitution=constitution,
              jefferson=jefferson, france=france, cta=cta, voyage=voyage, storm=storm, montserrat=montserrat, auction=auction,
              myth=myth, lockin=lockin, twist=twist, act1975=act1975, mars=mars, ending=ending, outro=outro, endcard=endcard)

CHAPTERS = [("hook_map", "The holdouts"), ("chaos", "America's measuring mess"), ("jefferson", "Jefferson's decimal plan"),
            ("france", "France invents the meter"), ("voyage", "The kidnapped kilogram"), ("myth", "Myth vs. reality"),
            ("twist", "America is secretly metric"), ("act1975", "The 1975 attempt"), ("mars", "A $125M mix-up"),
            ("ending", "Look around")]
DARK_SCENES = {"cta", "endcard", "hook_pirates", "storm", "mars", "montserrat"}
