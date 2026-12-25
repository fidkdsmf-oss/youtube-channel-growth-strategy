"""In This Town #3: Coober Pedy, Australia (living underground)."""
import re, math
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,°F]*|underground|half|dugouts|opal|hotel)$", re.I)
SURF = 720            # desert surface line in cutaway scenes
SAND = (214, 132, 74)
ROCK = (186, 102, 60)
ROCK2 = (160, 84, 50)
ROOM = (250, 226, 186)

def desert_sky(c, heat=0.0):
    sky(c, mixc((120, 180, 230), (250, 170, 90), heat), mixc((250, 226, 180), (255, 210, 150), heat))

def rock_layer(c, top=SURF):
    c.drawRect(skia.Rect.MakeLTRB(-60, top, W + 60, H + 60), paint(ROCK))
    for i in range(26):
        x = (i * 173) % W; y = top + 60 + (i * 97) % (H - top - 60)
        c.drawOval(skia.Rect.MakeXYWH(x, y, 70 + (i % 3) * 30, 18), paint(ROCK2, .6))
    c.drawRect(skia.Rect.MakeLTRB(-60, top - 18, W + 60, top + 8), paint(SAND))

def room(c, x, y, w, h, k=1.0):
    """Carved rounded room, centered x, floor y."""
    if k <= 0: return
    ww = w * k
    c.drawRoundRect(skia.Rect.MakeXYWH(x - ww / 2, y - h, ww, h), 60, 60, paint(ROOM))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - ww / 2, y - h, ww, h), 60, 60, paint(ROCK2, 1, stroke=6))

def mounds(c, base, n=7, a=1.0, seed=0):
    for i in range(n):
        x = 60 + ((i * 211 + seed * 97) % 980); s = 60 + (i * 37) % 60
        c.drawPath(poly_path([(x - s, base), (x, base - s * .8), (x + s, base)]), paint((236, 200, 150), a))

def hook(c, t, D, ctx):
    desert_sky(c, .3)
    sun(c, 860, 380, 80, t, (255, 196, 60))
    rock_layer(c)
    mounds(c, SURF - 10, 5)
    # entrance and stairs down, then a cosy room with a family
    c.drawRoundRect(skia.Rect.MakeXYWH(180, SURF - 150, 160, 160), 70, 70, paint(ROCK2))
    c.drawRoundRect(skia.Rect.MakeXYWH(205, SURF - 125, 110, 135), 50, 50, paint((60, 40, 30)))
    k = eo(prog(t, .2, 1.0))
    room(c, 620, 1200, 820, 380, k)
    if k > .8:
        c.drawRoundRect(skia.Rect.MakeXYWH(480, 1080, 260, 110), 30, 30, paint(BLUE))   # couch
        c.drawRoundRect(skia.Rect.MakeXYWH(470, 1040, 280, 70), 30, 30, paint(mixc(BLUE, INK, .2)))
        c.drawCircle(900, 900, 26, paint(YEL)); c.drawLine(900, 870, 900, 840, paint(INK, 1, stroke=3))
        for i, xx in enumerate((540, 680, 840)):
            person(c, xx, 1200, .9, t, wave=prog(t, .9 + .2 * i, 1.4 + .2 * i), **townsfolk(i + 30))
    # person walking down the stairs
    p = prog(t, 0, 1.4)
    for j in range(6): c.drawRect(skia.Rect.MakeXYWH(240 + j * 26, SURF + 20 + j * 70, 60, 14), paint(ROCK2))
    big_word(c, "UNDERGROUND", W / 2, 430, 104, RED, k=eback(prog(t, .6, 1.2)), a=prog(t, .6, .8), outline=WHITE)

def intro(c, t, D, ctx):
    heat = prog(t, 2.6, 5.5)
    desert_sky(c, heat)
    sun(c, W / 2, 560, lerp(90, 160, heat), t, (255, lerp(200, 150, heat), 50))
    ground(c, 1150, SAND, (230, 160, 100))
    for i in range(5):
        x = 80 + i * 240; c.drawPath(poly_path([(x - 90, 1150), (x, 1080 - (i % 2) * 30), (x + 90, 1150)]), paint((236, 200, 150)))
    # heat shimmer lines
    for j in range(5):
        y = 1000 - j * 60
        p = skia.Path(); p.moveTo(80, y)
        for xx in range(80, 1000, 40): p.lineTo(xx, y + 10 * math.sin(xx * .05 + t * 6 + j))
        c.drawPath(p, paint(WHITE, .35 * heat, stroke=4))
    town_tag(c, "COOBER PEDY", "SOUTH AUSTRALIA", a=prog(t, .1, .4) * (1 - prog(t, 2.6, 3.0)), y=260)
    thermometer(c, 860, 1080, lerp(70, 104, eo(prog(t, 2.9, 5.0))), 40, 115, 420, RED, a=prog(t, 2.6, 3.0),
                label=f"{int(lerp(70, 104, eo(prog(t, 2.9, 5.0))))}°F" if t > 2.9 else None)
    person(c, 380, 1280, 1.3, t, mood="wow" if heat > .5 else "smile", hat="cap", hat_color=RED, **townsfolk(33))
    if heat > .5:
        for j in range(3):
            yy = 1050 - ((t * 120 + j * 40) % 120)
            c.drawCircle(320 + j * 50, yy, 9, paint((120, 200, 255), .8))

