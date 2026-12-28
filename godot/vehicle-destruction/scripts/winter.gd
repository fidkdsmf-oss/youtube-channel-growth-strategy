class_name Winter
## The New Year landscape, all built in code: snowy forests, bushes, rocks, mountains, a village,
## big Christmas trees, banners and a huge "2027" that lights up when the clock gets there.
## Everything repeated is instanced, in slabs along the road so that the camera can skip the rest.

const SLAB := 45.0
const SNOW := Color(0.86, 0.9, 1.0)

static var _cache := {}

static func build(arena: Arena) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 2027
	_forest(arena, rng)
	_undergrowth(arena, rng)
	_mountains(arena, rng)
	_village(arena, rng)
	for at in [Vector3(-16.0, 0, 6.0), Vector3(17.0, 0, arena.finish_z + 14.0)]:
		big_tree(arena, at, 13.0, rng)
	_banners(arena)
	installation(arena, Vector3(0, 2.2, arena.finish_z + 34.0))

# ---------------------------------------------------------------- materials

## Vertex colours, rough, lit: trees, rocks, houses.
static func _painted() -> StandardMaterial3D:
	if not _cache.has("painted"):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.roughness = 0.92
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		_cache["painted"] = m
	return _cache["painted"]

## Fairy lights: each instance twinkles on its own. `power` is shared and can be animated.
static func twinkle(color: Color, power: float) -> ShaderMaterial:
	if not _cache.has("twinkle"):
		var s := Shader.new()
		s.code = """
shader_type spatial;
render_mode unshaded;
uniform vec4 color : source_color;
uniform float power = 3.0;
uniform float speed = 3.0;
varying float phase;
void vertex() { phase = float(INSTANCE_ID) * 2.399; }
void fragment() {
	float k = 0.7 + 0.3 * sin(TIME * speed + phase) + 0.25 * step(0.92, sin(TIME * 1.7 + phase * 3.1));
	ALBEDO = color.rgb * power * k;
}
"""
		_cache["twinkle"] = s
	var m := ShaderMaterial.new()
	m.shader = _cache["twinkle"]
	m.set_shader_parameter("color", color)
	m.set_shader_parameter("power", power)
	return m

# ---------------------------------------------------------------- mesh pieces

static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, ca: Color, cb: Color, cc: Color) -> void:
	var normal := (c - a).cross(b - a).normalized()
	for pair in [[a, ca], [b, cb], [c, cc]]:
		st.set_normal(normal)
		st.set_color(pair[1])
		st.add_vertex(pair[0])

static func _finish(st: SurfaceTool) -> ArrayMesh:
	st.set_material(_painted())
	return st.commit()

static func _start() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	return st

