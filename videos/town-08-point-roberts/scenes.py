"""In This Town #8: Point Roberts (Washington, US exclave reachable by land only via Canada)."""
import re, math
from gfx import *
from townkit import *

HL = re.compile(r"^(\d[\d,]*|another|own|Canada|twice|four|third|three|49th)$", re.I)
WATER = (120, 178, 220)
CAN = (246, 222, 214)
USA = (220, 232, 210)
BY = 900          # 49th parallel on the map

def the_map(c, t, a_line=1.0):
    c.clear(col(WATER))
    c.drawPath(poly_path([(-50, -50), (W + 50, -50), (W + 50, BY), (660, BY), (610, 700), (490, 660), (480, BY), (180, BY), (170, 700), (-50, 560)]), paint(CAN))
    c.drawPath(poly_path([(180, BY), (480, BY), (470, 1060), (330, 1160), (190, 1060)]), paint(USA))
    c.drawPath(poly_path([(660, BY), (W + 50, BY), (W + 50, H + 50), (800, H + 50), (720, 1300), (690, 1050)]), paint(USA))
    if a_line > 0:
        x = -40
        while x < W + 40:
            c.drawLine(x, BY, x + 30, BY, paint(INK, a_line, stroke=6)); x += 50
    text(c, "CANADA", 760, 520, 64, (190, 40, 50), font="Inter-Black")
    text(c, "USA", 900, 1200, 64, BLUE, font="Inter-Black")

def gate(c, x, y, a=1.0, open_=0.0):
    c.drawRect(skia.Rect.MakeXYWH(x - 8, y - 70, 16, 70), paint(INK, a))
    c.save(); c.translate(x, y - 60); c.rotate(-80 * open_)
    c.drawRect(skia.Rect.MakeXYWH(0, -6, 110, 12), paint(RED, a))
    for k in range(3): c.drawRect(skia.Rect.MakeXYWH(18 + k * 32, -6, 14, 12), paint(WHITE, a))
    c.restore()

def hook(c, t, D, ctx):
    sky(c); ground(c, 1250, (200, 196, 186))
    # car hits a border gate; flags of both countries
    k = eio(prog(t, .2, 2.0))
    flag(c, 160, 460, "US", 180, 110, prog(t, .2, .5)); flag(c, W - 340, 460, "CA", 180, 110, prog(t, .5, .8))
    gate(c, W / 2 + 60, 1250, open_=prog(t, 2.0, 2.6))
    c.drawRect(skia.Rect.MakeXYWH(W / 2 + 20, 1000, 200, 180), paint((236, 230, 214))); c.drawRect(skia.Rect.MakeXYWH(W / 2 + 20, 980, 220, 30), paint(INK))
    text(c, "BORDER", W / 2 + 125, 1060, 36, INK, font="Inter-Black")
    old_car_side(c, lerp(-200, W / 2 - 120, k), 1240, 1.0, color=RED, wheel_rot=t * 6 * (1 - k))
    big_word(c, "USA → CANADA → USA", W / 2, 330, 72, RED, k=eback(prog(t, .8, 1.4)), a=prog(t, .8, 1.0), outline=WHITE)

def intro(c, t, D, ctx):
    the_map(c, t, a_line=prog(t, 4, 5))
    town_tag(c, "POINT ROBERTS", "WASHINGTON, USA", a=prog(t, .1, .4), y=260)
    if t > 1.7:
        k = eback(prog(t, 1.7, 2.2))
        c.drawCircle(330, 1020, 150 * k, paint(YEL, .9, stroke=10))
        label_box(c, "POINT ROBERTS", 330, 1230, 40, bg=INK, font="Inter-Black", a=prog(t, 2.0, 2.3))

