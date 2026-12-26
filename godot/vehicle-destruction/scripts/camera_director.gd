class_name CameraDirector
extends Camera3D
## Follows the vehicle for a 9:16 frame: several shots, smooth blending, shake on impact.

# offsets from the vehicle: side/height/behind(-z), and how far ahead to look
const SHOTS := [
	{"offset": Vector3(5.5, 6.5, -10.5), "ahead": 5.0},
	{"offset": Vector3(-8.5, 5.5, -4.0), "ahead": 4.0},
	{"offset": Vector3(0.0, 9.0, -11.0), "ahead": 8.0},
	{"offset": Vector3(8.0, 3.5, 5.0), "ahead": 0.0},
	{"offset": Vector3(-5.5, 6.0, -9.0), "ahead": 5.0},
]

var target: Vehicle
var shot := 0
var mode := "idle"
var _shake := 0.0
var _orbit := 0.0

func _ready() -> void:
	fov = 66.0
	far = 500.0
	current = true

func follow(v: Vehicle) -> void:
	target = v
	mode = "intro"
	shot = 0
	_orbit = 0.0
	global_position = v.global_position + Vector3(7.0, 3.0, 9.0)

func chase() -> void:
	mode = "chase"

func next_shot() -> void:
	shot = (shot + 1) % SHOTS.size()

func shake(amount: float) -> void:
	_shake = maxf(_shake, amount)

func ending() -> void:
	mode = "ending"
	_orbit = 0.0

func _process(delta: float) -> void:
	if not is_instance_valid(target):
		return
	var real := delta / maxf(Engine.time_scale, 0.05)
	var p := target.global_position
	var size: float = 1.0 + maxf(0.0, target.info.size.z - 4.0) * 0.12
	var want: Vector3
	var look: Vector3
	match mode:
		"intro":
			_orbit += real
			want = p + Vector3(7.5 - _orbit * 1.1, 3.0 + _orbit * 0.5, 9.0 - _orbit * 3.6) * size
			look = p + Vector3(0, 1.4, 0)
		"ending":
			_orbit += real * 0.7
			want = p + Vector3(sin(_orbit + 0.6) * 10.0, 5.5, cos(_orbit + 0.6) * 10.0) * size
			look = p + Vector3(0, 1.2, 0)
		_:
			var s: Dictionary = SHOTS[shot]
			want = p + s.offset * size
			look = p + Vector3(0, 1.3, s.ahead)
	var k := 1.0 - exp(-real * 7.0)
	var pos := global_position.lerp(want, k)
	# keep up with fast vehicles along the track axis
	if mode == "chase":
		pos.z = lerpf(pos.z, want.z, 0.6)
	pos.y = maxf(pos.y, 1.5)
	global_position = pos
	_shake = maxf(0.0, _shake - real * 1.6)
	if global_position.distance_to(look) > 0.1:
		look_at(look + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.45)
