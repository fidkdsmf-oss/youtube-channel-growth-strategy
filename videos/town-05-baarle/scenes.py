"""In This Town #5: Baarle (Belgium / Netherlands, front-door rule)."""
import re, math, random
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|front|door|country|Belgian|Dutch|mess|two)$", re.I)
GY = 1250
NLC = (255, 236, 214)   # Netherlands land tint
BEC = (253, 218, 36)    # Belgian piece tint

def street(c, t):
    sky(c, (160, 206, 236), (230, 242, 248))
    cloud(c, 260, 420, 1.1); cloud(c, 820, 560, .8)
    ground(c, GY, (200, 196, 186), (180, 176, 166))

def border_line(c, x, y0, y1, a=1.0):
    """Baarle-style painted border: white crosses."""
    y = y0
    while y < y1:
        c.drawLine(x - 14, y - 14, x + 14, y + 14, paint(WHITE, a, stroke=7)); c.drawLine(x - 14, y + 14, x + 14, y - 14, paint(WHITE, a, stroke=7))
        c.drawLine(x - 14, y - 14, x + 14, y + 14, paint(INK, a * .3, stroke=2)); c.drawLine(x - 14, y + 14, x + 14, y - 14, paint(INK, a * .3, stroke=2))
        y += 46

def hook(c, t, D, ctx):
    street(c, t)
    x = W / 2
    house(c, x, GY, 520, 380, wall=(240, 228, 208), roof=(160, 70, 50), door=BROWN, lit=.2)
    # door slides left/right; flag above flips with it
    side = 1 if (t % 2.4) > 1.2 else -1
    k = eio(prog((t % 1.2), 0, .5))
    dx = lerp(-side * 120, side * 120, k) if t > .6 else -120
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 130, GY - 80, 260, 80), 6, 6, paint((240, 228, 208)))
    c.drawRoundRect(skia.Rect.MakeXYWH(x + dx - 40, GY - 140, 80, 140), 8, 8, paint(BROWN))
    c.drawCircle(x + dx + 22, GY - 70, 5, paint(YEL))
    flag(c, x + dx - 70, GY - 560, "BE" if dx < 0 else "NL", 140, 94)
    c.drawLine(x + dx - 70, GY - 560, x + dx - 70, GY - 380, paint(INK, 1, stroke=6))
    big_word(c, "DOOR = COUNTRY", W / 2, 330, 90, RED, k=eback(prog(t, 1.0, 1.6)), a=prog(t, 1.0, 1.2), outline=WHITE)

def blob(cx, cy, r, seed, pts=14):
    rr = random.Random(seed); p = skia.Path()
    for i in range(pts):
        a = i * 2 * math.pi / pts; q = r * rr.uniform(.7, 1.15)
        x, y = cx + q * math.cos(a), cy + q * math.sin(a)
        p.moveTo(x, y) if i == 0 else p.lineTo(x, y)
    p.close(); return p

def intro(c, t, D, ctx):
    c.clear(col((210, 226, 236)))
    town_tag(c, "BAARLE", "BELGIUM · NETHERLANDS", a=prog(t, .1, .4), y=260)
    flag(c, 160, 420, "NL", 150, 100, prog(t, .6, .9)); flag(c, W - 310, 420, "BE", 150, 100, prog(t, .9, 1.2))
    # simple map: NL top, BE bottom, then the border goes crazy
    c.drawRect(skia.Rect.MakeLTRB(80, 560, W - 80, 1400), paint(NLC))
    mess = prog(t, 3.1, 4.6)
    p = skia.Path(); p.moveTo(80, 1000)
    for i in range(1, 60):
        x = 80 + i * (W - 160) / 59
        y = 1000 + mess * (120 * math.sin(i * 1.7) + 80 * math.sin(i * 3.1 + 1) + 60 * math.cos(i * 5.3))
        p.lineTo(x, y)
    p.lineTo(W - 80, 1400); p.lineTo(80, 1400); p.close()
    c.drawPath(p, paint(BEC))
    c.drawRect(skia.Rect.MakeLTRB(80, 560, W - 80, 1400), paint(INK, 1, stroke=6))
    text(c, "NETHERLANDS", W / 2, 680, 50, INK, font="Inter-Black")
    text(c, "BELGIUM", W / 2, 1360, 50, INK, font="Inter-Black")
    if t > 3.4:
        stamp(c, "A MESS", W / 2, 1000, 96, RED, a=prog(t, 3.4, 3.6), scale=lerp(1.6, 1, eo(prog(t, 3.4, 3.8))))

ENCL = [(r.uniform(160, 920), r.uniform(560, 1250), r.uniform(26, 62)) for r in [random.Random(5)] for _ in range(22)]

