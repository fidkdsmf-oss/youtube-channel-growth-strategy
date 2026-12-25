"""Simulate the car test and store every dynamic object's transform per step.

blender -b -P tools/car_sim.py -- OUT.npz [SIM_SECONDS] [RELEASE_T]
Simulation runs at 60 steps/s (2 steps per 30 fps video frame -> 2x slow-motion is free).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "car_scene.py")).read())

A = sys.argv[sys.argv.index("--") + 1:]
OUT = A[0]
SIM_S = float(A[1]) if len(A) > 1 else 16.0
REL_T = float(A[2]) if len(A) > 2 else 1.0
SPS = 60
N = int(SIM_S * SPS)
scn.render.fps = SPS
scn.frame_start, scn.frame_end = 1, N
rw.point_cache.frame_start = 1
rw.point_cache.frame_end = N
rel = int(REL_T * SPS) + 1
for c in CARS:
    p = c["proxy"]
    p.rigid_body.kinematic = True
    p.rigid_body.keyframe_insert("kinematic", frame=rel - 1)
    p.rigid_body.kinematic = False
    p.rigid_body.keyframe_insert("kinematic", frame=rel)

names = [o.name for o in DYN]
data = np.zeros((N, len(DYN), 4, 4), dtype=np.float32)
for f in range(1, N + 1):
    scn.frame_set(f)
    for j, o in enumerate(DYN):
        data[f - 1, j] = np.array(o.matrix_world)
    if f % 120 == 0:
        xs = {c["name"]: round(c["proxy"].matrix_world.translation.x, 1) for c in CARS}
        print("t=%.1f" % (f / SPS), xs, flush=True)

np.savez_compressed(OUT, data=data, names=np.array(names), sps=SPS, release=REL_T)
# outcome summary: how far each car got, bricks displaced per wall/lane
for c in CARS:
    j = names.index(c["proxy"].name)
    print("CAR", c["name"], "final x=%.1f" % data[-1, j, 0, 3], "z=%.1f" % data[-1, j, 2, 3])
for wi, w in enumerate(["WOOD", "BRICK", "CONCRETE"]):
    for li in range(4):
        idx = [k for k, n in enumerate(names) if n.startswith(f"{w}_{li}")]
        moved = sum(1 for k in idx if np.linalg.norm(data[-1, k, :3, 3] - data[0, k, :3, 3]) > 0.5)
        print(f"WALL {w} lane {li}: {moved}/{len(idx)} bricks moved")
