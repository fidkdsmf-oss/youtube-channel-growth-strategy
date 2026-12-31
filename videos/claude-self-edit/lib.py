"""Drawing helpers. All coordinates are in a 1080x1920 design space."""
import math, os
import numpy as np
import skia

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))

BG = (11, 10, 9)
ORANGE = (233, 120, 72)
AMBER = (255, 178, 110)
CREAM = (244, 239, 230)
DIM = (140, 132, 122)
PANEL = (24, 22, 20)
LINE = (58, 52, 47)
GREEN = (150, 205, 140)
BLUE = (110, 170, 255)


def C(rgb, a=1.0):
    return skia.ColorSetARGB(int(max(0, min(1, a)) * 255), *[int(v) for v in rgb])


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, u):
    return a + (b - a) * u


def prog(t, t0, d):
    return clamp((t - t0) / d) if d > 0 else float(t >= t0)


def eo(u):  # ease out (quint)
    return 1 - (1 - clamp(u)) ** 4


def eio(u):
    u = clamp(u)
    return 4 * u * u * u if u < .5 else 1 - (-2 * u + 2) ** 3 / 2


def back(u, k=1.7):
    u = clamp(u) - 1
    return 1 + (k + 1) * u ** 3 + k * u ** 2


_TF = {}


def _tf(name):
    if name not in _TF:
        files = {
            'black': '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',
            'bold': '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',
            'med': '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf',
            'light': '/usr/share/fonts/opentype/inter/InterDisplay-Light.otf',
            'serif': os.path.join(HERE, 'fonts/serif-normal.ttf'),
            'italic': os.path.join(HERE, 'fonts/serif-italic.ttf'),
        }
        if name in ('mono', 'monob'):
            style = skia.FontStyle.Bold() if name == 'monob' else skia.FontStyle.Normal()
            _TF[name] = skia.Typeface('JetBrains Mono', style)
        else:
            tf = skia.Typeface.MakeFromFile(files[name])
            assert tf is not None, files[name]
            _TF[name] = tf
    return _TF[name]


_FONTS = {}


def font(name, size):
    k = (name, round(size, 1))
    if k not in _FONTS:
        f = skia.Font(_tf(name), size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setHinting(skia.FontHinting.kNone)
        _FONTS[k] = f
    return _FONTS[k]


def paint(rgb=CREAM, a=1.0, stroke=0, blur=0, cap=True, blend=None):
    p = skia.Paint(AntiAlias=True, Color=C(rgb, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend:
        p.setBlendMode(blend)
    return p


def width(s, name, size, track=0):
    return font(name, size).measureText(s) + track * max(0, len(s) - 1)


def text(c, s, x, y, name='bold', size=48, rgb=CREAM, a=1.0, align='l', track=0, blur=0, shader=None):
    if a <= 0 or not s:
        return 0
    f = font(name, size)
    w = width(s, name, size, track)
    if align == 'c':
        x -= w / 2
    elif align == 'r':
        x -= w
    p = paint(rgb, a, blur=blur)
    if shader:
        p.setShader(shader)
    if track:
        for ch in s:
            c.drawString(ch, x, y, f, p)
            x += f.measureText(ch) + track
    else:
        c.drawString(s, x, y, f, p)
    return w


def rrect(c, x, y, w, h, r, p):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), p)


def glow(c, x, y, r, rgb=ORANGE, a=0.5):
    if a <= 0 or r <= 0:
        return
    sh = skia.GradientShader.MakeRadial((x, y), r, [C(rgb, a), C(rgb, a * .35), C(rgb, 0)], [0, .4, 1])
    c.drawCircle(x, y, r, skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kPlus))


RAYS = [1.0, .72, .93, .66, .98, .76, .9, .68, .96, .74, .88]


def spark(c, x, y, r, rot=0.0, rgb=ORANGE, a=1.0, t=0.0, grow=1.0, halo=True):
    """The narrator: a living burst of rays."""
    if r <= 0 or a <= 0:
        return
    if halo:
        glow(c, x, y, r * 2.6, rgb, .34 * a)
    p = paint(rgb, a, stroke=max(1, r * .15))
    for i, ln in enumerate(RAYS):
        ang = rot + i * 2 * math.pi / len(RAYS) + .06 * math.sin(i * 7.1)
        g = clamp(grow * 1.6 - i * .055)
        L = r * ln * (1 + .07 * math.sin(t * 5 + i * 1.9)) * eo(g)
        if L > 1:
            c.drawLine(x + math.cos(ang) * r * .08, y + math.sin(ang) * r * .08,
                       x + math.cos(ang) * L, y + math.sin(ang) * L, p)


def card3d(c, cx, cy, w, h, rx, ry, rz, draw, scale=1.0, focal=1800):
    """Run draw(canvas) on a w*h card rotated in 3D around its centre."""
    ax, ay, az = math.radians(rx), math.radians(ry), math.radians(rz)

    def proj(px, py):
        px, py = px * scale, py * scale
        px, py = px * math.cos(az) - py * math.sin(az), px * math.sin(az) + py * math.cos(az)
        x, z = px * math.cos(ay), px * math.sin(ay)
        y, z = py * math.cos(ax) - z * math.sin(ax), py * math.sin(ax) + z * math.cos(ax)
        k = focal / (focal + z)
        return skia.Point(cx + x * k, cy + y * k)

    src = [skia.Point(0, 0), skia.Point(w, 0), skia.Point(w, h), skia.Point(0, h)]
    dst = [proj(-w / 2, -h / 2), proj(w / 2, -h / 2), proj(w / 2, h / 2), proj(-w / 2, h / 2)]
    m = skia.Matrix()
    if not m.setPolyToPoly(src, dst):
        return
    c.save()
    c.concat(m)
    draw(c)
    c.restore()


def img(c, image, x, y, w, h, a=1.0, src=None, radius=0):
    c.save()
    dst = skia.Rect.MakeXYWH(x, y, w, h)
    if radius:
        c.clipRRect(skia.RRect.MakeRectXY(dst, radius, radius), True)
    s = src or skia.Rect.MakeWH(image.width(), image.height())
    c.drawImageRect(image, s, dst, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear),
                    skia.Paint(Alphaf=clamp(a)))
    c.restore()
