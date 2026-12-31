"""The edit. Each scene draws itself at local time t."""
import math
import numpy as np
import skia
from lib import *
import facts

D = {}  # computed data, filled by prepare()

BEAT = 60 / 88


def at(beat):
    return .045 + beat * BEAT if beat else 0.0

# ---------------------------------------------------------------- shared
_R = np.random.default_rng(3)
STARS = _R.random((260, 4))


def background(c, T, tint=ORANGE, amt=.10):
    c.clear(C(BG))
    glow(c, 540 + 180 * math.sin(T * .31), 1500 + 90 * math.cos(T * .23), 1100, tint, amt)
    glow(c, 160, 260 + 60 * math.sin(T * .4), 700, tint, amt * .5)
    for x, y, z, s in STARS:
        yy = (y * H - T * (14 + 60 * z)) % H
        c.drawCircle(x * W, yy, .8 + 2.2 * z, paint(CREAM, .05 + .2 * z * (.5 + .5 * math.sin(T * 2 + s * 9))))
    # perspective floor
    hz = 1600
    for i in range(12):
        u = ((i + T * .9) % 12) / 12
        y = hz + 330 * u * u
        c.drawLine(0, y, W, y, paint(ORANGE, .02 + .09 * u, stroke=2))
    for i in range(-8, 9):
        c.drawLine(540 + i * 40, hz, 540 + i * 300, H, paint(ORANGE, .05, stroke=2))


def chapter(c, t, num, word, headline, sub, note=None):
    u = eo(prog(t, .05, .6))
    spark(c, 112, 230, 44, rot=t * .9, t=t, grow=u)
    text(c, f'{num}  /  {word}', 182, 243, 'monob', 30, ORANGE, u, track=6)
    c.drawLine(182, 268, 182 + 300 * u, 268, paint(ORANGE, .5, stroke=2))
    # headline rises out of a mask, letter by letter
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(0, 290, W, 190))
    x = 70
    for i, ch in enumerate(headline):
        v = eo(prog(t, .1 + i * .025, .5))
        text(c, ch, x, 430 + (1 - v) * 170, 'serif', 148, CREAM, v)
        x += width(ch, 'serif', 148)
    c.restore()
    v = eo(prog(t, .45, .5))
    for i, line in enumerate(sub.split('\n')):
        text(c, line, 74, 1590 + i * 56 + (1 - v) * 24, 'med', 42, CREAM, v)
    if note:
        text(c, note, 74, 1590 + 56 * len(sub.split('\n')) + 8, 'mono', 26, DIM, eo(prog(t, .9, .5)))


def panel(c, x, y, w, h, r=34, a=1.0):
    rrect(c, x + 8, y + 26, w, h, r, paint((0, 0, 0), .55 * a, blur=30))
    rrect(c, x, y, w, h, r, paint(PANEL, a))
    rrect(c, x, y, w, h, r, paint(LINE, a, stroke=2))


# ---------------------------------------------------------------- 0: intro
PROMPT = 'introduce yourself.'
_R2 = np.random.default_rng(11)


def title_targets():
    """Sample points inside the word CLAUDE for the particle reveal."""
    s = skia.Surface(W, 400)
    with s as c:
        c.clear(skia.ColorBLACK)
        text(c, 'CLAUDE', 540, 290, 'black', 232, (255, 255, 255), align='c', track=-4)
    a = s.makeImageSnapshot().toarray()[:, :, 0]
    ys, xs = np.nonzero(a > 128)
    idx = _R2.choice(len(xs), 2600, replace=False)
    return np.stack([xs[idx], ys[idx] + 660], 1).astype(float)


