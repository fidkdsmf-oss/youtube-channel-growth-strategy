"""Cartoon townsfolk and scenery for the vertical "In This Town" Shorts series.
Everything is drawn procedurally with skia: original characters, no third-party art."""
import math, random
import skia
from gfx import *

SKINS = [(247, 214, 180), (232, 183, 140), (198, 140, 98), (150, 98, 66), (110, 72, 48), (255, 224, 196)]
SHIRTS = [RED, BLUE, YEL, GRN, (232, 118, 58), (120, 88, 168), (64, 160, 170), (220, 96, 140)]
PANTS = [INK, (60, 70, 100), (90, 70, 50), (70, 90, 80), (40, 44, 52)]
HAIRS = [(40, 30, 24), (92, 58, 32), (200, 150, 70), (20, 20, 22), (150, 60, 30), (180, 180, 185)]
SKY = (196, 224, 240)
SNOW = (250, 252, 255)
CHEEK = (240, 130, 120)


def _arc(c, cx, cy, r, a0, sweep, p):
    c.drawArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, sweep, False, p)


def person(c, x, y, s=1.0, t=0.0, skin=None, shirt=RED, pants=INK, hair=(40, 30, 24), hair_style="short",
           walk=0.0, face=0, wave=0.0, arms_up=0.0, mood="smile", hat=None, hat_color=None, prop=None,
           coat=False, a=1.0, seed=0, jump=0.0, scarf=None):
    """Feet at (x, y). ~200*s px tall. walk = steps per second (0 = standing). face = -1/0/1 (look left/front/right)."""
    skin = skin or SKINS[seed % len(SKINS)]
    c.save(); c.translate(x, y - jump * 60 * s); c.scale(s, s)
    if a < 1: c.saveLayerAlpha(None, int(255 * clamp(a)))
    ph = t * walk * math.pi * 2 + seed
    bob = -abs(math.sin(ph)) * 5 if walk else math.sin(t * 2.2 + seed) * 1.5
    c.translate(0, bob)
    # shadow
    sp = paint(INK, .18); c.drawOval(skia.Rect.MakeLTRB(-36, -6 - bob, 36, 8 - bob), sp)
    # legs
    hip_y = -54
    for side, sgn in ((-1, 1), (1, -1)):
        ang = math.sin(ph) * .55 * sgn if walk else 0
        hx = side * 12
        fx = hx + math.sin(ang) * 52; fy = hip_y + math.cos(ang) * 52
        c.drawLine(hx, hip_y, fx, fy, paint(pants, 1, stroke=17))
        c.drawOval(skia.Rect.MakeXYWH(fx - 12 + face * 5, fy - 5, 26, 13), paint(BLACK))
    # torso
    body_col = shirt
    torso = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-30, -124, 30, -46), 24, 24)
    c.drawRRect(torso, paint(body_col))
    if coat:
        c.drawLine(0, -118, 0, -50, paint(mixc(body_col, INK, .35), 1, stroke=3))
        for yy in (-100, -82, -64): c.drawCircle(5, yy, 3, paint(mixc(body_col, INK, .5)))
    if scarf:
        c.drawRoundRect(skia.Rect.MakeXYWH(-26, -126, 52, 16), 8, 8, paint(scarf))
        c.drawRoundRect(skia.Rect.MakeXYWH(8, -118, 13, 34), 6, 6, paint(scarf))
    # arms
    for side in (-1, 1):
        sx_, sy_ = side * 26, -112
        if side == 1 and wave > 0:
            k = clamp(wave)
            ang = lerp(.25, 2.6 + .35 * math.sin(t * 12), k)
        elif arms_up > 0:
            ang = lerp(.25, 2.5 + .2 * math.sin(t * 9 + side), clamp(arms_up))
        else:
            ang = .22 + (math.sin(ph) * .5 * side if walk else .03 * math.sin(t * 2 + side))
        hx = sx_ + side * math.sin(ang) * 46; hy = sy_ + math.cos(ang) * 46
        c.drawLine(sx_, sy_, hx, hy, paint(mixc(body_col, INK, .12), 1, stroke=15))
        c.drawCircle(hx, hy, 8.5, paint(skin))
        if prop and side == 1 and wave == 0 and arms_up == 0:
            _prop(c, prop, hx, hy, t)
    # head
    hy0 = -156
    if hair_style == "long":
        c.drawRoundRect(skia.Rect.MakeLTRB(-35, hy0 - 30, 35, hy0 + 34), 26, 26, paint(hair))
    c.drawCircle(0, hy0, 33, paint(skin))
    if hair_style in ("short", "long", "bun", "curly"):
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-34, hy0 - 35, 34, hy0 + 30), 180, 180); p.close()
        c.save(); c.clipPath(p, doAntiAlias=True)
        c.drawCircle(0, hy0 - 6, 34, paint(hair)); c.restore()
        if hair_style == "bun": c.drawCircle(0, hy0 - 40, 13, paint(hair))
        if hair_style == "curly":
            for k in range(7):
                c.drawCircle(-30 + k * 10, hy0 - 22 - 6 * math.sin(k * 1.3), 9, paint(hair))
    elif hair_style == "bald":
        pass
    # face
    fx = face * 7
    blink = (t * .7 + seed * .37) % 3.3 < .12
    for ex in (-11, 11):
        if blink: c.drawLine(fx + ex - 4, hy0 + 2, fx + ex + 4, hy0 + 2, paint(INK, 1, stroke=3))
        else: c.drawCircle(fx + ex, hy0 + 1, 4.3, paint(INK))
    c.drawCircle(fx - 19, hy0 + 12, 5.5, paint(CHEEK, .45)); c.drawCircle(fx + 19, hy0 + 12, 5.5, paint(CHEEK, .45))
    mp = paint(INK, 1, stroke=3.2)
    if mood == "smile": _arc(c, fx, hy0 + 9, 9, 20, 140, mp)
    elif mood == "sad": _arc(c, fx, hy0 + 22, 8, 210, 120, mp)
    elif mood == "wow": c.drawOval(skia.Rect.MakeXYWH(fx - 5.5, hy0 + 11, 11, 13), paint(INK))
    elif mood == "flat": c.drawLine(fx - 7, hy0 + 15, fx + 7, hy0 + 15, mp)
    # hats
    hc = hat_color or RED
    if hat == "beanie":
        c.drawRoundRect(skia.Rect.MakeLTRB(-35, hy0 - 40, 35, hy0 - 8), 18, 18, paint(hc))
        c.drawRoundRect(skia.Rect.MakeLTRB(-37, hy0 - 16, 37, hy0 - 4), 5, 5, paint(mixc(hc, WHITE, .3)))
        c.drawCircle(0, hy0 - 42, 9, paint(WHITE))
    elif hat == "cap":
        c.drawRoundRect(skia.Rect.MakeLTRB(-33, hy0 - 38, 33, hy0 - 12), 16, 16, paint(hc))
        c.drawRoundRect(skia.Rect.MakeXYWH(face * 14 - 6 + (8 if face >= 0 else -40), hy0 - 18, 40, 9), 4, 4, paint(mixc(hc, INK, .25)))
    elif hat == "hard":
        _arc(c, 0, hy0 - 8, 36, 180, 180, paint(YEL))
        c.drawRect(skia.Rect.MakeLTRB(-36, hy0 - 10, 36, hy0 - 4), paint(YEL))
        c.drawRect(skia.Rect.MakeLTRB(-40, hy0 - 6, 40, hy0), paint(mixc(YEL, INK, .2)))
        c.drawCircle(0, hy0 - 30, 6, paint(WHITE))
    elif hat == "hood":
        p = skia.Path(); p.addCircle(0, hy0, 44); p2 = skia.Path(); p2.addOval(skia.Rect.MakeLTRB(-27, hy0 - 26, 27, hy0 + 30))
        p = skia.Op(p, p2, skia.PathOp.kDifference_PathOp)
        c.drawPath(p, paint(hc))
    if a < 1: c.restore()
    c.restore()


