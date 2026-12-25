"""2D overlays for the car test -> o_####.png.  python compose.py FRAMES OVERLAY.json DST [A B]"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
SRC, OVP, DST = sys.argv[1], sys.argv[2], sys.argv[3]
A, B = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 930)
os.makedirs(DST, exist_ok=True)
FPS, W, H = 30, 1080, 1920
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OV = json.load(open(OVP)); _f = {}
def font(s):
    if s not in _f: _f[s] = ImageFont.truetype(BOLD, s)
    return _f[s]
def pop(t, t0, d=0.18):
    x = min(1.0, max(0.0, (t - t0) / d)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2 if x > 0 else 0.0
def text_c(d, txt, cx, y, sz, fill, stroke=10, sc=1.0):
    if sc <= 0.01: return
    f = font(max(8, int(sz * sc))); w = d.textlength(txt, font=f)
    d.text((cx - w / 2, y + sz * (1 - sc) / 2), txt, font=f, fill=fill, stroke_width=max(2, int(stroke * sc)), stroke_fill="black")
COL = {"mini": "#ffd21f", "taxi": "#ff9f1a", "truck": "#2fbf4a", "bus": "#ff4a33"}
LBL = {"mini": "MINI", "taxi": "TAXI", "truck": "MONSTER TRUCK", "bus": "BUS"}
OUT = {"mini": 20.5, "taxi": 20.9, "truck": 22.9}     # video time each car is eliminated
WIN = 23.4
CAPS = [(0.2, 2.9, "WHICH CAR BREAKS"), (7.0, 7.8, "PICK YOUR CAR!"), (15.6, 16.5, "WOOD? TOO EASY!"),
        (20.3, 21.9, "MINI OUT. TAXI OUT!"), (23.1, 24.3, "MONSTER TRUCK IS STUCK!"),
        (24.5, 27.3, "THE BUS BROKE ALL 3!")]
WALLS = [(3.3, 4.6, "WOOD", "#e0a45c"), (4.7, 5.8, "BRICK", "#e0583c"), (5.9, 6.9, "CONCRETE", "#c9ced4")]
for fr in range(A, B + 1):
    t = (fr - 1) / FPS
    im = Image.open(os.path.join(SRC, f"f_{fr:04d}.png")).convert("RGBA")
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    cars = OV[str(fr)]["cars"]
    # car name tags (intro, countdown, early race)
    if t < 3.0 or 6.9 < t < 13.0:
        for n, (x, y, z) in cars.items():
            if z <= 0 or not (-50 < x < W + 50): continue
            sz = 34 if n != "truck" else 30
            f = font(sz); tw = d.textlength(LBL[n], font=f)
            d.rounded_rectangle((x - tw / 2 - 14, y - 58, x + tw / 2 + 14, y - 8), 14, fill=COL[n], outline="black", width=4)
            d.text((x - tw / 2, y - 54), LBL[n], font=f, fill="black")
    # hook
    if t < 3.0:
        text_c(d, "WHICH CAR BREAKS", W / 2, 150, 84, "white", 12, pop(t, 0.1))
        text_c(d, "ALL 3 WALLS?", W / 2, 250, 112, "#ffd21f", 14, pop(t, 0.35))
    # wall intro
    for t0, t1, name, c in WALLS:
        if t0 <= t < t1:
            text_c(d, name, W / 2, 330, 150, c, 16, pop(t, t0))
            text_c(d, ["WALL 1", "WALL 2", "WALL 3"][WALLS.index((t0, t1, name, c))], W / 2, 250, 64, "white", 10, pop(t, t0))
    # countdown
    for i, t0 in enumerate((7.9, 8.5, 9.05)):
        if t0 <= t < t0 + 0.55:
            text_c(d, str(3 - i), W / 2, 700, 260, "white", 18, pop(t, t0, 0.12))
    if 9.6 <= t < 10.3: text_c(d, "GO!", W / 2, 700, 240, "#3cff5a", 18, pop(t, 9.6, 0.12))
    # slow-mo badge
    if any(a <= t < b for a, b in ((12.5, 15.5), (16.5, 20.5), (21.5, 25.5))):
        d.rounded_rectangle((60, 1500, 330, 1570), 20, fill=(0, 0, 0, 150)); d.text((84, 1510), "SLOW-MO", font=font(44), fill="white")
    # status bar (race onward)
    if t >= 9.6:
        names = ["mini", "taxi", "truck", "bus"]; bw = 240; gap = 12; x0 = (W - 4 * bw - 3 * gap) / 2
        for i, n in enumerate(names):
            x = x0 + i * (bw + gap); y = 120
            out = n in OUT and t >= OUT[n]; win = n == "bus" and t >= WIN
            fill = (70, 70, 70, 230) if out else COL[n]
            d.rounded_rectangle((x, y, x + bw, y + 86), 18, fill=fill, outline="#ffffff" if win else "black", width=8 if win else 4)
            lab = "TRUCK" if n == "truck" else LBL[n]; f = font(40); tw = d.textlength(lab, font=f)
            d.text((x + bw / 2 - tw / 2, y + 20), lab, font=f, fill="white" if out else "black")
            if out:
                s = pop(t, OUT[n]); m = 18 * s
                d.line((x + 30, y + 10, x + bw - 30, y + 76), fill="#ff2a2a", width=int(10 * s) or 1)
                d.line((x + bw - 30, y + 10, x + 30, y + 76), fill="#ff2a2a", width=int(10 * s) or 1)
            if win:
                text_c(d, "WINNER", x + bw / 2, y + 96, 44, "#ffd21f", 8, pop(t, WIN))
    # captions
    for t0, t1, txt in CAPS:
        if t0 <= t < t1 and t >= 3.0:
            text_c(d, txt, W / 2, 1640, 70, "white", 10, pop(t, t0, 0.12))
    # CTA
    if t >= 27.5:
        s = pop(t, 27.5)
        d.rounded_rectangle((90, 1180, 990, 1420), 40, fill=(255, 210, 31, int(240 * min(1, s))), outline="black", width=6)
        text_c(d, "DID YOU PICK THE BUS?", W / 2, 1210, 64, "black", 0, s)
        text_c(d, "COMMENT YOUR CAR", W / 2, 1300, 76, "white", 10, s)
        bob = 10 * math.sin(t * 8); text_c(d, "▼", W / 2, 1440 + bob, 90, "white", 8, s)
    Image.alpha_composite(im, lay).convert("RGB").save(os.path.join(DST, f"o_{fr:04d}.png"))
print("done", A, B)
