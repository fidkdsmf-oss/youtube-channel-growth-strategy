"""In This Town #6: Rjukan (Norway, sun mirrors)."""
import re, math
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|mirrors|sun|sunlight|half|dream|cable)$", re.I)
GY = 1250
SHADE = (120, 140, 170)

def valley(c, t, lit=0.0, sun_x=None):
    """Deep V valley; town in shadow unless lit > 0."""
    sky(c, (120, 180, 228), (210, 232, 246))
    if sun_x is not None: sun(c, sun_x, 330, 70, t)
    # one valley silhouette: left peak, back ridge, right peak
    sil = [(-100, 420), (330, 820), (440, 700), (560, 640), (680, 720), (760, 800), (W + 100, 380), (W + 100, GY), (-100, GY)]
    c.drawPath(poly_path(sil), paint((96, 116, 146)))
    c.drawPath(poly_path([(330, 820), (440, 700), (560, 640), (680, 720), (760, 800), (760, GY), (330, GY)]), paint((120, 138, 166)))
    c.drawPath(poly_path([(-100, 420), (60, 520), (-100, 560)]), paint(SNOW))
    c.drawPath(poly_path([(W + 100, 380), (W - 60, 480), (W + 100, 520)]), paint(SNOW))
    c.drawPath(poly_path([(520, 662), (560, 640), (600, 662)]), paint(SNOW))
    ground(c, GY, mixc((110, 130, 120), (140, 190, 110), lit))
    # town
    for i in range(6):
        hx = 300 + i * 96; hh = 90 + (i * 29) % 50
        house(c, hx, GY, 80, hh, wall=mixc(SHADE, [(236, 200, 150), (200, 220, 236), (240, 220, 200)][i % 3], .25 + .75 * lit),
              roof=mixc((80, 90, 110), [RED, BLUE, GRN][i % 3], .25 + .75 * lit), lit=.6 * (1 - lit))
    if lit < 1:
        c.drawPath(poly_path(sil[:6] + [(760, 800), (W + 100, 380), (W + 100, H), (-100, H)]), paint(NIGHT, .3 * (1 - lit)))

def hook(c, t, D, ctx):
    valley(c, t, lit=prog(t, 1.2, 2.0), sun_x=900)
    # mirror on the right mountain + beam
    mx, my = 820, 640
    c.save(); c.translate(mx, my); c.rotate(-25)
    c.drawRect(skia.Rect.MakeXYWH(-60, -40, 120, 80), paint((200, 230, 250))); c.drawRect(skia.Rect.MakeXYWH(-60, -40, 120, 80), paint(INK, 1, stroke=5))
    c.restore()
    k = prog(t, .6, 1.2)
    if k > 0:
        p = poly_path([(mx - 40, my), (mx + 40, my), (lerp(mx, 560, k) + 160, lerp(my, GY, k)), (lerp(mx, 560, k) - 160, lerp(my, GY, k))])
        c.drawPath(p, paint((255, 236, 140), .5))
    big_word(c, "SUN BY MIRROR", W / 2, 330, 96, RED, k=eback(prog(t, 1.0, 1.6)), a=prog(t, 1.0, 1.2), outline=WHITE)

def intro(c, t, D, ctx):
    valley(c, t, lit=0, sun_x=lerp(200, 880, prog(t, 4, 8)))
    town_tag(c, "RJUKAN", "NORWAY", a=prog(t, .1, .4), y=260)
    flag(c, W / 2 - 75, 380, "NO", 150, 104, prog(t, .4, .7))
    if t > 4.3:
        # sun stays behind the mountain: show a blocked ray
        k = prog(t, 4.3, 5.0)
        c.drawLine(880, 330, lerp(880, 650, k), lerp(330, 640, k), paint(YEL, 1, stroke=10))
        if t > 5.0: ban(c, 650, 640, 50, prog(t, 5.0, 5.3))
        label_box(c, "~6 MONTHS NO DIRECT SUN", W / 2, 560, 44, bg=INK, font="Inter-Black", a=prog(t, 5.4, 5.8))
    for i in range(3):
        person(c, 380 + i * 160, GY + 90, .8, t, face=1, mood="sad" if t > 5 else "smile", **winter(i + 3))