def _prop(c, kind, hx, hy, t):
    if kind == "rifle":
        c.save(); c.translate(hx, hy); c.rotate(-60)
        c.drawRoundRect(skia.Rect.MakeXYWH(-20, -5, 96, 9), 3, 3, paint(BROWN))
        c.drawRect(skia.Rect.MakeXYWH(40, -4, 70, 5), paint(INK))
        c.restore()
    elif kind == "phone":
        c.drawRoundRect(skia.Rect.MakeXYWH(hx - 9, hy - 30, 18, 30), 4, 4, paint(INK))
        c.drawRoundRect(skia.Rect.MakeXYWH(hx - 6, hy - 27, 12, 22), 2, 2, paint((120, 200, 255)))
    elif kind == "pick":
        c.save(); c.translate(hx, hy); c.rotate(-30 + 25 * math.sin(t * 6))
        c.drawRect(skia.Rect.MakeXYWH(-4, -70, 8, 80), paint(BROWN))
        p = skia.Path(); p.moveTo(-36, -62); p.quadTo(0, -86, 36, -62); p.lineTo(30, -56); p.quadTo(0, -74, -30, -56); p.close()
        c.drawPath(p, paint(GREY)); c.restore()
    elif kind == "bag":
        c.drawRoundRect(skia.Rect.MakeXYWH(hx - 16, hy, 32, 34), 6, 6, paint(BROWN))
        _arc(c, hx, hy + 2, 10, 180, 180, paint(BROWN, 1, stroke=3))
    elif kind == "letter":
        c.drawRect(skia.Rect.MakeXYWH(hx - 18, hy - 12, 36, 24), paint(WHITE))
        c.drawLine(hx - 18, hy - 12, hx, hy + 2, paint(INK, .5, stroke=2)); c.drawLine(hx + 18, hy - 12, hx, hy + 2, paint(INK, .5, stroke=2))
    elif kind == "lantern":
        c.drawLine(hx, hy, hx, hy + 18, paint(INK, 1, stroke=2))
        c.drawRoundRect(skia.Rect.MakeXYWH(hx - 10, hy + 16, 20, 26), 5, 5, paint(YEL))


