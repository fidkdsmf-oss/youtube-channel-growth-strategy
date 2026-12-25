"""Shared drawing library for the channel's motion-graphics videos (skia-python).
All artwork is generated procedurally: original, no third-party footage or images."""
import math, json, random, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import skia

W, H, FPS = int(os.environ.get("GFX_W", 1920)), int(os.environ.get("GFX_H", 1080)), 30

# ---------- brand palette ----------
PAPER = (242, 234, 218)
PAPER2 = (232, 222, 202)
INK = (30, 38, 58)
INK2 = (70, 80, 102)
RED = (193, 32, 43)
YEL = (245, 194, 27)
WHITE = (255, 255, 255)
BLACK = (22, 22, 24)
ROAD = (205, 196, 178)
ROAD_LINE = (250, 246, 236)
NIGHT = (13, 19, 33)
PINK = (226, 170, 166)
GRN = (46, 107, 79)
BLUE = (52, 92, 160)
BROWN = (132, 92, 60)
GREY = (150, 155, 165)

FONT_DIR = "/usr/share/fonts/opentype/inter/"
_tf = {}
def tf(name):
    if name not in _tf:
        if name == "sign":
            _tf[name] = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
        else:
            _tf[name] = skia.Typeface.MakeFromFile(FONT_DIR + name + ".otf")
    return _tf[name]

# ---------- math / easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else (1.0 if t >= b else 0.0)
def eo(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def eback(t, s=1.70158):
    t = clamp(t); return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2
def mixc(c1, c2, t): return tuple(int(lerp(a, b, clamp(t))) for a, b in zip(c1, c2))

def col(c, a=1.0):
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(255 * clamp(a)))

def paint(c, a=1.0, stroke=None, cap=None, join=True):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if join: p.setStrokeJoin(skia.Paint.kRound_Join)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap is None else cap)
    return p

# ---------- shapes ----------
def poly_path(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p

def reg_pts(n, cx, cy, r, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]

def octagon_pts(cx, cy, r):  # flat top, like a real stop sign
    return reg_pts(8, cx, cy, r, math.pi / 8)

def shape_path(kind, cx, cy, s):
    """s = half-size."""
    if kind == "octagon": return poly_path(octagon_pts(cx, cy, s / math.cos(math.pi / 8)))
    if kind == "circle":
        p = skia.Path(); p.addCircle(cx, cy, s); return p
    if kind == "diamond": return poly_path([(cx, cy - s * 1.25), (cx + s * 1.25, cy), (cx, cy + s * 1.25), (cx - s * 1.25, cy)])
    if kind == "square": return poly_path([(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)])
    if kind == "rect": return poly_path([(cx - s * .78, cy - s), (cx + s * .78, cy - s), (cx + s * .78, cy + s), (cx - s * .78, cy + s)])
    if kind == "hrect": return poly_path([(cx - s * 1.3, cy - s * .7), (cx + s * 1.3, cy - s * .7), (cx + s * 1.3, cy + s * .7), (cx - s * 1.3, cy + s * .7)])
    if kind == "triangle_down": return poly_path([(cx - s * 1.15, cy - s * .75), (cx + s * 1.15, cy - s * .75), (cx, cy + s * 1.2)])
    if kind == "pentagon": return poly_path([(cx, cy - s * 1.1), (cx + s, cy - s * .25), (cx + s, cy + s), (cx - s, cy + s), (cx - s, cy - s * .25)])
    if kind == "keystone": return poly_path([(cx - s * 1.1, cy - s * .95), (cx + s * 1.1, cy - s * .95), (cx + s * .72, cy + s * 1.0), (cx - s * .72, cy + s * 1.0)])
    raise ValueError(kind)

def shadow(c, path, dx=10, dy=14, sigma=14, a=0.22):
    p = paint(INK, a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sigma))
    c.save(); c.translate(dx, dy); c.drawPath(path, p); c.restore()

