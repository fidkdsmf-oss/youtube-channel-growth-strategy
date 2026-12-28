class_name Holiday
## The New Year night look (--theme=holiday): starry sky, snow, strings of coloured lights,
## lit fir trees, gift boxes, headlights and fireworks. Everything is built in code.

const COLORS: Array[Color] = [Color("ff3b30"), Color("34e06a"), Color("2f8bff"), Color("ffc21a"), Color("ff4fd8")]
const WARM := Color(1.0, 0.72, 0.38)

const SKY := """
shader_type sky;
float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
void sky() {
	float up = clamp(EYEDIR.y, 0.0, 1.0);
	vec3 col = mix(vec3(0.045, 0.075, 0.17), vec3(0.004, 0.008, 0.03), pow(up, 0.5));
	vec3 cell = floor(EYEDIR * 170.0);
	float dot_shape = smoothstep(0.34, 0.1, length(fract(EYEDIR * 170.0) - 0.5));
	col += vec3(step(0.993, hash(cell)) * hash(cell + 7.0) * 2.2 * dot_shape) * smoothstep(0.02, 0.15, up);
	COLOR = col;
}
"""

static func environment(parent: Node3D) -> void:
	var shader := Shader.new()
	shader.code = SKY
	var sky_mat := ShaderMaterial.new()
	sky_mat.shader = shader
	var sky := Sky.new()
	sky.sky_material = sky_mat
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.34, 0.45, 0.75)
	env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 1.6
	env.ssao_enabled = true
	env.ssr_enabled = true
	env.ssr_max_steps = 32
	env.glow_enabled = true
	env.glow_intensity = 0.65
	env.glow_bloom = 0.03
	env.glow_hdr_threshold = 1.1
	env.ssao_radius = 1.1
	env.ssao_intensity = 2.4
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.07
	env.adjustment_saturation = 0.98
	env.fog_enabled = true
	env.fog_light_color = Color(0.05, 0.08, 0.18)
	env.fog_density = 0.0042
	env.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = env
	parent.add_child(we)
	var moon := DirectionalLight3D.new()
	moon.light_energy = 0.55
	moon.light_color = Color(0.6, 0.72, 1.0)
	moon.shadow_enabled = true
	moon.directional_shadow_max_distance = 60.0
	parent.add_child(moon)
	moon.look_at_from_position(Vector3.ZERO, Vector3(-0.3, -0.75, 0.55), Vector3.UP)

static func _glowing(mesh: Mesh, color: Color, energy: float) -> Mesh:
	mesh.surface_set_material(0, Util.material(color, 0.4, 0.0, energy))
	return mesh

static func _ball(radius: float) -> SphereMesh:
	var m := SphereMesh.new()
	m.radius = radius
	m.height = radius * 2.0
	m.radial_segments = 8
	m.rings = 4
	return m

static func _batch(parent: Node3D, mesh: Mesh, points: Array) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = points.size()
	for i in points.size():
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, points[i]))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)

static func _lamp(parent: Node3D, pos: Vector3, color: Color, energy: float, reach: float) -> void:
	var light := OmniLight3D.new()
	light.position = pos
	light.light_color = color
	light.light_energy = energy
	light.omni_range = reach
	light.distance_fade_enabled = true
	light.distance_fade_begin = 70.0
	light.distance_fade_length = 20.0
	parent.add_child(light)

