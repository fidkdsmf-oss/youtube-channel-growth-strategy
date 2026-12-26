class_name CameraDirector
extends Camera3D
## Follows the vehicle for a 9:16 frame: several shots, smooth blending, shake on impact.

# offsets from the vehicle: side/height/behind(-z), and how far ahead to look
const SHOTS := [
	{"offset": Vector3(6.6, 4.6, -5.4), "ahead": 0.7},
	{"offset": Vector3(-7.4, 4.0, -1.6), "ahead": 0.3},
	{"offset": Vector3(4.2, 6.8, -7.4), "ahead": 1.2},
	{"offset": Vector3(6.8, 2.8, 5.4), "ahead": -0.2},
	{"offset": Vector3(-5.4, 5.8, -6.6), "ahead": 0.9},
]

var target: Vehicle
var shot := 0
var mode := "idle"
var _shake := 0.0
var _orbit := 0.0
var _snap := false
var rear := false  # "choose one" angles: above-behind, then from the left and from the right
var angle := 0

func _ready() -> void:
	fov = 62.0
	near = 0.15
	far = 900.0
	current = true
	var attr := CameraAttributesPractical.new()
	attr.dof_blur_far_enabled = true
	attr.dof_blur_far_distance = 45.0
	attr.dof_blur_far_transition = 40.0
	attr.dof_blur_amount = 0.04
	attributes = attr

func follow(v: Vehicle) -> void:
	target = v
	mode = "intro"
	shot = 0
	_orbit = 0.0
	global_position = v.global_position + Vector3(4.4, 1.7, 7.6)

func chase() -> void:
	mode = "chase"

## jump straight to the current shot instead of gliding there (for hard cuts)
func snap() -> void:
	_snap = true

func next_shot() -> void:
	shot = (shot + 1) % SHOTS.size()

func shake(amount: float) -> void:
	_shake = maxf(_shake, amount)

func ending() -> void:
	mode = "ending"
	_orbit = 0.0

func _process(delta: float) -> void:
	if mode == "manual" or not is_instance_valid(target):
		return
	var real := delta / maxf(Engine.time_scale, 0.05)
	var p := target.global_position
	var size: float = 1.0 + maxf(0.0, target.size.z - 4.2) * 0.13
	var want: Vector3
	var look: Vector3
	match mode:
		"intro":
			_orbit += real
			want = p + Vector3(4.4 + _orbit * 0.4, 1.7 + _orbit * 0.3, 7.6 - _orbit * 3.2) * size
			look = p + Vector3(0, target.size.y * 0.55, 0)
		"ending":
			_orbit += real * 0.45
			want = p + Vector3(sin(_orbit + 2.45) * 7.2, 5.4, cos(_orbit + 2.45) * 7.2) * size
			look = p + Vector3(0, 2.3, 0)
		_:
			var s: Dictionary = SHOTS[shot]
			want = p + s.offset * size
			look = p + Vector3(0, target.size.y * 0.6, s.ahead)
	if rear and mode != "intro":
		if mode == "ending":
			want = p + Vector3(sin(_orbit) * 2.5, 6.8, -8.5) * size
			look = p + Vector3(0, 1.0, 4.0)
		elif angle == 0:
			want = p + Vector3(0, 7.5, -10.0) * size
			look = p + Vector3(0, 0.5, 7.0)
		else:
			var side := 1.0 if angle == 1 else -1.0  # +x is the left side of the car
			want = p + Vector3(8.2 * side, 4.4, -3.4) * size
			want.x = clampf(want.x, -8.5, 8.5)  # big vehicles: stay at the guardrail, not in the forest
			look = p + Vector3(0, 1.9, 2.2)
	var k := 1.0 if _snap else 1.0 - exp(-real * 7.0)
	_snap = false
	var pos := global_position.lerp(want, k)
	# keep up with fast vehicles along the track axis
	if mode == "chase":
		pos.z = want.z  # never lag behind along the track, or the car leaves the narrow 9:16 frame
	pos.y = maxf(pos.y, 0.9)
	global_position = pos
	_shake = maxf(0.0, _shake - real * 1.6)
	if global_position.distance_to(look) > 0.1:
		look_at(look + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.45)
