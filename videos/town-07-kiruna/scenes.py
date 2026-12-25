"""In This Town #7: Kiruna (Sweden, the town that moves)."""
import re, math, random
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|entire|moving|iron|cracking|east|church|one|piece|tonnes)$", re.I)
GY = 1250
ORE = (70, 60, 64)
WOOD = (176, 60, 40)

def arctic(c, t, snow=True):
    sky(c, (150, 196, 232), (226, 238, 248))
    mountains(c, GY - 40, [(150, 300, 260), (420, 220, 220), (760, 340, 280), (1000, 240, 220)], color=(140, 156, 186))
    ground(c, GY, SNOW, (226, 232, 240))
    if snow: snowfall(c, t, n=50, a=.6)

def church(c, x, y, s=1.0, a=1.0):
    """Kiruna-style dark-red wooden church with steep roof."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-150, -150, 300, 150), paint(WOOD, a))
    c.drawPath(poly_path([(-190, -150), (0, -330), (190, -150)]), paint((60, 40, 40), a))
    c.drawRect(skia.Rect.MakeXYWH(-24, -400, 48, 110), paint(WOOD, a))
    c.drawPath(poly_path([(-36, -400), (0, -470), (36, -400)]), paint((60, 40, 40), a))
    c.drawRoundRect(skia.Rect.MakeXYWH(-26, -90, 52, 90), 20, 20, paint((60, 30, 20), a))
    for wx in (-100, 100): c.drawRoundRect(skia.Rect.MakeXYWH(wx - 18, -120, 36, 60), 14, 14, paint((250, 220, 140), a))
    c.restore()

def hook(c, t, D, ctx):
    arctic(c, t)
    k = eio(prog(t, .6, 2.8))
    for i in range(4):
        hx = 220 + i * 210 + k * 140
        house(c, hx, GY, 160, 140 + (i * 31) % 40, wall=[(230, 190, 90), (200, 70, 60), (90, 140, 190), (236, 220, 200)][i],
              roof=[(60, 40, 40), INK, (60, 40, 40), RED][i])
        # little wheels under the houses
        for wx in (-50, 50): c.drawCircle(hx + wx, GY + 12, 16, paint(INK)); c.drawCircle(hx + wx, GY + 12, 6, paint(GREY))
    for i in range(3):
        person(c, 140 + i * 90 + k * 140, GY + 90, .8, t, walk=1.6 if 0 < k < 1 else 0, face=1, arms_up=.5, **winter(i + 1))
    big_word(c, "MOVING TOWN", W / 2, 330, 104, RED, k=eback(prog(t, .9, 1.5)), a=prog(t, .9, 1.1), outline=WHITE)
    c.drawLine(380, 470, 700, 470, paint(INK, prog(t, 1.2, 1.5), stroke=12))
    c.drawPath(poly_path([(700, 440), (760, 470), (700, 500)]), paint(INK, prog(t, 1.2, 1.5)))

def intro(c, t, D, ctx):
    arctic(c, t)
    town_tag(c, "KIRUNA", "SWEDEN · ABOVE THE ARCTIC CIRCLE", a=prog(t, .1, .4), y=260)
    flag(c, W / 2 - 75, 400, "SE", 150, 100, prog(t, .4, .7))
    for i in range(5):
        house(c, 160 + i * 130, GY, 110, 110 + (i * 23) % 40, wall=[(230, 190, 90), (200, 70, 60), (90, 140, 190)][i % 3], roof=INK)
    # mine: big terraced hill with a headframe
    k = eo(prog(t, 2.4, 3.4))
    c.drawPath(poly_path([(760, GY), (840, GY - 340 * k), (1000, GY - 420 * k), (W + 60, GY - 380 * k), (W + 60, GY)]), paint(ORE))
    for j in range(4): c.drawLine(800 + j * 20, GY - j * 90 * k, W + 60, GY - j * 90 * k - 10, paint((110, 96, 96), 1, stroke=6))
    if k > .9:
        c.drawRect(skia.Rect.MakeXYWH(920, GY - 640, 20, 230), paint(INK)); c.drawRect(skia.Rect.MakeXYWH(990, GY - 640, 20, 230), paint(INK))
        c.drawRect(skia.Rect.MakeXYWH(900, GY - 660, 130, 30), paint(INK)); c.drawCircle(965, GY - 670, 30, paint(INK, 1, stroke=8))
        label_box(c, "IRON ORE MINE", 820, GY - 760, 40, fg=INK, bg=YEL, font="Inter-Black", a=prog(t, 3.2, 3.6))

def crack(c, t, D, ctx):
    # cutaway: town on top, mine tunnels underneath, cracks creeping up
    c.clear(col((150, 196, 232)))
    sy = 760
    for i in range(5):
        house(c, 180 + i * 180, sy, 140, 120 + (i * 23) % 40, wall=[(230, 190, 90), (200, 70, 60), (90, 140, 190)][i % 3], roof=INK)
    c.drawRect(skia.Rect.MakeLTRB(0, sy, W, H), paint((120, 96, 80)))
    c.drawRect(skia.Rect.MakeLTRB(0, sy, W, sy + 26), paint(SNOW))
    for j in range(3):
        y = 1050 + j * 120
        c.drawRoundRect(skia.Rect.MakeXYWH(120 + j * 60, y, 800 - j * 60, 50), 25, 25, paint((40, 32, 30)))
        cx = (t * 120 + j * 300) % 700 + 160
        c.drawRect(skia.Rect.MakeXYWH(cx, y + 10, 60, 30), paint(YEL))
    text(c, "THE MINE", W / 2, 1010, 50, WHITE, font="Inter-Black", a=prog(t, .3, .6) * (1 - prog(t, 1.4, 1.7)))
    k = prog(t, 1.5, 5.0)
    rr = random.Random(3)
    for n in range(6):
        x = 200 + n * 140; p = skia.Path(); p.moveTo(x, 1040); y = 1040
        steps = int(10 * k)
        for s_ in range(steps):
            y -= 28; x += rr.uniform(-22, 22); p.lineTo(x, y)
        c.drawPath(p, paint(INK, 1, stroke=6))
    if 3.5 < t < 5.6: stamp(c, "CRACKING", W / 2, 420, 90, RED, a=prog(t, 3.5, 3.7) * (1 - prog(t, 5.3, 5.6)), scale=lerp(1.5, 1, eo(prog(t, 3.5, 3.9))))
    if t > 5.5:
        k2 = eio(prog(t, 5.5, 7.5))
        label_box(c, "CENTER MOVES EAST →", W / 2, 420, 52, bg=INK, font="Inter-Black", a=prog(t, 5.5, 5.8))

def people(c, t, D, ctx):
    arctic(c, t)
    # new town center with modern blocks
    k = prog(t, 2.7, 4.0)
    for i in range(3):
        kk = eback(prog(t, 2.7 + i * .25, 3.2 + i * .25))
        if kk > 0:
            c.save(); c.translate(260 + i * 280, GY); c.scale(1, kk)
            tower(c, 0, 0, 220, 300 + i * 60, 5 + i, color=[(230, 200, 150), (200, 120, 90), (210, 214, 222)][i], cols=4, lit=lambda f, q: .7)
            c.restore()
    if k > 0: label_box(c, "NEW CENTER · 2022", W / 2, 470, 46, fg=INK, bg=YEL, font="Inter-Black", a=prog(t, 2.8, 3.2))
    counter(c, 6000 * eo(prog(t, .2, 2.0)), W / 2, 380, 120, RED, a=prog(t, .2, .4))
    text(c, "PEOPLE MOVING", W / 2, 440, 40, INK, font="Inter-Black", a=prog(t, .4, .7) * (1 - k))
    for i in range(7):
        x = lerp(-100 + i * 60, 200 + i * 110, eio(prog(t, .2 + i * .1, 2.6)))
        person(c, x, GY + 110, .8, t, walk=1.8 if t < 2.6 else 0, face=1, prop="bag" if i % 2 else None, wave=prog(t, 4, 4.5) if i == 3 else 0, **winter(i + 20))

def church_scene(c, t, D, ctx):
    arctic(c, t, snow=False)
    big_word(c, "2025", W / 2, 330, 110, RED, k=eback(prog(t, .1, .6)), a=prog(t, .1, .3), outline=WHITE)
    x = lerp(300, 760, eio(prog(t, 2.0, 9.5)))
    # trailer
    c.drawRect(skia.Rect.MakeXYWH(x - 220, GY - 40, 440, 34), paint((80, 84, 96)))
    for j in range(8):
        wx = x - 200 + j * 57
        c.drawCircle(wx, GY + 4, 18, paint(INK)); c.drawCircle(wx, GY + 4, 6, paint(GREY))
    church(c, x, GY - 40, .9)
    if t > 3.4:
        label_box(c, "672 TONNES", W / 2, 460, 56, fg=WHITE, bg=INK, font="Inter-Black", a=prog(t, 3.4, 3.8))
    if t > 6.0:
        label_box(c, "IN ONE PIECE", W / 2, 560, 44, fg=INK, bg=YEL, font="Inter-Black", a=prog(t, 6.0, 6.3))
    # a walker overtakes the church
    wx = lerp(-80, W + 80, prog(t, 6.5, 9.8))
    person(c, wx, GY + 120, .85, t, walk=2.0, face=1, mood="wow", **winter(33))
    for i in range(3):
        person(c, 100 + i * 90, GY + 140, .75, t, wave=1, face=1, **winter(i + 40))

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, crack=crack, people=people, church=church_scene, outro=outro)