def text(c, s, x, y, size, color=INK, font="Inter-Bold", align="center", a=1.0, spacing=0.0):
    f = skia.Font(tf(font), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    w = f.measureText(s) + spacing * max(0, len(s) - 1)
    if align == "center": x0 = x - w / 2
    elif align == "right": x0 = x - w
    else: x0 = x
    p = paint(color, a)
    if spacing:
        xx = x0
        for ch in s:
            c.drawString(ch, xx, y, f, p); xx += f.measureText(ch) + spacing
    else:
        c.drawString(s, x0, y, f, p)
    return w

def text_w(s, size, font="Inter-Bold"):
    return skia.Font(tf(font), size).measureText(s)

def sign(c, kind, cx, cy, s, fill=RED, legend="STOP", lcolor=WHITE, border=WHITE, a=1.0,
         rot=0.0, sx=1.0, sy=1.0, lsize=None, shadow_on=True, legend2=None, outline=None):
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sx, sy)
    if a < 1: c.saveLayerAlpha(None, int(255 * clamp(a)))
    outer = shape_path(kind, 0, 0, s)
    if shadow_on: shadow(c, outer, s * .05, s * .07, s * .07, .25)
    c.drawPath(outer, paint(fill))
    if border is not None:
        inner = shape_path(kind, 0, 0, s * 0.9)
        c.drawPath(inner, paint(border, 1, stroke=s * 0.045))
    if outline is not None:
        c.drawPath(outer, paint(outline, 1, stroke=s * 0.02))
    if legend:
        ls = lsize or s * (0.62 if len(legend) <= 4 else 0.42 if len(legend) <= 6 else 0.3)
        yoff = 0 if not legend2 else -ls * .45
        text(c, legend, 0, ls * 0.36 + yoff, ls, lcolor, font="sign")
        if legend2:
            l2 = ls * (.8 if len(legend2) <= 6 else .5)
            text(c, legend2, 0, ls * 0.36 + ls * .4 + l2 * .5, l2, lcolor, font="sign")
    if a < 1: c.restore()
    c.restore()

def post(c, x, ytop, ybot, w=14, color=GREY):
    c.drawRect(skia.Rect.MakeLTRB(x - w / 2, ytop, x + w / 2, ybot), paint(color))

# ---------- background & overlays ----------
_grain = None
def grain_img():
    global _grain
    if _grain is None:
        rng = np.random.default_rng(7)
        n = rng.integers(0, 255, (H, W), dtype=np.uint8)
        arr = np.zeros((H, W, 4), dtype=np.uint8)
        arr[..., 0] = n; arr[..., 1] = n; arr[..., 2] = n; arr[..., 3] = 255
        _grain = skia.Image.fromarray(arr)
    return _grain

def background(c, color=PAPER, vignette=0.18):
    c.clear(col(color))
    if vignette:
        sh = skia.GradientShader.MakeRadial((W / 2, H / 2), W * 0.75,
                                            [col(INK, 0), col(INK, vignette)], [0.55, 1.0])
        p = skia.Paint(Shader=sh); c.drawPaint(p)

def grain(c, frame, a=0.05):
    p = skia.Paint(); p.setAlphaf(a); p.setBlendMode(skia.BlendMode.kOverlay)
    ox = (frame * 37) % 64; oy = (frame * 53) % 64
    c.drawImage(grain_img(), -ox, -oy, skia.SamplingOptions(), p)

