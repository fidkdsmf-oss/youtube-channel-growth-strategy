"""In This Town #10: Nongriat, Meghalaya (living root bridges)."""
import re, math, random
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|grow|roots|wettest|rot|years|two|stronger|double|decker)$", re.I)
GY = 1250
JUNGLE = (40, 110, 70)
LEAF = (60, 150, 80)
ROOT = (120, 84, 56)
RIVER = (90, 160, 200)

def jungle(c, t, rain=0.0, flood=0.0):
    sky(c, (150, 190, 200), (210, 230, 226))
    for i in range(9):
        x = i * 140 - 40; r = 140 + (i * 37) % 60
        c.drawCircle(x, 640 + (i % 3) * 30, r, paint(mixc(JUNGLE, LEAF, (i % 3) / 3)))
    # banks
    c.drawPath(poly_path([(-50, 900), (330, 920), (380, H), (-50, H)]), paint((100, 140, 80)))
    c.drawPath(poly_path([(W + 50, 900), (750, 920), (700, H), (W + 50, H)]), paint((100, 140, 80)))
    # river
    ry = lerp(1180, 1000, flood)
    c.drawPath(poly_path([(340, ry), (740, ry), (720, H), (360, H)]), paint(RIVER))
    for k in range(5):
        x = 380 + ((t * 120 + k * 80) % 320)
        c.drawLine(x, ry + 40 + k * 60, x + 40, ry + 40 + k * 60, paint(WHITE, .5, stroke=4))
    if rain > 0:
        rr = random.Random(5)
        for i in range(120):
            x = rr.uniform(0, W); y = (rr.uniform(0, H) + t * 1400) % H
            c.drawLine(x, y, x - 8, y + 34, paint((220, 236, 255), .6 * rain, stroke=3))

def tree(c, x, y, s=1.0, side=1):
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 40 * s, y - 380 * s, 80 * s, 380 * s), 30 * s, 30 * s, paint(ROOT))
    c.drawCircle(x, y - 430 * s, 170 * s, paint(LEAF)); c.drawCircle(x - 110 * s * side, y - 380 * s, 110 * s, paint(JUNGLE))

def roots(c, k, y=930, thick=1.0, a=1.0, seed=1):
    """Root strands from both banks meeting over the river (k 0..1)."""
    rr = random.Random(seed)
    for n in range(7):
        off = rr.uniform(-14, 14)
        for side in (-1, 1):
            x0 = 300 if side < 0 else 780; x1 = 540
            xe = lerp(x0, x1, min(1, k * 1.05))
            p = skia.Path(); p.moveTo(x0, y - 120 + n * 6)
            p.cubicTo(lerp(x0, xe, .4), y + 20 + off, lerp(x0, xe, .8), y + 30 + off, xe, y + 26 + off)
            c.drawPath(p, paint(mixc(ROOT, (90, 60, 40), n / 7), a, stroke=(6 + 3 * thick) * thick))

def hook(c, t, D, ctx):
    jungle(c, t)
    tree(c, 230, 960, .9, 1); tree(c, 850, 960, .9, -1)
    k = eio(prog(t, .3, 3.4))
    roots(c, k, thick=lerp(.6, 1.4, k))
    if k >= 1: person(c, 540, 950, .8, t, wave=1, mood="smile", **townsfolk(80))
    big_word(c, "BRIDGES", W / 2, 320, 110, INK, k=eback(prog(t, .2, .8)), a=prog(t, .2, .4), outline=WHITE)
    big_word(c, "GROWN, NOT BUILT", W / 2, 440, 72, GRN, k=eback(prog(t, 2.7, 3.3)), a=prog(t, 2.7, 2.9), outline=WHITE)

