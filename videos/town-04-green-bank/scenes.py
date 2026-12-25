"""In This Town #4: Green Bank, West Virginia (radio quiet)."""
import re, math, random
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|Wi-Fi|universe|diesel|microwave|restricted|thin)$", re.I)
GY = 1250
HILL = (96, 150, 96)
HILL2 = (70, 124, 80)
SPACE = (18, 22, 48)

def hills(c, t, night=0.0):
    sky(c, mixc((140, 196, 232), SPACE, night), mixc((220, 238, 236), (50, 56, 96), night))
    if night > 0:
        r = random.Random(3)
        for i in range(60): c.drawCircle(r.uniform(0, W), r.uniform(150, 900), r.uniform(1.5, 3.5), paint(WHITE, night * (.5 + .5 * math.sin(t * 3 + i))))
    for (y0, amp, clr) in ((980, 70, mixc((130, 176, 130), (40, 60, 60), night)), (1100, 60, mixc(HILL, (30, 50, 50), night))):
        p = skia.Path(); p.moveTo(-50, H)
        for x in range(-50, W + 60, 30): p.lineTo(x, y0 + amp * math.sin(x * .006 + y0))
        p.lineTo(W + 50, H); p.close(); c.drawPath(p, paint(clr))
    ground(c, GY, mixc(HILL2, (24, 40, 40), night))