## A pine of height 1: rings of drooping branches, each with snow lying on top.
static func _pine(rng: RandomNumberGenerator, tiers: int, branches: int, detail: bool) -> ArrayMesh:
	var st := _start()
	var bark := Color(0.09, 0.055, 0.035)
	for i in 5:
		var a := TAU * i / 5.0
		var b := TAU * (i + 1) / 5.0
		var r := 0.028
		_tri(st, Vector3(cos(a) * r, 0, sin(a) * r), Vector3(cos(b) * r, 0, sin(b) * r), Vector3(0, 0.62, 0), bark, bark, bark)
	var width := rng.randf_range(0.2, 0.3)
	for t in tiers:
		var k := float(t) / tiers
		var y := lerpf(0.14, 0.93, k)
		var reach := width * (1.0 - k * 0.86) * rng.randf_range(0.88, 1.12)
		var green := Color(0.025, 0.1, 0.07).lerp(Color(0.07, 0.19, 0.12), k + rng.randf_range(-0.1, 0.1))
		var turn := rng.randf() * TAU
		var rise := 0.8 / tiers
		for i in branches:
			var a := turn + TAU * i / branches + rng.randf_range(-0.2, 0.2)
			var out := Vector3(cos(a), 0, sin(a))
			var across := Vector3(-out.z, 0, out.x) * reach * (PI / branches) * 1.25
			var root := Vector3(0, y + rise * 1.25, 0)
			var tip := out * reach * rng.randf_range(0.85, 1.15) + Vector3(0, y - rise * rng.randf_range(0.0, 0.5), 0)
			var left := out * reach * 0.6 + across + Vector3(0, y + rise * 0.1, 0)
			var right := out * reach * 0.6 - across + Vector3(0, y + rise * 0.1, 0)
			_tri(st, root, left, tip, green.darkened(0.35), green, green.lightened(0.08))
			_tri(st, root, tip, right, green.darkened(0.35), green.lightened(0.08), green)
			if detail:
				var lift := Vector3(0, rise * 0.17, 0)
				var snow := SNOW.darkened(rng.randf_range(0.0, 0.18))
				_tri(st, root + lift, root.lerp(left, 0.8) + lift, root.lerp(tip, 0.82) + lift, snow, snow, snow)
				_tri(st, root + lift, root.lerp(tip, 0.82) + lift, root.lerp(right, 0.8) + lift, snow, snow, snow)
			elif i % 2 == 0:
				_tri(st, root + Vector3(0, 0.01, 0), root.lerp(left, 0.7), root.lerp(tip, 0.7), SNOW, SNOW, SNOW)
	var top := Vector3(0, 1.02, 0)
	for i in 4:
		var a := TAU * i / 4.0
		var b := TAU * (i + 1) / 4.0
		_tri(st, Vector3(cos(a), 0, sin(a)) * 0.035 + Vector3(0, 0.9, 0), Vector3(cos(b), 0, sin(b)) * 0.035 + Vector3(0, 0.9, 0),
			top, SNOW.darkened(0.3), SNOW.darkened(0.3), SNOW)
	return _finish(st)

## A lumpy half ball: bushes (dark below, snow above), rocks and snow drifts.
static func _lump(rng: RandomNumberGenerator, low: Color, high: Color, rough: float) -> ArrayMesh:
	var st := _start()
	var rings := 4
	var seg := 8
	var rows := []
	for r in rings + 1:
		var row := []
		var up := float(r) / rings * PI * 0.5
		for i in seg:
			var a := TAU * i / seg
			var k := 1.0 + rng.randf_range(-rough, rough)
			row.append(Vector3(cos(a) * cos(up) * k, sin(up) * k, sin(a) * cos(up) * k))
		rows.append(row)
	for r in rings:
		for i in seg:
			var j := (i + 1) % seg
			var c0 := low.lerp(high, smoothstep(0.2, 0.75, float(r) / rings))
			var c1 := low.lerp(high, smoothstep(0.2, 0.75, float(r + 1) / rings))
			_tri(st, rows[r][i], rows[r][j], rows[r + 1][j], c0, c0, c1)
			_tri(st, rows[r][i], rows[r + 1][j], rows[r + 1][i], c0, c1, c1)
	return _finish(st)

static func _box_into(st: SurfaceTool, at: Vector3, size: Vector3, color: Color) -> void:
	var h := size / 2.0
	var p := func(x: float, y: float, z: float) -> Vector3: return at + Vector3(x * h.x, y * h.y, z * h.z)
	for f in [[[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1]], [[1, -1, 1], [-1, -1, 1], [-1, 1, 1], [1, 1, 1]],
			[[-1, -1, 1], [-1, -1, -1], [-1, 1, -1], [-1, 1, 1]], [[1, -1, -1], [1, -1, 1], [1, 1, 1], [1, 1, -1]],
			[[-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]]]:
		var v: Array = f.map(func(c): return p.call(c[0], c[1], c[2]))
		_tri(st, v[0], v[1], v[2], color, color, color)
		_tri(st, v[0], v[2], v[3], color, color, color)

# ---------------------------------------------------------------- instancing

