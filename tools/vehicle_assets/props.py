import bpy, sys, os, math
import numpy as np
from mathutils import Vector as V, Matrix
exec(open("prep.py").read().split("def center(o):")[0].replace('sys.argv[sys.argv.index("--") + 1:][:2]', '("' + os.getcwd() + '", "' + os.getcwd() + '/out_props")').replace('sys.argv[sys.argv.index("--") + 3:]', '[]'))

def run(uid, name, height=None, length=None, turn=0.0, max_verts=9000):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"props/{uid}.glb")
    ms = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name != "Icosphere"]
    for o in ms:
        o.data = o.data.copy()
        w = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Identity(4); o.data.transform(w)
        if o.data.uv_layers: o.data.uv_layers[0].name = "UVMap"
    for o in list(bpy.context.scene.objects):
        if o not in ms: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    o.data.transform(Matrix.Rotation(math.radians(turn), 4, "Z"))
    pts = np.array([v.co for v in o.data.vertices]); lo, hi = pts.min(0), pts.max(0)
    s = height / (hi[2] - lo[2]) if height else length / (hi[1] - lo[1])
    o.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(V((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))))
    if len(o.data.vertices) > max_verts:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = max_verts / len(o.data.vertices)
        bpy.ops.object.modifier_apply(modifier=m.name)
    for mat in o.data.materials:
        if mat and mat.blend_method != "OPAQUE":
            mat.blend_method = "CLIP"; mat.alpha_threshold = 0.45
    print("PROP", name, len(o.data.vertices), [m.name + ":" + m.blend_method for m in o.data.materials if m])
    bpy.ops.export_scene.gltf(filepath=f"out_props/{name}.glb", export_format="GLB", export_animations=False)

os.makedirs("out_props", exist_ok=True)
run("e52769d6", "fir", height=9.0, max_verts=8000)
run("a50a5df3", "spruce", height=11.0, max_verts=8000)
run("d45218a3", "pine", height=10.0, max_verts=8000)
run("f91d3c3c", "birch", height=8.0, max_verts=12000)
run("a3998ee8", "rail", length=4.0, turn=90, max_verts=6000)
run("1cbffb41", "cone", height=0.75)
