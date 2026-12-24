"""Frame renderer. Usage:
  render.py VIDEO_DIR still T1 [T2 ...]     -> PNG stills for QA
  render.py VIDEO_DIR part START END OUT    -> render frame range to mp4 (no audio)
"""
import sys, os, json, re, subprocess, importlib
import numpy as np
import skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *

VDIR = sys.argv[1]; sys.path.insert(0, VDIR)
scenes_mod = importlib.import_module("scenes")
TL = json.load(open(os.path.join(VDIR, "audio/timeline.json")))
END_HOLD = 8.0
TOTAL = TL["duration"] + END_HOLD

SEGS = []
for s in TL["segments"]:
    SEGS.append(dict(scene=s["scene"], start=s["start"], end=s["end"], sentences=s["sentences"]))
SEGS.append(dict(scene="endcard", start=TL["duration"], end=TOTAL, sentences=[{"start": TL["duration"], "end": TOTAL, "text": ""}]))

# ----- captions: split sentences into short chunks, time proportional to characters -----
CAPS = []
for s in TL["segments"]:
    for se in s["sentences"]:
        words = se["text"].split()
        chunks, cur = [], []
        for w_ in words:
            cur.append(w_)
            if len(" ".join(cur)) >= 34 or w_.endswith((",", ";", ":")) and len(" ".join(cur)) > 16:
                chunks.append(" ".join(cur)); cur = []
        if cur:
            if chunks and len(" ".join(cur)) < 10: chunks[-1] += " " + " ".join(cur)
            else: chunks.append(" ".join(cur))
        tot = sum(len(x) for x in chunks); t0 = se["start"]; dur = se["end"] - se["start"]
        for ch in chunks:
            d = dur * len(ch) / tot
            CAPS.append((t0, t0 + d, ch)); t0 += d

HL = re.compile(r"^(\d[\d,s–-]*|1910s|mid-1920s|thirty|eight|eight-sided|red|yellow|octagon|stop|STOP)[.,?!]?$", re.I)

HL = getattr(scenes_mod, "HL", HL)
def draw_caption(c, t):
    cur = None
    for a, b, s in CAPS:
        if a - 0.05 <= t < b + 0.12: cur = s; break
    if not cur: return
    size = 46; font = "Inter-Bold"
    words = cur.split(); gap = text_w(" ", size, font)
    widths = [text_w(w_, size, font) for w_ in words]
    tw = sum(widths) + gap * (len(words) - 1)
    x = W / 2 - tw / 2; y = 1000
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 26, y - 50, tw + 52, 70), 16, 16, paint(INK, .86))
    for w_, ww in zip(words, widths):
        clr = YEL if HL.match(w_) else WHITE
        text(c, w_, x, y, size, clr, font=font, align="left"); x += ww + gap

def chapter_for(scene_idx):
    name = None; num = 0
    for i, s in enumerate(SEGS[:scene_idx + 1]):
        for j, (sc, nm) in enumerate(scenes_mod.CHAPTERS):
            if s["scene"] == sc: name, num = nm, j + 1
    return num, name

def draw_chapter(c, t, idx, dark):
    if SEGS[idx]["scene"] == "endcard": return
    num, name = chapter_for(idx)
    if not name: return
    clr = PAPER if dark else INK
    c.drawRect(skia.Rect.MakeXYWH(60, 52, 8, 40), paint(RED))
    text(c, f"{num:02d}  ·  {name.upper()}", 84, 84, 26, clr, font="Inter-Bold", align="left", a=.75, spacing=1.5)

BAND = [RED, YEL, INK]
def draw_transition(c, t):
    for i, s in enumerate(SEGS[1:], 1):
        b = s["start"]
        if abs(t - b) < 0.28:
            k = (t - b + 0.28) / 0.56
            x = lerp(-W * 1.4, W * 1.4, eio(k))
            clr = BAND[i % 3]
            c.drawPath(poly_path([(x - 300, 0), (x + W * .9, 0), (x + W * .9 - 300, H), (x - 600, H)]), paint(clr))
            c.drawPath(poly_path([(x - 420, 0), (x - 330, 0), (x - 630, H), (x - 720, H)]), paint(BAND[(i + 1) % 3]))

def frame_at(surface, fi):
    t = fi / FPS
    idx = 0
    for i, s in enumerate(SEGS):
        if s["start"] <= t < s["end"] or i == len(SEGS) - 1: idx = i
        if s["start"] <= t < s["end"]: break
    seg = SEGS[idx]
    lt = t - seg["start"]; D = seg["end"] - seg["start"]
    c = surface.getCanvas()
    ctx = dict(sentences=seg["sentences"], scene_start=seg["start"], frame=fi)
    c.save()
    z = 1.0 + 0.035 * eio(lt / max(D, 1e-3))
    c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2 + 8 * math.sin(t * .2), -H / 2)
    scenes_mod.SCENES[seg["scene"]](c, lt, D, ctx)
    c.restore()
    dark = seg["scene"] in scenes_mod.DARK_SCENES
    draw_chapter(c, t, idx, dark)
    if seg["scene"] != "endcard": draw_caption(c, t)
    draw_transition(c, t)
    grain(c, fi, 0.06)

def main():
    mode = sys.argv[2]
    surface = skia.Surface(W, H)
    if mode == "still":
        os.makedirs(os.path.join(VDIR, "render/stills"), exist_ok=True)
        for ts in sys.argv[3:]:
            fi = int(float(ts) * FPS); frame_at(surface, fi)
            surface.makeImageSnapshot().save(os.path.join(VDIR, f"render/stills/t{float(ts):07.2f}.png"), skia.kPNG)
        return
    start, end, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(start, end):
        frame_at(surface, fi)
        arr = surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    main()
