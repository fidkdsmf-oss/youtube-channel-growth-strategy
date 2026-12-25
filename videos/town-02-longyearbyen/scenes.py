"""In This Town #2: Longyearbyen, Svalbard (no burials)."""
import re, math
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,s]*|buried|frozen|illegal|isn't|Cats|rifle|polar)$", re.I)
GY = 1250
ICE = (178, 214, 236)

def arctic(c, t, snow=40, night=0.0):
    sky(c, mixc((120, 150, 200), (20, 28, 60), night), mixc((220, 226, 240), (60, 70, 110), night))
    mountains(c, GY - 60, [(140, 420, 380), (620, 520, 420), (1040, 380, 300)], (150, 160, 190))
    ground(c, GY, SNOW, (228, 236, 244))
    if snow: snowfall(c, t, snow, 60, .8, 15)

def town_houses(c, y=GY, a=1.0):
    cols = [(196, 60, 50), (236, 190, 70), (70, 120, 170), (90, 150, 110), (220, 130, 80)]
    for i in range(6):
        house(c, 110 + i * 172, y, 140, 120 + (i % 3) * 22, wall=cols[i % 5], roof=(60, 60, 70), lit=.7, a=a)

def hook(c, t, D, ctx):
    arctic(c, t)
    town_houses(c, GY - 160, .8)
    # person tries to dig: shovel bounces off frozen ground
    k = (t * 1.6) % 1
    hit = k > .7
    person(c, 430, GY + 80, 1.25, t, mood="wow" if hit else "flat", **winter(3))
    c.save(); c.translate(540, GY - 40 + (-30 if hit else 0)); c.rotate(-25 + (18 if hit else 0))
    c.drawRect(skia.Rect.MakeXYWH(-5, -150, 10, 160), paint(BROWN)); c.drawRoundRect(skia.Rect.MakeXYWH(-30, 0, 60, 70), 10, 10, paint(GREY)); c.restore()
    if hit:
        for j in range(6):
            ang = -math.pi / 2 + (j - 2.5) * .35
            c.drawLine(560 + 30 * math.cos(ang), GY + 30 + 30 * math.sin(ang), 560 + 70 * math.cos(ang), GY + 30 + 70 * math.sin(ang), paint(ICE, 1, stroke=7))
        text(c, "CLANG!", 700, GY - 80, 64, INK, font="Inter-Black")
    big_word(c, "NO BURIALS", W / 2, 400, 110, RED, k=eback(prog(t, .7, 1.3)), a=prog(t, .7, .9), outline=WHITE)

def intro(c, t, D, ctx):
    if t < 6.6:
        # stylized polar map
        c.clear(col((34, 70, 120)))
        cx, cy = W / 2, 760
        for r in (520, 400, 280, 160): c.drawCircle(cx, cy, r, paint(WHITE, .08, stroke=3))
        c.drawCircle(cx, cy - 40, 180, paint(SNOW, .9))  # sea ice cap
        # Svalbard islands
        sx, sy = cx + 40, cy + 330
        for dx, dy, r in ((0, 0, 70), (-60, 40, 46), (60, 50, 40), (-10, 90, 36)):
            c.drawCircle(sx + dx, sy + dy, r, paint((230, 236, 240)))
        # Norway coast
        c.drawPath(poly_path([(cx - 60, H), (cx + 40, 1340), (cx + 260, 1240), (cx + 520, 1260), (W + 50, 1200), (W + 50, H)]), paint((90, 140, 100)))
        text(c, "NORWAY", cx + 300, 1380, 40, WHITE, font="Inter-Black")
        k = prog(t, .3, .8)
        pin(c, sx, sy, None, k, RED, 1.4)
        text(c, "SVALBARD", sx + 150, sy + 14, 40, WHITE, font="Inter-Black", a=k, align="left")
        # North pole
        k2 = prog(t, 2.6, 3.2)
        c.drawLine(cx, cy - 40, cx, cy - 170, paint(INK, k2, stroke=8)); flag(c, cx, cy - 170, "NL", 0, 0, 0)
        c.drawPath(poly_path([(cx, cy - 170), (cx + 80, cy - 145), (cx, cy - 120)]), paint(RED, k2))
        text(c, "NORTH POLE", cx, cy + 40, 40, INK, font="Inter-Black", a=k2)
        # distance line
        k3 = prog(t, 3.2, 4.4)
        if k3 > 0:
            y1 = lerp(sy - 30, cy - 30, eo(k3))
            c.drawLine(sx, sy - 30, sx + (cx - sx) * eo(k3), y1, paint(YEL, 1, stroke=8))
            label_box(c, "800 MILES", cx + 230, (sy + cy) / 2, 46, fg=INK, bg=YEL, a=prog(t, 3.6, 3.9), font="Inter-Black")
        town_tag(c, "LONGYEARBYEN", "SVALBARD, NORWAY", a=prog(t, .1, .4), y=260, sub_color=WHITE)
        c.save(); c.translate(0, 0)
        text(c, "", 0, 0, 10)
        c.restore()
    else:
        lt = t - 6.6
        arctic(c, t, 20)
        town_houses(c, GY - 200, 1)
        # cutaway of frozen ground
        k = eo(prog(lt, 0, .6))
        c.drawRect(skia.Rect.MakeLTRB(-50, GY, W + 50, GY + 600 * k), paint(ICE))
        for i in range(40):
            x = (i * 137) % W; y = GY + 40 + (i * 89) % 520
            if y < GY + 600 * k:
                c.drawLine(x - 18, y, x + 18, y, paint(WHITE, .8, stroke=4)); c.drawLine(x, y - 18, x, y + 18, paint(WHITE, .8, stroke=4))
        thermometer(c, 900, 1100, lerp(60, 8, eo(prog(lt, .3, 1.5))), 0, 100, 420, BLUE, a=prog(lt, .2, .5))
        big_word(c, "FROZEN", W / 2 - 80, 420, 120, BLUE, k=eback(prog(lt, .2, .8)), a=prog(lt, .2, .4), outline=WHITE)
        big_word(c, "ALL YEAR", W / 2 - 80, 550, 90, INK, k=eback(prog(lt, .7, 1.3)), a=prog(lt, .7, .9), outline=WHITE)