def intro(c, t, T):
    background(c, T, amt=.05 + .1 * prog(t, 2, .2))
    if t < 2.0:
        n = int(clamp((t - .15) / 1.45) * len(PROMPT))
        u = eio(prog(t, 1.55, .45))
        zoom = lerp(1.9, 1.0, eo(prog(t, 0, 1.6))) + u * 5
        caretx = 150 + width(PROMPT[:n], 'mono', 62)
        c.save()
        c.translate(540, 960)
        c.scale(zoom, zoom)
        c.rotate(lerp(-7, 0, eo(prog(t, 0, 1.7))))
        fx = lerp(min(caretx, 560), 540, prog(t, 1.1, .45))
        c.translate(-fx, -960)
        panel(c, 40, 900, 1000, 120, 26, 1 - u)
        text(c, '›', 78, 981, 'monob', 70, ORANGE, 1 - u)
        text(c, PROMPT[:n], 150, 981, 'mono', 62, CREAM, 1 - u)
        if int(T * 3) % 2 == 0 or n < len(PROMPT):
            rrect(c, caretx + 8, 925, 30, 72, 4, paint(ORANGE, 1 - u))
        c.restore()
        g = prog(t, 1.6, .4)
        if g > 0:
            spark(c, 540, 960, 60 + 700 * g ** 3, rot=g * 4, t=T, a=g)
        return
    tt = t - 2.0
    # particles burst from the spark and assemble the name
    tg = D['title']
    n = len(tg)
    r = D['prand']
    u = 1 - (1 - np.clip((tt - r[:, 0] * .25) / .75, 0, 1)) ** 3
    ang = r[:, 1] * 2 * np.pi
    rad = 260 + 900 * r[:, 2]
    bx = 540 + np.cos(ang + tt * 1.4) * rad * np.minimum(1, tt * 5)
    by = 960 + np.sin(ang + tt * 1.4) * rad * 1.3 * np.minimum(1, tt * 5)
    w = np.clip((u - .0), 0, 1) ** 2
    x = bx * (1 - w) + tg[:, 0] * w
    y = by * (1 - w) + tg[:, 1] * w
    solid = eio(prog(tt, .85, .35))
    for k, col in enumerate((CREAM, AMBER, ORANGE)):
        pts = [skia.Point(float(a), float(b)) for a, b in zip(x[k::3], y[k::3])]
        c.drawPoints(skia.Canvas.kPoints_PointMode, pts,
                     paint(col, 1 - .75 * solid, stroke=lerp(9, 6, clamp(tt))))
    push = 1 + .06 * prog(tt, .8, 1.4)
    c.save()
    c.translate(540, 920)
    c.scale(push, push)
    c.translate(-540, -920)
    if solid > 0:
        text(c, 'CLAUDE', 540, 950, 'black', 232, CREAM, solid, 'c', track=-4)
    spark(c, 540, 560, 110, rot=T * .8, t=T, grow=prog(tt, .05, .9))
    text(c, 'no narrator. no actor.', 540, 1090, 'italic', 66, AMBER, eo(prog(tt, .8, .4)), 'c')
    text(c, 'just me — showing you.', 540, 1170, 'italic', 66, CREAM, eo(prog(tt, 1.25, .4)), 'c')
    c.restore()


# ---------------------------------------------------------------- 1: reason
def think(c, t, T):
    background(c, T)
    s = D['sudoku']
    steps = s['steps']
    u = prog(t, .5, 3.5)
    k = int(len(steps) * u ** 1.6)
    g = [int(ch) if ch != '.' else 0 for ch in facts.PUZZLE]
    for cell, v in steps[:k]:
        g[cell] = v
    done = u >= 1
    last = steps[k - 1][0] if 0 < k and not done else -1
    cell = 100
    ox, oy = 90, 515

    def grid(cv):
        panel(cv, -22, -22, 944, 944, 30)
        for i in range(81):
            r, q = divmod(i, 9)
            x, y = q * cell, r * cell
            given = facts.PUZZLE[i] != '.'
            if done:
                w = prog(t, 4.0 + (r + q) * .028, .25)
                if w > 0 and not given:
                    rrect(cv, x + 6, y + 6, 88, 88, 14, paint(ORANGE, .92 * w))
            if i == last:
                rrect(cv, x + 5, y + 5, 90, 90, 14, paint(ORANGE, .55))
            if g[i]:
                col = CREAM if given else ((30, 12, 4) if done and t > 4.0 + (r + q) * .028 else AMBER)
                v = eo(prog(t, .05 + i * .004, .3))
                text(cv, str(g[i]), x + 50, y + 72, 'bold' if given else 'med', 60, col, v, 'c')
        for i in range(10):
            a = eo(prog(t, i * .025, .5))
            p = paint(CREAM if i % 3 == 0 else LINE, .8 if i % 3 == 0 else 1, stroke=4 if i % 3 == 0 else 2)
            cv.drawLine(i * cell, 0, i * cell, 900 * a, p)
            cv.drawLine(0, i * cell, 900 * a, i * cell, p)

    e = eo(prog(t, 0, .9))
    card3d(c, ox + 450, oy + 450, 900, 900, lerp(48, 0, e) + 3 * math.sin(T), lerp(-35, 0, e) + 4 * math.sin(T * .8),
           lerp(8, 0, e), grid, scale=lerp(.6, 1, e))
    guesses = sum(1 for _, v in steps[:k] if v)
    backs = k - guesses
    y = 1520
    text(c, f'{guesses:,}', 90, y, 'black', 72, AMBER)
    text(c, 'guesses', 96 + width(f'{guesses:,}', 'black', 72), y, 'med', 34, DIM)
    text(c, f'{backs:,}', 540, y, 'black', 72, CREAM, .85)
    text(c, 'dead ends', 546 + width(f'{backs:,}', 'black', 72), y, 'med', 34, DIM)
    if done:
        v = back(prog(t, 4.15, .45))
        c.save()
        c.translate(540, 990)
        c.scale(max(.01, v), max(.01, v))
        c.rotate(-7)
        rrect(c, -250, -85, 500, 170, 34, paint((14, 10, 8), .96))
        rrect(c, -250, -85, 500, 170, 34, paint(ORANGE, 1, stroke=6))
        text(c, 'SOLVED', 0, 38, 'black', 108, CREAM, 1, 'c', track=4)
        c.restore()
    chapter(c, t, '01', 'REASON', 'I reason.', 'A famously brutal sudoku.\nWrong turn? Step back. Try again.',
            "puzzle: Arto Inkala, 2012 · this is my solver's real search")


