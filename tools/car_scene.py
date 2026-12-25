"""Car test scene: 4 lanes, a ramp, 3 breakable walls per lane (wood, brick, concrete).

Imported (exec'd) by car_sim.py and car_render.py. Builds everything and defines:
  CARS   : list of dicts {name, label, proxy(obj), wheels[list], radius}
  DYN    : list of dynamic rigid-body objects (cars + bricks), order is stable
  LANES  : y centre of each lane
"""
import math

import bpy
from mathutils import Matrix, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
MATS = {}


def hexc(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def mat(name, color, emit=0.0, rough=0.55, metal=0.0):
    key = (name, color, emit)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hexc(color), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*hexc(color), 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m
    return m


def box(name, loc, size, color, rot=(0, 0, 0), bevel=0.03, m=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.transform(Matrix.Diagonal((size[0] / 2, size[1] / 2, size[2] / 2, 1)))
    if bevel:
        md = o.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 2
    o.data.materials.append(m or mat(name, color))
    return o


def cyl(name, loc, r, depth, color, rot=(0, 0, 0), verts=20):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=r, depth=depth, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(name, color))
    return o


def rb(o, kind="ACTIVE", mass=1.0, shape="BOX", friction=0.5, bounce=0.05):
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.rigidbody.object_add(type=kind)
    o.rigid_body.mass = mass
    o.rigid_body.collision_shape = shape
    o.rigid_body.friction = friction
    o.rigid_body.restitution = bounce
    o.rigid_body.linear_damping = 0.02
    o.rigid_body.angular_damping = 0.1
    o.select_set(False)


bpy.ops.rigidbody.world_add()
rw = scn.rigidbody_world
rw.substeps_per_frame = 10
rw.solver_iterations = 20

# ------------------------------------------------------------------ track geometry
LANE_W = 4.2
LANES = [-1.5 * LANE_W, -0.5 * LANE_W, 0.5 * LANE_W, 1.5 * LANE_W]
SLOPE = math.radians(22)
RAMP_L = 22.0
RAMP_H = RAMP_L * math.sin(SLOPE)
RAMP_DX = RAMP_L * math.cos(SLOPE)
TRACK_L = 80.0
WALL_X = [12.0, 26.0, 40.0]
TOTAL_W = LANE_W * 4

# ground (grass) + asphalt track
box("grass", (20, 0, -0.55), (400, 400, 1.0), "#5fae4a", bevel=0)
track = box("track", (TRACK_L / 2, 0, -0.05), (TRACK_L, TOTAL_W + 0.4, 0.1), "#3a3d44", bevel=0)
rb(track, "PASSIVE", shape="BOX", friction=0.25)
# ramp
ramp = box("ramp", (-RAMP_DX / 2, 0, RAMP_H / 2 - 0.25), (RAMP_L, TOTAL_W + 0.4, 0.5), "#4a4e57",
           rot=(0, SLOPE, 0), bevel=0)
rb(ramp, "PASSIVE", shape="BOX", friction=0.02)
# ramp support
box("rampbase", (-RAMP_DX / 2 - 2, 0, RAMP_H / 4), (RAMP_DX * 0.55, TOTAL_W, RAMP_H / 2), "#8a8f99", bevel=0)
box("toplatform", (-RAMP_DX - 4, 0, RAMP_H - 0.25), (8, TOTAL_W + 0.4, 0.5), "#4a4e57", bevel=0)
box("toptower", (-RAMP_DX - 4, 0, RAMP_H / 2 - 0.4), (7, TOTAL_W, RAMP_H - 0.6), "#9aa0aa", bevel=0)

# lane dividers (low concrete barriers with hazard stripes) along ramp and track
for i in range(5):
    y = -TOTAL_W / 2 + i * LANE_W
    d = box(f"div{i}", (TRACK_L / 2, y, 0.45), (TRACK_L, 0.3, 0.9), "#d9d9d9", bevel=0.05)
    rb(d, "PASSIVE", friction=0.1)
    dr = box(f"divr{i}", (-RAMP_DX / 2, y, RAMP_H / 2 + 0.45), (RAMP_L, 0.3, 0.9), "#d9d9d9",
             rot=(0, SLOPE, 0), bevel=0.05)
    rb(dr, "PASSIVE", friction=0.1)
    for k in range(0, int(TRACK_L), 4):
        box("stripe", (k + 1, y, 0.92), (2.0, 0.32, 0.06), "#f2c200" if (k // 4) % 2 else "#1a1a1a", bevel=0)
# lane markings
for y in LANES:
    for k in range(2, int(TRACK_L), 6):
        box("mark", (k, y, 0.005), (2.5, 0.18, 0.02), "#f5f5f5", bevel=0)
# finish line
for j in range(16):
    for k in range(2):
        box("fin", (60 + k * 0.6, -TOTAL_W / 2 + (j + 0.5) * TOTAL_W / 16, 0.006), (0.6, TOTAL_W / 16, 0.02),
            "#ffffff" if (j + k) % 2 else "#111111", bevel=0)

# ------------------------------------------------------------------ walls
DYN = []
WALL_TYPES = [
    # name, brick size (x,y,z), layers, mass per brick, colours
    ("WOOD", (0.35, 0.7, 0.3), 1, 8.0, ("#c48a4a", "#a8733a")),
    ("BRICK", (0.5, 0.7, 0.35), 2, 35.0, ("#b5462f", "#9c3a26")),
    ("CONCRETE", (0.6, 1.05, 0.5), 2, 160.0, ("#9aa0a6", "#868c93")),
]
WALL_H = 2.8
for wi, (wname, (bx, by, bz), layers, bm, cols) in enumerate(WALL_TYPES):
    for li, yc in enumerate(LANES):
        inner = LANE_W - 0.4
        ny = int(inner // by)
        nz = int(WALL_H // bz)
        for layer in range(layers):
            for iz in range(nz):
                off = (by / 2) if iz % 2 else 0.0
                for iy in range(ny + (1 if iz % 2 else 0)):
                    y = yc - inner / 2 + by / 2 + iy * by - off
                    w = by - 0.02
                    if y - w / 2 < yc - inner / 2 - 0.01:
                        continue
                    if y + w / 2 > yc + inner / 2 + 0.01:
                        continue
                    x = WALL_X[wi] + layer * (bx + 0.01)
                    o = box(f"{wname}_{li}", (x, y, bz / 2 + iz * bz + 0.001), (bx - 0.01, w, bz - 0.01),
                            cols[(iz + iy) % 2], bevel=0.015)
                    rb(o, "ACTIVE", mass=bm, friction=0.7, bounce=0.0)
                    DYN.append(o)
        # half bricks to close the gaps on odd rows
    # wall sign on the divider
    for li, yc in enumerate(LANES):
        pass

# ------------------------------------------------------------------ cars
CARS = []


def car(name, label, lane, length, width, height, body_col, mass, wheel_r, kind):
    yc = LANES[lane]
    # start on the ramp, nose down-slope
    s = 6.0 if kind != "bus" else 8.5      # distance down from top along the ramp
    sx = -RAMP_DX + (s * math.cos(SLOPE))
    sz = RAMP_H - s * math.sin(SLOPE)
    H = height + wheel_r * 0.9             # proxy height incl. wheels
    n = Vector((math.sin(SLOPE), 0, math.cos(SLOPE)))  # ramp normal
    centre = Vector((sx, yc, sz)) + n * (H / 2 + 0.02)
    bpy.ops.mesh.primitive_cube_add(location=centre, rotation=(0, SLOPE, 0))
    proxy = bpy.context.object
    proxy.name = f"CAR_{name}"
    proxy.data.transform(Matrix.Diagonal((length / 2, width / 2, H / 2, 1)))
    proxy.hide_render = True
    proxy.display_type = "WIRE"
    rb(proxy, "ACTIVE", mass=mass, shape="BOX", friction=0.05, bounce=0.05)
    proxy.rigid_body.kinematic = True      # held until release
    proxy.rigid_body.angular_damping = 0.4
    parts = []
    wheels = []

    def part(o):
        o.parent = proxy
        o.matrix_parent_inverse = proxy.matrix_world.inverted()
        parts.append(o)
        return o

    # build visuals in proxy-local space, then transform
    bpy.context.view_layer.update()
    M = proxy.matrix_world.copy()

    def P(x, y, z):
        return M @ Vector((x, y, z))

    zb = -H / 2 + wheel_r * 0.9            # bottom of body
    if kind == "bus":
        part(box(f"{name}_body", P(0, 0, zb + height / 2), (length, width, height), body_col, rot=(0, SLOPE, 0),
                 bevel=0.12))
        for k in range(6):
            part(box(f"{name}_win", P(-length / 2 + 1.2 + k * 1.3, -width / 2 - 0.01, zb + height * 0.68),
                     (1.0, 0.04, 0.8), "#9fd8ff", rot=(0, SLOPE, 0), bevel=0))
        part(box(f"{name}_wind", P(length / 2 + 0.01, 0, zb + height * 0.65), (0.04, width * 0.85, 1.0), "#9fd8ff",
                 rot=(0, SLOPE, 0), bevel=0))
        part(box(f"{name}_stripe", P(0, -width / 2 - 0.02, zb + height * 0.3), (length * 0.95, 0.04, 0.25),
                 "#222222", rot=(0, SLOPE, 0), bevel=0))
    else:
        part(box(f"{name}_body", P(0, 0, zb + height * 0.28), (length, width, height * 0.56), body_col,
                 rot=(0, SLOPE, 0), bevel=0.1))
        cab_l = length * (0.55 if kind != "truck" else 0.42)
        cab_x = -length * 0.06 if kind != "truck" else -length * 0.18
        part(box(f"{name}_cab", P(cab_x, 0, zb + height * 0.75), (cab_l, width * 0.9, height * 0.44), body_col,
                 rot=(0, SLOPE, 0), bevel=0.1))
        part(box(f"{name}_glass", P(cab_x + cab_l / 2 + 0.01, 0, zb + height * 0.75),
                 (0.04, width * 0.8, height * 0.34), "#9fd8ff", rot=(0, SLOPE, 0), bevel=0))
        part(box(f"{name}_side", P(cab_x, -width * 0.45 - 0.01, zb + height * 0.75),
                 (cab_l * 0.8, 0.04, height * 0.3), "#9fd8ff", rot=(0, SLOPE, 0), bevel=0))
        if kind == "taxi":
            part(box(f"{name}_sign", P(cab_x, 0, zb + height + 0.1), (0.6, 0.35, 0.2), "#ffffff",
                     rot=(0, SLOPE, 0), bevel=0.03))
    for hy in (-width * 0.32, width * 0.32):
        part(box(f"{name}_light", P(length / 2 + 0.01, hy, zb + height * 0.25), (0.05, 0.3, 0.18), "#fff3b0",
                 rot=(0, SLOPE, 0), bevel=0))
    wx = length / 2 - wheel_r * 1.25
    for x in (wx, -wx):
        for y in (-width / 2 + 0.05, width / 2 - 0.05):
            w = cyl(f"{name}_wheel", P(x, y, -H / 2 + wheel_r), wheel_r, 0.35 if kind != "truck" else 0.6,
                    "#1b1b1b", rot=(math.radians(90), SLOPE, 0))
            hub = cyl(f"{name}_hub", P(x, y + (0.18 if y > 0 else -0.18) * (1.7 if kind == "truck" else 1), -H / 2 + wheel_r),
                      wheel_r * 0.45, 0.04, "#c9c9c9", rot=(math.radians(90), SLOPE, 0))
            hub.parent = w
            hub.matrix_parent_inverse = w.matrix_world.inverted()
            part(w)
            wheels.append(w)
    CARS.append({"name": name, "label": label, "proxy": proxy, "wheels": wheels, "radius": wheel_r,
                 "lane": lane})
    DYN.append(proxy)


car("mini", "MINI", 0, 2.8, 1.6, 1.4, "#ffd21f", 900, 0.32, "mini")
car("taxi", "TAXI", 1, 4.4, 1.85, 1.5, "#ff9f1a", 1500, 0.36, "taxi")
car("truck", "MONSTER TRUCK", 2, 4.4, 2.3, 1.7, "#2fbf4a", 3200, 0.75, "truck")
car("bus", "BUS", 3, 9.5, 2.6, 2.9, "#e8402a", 12000, 0.5, "bus")

# ------------------------------------------------------------------ sky / light
world = bpy.data.worlds.new("day")
scn.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*hexc("#5fb4ff"), 1)
bg.inputs["Strength"].default_value = 0.9
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(15), math.radians(-35)))
sun = bpy.context.object
sun.data.energy = 5.0
sun.data.angle = math.radians(3)
# distant hills and stands for scale
for i, (x, y, r, h) in enumerate([(30, 60, 25, 10), (80, 70, 30, 14), (-20, 70, 22, 9), (60, -70, 28, 11)]):
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=r, depth=h, location=(x, y, h / 2 - 0.5))
    bpy.context.object.data.materials.append(mat("hill", "#4f9a44"))
for k in range(6):
    box("stand", (5 + k * 10, 14, 1.2 + 0.0), (9, 3, 2.4), "#6a7fd8" if k % 2 else "#d86a6a", bevel=0.05)
    box("standtop", (5 + k * 10, 15.2, 3.0), (9, 0.6, 1.2), "#eeeeee", bevel=0.02)

bpy.ops.object.camera_add(location=(0, -30, 12))
cam = bpy.context.object
scn.camera = cam
cam.data.lens = 28
cam.data.clip_end = 800

scn.render.resolution_x = 1080
scn.render.resolution_y = 1920
scn.render.engine = "BLENDER_EEVEE"
scn.eevee.taa_render_samples = 6
scn.eevee.use_gtao = True
scn.eevee.use_soft_shadows = True
scn.eevee.shadow_cascade_size = "2048"
scn.view_settings.view_transform = "AgX"
scn.view_settings.look = "AgX - Punchy"

# make sure every object's matrix is evaluated before the rigid-body world initialises
bpy.context.view_layer.update()
scn.frame_set(0)
bpy.context.view_layer.update()
