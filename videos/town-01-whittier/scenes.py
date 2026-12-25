"""In This Town #1: Whittier, Alaska (one building)."""
import re, math
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|14|270|1950s|one|same|tunnel|night|trains)$", re.I)
GY = 1250  # ground line
TOWER_C = (226, 220, 204)

def scenery(c, t, night=0.0, snow_n=40):
    sky(c, mixc((150, 196, 230), (18, 26, 52), night), mixc((226, 240, 248), (40, 52, 90), night))
    mountains(c, GY - 120, [(120, 640, 360), (520, 780, 420), (960, 600, 340)], mixc((128, 146, 178), (50, 60, 90), night))
    mountains(c, GY - 40, [(-40, 380, 300), (380, 300, 260), (820, 420, 320), (1180, 340, 280)], mixc((96, 118, 150), (36, 46, 74), night))
    ground(c, GY, mixc(SNOW, (150, 160, 190), night), mixc((220, 230, 240), (120, 130, 160), night))
    if snow_n: snowfall(c, t, snow_n, 70, .8 - .3 * night, 20)

def begich(c, x=W / 2, floors=14, k=1.0, lit=None, w=300, h=760):
    shown = max(1, int(round(floors * k)))
    hh = h * shown / floors
    tower(c, x, GY, w, hh, shown, TOWER_C, (110, 140, 170), lit=lit, cols=6, roof=(170, 70, 60))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 34, GY - 80, 68, 80), 8, 8, paint(BROWN))
    return hh

def hook(c, t, D, ctx):
    scenery(c, t)
    begich(c, lit=lambda f, k: .25 + .75 * ((f * 7 + k * 3) % 5 == 0))
    # townsfolk stream into the single door
    for i in range(10):
        st = i * .32; side = -1 if i % 2 else 1
        p = prog(t, st, st + 2.0)
        if p <= 0 or p >= 1: continue
        x = lerp(W / 2 + side * 640, W / 2 + side * 10, eio(p))
        person(c, x, GY + 40 + (i % 3) * 18, .8 * lerp(1, .7, p), t, walk=1.6, face=-side, a=1 - prog(p, .85, 1), **winter(i))
    big_word(c, "1 BUILDING", W / 2, 330, 104, RED, k=eback(prog(t, .9, 1.5)), a=prog(t, .9, 1.1), outline=WHITE)

def intro(c, t, D, ctx):
    scenery(c, t)
    town_tag(c, "WHITTIER, ALASKA", a=prog(t, .1, .4) * (1 - prog(t, 5.2, 5.6)), y=260)
    # population: 27 little people icons (1 icon = 10 people) filling in
    if t < 5.6:
        n = int(27 * prog(t, 1.8, 4.6))
        a = 1 - prog(t, 5.2, 5.6)
        for i in range(n):
            r_, cI = divmod(i, 9)
            person(c, 170 + cI * 92, 640 + r_ * 210, .55, t, a=a, **winter(i))
        counter(c, 270 * prog(t, 1.8, 4.6), W / 2, 1180, 120, RED, a=prog(t, 1.8, 2.1) * a)
        text(c, "PEOPLE", W / 2, 1240, 44, INK, a=prog(t, 1.8, 2.1) * a)
    else:
        k = prog(t, 5.6, 8.2)
        begich(c, k=eo(k), lit=lambda f, kk: .3 + .7 * ((f + kk) % 3 == 0))
        label_box(c, "BEGICH TOWERS", W / 2, 260, 52, a=prog(t, 5.6, 5.9), font="Inter-Black", bg=RED)
        floors = int(round(14 * eo(k)))
        if floors:
            big_word(c, f"{floors} FLOORS", W / 2, 400, 82, INK, a=prog(t, 6.6, 6.9), k=eback(prog(t, 6.6, 7.2)))

FL_ICONS = [("POLICE", BLUE), ("POST OFFICE", RED), ("STORE", GRN), ("CLINIC", (220, 96, 140))]