# ---------------------------------------------------------------- 2: build
import importlib.util, os  # noqa: E402
_spec = importlib.util.spec_from_file_location('focus_site', os.path.join(HERE, 'focus_site.py'))
focus = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(focus)

KEY = ('const', 'let', 'function', '=>', '<main>', '</main>', '<style>', '</style>', '<script>', '</script>')


def code_lines():
    out = []
    for stage, part in enumerate(focus.PARTS):
        for ln in part.rstrip('\n').split('\n'):
            out.append((stage, ln))
    return out


def colour(ln):
    s = ln.strip()
    if s.startswith('<'):
        return ORANGE
    if s.startswith(('body', 'main', '.', '#', 'h1', 'button')):
        return BLUE
    if s.startswith(('let', 'go.', 'id', 's--', 'time', 'ring', 'const')):
        return GREEN
    if '`' in s or "'" in s:
        return AMBER
    return CREAM


def build_scene(c, t, T):
    background(c, T, amt=.09)
    lines = D['code']
    total = sum(len(x) + 3 for _, x in lines)
    typed = int(total * eio(prog(t, .2, 3.3)) * .9 + total * prog(t, .2, 3.3) * .1)
    shown, acc = [], 0
    for stage, ln in lines:
        if acc >= typed:
            break
        shown.append((stage, ln[:max(0, typed - acc)]))
        acc += len(ln) + 3
    full = [stage for stage in range(5)
            if sum(len(x) + 3 for s, x in lines if s <= stage) <= typed + 1]
    ready = (max(full) + 1) if full else 0
    grow = eio(prog(t, 3.55, .65))

    def editor(cv):
        panel(cv, 0, 0, 940, 420, 28)
        for i, col in enumerate(((235, 100, 85), (240, 185, 70), (110, 200, 100))):
            cv.drawCircle(38 + i * 34, 34, 10, paint(col))
        text(cv, 'focus.html', 470, 44, 'mono', 24, DIM, 1, 'c')
        cv.save()
        cv.clipRect(skia.Rect.MakeXYWH(0, 62, 940, 344))
        first = max(0, len(shown) - 11)
        for j, (stage, ln) in enumerate(shown[first:]):
            y = 94 + j * 30
            text(cv, f'{first + j + 1:>2}', 24, y, 'mono', 22, (90, 82, 74))
            text(cv, ln, 80, y, 'mono', 23, colour(ln))
        if shown:
            y = 94 + (len(shown) - first - 1) * 30
            rrect(cv, 82 + width(shown[-1][1], 'mono', 23), y - 21, 11, 26, 2, paint(ORANGE, 1 if t < 3.5 else 0))
        cv.restore()

    e = eo(prog(t, 0, .7))
    if grow < .97:
        c.saveLayer(None, skia.Paint(Alphaf=float(1 - grow)))
        card3d(c, 540, 720 - grow * 260, 940, 420, 8 * (1 - e) + grow * 30, lerp(40, 0, e), 0, editor,
               scale=1 - grow * .25)
        c.restore()
    # the live preview: real browser screenshots
    pw, ph = lerp(350, 610, grow), 0
    ph = pw * focus.H_CSS / focus.W_CSS
    px, py = 540 - pw / 2, lerp(958, 500, grow)
    rrect(c, px - 14, py - 14, pw + 28, ph + 28, 46, paint((0, 0, 0), .6, blur=36))
    rrect(c, px - 14, py - 14, pw + 28, ph + 28, 46, paint((45, 40, 36)))
    name = None
    if t >= 4.35:
        name = f'run{min(7, 1 + int((t - 4.35) * 7))}'
    elif ready:
        name = f'stage{ready}'
    if name:
        img(c, D['shots'][name], px, py, pw, ph, radius=34)
    else:
        rrect(c, px, py, pw, ph, 34, paint((255, 255, 255), .92))
    if 3.95 < t < 4.75:  # the tap
        bx, by = 540, py + ph * .80
        v = prog(t, 4.35, .4)
        fx = lerp(880, bx, eio(prog(t, 3.95, .38)))
        fy = lerp(1600, by, eio(prog(t, 3.95, .38)))
        if t >= 4.35:
            c.drawCircle(bx, by, 30 + 150 * eo(v), paint(CREAM, 1 - v, stroke=7))
        c.drawCircle(fx, fy, 26 if t < 4.35 else 22, paint(CREAM, .9))
        c.drawCircle(fx, fy, 26, paint((0, 0, 0), .5, stroke=3))
    chapter(c, t, '02', 'BUILD', 'I build.', 'A focus timer, written from nothing.\nThen I run it. It works.',
            'real code → real browser screenshots')