def intro(c, t, D, ctx):
    jungle(c, t, rain=prog(t, 2.3, 3.0), flood=prog(t, 4.2, 6.5))
    town_tag(c, "NONGRIAT", "MEGHALAYA, INDIA", a=prog(t, .1, .4), y=260)
    flag(c, W / 2 - 70, 380, "IN", 140, 94, prog(t, .4, .7))
    if t > 2.3: label_box(c, "ONE OF THE WETTEST PLACES ON EARTH", W / 2, 520, 34, bg=BLUE, font="Inter-Black", a=prog(t, 2.3, 2.7))
    # wooden plank bridge that rots and breaks
    br = prog(t, 6.0, 7.5)
    for i in range(8):
        x = 320 + i * 58; dy = br * (40 + i * 25) * (1 if i > 3 else .4); rot = br * (i - 3.5) * 8
        c.save(); c.translate(x + 26, 930 + dy); c.rotate(rot)
        c.drawRect(skia.Rect.MakeXYWH(-26, -10, 50, 20), paint(mixc((170, 120, 70), (90, 90, 60), br)))
        c.restore()
    if t > 6.6: stamp(c, "ROTS", W / 2, 760, 80, RED, a=prog(t, 6.6, 6.8), scale=lerp(1.5, 1, eo(prog(t, 6.6, 7.0))))

def grow(c, t, D, ctx):
    jungle(c, t)
    tree(c, 230, 960, .9, 1); tree(c, 850, 960, .9, -1)
    # bamboo guide pole across the river
    c.drawRoundRect(skia.Rect.MakeXYWH(290, 948, 500, 18), 9, 9, paint((200, 180, 90), prog(t, .8, 1.2)))
    for j in range(8): c.drawLine(300 + j * 62, 948, 300 + j * 62, 966, paint((150, 130, 60), prog(t, .8, 1.2), stroke=3))
    years = 20 * prog(t, 2.0, 10.0)
    roots(c, prog(t, 2.0, 10.0), thick=lerp(.5, 1.4, prog(t, 2.0, 10.0)))
    person(c, 260, 1100, .85, t, face=1, arms_up=.3 + .2 * math.sin(t * 2), **townsfolk(81))
    label_box(c, "RUBBER FIG ROOTS + BAMBOO", W / 2, 420, 40, fg=INK, bg=YEL, font="Inter-Black", a=prog(t, .8, 1.2))
    if t > 2.0:
        big_word(c, f"{int(round(years))} YEARS", W / 2, 600, 120, WHITE, outline=INK)
    if t > 10.0:
        person(c, lerp(300, 780, prog(t, 10.1, 11.0)), 950, .7, t, walk=1.6, face=1, **townsfolk(82))

def double(c, t, D, ctx):
    jungle(c, t)
    tree(c, 200, 1000, 1.0, 1); tree(c, 880, 1000, 1.0, -1)
    roots(c, 1, y=760, thick=1.2, seed=3)
    roots(c, 1, y=960, thick=1.3, seed=4)
    label_box(c, "LEVEL 2", 920, 640, 34, bg=INK, font="Inter-Black", a=prog(t, .6, 1.0))
    label_box(c, "LEVEL 1", 920, 1060, 34, bg=INK, font="Inter-Black", a=prog(t, .9, 1.3))
    for i, (x, y) in enumerate([(460, 785), (620, 985), (540, 985)]):
        person(c, x + 30 * math.sin(t + i), y, .65, t, walk=.8, face=1 if i else -1, wave=.6 if i == 0 else 0, **townsfolk(83 + i))
    big_word(c, "~200 YEARS OLD", W / 2, 330, 84, GRN, k=eback(prog(t, 3.0, 3.6)), a=prog(t, 3.0, 3.2), outline=WHITE)
    if t > 6.8:
        # strength meter rising
        k = prog(t, 6.8, 9.5)
        c.drawRoundRect(skia.Rect.MakeXYWH(240, 440, 600, 50), 25, 25, paint(WHITE))
        c.drawRoundRect(skia.Rect.MakeXYWH(240, 440, 600 * k, 50), 25, 25, paint(GRN))
        c.drawRoundRect(skia.Rect.MakeXYWH(240, 440, 600, 50), 25, 25, paint(INK, 1, stroke=5))
        label_box(c, "STRONGER WITH AGE", W / 2, 560, 40, bg=GRN, font="Inter-Black", a=prog(t, 6.9, 7.2))

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, grow=grow, double=double, outro=outro)