## Light strings, decorated firs, gifts and snowdrifts along the road. Nothing crosses above it,
## so the car is never hidden.
static func decorate(arena: Arena) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	var bulbs := []
	for i in COLORS.size():
		bulbs.append([])
	var half := Arena.TRACK_WIDTH / 2.0
	var post := Util.material(Color(0.05, 0.06, 0.07), 0.6, 0.5)
	for side in [-1.0, 1.0]:
		var x: float = side * (half + 2.0)
		var z := -30.0
		var n := 0
		var colour := 0
		while z < arena.finish_z + 55.0:
			if not arena.over_gap(z, 1.0):
				Util.textured_box(arena, Vector3(0.12, 2.5, 0.12), Vector3(x, 1.25, z), post)
				var span := 0
				while span < 12 and not arena.over_gap(z + span * 0.5, 0.5):
					var k := span / 12.0
					bulbs[colour % COLORS.size()].append(Vector3(x, 2.45 - sin(k * PI) * 0.55, z + span * 0.5))
					colour += 1
					span += 1
				if n % 2 == int(side > 0.0):
					_lamp(arena, Vector3(side * (half + 0.9), 2.6, z), COLORS[(n / 2 + int(side + 1.0)) % COLORS.size()], 1.7, 9.0)
			z += 6.0
			n += 1
	# decorated firs close to the road
	var scene: Node = load("res://assets/props/fir.glb").instantiate()
	var fir: Mesh = (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	scene.free()
	var star := _glowing(_ball(0.28), Color("ffe27a"), 5.0)
	var stars := []
	var z := -18.0
	var index := 0
	while z < arena.finish_z + 45.0:
		for side in [-1.0, 1.0]:
			var at := Vector3(side * (half + 5.2 + rng.randf_range(-0.3, 0.6)), 0, z + (6.0 if side > 0.0 else 0.0))
			if arena.over_gap(at.z, 2.5):
				continue
			var tree := MeshInstance3D.new()
			tree.mesh = fir
			arena.add_child(tree)
			var box := fir.get_aabb()
			var height := 5.2
			var size := height / box.size.y
			tree.scale = Vector3.ONE * size
			tree.position = at - Vector3(0, box.position.y * size, 0)
			var radius := maxf(box.size.x, box.size.z) * size * 0.5
			for i in 44:  # a spiral of bulbs from the bottom branches to the tip
				var k := i / 44.0
				var angle := k * TAU * 4.5
				var r := radius * (1.0 - k) * 0.95 + 0.08
				bulbs[(i + index) % COLORS.size()].append(at + Vector3(cos(angle) * r, 0.7 + k * (height - 0.9), sin(angle) * r))
			stars.append(at + Vector3(0, height + 0.15, 0))
			if index % 2 == 0:
				_lamp(arena, at + Vector3(-side * 2.0, 1.6, 0), WARM, 1.4, 7.0)
			for g in 3:  # gifts under the tree
				var s := rng.randf_range(0.45, 0.8)
				var pos := at + Vector3(-side * rng.randf_range(1.6, 2.2), s / 2.0, rng.randf_range(-1.5, 1.5))
				var c := COLORS[(index + g) % COLORS.size()]
				Util.box(arena, Vector3(s, s, s), pos, c.darkened(0.25), 0.45)
				Util.box(arena, Vector3(s * 0.16, s * 1.04, s * 1.04), pos, Color(0.95, 0.85, 0.45), 0.3)
				Util.box(arena, Vector3(s * 1.04, s * 1.04, s * 0.16), pos, Color(0.95, 0.85, 0.45), 0.3)
			index += 1
		z += 12.0
	for i in COLORS.size():
		var bulb_mesh := _ball(0.085)
		bulb_mesh.material = Winter.twinkle(COLORS[i], 3.6)
		_batch(arena, bulb_mesh, bulbs[i])
	_batch(arena, star, stars)
	Winter.build(arena)

## Snow falling in a box that the caller keeps around the camera.
static func snow() -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 900
	p.lifetime = 4.0
	p.preprocess = 4.0
	p.local_coords = false
	p.visibility_aabb = AABB(Vector3(-60, -30, -60), Vector3(120, 60, 120))
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = Vector3(14, 1, 8)
	m.direction = Vector3(0, -1, 0)
	m.spread = 20.0
	m.initial_velocity_min = 1.2
	m.initial_velocity_max = 2.6
	m.gravity = Vector3(0.3, -0.4, 0)
	p.process_material = m
	var flake := _ball(0.028)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(0.82, 0.86, 0.95)
	flake.material = mat
	p.draw_pass_1 = flake
	return p

## Two warm headlight beams and red tail lights.
static func headlights(vehicle: Vehicle) -> void:
	for side in [-0.65, 0.65]:
		var beam := SpotLight3D.new()
		beam.position = Vector3(side, 1.0, vehicle.front_offset + 0.1)
		beam.rotation = Vector3(deg_to_rad(-9.0), PI, 0)
		beam.light_color = Color(1.0, 0.93, 0.78)
		beam.light_energy = 5.0
		beam.spot_range = 22.0
		beam.spot_angle = 30.0
		vehicle.add_child(beam)
	_lamp(vehicle, Vector3(0, 1.1, -vehicle.front_offset - 0.3), Color(1.0, 0.12, 0.08), 1.2, 3.5)
	_lamp(vehicle, Vector3(0, 3.6, -1.0), Color(0.85, 0.9, 1.0), 1.1, 6.0)  # keeps the car readable at night

## One burst of sparks in the sky.
static func firework(parent: Node, pos: Vector3, color: Color, size := 1.0) -> void:
	var p := GPUParticles3D.new()
	p.amount = 140
	p.lifetime = 1.3
	p.one_shot = true
	p.explosiveness = 1.0
	p.local_coords = false
	p.visibility_aabb = AABB(Vector3(-40, -40, -40), Vector3(80, 80, 80))
	var m := ParticleProcessMaterial.new()
	m.direction = Vector3.UP
	m.spread = 180.0
	m.initial_velocity_min = 5.0 * size
	m.initial_velocity_max = 8.5 * size
	m.damping_min = 3.0
	m.damping_max = 4.0
	m.gravity = Vector3(0, -3.0, 0)
	var curve := Curve.new()
	curve.add_point(Vector2(0, 1))
	curve.add_point(Vector2(1, 0))
	var fade := CurveTexture.new()
	fade.curve = curve
	m.scale_curve = fade
	p.process_material = m
	var spark := _ball(0.13 * size)
	spark.material = Util.material(color, 0.4, 0.0, 6.0)
	p.draw_pass_1 = spark
	parent.add_child(p)
	p.position = pos
	p.emitting = true
	_lamp(p, Vector3.ZERO, color, 2.5, 18.0)
	var tween := p.create_tween()
	tween.tween_property(p.get_child(0), "light_energy", 0.0, 1.0)
	tween.tween_interval(0.5)
	tween.tween_callback(p.queue_free)

## Coloured paper raining over the finish, for the celebration.
static func confetti(parent: Node, at: Vector3) -> void:
	for i in COLORS.size():
		var p := GPUParticles3D.new()
		p.amount = 130
		p.lifetime = 3.2
		p.one_shot = true
		p.explosiveness = 0.55
		p.local_coords = false
		p.visibility_aabb = AABB(Vector3(-20, -20, -20), Vector3(40, 40, 40))
		var m := ParticleProcessMaterial.new()
		m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		m.emission_box_extents = Vector3(6.0, 0.6, 6.0)
		m.direction = Vector3.UP
		m.spread = 80.0
		m.initial_velocity_min = 1.0
		m.initial_velocity_max = 5.0
		m.gravity = Vector3(0, -3.2, 0)
		m.angle_min = 0.0
		m.angle_max = 360.0
		m.angular_velocity_min = -400.0
		m.angular_velocity_max = 400.0
		m.particle_flag_rotate_y = true
		m.turbulence_enabled = false
		p.process_material = m
		var paper := QuadMesh.new()
		paper.size = Vector2(0.14, 0.09)
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.albedo_color = COLORS[i]
		paper.material = mat
		p.draw_pass_1 = paper
		p.position = at + Vector3(0, 7.0, 0)
		parent.add_child(p)
		p.emitting = true