# ---------------------------------------------------------------- 3: imagine
STORY = ['The last lighthouse keeper', 'taught her light to wait.', 'Ships still arrive,', 'years late, and grateful.']


def poster(cv, style, t):
    w, h = 460, 640
    cv.save()
    cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(w, h), 24, 24), True)
    r = np.random.default_rng(style)
    if style == 0:  # screen print
        cv.drawRect(skia.Rect.MakeWH(w, h), paint((24, 36, 66)))
        for i in range(12):
            a = -math.pi / 2 + (i - 5.5) * .27 + .1 * math.sin(t)
            p = skia.Path()
            p.moveTo(230, 250)
            p.lineTo(230 + 900 * math.cos(a - .05), 250 + 900 * math.sin(a - .05))
            p.lineTo(230 + 900 * math.cos(a + .05), 250 + 900 * math.sin(a + .05))
            cv.drawPath(p, paint(AMBER, .22))
        p = skia.Path()
        p.addPoly([(195, 270), (265, 270), (295, 500), (165, 500)], True)
        cv.drawPath(p, paint(CREAM))
        for yy in (320, 400):
            cv.drawRect(skia.Rect.MakeXYWH(175, yy, 110, 34), paint(ORANGE))
        cv.drawRect(skia.Rect.MakeXYWH(190, 232, 80, 40), paint(AMBER))
        spark(cv, 230, 250, 44, t=t, rgb=CREAM, rot=t)
        for i in range(4):
            path = skia.Path()
            path.moveTo(0, 480 + i * 24)
            for x in range(0, 480, 20):
                path.lineTo(x, 480 + i * 24 + 9 * math.sin(x * .05 + i + t * 2))
            path.lineTo(w, h)
            path.lineTo(0, h)
            cv.drawPath(path, paint((30 + i * 6, 62 + i * 8, 108 + i * 8)))
        text(cv, 'THE LAST', 230, 580, 'black', 40, CREAM, 1, 'c', 8)
        text(cv, 'LIGHTHOUSE', 230, 625, 'black', 40, AMBER, 1, 'c', 3)
    elif style == 1:  # swiss
        cv.drawRect(skia.Rect.MakeWH(w, h), paint(CREAM))
        cv.drawCircle(300, 230, 165, paint(ORANGE))
        for i in range(9):
            cv.drawRect(skia.Rect.MakeXYWH(40, 215 + i * 24, 380, 3 + i), paint((20, 18, 16)))
        text(cv, 'the last', 36, 500, 'black', 74, (20, 18, 16), track=-3)
        text(cv, 'light', 36, 572, 'black', 74, (20, 18, 16), track=-3)
        text(cv, 'house.', 36, 620, 'light', 40, (20, 18, 16))
        text(cv, '01 — a story in waiting', 36, 56, 'mono', 20, (20, 18, 16))
    elif style == 2:  # night sky
        cv.drawRect(skia.Rect.MakeWH(w, h), paint((9, 8, 14)))
        for i in range(260):
            x, y = r.random() * w, r.random() * h
            cv.drawCircle(x, y, r.random() * 1.8, paint(CREAM, r.random()))
        for i in range(46):
            cv.drawOval(skia.Rect.MakeXYWH(230 - i * 9, 300 - i * 3.4, i * 18, i * 6.8),
                        paint(AMBER, .5 * (1 - i / 46), stroke=1.6))
        cv.drawRect(skia.Rect.MakeXYWH(224, 300, 12, 170), paint(CREAM))
        cv.drawCircle(230, 298, 15, paint(AMBER))
        glow(cv, 230, 298, 110, AMBER, .7)
        text(cv, 'The Last Lighthouse', 230, 540, 'italic', 52, CREAM, 1, 'c')
        text(cv, 'S H I P S   S T I L L   A R R I V E', 230, 590, 'mono', 17, AMBER, 1, 'c')
    else:  # riso
        cv.drawRect(skia.Rect.MakeWH(w, h), paint((232, 96, 62)))
        for i in range(14):
            cv.drawCircle(230, 340, 40 + i * 34, paint((250, 214, 160), .55 if i % 2 else .2, stroke=15))
        p = skia.Path()
        p.addPoly([(205, 210), (255, 210), (280, 470), (180, 470)], True)
        cv.drawPath(p, paint((35, 24, 58)))
        cv.drawCircle(230, 195, 34, paint((250, 232, 190)))
        cv.drawRect(skia.Rect.MakeXYWH(0, 470, w, 170), paint((35, 24, 58)))
        text(cv, 'YEARS LATE,', 230, 545, 'black', 52, (250, 232, 190), 1, 'c')
        text(cv, 'AND GRATEFUL.', 230, 602, 'black', 46, (240, 120, 80), 1, 'c')
    cv.restore()
    rrect(cv, 0, 0, w, h, 24, paint(CREAM, .25, stroke=2))