def townsfolk(i):
    """Deterministic varied look for crowd member i."""
    r = random.Random(i * 7919 + 3)
    return dict(skin=r.choice(SKINS), shirt=r.choice(SHIRTS), pants=r.choice(PANTS), hair=r.choice(HAIRS),
                hair_style=r.choice(["short", "short", "long", "bun", "curly", "bald"]), seed=i)


def winter(i):
    d = townsfolk(i); r = random.Random(i * 31 + 1)
    d.update(coat=True, hat=r.choice(["beanie", "beanie", "hood", None]), hat_color=r.choice(SHIRTS), scarf=r.choice([None, RED, YEL, BLUE]))
    return d


# ---------- scenery ----------
def sky(c, top=(150, 200, 232), bottom=(222, 238, 246)):
    sh = skia.GradientShader.MakeLinear([(0, 0), (0, H)], [col(top), col(bottom)])
    c.drawPaint(skia.Paint(Shader=sh))


def ground(c, y, color=(222, 210, 186), edge=None):
    c.drawRect(skia.Rect.MakeLTRB(-200, y, W + 200, H + 200), paint(color))
    if edge: c.drawRect(skia.Rect.MakeLTRB(-200, y, W + 200, y + 10), paint(edge))


def mountains(c, base, peaks, color=(120, 140, 170), snow=True, a=1.0):
    """peaks: list of (x, height, halfwidth)."""
    for (x, h, hw) in peaks:
        p = poly_path([(x - hw, base), (x, base - h), (x + hw, base)])
        c.drawPath(p, paint(color, a))
        if snow:
            k = .3
            c.drawPath(poly_path([(x - hw * k, base - h * (1 - k)), (x, base - h), (x + hw * k, base - h * (1 - k)),
                                  (x + hw * k * .4, base - h * (1 - k) + 18), (x, base - h * (1 - k) + 4),
                                  (x - hw * k * .5, base - h * (1 - k) + 20)]), paint(SNOW, a))


