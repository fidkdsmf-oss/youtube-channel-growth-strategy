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