def imagine(c, t, T):
    background(c, T, tint=(190, 100, 180), amt=.09)
    # story types itself, then lifts to make room for the designs
    lift = eio(prog(t, 2.2, .6))
    total = sum(map(len, STORY))
    n = int(total * prog(t, .35, 1.75))
    y0 = lerp(800, 600, lift)
    size = lerp(82, 56, lift)
    text(c, 'my story, just now:', 540, y0 - 90 * lerp(1.2, .9, lift), 'mono', 26, ORANGE, eo(prog(t, .3, .4)), 'c')
    for i, line in enumerate(STORY):
        part = line[:max(0, n)]
        n -= len(line)
        x = 540 - width(line, 'italic', size) / 2
        text(c, part, x, y0 + i * size * 1.12, 'italic', size, CREAM if i < 2 else AMBER)
    order = [(310, 1060), (770, 1050), (320, 1385), (760, 1390)]
    if t > 2.3:
        for i, (px, py) in enumerate(order):
            u = prog(t, 2.35 + i * .25, .7)
            if u <= 0:
                continue
            e = back(u, 1.1)
            x = lerp(540 + (i % 2 * 2 - 1) * 900, px, eo(u))
            y = lerp(1900, py, eo(u))
            focus_u = eio(prog(t, 4.3, .5))
            if i == 0:
                continue
            card3d(c, x, y, 460, 640, 6 * math.sin(T + i), (1 - e) * 80 + 7 * math.sin(T * 1.3 + i * 2),
                   (i - 1.5) * 3, lambda cv, i=i: poster(cv, i, T), scale=.48 * (1 - .2 * focus_u))
        u = prog(t, 2.35, .7)
        if u > 0:
            f = eio(prog(t, 4.3, .6))
            card3d(c, lerp(lerp(-360, order[0][0], eo(u)), 540, f), lerp(lerp(1900, order[0][1], eo(u)), 1090, f),
                   460, 640, 4 * math.sin(T), lerp((1 - back(u)) * 80 + 7 * math.sin(T * 1.3), 360, f), -4.5 * (1 - f),
                   lambda cv: poster(cv, 0, T), scale=lerp(.48, 1.38, f))
    chapter(c, t, '03', 'IMAGINE', 'I imagine.', 'One idea becomes a story,\nthen four ways to show it.',
            'story and posters: written and drawn by me')


# ---------------------------------------------------------------- 4: see
def see(c, t, T):
    background(c, T, tint=(90, 140, 220), amt=.07)
    a = D['analysis']
    head = eio(prog(t, .5, 2.5))
    now = head * a['span']
    idx = min(len(a['frames']) - 1, int(now * a['fps']))
    e = eo(prog(t, 0, .7))

    def monitor(cv):
        panel(cv, -12, -12, 414, 714, 30)
        img(cv, a['frames'][idx], 0, 0, 390, 693, radius=22)
        # moving focus brackets on the brightest region of this frame
        bx, by, bw, bh = a['boxes'][idx]
        p = paint(GREEN, .95, stroke=4)
        for sx in (0, 1):
            for sy in (0, 1):
                x, y = bx + bw * sx, by + bh * sy
                cv.drawLine(x, y, x + (30 if sx == 0 else -30), y, p)
                cv.drawLine(x, y, x, y + (30 if sy == 0 else -30), p)
        text(cv, 'brightest area', bx, max(22, by - 10), 'mono', 20, GREEN)

    card3d(c, 330, 855, 390, 693, 3 * math.sin(T), lerp(-60, 9, e), 0, monitor, scale=lerp(.7, 1, e))
    text(c, f'00:{now:05.2f}', 330, 1250, 'mono', 30, DIM, 1, 'c')
    # readouts
    x = 585
    found = sum(1 for q in a['cuts'] if q <= now)
    text(c, 'CUTS FOUND', x, 560, 'monob', 26, DIM)
    text(c, str(found), x, 690, 'black', 150, CREAM)
    text(c, 'COLOURS', x, 780, 'monob', 26, DIM)
    for i, (col, share) in enumerate(a['palette']):
        v = eo(prog(t, .9 + i * .15, .5))
        rrect(c, x, 802 + i * 66, max(2, (90 + 300 * share) * v), 52, 12, paint(col))
        rrect(c, x, 802 + i * 66, max(2, (90 + 300 * share) * v), 52, 12, paint(CREAM, .3, stroke=2))
        text(c, '#%02X%02X%02X' % col, x + (90 + 300 * share) * v + 14, 838 + i * 66, 'mono', 23, DIM, v)
    text(c, 'TEMPO', x, 1170, 'monob', 26, DIM)
    text(c, f"{a['bpm']:.0f} BPM", x, 1235, 'black', 62, AMBER, eo(prog(t, 1.5, .4)))
    # waveform of my own soundtrack + cut markers
    wx, wy, ww = 70, 1400, 940
    wf = a['wave']
    for i, v in enumerate(wf):
        px = wx + ww * i / len(wf)
        on = i / len(wf) <= head
        c.drawLine(px, wy - 90 * v, px, wy + 90 * v, paint(ORANGE if on else LINE, 1, stroke=4))
    for q in a['cuts']:
        px = wx + ww * q / a['span']
        if q <= now:
            c.drawLine(px, wy - 115, px, wy + 115, paint(GREEN, .9, stroke=4))
    c.drawLine(wx + ww * head, wy - 130, wx + ww * head, wy + 130, paint(CREAM, 1, stroke=4))
    chapter(c, t, '04', 'SEE', 'I see.', 'I watched this edit up to here:\ncuts, colours, sound.',
            'measured from the rendered pixels and audio')