def icon(c, kind, x, y, s=1.0):
    if kind == "POLICE":
        c.drawPath(poly_path([(x, y - 30 * s), (x + 26 * s, y - 18 * s), (x + 22 * s, y + 18 * s), (x, y + 30 * s), (x - 22 * s, y + 18 * s), (x - 26 * s, y - 18 * s)]), paint(YEL))
        c.drawCircle(x, y, 9 * s, paint(BLUE))
    elif kind == "POST OFFICE":
        c.drawRect(skia.Rect.MakeXYWH(x - 30 * s, y - 20 * s, 60 * s, 40 * s), paint(WHITE))
        c.drawLine(x - 30 * s, y - 20 * s, x, y + 4 * s, paint(INK, .6, stroke=3)); c.drawLine(x + 30 * s, y - 20 * s, x, y + 4 * s, paint(INK, .6, stroke=3))
    elif kind == "STORE":
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 24 * s, y - 14 * s, 48 * s, 40 * s), 6, 6, paint(BROWN))
        c.drawArc(skia.Rect.MakeXYWH(x - 14 * s, y - 32 * s, 28 * s, 34 * s), 180, 180, False, paint(BROWN, 1, stroke=5))
    elif kind == "CLINIC":
        c.drawRect(skia.Rect.MakeXYWH(x - 9 * s, y - 28 * s, 18 * s, 56 * s), paint(WHITE))
        c.drawRect(skia.Rect.MakeXYWH(x - 28 * s, y - 9 * s, 56 * s, 18 * s), paint(WHITE))

def inside(c, t, D, ctx):
    scenery(c, t, snow_n=25)
    tx = 360; w = 440; h = 760; floors = 14
    # cutaway tower
    c.drawRect(skia.Rect.MakeXYWH(tx - w / 2 + 14, GY - h + 16, w, h), paint(INK, .18))
    c.drawRect(skia.Rect.MakeXYWH(tx - w / 2, GY - h, w, h), paint(TOWER_C))
    c.drawRect(skia.Rect.MakeXYWH(tx - w / 2 + 16, GY - h + 16, w - 32, h - 32), paint((250, 238, 214)))
    fh = (h - 32) / floors
    for f in range(1, floors):
        c.drawLine(tx - w / 2 + 16, GY - 16 - f * fh, tx + w / 2 - 16, GY - 16 - f * fh, paint(TOWER_C, 1, stroke=6))
    # tiny residents on upper floors
    for f in range(5, floors):
        for j in range(2):
            px = tx - 150 + ((f * 53 + j * 170 + t * 30 * (1 if (f + j) % 2 else -1)) % 300)
            person(c, px, GY - 16 - f * fh - 4, .22, t, walk=1.4, **winter(f * 3 + j))
    # lower floors: services, appearing
    times = [0.2, 1.2, 2.1, 3.0]
    for i, ((name, clr), st) in enumerate(zip(FL_ICONS, times)):
        k = eback(prog(t, st, st + .4));
        if k <= 0: continue
        fy = GY - 16 - (i + 1) * fh * 1.0
        band_y = GY - 16 - (i + 1) * fh
        c.drawRect(skia.Rect.MakeXYWH(tx - w / 2 + 16, band_y, (w - 32) * k, fh), paint(clr, .85))
        icon(c, name, tx - w / 2 + 52, band_y + fh / 2, .62 * k)
        text(c, name, tx - w / 2 + 92, band_y + fh / 2 + 13, 34, WHITE, font="Inter-Black", align="left", a=prog(t, st + .1, st + .4))
    # school + tunnel
    if t > 4.3:
        k = prog(t, 4.3, 4.9)
        sx = 860
        house(c, sx, GY, 300, 230, wall=(236, 200, 150), roof=RED, a=k)
        label_box(c, "SCHOOL", sx, GY - 380, 40, a=k, bg=INK)
        # underground tunnel
        ty = GY + 70
        c.drawRoundRect(skia.Rect.MakeLTRB(tx + 60, ty - 46, sx + 20, ty + 46), 40, 40, paint((120, 110, 100), k))
        c.drawRoundRect(skia.Rect.MakeLTRB(tx + 70, ty - 36, sx + 10, ty + 36), 34, 34, paint((250, 220, 150), k))
        c.drawRect(skia.Rect.MakeXYWH(tx + 60, GY, 50, ty - GY), paint((120, 110, 100), k))
        c.drawRect(skia.Rect.MakeXYWH(sx - 30, GY, 50, ty - GY), paint((120, 110, 100), k))
        p = prog(t, 5.0, 8.0)
        if p > 0:
            person(c, lerp(tx + 110, sx - 10, p), ty + 34, .34, t, walk=2.0, face=1, prop="bag", **winter(77))
        label_box(c, "TUNNEL", (tx + sx) / 2, ty + 110, 34, a=k * prog(t, 5.0, 5.4), bg=RED)