def idea(c, t, D, ctx):
    if t < 7.6:
        # founder with a thought bubble of a mirror
        c.clear(col((236, 228, 210)))
        text(c, "1913", W / 2, 360, 120, INK, font="Inter-Black", a=prog(t, .2, .5))
        person(c, 380, 1300, 1.6, t, shirt=INK, pants=INK, hair=(120, 110, 100), hat="top" if False else None, mood="smile", face=1, seed=2)
        c.drawCircle(560, 900, 22, paint(WHITE)); c.drawCircle(620, 830, 34, paint(WHITE))
        c.drawOval(skia.Rect.MakeLTRB(560, 460, 1000, 800), paint(WHITE)); c.drawOval(skia.Rect.MakeLTRB(560, 460, 1000, 800), paint(INK, .3, stroke=4))
        # tiny mountain + mirror + sun in the bubble
        c.drawPath(poly_path([(600, 760), (780, 540), (960, 760)]), paint((110, 130, 160)))
        c.save(); c.translate(780, 560); c.rotate(-20); c.drawRect(skia.Rect.MakeXYWH(-34, -22, 68, 44), paint((200, 230, 250))); c.drawRect(skia.Rect.MakeXYWH(-34, -22, 68, 44), paint(INK, 1, stroke=3)); c.restore()
        sun(c, 920, 520, 30, t)
        label_box(c, "SAM EYDE · FOUNDER", 380, 1420, 40, font="Inter-Black", a=prog(t, .6, 1.0))
        if t > 5.7: stamp(c, "NOT YET", 780, 640, 70, RED, a=prog(t, 5.7, 5.9), scale=lerp(1.5, 1, eo(prog(t, 5.7, 6.1))))
    else:
        lt = t - 7.6
        valley(c, t, lit=0, sun_x=900)
        # cable car going up the right slope into the sunlight
        x0, y0, x1, y1 = 600, GY - 60, 1000, 520
        c.drawLine(x0, y0, x1, y1, paint(INK, 1, stroke=4))
        c.drawPath(poly_path([(860, 690), (W + 100, 380), (W + 100, 660)]), paint((255, 236, 140), .45))
        k = eio(prog(lt, .5, 5.0))
        cx, cy = lerp(x0, x1, k), lerp(y0, y1, k)
        c.drawLine(cx, cy, cx, cy + 40, paint(INK, 1, stroke=4))
        c.drawRoundRect(skia.Rect.MakeXYWH(cx - 60, cy + 40, 120, 90), 14, 14, paint(RED))
        for j in range(3): c.drawRect(skia.Rect.MakeXYWH(cx - 48 + j * 34, cy + 56, 26, 30), paint((200, 230, 250)))
        big_word(c, "1928", W / 2, 330, 110, INK, k=eback(prog(lt, .1, .6)), a=prog(lt, .1, .3), outline=WHITE)
        label_box(c, "CABLE CAR TO THE SUN", W / 2, 450, 44, bg=RED, font="Inter-Black", a=prog(lt, .5, .9))

def mirrors(c, t, D, ctx):
    lit = prog(t, 4.5, 6.0)
    valley(c, t, lit=lit, sun_x=lerp(820, 940, prog(t, 0, 9)))
    big_word(c, "2013", W / 2, 330, 120, RED, k=eback(prog(t, .1, .6)), a=prog(t, .1, .3), outline=WHITE)
    for i in range(3):
        k = eback(prog(t, 3.4 + i * .3, 3.9 + i * .3))
        mx, my = 760 + i * 70, 600 - i * 40
        ang = -25 + 3 * math.sin(t * 1.5 + i)
        c.save(); c.translate(mx, my); c.rotate(ang); c.scale(k, k)
        c.drawRect(skia.Rect.MakeXYWH(-34, -24, 68, 48), paint((210, 236, 255))); c.drawRect(skia.Rect.MakeXYWH(-34, -24, 68, 48), paint(INK, 1, stroke=4))
        c.restore()
        if t > 4.5:
            c.drawPath(poly_path([(mx - 20, my), (mx + 20, my), (560 + 120, GY - 10), (560 - 120, GY - 10)]), paint((255, 236, 140), .28 * lit))
    if t > 3.4: label_box(c, "3 GIANT MIRRORS", W / 2, 460, 46, fg=INK, bg=YEL, font="Inter-Black", a=prog(t, 3.4, 3.8))
    # townsfolk celebrate in the sunny square
    for i in range(5):
        person(c, 300 + i * 120, GY + 100, .8, t, arms_up=prog(t, 5.5 + i * .1, 6.0 + i * .1), jump=abs(math.sin(t * 5 + i)) * .3 * lit,
               mood="smile", **winter(i + 10))

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, idea=idea, mirrors=mirrors, outro=outro)
