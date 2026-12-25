"""Animate the Nana house scene for 'Pick a Room. Nana Destroys 6.'

blender -b -P tools/nana_anim.py -- OUTDIR SAMPLES eevee START END MODE
  MODE = json   -> writes OUTDIR/overlay.json (2D room rects per frame), no render
  MODE = frames -> renders OUTDIR/f_####.png for frames START..END
"""
import json
import math
import os
import random
import sys

os.environ["NANA_STILL"] = "0"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "nana_scene.py")).read())

from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
OUTDIR, START, END, MODE = A[0], int(A[3]), int(A[4]), A[5]
FPS = 30
DUR = 30.0
scn.render.fps = FPS
scn.frame_start = 1
scn.frame_end = int(DUR * FPS)
random.seed(7)


def F(t):
    return int(round(t * FPS)) + 1


def key(o, path, t, val, interp=None):
    setattr(o, path, val)
    o.keyframe_insert(path, frame=F(t) if isinstance(t, float) else t)


def set_interp(o, kind):
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = kind


def key_frame(o, path, fr, val):
    setattr(o, path, val)
    o.keyframe_insert(path, frame=fr)


# ------------------------------------------------------------------ timeline
T_RISE0, T_RISE1 = 0.9, 2.3
HITS = [  # (room, impact time)
    (1, 6.4), (5, 8.7), (8, 12.0), (3, 14.3), (7, 16.6), (6, 19.9),
]
T_FEINT = 18.3          # pin hovers over room 4 before swinging to 6
T_SINK0, T_SINK1 = 21.6, 23.0
T_PUSH0, T_PUSH1 = 22.9, 24.4
T_EYES, T_BLINK = 24.4, 25.8
T_BACK0, T_BACK1 = 26.3, 27.1
T_PEEK0, T_PEEK1 = 27.0, 28.2

# ------------------------------------------------------------------ Nana
nana = bpy.data.objects["NANA"]
base_nana = nana.location.copy()
key(nana, "location", 0.0, (base_nana.x, base_nana.y, -26.0))
key(nana, "location", T_RISE0, (base_nana.x, base_nana.y, -26.0))
key(nana, "location", T_RISE1 - 0.25, (base_nana.x, base_nana.y, base_nana.z + 0.9))
key(nana, "location", T_RISE1, base_nana.copy())

lens_mat = bpy.data.materials["lensglow"]
emit = lens_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def kemit(t, v):
    emit.default_value = v
    emit.keyframe_insert("default_value", frame=F(t))


kemit(0.0, 0.0)
kemit(2.05, 0.0)
kemit(2.25, 22.0)
kemit(2.7, 7.0)

# Nana's held pin disappears while the "swing pin" is in play
held = [bpy.data.objects[n] for n in ("pin", "pinH1", "pinH2")]
for o in held:
    s0 = o.scale.copy()
    key(o, "scale", 0.0, s0)
    key(o, "scale", HITS[0][1] - 0.55, s0)
    key(o, "scale", HITS[0][1] - 0.5, (0, 0, 0))
    key(o, "scale", T_SINK0 - 0.3, (0, 0, 0))
    key(o, "scale", T_SINK0 - 0.25, s0)
    set_interp(o, "CONSTANT")

# swing pin (separate object, offscreen when idle)
bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=5.2, vertices=24, location=(30, -3, 20))
spin = bpy.context.object
spin.name = "swingpin"
bpy.ops.object.shade_smooth()
spin.data.materials.append(mat("pinwood", hexc("#c8904e")))
for dz in (-3.2, 3.2):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=1.3, vertices=16, location=(30, -3, 20 + dz))
    h = bpy.context.object
    bpy.ops.object.shade_smooth()
    h.data.materials.append(mat("pinhandle", hexc("#8a5a2c")))
    h.parent = spin
    h.matrix_parent_inverse = spin.matrix_world.inverted()

OFF = (30.0, -3.0, 20.0)
key(spin, "location", 0.0, OFF)
key(spin, "rotation_euler", 0.0, (0, 0, 0))

cam = scn.camera
CAM_DIR = (Vector((0.3, 0, 8.4)) - cam.location).normalized()
BASE_P, BASE_D = Vector((0.3, 0, 8.4)), (Vector((0.3, 0, 8.4)) - cam.location).length


def cam_at(t, p, d, interp_hold=False):
    key(cam, "location", t, p - CAM_DIR * d)


cam_at(0.0, BASE_P, BASE_D)
key(cam, "location", 0.0, cam.location.copy())


def room_c(n):
    return Vector(ROOM_CENTERS[n])