def dish(c, x, y, s=1.0, a=1.0, k=1.0, tilt=-20):
    """Green-Bank-style offset dish on a frame. (x, y) = ground center."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if a < 1: c.saveLayerAlpha(None, int(255 * clamp(a)))
    hb = 360 * clamp(k * 2)
    c.drawPath(poly_path([(-150, 0), (-70, -hb), (70, -hb), (150, 0)]), paint(WHITE, 1, stroke=14))
    c.drawLine(-110, -hb * .5, 110, -hb * .5, paint(WHITE, 1, stroke=10))
    if k > .5:
        kk = (k - .5) * 2
        c.save(); c.translate(0, -380); c.rotate(tilt)
        c.drawArc(skia.Rect.MakeXYWH(-300 * kk, -120, 600 * kk, 240), 0, 180, True, paint((236, 240, 244)))
        c.drawArc(skia.Rect.MakeXYWH(-300 * kk, -120, 600 * kk, 240), 0, 180, False, paint(GREY, 1, stroke=8))
        c.drawLine(280 * kk, 0, 120 * kk, -260 * kk, paint(WHITE, 1, stroke=10))
        c.drawRect(skia.Rect.MakeXYWH(100 * kk, -290 * kk, 40, 40), paint(GREY))
        c.restore()
    if a < 1: c.restore()
    c.restore()

def hook(c, t, D, ctx):
    hills(c, t, .85)
    person(c, W / 2, GY + 70, 1.4, t, prop="phone", mood="wow" if t > 1.4 else "smile", **townsfolk(5))
    # wifi waves rising to the stars
    for j in range(6):
        ph = (t * .7 + j / 6) % 1
        r = 60 + ph * 900
        c.drawArc(skia.Rect.MakeLTRB(W / 2 + 70 - r, GY - 230 - r, W / 2 + 70 + r, GY - 230 + r), 230, 80, False, paint(YEL, (1 - ph) * .8, stroke=10))
    # a galaxy that wobbles when the waves reach it
    gx, gy = W / 2, 720; w = 1 + .15 * math.sin(t * 20) * prog(t, 1.4, 1.8)
    for k in range(3):
        c.save(); c.translate(gx, gy); c.rotate(t * 30 + k * 120); c.scale(w, 1 / w)
        c.drawOval(skia.Rect.MakeLTRB(-180, -40, 180, 40), paint((180, 150, 255), .35)); c.restore()
    c.drawCircle(gx, gy, 30, paint(WHITE, .9))
    big_word(c, "WI-FI", W / 2, 300, 100, YEL, k=eback(prog(t, .3, .8)), a=prog(t, .3, .5))
    big_word(c, "VS", W / 2, 400, 60, WHITE, k=eback(prog(t, .7, 1.1)), a=prog(t, .7, .9))
    big_word(c, "UNIVERSE", W / 2, 500, 100, (190, 160, 255), k=eback(prog(t, 1.0, 1.5)), a=prog(t, 1.0, 1.2))

def intro(c, t, D, ctx):
    hills(c, t)
    town_tag(c, "GREEN BANK", "WEST VIRGINIA", a=prog(t, .1, .4), y=260)
    k = eo(prog(t, 1.9, 4.5))
    dish(c, 600, GY, 1.25, k=k)
    for i in range(4):
        house(c, 120 + i * 75, GY, 60, 50, wall=[(236, 200, 150), (200, 220, 236)][i % 2], roof=RED)
    if t > 4.5:
        label_box(c, "WORLD'S LARGEST STEERABLE", W / 2, 470, 38, bg=INK, a=prog(t, 4.5, 4.9))
    if t > 7.0:
        kk = eo(prog(t, 7.0, 7.8))
        y = 780; x0 = 600 - 360; x1 = x0 + 720 * kk
        c.drawLine(x0, y, x1, y, paint(RED, 1, stroke=8))
        c.drawLine(x0, y - 24, x0, y + 24, paint(RED, 1, stroke=8)); c.drawLine(x1, y - 24, x1, y + 24, paint(RED, 1, stroke=8))
        label_box(c, "100 METERS", 600, 860, 52, bg=RED, font="Inter-Black", a=prog(t, 7.3, 7.6))
        person(c, 980, GY + 60, .55, t, wave=prog(t, 7.6, 8.2), **townsfolk(9))

def listen(c, t, D, ctx):
    if t < 3.6:
        hills(c, t, 1.0)
        dish(c, 560, GY, 1.2)
        # galaxy + faint waves falling to the dish
        gx, gy = 540, 330
        for k in range(3):
            c.save(); c.translate(gx, gy); c.rotate(t * 20 + k * 120); c.drawOval(skia.Rect.MakeLTRB(-160, -36, 160, 36), paint((190, 160, 255), .35)); c.restore()
        c.drawCircle(gx, gy, 24, paint(WHITE))
        for j in range(4):
            ph = (t * .6 + j / 4) % 1; y = lerp(gy + 60, 820, ph)
            p = skia.Path(); p.moveTo(300, y)
            for xx in range(300, 800, 20): p.lineTo(xx, y + 14 * math.sin(xx * .05 + t * 5))
            c.drawPath(p, paint((190, 160, 255), (1 - ph) * .9, stroke=5))
        label_box(c, "FAINT SIGNALS", W / 2, 520, 44, bg=(120, 90, 200), a=prog(t, .4, .8))
    else:
        lt = t - 3.6
        c.clear(col((236, 232, 220)))
        items = [("WI-FI", 0.0), ("CELL PHONES", .9), ("MICROWAVES", 2.0)]
        for i, (name, st) in enumerate(items):
            y = 440 + i * 330; k = eback(prog(lt, st, st + .4))
            if k <= 0: continue
            x = 300
            c.save(); c.translate(x, y); c.scale(k, k)
            if name == "WI-FI": wifi_icon(c, 0, 50, 1.4, INK, 1, 1)
            elif name == "CELL PHONES": phone_icon(c, 0, 0, 1.1)
            else: microwave(c, 0, 0, 1.0)
            c.restore()
            ban(c, x, y, 120 * k, prog(lt, st + .3, st + .5))
            text(c, name, 470, y + 26, 66, INK, font="Inter-Black", align="left", a=prog(lt, st + .1, st + .4))
        label_box(c, "NEAR THE TELESCOPE", W / 2, 230, 44, bg=RED, a=prog(lt, .0, .3), font="Inter-Black")

def truck(c, x, y, s=1.0, color=GRN):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-160, -120, 200, 100), 12, 12, paint(color))
    c.drawRoundRect(skia.Rect.MakeXYWH(40, -150, 120, 130), 16, 16, paint(mixc(color, WHITE, .15)))
    c.drawRoundRect(skia.Rect.MakeXYWH(70, -135, 76, 56), 8, 8, paint((170, 210, 240)))
    for wx in (-100, 100): c.drawCircle(wx, -14, 34, paint(BLACK)); c.drawCircle(wx, -14, 14, paint(GREY))
    c.restore()

def diesel(c, t, D, ctx):
    hills(c, t)
    dish(c, 820, GY - 120, .7, a=.8)
    c.drawRect(skia.Rect.MakeLTRB(-50, GY - 10, W + 50, GY + 60), paint((90, 92, 100)))
    # gas car making radio noise (crossed out)
    k = prog(t, .2, .6)
    old_car_side(c, 300, 760, 1.3, RED, k, t * 3)
    for j in range(3):
        p = skia.Path(); p.moveTo(420, 650 - j * 30)
        for q in range(8): p.lineTo(440 + q * 22, 650 - j * 30 + (18 if q % 2 else -18))
        c.drawPath(p, paint(YEL, k * (.5 + .5 * math.sin(t * 12 + j)), stroke=6))
    if t > 2.6:
        ban(c, 360, 700, 210, prog(t, 2.6, 2.9))
        label_box(c, "SPARK PLUGS = RADIO NOISE", W / 2, 470, 40, bg=INK, a=prog(t, 3.0, 3.4))
    # diesel truck drives through
    p = prog(t, .4, 5.0)
    truck(c, lerp(-250, W + 250, p), GY + 50, 1.1)
    label_box(c, "DIESEL", lerp(-250, W + 250, p) - 40, GY - 160, 44, bg=GRN, font="Inter-Black")

def tower_icon(c, x, y, s=1.0, a=1.0):
    c.drawPath(poly_path([(x - 40 * s, y), (x, y - 220 * s), (x + 40 * s, y)]), paint(GREY, a, stroke=8 * s))
    for k in range(4): c.drawLine(x - 30 * s + k * 7 * s, y - 50 * s * k, x + 30 * s - k * 7 * s, y - 50 * s * k, paint(GREY, a, stroke=5 * s))
    c.drawCircle(x, y - 226 * s, 10 * s, paint(RED, a))

def zone(c, t, D, ctx):
    if t < 9.8:
        c.clear(col((222, 230, 210)))
        # map: rough rectangle zone with the dish at its heart
        k = eo(prog(t, .2, 1.4))
        cx, cy = W / 2, 820
        r = skia.Rect.MakeXYWH(cx - 420 * k, cy - 360 * k, 840 * k, 720 * k)
        c.drawRoundRect(r, 40, 40, paint((120, 90, 200), .18)); c.drawRoundRect(r, 40, 40, paint((120, 90, 200), 1, stroke=8))
        for i in range(8):
            ang = i * math.pi / 4 + .3
            tower_icon(c, cx + 520 * math.cos(ang), cy + 470 * math.sin(ang) + 100, .45)
        dish(c, cx, cy + 120, .5)
        label_box(c, "NATIONAL RADIO QUIET ZONE", W / 2, 300, 40, bg=(120, 90, 200), font="Inter-Black", a=prog(t, .3, .7))
        if t > 3.2:
            big_word(c, "13,000 SQ MI", cx, cy - 190, 90, INK, k=eback(prog(t, 3.2, 3.8)), a=prog(t, 3.2, 3.4), outline=(222, 230, 210))
        if t > 5.6:
            stamp(c, "1958", cx + 250, cy + 260, 80, RED, a=prog(t, 5.6, 5.8), scale=lerp(1.6, 1, eo(prog(t, 5.6, 6.0))))
    else:
        lt = t - 9.8
        hills(c, t)
        person(c, W / 2, GY + 70, 1.5, t, prop="phone", face=1, mood="flat" if lt < 1.5 else "smile", arms_up=0, **townsfolk(14))
        phone_icon(c, W / 2, 620, 2.0, bars=1 if int(t * 2) % 2 else 0)
        label_box(c, "SEARCHING…", W / 2, 880, 46, bg=INK, a=prog(lt, .2, .5))

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, listen=listen, diesel=diesel, zone=zone, outro=outro)