def enclaves(c, t, D, ctx):
    c.clear(col((210, 226, 236)))
    c.drawRoundRect(skia.Rect.MakeLTRB(70, 470, W - 70, 1330), 30, 30, paint(NLC))
    text(c, "NETHERLANDS", W / 2, 420, 46, INK, font="Inter-Black")
    n = int(22 * prog(t, .3, 3.0))
    for i, (x, y, r) in enumerate(ENCL[:n]):
        k = eback(prog(t, .3 + i * .12, .6 + i * .12))
        c.drawPath(blob(x, y, r * k, i), paint(BEC)); c.drawPath(blob(x, y, r * k, i), paint(INK, .6, stroke=3))
    if n: label_box(c, f"{n} PIECES OF BELGIUM", W / 2, 300, 50, fg=INK, bg=BEC, font="Inter-Black", a=prog(t, .3, .6))
    # Dutch pieces inside some Belgian pieces
    if t > 4.0:
        for j, i in enumerate((2, 7, 11, 15, 19)):
            x, y, r = ENCL[i]; k = eback(prog(t, 4.0 + j * .25, 4.4 + j * .25))
            c.drawPath(blob(x, y, r * .45 * k, i + 99), paint((174, 28, 40))); c.drawPath(blob(x, y, r * .45 * k, i + 99), paint(WHITE, 1, stroke=2))
        label_box(c, "+ DUTCH PIECES INSIDE THOSE", W / 2, 1400, 40, bg=(174, 28, 40), a=prog(t, 4.2, 4.6), font="Inter-Black")

def rule(c, t, D, ctx):
    street(c, t)
    bx = 560
    # two houses and a shop, the border runs through the middle one
    house(c, 200, GY, 260, 240, wall=(236, 220, 200), roof=(150, 80, 60))
    house(c, bx, GY, 380, 300, wall=(240, 232, 216), roof=(120, 70, 60), door_side=-1)
    house(c, 920, GY, 260, 220, wall=(220, 232, 214), roof=(90, 110, 80))
    border_line(c, bx + 20, GY - 420, GY + 280, prog(t, .2, .6))
    text(c, "NL", bx - 180, 600, 70, (33, 70, 139), font="Inter-Black", a=prog(t, .3, .6))
    text(c, "BE", bx + 220, 600, 70, INK, font="Inter-Black", a=prog(t, .3, .6))
    if 3.0 < t < 5.6:
        big_word(c, "?", bx + 20, 760, 220, RED, k=eback(prog(t, 3.0, 3.4)), a=1, outline=WHITE)
    if t > 5.6:
        # highlight the front door + its flag
        dx = bx - 106
        if t < 7.4: c.drawRoundRect(skia.Rect.MakeXYWH(dx - 34, GY - 86, 68, 92), 10, 10, paint(YEL, .9, stroke=8))
        flag(c, dx - 60, GY - 560, "NL", 120, 80, prog(t, 5.7, 6.0))
    if t > 7.2:
        # a resident carries the door across the line
        p = prog(t, 7.4, 10.0)
        x = lerp(bx - 106, bx + 140, eio(p))
        if p > 0: c.drawRect(skia.Rect.MakeXYWH(bx - 136, GY - 80, 60, 80), paint((240, 232, 216)))
        if p < 1:
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 26, GY - 200, 52, 80), 6, 6, paint(BROWN))
        else:
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 22, GY - 74, 44, 74), 6, 6, paint(BROWN))
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 34, GY - 86, 68, 92), 10, 10, paint(YEL, .9, stroke=8))
        person(c, x + (60 if p < 1 else 110), GY + 60, .95, t, walk=1.5 if 0 < p < 1 else 0, face=1, mood="smile", **townsfolk(17))
        if p >= 1:
            flag(c, bx + 160, GY - 560, "BE", 120, 80, prog(t, 10.0, 10.3))

def twodoor(c, t, D, ctx):
    street(c, t)
    x = W / 2
    house(c, x, GY, 560, 400, wall=(244, 232, 212), roof=(150, 70, 50), lit=.3)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 50, GY - 160, 100, 160), 8, 8, paint(BROWN))
    border_line(c, x, GY - 620, GY + 280, prog(t, .2, .6))
    if t > 3.0:
        k = eback(prog(t, 3.0, 3.5))
        # Dutch-style blue house-number plate and Belgian-style plate
        c.save(); c.translate(x - 160, GY - 230); c.scale(k, k)
        c.drawRoundRect(skia.Rect.MakeXYWH(-60, -50, 120, 100), 12, 12, paint((33, 70, 139))); text(c, "19", 0, 26, 70, WHITE, font="Inter-Black"); c.restore()
        c.save(); c.translate(x + 160, GY - 230); c.scale(k, k)
        c.drawRoundRect(skia.Rect.MakeXYWH(-60, -50, 120, 100), 12, 12, paint(WHITE)); c.drawRoundRect(skia.Rect.MakeXYWH(-60, -50, 120, 100), 12, 12, paint(INK, 1, stroke=5))
        text(c, "2", 0, 26, 70, INK, font="Inter-Black"); c.restore()
    if t > 5.2:
        flag(c, x - 260, 460, "NL", 160, 106, prog(t, 5.6, 5.9))
        flag(c, x + 100, 460, "BE", 160, 106, prog(t, 5.2, 5.5))
    person(c, x - 330, GY + 70, .9, t, wave=prog(t, 1.0, 1.6), **townsfolk(22))
    person(c, x + 330, GY + 70, .9, t, wave=prog(t, 1.3, 1.9), face=-1, **townsfolk(23))
    big_word(c, "2 ADDRESSES", W / 2, 320, 90, RED, k=eback(prog(t, 3.1, 3.7)), a=prog(t, 3.1, 3.3), outline=WHITE)

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, enclaves=enclaves, rule=rule, twodoor=twodoor, outro=outro)
