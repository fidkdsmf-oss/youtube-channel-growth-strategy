"""In This Town #9: Büsingen am Hochrhein (German exclave inside Switzerland)."""
import re, math, random
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|Germany|German|Swiss|francs|two|only|surrounded)$", re.I)
GY = 1250
CHR = (218, 41, 28)
DEC = (255, 206, 0)

def village(c, t):
    sky(c, (150, 200, 236), (226, 240, 248))
    mountains(c, GY - 60, [(200, 260, 260), (560, 340, 300), (900, 280, 260)], color=(150, 170, 196))
    ground(c, GY, (130, 180, 110), (110, 160, 95))
    # the Rhine
    c.drawRect(skia.Rect.MakeLTRB(-50, GY + 140, W + 50, GY + 230), paint((110, 170, 220)))

def coin(c, x, y, r, label, color, a=1.0):
    c.drawCircle(x, y, r, paint(color, a)); c.drawCircle(x, y, r, paint(INK, a, stroke=r * .08))
    c.drawCircle(x, y, r * .78, paint(WHITE, .35 * a, stroke=r * .05))
    text(c, label, x, y + r * .22, r * .6, INK, font="Inter-Black", a=a)

def hook(c, t, D, ctx):
    village(c, t)
    house(c, 300, GY, 260, 230, wall=(240, 228, 208), roof=(150, 70, 50), lit=.2)
    flag(c, 230, GY - 470, "DE", 140, 90, prog(t, .2, .5))
    person(c, 600, GY + 80, 1.1, t, face=-1, mood="smile", prop="bag", **townsfolk(5))
    # francs drop into hand
    for i in range(4):
        k = prog(t, 1.0 + i * .35, 1.5 + i * .35)
        if k > 0: coin(c, 860 + (i % 2) * 50, lerp(500, GY - 60 - i * 70, eo(k)), 50, "CHF", (230, 196, 90))
    big_word(c, "LIVE IN GERMANY", W / 2, 320, 88, INK, k=eback(prog(t, .2, .8)), a=prog(t, .2, .4), outline=WHITE)
    big_word(c, "PAY IN FRANCS", W / 2, 440, 76, CHR, k=eback(prog(t, 1.4, 2.0)), a=prog(t, 1.4, 1.6), outline=WHITE)

def blob(cx, cy, r, seed, pts=16, rough=(.8, 1.12)):
    rr = random.Random(seed); p = skia.Path()
    for i in range(pts):
        a = i * 2 * math.pi / pts; q = r * rr.uniform(*rough)
        x, y = cx + q * math.cos(a), cy + q * .8 * math.sin(a)
        p.moveTo(x, y) if i == 0 else p.lineTo(x, y)
    p.close(); return p

def intro(c, t, D, ctx):
    c.clear(col((210, 226, 236)))
    town_tag(c, "BÜSINGEN", "AM HOCHRHEIN", a=prog(t, .1, .4), y=260)
    # Switzerland (red) with a tiny German island inside
    c.drawPath(blob(W / 2, 900, 440, 4, 20), paint((250, 200, 196)))
    c.drawPath(blob(W / 2, 900, 440, 4, 20), paint(CHR, 1, stroke=6))
    text(c, "SWITZERLAND", W / 2, 640, 56, CHR, font="Inter-Black")
    k = eback(prog(t, 1.0, 1.6))
    c.drawPath(blob(W / 2, 960, 120 * k, 9, 12), paint(DEC)); c.drawPath(blob(W / 2, 960, 120 * k, 9, 12), paint(INK, 1, stroke=5))
    if t > 1.6:
        flag(c, W / 2 - 50, 925, "DE", 100, 64, prog(t, 1.6, 1.9))
        label_box(c, "GERMANY", W / 2, 1140, 44, bg=INK, font="Inter-Black", a=prog(t, 1.8, 2.1))
    if t > 3.0:
        # arrows from all sides = surrounded
        for i in range(8):
            a_ = i * math.pi / 4; r0, r1 = 300, 200
            x0, y0 = W / 2 + r0 * math.cos(a_), 960 + r0 * .8 * math.sin(a_)
            x1, y1 = W / 2 + r1 * math.cos(a_), 960 + r1 * .8 * math.sin(a_)
            c.drawLine(x0, y0, x1, y1, paint(CHR, prog(t, 3.0 + i * .06, 3.3 + i * .06), stroke=8))
    flag(c, 120, 380, "DE", 150, 96, prog(t, .4, .7)); flag(c, W - 270, 380, "CH", 110, 110, prog(t, .6, .9))

