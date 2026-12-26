class_name Arena
extends Node3D
## Static world: ground, track, start and finish lines, scenery, sun and sky.

const TRACK_WIDTH := 10.0
const START_Z := 0.0
const FIRST_WALL_Z := 30.0
const WALL_SPACING := 15.0
const WALL_COUNT := 10
const FINISH_Z := FIRST_WALL_Z + WALL_SPACING * WALL_COUNT + 6.0

func _ready() -> void:
	_environment()
	_ground()
	_lines()
	_scenery()

func _environment() -> void:
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color("2f7fe0")
	sky_mat.sky_horizon_color = Color("bfe4ff")
	sky_mat.ground_horizon_color = Color("bfe4ff")
	sky_mat.ground_bottom_color = Color("5a9c4a")
	var sky := Sky.new()
	sky.sky_material = sky_mat
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e8ecf5")
	env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_intensity = 0.4
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.08
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, 38, 0)
	sun.light_energy = 1.05
	sun.light_color = Color("fff2dc")
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 90.0
	add_child(sun)

func _ground() -> void:
	var body := StaticBody3D.new()
	var pm := PhysicsMaterial.new()
	pm.friction = 0.8
	body.physics_material_override = pm
	add_child(body)
	Util.collision_box(body, Vector3(400, 2, 600), Vector3(0, -1, 150))
	Util.box(self, Vector3(400, 2, 600), Vector3(0, -1.02, 150), Color("63b94a"), 0.95)
	Util.box(self, Vector3(TRACK_WIDTH, 0.04, FINISH_Z + 70), Vector3(0, 0.0, (FINISH_Z + 70) / 2.0 - 15), Color("3b3f4a"), 0.9)
	var z := -14.0
	var i := 0
	while z < FINISH_Z + 50:
		var c := Color("ffffff") if i % 2 == 0 else Color("e8362a")
		for x in [-TRACK_WIDTH / 2.0 - 0.3, TRACK_WIDTH / 2.0 + 0.3]:
			Util.box(self, Vector3(0.6, 0.16, 2.0), Vector3(x, 0.06, z), c)
		if i % 3 == 0:
			Util.box(self, Vector3(0.18, 0.05, 2.0), Vector3(0, 0.01, z), Color("f4f4f4"))
		z += 2.0
		i += 1

func _lines() -> void:
	Util.box(self, Vector3(TRACK_WIDTH, 0.06, 0.7), Vector3(0, 0.01, START_Z + 5.0), Color("ffffff"))
	for i in 10:
		for j in 3:
			var c := Color("111111") if (i + j) % 2 == 0 else Color("ffffff")
			Util.box(self, Vector3(1, 0.06, 1), Vector3(-4.5 + i, 0.02, FINISH_Z + j), c)
	for x in [-5.8, 5.8]:
		Util.box(self, Vector3(0.6, 7, 0.6), Vector3(x, 3.5, FINISH_Z + 1), Color("222831"))
	Util.box(self, Vector3(12.2, 1.5, 0.5), Vector3(0, 6.5, FINISH_Z + 1), Color("ffd21f"))
	var label := Label3D.new()
	label.text = "FINISH"
	label.font_size = 220
	label.pixel_size = 0.006
	label.modulate = Color.BLACK
	label.outline_size = 0
	label.position = Vector3(0, 6.5, FINISH_Z + 0.7)
	label.rotation_degrees.y = 180
	add_child(label)

func _scenery() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var crowd := [Color("ff5a5f"), Color("3d8bfd"), Color("ffd21f"), Color("b45cff"), Color("ffffff"), Color("20c997")]
	var z := -10.0
	while z < FINISH_Z + 20:
		for side in [-1.0, 1.0]:
			# grandstand with a simple crowd
			Util.box(self, Vector3(2.0, 0.8, 11), Vector3(side * 9.5, 0.4, z), Color("8d99ae"))
			Util.box(self, Vector3(2.0, 1.6, 11), Vector3(side * 11.5, 0.8, z), Color("6c7a93"))
			for k in 9:
				Util.box(self, Vector3(0.5, 0.9, 0.5), Vector3(side * 9.5, 1.25, z - 4.8 + k * 1.2), crowd[rng.randi() % crowd.size()])
				Util.box(self, Vector3(0.5, 0.9, 0.5), Vector3(side * 11.5, 2.05, z - 4.2 + k * 1.2), crowd[rng.randi() % crowd.size()])
			var tx: float = side * rng.randf_range(17.0, 32.0)
			Util.cylinder(self, 0.35, 2.0, Vector3(tx, 1.0, z), Color("7a4b2a"))
			Util.cylinder(self, 2.0, 4.0, Vector3(tx, 4.0, z), Color("2f8f46"), 0.0)
		z += 13.0
	for i in 14:
		var side := -1.0 if i % 2 == 0 else 1.0
		var r := rng.randf_range(18.0, 34.0)
		Util.cylinder(self, r, r * 0.7, Vector3(side * rng.randf_range(70, 120), r * 0.3, i * 22.0), Color("4e9e62"), 0.0)