## One MultiMesh per slab of road, so what is behind the camera is not drawn.
static func _instance(parent: Node3D, mesh: Mesh, transforms: Array, shadows := false, material: Material = null) -> void:
	var slabs := {}
	for t in transforms:
		var k := int(floor(t.origin.z / SLAB))
		if not slabs.has(k):
			slabs[k] = []
		slabs[k].append(t)
	for k in slabs:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mesh
		mm.instance_count = slabs[k].size()
		for i in slabs[k].size():
			mm.set_instance_transform(i, slabs[k][i])
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		node.material_override = material
		if not shadows:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(node)

static func _place(x: float, z: float, scale: Vector3, rng: RandomNumberGenerator, y := -0.05) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(scale), Vector3(x, y, z))

## houses and the two big trees need clear ground
static func _village_spots(arena: Arena) -> Array:
	var spots := []
	var z := -20.0
	var i := 0
	while z < arena.finish_z + 60.0:
		spots.append(Vector3((-1.0 if i % 2 == 0 else 1.0) * 24.0, 0, z))
		z += 34.0
		i += 1
	return spots

static func _free(arena: Arena, x: float, z: float) -> bool:
	if absf(z - 6.0) < 6.0 and x < -11.0 and x > -22.0:
		return false
	if absf(z - arena.finish_z - 14.0) < 6.0 and x > 12.0 and x < 23.0:
		return false
	if absf(x) < 19.0 and z > arena.finish_z + 22.0 and z < arena.finish_z + 46.0:
		return false  # the view of the 2027
	for s in _village_spots(arena):
		if absf(x - s.x) < 7.0 and absf(z - s.z) < 9.0:
			return false
	return true

static func _forest(arena: Arena, rng: RandomNumberGenerator) -> void:
	var near: Array = []
	var far: Array = []
	for i in 5:
		near.append(_pine(rng, 7 + i % 3, 9 + i % 2, true))
	for i in 3:
		far.append(_pine(rng, 4 + i % 2, 6, false))
	var near_list := [[], [], [], [], []]
	var far_list := [[], [], []]
	var from := -70.0
	var to := arena.finish_z + 110.0
	for side in [-1.0, 1.0]:
		var z := from
		while z < to:
			# three staggered rows close to the road, a random crowd behind them
			for i in 4:
				var x: float = side * (rng.randf_range(10.8, 14.5) + i * 4.2)
				var zz := z + rng.randf_range(-1.8, 1.8)
				if rng.randf() < 0.82 and _free(arena, x, zz) and not (arena.over_gap(zz, 3.0) and absf(x) < 15.0):
					var h := rng.randf_range(3.2, 8.5) if i > 0 else rng.randf_range(2.4, 6.0)
					var w := h * rng.randf_range(0.85, 1.25)
					near_list[rng.randi() % 5].append(_place(x, zz, Vector3(w, h, w), rng))
			for i in 9:
				var x: float = side * rng.randf_range(27.0, 90.0)
				var zz := z + rng.randf_range(-2.0, 2.0)
				if _free(arena, x, zz):
					var h := rng.randf_range(4.0, 10.0)
					far_list[rng.randi() % 3].append(_place(x, zz, Vector3(h * 1.1, h, h * 1.1), rng))
			z += 3.6
	for i in 700:  # the tree lines that close both ends of the road
		var x := rng.randf_range(-90.0, 90.0)
		var z: float = arena.finish_z + rng.randf_range(62.0, 130.0) if i % 3 else rng.randf_range(-130.0, -72.0)
		var h := rng.randf_range(4.0, 10.0)
		far_list[rng.randi() % 3].append(_place(x, z, Vector3(h * 1.1, h, h * 1.1), rng))
	var total := 0
	for i in 5:
		_instance(arena, near[i], near_list[i])
		total += near_list[i].size()
	for i in 3:
		_instance(arena, far[i], far_list[i])
		total += far_list[i].size()
	arena.set_meta("trees", total)