def snowfall(c, t, n=90, speed=90, a=.9, wind=30, seed=1, size=1.0):
    r = random.Random(seed)
    for i in range(n):
        x0 = r.uniform(-100, W + 100); y0 = r.uniform(0, H); sp = r.uniform(.6, 1.4); rad = r.uniform(3, 8) * size
        y = (y0 + t * speed * sp) % (H + 40) - 20
        x = (x0 + t * wind * sp + 18 * math.sin(t * 1.3 + i)) % (W + 200) - 100
        c.drawCircle(x, y, rad, paint(SNOW, a))


def cloud(c, x, y, s=1.0, a=.95, color=WHITE):
    for dx, dy, r in ((-60, 10, 42), (-10, -14, 56), (48, 6, 44), (0, 22, 46)):
        c.drawCircle(x + dx * s, y + dy * s, r * s, paint(color, a))


def sun(c, x, y, r=70, t=0, color=YEL, a=1.0):
    for k in range(12):
        ang = k * math.pi / 6 + t * .3
        c.drawLine(x + math.cos(ang) * (r + 18), y + math.sin(ang) * (r + 18), x + math.cos(ang) * (r + 44), y + math.sin(ang) * (r + 44),
                   paint(color, a, stroke=10))
    c.drawCircle(x, y, r, paint(color, a))


def pine(c, x, y, s=1.0, color=GRN, snow=False):
    c.drawRect(skia.Rect.MakeXYWH(x - 8 * s, y - 30 * s, 16 * s, 30 * s), paint(BROWN))
    for k in range(3):
        w = (70 - k * 16) * s; yy = y - 24 * s - k * 40 * s
        c.drawPath(poly_path([(x - w, yy), (x, yy - 70 * s), (x + w, yy)]), paint(color))
        if snow: c.drawPath(poly_path([(x - w * .35, yy - 46 * s), (x, yy - 70 * s), (x + w * .35, yy - 46 * s)]), paint(SNOW))


def house(c, x, y, w=200, h=170, wall=(236, 200, 150), roof=RED, door=BROWN, lit=0.0, door_side=0, a=1.0, flag=None):
    """x = center, y = ground. Returns door rect center."""
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h, w, h), paint(wall, a))
    c.drawPath(poly_path([(x - w / 2 - 18, y - h), (x, y - h - w * .42), (x + w / 2 + 18, y - h)]), paint(roof, a))
    dx = x + door_side * w * .28
    c.drawRoundRect(skia.Rect.MakeXYWH(dx - 22, y - 74, 44, 74), 6, 6, paint(door, a))
    c.drawCircle(dx + 12, y - 38, 3.5, paint(YEL, a))
    for wx in ((-1, 1) if door_side == 0 else (-door_side,)):
        cx = x + wx * w * .28
        c.drawRoundRect(skia.Rect.MakeXYWH(cx - 24, y - h + 30, 48, 44), 5, 5, paint(mixc((150, 190, 220), YEL, lit), a))
        c.drawLine(cx, y - h + 30, cx, y - h + 74, paint(wall, a, stroke=3))
    return dx, y - 37


def tower(c, x, y, w, h, floors, color=(234, 228, 214), win=(120, 150, 180), lit=None, t=0, cols=6, a=1.0, roof=None):
    """Big apartment block. lit(f, k) -> 0..1 window light."""
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 14, y - h + 16, w, h), paint(INK, .18 * a))
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h, w, h), paint(color, a))
    fh = h / floors
    for f in range(floors):
        for k in range(cols):
            wx = x - w / 2 + (k + .5) * w / cols; wy = y - (f + 1) * fh + fh * .22
            lv = lit(f, k) if lit else 0
            c.drawRect(skia.Rect.MakeXYWH(wx - w / cols * .3, wy, w / cols * .6, fh * .52), paint(mixc(win, YEL, lv), a))
    if roof: c.drawRect(skia.Rect.MakeXYWH(x - w / 2 - 6, y - h - 12, w + 12, 14), paint(roof, a))