def swing(room, t_imp, feint=False):
    c = room_c(room)
    start = Vector((c.x + 13, -4.0, c.z + 7))
    if feint:
        hover = room_c(4) + Vector((0.6, -2.6, 2.4))
        key(spin, "location", T_FEINT - 0.5, start)
        key(spin, "rotation_euler", T_FEINT - 0.5, (0, math.radians(30), 0))
        key(spin, "location", T_FEINT, hover)
        key(spin, "rotation_euler", T_FEINT, (0, math.radians(70), 0))
        key(spin, "location", t_imp - 0.55, hover + Vector((0.4, 0, 0.6)))
        key(spin, "rotation_euler", t_imp - 0.55, (0, math.radians(60), 0))
    else:
        key(spin, "location", t_imp - 0.5, start)
        key(spin, "rotation_euler", t_imp - 0.5, (0, math.radians(20), 0))
    key(spin, "location", t_imp - 0.12, Vector((c.x + 1.2, -2.6, c.z + 1.6)))
    key(spin, "rotation_euler", t_imp - 0.12, (0, math.radians(70), 0))
    key(spin, "location", t_imp, Vector((c.x, -2.4, c.z - 0.2)))
    key(spin, "rotation_euler", t_imp, (0, math.radians(92), 0))
    key(spin, "location", t_imp + 0.3, Vector((c.x + 2.5, -3.2, c.z + 2.6)))
    key(spin, "rotation_euler", t_imp + 0.3, (0, math.radians(75), 0))
    key(spin, "location", t_imp + 0.7, Vector((c.x + 14, -4.0, c.z + 8)))
    key(spin, "rotation_euler", t_imp + 0.7, (0, math.radians(30), 0))
    key(spin, "location", t_imp + 0.72, OFF)


def make_dust(c, t_imp):
    for i in range(16):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(c.x, -1.0, c.z))
        d = bpy.context.object
        d.data.materials.append(mat("dust", hexc("#bdb5a8")))
        key(d, "scale", 0.0, (0, 0, 0))
        key(d, "scale", t_imp - 0.02, (0, 0, 0))
        v = Vector((random.uniform(-4, 4), random.uniform(-5, -1.5), random.uniform(-1, 4)))
        s = random.uniform(0.25, 0.55)
        f0 = F(t_imp)
        for k in range(0, 22, 3):
            dt = k / FPS
            key_frame(d, "location", f0 + k, Vector((c.x, -1.0, c.z)) + v * dt * (1.0 - dt * 0.6))
            sc = s * (1.0 + dt * 2.0) * max(0.0, 1.0 - dt / 0.75)
            key_frame(d, "scale", f0 + k, (sc, sc, sc))
        key_frame(d, "scale", f0 + 24, (0, 0, 0))
        set_interp(d, "LINEAR")


def destroy(room, t_imp, keep=()):
    c = room_c(room)
    f0 = F(t_imp)
    for o in ROOM_OBJS[room]:
        if o.name.split(".")[0] in keep:
            continue
        loc0, rot0, sc0 = o.location.copy(), o.rotation_euler.copy(), o.scale.copy()
        if not (o.animation_data and o.animation_data.action):
            key_frame(o, "location", 1, loc0)
            key_frame(o, "rotation_euler", 1, rot0)
        key_frame(o, "scale", 1, sc0)
        key_frame(o, "location", f0, loc0)
        key_frame(o, "rotation_euler", f0, rot0)
        key_frame(o, "scale", f0, sc0)
        rel = loc0 - c
        v = Vector((rel.x * 1.8 + random.uniform(-2.5, 2.5), -random.uniform(5, 11), random.uniform(3, 8)))
        w = Vector((random.uniform(-9, 9), random.uniform(-9, 9), random.uniform(-9, 9)))
        steps = int(1.15 * FPS)
        for k in range(2, steps + 1, 2):
            dt = k / FPS
            p = loc0 + v * dt + Vector((0, 0, -16 * dt * dt))
            key_frame(o, "location", f0 + k, p)
            key_frame(o, "rotation_euler", f0 + k, (rot0.x + w.x * dt, rot0.y + w.y * dt, rot0.z + w.z * dt))
            shrink = 1.0 if dt < 0.75 else max(0.0, 1.0 - (dt - 0.75) / 0.4)
            key_frame(o, "scale", f0 + k, sc0 * shrink)
        key_frame(o, "scale", f0 + steps + 2, (0, 0, 0))
        set_interp(o, "LINEAR")
    L = ROOM_LIGHTS[room]
    e0 = L.data.energy
    L.data.energy = e0
    L.data.keyframe_insert("energy", frame=1)
    L.data.keyframe_insert("energy", frame=f0 - 1)
    L.data.energy = 2500
    L.data.keyframe_insert("energy", frame=f0 + 1)
    L.data.energy = 0
    L.data.keyframe_insert("energy", frame=f0 + 10)
    make_dust(c, t_imp)
    # glasses flash
    kemit(t_imp - 0.05, 7.0)
    kemit(t_imp + 0.05, 16.0)
    kemit(t_imp + 0.4, 7.0)


# washer tries to run (room 8)
washer = bpy.data.objects["washer"]
w0 = washer.location.copy()
for i, t in enumerate([x / 10 for x in range(102, 116)]):
    key(washer, "location", t, w0 + Vector((0.08 * i, 0, 0.06 * (i % 2))))
    key(washer, "rotation_euler", t, (0, 0.08 * (1 if i % 2 else -1), 0))