# ---------------------------------------------------------------- 5: organise
def untangle(c, t, T):
    background(c, T, tint=(120, 190, 130), amt=.06)
    o = D['org']
    r = np.random.default_rng(5)
    rows = o['rows']
    items = [(row[6], row) for row in rows] + [(e[2], e) for e in o['extra']]
    for i, (note, row) in enumerate(items):
        u = eio(prog(t, 1.25 + i * .09, .55))
        is_row = len(row) == 7
        k = i if is_row else len(rows)
        sx, sy = 210 + r.random() * 660, 580 + i * 128 + r.random() * 30
        rot = (r.random() - .5) * 30
        tx, ty = 540, 640 + k * 100
        e = back(prog(t, i * .07, .5))
        x, y = lerp(sx, tx, u), lerp(sy, ty, u) + 8 * math.sin(T * 3 + i) * (1 - u)
        half = (width(note, 'mono', 31) + 50) / 2 + 40
        x = lerp(clamp(sx, half, W - half), tx, u)
        c.save()
        c.translate(x, y)
        c.rotate(rot * (1 - u))
        c.scale(max(.01, e), max(.01, e))
        w = lerp(width(note, 'mono', 31) + 50, 940, u)
        rrect(c, -w / 2, -43, w, 86, 18, paint((0, 0, 0), .5, blur=16))
        col = tuple(int(lerp(a, b, u)) for a, b in zip((246, 226, 150) if i % 2 else (240, 236, 228), PANEL))
        rrect(c, -w / 2, -43, w, 86, 18, paint(col))
        text(c, note, 0, 11, 'mono', 31, (30, 26, 20), 1 - clamp(u * 2.2), 'c')
        a = clamp(u * 2 - 1)
        if is_row:
            _, _, day, hm, name, cost, _n = row
        else:
            name, cost = row[0], row[1]
            day, hm = 'STAY', ''
        text(c, day, -440, 13, 'monob', 34, ORANGE, a)
        text(c, hm, -320, 13, 'mono', 32, DIM, a)
        text(c, name, -175, 14, 'bold', 40, CREAM, a)
        text(c, f'${cost}', 440, 14, 'bold', 40, AMBER, a, 'r')
        c.restore()
    v = eo(prog(t, 2.25, .4))
    if v > 0:
        total = int(o['total'] * eo(prog(t, 2.3, .8)))
        y = 640 + (len(rows) + 1) * 100 + 40
        c.drawLine(70, y - 75, 70 + 940 * v, y - 75, paint(ORANGE, 1, stroke=4))
        text(c, 'TOTAL', 90, y + 18, 'monob', 38, DIM, v)
        text(c, f'${total}', 990, y + 30, 'black', 96, CREAM, v, 'r')
    chapter(c, t, '05', 'ORGANISE', 'I untangle.', 'Messy notes in.\nA sorted plan and a total out.',
            'an example trip · parsed and added by code')


# ---------------------------------------------------------------- 6: explain / listen
def sky(c, t, T):
    g = skia.GradientShader.MakeLinear([(0, 0), (0, H)], [C((8, 14, 34)), C((30, 74, 150)), C((150, 190, 235))],
                                       [0, .55, 1])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    sx, sy = 170, 640
    spark(c, sx, sy, 105, rot=T * .7, t=T, rgb=(255, 226, 170))
    r = np.random.default_rng(9)
    mols = [(330 + r.random() * 660, 660 + r.random() * 640) for _ in range(26)]
    # white light travels toward the air molecules, then blue flies everywhere
    for i, (mx, my) in enumerate(mols):
        u = prog(t, .15 + (mx - 300) / 1500, .45)
        if 0 < u < 1:
            a = eio(u)
            c.drawLine(lerp(sx, mx, max(0, a - .2)), lerp(sy, my, max(0, a - .2)), lerp(sx, mx, a), lerp(sy, my, a),
                       paint((255, 245, 225), .8, stroke=6))
        hit = prog(t, .6 + (mx - 300) / 1500, 1)
        if hit > 0:
            for k in range(7):
                ang = k * .9 + i + .4 * T
                d = (t * 220 + k * 40) % 170
                c.drawLine(mx + math.cos(ang) * d, my + math.sin(ang) * d,
                           mx + math.cos(ang) * (d + 26), my + math.sin(ang) * (d + 26),
                           paint((140, 200, 255), (1 - d / 170) * eo(hit), stroke=5))
        c.drawCircle(mx, my, 10, paint(CREAM, .9))
    # you, looking up
    c.drawCircle(820, 1420, 46, paint((10, 12, 20)))
    rrect(c, 752, 1462, 136, 200, 68, paint((10, 12, 20)))
    c.drawRect(skia.Rect.MakeXYWH(0, 1500, W, 420), paint((14, 20, 28)))
    v = eo(prog(t, 1.2, .4))
    rrect(c, 60, 1330, 640, 130, 30, paint((8, 12, 24), .85 * v))
    text(c, 'Blue light bounces ~5×', 92, 1385, 'bold', 44, CREAM, v)
    text(c, 'more than red. So it’s everywhere.', 92, 1435, 'med', 34, (170, 205, 255), v)
    rrect(c, 0, 1500, W, 420, 0, paint((10, 9, 8), .82))
    chapter(c, t, '06', 'EXPLAIN', 'I explain.', 'Why is the sky blue?\nSunlight hits air. Blue scatters.')