def ban(c, x, y, r=60, a=1.0, color=RED):
    c.drawCircle(x, y, r, paint(color, a, stroke=r * .18))
    c.drawLine(x - r * .7, y - r * .7, x + r * .7, y + r * .7, paint(color, a, stroke=r * .18))


def town_tag(c, name, sub=None, a=1.0, y=250, sub_color=INK):
    """Location card under the series pill."""
    if a <= 0: return
    w = label_box(c, name, W / 2, y, size=50, fg=WHITE, bg=INK, a=a, font="Inter-Black", pad=30)
    if sub: text(c, sub, W / 2, y + 74, 34, sub_color, font="Inter-Bold", a=a * .85)


def big_word(c, s, x, y, size=120, color=INK, a=1.0, k=1.0, font="Inter-Black", outline=None):
    if a <= 0: return
    c.save(); c.translate(x, y); sc = lerp(.6, 1, eback(k)); c.scale(sc, sc)
    if outline:
        f = skia.Font(tf(font), size); w = f.measureText(s)
        p = paint(outline, a, stroke=size * .14)
        c.drawString(s, -w / 2, size * .36, f, p)
    text(c, s, 0, size * .36, size, color, font=font, a=a)
    c.restore()


def counter(c, val, x, y, size=110, color=INK, a=1.0, suffix=""):
    text(c, f"{int(round(val)):,}{suffix}", x, y, size, color, font="Inter-Black", a=a)


def series_outro(c, t, D):
    """Shared closing scene: crowd of townsfolk waving + follow prompt."""
    sky(c, (255, 214, 120), (250, 236, 200))
    sun(c, W / 2, 620, 110, t, (255, 190, 60))
    ground(c, 1180, (120, 170, 110), (100, 150, 92))
    for i in range(7):
        hx = 140 + i * 135; hh = 150 + (i * 37) % 70
        house(c, hx, 1180, 120, hh, wall=[(236, 200, 150), (200, 220, 236), (240, 220, 200), (220, 236, 200)][i % 4],
              roof=[RED, BLUE, GRN, (232, 118, 58)][i % 4])
    for i in range(9):
        k = eback(prog(t, .08 * i, .08 * i + .5))
        person(c, 110 + i * 108, lerp(1500, 1330, k), .85, t, wave=prog(t, .5 + .05 * i, 1.0 + .05 * i), **townsfolk(i + 40))
    k = eback(prog(t, .2, .8))
    big_word(c, "FOLLOW", W / 2, 360, 128, RED, k=k, a=prog(t, .2, .4))
    big_word(c, "1 STRANGE TOWN", W / 2, 500, 78, INK, k=eback(prog(t, .4, 1.0)), a=prog(t, .4, .6))
    big_word(c, "EVERY DAY", W / 2, 600, 78, INK, k=eback(prog(t, .55, 1.1)), a=prog(t, .55, .75))


# ---------- props shared by several towns ----------
def polar_bear(c, x, y, s=1.0, t=0.0, face=-1, walk=0.0):
    c.save(); c.translate(x, y); c.scale(s * (-1 if face < 0 else 1), s)
    ph = t * walk * math.pi * 2
    fur = (246, 244, 236); sh = (214, 214, 206)
    for i, lx in enumerate((-70, -36, 40, 76)):
        sw = math.sin(ph + i * math.pi) * 10 if walk else 0
        c.drawRoundRect(skia.Rect.MakeXYWH(lx - 15 + sw, -60, 30, 62), 14, 14, paint(sh if i % 2 else fur))
    c.drawOval(skia.Rect.MakeLTRB(-110, -150, 110, -40), paint(fur))
    c.drawOval(skia.Rect.MakeLTRB(70, -170, 160, -96), paint(fur))
    c.drawCircle(88, -162, 14, paint(fur)); c.drawCircle(88, -162, 7, paint(sh))
    c.drawCircle(122, -140, 6, paint(INK)); c.drawCircle(158, -128, 9, paint(INK))
    c.restore()

