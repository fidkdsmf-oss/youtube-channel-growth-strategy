class_name BrickWall
extends Node3D
## A wall of individual rigid blocks. Blocks stay frozen until a vehicle gets close (stable and cheap).

signal reached(wall: BrickWall)

const COLUMNS := 8
const ROWS := 5
const BRICK := Vector3(1.18, 0.55, 0.6)

## name, texture, texture scale, tint, block mass, base toughness, dust colour
const TIERS := [
	{"name": "WOOD", "tex": "wood", "scale": 0.8, "tint": Color(1.55, 1.15, 0.75), "mass": 9.0, "toughness": 1.0, "dust": Color(0.55, 0.42, 0.28)},
	{"name": "BRICK", "tex": "brick", "scale": 0.85, "tint": Color(1.25, 1.1, 1.0), "mass": 18.0, "toughness": 1.6, "dust": Color(0.6, 0.36, 0.28)},
	{"name": "STONE", "tex": "stone", "scale": 0.55, "tint": Color(1.6, 1.55, 1.45), "mass": 30.0, "toughness": 2.4, "dust": Color(0.55, 0.53, 0.48)},
	{"name": "CONCRETE", "tex": "concrete", "scale": 0.6, "tint": Color(1.35, 1.35, 1.35), "mass": 48.0, "toughness": 3.2, "dust": Color(0.62, 0.6, 0.57)},
	{"name": "STEEL", "tex": "steel", "scale": 0.9, "tint": Color(1.5, 1.5, 1.6), "mass": 70.0, "toughness": 4.2, "dust": Color(0.35, 0.33, 0.32)},
]

var index := 0
var tier: Dictionary
var toughness := 1.0
var bricks: Array[RigidBody3D] = []
var active := false
var hit := false
var _material: Material

func setup(wall_index: int, tier_index: int, toughness_scale := 1.0) -> void:
	index = wall_index
	tier = TIERS[tier_index]
	toughness = tier.toughness * toughness_scale

func _ready() -> void:
	var meshes := []
	for i in 4:
		var bm := BoxMesh.new()
		bm.size = BRICK
		var shade := 1.0 - i * 0.07
		bm.material = Util.textured(tier.tex, tier.scale, tier.tint * Color(shade, shade, shade), Vector3(i * 0.27, i * 0.61, i * 0.13))
		meshes.append(bm)
	_material = meshes[0].material
	var shape := BoxShape3D.new()
	shape.size = BRICK
	for row in ROWS:
		var shift := 0.3 if row % 2 else -0.3
		for col in COLUMNS:
			var b := RigidBody3D.new()
			b.mass = tier.mass
			b.collision_layer = 2
			b.collision_mask = 1 | 2 | 4
			b.freeze = true
			b.position = Vector3((col - (COLUMNS - 1) / 2.0) * (BRICK.x + 0.01) + shift * 0.5, BRICK.y / 2.0 + row * BRICK.y + 0.01, 0)
			var mi := MeshInstance3D.new()
			mi.mesh = meshes[(row * 3 + col * 5 + index) % 4]
			# a hair smaller than the collision box, so that joints stay visible
			mi.scale = Vector3(0.985, 0.97, 1.0 - 0.04 * ((row + col) % 3))
			b.add_child(mi)
			var cs := CollisionShape3D.new()
			cs.shape = shape
			b.add_child(cs)
			add_child(b)
			bricks.append(b)
	_signpost()

func _signpost() -> void:
	var x := -8.9
	Util.cylinder(self, 0.06, 3.2, Vector3(x, 1.6, 0), Color(0.12, 0.12, 0.13))
	Util.box(self, Vector3(1.5, 1.0, 0.08), Vector3(x, 3.5, 0), Color(0.015, 0.02, 0.03))
	var label := Label3D.new()
	label.text = "%d\n%s" % [index + 1, tier.name]
	label.font_size = 96
	label.pixel_size = 0.0035
	label.line_spacing = -10.0
	label.outline_size = 0
	label.position = Vector3(x, 3.5, -0.05)
	label.rotation.y = PI
	label.visibility_range_end = 45.0
	add_child(label)

func activate() -> void:
	if active:
		return
	active = true
	for b in bricks:
		b.freeze = false
		b.sleeping = false

## Called every physics tick with the front of the vehicle.
func track(front_z: float, vehicle_speed: float) -> void:
	if hit:
		return
	var gap := global_position.z - front_z
	if gap < maxf(3.0, vehicle_speed * 0.25):
		activate()
	if gap < BRICK.z / 2.0 + 0.15:
		hit = true
		var at := global_position + Vector3(0, 1.2, 0)
		Fx.dust(get_parent(), at, tier.dust)
		Fx.chips(get_parent(), at, _material)
		reached.emit(self)

func broken_bricks() -> int:
	var n := 0
	for b in bricks:
		if b.position.y < 0.2 or absf(b.position.z) > 0.6 or absf(b.rotation.x) > 0.5:
			n += 1
	return n
