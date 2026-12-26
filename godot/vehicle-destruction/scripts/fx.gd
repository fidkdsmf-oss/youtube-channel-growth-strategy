class_name Fx
## Particle effects: dust, smoke, fire, sparks, shattered glass. Textures are generated in code.

static var _cache := {}

static func _soft_texture() -> Texture2D:
	if not _cache.has("soft"):
		var noise := FastNoiseLite.new()
		noise.seed = 3
		noise.frequency = 0.035
		var img := Image.create(128, 128, false, Image.FORMAT_RGBA8)
		for y in 128:
			for x in 128:
				var d := Vector2(x - 63.5, y - 63.5).length() / 63.5
				var a := clampf(1.0 - d, 0.0, 1.0)
				a = a * a * clampf(0.75 + noise.get_noise_2d(x, y) * 1.4, 0.0, 1.0) * 1.7
				img.set_pixel(x, y, Color(1, 1, 1, clampf(a, 0.0, 1.0)))
		img.generate_mipmaps()
		_cache["soft"] = ImageTexture.create_from_image(img)
	return _cache["soft"]

static func _billboard(additive: bool) -> StandardMaterial3D:
	var key := "bb_%s" % additive
	if not _cache.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_texture = _soft_texture()
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.billboard_keep_scale = true
		m.particles_anim_h_frames = 1
		m.particles_anim_v_frames = 1
		m.proximity_fade_enabled = true
		m.proximity_fade_distance = 0.6
		if additive:
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		_cache[key] = m
	return _cache[key]

static func _fade(from: Color, to: Color) -> Gradient:
	var g := Gradient.new()
	g.set_color(0, from)
	g.set_color(1, to)
	return g

static func _emitter(parent: Node, pos: Vector3, mesh: Mesh, amount: int, life: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.mesh = mesh
	p.amount = amount
	p.lifetime = life
	p.local_coords = false
	p.position = pos
	parent.add_child(p)
	return p

static func _burst(p: CPUParticles3D) -> void:
	p.one_shot = true
	p.explosiveness = 0.95
	p.emitting = true
	p.get_tree().create_timer(p.lifetime + 0.3, false).timeout.connect(p.queue_free)

static func _quad(size: float, additive: bool) -> QuadMesh:
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	q.material = _billboard(additive)
	return q

static func dust(parent: Node, pos: Vector3, color: Color, amount := 28) -> void:
	var p := _emitter(parent, pos, _quad(2.2, false), amount, 2.2)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(3.5, 1.0, 0.3)
	p.direction = Vector3(0, 0.4, 1)
	p.spread = 70.0
	p.initial_velocity_min = 1.0
	p.initial_velocity_max = 6.0
	p.damping_min = 2.0
	p.damping_max = 4.0
	p.gravity = Vector3(0, -0.3, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.5
	p.angle_max = 360.0
	p.color_ramp = _fade(Color(color, 0.55), Color(color.lightened(0.2), 0.0))
	_burst(p)

static func chips(parent: Node, pos: Vector3, mat: Material, amount := 60) -> void:
	var box := BoxMesh.new()
	box.size = Vector3(0.11, 0.08, 0.09)
	box.material = mat
	var p := _emitter(parent, pos, box, amount, 1.6)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(3.0, 1.1, 0.3)
	p.direction = Vector3(0, 0.6, 1)
	p.spread = 55.0
	p.initial_velocity_min = 4.0
	p.initial_velocity_max = 14.0
	p.particle_flag_rotate_y = true
	p.angle_max = 360.0
	p.scale_amount_min = 0.3
	p.scale_amount_max = 1.6
	_burst(p)

static func sparks(parent: Node, pos: Vector3, velocity: Vector3, amount := 70) -> void:
	var box := BoxMesh.new()
	box.size = Vector3(0.015, 0.22, 0.015)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(1.0, 0.75, 0.3)
	m.emission_enabled = true
	m.emission = Color(1.0, 0.55, 0.1)
	m.emission_energy_multiplier = 5.0
	box.material = m
	var p := _emitter(parent, pos, box, amount, 0.55)
	p.direction = (velocity.normalized() + Vector3(0, 0.7, 0)).normalized()
	p.spread = 65.0
	p.initial_velocity_min = 5.0
	p.initial_velocity_max = 16.0
	p.particle_flag_align_y = true
	p.scale_amount_min = 0.4
	p.scale_amount_max = 1.2
	_burst(p)

static func glass(parent: Node, pos: Vector3, velocity: Vector3, extents: Vector3) -> void:
	var tri := PrismMesh.new()
	tri.size = Vector3(0.09, 0.07, 0.006)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.75, 0.9, 0.95, 0.6)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.metallic = 0.6
	m.roughness = 0.04
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	tri.material = m
	var p := _emitter(parent, pos, tri, 260, 1.7)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = extents
	p.direction = (velocity.normalized() + Vector3(0, 0.5, 0)).normalized()
	p.spread = 60.0
	p.initial_velocity_min = 3.0
	p.initial_velocity_max = 11.0
	p.particle_flag_rotate_y = true
	p.angle_max = 360.0
	p.angular_velocity_min = -600.0
	p.angular_velocity_max = 600.0
	p.scale_amount_min = 0.4
	p.scale_amount_max = 1.7
	_burst(p)

static func smoke(parent: Node, pos: Vector3, dark := false) -> CPUParticles3D:
	var p := _emitter(parent, pos, _quad(1.1, false), 70, 2.6)
	p.direction = Vector3.UP
	p.spread = 18.0
	p.initial_velocity_min = 0.8
	p.initial_velocity_max = 2.0
	p.gravity = Vector3(0, 0.9, 0)
	p.angle_max = 360.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.2
	var grow := Curve.new()
	grow.add_point(Vector2(0, 0.35))
	grow.add_point(Vector2(1, 1.0))
	p.scale_amount_curve = grow
	var shade := Color(0.07, 0.07, 0.075) if dark else Color(0.55, 0.55, 0.57)
	p.color_ramp = _fade(Color(shade, 0.6), Color(shade.lightened(0.3), 0.0))
	return p

static func fire(parent: Node, pos: Vector3) -> CPUParticles3D:
	var p := _emitter(parent, pos, _quad(0.7, true), 45, 0.6)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(0.5, 0.05, 0.3)
	p.direction = Vector3.UP
	p.spread = 20.0
	p.initial_velocity_min = 0.8
	p.initial_velocity_max = 2.2
	p.gravity = Vector3(0, 2.0, 0)
	p.angle_max = 360.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.2
	p.color_ramp = _fade(Color(1.0, 0.55, 0.12, 0.9), Color(0.8, 0.1, 0.0, 0.0))
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.5, 0.15)
	light.light_energy = 2.5
	light.omni_range = 6.0
	p.add_child(light)
	return p