def cemetery(c, t, D, ctx):
    arctic(c, t, 25)
    # hillside cemetery with simple white crosses behind a fence
    c.drawPath(poly_path([(-50, GY), (300, 860), (800, 820), (1150, GY)]), paint((236, 240, 246)))
    for i in range(9):
        x = 230 + (i % 5) * 140 + (i // 5) * 70; y = 1000 - (i // 5) * 90
        c.drawRect(skia.Rect.MakeXYWH(x - 7, y - 80, 14, 90), paint(WHITE)); c.drawRect(skia.Rect.MakeXYWH(x - 30, y - 60, 60, 14), paint(WHITE))
        c.drawRect(skia.Rect.MakeXYWH(x - 7, y - 80, 14, 90), paint(INK, .25, stroke=2)); c.drawRect(skia.Rect.MakeXYWH(x - 30, y - 60, 60, 14), paint(INK, .25, stroke=2))
    for x in range(120, 1000, 60): c.drawRect(skia.Rect.MakeXYWH(x, 1080, 8, 70), paint(BROWN))
    c.drawRect(skia.Rect.MakeXYWH(110, 1090, 900, 8), paint(BROWN)); c.drawRect(skia.Rect.MakeXYWH(110, 1120, 900, 8), paint(BROWN))
    if t < 6.0:
        label_box(c, "1950s", W / 2, 300, 70, fg=WHITE, bg=INK, a=prog(t, .2, .5), font="Inter-Black")
        k = prog(t, 2.4, 3.0)
        # ice + snowflake badge: barely decomposing
        c.drawCircle(W / 2, 560, 120, paint(ICE, k)); c.drawCircle(W / 2, 560, 120, paint(WHITE, k, stroke=10))
        for j in range(6):
            ang = j * math.pi / 3
            c.drawLine(W / 2, 560, W / 2 + 80 * math.cos(ang), 560 + 80 * math.sin(ang), paint(WHITE, k, stroke=12))
        text(c, "BARELY DECOMPOSING", W / 2, 750, 48, INK, font="Inter-Black", a=prog(t, 3.0, 3.4))
    else:
        lt = t - 6.0
        label_box(c, "1998", W / 2, 300, 70, fg=WHITE, bg=RED, a=prog(lt, .1, .4), font="Inter-Black")
        for i in range(3):
            k = eback(prog(lt, .3 + .2 * i, .8 + .2 * i))
            person(c, 300 + i * 240, lerp(1400, 1260, k), 1.0, t, shirt=WHITE, pants=WHITE, hat="hood", hat_color=WHITE, prop="letter" if i == 1 else None,
                   seed=i + 20, mood="flat", **{k_: v for k_, v in townsfolk(i + 20).items() if k_ not in ("shirt", "pants", "seed")})
        # sample tube + virus label
        k = prog(lt, 1.8, 2.3)
        c.drawRoundRect(skia.Rect.MakeXYWH(W / 2 - 34, 420, 68, 200), 30, 30, paint(WHITE, k)); c.drawRoundRect(skia.Rect.MakeXYWH(W / 2 - 34, 520, 68, 100), 30, 30, paint(RED, k * .7))
        c.drawRoundRect(skia.Rect.MakeXYWH(W / 2 - 34, 420, 68, 200), 30, 30, paint(INK, k, stroke=6))
        label_box(c, "1918 FLU SAMPLES", W / 2, 700, 46, fg=INK, bg=YEL, a=prog(lt, 2.4, 2.8), font="Inter-Black")

def rule(c, t, D, ctx):
    if t < 5.7:
        arctic(c, t, 25)
        town_houses(c, GY, 1)
        stamp(c, "NO COFFIN BURIALS", W / 2, 400, 64, RED, a=prog(t, .1, .4), scale=lerp(1.6, 1, eo(prog(t, .1, .5))))
        p = prog(t, 1.8, 5.5)
        if p > 0:
            plane(c, lerp(-200, W + 250, eio(p)), lerp(900, 560, eio(p)), 1.1)
            label_box(c, "→ MAINLAND NORWAY", W / 2, 1000, 46, a=prog(t, 2.2, 2.6) * (1 - prog(t, 5.3, 5.7)), bg=INK)
    else:
        lt = t - 5.7
        c.clear(col((236, 228, 210)))
        # phone with a viral headline
        c.drawRoundRect(skia.Rect.MakeXYWH(190, 330, 700, 900), 60, 60, paint(INK))
        c.drawRoundRect(skia.Rect.MakeXYWH(220, 380, 640, 800), 30, 30, paint(WHITE))
        text(c, "VIRAL NEWS", 540, 460, 38, RED, font="Inter-Black")
        for j, ln in enumerate(["IT'S ILLEGAL", "TO DIE IN", "THIS TOWN!"]):
            text(c, ln, 540, 590 + j * 100, 76, INK, font="Inter-Black", a=prog(lt, .1 + .15 * j, .4 + .15 * j))
        for j in range(3): c.drawRoundRect(skia.Rect.MakeXYWH(270, 900 + j * 60, 540 - j * 120, 26), 13, 13, paint(GREY, .4))
        if lt > 2.4:
            stamp(c, "MYTH", 560, 760, 150, RED, rot=-14, scale=lerp(2, 1, eo(prog(lt, 2.4, 2.8))), a=prog(lt, 2.4, 2.6))
        person(c, 900, 1480, 1.0, t, mood="smile" if lt > 2.6 else "wow", face=-1, **winter(8))

def bears(c, t, D, ctx):
    arctic(c, t, 30)
    if t < 3.0:
        cat(c, W / 2, 960, 1.9, t)
        k = eback(prog(t, 1.8, 2.3))
        if k > 0: ban(c, W / 2, 760, 300 * k, prog(t, 1.8, 2.0))
        label_box(c, "OTHER RULES", W / 2, 300, 56, bg=INK, font="Inter-Black", a=prog(t, .1, .4))
    else:
        lt = t - 3.0
        # town sign + walker with rifle, bear on a far drift
        c.drawRect(skia.Rect.MakeXYWH(120, GY - 260, 14, 270), paint(INK))
        c.drawRoundRect(skia.Rect.MakeXYWH(40, GY - 300, 340, 110), 14, 14, paint(WHITE)); c.drawRoundRect(skia.Rect.MakeXYWH(40, GY - 300, 340, 110), 14, 14, paint(INK, 1, stroke=6))
        polar_bear(c, 0, 0, 0)  # warm cache
        # warning triangle with bear
        c.drawPath(poly_path([(270, GY - 270), (330, GY - 210), (210, GY - 210)]), paint(RED))
        text(c, "!", 270, GY - 220, 44, WHITE, font="Inter-Black")
        text(c, "TOWN", 125, GY - 228, 38, INK, font="Inter-Black")
        text(c, "LIMIT", 125, GY - 196, 26, INK, font="Inter-Black")
        p = prog(lt, 0, 4.5)
        person(c, lerp(200, 700, p), GY + 80, 1.2, t, walk=1.4 if p < 1 else 0, face=1, prop="rifle", **winter(12))
        k = eo(prog(lt, 1.2, 2.2))
        c.drawPath(poly_path([(700, GY), (920, GY - 160), (1200, GY)]), paint(SNOW))
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, GY - 20))
        polar_bear(c, 930, GY - 20 + 150 * (1 - k), .9, t, face=-1)
        c.restore()
        c.drawPath(poly_path([(620, GY + 20), (880, GY - 60), (1180, GY + 20)]), paint(SNOW))
        big_word(c, "POLAR BEARS", W / 2, 400, 100, RED, k=eback(prog(lt, 1.4, 2.0)), a=prog(lt, 1.4, 1.6), outline=WHITE)

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, cemetery=cemetery, rule=rule, bears=bears, outro=outro)