def mountain_tunnel(c, t, night):
    # big mountain with tunnel mouth at left side
    c.drawPath(poly_path([(-200, GY), (380, 330), (1300, GY)]), paint(mixc((110, 128, 160), (40, 50, 80), night)))
    c.drawPath(poly_path([(250, 470), (380, 330), (520, 480), (440, 440), (380, 470), (310, 450)]), paint(mixc(SNOW, (170, 180, 210), night)))
    c.drawRoundRect(skia.Rect.MakeXYWH(560, GY - 230, 300, 260), 140, 140, paint((40, 40, 50)))
    c.drawRect(skia.Rect.MakeXYWH(560, GY - 100, 300, 130), paint((40, 40, 50)))
    c.drawArc(skia.Rect.MakeXYWH(548, GY - 242, 324, 300), 180, 180, False, paint((180, 170, 150), 1, stroke=22))

def tunnel(c, t, D, ctx):
    night = prog(t, 5.2, 6.0)
    sky(c, mixc((150, 196, 230), (14, 20, 44), night), mixc((226, 240, 248), (34, 44, 80), night))
    if night > 0:
        c.drawCircle(860, 360, 60, paint((250, 240, 210), night)); c.drawCircle(885, 345, 52, paint(mixc((150, 196, 230), (14, 20, 44), night)))
        for i in range(30): c.drawCircle((i * 197) % W, 200 + (i * 131) % 500, 2.5, paint(WHITE, night * .8))
    mountain_tunnel(c, t, night)
    ground(c, GY, mixc(SNOW, (150, 160, 190), night), mixc((220, 230, 240), (120, 130, 160), night))
    # road + rails
    c.drawRect(skia.Rect.MakeLTRB(-50, GY + 10, 860, GY + 70), paint((90, 92, 100)))
    for xx in range(-40, 860, 70): c.drawRect(skia.Rect.MakeXYWH(xx, GY + 38, 34, 6), paint(YEL))
    label_box(c, "ONE LANE", 300, 560, 44, a=prog(t, 1.4, 1.8) * (1 - night), bg=YEL, fg=INK, font="Inter-Black")
    # car enters, then train enters
    pc = prog(t, 1.6, 3.4)
    if 0 < pc < 1: old_car_side(c, lerp(-150, 720, eio(pc)), GY + 30, .9, RED, 1 - prog(pc, .85, 1), pc * 40)
    pt = prog(t, 3.3, 5.3)
    if 0 < pt < 1:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, 0, 720, H)); train(c, lerp(-100, 1100, eio(pt)), GY + 60, .9, 1, cars=3); c.restore()
    if t > 3.3 and t < 5.3:
        label_box(c, "TRAINS TOO", 300, 660, 40, a=prog(t, 3.4, 3.7) * (1 - prog(t, 5.0, 5.3)), bg=INK)
    # gate closes
    if t > 5.4:
        k = eback(prog(t, 5.4, 6.0))
        c.drawRect(skia.Rect.MakeXYWH(540, GY - 6, 16, 60), paint(INK))
        c.save(); c.translate(548, GY); c.rotate(lerp(-80, 0, k))
        for j in range(6):
            c.drawRect(skia.Rect.MakeXYWH(-4 + j * 52, -16, 52, 22), paint(RED if j % 2 == 0 else WHITE))
        c.restore()
        stamp(c, "CLOSED", 700, 560, 84, RED, a=prog(t, 5.6, 5.9), scale=lerp(1.6, 1, eo(prog(t, 5.6, 6.0))))
    # stranded driver
    if t > 6.7:
        p = prog(t, 6.7, 7.6)
        person(c, lerp(-80, 300, eo(p)), GY + 60, .9, t, walk=1.6 * (1 - p), face=1 if p < 1 else 0,
               mood="sad" if p >= 1 else "smile", **winter(5))
        # clock
        cx, cy = 160, 520; k = prog(t, 7.4, 7.8)
        c.drawCircle(cx, cy, 70, paint(WHITE, k)); c.drawCircle(cx, cy, 70, paint(INK, k, stroke=8))
        ang = (t - 7.4) * 4
        c.drawLine(cx, cy, cx + 50 * math.sin(ang), cy - 50 * math.cos(ang), paint(RED, k, stroke=6))
        c.drawLine(cx, cy, cx + 30 * math.sin(ang / 12), cy - 30 * math.cos(ang / 12), paint(INK, k, stroke=8))
        text(c, "UNTIL MORNING", cx + 20, cy + 120, 34, WHITE, font="Inter-Black", a=k)

