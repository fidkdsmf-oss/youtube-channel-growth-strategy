"""Blender scene: cutaway 'dollhouse' with 8 numbered rooms + Nana Grit.

Run:  blender -b -P tools/nana_scene.py -- OUT.png [samples]
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/nana_test.png"
SAMPLES = int(argv[1]) if len(argv) > 1 else 48

# ---------------------------------------------------------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

MATS = {}
CUR = None
ROOM_OBJS = {}
ROOM_LIGHTS = {}
ROOM_CENTERS = {}
import os


def mat(name, rgb, emit=0.0, rough=0.6):
    key = (name, rgb, emit)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m
    return m


def hexc(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x ** 2.2 for x in c)  # sRGB -> linear


def box(name, loc, size, color, emit=0.0, rot=(0, 0, 0), bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new("bev", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    o.data.materials.append(mat(name, hexc(color) if isinstance(color, str) else color, emit))
    if CUR is not None:
        ROOM_OBJS.setdefault(CUR, []).append(o)
    return o


def sphere(name, loc, r, color, emit=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=r, segments=24, ring_count=12)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(name, hexc(color), emit))
    if CUR is not None:
        ROOM_OBJS.setdefault(CUR, []).append(o)
    return o


def cyl(name, loc, r, depth, color, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=r, depth=depth, rotation=rot, vertices=24)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(name, hexc(color)))
    if CUR is not None:
        ROOM_OBJS.setdefault(CUR, []).append(o)
    return o


def text(name, body, loc, size, color, offset=0.0, extrude=0.05):
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    o.name = name
    o.data.body = body
    o.data.size = size
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.extrude = extrude
    o.data.offset = offset
    try:
        o.data.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    except Exception:
        pass
    o.data.materials.append(mat(name, hexc(color), 0.4 if color == "#ffffff" else 0.0))
    if CUR is not None:
        ROOM_OBJS.setdefault(CUR, []).append(o)
    return o


# ---------------------------------------------------------------- house
RW, RH, RD = 4.0, 3.0, 3.6        # room width, height, depth
WALL = 0.25
COLS, ROWS = 2, 4
X0 = -RW                           # left edge of house
Z0 = 0.0                           # ground level = bottom of row 3 (basement row below)

# rows top->bottom ; number, label, wall colour, floor colour
ROOMS = [
    [(1, "attic", "#b98a5a", "#7a5634"), (2, "bedroom", "#8fb8e8", "#c9a27a")],
    [(3, "bathroom", "#9fe3d6", "#e8f4f2"), (4, "closet", "#e8c07a", "#9c6b3c")],
    [(5, "kitchen", "#f7e27a", "#d9d2c5"), (6, "living", "#e88f8f", "#8c5a3c")],
    [(7, "garage", "#9aa3ad", "#5b6168"), (8, "basement", "#7d8a6a", "#4a4a44")],
]


def room_origin(r, c):
    x = X0 + c * RW + RW / 2
    z = (ROWS - 1 - r) * RH - RH  # bottom row is underground (z from -RH)
    return x, z


def mannequin(x, z, y=-0.2, s=1.0):
    g = "#c9ccd1"
    box("m_body", (x, y, z + 0.75 * s), (0.42 * s, 0.3 * s, 0.6 * s), g)
    box("m_head", (x, y, z + 1.25 * s), (0.36 * s, 0.34 * s, 0.36 * s), g)
    box("m_legL", (x - 0.11 * s, y, z + 0.25 * s), (0.17 * s, 0.22 * s, 0.5 * s), g)
    box("m_legR", (x + 0.11 * s, y, z + 0.25 * s), (0.17 * s, 0.22 * s, 0.5 * s), g)


for r, row in enumerate(ROOMS):
    for c, (num, kind, wall, floor) in enumerate(row):
        x, z = room_origin(r, c)
        ROOM_CENTERS[num] = (x, 0.0, z + RH / 2)
        CUR = None
        box(f"floor{num}", (x, 0, z + WALL / 2), (RW, RD, WALL), floor, bevel=0)
        CUR = num
        # back wall as 4x3 chunks so it can break apart
        for ix in range(4):
            for iz in range(3):
                box(f"back{num}_{ix}{iz}", (x - RW / 2 + RW / 8 + ix * RW / 4, RD / 2, z + RH / 6 + iz * RH / 3),
                    (RW / 4 + 0.01, WALL, RH / 3 + 0.01), wall, bevel=0)
        # warm room light
        bpy.ops.object.light_add(type="POINT", location=(x, -1.2, z + RH - 0.6))
        L = bpy.context.object
        L.data.energy = 120
        L.data.color = (1.0, 0.86, 0.66)
        L.data.shadow_soft_size = 0.6
        ROOM_LIGHTS[num] = L
        fz = z + WALL
        # furniture per room
        if kind == "attic":
            box("crate1", (x - 1.1, 0.9, fz + 0.35), (0.7, 0.7, 0.7), "#a0703c")
            box("crate2", (x - 0.4, 1.1, fz + 0.3), (0.6, 0.6, 0.6), "#b8844a")
            box("crate3", (x - 0.8, 1.0, fz + 0.95), (0.5, 0.5, 0.5), "#8a5a2c")
            box("lamp", (x + 1.2, 1.2, fz + 0.6), (0.15, 0.15, 1.2), "#333333")
            sphere("bulb", (x + 1.2, 1.2, fz + 1.3), 0.18, "#ffd27a", emit=6)
            mannequin(x + 0.5, fz)
        elif kind == "bedroom":
            box("bed", (x - 0.7, 0.6, fz + 0.62), (2.0, 1.9, 0.36), "#f2f2f2")
            box("blanket", (x - 0.4, 0.4, fz + 0.86), (1.4, 1.9, 0.14), "#5a6fd6")
            box("pillow", (x - 1.35, 0.6, fz + 0.94), (0.5, 1.2, 0.2), "#ffffff")
            for lx in (-1.6, 0.2):
                for ly in (-0.25, 1.45):
                    box("bedleg", (x + lx, ly, fz + 0.22), (0.14, 0.14, 0.44), "#6b4423")
            box("underbed", (x - 0.7, 0.75, fz + 0.22), (1.9, 1.5, 0.44), "#050505", bevel=0)
            # eyes under the bed (teaser), hidden until the twist
            sphere("eyeL", (x - 0.85, -0.05, fz + 0.24), 0.07, "#fff6d0", emit=1.2)
            sphere("eyeR", (x - 0.55, -0.05, fz + 0.24), 0.07, "#fff6d0", emit=1.2)
            sphere("pupL", (x - 0.83, -0.115, fz + 0.23), 0.035, "#000000")
            sphere("pupR", (x - 0.53, -0.115, fz + 0.23), 0.035, "#000000")
            box("nightstand", (x + 1.0, 1.2, fz + 0.35), (0.6, 0.6, 0.7), "#8c5a3c")
            mannequin(x + 1.0, fz, y=0.0)
        elif kind == "bathroom":
            box("tub", (x - 0.8, 0.9, fz + 0.35), (2.0, 1.1, 0.7), "#ffffff")
            box("water", (x - 0.8, 0.9, fz + 0.66), (1.8, 0.9, 0.06), "#5ec8ff")
            box("duck", (x - 0.6, 0.8, fz + 0.78), (0.22, 0.2, 0.18), "#ffd400")
            box("duckhead", (x - 0.52, 0.8, fz + 0.93), (0.13, 0.13, 0.13), "#ffd400")
            box("toilet", (x + 1.2, 1.1, fz + 0.3), (0.5, 0.6, 0.6), "#ffffff")
            mannequin(x + 0.4, fz)
        elif kind == "closet":
            for i in range(3):
                box(f"shelf{i}", (x, 1.4, fz + 0.6 + i * 0.75), (3.4, 0.6, 0.08), "#6b4423")
            for i, col in enumerate(["#e85d5d", "#5dbb63", "#5d8de8", "#e8b35d", "#b35de8"]):
                box(f"bx{i}", (x - 1.3 + i * 0.65, 1.35, fz + 0.85), (0.45, 0.45, 0.42), col)
            box("broom", (x + 1.4, 0.6, fz + 0.9), (0.08, 0.08, 1.8), "#c79a5a", rot=(0, 0.25, 0))
            mannequin(x - 0.3, fz)
        elif kind == "kitchen":
            box("counter", (x - 0.6, 1.3, fz + 0.45), (2.6, 0.8, 0.9), "#ffffff")
            box("stove", (x - 1.3, 1.3, fz + 0.92), (0.8, 0.7, 0.05), "#333333")
            box("toaster", (x + 0.1, 1.3, fz + 1.05), (0.45, 0.3, 0.3), "#d0d0d0")
            box("fridge", (x + 1.4, 1.2, fz + 0.9), (0.8, 0.8, 1.8), "#e0f0ff")
            mannequin(x + 0.3, fz)
        elif kind == "living":
            box("sofa", (x - 0.6, 1.1, fz + 0.3), (2.2, 0.9, 0.6), "#5a3fa0")
            box("sofaback", (x - 0.6, 1.45, fz + 0.75), (2.2, 0.25, 0.7), "#5a3fa0")
            box("tvstand", (x + 1.3, 0.6, fz + 0.3), (0.9, 0.6, 0.6), "#3a2a1a")
            box("tv", (x + 1.3, 0.6, fz + 0.95), (1.0, 0.1, 0.65), "#222222")
            box("tvscreen", (x + 1.3, 0.54, fz + 0.95), (0.88, 0.02, 0.53), "#7fd0ff", emit=3)
            mannequin(x - 0.2, fz, y=0.2)
        elif kind == "garage":
            box("car", (x - 0.2, 0.8, fz + 0.45), (2.6, 1.4, 0.6), "#e23b3b")
            box("cartop", (x - 0.3, 0.8, fz + 0.95), (1.5, 1.2, 0.5), "#e23b3b")
            for dx in (-1.0, 0.8):
                cyl("wheel", (x + dx, 0.05, fz + 0.25), 0.25, 0.2, "#222222", rot=(math.radians(90), 0, 0))
            box("mower", (x + 1.5, 0.2, fz + 0.25), (0.5, 0.6, 0.4), "#3fae49")
            mannequin(x + 1.5, fz, y=-0.9, s=0.9)
        elif kind == "basement":
            box("washer", (x - 1.1, 1.2, fz + 0.5), (0.9, 0.8, 1.0), "#f5f5f5")
            cyl("door", (x - 1.1, 0.78, fz + 0.5), 0.3, 0.05, "#2b5a8a", rot=(math.radians(90), 0, 0))
            box("pipe", (x + 0.5, 1.6, fz + RH - 0.6), (3.0, 0.15, 0.15), "#8a6a4a")
            box("barrel", (x + 1.2, 1.2, fz + 0.45), (0.7, 0.7, 0.9), "#4a6a3a")
            mannequin(x + 0.9, fz, y=-0.5)

        # big number: white face + fat black outline behind it
        nz = z + RH - 0.75
        text(f"num{num}", str(num), (x, -RD / 2 + 0.05, nz), 1.05, "#ffffff", offset=0.0, extrude=0.03)
        text(f"numO{num}", str(num), (x, -RD / 2 + 0.15, nz), 1.05, "#000000", offset=0.07, extrude=0.03)

CUR = None
# outer walls / slabs
HW = COLS * RW
top = (ROWS - 1) * RH
bottom = -RH
box("wallL", (X0 - WALL / 2, 0, (top + bottom) / 2), (WALL, RD, top - bottom), "#f3efe6", bevel=0)
box("wallR", (X0 + HW + WALL / 2, 0, (top + bottom) / 2), (WALL, RD, top - bottom), "#f3efe6", bevel=0)
box("wallMid", (X0 + RW, 0, (top + bottom) / 2), (WALL, RD, top - bottom), "#f3efe6", bevel=0)
for i in range(ROWS + 1):
    zz = bottom + i * RH
    box(f"slab{i}", (0, 0, zz), (HW + 2 * WALL, RD, WALL), "#f3efe6", bevel=0)
# roof (triangular prism)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=HW * 0.78, depth=3.2, location=(0, 0, top + 1.6),
                                rotation=(0, 0, math.radians(45)))
roof = bpy.context.object
roof.scale = (1.0, 0.55, 1.0)
roof.data.materials.append(mat("roof", hexc("#7a2e2e")))
box("chimney", (2.3, 0.6, top + 2.2), (0.6, 0.6, 1.6), "#8a3a2a")

# ground with a cutaway: grass + soil everywhere except the house footprint
GL, GR = X0 - WALL, X0 + HW + WALL
for name, cx, w in (("gL", (GL - 30) / 2, 30 + GL), ("gR", (GR + 30) / 2, 30 - GR)):
    box(name + "grass", (cx, 4, -0.05), (abs(w), 22, 0.1), "#2f6b3a", bevel=0)
    box(name + "soil", (cx, 4, -RH / 2 - 7.1), (abs(w), 22, RH + 14.0), "#5a3d26", bevel=0)
box("gBackGrass", (0, RD / 2 + 9, -0.05), (GR - GL, 18, 0.1), "#2f6b3a", bevel=0)
box("gBackSoil", (0, RD / 2 + 9, -RH / 2 - 0.6), (GR - GL, 18, RH + 1.0), "#5a3d26", bevel=0)
box("gUnder", (0, 0, -RH - 6.6), (GR - GL, RD + 0.2, 13.0), "#4a3220", bevel=0)
# grass lip on the soil cut
box("lipL", ((GL - 30) / 2, -7 + 0.0, -0.05), (30 + GL, 0.01, 0.1), "#2f6b3a", bevel=0)
# stones in the soil
for sx, sz in ((-7.5, -1.2), (-6, -2.6), (6.3, -0.9), (8, -2.2), (-9.5, -2.0), (9.6, -1.4)):
    box("stone", (sx, -6.9, sz), (0.6, 0.3, 0.4), "#7d6a58")

for px, py in ((-9, 4), (9.5, 4.5), (-12, 9), (13, 10), (-6.5, 12)):
    cyl("trunk", (px, py, 0.6), 0.25, 1.2, "#5a3a1a")
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.6, depth=4.0, location=(px, py, 3.1))
    bpy.context.object.data.materials.append(mat("pine", hexc("#1f4a2c")))
sphere("moon", (-9, 40, 30), 2.6, "#fff6d6", emit=4)

# ---------------------------------------------------------------- Nana Grit (giant, behind the house)
bpy.ops.object.empty_add(location=(0, 0, 0))
NANA = bpy.context.object
NANA.name = "NANA"
_nana_parts = []


def nb(*a, **k):
    o = box(*a, **k)
    _nana_parts.append(o)
    return o


def nc(*a, **k):
    o = cyl(*a, **k)
    _nana_parts.append(o)
    return o


skin, purple, plaid, slipper, hair = "#f1c6a3", "#6b3fa0", "#a63a3a", "#ff8fc8", "#e2e2e2"
# legs/skirt are hidden by the house; body + head tower above the roof
nb("n_legL", (-0.6, 0, 1.3), (0.9, 0.9, 2.6), skin)
nb("n_legR", (0.6, 0, 1.3), (0.9, 0.9, 2.6), skin)
nb("n_skirt", (0, 0, 3.4), (3.0, 2.0, 1.8), plaid)
nb("n_body", (0, 0, 5.6), (3.0, 1.9, 2.8), purple)
nb("n_cardiganL", (-0.75, -0.97, 5.6), (1.2, 0.05, 2.6), "#5a3088", bevel=0)
for bz in (6.4, 5.6, 4.8):
    nb("n_button", (0.0, -0.99, bz), (0.22, 0.06, 0.22), "#ffd24a", bevel=0.02)
# left arm reaching forward over the roof, hand gripping the ridge
nb("n_armL", (-2.0, -1.2, 6.2), (0.85, 2.8, 0.85), purple, rot=(math.radians(-20), 0, math.radians(8)))
nb("n_handL", (-2.15, -2.7, 5.7), (0.8, 0.8, 0.8), skin)
# right arm raised high with a giant rolling pin
nb("n_armR", (2.0, -0.2, 7.6), (0.85, 0.85, 2.8), purple, rot=(math.radians(-15), math.radians(25), 0))
nb("n_handR", (2.6, -0.55, 8.9), (0.8, 0.8, 0.8), skin)
nc("pin", (2.6, -0.6, 9.2), 0.42, 4.8, "#c8904e", rot=(0, math.radians(75), 0))
nc("pinH1", (0.25, -0.6, 8.6), 0.18, 1.0, "#8a5a2c", rot=(0, math.radians(75), 0))
nc("pinH2", (4.95, -0.6, 9.8), 0.18, 1.0, "#8a5a2c", rot=(0, math.radians(75), 0))
# head
nb("n_head", (0, -0.1, 8.4), (2.6, 2.3, 2.4), skin, bevel=0.12)
nb("n_hair", (0, 0.1, 9.75), (2.75, 2.4, 0.6), hair)
nb("n_hairL", (-1.3, 0.1, 9.0), (0.3, 2.3, 1.4), hair)
nb("n_hairR", (1.3, 0.1, 9.0), (0.3, 2.3, 1.4), hair)
nb("n_bun1", (0, 0.4, 10.4), (1.2, 1.2, 0.8), hair)
nb("n_bun2", (0, 0.4, 11.0), (0.8, 0.8, 0.55), hair)
for dx in (-0.6, 0.6):
    nc("rim", (dx, -1.27, 8.6), 0.46, 0.12, "#2a2a2a", rot=(math.radians(90), 0, 0))
    o = nc("lens", (dx, -1.33, 8.6), 0.38, 0.06, "#ff6a00", rot=(math.radians(90), 0, 0))
    o.data.materials[0] = mat("lensglow", hexc("#ff6a00"), emit=7)
nb("bridge", (0, -1.3, 8.65), (0.35, 0.08, 0.1), "#2a2a2a", bevel=0)
nb("mouth", (0, -1.27, 7.75), (1.1, 0.06, 0.16), "#6a1a1a", bevel=0)
nb("browL", (-0.6, -1.28, 9.2), (0.75, 0.08, 0.17), "#9a9a9a", rot=(0, math.radians(-18), 0), bevel=0)
nb("browR", (0.6, -1.28, 9.2), (0.75, 0.08, 0.17), "#9a9a9a", rot=(0, math.radians(18), 0), bevel=0)
nb("noseN", (0, -1.32, 8.15), (0.35, 0.25, 0.4), "#e6a983")
for o in _nana_parts:
    o.parent = NANA
NANA.location = (0.6, 5.6, 0.2)
NANA.scale = (1.95, 1.95, 1.95)
bpy.ops.object.light_add(type="POINT", location=(0.6, 0.5, 17.0))
bpy.context.object.data.energy = 900
bpy.context.object.data.color = (1.0, 0.45, 0.1)
# ---------------------------------------------------------------- world / lights / camera
world = bpy.data.worlds.new("night")
scn.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*hexc("#1b2a55"), 1)
bg.inputs["Strength"].default_value = 0.6

bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), math.radians(-20), math.radians(-25)))
sun = bpy.context.object
sun.data.energy = 1.2
sun.data.color = (0.6, 0.7, 1.0)
bpy.ops.object.light_add(type="AREA", location=(0, -14, 8), rotation=(math.radians(70), 0, 0))
fill = bpy.context.object
fill.data.energy = 1800
fill.data.size = 12
fill.data.color = (0.85, 0.9, 1.0)

bpy.ops.object.camera_add(location=(0.3, -34, 9.0))
cam = bpy.context.object
cam.data.lens = 35
target = Vector((0.3, 0, 8.4))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scn.camera = cam

scn.render.resolution_x = 1080
scn.render.resolution_y = 1920
scn.render.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = False
if len(argv) > 2 and argv[2] == "eevee":
    scn.render.engine = "BLENDER_EEVEE"
    scn.eevee.taa_render_samples = SAMPLES
    scn.eevee.use_soft_shadows = True
    scn.eevee.use_gtao = True
    scn.eevee.use_bloom = True
scn.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
scn.view_settings.look = "None"
scn.render.filepath = OUT
if os.environ.get("NANA_STILL", "1") == "1":
    bpy.ops.render.render(write_still=True)
    print("WROTE", OUT)
