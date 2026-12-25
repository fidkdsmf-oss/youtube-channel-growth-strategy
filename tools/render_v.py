"""Vertical (1080x1920) frame renderer for native Shorts. Usage:
  render_v.py VIDEO_DIR still T1 [T2 ...]
  render_v.py VIDEO_DIR part START END OUT
  render_v.py VIDEO_DIR all OUT          (single process, whole video, no audio)
"""
import sys, os, json, re, subprocess, importlib
os.environ["GFX_W"], os.environ["GFX_H"] = "1080", "1920"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
import skia

VDIR = sys.argv[1]; sys.path.insert(0, VDIR)
scenes_mod = importlib.import_module("scenes")
SC = json.load(open(os.path.join(VDIR, "script.json")))
TL = json.load(open(os.path.join(VDIR, "audio/timeline.json")))
END_HOLD = float(SC.get("end_hold", 1.2))
TOTAL = TL["duration"] + END_HOLD
SEGS = [dict(scene=s["scene"], start=s["start"], end=s["end"], sentences=s["sentences"]) for s in TL["segments"]]
SEGS[-1]["end"] = TOTAL

# captions: short punchy chunks (max ~18 chars), timed by characters
CAPS = []
for s in TL["segments"]:
    for se in s["sentences"]:
        words = se["text"].split(); chunks, cur = [], []
        for w_ in words:
            cur.append(w_)
            if len(" ".join(cur)) >= 15 or (w_.endswith((",", ";", ":", "?")) and len(" ".join(cur)) > 6):
                chunks.append(" ".join(cur)); cur = []
        if cur:
            if chunks and len(" ".join(cur)) < 6: chunks[-1] += " " + " ".join(cur)
            else: chunks.append(" ".join(cur))
        tot = sum(len(x) for x in chunks); t0 = se["start"]; dur = se["end"] - se["start"]
        for ch in chunks:
            d = dur * len(ch) / tot; CAPS.append((t0, t0 + d, ch)); t0 += d

HL = getattr(scenes_mod, "HL", re.compile(r"^\d", re.I))
CAP_Y = getattr(scenes_mod, "CAP_Y", 1540)

def draw_caption(c, t):
    cur = None
    for a, b, s in CAPS:
        if a - 0.04 <= t < b + 0.08: cur = (a, s); break
    if not cur: return
    a0, s = cur
    k = eback(prog(t, a0 - .04, a0 + .14))
    size = 76; font = "Inter-Black"
    words = s.upper().split(); gap = text_w(" ", size, font)
    widths = [text_w(w_, size, font) for w_ in words]
    tw = sum(widths) + gap * (len(words) - 1)
    fit = min(1.0, (W - 90) / max(tw, 1))
    c.save(); c.translate(W / 2, CAP_Y); sc = lerp(.82, 1, k) * fit; c.scale(sc, sc)
    x = -tw / 2
    f = skia.Font(tf(font), size)
    for w_, ww, raw in zip(words, widths, s.split()):
        clr = YEL if HL.match(raw.strip(".,?!")) else WHITE
        c.drawString(w_, x, 0, f, paint(INK, 1, stroke=16))
        c.drawString(w_, x, 0, f, paint(clr))
        x += ww + gap
    c.restore()

def draw_series(c, t, scene):
    if scene == "outro": return
    s = "IN THIS TOWN…"; size = 34
    w = text_w(s, size, "Inter-Black") + 84
    x0 = W / 2 - w / 2; y = 120
    c.drawRoundRect(skia.Rect.MakeXYWH(x0, y - 34, w, 66), 33, 33, paint(INK, .9))
    # tiny house icon
    hx = x0 + 38
    c.drawPath(poly_path([(hx - 15, y - 2), (hx, y - 16), (hx + 15, y - 2)]), paint(RED))
    c.drawRect(skia.Rect.MakeXYWH(hx - 11, y - 3, 22, 17), paint(YEL))
    text(c, s, x0 + 60 + (w - 60) / 2 - 8, y + 12, size, WHITE, font="Inter-Black")

BAND = [RED, YEL, BLUE]
def draw_transition(c, t):
    for i, s in enumerate(SEGS[1:], 1):
        b = s["start"]
        if abs(t - b) < 0.24:
            k = (t - b + 0.24) / 0.48
            y = lerp(-H * 1.3, H * 1.3, eio(k))
            c.drawPath(poly_path([(0, y - 300), (W, y - 520), (W, y + 700), (0, y + 920)]), paint(BAND[i % 3]))
            c.drawPath(poly_path([(0, y - 420), (W, y - 640), (W, y - 560), (0, y - 340)]), paint(BAND[(i + 1) % 3]))

def frame_at(surface, fi):
    t = fi / FPS
    idx = len(SEGS) - 1
    for i, s in enumerate(SEGS):
        if s["start"] <= t < s["end"]: idx = i; break
    seg = SEGS[idx]; lt = t - seg["start"]; D = seg["end"] - seg["start"]
    c = surface.getCanvas()
    ctx = dict(sentences=seg["sentences"], scene_start=seg["start"], frame=fi, t_abs=t)
    c.save()
    z = 1.0 + 0.03 * eio(lt / max(D, 1e-3))
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    scenes_mod.SCENES[seg["scene"]](c, lt, D, ctx)
    c.restore()
    draw_series(c, t, seg["scene"])
    draw_caption(c, t)
    draw_transition(c, t)
    grain(c, fi, 0.05)

def encode(start, end, out):
    surface = skia.Surface(W, H)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(start, end):
        frame_at(surface, fi)
        ff.stdin.write(surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    ff.stdin.close(); ff.wait()

def main():
    mode = sys.argv[2]
    if mode == "still":
        surface = skia.Surface(W, H)
        os.makedirs(os.path.join(VDIR, "render/stills"), exist_ok=True)
        for ts in sys.argv[3:]:
            frame_at(surface, int(float(ts) * FPS))
            surface.makeImageSnapshot().save(os.path.join(VDIR, f"render/stills/t{float(ts):07.2f}.png"), skia.kPNG)
    elif mode == "part":
        encode(int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif mode == "frames":
        print(int(TOTAL * FPS))

if __name__ == "__main__":
    main()
