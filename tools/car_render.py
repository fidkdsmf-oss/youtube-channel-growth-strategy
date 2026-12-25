"""Render the car test from a stored simulation.

blender -b -P tools/car_render.py -- SIM.npz PLAN.json OUTDIR START END
PLAN.json:
  {"fps": 30, "duration": 30,
   "segments": [[video_t0, video_t1, sim_t0, speed], ...],      # which sim moment each video time shows
   "cams": [[video_t, [x,y,z], [tx,ty,tz], lens], ...]}         # camera keys (linear blend, smoothstep)
   a target may be the string "lead" (= front-most moving car) or "car:NAME".
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "car_scene.py")).read())

A = sys.argv[sys.argv.index("--") + 1:]
SIM, PLAN, OUTDIR, START, END = A[0], A[1], A[2], int(A[3]), int(A[4])
rw.enabled = False
D = np.load(SIM)
data, names, SPS = D["data"], list(D["names"]), int(D["sps"])
NST = data.shape[0]
plan = json.load(open(PLAN))
FPS = plan["fps"]
objs = [bpy.data.objects[n] for n in names]
car_idx = {c["name"]: names.index(c["proxy"].name) for c in CARS}

# wheel spin: integrate forward travel of each car along its own x axis
spin = {}
for c in CARS:
    j = car_idx[c["name"]]
    ang = np.zeros(NST)
    for k in range(1, NST):
        fwd = data[k, j, :3, 0]
        d = data[k, j, :3, 3] - data[k - 1, j, :3, 3]
        ang[k] = ang[k - 1] + float(np.dot(d, fwd)) / c["radius"]
    spin[c["name"]] = ang
wheel_base = {id(w): w.matrix_basis.copy() for c in CARS for w in c["wheels"]}


def sim_t(t):
    for v0, v1, s0, sp in plan["segments"]:
        if v0 <= t < v1:
            return s0 + (t - v0) * sp
    v0, v1, s0, sp = plan["segments"][-1]
    return s0 + (v1 - v0) * sp


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def resolve(p, k):
    if isinstance(p, str):
        if p.startswith("car:"):
            return Vector(data[k, car_idx[p[4:]], :3, 3].tolist())
        if p == "lead":
            best = max(car_idx.values(), key=lambda j: data[k, j, 0, 3])
            return Vector(data[k, best, :3, 3].tolist())
        if p == "pack":
            xs = [data[k, j, 0, 3] for j in car_idx.values()]
            zs = [data[k, j, 2, 3] for j in car_idx.values()]
            return Vector((float(np.mean(xs)), 0.0, float(np.mean(zs))))
    return Vector(p)


def cam_pose(t, k):
    keys = plan["cams"]
    if t <= keys[0][0]:
        a = b = keys[0]
        f = 0.0
    elif t >= keys[-1][0]:
        a = b = keys[-1]
        f = 0.0
    else:
        for i in range(len(keys) - 1):
            if keys[i][0] <= t <= keys[i + 1][0]:
                a, b = keys[i], keys[i + 1]
                f = smooth((t - a[0]) / max(1e-6, b[0] - a[0]))
                break
    ta, tb = resolve(a[2], k), resolve(b[2], k)
    pa, pb = Vector(a[1]), Vector(b[1])
    # positions given relative to target when key has "rel" flag (5th element)
    if len(a) > 4 and a[4] == "rel":
        pa = ta + pa
    if len(b) > 4 and b[4] == "rel":
        pb = tb + pb
    pos = pa.lerp(pb, f)
    tgt = ta.lerp(tb, f)
    lens = a[3] + (b[3] - a[3]) * f
    return pos, tgt, lens


MODE = A[5] if len(A) > 5 else "frames"
from bpy_extras.object_utils import world_to_camera_view
OVL = {}
os.makedirs(OUTDIR, exist_ok=True)
for fr in range(START, END + 1):
    t = (fr - 1) / FPS
    st = sim_t(t)
    k0 = min(NST - 1, max(0, int(math.floor(st * SPS))))
    k1 = min(NST - 1, k0 + 1)
    a = st * SPS - math.floor(st * SPS)
    for j, o in enumerate(objs):
        m0, m1 = data[k0, j], data[k1, j]
        loc = m0[:3, 3] * (1 - a) + m1[:3, 3] * a
        M = Matrix(m0.tolist())
        M.translation = Vector(loc.tolist())
        o.matrix_world = M
    for c in CARS:
        ang = spin[c["name"]][k0] * (1 - a) + spin[c["name"]][k1] * a
        for w in c["wheels"]:
            w.matrix_basis = wheel_base[id(w)] @ Matrix.Rotation(-ang, 4, "Z")
    pos, tgt, lens = cam_pose(t, k0)
    cam.location = pos
    cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    bpy.context.view_layer.update()
    if MODE == "json":
        W, H = scn.render.resolution_x, scn.render.resolution_y
        cur = {}
        for c in CARS:
            p = c["proxy"].matrix_world.translation + Vector((0, 0, 2.2 if c["name"] != "bus" else 2.8))
            v = world_to_camera_view(scn, cam, p)
            cur[c["name"]] = [round(v.x * W, 1), round((1 - v.y) * H, 1), round(v.z, 2)]
        OVL[fr] = {"cars": cur, "sim_t": round(st, 3)}
        continue
    scn.render.filepath = os.path.join(OUTDIR, f"f_{fr:04d}.png")
    bpy.ops.render.render(write_still=True)
if MODE == "json":
    json.dump(OVL, open(os.path.join(OUTDIR, "overlay.json"), "w"))
print("DONE", START, END)
