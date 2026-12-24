"""Three thumbnail concepts, 1280x720, fully original vector art."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
import gfx
gfx.W, gfx.H = 1280, 720
from gfx import *
import skia

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "thumbs")
os.makedirs(OUT, exist_ok=True)

def save(s, name):
    img = s.makeImageSnapshot()
    p = os.path.join(OUT, name + ".png"); img.save(p, skia.kPNG)
    return p

def concept_a():
    """Yellow STOP -> red STOP, big 'WAIT... YELLOW?'"""
    s = skia.Surface(1280, 720); c = s.getCanvas()
    c.drawRect(skia.Rect.MakeWH(1280, 720), paint(PAPER))
    c.drawRect(skia.Rect.MakeXYWH(0, 0, 640, 720), paint((250, 214, 70)))
    sign(c, "octagon", 330, 400, 215, fill=YEL, lcolor=BLACK, border=BLACK)
    sign(c, "octagon", 960, 400, 215, fill=RED)
    # arrow
    c.drawPath(poly_path([(590, 370), (680, 370), (680, 340), (740, 400), (680, 460), (680, 430), (590, 430)]), paint(INK))
    text(c, "1920s", 330, 120, 90, INK, font="Inter-Black")
    text(c, "TODAY", 960, 120, 90, INK, font="Inter-Black")
    return save(s, "thumb_A_yellow_vs_red")

def concept_b():
    """Single huge yellow STOP, text 'IT WAS YELLOW'"""
    s = skia.Surface(1280, 720); c = s.getCanvas()
    c.drawRect(skia.Rect.MakeWH(1280, 720), paint(INK))
    sign(c, "octagon", 320, 370, 255, fill=YEL, lcolor=BLACK, border=BLACK)
    text(c, "IT WAS", 950, 290, 110, WHITE, font="Inter-Black")
    text(c, "YELLOW", 950, 430, 128, YEL, font="Inter-Black")
    text(c, "?!", 950, 560, 110, RED, font="Inter-Black")
    return save(s, "thumb_B_it_was_yellow")

def concept_c():
    """Shape ranking: circle > octagon > diamond with '???'"""
    s = skia.Surface(1280, 720); c = s.getCanvas()
    c.drawRect(skia.Rect.MakeWH(1280, 720), paint(PAPER))
    sign(c, "circle", 230, 330, 150, fill=YEL, legend="RR", lcolor=BLACK, border=BLACK)
    sign(c, "octagon", 640, 330, 190, fill=RED)
    sign(c, "diamond", 1050, 330, 150, fill=YEL, legend=None, border=BLACK)
    text(c, "#1", 230, 600, 90, INK, font="Inter-Black")
    text(c, "#2", 640, 640, 110, RED, font="Inter-Black")
    text(c, "#3", 1050, 600, 90, INK, font="Inter-Black")
    return save(s, "thumb_C_shape_ranking")

for f in (concept_a, concept_b, concept_c): print(f())