static func _undergrowth(arena: Arena, rng: RandomNumberGenerator) -> void:
	var bush := _lump(rng, Color(0.04, 0.11, 0.08), SNOW, 0.28)
	var rock := _lump(rng, Color(0.13, 0.13, 0.16), SNOW.darkened(0.12), 0.38)
	var drift := _lump(rng, SNOW.darkened(0.2), SNOW, 0.15)
	var bushes := []
	var rocks := []
	var drifts := []
	for side in [-1.0, 1.0]:
		var z := -40.0
		while z < arena.finish_z + 80.0:
			if not arena.over_gap(z, 3.0):
				var s := rng.randf_range(0.35, 0.8)
				bushes.append(_place(side * rng.randf_range(8.6, 10.6), z + rng.randf_range(-1, 1), Vector3(s, s * 0.9, s), rng))
				if rng.randf() < 0.45:
					var r := rng.randf_range(0.3, 0.9)
					rocks.append(_place(side * rng.randf_range(9.0, 19.0), z + rng.randf_range(-2, 2), Vector3(r, r * 0.7, r * 1.2), rng))
				var d := rng.randf_range(0.8, 1.6)
				drifts.append(_place(side * rng.randf_range(8.0, 8.8), z + 1.4, Vector3(d * 0.8, d * 0.2, d * 1.5), rng))
			z += 2.8
	_instance(arena, bush, bushes)
	_instance(arena, rock, rocks)
	_instance(arena, drift, drifts)