def dugout(c, t, D, ctx):
    desert_sky(c, .6)
    sun(c, 860, 330, 90, t, (255, 180, 50))
    rock_layer(c)
    mounds(c, SURF - 10, 6, seed=2)
    # several dugouts appear, one per "resident group"
    rooms = [(300, 1000, 440, 220), (780, 1000, 420, 220), (540, 1330, 700, 260)]
    for i, (x, y, w, h) in enumerate(rooms):
        k = eo(prog(t, .3 + .5 * i, 1.0 + .5 * i))
        room(c, x, y, w, h, k)
        if k > .9:
            person(c, x - 60, y, .7, t, walk=0, **townsfolk(i * 2 + 50))
            person(c, x + 70, y, .7, t, face=-1, **townsfolk(i * 2 + 51))
    k = prog(t, 3.1, 3.4)
    label_box(c, "DUGOUTS", W / 2, 300, 64, bg=RED, font="Inter-Black", a=k)
    # temperature comparison
    if t > 4.4:
        k = prog(t, 4.4, 4.8)
        label_box(c, "SURFACE 104°F", 300, 470, 40, bg=RED, a=k, font="Inter-Black")
        label_box(c, "INSIDE 75°F", 780, 470, 40, bg=BLUE, a=prog(t, 5.0, 5.4), font="Inter-Black")
        # A/C unit crossed out
        kk = prog(t, 6.6, 7.0)
        c.drawRoundRect(skia.Rect.MakeXYWH(470, 560, 140, 90), 12, 12, paint(WHITE, kk))
        for j in range(5): c.drawLine(490, 580 + j * 14, 590, 580 + j * 14, paint(GREY, kk, stroke=4))
        if kk > 0: ban(c, 540, 605, 80, kk)

def under(c, t, D, ctx):
    rock_layer(c, 300)
    c.drawRect(skia.Rect.MakeLTRB(-60, 0, W + 60, 290), paint((250, 190, 120)))
    items = [("CHURCH", 0.0), ("SHOPS", 1.1), ("HOTEL", 2.4)]
    for i, (name, st) in enumerate(items):
        y = 640 + i * 300; k = eback(prog(t, st, st + .5))
        if k <= 0: continue
        room(c, W / 2, y + 100, 820, 240, min(1, k))
        x = W / 2 - 260
        if name == "CHURCH":
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 50, y - 100, 100, 180), 50, 50, paint(BLUE, .5))
            c.drawRect(skia.Rect.MakeXYWH(x - 6, y - 80, 12, 100), paint(WHITE)); c.drawRect(skia.Rect.MakeXYWH(x - 30, y - 56, 60, 12), paint(WHITE))
        elif name == "SHOPS":
            for j in range(3): c.drawRoundRect(skia.Rect.MakeXYWH(x - 70 + j * 50, y - 40, 40, 70), 6, 6, paint([RED, YEL, GRN][j]))
            c.drawRect(skia.Rect.MakeXYWH(x - 80, y + 30, 160, 12), paint(BROWN))
        else:
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 80, y - 10, 160, 60), 12, 12, paint(WHITE)); c.drawRoundRect(skia.Rect.MakeXYWH(x - 80, y - 40, 50, 40), 12, 12, paint(WHITE))
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 30, y - 20, 110, 30), 10, 10, paint(RED))
        text(c, name, W / 2 + 80, y + 30, 70, INK, font="Inter-Black", a=prog(t, st + .1, st + .4))
        person(c, W / 2 + 300, y + 100, .6, t, wave=prog(t, st + .3, st + .8), **townsfolk(i + 60))

def opal_gem(c, x, y, s=1.0, t=0.0):
    p = poly_path([(x, y - 40 * s), (x + 34 * s, y - 10 * s), (x + 20 * s, y + 34 * s), (x - 20 * s, y + 34 * s), (x - 34 * s, y - 10 * s)])
    sh = skia.GradientShader.MakeLinear([(x - 30 * s, y - 40 * s), (x + 30 * s, y + 34 * s)],
                                        [col((120, 220, 255)), col((180, 120, 255)), col((120, 255, 190)), col((255, 160, 200))])
    c.drawPath(p, skia.Paint(Shader=sh, AntiAlias=True))
    c.drawPath(p, paint(WHITE, .8, stroke=3))
    tw = .5 + .5 * math.sin(t * 6 + x)
    c.drawLine(x + 20 * s, y - 50 * s, x + 20 * s, y - 30 * s, paint(WHITE, tw, stroke=4)); c.drawLine(x + 10 * s, y - 40 * s, x + 30 * s, y - 40 * s, paint(WHITE, tw, stroke=4))

def opal(c, t, D, ctx):
    desert_sky(c, .4)
    rock_layer(c)
    nm = int(4 + 10 * prog(t, 4.5, 9.0))
    mounds(c, SURF - 10, nm, seed=5)
    # miners digging shafts
    for i in range(3):
        x = 220 + i * 320
        depth = 200 + 120 * prog(t, .5 * i, 6 + .5 * i)
        c.drawRect(skia.Rect.MakeXYWH(x - 50, SURF, 100, depth), paint((80, 50, 34)))
        person(c, x, SURF + depth, .7, t, hat="hard", prop="pick", **townsfolk(i + 70))
    for j in range(5):
        k = eback(prog(t, 1.9 + .2 * j, 2.4 + .2 * j))
        if k > 0: opal_gem(c, 150 + j * 195, 1360 + (j % 2) * 60, 1.2 * k, t)
    big_word(c, "OPAL CAPITAL", W / 2, 330, 96, RED, k=eback(prog(t, 1.9, 2.5)), a=prog(t, 1.9, 2.1), outline=WHITE)
    big_word(c, "OF THE WORLD", W / 2, 450, 70, INK, k=eback(prog(t, 2.3, 2.9)), a=prog(t, 2.3, 2.5), outline=WHITE)
    if t > 4.7:
        stamp(c, "1915", W / 2, 590, 90, RED, a=prog(t, 4.7, 4.9), scale=lerp(1.6, 1, eo(prog(t, 4.7, 5.1))))

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, dugout=dugout, under=under, opal=opal, outro=outro)
