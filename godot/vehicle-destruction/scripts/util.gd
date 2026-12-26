class_name Util
## Small helpers for procedural geometry. Materials are cached and shared.

static var _materials := {}

static func material(color: Color, rough := 0.6, metal := 0.0, glow := 0.0) -> StandardMaterial3D:
	var key := "%s_%s_%s_%s" % [color.to_html(), rough, metal, glow]
	if not _materials.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_color = color
		m.roughness = rough
		m.metallic = metal
		if glow > 0.0:
			m.emission_enabled = true
			m.emission = color
			m.emission_energy_multiplier = glow
		_materials[key] = m
	return _materials[key]

static func box(parent: Node, size: Vector3, pos: Vector3, color: Color, rough := 0.6) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = material(color, rough)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	parent.add_child(mi)
	return mi

static func cylinder(parent: Node, radius: float, height: float, pos: Vector3, color: Color, top := -1.0) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.bottom_radius = radius
	mesh.top_radius = radius if top < 0.0 else top
	mesh.height = height
	mesh.radial_segments = 20
	mesh.material = material(color, 0.7)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	parent.add_child(mi)
	return mi

static func collision_box(parent: Node, size: Vector3, pos: Vector3) -> CollisionShape3D:
	var shape := BoxShape3D.new()
	shape.size = size
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.position = pos
	parent.add_child(cs)
	return cs

## Photo-scanned (PBR) material from assets/tex/<name>_{diff,nor_gl,arm}.jpg.
static func textured(name: String, scale: float, tint := Color.WHITE, offset := Vector3.ZERO, world := false) -> ORMMaterial3D:
	var key := "tex_%s_%s_%s_%s_%s" % [name, scale, tint.to_html(), offset, world]
	if not _materials.has(key):
		var m := ORMMaterial3D.new()
		m.albedo_texture = load("res://assets/tex/%s_diff.jpg" % name)
		m.albedo_color = tint
		m.orm_texture = load("res://assets/tex/%s_arm.jpg" % name)
		m.normal_enabled = true
		m.normal_texture = load("res://assets/tex/%s_nor_gl.jpg" % name)
		m.uv1_triplanar = true
		m.uv1_world_triplanar = world
		m.uv1_scale = Vector3.ONE * scale
		m.uv1_offset = offset
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		_materials[key] = m
	return _materials[key]

static func textured_box(parent: Node, size: Vector3, pos: Vector3, mat: Material) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	parent.add_child(mi)
	return mi