def cat(c, x, y, s=1.0, t=0.0, color=(232, 140, 60)):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawPath(_tail(t), paint(color, 1, stroke=14))
    c.drawOval(skia.Rect.MakeLTRB(-50, -100, 50, 0), paint(color))
    c.drawCircle(0, -125, 44, paint(color))
    for sx_ in (-1, 1):
        c.drawPath(poly_path([(sx_ * 40, -140), (sx_ * 34, -186), (sx_ * 8, -160)]), paint(color))
        c.drawCircle(sx_ * 16, -130, 6, paint(INK))
        c.drawLine(sx_ * 18, -112, sx_ * 60, -118, paint(INK, .6, stroke=2)); c.drawLine(sx_ * 18, -108, sx_ * 60, -100, paint(INK, .6, stroke=2))
    c.drawPath(poly_path([(-7, -116), (7, -116), (0, -108)]), paint(CHEEK))
    c.restore()

def _tail(t):
    p = skia.Path(); p.moveTo(40, -20); p.cubicTo(100, -20, 90, -90 + 20 * math.sin(t * 3), 70, -120 + 20 * math.sin(t * 3)); return p

def plane(c, x, y, s=1.0, color=WHITE, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-120, -22, 240, 44), 22, 22, paint(color, a))
    c.drawPath(poly_path([(-20, -10), (40, -10), (-30, -100), (-60, -100)]), paint(RED, a))
    c.drawPath(poly_path([(-20, 10), (40, 10), (-30, 90), (-60, 90)]), paint(mixc(RED, INK, .2), a))
    c.drawPath(poly_path([(-120, -10), (-90, -10), (-120, -70), (-140, -70)]), paint(RED, a))
    for k in range(5): c.drawCircle(-50 + k * 30, -4, 7, paint(BLUE, a))
    c.restore()

def thermometer(c, x, y, val, vmin=0, vmax=120, h=360, color=RED, a=1.0, label=None):
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 26, y - h, 52, h), 26, 26, paint(WHITE, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 26, y - h, 52, h), 26, 26, paint(INK, a, stroke=6))
    k = clamp((val - vmin) / (vmax - vmin))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 13, y - 30 - (h - 60) * k, 26, (h - 60) * k + 30), 13, 13, paint(color, a))
    c.drawCircle(x, y + 10, 46, paint(color, a)); c.drawCircle(x, y + 10, 46, paint(INK, a, stroke=6))
    if label: text(c, label, x, y + 110, 64, color, font="Inter-Black", a=a)

def wifi_icon(c, x, y, s=1.0, color=INK, a=1.0, k=1.0):
    for i in range(3):
        if k * 3 > i:
            r = (30 + i * 30) * s
            c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), 225, 90, False, paint(color, a, stroke=13 * s))
    c.drawCircle(x, y, 10 * s, paint(color, a))

def phone_icon(c, x, y, s=1.0, a=1.0, bars=4):
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 40 * s, y - 75 * s, 80 * s, 150 * s), 14 * s, 14 * s, paint(INK, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 32 * s, y - 62 * s, 64 * s, 118 * s), 6 * s, 6 * s, paint((140, 210, 255), a))
    for i in range(4):
        hh = (10 + i * 9) * s
        c.drawRect(skia.Rect.MakeXYWH(x - 26 * s + i * 14 * s, y - 30 * s - hh, 10 * s, hh), paint(INK if i < bars else WHITE, a))

def microwave(c, x, y, s=1.0, a=1.0):
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 80 * s, y - 55 * s, 160 * s, 110 * s), 12 * s, 12 * s, paint(GREY, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 68 * s, y - 43 * s, 100 * s, 86 * s), 8 * s, 8 * s, paint(INK, a))
    for k in range(3): c.drawCircle(x + 54 * s, y - 25 * s + k * 25 * s, 7 * s, paint(WHITE, a))