def line(c, t, D, ctx):
    the_map(c, t, a_line=1)
    label_box(c, "49th PARALLEL", 860, BY - 50, 40, bg=INK, font="Inter-Black", a=prog(t, .5, .9))
    # ruler swipe along the line
    x = lerp(-100, W + 100, eio(prog(t, .5, 3.5)))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 160, BY - 18, 160, 36), 8, 8, paint(YEL))
    if t > 3.6:
        c.drawCircle(330, 1020, 150, paint(YEL, .9, stroke=10))
        flag(c, 270, 985, "US", 120, 70, prog(t, 3.8, 4.2))
    if t > 6.8:
        for i, (ax, ay) in enumerate([(90, 1020), (330, 1250), (575, 1020)]):
            k = prog(t, 6.8 + i * .3, 7.2 + i * .3)
            c.drawCircle(ax, ay, 46 * eback(k), paint(WATER)); c.drawCircle(ax, ay, 46 * eback(k), paint(WHITE, 1, stroke=5))
            text(c, "~", ax, ay + 16, 54, WHITE, font="Inter-Black", a=k)
        k = prog(t, 7.8, 8.2)
        c.drawCircle(330, 790, 46 * eback(k), paint((190, 40, 50))); text(c, "CA", 330, 804, 36, WHITE, font="Inter-Black", a=k)
        label_box(c, "WATER ON 3 SIDES", W / 2, 400, 46, fg=INK, bg=YEL, font="Inter-Black", a=prog(t, 7.0, 7.4))

def drive(c, t, D, ctx):
    if t < 4.9:
        the_map(c, t)
        route = [(330, 1060), (330, 900), (340, 720), (480, 600), (760, 620), (780, 800), (780, 900), (820, 1060), (880, 1150)]
        k = eio(prog(t, .3, 4.5)); n = len(route) - 1; f = k * n; i = min(int(f), n - 1); r = f - i
        x = lerp(route[i][0], route[i + 1][0], r); y = lerp(route[i][1], route[i + 1][1], r)
        p = skia.Path(); p.moveTo(*route[0])
        for j in range(1, i + 1): p.lineTo(*route[j])
        p.lineTo(x, y); c.drawPath(p, paint(RED, 1, stroke=10))
        car(c, x, y, 0, RED, 1.0)
        for j, (bx, by_) in enumerate([(330, BY), (780, BY)]):
            if k > (.15 if j == 0 else .72):
                c.drawCircle(bx, by_, 34, paint(WHITE)); c.drawCircle(bx, by_, 34, paint(RED, 1, stroke=6))
                text(c, str(j + 1), bx, by_ + 14, 40, RED, font="Inter-Black")
        label_box(c, "2 BORDER CROSSINGS", W / 2, 420, 50, bg=RED, font="Inter-Black", a=prog(t, 2.5, 2.9))
    else:
        lt = t - 4.9
        sky(c); ground(c, 1250, (120, 170, 110))
        # tiny school
        house(c, 260, 1250, 300, 220, wall=(236, 210, 170), roof=RED, flag=None)
        label_box(c, "K – 3", 260, 900, 50, fg=INK, bg=YEL, font="Inter-Black", a=prog(lt, .3, .6))
        gate(c, 760, 1250, open_=.5 + .5 * math.sin(lt * 3))
        # school bus going back and forth
        bx = 780 + 180 * math.sin(lt * 1.2)
        c.drawRoundRect(skia.Rect.MakeXYWH(bx - 140, 1110, 280, 120), 18, 18, paint(YEL))
        for j in range(4): c.drawRect(skia.Rect.MakeXYWH(bx - 120 + j * 62, 1130, 46, 40), paint((200, 230, 250)))
        for wx in (-90, 90): c.drawCircle(bx + wx, 1236, 24, paint(INK))
        n = 1 + int(prog(lt, 1.5, 5.5) * 3.99)
        if lt > 1.5:
            counter(c, n, W / 2, 400, 160, RED)
            text(c, "BORDER CROSSINGS A DAY", W / 2, 470, 44, INK, font="Inter-Black")
        for i in range(3):
            person(c, 120 + i * 90, 1340, .7, t, wave=prog(lt, .5, 1), prop="bag", **townsfolk(i + 60))

def outro(c, t, D, ctx):
    series_outro(c, t, D)

SCENES = dict(hook=hook, intro=intro, line=line, drive=drive, outro=outro)