def dotted_grid(c, color=INK, a=0.05, step=48):
    p = paint(color, a)
    for y in range(step // 2, H, step):
        for x in range(step // 2, W, step):
            c.drawCircle(x, y, 1.6, p)

# ---------- vehicles ----------
def car(c, x, y, ang=0, color=BLUE, s=1.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    body = skia.Rect.MakeXYWH(-44, -22, 88, 44)
    sh = skia.Path(); sh.addRoundRect(body, 12, 12); shadow(c, sh, 4, 6, 6, .25 * a)
    c.drawRoundRect(body, 12, 12, paint(color, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(-14, -17, 30, 34), 6, 6, paint(INK, .55 * a))
    c.drawRoundRect(skia.Rect.MakeXYWH(22, -16, 10, 32), 4, 4, paint(WHITE, .45 * a))
    c.drawCircle(42, -14, 4, paint(YEL, a)); c.drawCircle(42, 14, 4, paint(YEL, a))
    c.restore()

def old_car_side(c, x, y, s=1.0, color=INK, a=1.0, wheel_rot=0.0):
    """1920s automobile, side view (stylized)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    p = paint(color, a)
    c.drawRoundRect(skia.Rect.MakeXYWH(-90, -30, 180, 38), 10, 10, p)   # chassis
    c.drawRoundRect(skia.Rect.MakeXYWH(-40, -78, 90, 52), 8, 8, p)     # cabin
    c.drawRoundRect(skia.Rect.MakeXYWH(-30, -70, 32, 34), 4, 4, paint(PAPER, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(8, -70, 32, 34), 4, 4, paint(PAPER, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(52, -52, 40, 26), 6, 6, p)      # hood
    c.drawCircle(92, -30, 7, paint(YEL, a))
    for wx in (-56, 58):
        c.drawCircle(wx, 10, 24, paint(BLACK, a)); c.drawCircle(wx, 10, 10, paint(GREY, a))
        for k in range(4):
            ang = wheel_rot + k * math.pi / 2
            c.drawLine(wx, 10, wx + 20 * math.cos(ang), 10 + 20 * math.sin(ang), paint(GREY, a, stroke=3))
    c.restore()

def train(c, x, y, s=1.0, a=1.0, cars=3):
    c.save(); c.translate(x, y); c.scale(s, s)
    p = paint(INK, a)
    c.drawRoundRect(skia.Rect.MakeXYWH(0, -80, 170, 70), 8, 8, p)
    c.drawRect(skia.Rect.MakeXYWH(120, -120, 50, 40), p)
    c.drawRect(skia.Rect.MakeXYWH(20, -110, 22, 30), p)
    c.drawRect(skia.Rect.MakeXYWH(130, -112, 30, 22), paint(YEL, a))
    for i in range(cars):
        c.drawRoundRect(skia.Rect.MakeXYWH(-200 * (i + 1) + 10, -90, 180, 80), 8, 8, paint(RED if i % 2 == 0 else BROWN, a))
    for i in range(-cars * 4, 4):
        c.drawCircle(i * 50 + 20, -6, 14, paint(BLACK, a))
    c.restore()

# ---------- maps ----------
def albers(lon, lat, lon0=-96, lat0=37.5, p1=29.5, p2=45.5):
    r = math.radians
    n = (math.sin(r(p1)) + math.sin(r(p2))) / 2
    C = math.cos(r(p1)) ** 2 + 2 * n * math.sin(r(p1))
    rho0 = math.sqrt(C - 2 * n * math.sin(r(lat0))) / n
    rho = math.sqrt(max(0, C - 2 * n * math.sin(r(lat)))) / n
    th = n * r(lon - lon0)
    return rho * math.sin(th), -(rho0 - rho * math.cos(th))

def _rings(geom):
    if geom["type"] == "Polygon": return [geom["coordinates"]]
    return geom["coordinates"]

class USMap:
    def __init__(self, path=os.path.join(ROOT, "videos/001-stop-sign/assets/us-states.json")):
        d = json.load(open(path))
        self.states = {}
        for f in d["features"]:
            name = f["properties"]["name"]
            if name in ("Alaska", "Hawaii", "Puerto Rico"): continue
            rings = []
            for poly in _rings(f["geometry"]):
                for ring in poly:
                    rings.append([albers(lo, la) for lo, la in ring])
            self.states[name] = rings
        xs = [p[0] for r in self.states.values() for ring in r for p in ring]
        ys = [p[1] for r in self.states.values() for ring in r for p in ring]
        self.bbox = (min(xs), min(ys), max(xs), max(ys))

    def fit(self, x, y, w, h, names=None):
        if names:
            pts = [p for n in names for ring in self.states[n] for p in ring]
            bx = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        else:
            bx = self.bbox
        sc = min(w / (bx[2] - bx[0]), h / (bx[3] - bx[1]))
        ox = x + (w - (bx[2] - bx[0]) * sc) / 2 - bx[0] * sc
        oy = y + (h - (bx[3] - bx[1]) * sc) / 2 - bx[1] * sc
        return (sc, ox, oy)

    def proj(self, lon, lat, T):
        px, py = albers(lon, lat); sc, ox, oy = T
        return px * sc + ox, py * sc + oy

    def path(self, name, T):
        sc, ox, oy = T; p = skia.Path()
        for ring in self.states[name]:
            p.moveTo(ring[0][0] * sc + ox, ring[0][1] * sc + oy)
            for q in ring[1:]: p.lineTo(q[0] * sc + ox, q[1] * sc + oy)
            p.close()
        return p

    def draw(self, c, T, fill=PAPER2, stroke=INK, a=1.0, highlight=None, hl_color=YEL, only=None, sw=1.6):
        highlight = highlight or {}
        for n in (only or self.states):
            p = self.path(n, T)
            c.drawPath(p, paint(mixc(fill, hl_color, highlight.get(n, 0)), a))
            c.drawPath(p, paint(stroke, .55 * a, stroke=sw))

class WorldMap:
    def __init__(self, path=os.path.join(ROOT, "videos/001-stop-sign/assets/world.json")):
        d = json.load(open(path))
        self.countries = []
        for f in d["features"]:
            rings = []
            for poly in _rings(f["geometry"]):
                for ring in poly:
                    rings.append([(lo, la) for lo, la in ring])
            self.countries.append((f["properties"].get("name", ""), rings))

    def draw(self, c, x, y, w, h, fill=PAPER2, stroke=INK, a=1.0, lit=None, lit_color=RED):
        lit = lit or {}
        def P(lo, la):
            return x + (lo + 180) / 360 * w, y + (84 - la) / (84 + 58) * h
        for name, rings in self.countries:
            if name == "Antarctica": continue
            p = skia.Path()
            for ring in rings:
                p.moveTo(*P(*ring[0]))
                for q in ring[1:]: p.lineTo(*P(*q))
                p.close()
            c.drawPath(p, paint(mixc(fill, lit_color, lit.get(name, 0)), a))
            c.drawPath(p, paint(stroke, .35 * a, stroke=1.0))
        return P

def pin(c, x, y, label=None, a=1.0, color=RED, size=1.0):
    s = size
    c.drawCircle(x, y, 26 * s, paint(color, .18 * a))
    c.drawCircle(x, y, 11 * s, paint(color, a))
    c.drawCircle(x, y, 4.5 * s, paint(WHITE, a))
    if label:
        w = text_w(label, 30, "Inter-Bold") + 36
        c.drawRoundRect(skia.Rect.MakeXYWH(x + 26, y - 58, w, 48), 10, 10, paint(INK, .92 * a))
        text(c, label, x + 26 + w / 2, y - 24, 30, WHITE, align="center", a=a)

def label_box(c, s, x, y, size=34, fg=WHITE, bg=INK, a=1.0, align="center", font="Inter-Bold", pad=22):
    w = text_w(s, size, font) + pad * 2; h = size * 1.55
    x0 = x - w / 2 if align == "center" else x
    c.drawRoundRect(skia.Rect.MakeXYWH(x0, y - h / 2, w, h), h * .22, h * .22, paint(bg, a))
    text(c, s, x0 + w / 2, y + size * .36, size, fg, font=font, a=a)
    return w

def stamp(c, s, x, y, size=72, color=RED, a=1.0, rot=-8, scale=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(scale, scale)
    w = text_w(s, size, "Inter-Black") + 50; h = size * 1.45
    r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.drawRoundRect(r, 12, 12, paint(color, a, stroke=7))
    text(c, s, 0, size * .36, size, color, font="Inter-Black", a=a)
    c.restore()