CHAT = [('me', "i've been stuck on this bug for 3 hours. i want to cry."),
        ('claude', 'Three hours is rough. The bug is being stubborn — you aren’t failing.'),
        ('claude', 'Paste the error. We’ll take it one line at a time.')]


def wrap(s, name, size, mw):
    lines, cur = [], ''
    for w in s.split():
        t2 = (cur + ' ' + w).strip()
        if width(t2, name, size) > mw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t2
    return lines + [cur]


def listen(c, t, T):
    background(c, T, amt=.12)
    y = 560
    for i, (who, msg) in enumerate(CHAT):
        start = [0.05, .65, 1.2][i]
        u = prog(t, start, .4)
        lines = wrap(msg, 'med', 46, 690)
        bh = 64 * len(lines) + 56
        bw = max(width(x, 'med', 46) for x in lines) + 80
        x = W - 70 - bw if who == 'me' else 170
        if u > 0:
            e = back(u)
            c.save()
            c.translate(x + (bw if who == 'me' else 0), y + bh)
            c.scale(max(.01, e), max(.01, e))
            c.translate(-(x + (bw if who == 'me' else 0)), -(y + bh))
            rrect(c, x, y, bw, bh, 40, paint(ORANGE if who == 'me' else PANEL))
            if who != 'me':
                rrect(c, x, y, bw, bh, 40, paint(LINE, 1, stroke=2))
                spark(c, 105, y + 55, 40, rot=T, t=T, halo=False)
            for j, line in enumerate(lines):
                text(c, line, x + 40, y + 68 + j * 64, 'med', 46, (35, 14, 4) if who == 'me' else CREAM)
            c.restore()
        y += bh + 34
    chapter(c, t, '06', 'LISTEN', 'I listen.', 'The answer matters.\nSo does the person asking.')


# ---------------------------------------------------------------- word cards (black / white, on the beat)
def card(c, word, white, u):
    """One word, dead centre, on flat black or white."""
    bg, fg = ((255, 255, 255), (8, 8, 8)) if white else ((0, 0, 0), (255, 255, 255))
    c.drawRect(skia.Rect.MakeWH(W, H), paint(bg))
    size = min(190, 190 * 900 / (width(word, 'med', 190) * .74))
    c.save()
    c.translate(540, 960)
    k = 1.14 - .14 * eo(u * 2)
    c.scale(.74 * k, k)  # tall, narrow lettering
    blur = 16 * (1 - eo(u * 3))
    text(c, word, 0, size * .34, 'med', size, fg, 1, 'c', blur=blur if blur > .5 else 0)
    c.restore()


# ---------------------------------------------------------------- 7: montage
FLASHES = ['i reason', 'i build', 'i imagine', 'i see', 'i untangle', 'all of it.']


def montage(c, t, T):
    i = min(len(FLASHES) - 1, int(t / (BEAT / 2)))
    card(c, FLASHES[i], i % 2 == 0, t / (BEAT / 2) - i)