## Two rings of jagged silhouettes far behind the forest, with pale summits.
static func _mountains(arena: Arena, rng: RandomNumberGenerator) -> void:
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
void fragment() { ALBEDO = COLOR.rgb; }
"""
	var mat := ShaderMaterial.new()
	mat.shader = shader
	var centre := Vector3(0, 0, arena.finish_z * 0.5)
	for ring in 2:
		var st := _start()
		var radius := 320.0 + ring * 90.0
		var base := Color(0.012, 0.022, 0.055).lerp(Color(0.022, 0.04, 0.095), ring)
		var peak := Color(0.13, 0.19, 0.34).lerp(Color(0.085, 0.13, 0.26), ring)
		var seg := 72
		var heights := []
		for i in seg:
			heights.append(rng.randf_range(16.0, 30.0) + ring * 16.0 + (rng.randf_range(8.0, 22.0) if i % 2 == 0 else 0.0))
		for i in seg:
			var a := TAU * i / seg
			var b := TAU * (i + 1) / seg
			var la := centre + Vector3(cos(a), 0, sin(a)) * radius + Vector3(0, -4, 0)
			var lb := centre + Vector3(cos(b), 0, sin(b)) * radius + Vector3(0, -4, 0)
			var ha := Vector3(la.x, heights[i], la.z)
			var hb := Vector3(lb.x, heights[(i + 1) % seg], lb.z)
			var ca := base.lerp(peak, clampf((ha.y - 20.0) / 40.0, 0.0, 1.0))
			var cb := base.lerp(peak, clampf((hb.y - 20.0) / 40.0, 0.0, 1.0))
			_tri(st, la, lb, hb, base, base, cb)
			_tri(st, la, hb, ha, base, cb, ca)
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		arena.add_child(mi)

static func _house(rng: RandomNumberGenerator, wall: Color) -> ArrayMesh:
	var st := _start()
	_box_into(st, Vector3(0, 1.3, 0), Vector3(4.2, 2.6, 3.4), wall)
	var snow := SNOW
	var under := SNOW.darkened(0.35)
	var ridge_a := Vector3(-2.5, 4.3, 0)
	var ridge_b := Vector3(2.5, 4.3, 0)
	for side in [-1.0, 1.0]:
		var a := Vector3(-2.5, 2.45, side * 2.1)
		var b := Vector3(2.5, 2.45, side * 2.1)
		_tri(st, a, b, ridge_b, under, under, snow)
		_tri(st, a, ridge_b, ridge_a, under, snow, snow)
	for x in [-2.1, 2.1]:  # gables
		_tri(st, Vector3(x, 2.6, -1.7), Vector3(x, 2.6, 1.7), Vector3(x, 4.1, 0), wall, wall, wall)
	_box_into(st, Vector3(1.3, 4.1, -0.6), Vector3(0.45, 1.2, 0.45), Color(0.18, 0.08, 0.06))
	_box_into(st, Vector3(-1.0, 0.75, 1.72), Vector3(0.8, 1.5, 0.06), Color(0.16, 0.07, 0.04))
	_box_into(st, Vector3(-1.0, 0.75, -1.72), Vector3(0.8, 1.5, 0.06), Color(0.16, 0.07, 0.04))
	return _finish(st)

static func _village(arena: Arena, rng: RandomNumberGenerator) -> void:
	var walls := [Color(0.24, 0.1, 0.07), Color(0.2, 0.17, 0.11), Color(0.09, 0.13, 0.22), Color(0.2, 0.07, 0.09)]
	var houses := []
	var lists := []
	for c in walls:
		houses.append(_house(rng, c))
		lists.append([])
	var glass := BoxMesh.new()
	glass.size = Vector3(0.62, 0.7, 0.07)
	var bulb := SphereMesh.new()
	bulb.radius = 0.09
	bulb.height = 0.18
	bulb.radial_segments = 6
	bulb.rings = 3
	var windows := []
	var trim := []
	var i := 0
	for spot in _village_spots(arena):
		var inward := -signf(spot.x)
		for h in 3:
			var at: Vector3 = spot + Vector3(rng.randf_range(-1.5, 1.5) + (h % 2) * 4.0 * -inward, -0.05, (h - 1) * 6.0)
			if arena.over_gap(at.z, 4.0) and absf(at.x) < 18.0:
				continue
			var basis := Basis(Vector3.UP, inward * PI / 2.0 + rng.randf_range(-0.2, 0.2))
			var t := Transform3D(basis, at)
			lists[(i + h) % 4].append(t)
			for x in [0.2, 1.3]:
				windows.append(t * Transform3D(Basis.IDENTITY, Vector3(x, 1.35, 1.74)))
				windows.append(t * Transform3D(Basis.IDENTITY, Vector3(x, 1.35, -1.74)))
			for k in 14:  # lights along the eaves
				trim.append(t * Transform3D(Basis.IDENTITY, Vector3(-2.4 + k * 0.37, 2.5 - absf(sin(k * 0.9)) * 0.12, 2.12)))
		if i % 2 == 0:
			Holiday._lamp(arena, spot + Vector3(inward * 5.5, 2.2, 0), Holiday.WARM, 2.2, 12.0)
		i += 1
	for k in 4:
		_instance(arena, houses[k], lists[k])
	_instance(arena, glass, windows, false, twinkle(Color(1.0, 0.68, 0.28), 1.7))
	(arena.get_child(-1) as MultiMeshInstance3D).material_override.set_shader_parameter("speed", 0.4)
	_instance(arena, bulb, trim, false, twinkle(Color("ffd070"), 2.6))

## A tall decorated tree with animated lights in five colours and a star.
static func big_tree(arena: Arena, at: Vector3, height: float, rng: RandomNumberGenerator) -> void:
	var tree := MeshInstance3D.new()
	tree.mesh = _pine(rng, 13, 12, true)
	tree.position = at
	tree.scale = Vector3(height * 0.95, height, height * 0.95)
	arena.add_child(tree)
	var bulb := SphereMesh.new()
	bulb.radius = 0.13
	bulb.height = 0.26
	bulb.radial_segments = 6
	bulb.rings = 3
	var lists := [[], [], [], [], []]
	for i in 320:
		var k := i / 320.0
		var angle := k * TAU * 11.0 + rng.randf_range(-0.2, 0.2)
		var r := height * 0.25 * (1.0 - k) + 0.2
		lists[i % 5].append(Transform3D(Basis.IDENTITY, at + Vector3(cos(angle) * r, height * (0.13 + 0.82 * k), sin(angle) * r)))
	for c in 5:
		_instance(arena, bulb, lists[c], false, twinkle(Holiday.COLORS[c], 3.4))
	var star := MeshInstance3D.new()
	var ball := SphereMesh.new()
	ball.radius = 0.55
	ball.height = 1.1
	star.mesh = ball
	star.material_override = Util.material(Color("ffe27a"), 0.4, 0.0, 5.0)
	star.position = at + Vector3(0, height * 1.04, 0)
	arena.add_child(star)
	Holiday._lamp(arena, at + Vector3(0, height * 0.45, -3.5 if at.z < 40.0 else -4.0), Holiday.WARM, 3.0, 14.0)

static func _banners(arena: Arena) -> void:
	var texts := ["HAPPY\nNEW YEAR", "2027", "NEW YEAR\nRACE", "MAKE A\nWISH"]
	var z := 12.0
	var i := 0
	while z < arena.finish_z + 20.0:
		var side := 1.0 if i % 2 == 0 else -1.0
		if not arena.over_gap(z, 2.0):
			var x := side * 9.6
			Util.cylinder(arena, 0.07, 4.6, Vector3(x, 2.3, z), Color(0.08, 0.08, 0.1))
			Util.box(arena, Vector3(2.1, 2.5, 0.06), Vector3(x, 3.3, z), Color(0.35, 0.02, 0.04), 0.8)
			Util.box(arena, Vector3(2.25, 0.12, 0.1), Vector3(x, 4.6, z), Color(0.95, 0.72, 0.2), 0.3)
			var label := Label3D.new()
			label.text = texts[i % texts.size()]
			label.font_size = 96
			label.pixel_size = 0.0038 if i % texts.size() != 1 else 0.0062
			label.modulate = Color(1.0, 0.86, 0.45)
			label.outline_size = 0
			label.position = Vector3(x, 3.3, z - 0.05)
			label.rotation.y = PI
			arena.add_child(label)
		z += 27.0
		i += 1

## "2027" written with big bulbs, on a frame. Dim until light_up().
static func installation(arena: Arena, at: Vector3) -> void:
	var glyphs := {
		"2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
		"0": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
		"7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
	}
	var bulb := SphereMesh.new()
	bulb.radius = 0.27
	bulb.height = 0.54
	bulb.radial_segments = 8
	bulb.rings = 4
	var list := []
	var step := 0.56
	var year := "2027"
	for d in year.length():
		var rows: Array = glyphs[year[d]]
		var left := (1.5 - d) * step * 6.4 + step * 2.0  # +x is the viewer's left
		for r in 7:
			for c in 5:
				if rows[r][c] == "1":
					var p := at + Vector3(left - c * step, (6 - r) * step * 1.5 + 0.6, 0)
					list.append(Transform3D(Basis.IDENTITY, p))
					for extra in [Vector3(-step * 0.5, 0, 0), Vector3(0, -step * 0.75, 0)]:  # join the dots into strokes
						var joins: bool = (extra.x != 0.0 and c < 4 and rows[r][c + 1] == "1") or (extra.y != 0.0 and r < 6 and rows[r + 1][c] == "1")
						if joins:
							list.append(Transform3D(Basis.IDENTITY, p + extra))
	var mat := twinkle(Color(1.0, 0.66, 0.2), 1.15)
	_instance(arena, bulb, list, false, mat)
	Util.box(arena, Vector3(17.0, 0.3, 0.5), at + Vector3(0, 0.1, 0.4), Color(0.05, 0.06, 0.09))
	for x in [-8.3, 0.0, 8.3]:
		Util.box(arena, Vector3(0.3, at.y, 0.3), Vector3(x, at.y / 2.0, at.z + 0.4), Color(0.05, 0.06, 0.09))
	arena.set_meta("year_material", mat)
	arena.set_meta("year_at", at)

## midnight: the sign blazes
static func light_up(arena: Arena) -> void:
	if not arena.has_meta("year_material"):
		return
	var mat: ShaderMaterial = arena.get_meta("year_material")
	arena.create_tween().set_speed_scale(1.0 / maxf(Engine.time_scale, 0.05)).tween_method(
		func(v: float): mat.set_shader_parameter("power", v), 1.15, 3.8, 0.5)
	var at: Vector3 = arena.get_meta("year_at")
	for x in [-6.0, 6.0]:
		Holiday._lamp(arena, at + Vector3(x, 3.0, -3.0), Color(1.0, 0.7, 0.25), 4.0, 16.0)
