"""Unofficial Snickers spec ad (9:16, Russian). All art, music and SFX are generated here.
Voice lines in audio/*.mp3 were made with ElevenLabs.
Usage: python render.py [out.mp4]   |   python render.py --stills DIR
Needs: skia-python, numpy, ffmpeg, Inter font.
"""
import math, os, random, subprocess, sys, wave
import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SR = 1080, 1920, 30, 48000
# scene starts (s): problem, yawn, offer, save, packshot, end
S1, S2, S3, S4, S5, END = 0.0, 4.0, 9.4, 14.0, 17.4, 22.0
VOICE = [("a_friend", 0.35), ("b_sleepy", 4.05), ("c_friend", 9.6),
         ("d_ready", 15.3), ("e_announcer", 17.9)]
FONT = "/usr/share/fonts/opentype/inter/"


def C(hex_, a=1.0):
    return skia.Color((hex_ >> 16) & 255, (hex_ >> 8) & 255, hex_ & 255, int(255 * max(0, min(1, a))))

def P(c, a=1.0, w=None):
    p = skia.Paint(AntiAlias=True, Color=C(c, a))
    if w:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def clamp(x): return max(0.0, min(1.0, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def eo(x): return 1 - (1 - clamp(x)) ** 3
def back(x): x = clamp(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

def oval(c, x, y, rx, ry, col, a=1.0):
    c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), P(col, a))

def rrect(c, x0, y0, x1, y1, r, paint):
    c.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r, paint)

def path(pts, close=False):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p

def quad(c, a, b, d, col, w):
    p = skia.Path(); p.moveTo(*a); p.quadTo(*b, *d); c.drawPath(p, P(col, 1, w))

_tf = {}
def font(name, size):
    if name not in _tf:
        _tf[name] = skia.Typeface.MakeFromFile(FONT + name + ".otf")
    return skia.Font(_tf[name], size)

def text(c, s, x, y, size, col=0xFFFFFF, name="InterDisplay-Black", a=1.0,
         outline=None, ow=14, maxw=1000):
    f = font(name, size)
    w = f.measureText(s)
    if w > maxw:
        f = font(name, size * maxw / w); w = f.measureText(s)
    if outline is not None:
        c.drawString(s, x - w / 2, y, f, P(outline, a, ow))
    c.drawString(s, x - w / 2, y, f, P(col, a))

def gradient(c, top, bot, y0=0, y1=H):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, y0), skia.Point(0, y1)], [C(top), C(bot)]))
    c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), p)


