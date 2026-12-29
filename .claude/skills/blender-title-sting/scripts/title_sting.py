#!/usr/bin/env python3
"""3D road-sign title sting and thumbnail for "The Obvious Question", rendered with Blender (bpy).

  title_sting.py OUT_DIR --line "STOP SIGNS" --line "WERE YELLOW?"             # still
  title_sting.py OUT_DIR --line "STOP SIGNS" --line "WERE YELLOW?" --video     # still + intro.mp4
"""
import argparse, math, os, shutil, subprocess, sys, tempfile

import bpy
from mathutils import Vector
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

# Brand palette, the same values as tools/gfx.py
PAPER, INK = (242, 234, 218), (30, 38, 58)
RED, YEL, WHITE, BLACK = (193, 32, 43), (245, 194, 27), (255, 255, 255), (22, 22, 24)
THEMES = {  # background, first lines, last line
    "night": (INK, PAPER, YEL),
    "paper": (PAPER, INK, RED),
}
FPS = 30


def find_font():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        p = os.path.join(d, "brand", "fonts", "Overpass-VF.ttf")
        if os.path.exists(p):
            return p
        d = os.path.dirname(d)
    sys.exit("brand/fonts/Overpass-VF.ttf not found; pass --font")


def black_weight(src, tmp):
    """Blender reads only a variable font's default (thin) instance, so cut a static Black one."""
    font = TTFont(src)
    if "fvar" not in font:
        return bpy.data.fonts.load(src)
    out = os.path.join(tmp, "black.ttf")
    instancer.instantiateVariableFont(font, {"wght": 900}).save(out)
    return bpy.data.fonts.load(out)