key(washer, "location", 0.0, w0)
key(washer, "rotation_euler", 0.0, (0, 0, 0))

# duck survives the bathroom (room 3)
duck = [bpy.data.objects["duck"], bpy.data.objects["duckhead"]]
for o in duck:
    l0 = o.location.copy()
    t3 = dict(HITS)[3]
    key(o, "location", 0.0, l0)
    key(o, "location", t3, l0)
    key(o, "location", t3 + 0.35, l0 + Vector((0.3, -0.6, -0.6)))
    key(o, "location", t3 + 0.45, l0 + Vector((0.3, -0.6, -0.48)))
    key(o, "location", t3 + 0.55, l0 + Vector((0.3, -0.6, -0.6)))

for room, t_imp in HITS:
    swing(room, t_imp, feint=(room == 6))
    destroy(room, t_imp, keep=("duck", "duckhead") if room == 3 else ())
    # camera: small push toward the room + shake
    c = room_c(room)
    p = BASE_P.lerp(c, 0.22)
    cam_at(t_imp - 0.6, BASE_P.lerp(c, 0.10), BASE_D * 0.97)
    f0 = F(t_imp)
    for k, s in enumerate([0.0, 0.45, -0.38, 0.28, -0.18, 0.1, 0.0]):
        key_frame(cam, "location", f0 + k, p - CAM_DIR * (BASE_D * 0.92) + Vector((s, 0, -s * 0.7)))
    cam_at(t_imp + 0.9, BASE_P.lerp(c, 0.05), BASE_D * 0.98)

# Nana leans toward each target
for room, t_imp in HITS:
    c = room_c(room)
    key(nana, "rotation_euler", t_imp - 0.5, (0, 0, 0))
    key(nana, "rotation_euler", t_imp, (math.radians(-6), math.radians(4 if c.x > 0 else -4), 0))
    key(nana, "rotation_euler", t_imp + 0.5, (0, 0, 0))
key(nana, "rotation_euler", 0.0, (0, 0, 0))

# survivors: Nana sinks
key(nana, "location", T_SINK0, base_nana.copy())
key(nana, "location", T_SINK1, (base_nana.x, base_nana.y, -26.0))
kemit(T_SINK0, 7.0)
kemit(T_SINK1, 0.0)
cam_at(T_SINK0, BASE_P, BASE_D)

# twist: push into room 2, eyes under the bed
c2 = room_c(2)
cam_at(T_PUSH0, BASE_P, BASE_D)
cam_at(T_PUSH1, Vector((c2.x - 0.8, 0, c2.z - 0.9)), 8.0)
cam_at(T_BACK0, Vector((c2.x - 0.8, 0, c2.z - 0.9)), 7.6)
cam_at(T_BACK1, BASE_P, BASE_D)
for n in ("eyeL", "eyeR", "pupL", "pupR"):
    e = bpy.data.objects[n]
    key(e, "scale", 0.0, (0, 0, 0))
    key(e, "scale", T_EYES, (0, 0, 0))
    key(e, "scale", T_EYES + 0.25, (1.6, 1.6, 1.6))
    key(e, "scale", T_BLINK, (1.6, 1.6, 1.6))
    key(e, "scale", T_BLINK + 0.08, (1.6, 1.6, 0.15))
    key(e, "scale", T_BLINK + 0.18, (1.6, 1.6, 1.6))

# Nana peeks back over the roof for the CTA
key(nana, "location", T_PEEK0, (base_nana.x, base_nana.y, -26.0))
key(nana, "location", T_PEEK1, (base_nana.x, base_nana.y, -4.6))
kemit(T_PEEK0 + 0.6, 0.0)
kemit(T_PEEK1, 14.0)
kemit(DUR, 9.0)

# ------------------------------------------------------------------ output
scn.render.image_settings.file_format = "PNG"
os.makedirs(OUTDIR, exist_ok=True)

if MODE == "json":
    res = (scn.render.resolution_x, scn.render.resolution_y)
    frames = []
    for fr in range(1, scn.frame_end + 1):
        scn.frame_set(fr)
        rooms = {}
        for n, (x, y, z) in ROOM_CENTERS.items():
            pts = []
            for dx, dz in ((-RW / 2, -RH / 2 + WALL), (RW / 2, RH / 2)):
                u = world_to_camera_view(scn, cam, Vector((x + dx, -RD / 2, z + dz)))
                pts.append((u.x * res[0], (1 - u.y) * res[1]))
            rooms[n] = [round(pts[0][0], 1), round(pts[1][1], 1), round(pts[1][0], 1), round(pts[0][1], 1)]
        frames.append(rooms)
    json.dump({"fps": FPS, "frames": frames, "hits": HITS}, open(os.path.join(OUTDIR, "overlay.json"), "w"))
    print("WROTE overlay.json", len(frames))
else:
    for fr in range(START, END + 1):
        scn.frame_set(fr)
        scn.render.filepath = os.path.join(OUTDIR, f"f_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
    print("DONE", START, END)
