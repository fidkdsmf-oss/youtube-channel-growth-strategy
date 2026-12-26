"""Blender: turn downloaded car models into game-ready GLBs.

Each output has: body (with crumple morph targets), glass, wheel_fl/fr/rl/rr.
Front of the vehicle is -Y in Blender (= +Z in Godot), origin at ground centre.
Run: blender -b -P prep.py -- <assets_dir> <out_dir> [ids...]
"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector as V, Matrix, noise

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
ONLY = sys.argv[sys.argv.index("--") + 3:]


def center(o):
    """Bounding-box centre from the vertices (bound_box is stale after mesh.transform)."""
    a = np.empty(len(o.data.vertices) * 3, "f")
    o.data.vertices.foreach_get("co", a)
    a = a.reshape(-1, 3)
    return V((a.min(0) + a.max(0)) / 2)


def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, "glb", name + ".glb"))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name != "Icosphere"]
    for o in meshes:
        o.data = o.data.copy()
        world = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        o.data.transform(world)
        if world.determinant() < 0:
            o.data.flip_normals()
        if o.data.uv_layers:
            o.data.uv_layers[0].name = "UVMap"
    for o in list(bpy.context.scene.objects):
        if o not in meshes:
            bpy.data.objects.remove(o)
    return meshes


def bounds(objs):
    pts = np.array([v.co for o in objs for v in o.data.vertices])
    return V(pts.min(0)), V(pts.max(0))


def remove(objs, pred):
    keep = []
    for o in objs:
        if pred(o):
            bpy.data.objects.remove(o)
        else:
            keep.append(o)
    return keep


def join(objs, name):
    if not objs:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    return o


def loose_parts(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    before = set(bpy.context.scene.objects)
    bpy.ops.mesh.separate(type="LOOSE")
    return [o] + [x for x in bpy.context.scene.objects if x not in before]


def bsdf(mat):
    return mat.node_tree.nodes.get("Principled BSDF") if mat and mat.use_nodes else None


def paint(mat_name, color, metallic=0.55, rough=0.28):
    for m in bpy.data.materials:
        if m.name != mat_name:
            continue
        b = bsdf(m)
        for inp in ("Base Color", "Metallic", "Roughness", "Normal", "Emission Color"):
            for l in list(b.inputs[inp].links):
                m.node_tree.links.remove(l)
        b.inputs["Base Color"].default_value = (*color, 1)
        b.inputs["Metallic"].default_value = metallic
        b.inputs["Roughness"].default_value = rough
        b.inputs["Emission Strength"].default_value = 0.0


def glass_material(mat_name, tint=(0.03, 0.045, 0.06), alpha=0.33):
    for m in bpy.data.materials:
        if m.name != mat_name:
            continue
        b = bsdf(m)
        for inp in ("Base Color", "Alpha", "Roughness"):
            for l in list(b.inputs[inp].links):
                m.node_tree.links.remove(l)
        b.inputs["Base Color"].default_value = (*tint, 1)
        b.inputs["Alpha"].default_value = alpha
        b.inputs["Roughness"].default_value = 0.04
        b.inputs["Metallic"].default_value = 0.35
        m.blend_method = "BLEND"
        m.use_backface_culling = False


def strip_images(names):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in list(m.node_tree.nodes):
            if n.type == "TEX_IMAGE" and n.image and n.image.name in names:
                m.node_tree.nodes.remove(n)
        b = bsdf(m)
        if b and not b.inputs["Emission Color"].links:
            b.inputs["Emission Color"].default_value = (0, 0, 0, 1)


def rotate_z(objs, deg):
    r = Matrix.Rotation(math.radians(deg), 4, "Z")
    for o in objs:
        o.data.transform(r)


def straighten_wheel(wheel, tyre_pts):
    """Turn the wheel about its hub so that the axle is exactly the X axis."""
    c = (tyre_pts.min(0) + tyre_pts.max(0)) / 2
    q = tyre_pts - tyre_pts.mean(0)
    _, vecs = np.linalg.eigh(q.T @ q)
    axle = V(vecs[:, 0])
    if axle.x < 0:
        axle = -axle
    rot = axle.rotation_difference(V((1, 0, 0)))
    if rot.angle < math.radians(50):
        m = Matrix.Translation(V(c)) @ rot.to_matrix().to_4x4() @ Matrix.Translation(-V(c))
        wheel.data.transform(m)


def dims(o):
    lo, hi = bounds([o])
    return hi - lo


def set_origin(o, p):
    o.data.transform(Matrix.Translation(-p))
    o.location = p


def tessellate(o, max_len):
    """Split long edges so that dents bend the panels instead of tearing them."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for _ in range(5):
        edges = [e for e in bm.edges if e.calc_length() > max_len]
        if not edges or len(bm.verts) > 130000:
            break
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data)
    bm.free()