# ---------- set ----------
def stadium(c, t, cheer=0.0):
    gradient(c, 0x1B1F52, 0xF08A5D, 0, 1150)
    for x in (110, 970):  # floodlights
        c.drawLine(x, 150, x, 760, P(0x232648, 1, 16))
        rrect(c, x - 75, 90, x + 75, 180, 14, P(0x232648))
        for i in range(8):
            lx, ly = x - 52 + 35 * (i % 4), 115 + 38 * (i // 4)
            oval(c, lx, ly, 13, 13, 0xFFF6C4)
            oval(c, lx, ly, 30, 30, 0xFFF6C4, 0.12)
    rnd = random.Random(3)
    c.drawRect(skia.Rect.MakeLTRB(0, 640, W, 1150), P(0x2C2250))
    for row in range(9):
        for i in range(22):
            x = i * 52 + (row % 2) * 26 + rnd.uniform(-8, 8)
            y = 690 + row * 52 + math.sin(t * 9 + rnd.random() * 6) * 14 * cheer
            oval(c, x, y, 18, 20, rnd.choice([0x59447C, 0x6F548F, 0x493A6C, 0x8A6A9E]))
    gradient(c, 0x3FA65A, 0x1F6B3A, 1150, H)
    for i in range(0, 8, 2):
        c.drawRect(skia.Rect.MakeLTRB(0, 1150 + i * 100, W, 1250 + i * 100), P(0x000000, 0.08))
    c.drawLine(0, 1500, W, 1500, P(0xFFFFFF, 0.7, 10))

def goal(c, bulge=(0, 0, 0)):
    bx, by, amt = bulge
    for gx in range(110, 990, 62):
        quad(c, (gx, 560), (gx + (bx - gx) * amt * 0.3, by), (gx, 1500), 0xFFFFFF, 2)
    for gy in range(600, 1500, 62):
        quad(c, (90, gy), (bx, gy + (by - gy) * amt * 0.6), (990, gy), 0xFFFFFF, 2)
    c.drawPath(path([(90, 1500), (90, 560), (990, 560), (990, 1500)]), P(0xFFFFFF, 1, 30))

def ball(c, x, y, r, rot=0.0):
    oval(c, x, y, r, r, 0xF7F7F7)
    c.save(); c.translate(x, y); c.rotate(rot)
    def pent(cx, cy, s):
        c.drawPath(path([(cx + s * math.sin(i * 1.2566), cy - s * math.cos(i * 1.2566)) for i in range(5)], True), P(0x1C1C22))
    pent(0, 0, r * 0.36)
    for i in range(5):
        a = i * 1.2566 + 0.628
        px, py = math.sin(a) * r * 0.76, -math.cos(a) * r * 0.76
        pent(px, py, r * 0.19)
    c.restore()
    c.drawCircle(x, y, r, P(0x1C1C22, 1, 5))


# ---------- characters ----------
FUR, FUR_D, CREAM, MASK, SHIRT = 0x9A7B5B, 0x6E5540, 0xE8D3B0, 0x5A4232, 0xF5C21B

def closed_or_open(c, x, y, lid, r=17):
    if lid > 0.75:
        quad(c, (x - r, y), (x, y + r * 0.9), (x + r, y), 0x17100C, 8)
    else:
        oval(c, x, y, r, r, 0x17100C)
        oval(c, x + 5, y - 6, 5, 5, 0xFFFFFF)
        if lid > 0:
            c.save(); c.clipRect(skia.Rect.MakeLTRB(x - r - 2, y - r - 2, x + r + 2, y - r + 2 * r * lid))
            oval(c, x, y, r + 2, r + 2, MASK); c.restore()

def sloth_head(c, x, y, t, yawn=0.0, lid=0.55, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt)
    oval(c, 0, 0, 150, 138, FUR)
    for i in range(-2, 3):
        quad(c, (i * 28, -128), (i * 36, -172), (i * 48, -150), FUR, 13)
    oval(c, 0, 14, 122, 104, CREAM)
    for s in (-1, 1):
        c.save(); c.translate(s * 60, -2); c.rotate(s * 28)
        oval(c, 0, 0, 58, 33, MASK); c.restore()
        closed_or_open(c, s * 52, -6, lid)
    oval(c, 0, 34, 27, 19, 0x2B1B12)
    if yawn > 0.05:
        oval(c, 0, 82, 22 + 18 * yawn, 8 + 40 * yawn, 0x3A1616)
        oval(c, 0, 92 + 22 * yawn, 20 + 8 * yawn, 6 + 10 * yawn, 0xD9707A)
    else:
        quad(c, (-38, 70), (0, 92), (38, 70), 0x2B1B12, 8)
    c.restore()

def limb(c, a, b, d, col, w):
    quad(c, a, b, d, col, w)

def claws(c, x, y, up=True):
    for i in (-1, 0, 1):
        quad(c, (x + i * 17, y), (x + i * 20, y - 34), (x + i * 20 + 14, y - 22), 0xEFE3CC, 9)

def jersey(c, x, y):
    rrect(c, x - 118, y, x + 118, y + 260, 95, P(SHIRT))
    text(c, "1", x, y + 175, 130, 0x1B1F52)

def sloth_hanging(c, t):
    """Hangs from the crossbar by both arms."""
    sw = math.sin(t * 1.6) * 5
    c.save(); c.translate(540, 560); c.rotate(sw)
    for s in (-1, 1):
        limb(c, (s * 95, 360), (s * 230, 190), (s * 190, 0), FUR_D, 62)
        claws(c, s * 190, 12)
    for s in (-1, 1):
        limb(c, (s * 60, 500), (s * 130, 610), (s * 75, 690), FUR_D, 60)
    jersey(c, 0, 320)
    oval(c, 0, 560, 100, 70, 0x24285A)
    sloth_head(c, 0, 270, t, lid=0.62, tilt=-8)
    c.restore()

def person(c, x, y, s=1.0, arms="up", mouth=True):
    """Lyokha, human goalkeeper. (x, y) = hip centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    skin = 0xF0B98D
    for k in (-1, 1):
        limb(c, (k * 60, 10), (k * 150, 110), (k * 115, 260), 0x24285A, 72)
        oval(c, k * 128, 280, 66, 38, 0xF7F7F7)
    for k in (-1, 1):
        end = (k * 250, -500) if arms == "up" else (k * 230, -90)
        mid = (k * 220, -300) if arms == "up" else (k * 220, -220)
        limb(c, (k * 90, -250), mid, end, SHIRT, 70)
        oval(c, end[0], end[1] - 10, 55, 62, 0xE8402A)
    rrect(c, -125, -300, 125, 40, 85, P(SHIRT))
    text(c, "1", 0, -95, 150, 0x1B1F52)
    oval(c, 0, -400, 112, 120, skin)
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-122, -535, 122, -310), 180, 180)
    p.quadTo(40, -455, -122, -420); p.close(); c.drawPath(p, P(0x3B2418))
    for k in (-1, 1):
        oval(c, k * 42, -405, 14, 17, 0x17100C)
        quad(c, (k * 20, -445), (k * 45, -462), (k * 72, -440), 0x3B2418, 10)
    if mouth:
        q = skia.Path(); q.moveTo(-52, -352); q.quadTo(0, -280, 52, -352); q.close()
        c.drawPath(q, P(0x5A1E1E))
        c.drawLine(-36, -345, 36, -345, P(0xFFFFFF, 1, 12))
    c.restore()


# ---------- product (own drawing, not the official logo) ----------
def bar_wrapped(c, x, y, s=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for k in (-1, 1):
        pts = [(k * 360, -130)]
        for i in range(9):
            pts.append((k * (430 if i % 2 else 405), -130 + i * 32.5))
        pts.append((k * 360, 130))
        c.drawPath(path(pts, True), P(0x3A2013))
    rrect(c, -375, -140, 375, 140, 22, P(0x4A2817))
    rrect(c, -335, -100, 335, 100, 40, P(0x1D3A8A))
    rrect(c, -320, -86, 320, 86, 32, P(0xFFFFFF))
    rrect(c, -308, -74, 308, 74, 26, P(0x16307A))
    c.save(); c.skew(-0.14, 0)
    text(c, "СНИКЕРС", 0, 40, 112, 0xE6252F, "InterDisplay-BlackItalic", outline=0xFFFFFF, ow=14, maxw=540)
    c.restore()
    c.restore()

def peanut(c, x, y, r, rot):
    c.save(); c.translate(x, y); c.rotate(rot)
    oval(c, 0, 0, r * 1.35, r, 0xA9743B); oval(c, -2, -3, r * 1.15, r * 0.8, 0xE2B56C)
    oval(c, -r * 0.4, -r * 0.3, r * 0.35, r * 0.18, 0xF6D9A0)
    c.restore()

def bar_cut(c, x, y, k):
    """Cross-section; k 0..1 assembles the layers."""
    c.save(); c.translate(x, y); c.rotate(-7)
    a, b, d = back(prog(k, 0, .55)), back(prog(k, .2, .75)), back(prog(k, .4, 1))
    c.save(); c.translate(-(1 - a) * 900, 0)
    rrect(c, -400, 20, 400, 170, 55, P(0xD9A566))  # nougat
    rnd = random.Random(5)
    for _ in range(60):
        oval(c, rnd.uniform(-370, 370), rnd.uniform(50, 140), 5, 4, 0xF1CB93)
    c.restore()
    c.save(); c.translate((1 - b) * 900, 0)
    rrect(c, -400, -110, 400, 45, 45, P(0xC97A12))  # caramel
    for i in range(14):
        peanut(c, -345 + i * 53, -30 + (i % 3 - 1) * 30, 30, (i * 47) % 90 - 45)
    quad(c, (-370, -85), (0, -100), (370, -85), 0xF7B53A, 14)
    c.restore()
    c.save(); c.translate(0, -(1 - d) * 900)
    p = skia.Path(); p.moveTo(-420, -20); p.lineTo(-420, -120); p.quadTo(-420, -185, -340, -185)
    for i in range(8):
        x0 = -340 + i * 85
        p.quadTo(x0 + 42, -150 if i % 2 else -215, x0 + 85, -185)
    p.quadTo(420, -185, 420, -120); p.lineTo(420, -20); p.quadTo(390, -70, 360, -80)
    p.quadTo(0, -115, -360, -80); p.quadTo(-390, -70, -420, -20); p.close()
    c.drawPath(p, P(0x5A2E18))
    rrect(c, -420, 140, 420, 190, 25, P(0x5A2E18))
    quad(c, (-330, -160), (-100, -190), (120, -162), 0x8A5030, 12)
    c.restore()
    c.restore()


# ---------- captions ----------
CAPS = [(0.35, 3.75, ["— Лёха! Ты чего висишь?!", "Мяч летит!"]),
        (5.0, 9.25, ["— Да ща-а… поймаю…", "в четверг…"]),
        (9.6, 13.75, ["— Голодный ты — вылитый", "ленивец. На, жуй!"]),
        (15.3, 17.3, ["— Всё! Я в игре!"])]

def captions(c, t):
    for a, b, lines in CAPS:
        if a <= t < b:
            s = back(prog(t, a, a + .25))
            c.save(); c.translate(540, 1655); c.scale(lerp(.6, 1, s), lerp(.6, 1, s))
            for i, ln in enumerate(lines):
                text(c, ln, 0, i * 84, 70, outline=0x14142B, maxw=960)
            c.restore()


# ---------- scenes ----------
def scene1(c, t):
    stadium(c, t); goal(c)
    sloth_hanging(c, t)
    k = prog(t, 0.6, 4.0)
    x, y = lerp(-90, 300, k), lerp(1750, 1180, k) - math.sin(k * math.pi) * 180
    ball(c, x, y, lerp(95, 62, k), t * 260)
    text(c, "90-я МИНУТА", 540, 300, 100, 0xFFE14D, outline=0x14142B, a=prog(t, 0.05, .3))

def scene2(c, t):
    lt = t - S2
    z = 1 + 0.06 * prog(lt, 0, 5.4)
    c.save(); c.translate(540, 900); c.scale(z, z); c.translate(-540, -900)
    hit = prog(lt, 2.2, 2.7)
    stadium(c, t)
    goal(c, (830, 1250, math.sin(hit * math.pi) * 1.0 + 0.35 * (hit >= 1)))
    sw = math.sin(t * 1.4) * 12
    for s in (-1, 1):
        limb(c, (420 + s * 150 + sw, 1130), (420 + s * 360, 900), (420 + s * 300, 560), FUR_D, 100)
        claws(c, 420 + s * 300, 580)
    jersey(c, 420 + sw, 1090)
    yawn = math.sin(math.pi * prog(lt, 0.0, 1.5))
    c.save(); c.translate(420 + sw, 900); c.scale(1.75, 1.75)
    sloth_head(c, 0, 0, t, yawn=yawn, lid=0.9 if yawn > .3 else 0.62, tilt=-10 + math.sin(t) * 3)
    c.restore()
    if lt > 1.8:
        k = prog(lt, 1.8, 2.5)
        ball(c, lerp(1200, 850, k), lerp(900, 1260, k) + 180 * prog(lt, 2.7, 3.2), 72, k * 500)
    for i in range(3):
        k = (lt * 0.55 + i / 3) % 1
        if lt > 1.3:
            text(c, "z", 690 + k * 170, 750 - k * 380, 60 + k * 100, a=1 - k, outline=0x14142B, ow=10)
    c.restore()
    if lt > 2.7:
        s = back(prog(lt, 2.7, 3.0))
        c.save(); c.translate(540, 330); c.scale(s, s)
        rrect(c, -300, -110, 300, 70, 40, P(0x14142B, .85))
        text(c, "СЧЁТ 0 : 1", 0, 10, 90, 0xFF5A4D)
        c.restore()

def burst(c, x, y, t, col1, col2):
    c.drawColor(C(col1))
    c.save(); c.translate(x, y); c.rotate(t * 14)
    for i in range(18):
        a, b = math.radians(i * 20), math.radians(i * 20 + 10)
        c.drawPath(path([(0, 0), (2200 * math.cos(a), 2200 * math.sin(a)), (2200 * math.cos(b), 2200 * math.sin(b))], True), P(col2))
    c.restore()

def scene3(c, t):
    lt = t - S3
    burst(c, 540, 930, t, 0x16307A, 0x1E3F99)
    if lt < 2.0:
        x = lerp(-700, 540, back(prog(lt, 0, .7)))
        limb(c, (x - 900, 1550), (x - 420, 1350), (x - 200, 1030), 0xF0B98D, 190)
        bar_wrapped(c, x, 930, 1.22, -12 + math.sin(t * 5) * 2)
        for i in range(-1, 3):
            limb(c, (x - 220 + i * 70, 1130), (x - 190 + i * 74, 1090), (x - 170 + i * 74, 1040), 0xF0B98D, 62)
        text(c, "НА, ЖУЙ!", 540, 450, 150, 0xFFE14D, outline=0x14142B, a=prog(lt, .4, .6))
    else:
        bar_cut(c, 540, 940, prog(lt, 2.0, 3.3))
        for i, (s, yy) in enumerate([("ШОКОЛАД", 420), ("АРАХИС · КАРАМЕЛЬ", 540), ("НУГА", 1370)]):
            text(c, s, 540, yy, 110 if i != 1 else 88, 0xFFE14D, outline=0x14142B,
                 a=prog(lt, 2.4 + i * .4, 2.6 + i * .4))

BITE = 14.15
def scene4(c, t):
    lt = t - S4
    if t < BITE + 0.55:  # bite
        burst(c, 540, 900, t, 0xF5A21B, 0xF7B53A)
        bite = t >= BITE
        c.save()
        if bite:
            clip = skia.Path()
            for i, (bx, by) in enumerate([(850, 800), (800, 900), (845, 1010)]):
                clip.addCircle(bx, by, 95)
            c.clipPath(clip, skia.ClipOp.kDifference, True)
        bar_wrapped(c, 500, 900, 1.15, 0)
        c.restore()
        text(c, "ХРУМ!" if bite else "АМ…", 540, 520, 220, 0xFFFFFF, outline=0x5A2E18, ow=30)
        if bite:
            rnd = random.Random(9)
            k = t - BITE
            for _ in range(26):
                vx, vy = rnd.uniform(-200, 500), rnd.uniform(-700, 200)
                peanut(c, 830 + vx * k, 900 + vy * k + 1400 * k * k, rnd.uniform(12, 30), rnd.uniform(0, 180) + k * 400)
        return
    k = prog(t, BITE + 0.55, 15.35)
    stadium(c, t, cheer=prog(t, 15.2, 15.6)); goal(c)
    hx, hy = lerp(420, 610, eo(k)), lerp(1300, 1060, eo(k))
    c.save(); c.translate(hx, hy); c.rotate(lerp(0, 24, eo(k)))
    person(c, 0, 0, 0.95, "up")
    c.restore()
    handx, handy = 930, 680
    if t < 15.35:
        ball(c, lerp(-100, handx, k), lerp(1500, handy, k), lerp(110, 80, k), t * 700)
    else:
        ball(c, handx, handy, 84, 20)
        s = back(prog(t, 15.35, 15.7))
        c.save(); c.translate(540, 360); c.rotate(-6); c.scale(s, s)
        text(c, "СЕЙВ!!!", 0, 0, 220, 0xFFE14D, outline=0x14142B, ow=34)
        c.restore()
        rnd = random.Random(11)
        for _ in range(110):
            x0, v, sp = rnd.uniform(0, W), rnd.uniform(500, 1100), rnd.uniform(2, 8)
            y = -rnd.uniform(0, 700) + v * (t - 15.35)
            c.save(); c.translate(x0 + math.sin(t * sp) * 30, y); c.rotate(t * sp * 60)
            c.drawRect(skia.Rect.MakeLTRB(-11, -6, 11, 6), P(rnd.choice([0xFFE14D, 0xFF5A4D, 0x5AD1FF, 0xFFFFFF])))
            c.restore()

def scene5(c, t):
    lt = t - S5
    burst(c, 540, 900, t * .6, 0x4A2817, 0x57301C)
    text(c, "ТЫ — НЕ ТЫ,", 540, 360, 130, a=prog(lt, 1.6, 1.9), outline=0x14142B)
    text(c, "КОГДА ГОЛОДЕН", 540, 510, 130, 0xFFE14D, a=prog(lt, 2.75, 3.0), outline=0x14142B)
    s = back(prog(lt, .1, .8))
    bar_wrapped(c, 540, 950, 1.2 * max(.01, s), -9 + math.sin(t * 2) * 1.5)
    for i in range(9):
        a = i * .7 + t * .5
        peanut(c, 540 + math.cos(a) * 450, 950 + math.sin(a) * 330, 26, a * 60)
    person(c, 540, 1600, 0.55, "down")
    text(c, "Неофициальный концепт-ролик · не является рекламой правообладателя",
         540, 1855, 30, name="Inter-Medium", a=.75)

def frame(c, t):
    if t < S2: scene1(c, t)
    elif t < S3: scene2(c, t)
    elif t < S4: scene3(c, t)
    elif t < S5: scene4(c, t)
    else: scene5(c, t)
    captions(c, t)
    for cut in (S2, S3, S4, BITE + .55, S5):  # flash on cuts
        d = t - cut
        if 0 <= d < .18:
            c.drawColor(C(0xFFFFFF, .85 * (1 - d / .18)))


# ---------- audio ----------
def decode(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def mix(out):
    n = int(END * SR)
    rng = np.random.default_rng(4)
    voice, fx, music = np.zeros(n), np.zeros(n), np.zeros(n)

    def add(buf, at, sig):
        i = int(at * SR); j = min(n, i + len(sig))
        buf[i:j] += sig[:j - i]

    for name, at in VOICE:
        v = decode(os.path.join(HERE, "audio", name + ".mp3"))
        add(voice, at, v * 0.85 / max(1e-6, np.abs(v).max()))

    def tt(d): return np.arange(int(d * SR)) / SR
    def noise(d): return rng.uniform(-1, 1, int(d * SR))
    def smooth(x, k): return np.convolve(x, np.ones(k) / k, "same")

    def whistle(at):
        x = tt(.55); add(fx, at, .16 * np.sin(2 * np.pi * (2600 * x + 12 * np.sin(2 * np.pi * 28 * x))) * np.minimum(1, (.55 - x) * 10))
    def whoosh(at):
        x = tt(.4); add(fx, at - .2, .5 * smooth(noise(.4), 12) * np.sin(np.pi * x / .4) ** 2)
    def thud(at, f=90):
        x = tt(.35); add(fx, at, .7 * np.sin(2 * np.pi * f * x * (1 - x)) * np.exp(-12 * x))
    def crunch(at):
        for i in range(14):
            d = rng.uniform(.012, .035)
            add(fx, at + i * .022 + rng.uniform(0, .01), .6 * noise(d) * np.linspace(1, 0, int(d * SR)))
    def roar(at, d, g):
        x = tt(d); add(fx, at, g * smooth(noise(d), 30) * np.minimum(1, x * 4) * np.minimum(1, (d - x) * 2))

    whistle(0.0); roar(0, 4.0, .35)
    for cut in (S2, S3, S4, BITE + .55, S5): whoosh(cut)
    thud(S2 + 2.5, 70); roar(S2 + 2.6, 1.6, .5)  # conceded
    for i in range(3): thud(S3 + 2.1 + i * .3, 180 - i * 20)
    crunch(BITE); crunch(BITE + .25)
    thud(15.35, 110); roar(15.35, 2.2, 1.1); whistle(16.6)

    def note(m, d, g, decay):
        x = tt(d); f = 440 * 2 ** ((m - 69) / 12)
        return g * (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-decay * x) * np.minimum(1, x * 200)

    # slow, drooping tune while hungry
    for i in range(int(S4 / .8)):
        add(music, i * .8, note([48, 51, 46, 43][i % 4], .8, .22, 3))
    # upbeat groove after the bite
    step, t0, i = 60 / 128 / 2, BITE + .55, 0
    chords = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [65, 69, 72]]
    while t0 + i * step < END - .4:
        at, ch = t0 + i * step, chords[(i // 8) % 4]
        if i % 2 == 0: add(music, at, note(ch[0] - 24, .3, .35, 8))
        if i % 4 == 0: thud(at, 60)
        if i % 4 == 2: add(music, at, .18 * noise(.09) * np.linspace(1, 0, int(.09 * SR)) ** 2)
        add(music, at, note(ch[i % 3] + 12, .25, .1, 14))
        i += 1
    add(music, END - .5, sum(note(m, .5, .12, 5) for m in (60, 64, 67, 72)))

    # duck music and effects under the voices
    env = smooth(np.abs(voice), int(.12 * SR))
    duck = 1 - .6 * np.clip(env / .05, 0, 1)
    y = voice + (music * .8 + fx * .7) * duck
    y = (np.clip(y / max(1, np.abs(y).max()), -1, 1) * 32000).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())


def main():
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    if sys.argv[1:2] == ["--stills"]:
        os.makedirs(sys.argv[2], exist_ok=True)
        for t in (2.0, 5.0, 7.5, 10.6, 13.3, 14.4, 16.2, 21.0):
            frame(c, t)
            surf.makeImageSnapshot().save(os.path.join(sys.argv[2], f"t{int(t * 10):03d}.png"), skia.kPNG)
        return
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "snickers_spec_ad.mp4")
    wav = os.path.splitext(out)[0] + ".wav"
    mix(wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-ar", str(SR), "-b:a", "192k", "-movflags", "+faststart",
                           "-shortest", out], stdin=subprocess.PIPE)
    for i in range(int(END * FPS)):
        frame(c, i / FPS)
        ff.stdin.write(surf.makeImageSnapshot().tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    os.remove(wav)


if __name__ == "__main__":
    main()
