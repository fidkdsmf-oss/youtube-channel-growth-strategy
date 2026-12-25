"""2D overlays on top of the Blender frames -> frames_out/o_####.png"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1]           # rendered frames dir (f_####.png + overlay.json)
DST = sys.argv[2]
A, B = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 900)
os.makedirs(DST, exist_ok=True)
FPS = 30
W, H = 1080, 1920
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OV = json.load(open(os.path.join(SRC, "overlay.json")))
HITS = {room: t for room, t in OV["hits"]}
_fonts = {}


def font(sz):
    if sz not in _fonts:
        _fonts[sz] = ImageFont.truetype(BOLD, sz)
    return _fonts[sz]


def pop(t, t0, d=0.15):
    """0..1 ease-out-back scale for pop-in."""
    x = min(1.0, max(0.0, (t - t0) / d))
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2 if x > 0 else 0.0


def text_c(d, txt, cx, y, sz, fill, stroke=10, scale=1.0):
    if scale <= 0.01:
        return
    f = font(max(8, int(sz * scale)))
    w = d.textlength(txt, font=f)
    d.text((cx - w / 2, y + sz * (1 - scale) / 2), txt, font=f, fill=fill, stroke_width=max(2, int(stroke * scale)),
           stroke_fill="black")


def rich_line(d, parts, cx, y, sz):
    """parts: [(text, colour)], drawn centred on one line."""
    f = font(sz)
    total = sum(d.textlength(p, font=f) for p, _ in parts)
    x = cx - total / 2
    for p, col in parts:
        d.text((x, y), p, font=f, fill=col, stroke_width=9, stroke_fill="black")
        x += d.textlength(p, font=f)


CAPS = [  # (start, end, parts)
    (0.15, 0.95, [("PICK A ROOM", "white")]),
    (6.0, 7.1, [("ATTIC? ", "white"), ("GONE.", "#ffd400")]),
    (8.35, 9.5, [("KITCHEN. ", "white"), ("BYE.", "#ffd400")]),
    (10.35, 11.3, [("BASEMENT…", "white")]),
    (11.3, 12.5, [("THE WASHER ", "white"), ("TRIED TO RUN", "#ffd400")]),
    (13.85, 14.6, [("BATHROOM…", "white")]),
    (14.6, 15.6, [("THE DUCK ", "white"), ("LIVES", "#ffd400")]),
    (16.25, 17.4, [("GARAGE. ", "white"), ("DONE.", "#ffd400")]),
    (18.2, 19.0, [("THREE LEFT…", "white")]),
    (19.0, 20.6, [("LIVING ROOM!", "#ff4a4a")]),
    (21.2, 22.3, [("ROOMS 2 AND 4…", "white")]),
    (22.3, 23.4, [("YOU ", "white"), ("SURVIVED", "#5dff7a")]),
    (24.0, 24.8, [("ROOM 2…", "white")]),
    (24.8, 26.2, [("YOU'RE ", "white"), ("NOT ALONE", "#ff4a4a")]),
]


def rooms_left(t):
    return 8 - sum(1 for r, ht in HITS.items() if t >= ht)


def frame(i):
    t = (i - 1) / FPS
    im = Image.open(os.path.join(SRC, f"f_{i:04d}.png")).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rects = OV["frames"][i - 1]

    # destroyed rooms: darken + red X
    for room, ht in HITS.items():
        if t >= ht + 0.35:
            x0, y0, x1, y1 = rects[str(room)]
            k = min(1.0, (t - ht - 0.35) / 0.15)
            d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, int(90 * k)))
            m = 0.18 * (x1 - x0)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            hx, hy = ((x1 - x0) / 2 - m) * k, ((y1 - y0) / 2 - m) * k
            wdt = max(6, int((x1 - x0) * 0.07))
            for sgn in (1, -1):
                d.line([cx - hx, cy - sgn * hy, cx + hx, cy + sgn * hy], fill=(0, 0, 0, 230), width=wdt + 10)
                d.line([cx - hx, cy - sgn * hy, cx + hx, cy + sgn * hy], fill=(255, 50, 50, 240), width=wdt)

    # pick phase: pulse yellow frames around all rooms
    if 0.4 <= t < 5.4:
        a = int(140 + 110 * math.sin(t * 9))
        for room, (x0, y0, x1, y1) in rects.items():
            d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=(255, 212, 0, a), width=8)

    # survivors
    if 21.2 <= t < 23.6:
        for room in ("2", "4"):
            x0, y0, x1, y1 = rects[room]
            d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=(93, 255, 122, 255), width=12)
            text_c(d, "SAFE", (x0 + x1) / 2, (y0 + y1) / 2 - 40, 64, "#5dff7a", 8, pop(t, 21.2))

    # top: hook text, then HARD MODE + rooms left
    if t < 3.0:
        text_c(d, "PICK A ROOM", W / 2, 70, 118, "white", 10, pop(t, 0.05))
        if t >= 1.0:
            text_c(d, "NANA DESTROYS 6", W / 2, 210, 78, "#ffd400", 9, pop(t, 1.0))
    elif t < 22.9 or t >= 26.9:
        d.rounded_rectangle([40, 40, 420, 120], 22, fill=(200, 30, 30, 235), outline=(0, 0, 0, 255), width=5)
        text_c(d, "HARD MODE", 230, 52, 54, "white", 0)
        left = rooms_left(t)
        d.rounded_rectangle([660, 40, 1040, 120], 22, fill=(20, 20, 30, 220), outline=(0, 0, 0, 255), width=5)
        text_c(d, f"ROOMS LEFT: {left}", 850, 56, 46, "#5dff7a" if left <= 2 else "white", 0)

    # countdown
    for n, t0 in ((3, 3.0), (2, 3.8), (1, 4.6)):
        if t0 <= t < t0 + 0.8:
            s = pop(t, t0, 0.12)
            cx, cy, r = W / 2, 1690, 120 * s
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 212, 0, 240), outline=(0, 0, 0, 255), width=10)
            text_c(d, str(n), cx, cy - 95 * s, 170, "black", 0, s)

    # captions
    for t0, t1, parts in CAPS:
        if t0 <= t < t1 and not (3.0 <= t < 5.4):
            rich_line(d, parts, W / 2, 1640, 76)

    # CTA
    if t >= 26.6:
        s = pop(t, 26.6, 0.2)
        d.rounded_rectangle([90, 1580, 990, 1760], 40, fill=(255, 212, 0, int(240 * min(1, s))),
                            outline=(0, 0, 0, 255), width=8)
        text_c(d, "COMMENT YOUR ROOM", W / 2, 1620, 74, "black", 0, s)
        bob = 14 * math.sin(t * 8)
        text_c(d, "▼", W / 2, 1772 + bob, 90, "#ffd400", 8, s)

    im.alpha_composite(lay)
    im.convert("RGB").save(os.path.join(DST, f"o_{i:04d}.png"), compress_level=1)


for i in range(A, B + 1):
    frame(i)
print("composed", A, B)