def crumple(body, extra, soft=1.0):
    """Morph targets: crumpled front, crushed roof, dented sides."""
    lo, hi = bounds([body] + extra)
    L, W, H = hi.y - lo.y, hi.x - lo.x, hi.z - lo.z

    def ss(t):
        t = min(max(t, 0.0), 1.0)
        return t * t * (3 - 2 * t)

    def n3(p, f, s):
        return noise.noise(V((p.x * f + s, p.y * f - s, p.z * f + 2 * s)))

    def front(p):
        t = ss((lo.y + 0.30 * L - p.y) / (0.30 * L))
        if t <= 0:
            return p
        a, b, c = n3(p, 3.1, 1.0), n3(p, 4.3, 7.0), n3(p, 7.5, 3.0)
        q = p.copy()
        q.y += t ** 1.6 * min(0.17 * L, 0.95) * (0.75 + 0.7 * a) + t * 0.07 * c
        q.z += math.sin(t * math.pi * 2.6) * 0.09 * H * t * (0.7 + b) if p.z > 0.3 * H else 0.04 * H * t * b
        q.x += (b * 0.16 + c * 0.06) * t * W * 0.5
        q.x *= 1.0 - 0.10 * t * t
        return q

    def roof(p):
        t = ss((p.z - 0.60 * H) / (0.40 * H))
        if t <= 0:
            return p
        a, b = n3(p, 1.9, 11.0), n3(p, 5.2, 5.0)
        q = p.copy()
        q.z -= t * min(0.17 * H, 0.35) * max(0.15, 0.8 + 1.1 * a)
        q.x += t * (0.07 + 0.09 * b)
        q.y += t * 0.08 * b
        return q

    def sides(p):
        t = ss((abs(p.x) - 0.30 * W) / (0.18 * W))
        if t <= 0 or p.z < 0.12 * H:
            return p
        a, b, c = n3(p, 1.6, 4.0), n3(p, 3.8, 9.0), n3(p, 8.0, 2.0)
        q = p.copy()
        depth = max(0.0, a * 1.5 + b * 0.8 + 0.25) * 0.13 * W + c * 0.02
        q.x -= math.copysign(depth * t, p.x)
        q.z += b * 0.05 * t
        return q

    for o in [body] + extra:
        o.shape_key_add(name="Basis", from_mix=False)
        for name, fn in (("front", front), ("roof", roof), ("sides", sides)):
            key = o.shape_key_add(name=name, from_mix=False)
            for i, v in enumerate(o.data.vertices):
                key.data[i].co = v.co.lerp(fn(v.co), soft)