static func crack_texture() -> Texture2D:
	if not _cache.has("crack"):
		var rng := RandomNumberGenerator.new()
		rng.seed = 11
		var img := Image.create(512, 512, false, Image.FORMAT_RGBA8)
		img.fill(Color(0.85, 0.9, 0.93, 0.08))
		var line := func(a: Vector2, b: Vector2, alpha: float) -> void:
			var n := int(a.distance_to(b)) + 1
			for i in n:
				var q := a.lerp(b, float(i) / n)
				img.set_pixel(posmod(int(q.x), 512), posmod(int(q.y), 512), Color(0.95, 0.97, 1.0, alpha))
		for k in 7:
			var c := Vector2(rng.randf() * 512, rng.randf() * 512)
			var rays := rng.randi_range(9, 14)
			var ends: Array[Vector2] = []
			for r in rays:
				var ang := TAU * r / rays + rng.randf_range(-0.2, 0.2)
				var p0 := c
				for s in 5:
					ang += rng.randf_range(-0.25, 0.25)
					var p1 := p0 + Vector2.from_angle(ang) * rng.randf_range(12, 30)
					line.call(p0, p1, 0.9 - s * 0.13)
					p0 = p1
					if s == 1:
						ends.append(p1)
			for r in ends.size():
				line.call(ends[r], ends[(r + 1) % ends.size()], 0.55)
		img.generate_mipmaps()
		_cache["crack"] = ImageTexture.create_from_image(img)
	return _cache["crack"]

## Fireball, black smoke, sparks and a flash of light.
static func explosion(parent: Node, pos: Vector3, scale := 1.0) -> void:
	var fire_ball := _emitter(parent, pos, _quad(2.4 * scale, true), 34, 0.75)
	fire_ball.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	fire_ball.emission_sphere_radius = 0.7 * scale
	fire_ball.direction = Vector3.UP
	fire_ball.spread = 180.0
	fire_ball.initial_velocity_min = 3.0
	fire_ball.initial_velocity_max = 11.0 * scale
	fire_ball.damping_min = 9.0
	fire_ball.damping_max = 15.0
	fire_ball.angle_max = 360.0
	fire_ball.scale_amount_min = 0.7
	fire_ball.scale_amount_max = 1.6
	fire_ball.color_ramp = _fade(Color(1.0, 0.72, 0.25, 0.95), Color(0.7, 0.08, 0.0, 0.0))
	_burst(fire_ball)
	var soot := _emitter(parent, pos + Vector3(0, 0.6, 0), _quad(2.6 * scale, false), 30, 2.2)
	soot.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	soot.emission_sphere_radius = 1.0 * scale
	soot.direction = Vector3.UP
	soot.spread = 80.0
	soot.initial_velocity_min = 1.0
	soot.initial_velocity_max = 6.0
	soot.damping_min = 2.0
	soot.damping_max = 4.0
	soot.gravity = Vector3(0, 1.2, 0)
	soot.angle_max = 360.0
	soot.scale_amount_min = 0.6
	soot.scale_amount_max = 1.5
	soot.color_ramp = _fade(Color(0.06, 0.05, 0.05, 0.75), Color(0.2, 0.2, 0.2, 0.0))
	_burst(soot)
	sparks(parent, pos, Vector3(0, 4, 3), 90)
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.6, 0.2)
	light.light_energy = 9.0 * scale
	light.omni_range = 18.0
	light.position = pos + Vector3(0, 1.0, 0)
	parent.add_child(light)
	var tween := light.create_tween()
	tween.tween_property(light, "light_energy", 0.0, 0.6)
	tween.tween_callback(light.queue_free)

## Glowing flecks that rise from lava.
static func embers(parent: Node, pos: Vector3, extents: Vector3) -> void:
	var dot := SphereMesh.new()
	dot.radius = 0.045
	dot.height = 0.09
	dot.radial_segments = 4
	dot.rings = 2
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(3.0, 1.2, 0.2)
	dot.material = m
	var p := _emitter(parent, pos, dot, 90, 3.0)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = extents
	p.direction = Vector3.UP
	p.spread = 25.0
	p.initial_velocity_min = 0.8
	p.initial_velocity_max = 3.0
	p.gravity = Vector3(0, 0.4, 0)
	p.scale_amount_min = 0.4
	p.scale_amount_max = 1.5
	p.preprocess = 3.0