def why(c, t, D, ctx):
    if t < 3.8:
        k = prog(t, 0, .4)
        sky(c, (222, 206, 170), (240, 228, 200))
        mountains(c, GY - 40, [(150, 500, 360), (700, 620, 420)], (170, 150, 120), snow=True)
        ground(c, GY, (232, 220, 196))
        begich(c, lit=lambda f, kk: 0, w=300)
        for i in range(5):
            person(c, 180 + i * 180, GY + 70, .8, t, shirt=(110, 120, 70), pants=(90, 96, 60), hat="cap", hat_color=(100, 110, 64),
                   seed=i + 3, skin=SKINS[(i * 2) % len(SKINS)], hair=HAIRS[i % 4], arms_up=0, mood="flat")
        stamp(c, "ARMY", W / 2, 290, 100, (110, 120, 70), a=prog(t, .2, .5), scale=lerp(1.5, 1, eo(prog(t, .2, .6))))
        big_word(c, "1950s", W / 2, 420, 110, INK, a=prog(t, .8, 1.1), k=eback(prog(t, .8, 1.4)), outline=(240, 228, 200))
    else:
        lt = t - 3.8
        sky(c, (90, 110, 150), (160, 175, 200))
        # big warm windows with residents
        c.drawRect(skia.Rect.MakeXYWH(60, 300, 960, 900), paint(TOWER_C))
        for r_ in range(2):
            for k in range(2):
                wx = 110 + k * 470; wy = 360 + r_ * 420
                c.drawRect(skia.Rect.MakeXYWH(wx, wy, 390, 340), paint((255, 214, 130)))
                c.save(); c.clipRect(skia.Rect.MakeXYWH(wx, wy, 390, 340))
                person(c, wx + 195, wy + 420, 1.3, t, wave=prog(lt, .3 + .25 * (r_ * 2 + k), .8 + .25 * (r_ * 2 + k)), **townsfolk(r_ * 2 + k + 11))
                c.restore()
                c.drawRect(skia.Rect.MakeXYWH(wx, wy, 390, 340), paint(BROWN, 1, stroke=14))
                c.drawLine(wx + 195, wy, wx + 195, wy + 340, paint(BROWN, 1, stroke=8))
        snowfall(c, t, 160, 260, .95, 260, size=1.4)
        ground(c, GY, SNOW)
        label_box(c, "WARM INSIDE", W / 2, 230, 50, a=prog(lt, .5, .8), bg=RED, font="Inter-Black")

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, inside=inside, tunnel=tunnel, why=why, outro=outro)