def finish(vid, body_objs, glass_objs, wheel_groups, length, turn=0.0, soft=1.0):
    """wheel_groups: list of (objects, tyre_objects)."""
    everything = body_objs + glass_objs + [o for g in wheel_groups for o in g[0]]
    if turn:
        rotate_z(everything, turn)
    lo, hi = bounds(everything)
    s = length / (hi.y - lo.y)
    m = Matrix.Scale(s, 4) @ Matrix.Translation(V((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    for o in everything:
        o.data.transform(m)

    wheels = []
    for objs, tyres in wheel_groups:
        pts = np.array([v.co for o in tyres for v in o.data.vertices])
        hub = (pts.min(0) + pts.max(0)) / 2
        w = join(objs, "wheel")
        straighten_wheel(w, pts)
        wheels.append((w, V(hub)))
    mid = sum(h.y for _, h in wheels) / len(wheels)
    for w, hub in wheels:
        name = "wheel_" + ("f" if hub.y < mid else "r") + ("l" if hub.x > 0 else "r")
        w.name = name
        w.data.name = name
        set_origin(w, hub)
        print("WHEEL", vid, name, [round(c, 3) for c in hub], "r=%.3f" % (dims(w).z / 2), "w=%.3f" % dims(w).x)

    body = join(body_objs, "body")
    glass = join(glass_objs, "glass")
    if len(body.data.vertices) > 90000:
        mod = body.modifiers.new("d", "DECIMATE")
        mod.ratio = 90000 / len(body.data.vertices)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for o in [body] + ([glass] if glass else []):
        tessellate(o, 0.22 if vid != "bus" else 0.32)
    crumple(body, [glass] if glass else [], soft)
    for mat in bpy.data.materials:
        if mat.blend_method == "BLEND" and not mat.name.startswith(("Glass", "glass", "kaca")):
            mat.blend_method = "OPAQUE"
    lo, hi = bounds([body])
    print("SIZE", vid, [round(c, 3) for c in hi - lo], "verts", len(body.data.vertices))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, vid + ".glb"), export_format="GLB",
                              export_yup=True, export_morph=True, export_morph_normal=True,
                              export_apply=False, export_image_format="JPEG" if vid in ("monster", "super") else "AUTO",
                              export_jpeg_quality=88,
                              export_animations=False, export_cameras=False, export_lights=False)


def quadrant_groups(wheel_objs, tyre_pred):
    """Split wheel meshes into four wheels by the sign of x and y around their centre."""
    cs = [(o, center(o)) for o in wheel_objs]
    mx = (min(c.x for _, c in cs) + max(c.x for _, c in cs)) / 2
    my = (min(c.y for _, c in cs) + max(c.y for _, c in cs)) / 2
    groups = []
    for sx in (1, -1):
        for sy in (1, -1):
            g = [o for o, c in cs if (c.x - mx) * sx > 0 and (c.y - my) * sy > 0]
            tyres = [o for o in g if tyre_pred(o)] or g
            groups.append((g, tyres))
    return groups


def separate_all(objs):
    out = []
    for o in objs:
        out += loose_parts(o)
    return out


def taxi():
    ms = load("66697669")
    ms = remove(ms, lambda o: abs(center(o).x) > 150 or o.name.startswith(("Cube.018", "Cube.022", "Cube.045"))
                or "plate letters" in o.name)
    is_wheel = lambda o: o.name.startswith(("Circle", "Cylinder")) and abs(center(o).x) > 55 and \
        min(abs(center(o).y + 165), abs(center(o).y - 111)) < 36 and center(o).z < 60 and max(dims(o)) < 80
    wheels = [o for o in ms if is_wheel(o)]
    glass = [o for o in ms if "glass" in o.name]
    body = [o for o in ms if o not in wheels and o not in glass]
    paint("main_body", (0.88, 0.50, 0.012), 0.25, 0.22)
    glass_material("glass")
    finish("taxi", body, glass, quadrant_groups(wheels, lambda o: "black" in o.name), 4.8)


def mini():
    ms = load("4a169a5d")
    logo = bpy.data.objects.get("Object_58")
    ms = [o for o in ms if o != logo]
    bpy.data.objects.remove(logo)
    wheels = [o for o in ms if int(o.name.split("_")[1]) <= 46]
    glass = [o for o in ms if o.name in ("Object_70",)]
    body = [o for o in ms if o not in wheels and o not in glass]
    paint("Material.023", (0.03, 0.42, 0.10), 0.65, 0.24)
    glass_material("Material.048", (0.01, 0.016, 0.022), 1.0)
    tyre_mats = ("Material.028", "Material.029")
    finish("mini", body, glass, quadrant_groups(wheels, lambda o: o.data.materials[0].name in tyre_mats), 3.9, turn=90)


def monster():
    ms = load("33098ac9")
    ms = remove(ms, lambda o: (center(o).xy - V((22, -124.5))).length >= 3.5)
    tyre_mesh = bpy.data.objects["Object_18"]
    parts = loose_parts(tyre_mesh)
    body = [o for o in ms if o != tyre_mesh]
    finish("monster", body, [], quadrant_groups(parts, lambda o: True), 5.6, turn=90)


def bus():
    ms = load("fda12812")
    wheel_src = [o for o in ms if o.name in ("hitam_abu-material.004", "putih-material.002")]
    parts = separate_all(wheel_src)
    glass = [o for o in ms if o.name == "kaca-material"]
    body = [o for o in ms if o not in wheel_src and o not in glass]
    ys = sorted({round(center(o).y, 1) for o in parts})
    print("BUS wheel part y positions", ys)
    paint("bodi3", (0.015, 0.14, 0.42), 0.55, 0.26)
    glass_material("kaca", (0.02, 0.05, 0.08), 0.5)
    finish("bus", body, glass, quadrant_groups(parts, lambda o: o.data.materials[0].name == "hitam_abu"), 10.0, soft=0.55)


def super_car():
    ms = load("concept")
    strip_images(("Image_3", "Image_10", "Image_11"))
    ms = remove(ms, lambda o: o.name in ("License Plate", "InteriorSteeringEmblem"))
    wheels = [o for o in ms if o.name.startswith(("Wheel", "Mesh_8", "Mesh_9")) and "BrakePad" not in o.name]
    glass = [o for o in ms if any(m and m.name == "Glass" for m in o.data.materials) and len(o.data.materials) == 1]
    body = [o for o in ms if o not in wheels and o not in glass]
    paint("Paint 1 Carmine", (0.17, 0.012, 0.42), 0.85, 0.24)
    paint("Tireside", (0.012, 0.012, 0.012), 0.0, 0.75)
    paint("Rim1", (0.04, 0.04, 0.045), 0.9, 0.35)
    paint("Rim2", (0.75, 0.76, 0.78), 1.0, 0.18)
    paint("Mirror", (0.8, 0.82, 0.85), 1.0, 0.03)
    paint("Material_2", (0.008, 0.008, 0.008), 0.0, 0.7)
    paint("Hardware", (0.3, 0.3, 0.32), 1.0, 0.4)
    paint("Interior 3 Carmine", (0.32, 0.01, 0.01), 0.0, 0.45)
    paint("Headlight", (0.85, 0.9, 1.0), 0.6, 0.08)
    paint("Brakelight", (0.5, 0.0, 0.0), 0.2, 0.15)
    glass_material("Glass", (0.02, 0.03, 0.045), 0.25)
    tyre = lambda o: any(m and m.name == "Tiretread" for m in o.data.materials)
    finish("super", body, glass, quadrant_groups(wheels, tyre), 4.5)


os.makedirs(OUT, exist_ok=True)
for fn, vid in ((mini, "mini"), (taxi, "taxi"), (monster, "monster"), (bus, "bus"), (super_car, "super")):
    if not ONLY or vid in ONLY:
        fn()