def linear(c):
    return tuple((v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


def material(rgb, rough=0.55):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = linear(rgb)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.2
    return m


def link(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def text(body, font, rgb, extrude, parent=None):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.font = body, font
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = extrude, 0.012, 2
    cu.materials.append(material(rgb))
    o = link(bpy.data.objects.new("t", cu), parent)
    o.rotation_euler.x = math.pi / 2  # stand upright, facing -Y
    return o


def size(o):
    bpy.context.view_layer.update()
    xs, ys = [c[0] for c in o.bound_box], [c[1] for c in o.bound_box]
    return max(xs) - min(xs), max(ys) - min(ys)


def plate(radius, depth, rgb, y, parent):
    """A diamond (square on its corner) with rounded edges, facing the camera."""
    v = [(0, radius), (radius, 0), (0, -radius), (-radius, 0)]
    verts = [(x, -depth / 2, z) for x, z in v] + [(x, depth / 2, z) for x, z in v]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
    me = bpy.data.meshes.new("p")
    me.from_pydata(verts, [], faces)
    me.materials.append(material(rgb))
    o = link(bpy.data.objects.new("p", me), parent)
    o.location.y = y
    mod = o.modifiers.new("b", "BEVEL")
    mod.width, mod.segments = radius * 0.07, 6
    return o


def build(args, width, height, tmp):
    bpy.ops.wm.read_factory_settings(use_empty=True)  # also drops loaded fonts
    font = black_weight(args.font or find_font(), tmp)
    sc = bpy.context.scene
    bg, fg, accent = THEMES[args.theme]
    portrait = height > width

    sc.render.engine = "CYCLES"  # CPU path tracer: works with no GPU or display
    sc.cycles.device = "CPU"
    sc.cycles.samples = args.samples
    sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True  # keep the scene loaded between frames
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"  # keep brand colours as written

    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = linear(WHITE)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55

    # Frame is 16 units wide (landscape) or 9 units wide (portrait) at y = 0.
    fw, fh = (9.0, 16.0) if portrait else (16.0, 9.0)
    cam = bpy.data.cameras.new("c")
    cam.lens, cam.sensor_width, cam.sensor_fit = 85, 36, "HORIZONTAL"
    cam_o = link(bpy.data.objects.new("c", cam))
    cam_o.location = (0, -fw * cam.lens / cam.sensor_width, 0)
    cam_o.rotation_euler = (math.pi / 2, 0, 0)
    sc.camera = cam_o

    sun = bpy.data.lights.new("s", "SUN")
    sun.energy, sun.angle = 2.0, math.radians(12)
    sun_o = link(bpy.data.objects.new("s", sun))
    sun_o.rotation_euler = (math.radians(42), 0, math.radians(-28))

    # Backdrop wall catches the shadows.
    me = bpy.data.meshes.new("wall")
    s = 40
    me.from_pydata([(-s, 0.55, -s), (s, 0.55, -s), (s, 0.55, s), (-s, 0.55, s)], [], [(0, 1, 2, 3)])
    me.materials.append(material(bg, rough=1))
    link(bpy.data.objects.new("wall", me))

    # Road sign with the question mark.
    sign = link(bpy.data.objects.new("sign", None))
    r = 2.7 if portrait else 2.9
    sign.location = (0, 0, 3.6) if portrait else (-4.6, 0, 0)
    plate(r, 0.35, YEL, 0, sign)
    plate(r * 0.88, 0.06, BLACK, -0.19, sign)
    plate(r * 0.80, 0.06, YEL, -0.23, sign)
    q = text("?", font, BLACK, 0.14, sign)
    q.data.size = r * 1.7
    q.location.y = -0.34

    # Title lines: each is scaled down until it fits its column.
    max_w = 8.0 if portrait else 8.2
    center_x, center_z = (0, -2.0) if portrait else (3.2, 0)
    lines = []
    for i, body in enumerate(args.line):
        o = text(body, font, accent if i == len(args.line) - 1 else fg, 0.16)
        o.data.size = 1.9
        w, _ = size(o)
        o.data.size *= min(1.0, max_w / w)
        lines.append(o)
    heights = [o.data.size * 0.98 for o in lines]
    z = center_z + sum(heights) / 2
    for o, h in zip(lines, heights):
        o.location = (center_x, 0, z - h / 2)
        z -= h

    kicker = None
    if args.kicker:
        kicker = text(args.kicker, font, fg, 0.03)
        kicker.data.size = 0.7
        w, _ = size(kicker)
        kicker.data.size *= min(1.0, max_w / w)
        kicker.location = (center_x, 0.1, center_z - sum(heights) / 2 - 0.7)

    rest = [(o, Vector(o.location)) for o in lines + ([kicker] if kicker else [])]
    return sc, sign, rest


def ease_back(t):
    t = max(0.0, min(1.0, t))
    return 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2


def pose(sign, rest, t):
    """Put everything where it belongs t seconds into the sting. Large t = final layout."""
    k = ease_back(t / 0.8)
    sign.scale = (max(k, 0.001),) * 3
    swing = math.exp(-2.6 * t) * math.sin(9 * t)
    # roll in the picture plane only, so the sign never cuts through the wall
    sign.rotation_euler = (0, 0.16 * swing + (1 - min(1, t / 0.9)) ** 3 * math.tau, 0)
    for i, (o, home) in enumerate(rest):
        p = ease_back((t - 0.35 - 0.22 * i) / 0.55)
        o.location = home + Vector(((1 - p) * 18, 0, 0))


def render(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--line", action="append", required=True, help="title line; repeat, 1-4 times")
    ap.add_argument("--kicker", default="THE OBVIOUS QUESTION", help="small caption; '' to hide")
    ap.add_argument("--theme", choices=THEMES, default="night")
    ap.add_argument("--portrait", action="store_true", help="9:16 for Shorts")
    ap.add_argument("--video", action="store_true", help="also render the animated intro.mp4")
    ap.add_argument("--seconds", type=float, default=3.0)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--font", help="TTF/OTF; default brand/fonts/Overpass-VF.ttf")
    args = ap.parse_args()
    if len(args.line) > 4 or not all(s.strip() for s in args.line):
        ap.error("give 1-4 non-empty --line values")
    if args.seconds <= 0:
        ap.error("--seconds must be positive")
    if args.video and not shutil.which("ffmpeg"):
        ap.error("ffmpeg is required for --video")
    os.makedirs(args.out, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        thumb = (1080, 1920) if args.portrait else (1280, 720)
        movie = (1080, 1920) if args.portrait else (1920, 1080)

        sc, sign, rest = build(args, *thumb, tmp)
        pose(sign, rest, 60)
        still = os.path.join(args.out, "thumbnail.png")
        render(sc, still)
        print("wrote", still)

        if args.video:
            sc, sign, rest = build(args, *movie, tmp)
            frames = max(1, round(args.seconds * FPS))
            for f in range(frames):
                pose(sign, rest, f / FPS)
                render(sc, os.path.join(tmp, f"f{f:05d}.png"))
            mp4 = os.path.join(args.out, "intro.mp4")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS),
                            "-i", os.path.join(tmp, "f%05d.png"), "-c:v", "libx264", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], check=True)
            print("wrote", mp4)


if __name__ == "__main__":
    main()