def flag(c, x, y, kind, w=150, h=100, a=1.0, wave=0.0, t=0.0):
    c.save(); c.translate(x, y)
    if kind == "BE":
        cols = [(20, 20, 20), (253, 218, 36), (239, 51, 64)]
        for i, cc in enumerate(cols): c.drawRect(skia.Rect.MakeXYWH(i * w / 3, 0, w / 3 + 1, h), paint(cc, a))
    elif kind in ("NL", "DE", "IN"):
        cols = {"NL": [(174, 28, 40), (255, 255, 255), (33, 70, 139)], "DE": [(20, 20, 20), (221, 0, 0), (255, 206, 0)],
                "IN": [(255, 153, 51), (255, 255, 255), (19, 136, 8)]}[kind]
        for i, cc in enumerate(cols): c.drawRect(skia.Rect.MakeXYWH(0, i * h / 3, w, h / 3 + 1), paint(cc, a))
        if kind == "IN": c.drawCircle(w / 2, h / 2, h * .12, paint((0, 0, 128), a, stroke=max(2, h * .03)))
    elif kind == "CH":
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), paint((218, 41, 28), a)); m = min(w, h)
        c.drawRect(skia.Rect.MakeXYWH(w / 2 - m * .1, h / 2 - m * .32, m * .2, m * .64), paint(WHITE, a))
        c.drawRect(skia.Rect.MakeXYWH(w / 2 - m * .32, h / 2 - m * .1, m * .64, m * .2), paint(WHITE, a))
    elif kind in ("NO", "SE"):
        bg, fg, inner = ((186, 12, 47), WHITE, (0, 32, 91)) if kind == "NO" else ((0, 106, 167), (254, 204, 0), None)
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), paint(bg, a))
        c.drawRect(skia.Rect.MakeXYWH(w * .28, 0, h * .24, h), paint(fg, a)); c.drawRect(skia.Rect.MakeXYWH(0, h * .38, w, h * .24), paint(fg, a))
        if inner:
            c.drawRect(skia.Rect.MakeXYWH(w * .28 + h * .06, 0, h * .12, h), paint(inner, a)); c.drawRect(skia.Rect.MakeXYWH(0, h * .44, w, h * .12), paint(inner, a))
    elif kind == "US":
        for i in range(7): c.drawRect(skia.Rect.MakeXYWH(0, i * h / 6.5, w, h / 13), paint((178, 34, 52), a))
        for i in range(6): c.drawRect(skia.Rect.MakeXYWH(0, (i + .5) * h / 6.5, w, h / 13), paint(WHITE, a))
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w * .42, h * .54), paint((60, 59, 110), a))
        for yy in range(3):
            for xx in range(4): c.drawCircle(w * .06 + xx * w * .1, h * .1 + yy * h * .16, max(1.5, h * .025), paint(WHITE, a))
    elif kind == "CA":
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), paint(WHITE, a))
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w / 4, h), paint((216, 6, 33), a)); c.drawRect(skia.Rect.MakeXYWH(w * .75, 0, w / 4, h), paint((216, 6, 33), a))
        cx, cy, r = w / 2, h / 2, h * .3
        pts = [(cx, cy - r), (cx + r * .3, cy - r * .3), (cx + r, cy - r * .5), (cx + r * .6, cy + r * .2), (cx + r * .8, cy + r * .5),
               (cx + r * .1, cy + r * .4), (cx + r * .08, cy + r), (cx - r * .08, cy + r), (cx - r * .1, cy + r * .4), (cx - r * .8, cy + r * .5),
               (cx - r * .6, cy + r * .2), (cx - r, cy - r * .5), (cx - r * .3, cy - r * .3)]
        c.drawPath(poly_path(pts), paint((216, 6, 33), a))
    c.drawRect(skia.Rect.MakeXYWH(0, 0, w, h), paint(INK, a * .5, stroke=3))
    c.restore()
