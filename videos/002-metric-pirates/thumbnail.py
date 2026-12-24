"""Thumbnail concepts for video 002, 1280x720, original vector art."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx
gfx.W, gfx.H = 1280, 720
from gfx import *
import skia
import scenes
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbs")

def save(s, name):
    p = os.path.join(OUT, name + ".png"); s.makeImageSnapshot().save(p, skia.kPNG); return p

def concept_a():
    """Pirate flag over a ruler: 'WHY NOT METRIC?'"""
    s = skia.Surface(1280, 720); c = s.getCanvas()
    c.drawRect(skia.Rect.MakeWH(1280, 720), paint(scenes.SEA))
    scenes.pirate_flag(c, 360, 330, .95, 1, 0.6)
    c.save(); c.translate(0, 0)
    scenes.ruler(c, 60, 590, 1160, "in", 12, 1, 100, True, YEL)
    c.restore()
    text(c, "WHY NOT", 960, 250, 104, WHITE, font="Inter-Black")
    text(c, "METRIC?", 960, 380, 120, YEL, font="Inter-Black")
    stamp(c, "1794", 960, 490, 60, RED, 1, rot=-6)
    return save(s, "thumb_A_pirate_ruler")

def concept_b():
    """Kilogram in a treasure chest: 'STOLEN'"""
    s = skia.Surface(1280, 720); c = s.getCanvas()
    c.drawRect(skia.Rect.MakeWH(1280, 720), paint(PAPER))
    c.drawRoundRect(skia.Rect.MakeXYWH(120, 360, 520, 280), 20, 20, paint(BROWN))
    c.drawRect(skia.Rect.MakeXYWH(120, 440, 520, 26), paint((90, 60, 36)))
    c.drawRect(skia.Rect.MakeXYWH(350, 430, 60, 70), paint(YEL))
    scenes.copper_cyl(c, 380, 290, 1.5)
    text(c, "1 kg", 380, 140, 70, INK, font="Inter-Black")
    text(c, "STOLEN", 960, 330, 130, RED, font="Inter-Black")
    text(c, "BY PIRATES?", 960, 450, 84, INK, font="Inter-Black")
    return save(s, "thumb_B_stolen_kilogram")

for f in (concept_a, concept_b):
    p = f(); os.system(f"ffmpeg -loglevel error -y -i {p} -q:v 2 {p[:-4]}.jpg"); print(p)