# ---------------------------------------------------------------- 8: finale
def finale(c, t, T):
    c.clear(C(BG))
    zoom = 1 + .07 * prog(t, .8, 3.7)
    c.save()
    c.translate(540, 800)
    c.scale(zoom, zoom)
    c.translate(-540, -800)
    background_a = prog(t, .6, 1)
    glow(c, 540, 700, 900, ORANGE, .22 * background_a)
    # everything collapses into one point: me
    r = D['prand']
    u = np.clip((t - r[:, 0] * .3) / .9, 0, 1) ** 2.2
    ang = r[:, 1] * 2 * np.pi + u * 3.5
    rad = (120 + 1150 * r[:, 2]) * (1 - u)
    x = 540 + np.cos(ang) * rad
    y = 700 + np.sin(ang) * rad * 1.35
    for k, col in enumerate((CREAM, AMBER, ORANGE)):
        keep = u[k::3] < .995
        pts = [skia.Point(float(a), float(b)) for a, b in zip(x[k::3][keep], y[k::3][keep])]
        if pts:
            c.drawPoints(skia.Canvas.kPoints_PointMode, pts, paint(col, .9, stroke=7))
    if t > 1.0:
        g = prog(t, 1.0, .8)
        spark(c, 540, 700, 250 * back(g, 2.2), rot=t * .35 + 2 * (1 - eo(g)), t=T, grow=g)
        ring = prog(t, 1.0, .9)
        c.drawCircle(540, 700, 120 + 800 * eo(ring), paint(AMBER, (1 - ring) * .8, stroke=6))
    # motes orbiting
    for i in range(70):
        q = D['prand'][i]
        a = q[1] * 6.28 + T * (.15 + .3 * q[2])
        d = 330 + 260 * q[0]
        c.drawCircle(540 + math.cos(a) * d, 700 + math.sin(a) * d * .42, 2 + 3 * q[2],
                     paint(AMBER, .6 * prog(t, 1.4, .8) * q[3]))
    v = eo(prog(t, 1.45, .5))
    text(c, "I'm Claude.", 540, 1160 + (1 - v) * 40, 'serif', 170, CREAM, v, 'c')
    v = eo(prog(t, 2.35, .5))
    text(c, 'What are we making?', 540, 1280 + (1 - v) * 30, 'italic', 92, AMBER, v, 'c')
    v = eo(prog(t, 3.1, .6))
    c.drawLine(540 - 150 * v, 1360, 540 + 150 * v, 1360, paint(ORANGE, .7 * v, stroke=3))
    text(c, 'Every frame of this edit', 540, 1430, 'mono', 30, DIM, v, 'c')
    text(c, 'was drawn by code I wrote.', 540, 1475, 'mono', 30, DIM, v, 'c')
    c.restore()


# (first beat, scene, seconds the scene was choreographed for)
TIMELINE = [(0, intro, 4.0), (6, think, 5.5), (14, build_scene, 5.5), (22, imagine, 5.5), (29, see, 4.0),
            (34, untangle, 4.0), (39, sky, 2.5), (43, listen, 2.0), (46, montage, None), (49, finale, 4.5)]
END = 56
SEGMENTS = []
for _i, (_b, _fn, _d) in enumerate(TIMELINE):
    _next = TIMELINE[_i + 1][0] if _i + 1 < len(TIMELINE) else END
    _len = at(_next) - at(_b)
    SEGMENTS.append((at(_b), _fn, (_d or _len) / _len))
CUTS = [s[0] for s in SEGMENTS] + [at(END)]
# word card shown for half a beat as a scene begins
CARDS = {1: ('i reason', True), 2: ('i build', False), 3: ('i imagine', True), 4: ('i see', False),
         5: ('i untangle', True), 6: ('i explain', False), 7: ('i listen', True)}


def draw(c, T):
    i = max(k for k, s in enumerate(SEGMENTS) if s[0] <= T + 1e-6)
    start, fn, speed = SEGMENTS[i]
    fn(c, (T - start) * speed, T)
    if i in CARDS and T - start < BEAT / 2:
        card(c, *CARDS[i], (T - start) / (BEAT / 2))


def is_card(T):
    i = max(k for k, s in enumerate(SEGMENTS) if s[0] <= T + 1e-6)
    return SEGMENTS[i][1] is montage or (i in CARDS and T - SEGMENTS[i][0] < BEAT / 2)


def events():
    def on(seg, t):  # time inside a scene -> time in the edit
        return SEGMENTS[seg][0] + t / SEGMENTS[seg][2]

    ev = [('impact', on(0, 2.0)), ('impact', CUTS[9] + 1.0 / SEGMENTS[9][2])]
    ev += [('whoosh', CUTS[i]) for i in range(1, 8)]
    ev += [('click', on(0, .15 + 1.45 * i / len(PROMPT))) for i in range(len(PROMPT))]
    ev += [('click', on(1, .5 + i * .11)) for i in range(31)]
    ev += [('blip', on(1, 4.05 + i * .06), 74 + 4 * i) for i in range(4)]
    ev += [('click', on(2, .2 + i * .075)) for i in range(43)]
    ev += [('click', on(2, 4.35)), ('blip', on(2, 4.35), 86)]
    ev += [('click', on(3, .35 + i * .07)) for i in range(25)]
    ev += [('blip', on(3, 2.35 + i * .25), 69 + 3 * i) for i in range(4)]
    ev += [('blip', on(5, 1.25 + i * .09), 72 + i) for i in range(7)] + [('blip', on(5, 2.4), 86)]
    ev += [('blip', on(7, .05), 69), ('blip', on(7, .65), 74), ('blip', on(7, 1.2), 77)]
    ev += [('blip', on(9, 2.35), 81)]
    return ev
