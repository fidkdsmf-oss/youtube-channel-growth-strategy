class_name BrickWall
extends Node3D
## A wall of individual rigid bricks. Bricks stay frozen until a vehicle gets close (stable and cheap).

signal reached(wall: BrickWall)

const COLUMNS := 8
const ROWS := 5
const BRICK := Vector3(1.18, 0.55, 0.6)

## name, brick colours, brick mass, base toughness
const TIERS := [
	{"name": "WOOD", "colors": [Color("d9a05b"), Color("b97f3f")], "mass": 9.0, "toughness": 1.0},
	{"name": "BRICK", "colors": [Color("d35a40"), Color("b0432d")], "mass": 18.0, "toughness": 1.6},
	{"name": "STONE", "colors": [Color("b9bdc6"), Color("9298a3")], "mass": 30.0, "toughness": 2.4},
	{"name": "CONCRETE", "colors": [Color("7f8b99"), Color("66717f")], "mass": 48.0, "toughness": 3.2},
	{"name": "STEEL", "colors": [Color("5b6b8c"), Color("f2c200")], "mass": 70.0, "toughness": 4.2},
]

var index := 0
var tier: Dictionary
var toughness := 1.0
var bricks: Array[RigidBody3D] = []
var active := false
var hit := false

func setup(wall_index: int, tier_index: int, toughness_scale := 1.0) -> void:
	index = wall_index
	tier = TIERS[tier_index]
	toughness = tier.toughness * toughness_scale

func _ready() -> void:
	var mesh := []
	for c in tier.colors:
		var bm := BoxMesh.new()
		bm.size = BRICK
		bm.material = Util.material(c, 0.55, 0.5 if tier.name == "STEEL" else 0.0)
		mesh.append(bm)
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
			mi.mesh = mesh[(row + col) % 2]
			b.add_child(mi)
			var cs := CollisionShape3D.new()
			cs.shape = shape
			b.add_child(cs)
			add_child(b)
			bricks.append(b)
	var label := Label3D.new()
	label.text = "%d" % (index + 1)
	label.font_size = 160
	label.pixel_size = 0.01
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.outline_size = 40
	label.position = Vector3(-5.9, 3.6, 0)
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
		reached.emit(self)

func broken_bricks() -> int:
	var n := 0
	for b in bricks:
		if b.position.y < 0.2 or absf(b.position.z) > 0.6 or absf(b.rotation.x) > 0.5:
			n += 1
	return n