def money(c, t, D, ctx):
    village(c, t)
    if t < 6.4:
        # customs: a Swiss customs post at the edge, but no checks
        c.drawRect(skia.Rect.MakeXYWH(700, GY - 260, 240, 260), paint((240, 236, 226)))
        c.drawRect(skia.Rect.MakeXYWH(680, GY - 290, 280, 40), paint(CHR))
        text(c, "ZOLL · CUSTOMS", 820, GY - 160, 32, INK, font="Inter-Black")
        flag(c, 870, GY - 420, "CH", 80, 80, 1)
        house(c, 300, GY, 300, 240, wall=(240, 228, 208), roof=(150, 70, 50))
        flag(c, 230, GY - 480, "DE", 140, 90)
        label_box(c, "SWISS CUSTOMS AREA", W / 2, 400, 50, bg=CHR, font="Inter-Black", a=prog(t, 1.4, 1.8))
        if t > 3.7:
            # euro vs franc
            coin(c, 380, 640, 90, "€", (200, 200, 210), a=prog(t, 3.7, 4.0))
            coin(c, 700, 640, 90, "CHF", (230, 196, 90), a=prog(t, 4.0, 4.3))
            text(c, "+", 540, 670, 90, INK, font="Inter-Black", a=prog(t, 4.0, 4.3))
    else:
        lt = t - 6.4
        c.clear(col((236, 228, 210)))
        # an envelope with two postcodes
        c.drawRoundRect(skia.Rect.MakeXYWH(140, 560, 800, 520), 20, 20, paint(WHITE))
        c.drawRoundRect(skia.Rect.MakeXYWH(140, 560, 800, 520), 20, 20, paint(INK, 1, stroke=6))
        c.drawPath(poly_path([(140, 560), (540, 820), (940, 560)]), paint(INK, .4, stroke=5))
        big_word(c, "2 POSTCODES", W / 2, 360, 96, RED, k=eback(prog(lt, .1, .6)), a=prog(lt, .1, .3), outline=WHITE)
        if lt > 1.9:
            k = eback(prog(lt, 1.9, 2.4))
            label_box(c, "D-78266", 340, 960, 60 * k + 1, fg=INK, bg=DEC, font="Inter-Black")
            flag(c, 290, 860, "DE", 100, 64, prog(lt, 1.9, 2.2))
        if lt > 2.5:
            k = eback(prog(lt, 2.5, 3.0))
            label_box(c, "CH-8238", 740, 960, 60 * k + 1, fg=WHITE, bg=CHR, font="Inter-Black")
            flag(c, 700, 845, "CH", 80, 80, prog(lt, 2.5, 2.8))

def football(c, t, D, ctx):
    c.clear(col((80, 160, 80)))
    for i in range(8): c.drawRect(skia.Rect.MakeXYWH(0, 300 + i * 160, W, 80), paint((90, 172, 90)))
    c.drawRect(skia.Rect.MakeXYWH(90, 500, W - 180, 900), paint(WHITE, 1, stroke=8))
    c.drawLine(90, 950, W - 90, 950, paint(WHITE, 1, stroke=8)); c.drawCircle(W / 2, 950, 120, paint(WHITE, 1, stroke=8))
    # goal at top
    c.drawRect(skia.Rect.MakeXYWH(W / 2 - 160, 500, 320, 70), paint(WHITE, 1, stroke=8))
    # ball shot toward goal
    k = eio(prog(t % 2.6, .2, 1.2))
    bx, by = lerp(W / 2 + 200, W / 2 - 40, k), lerp(1200, 545, k)
    c.drawCircle(bx, by, 30, paint(WHITE)); c.drawCircle(bx, by, 30, paint(INK, 1, stroke=4)); c.drawCircle(bx, by, 10, paint(INK))
    for i in range(4):
        person(c, 260 + i * 190, 1250 + (i % 2) * 70, .9, t, shirt=DEC, pants=INK, arms_up=prog(t % 2.6, 1.2, 1.4) * (1 - prog(t % 2.6, 2.2, 2.5)), **{k_: v for k_, v in townsfolk(i + 70).items() if k_ not in ("shirt", "pants")})
    label_box(c, "FC BÜSINGEN", W / 2, 320, 56, bg=INK, font="Inter-Black", a=prog(t, .1, .4))
    flag(c, W / 2 - 160, 380, "DE", 100, 64, prog(t, .3, .6)); text(c, "→", W / 2, 432, 60, WHITE, font="Inter-Black", a=prog(t, .3, .6))
    flag(c, W / 2 + 90, 380, "CH", 64, 64, prog(t, .5, .8))
    if t > 2.8: stamp(c, "ONLY ONE", W / 2, 760, 90, YEL, a=prog(t, 2.8, 3.0), scale=lerp(1.5, 1, eo(prog(t, 2.8, 3.2))))

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, money=money, football=football, outro=outro)
