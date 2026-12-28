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
var lateral := 0.0  # angle 5: how far to the side of the high chase view
var station := Vector3.ZERO  # mode "station": the camera stands here and watches the car
var clear_view := false  # rise over, or hide, debris that gets between the camera and the car
var _lift := 0.0
var _hidden: Array = []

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

func _side_of() -> float:
	return -1.0 if lateral < 0.0 else 1.0

func follow(v: Vehicle) -> void:
	target = v
	mode = "intro"
	shot = 0
	_orbit = 0.0
	global_position = v.global_position + Vector3(4.4, 1.7, 7.6)

func chase() -> void:
	mode = "chase"

func stand_at(at: Vector3) -> void:
	station = at
	mode = "station"
	_snap = true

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
	if mode == "station":
		want = station
		look = p + Vector3(0, target.size.y * 0.5, 0.5)
	elif rear and mode != "intro":
		if mode == "ending":
			want = p + Vector3(sin(_orbit) * 2.5, 6.8, -8.5) * size
			look = p + Vector3(0, 1.0, 4.0)
		elif angle == 0:
			want = p + Vector3(0, 7.5, -10.0) * size
			look = p + Vector3(0, 0.5, 7.0)
		elif angle == 5:  # high enough that stacks of barrels never stand in front of the car
			want = p + Vector3(lateral, 9.2, -9.5) * size
			look = p + Vector3(0, 0.3, 6.5)
		elif angle == 6:  # low, tracking beside the car
			want = p + Vector3(6.2 * _side_of(), 1.1, 0.6) * size
			look = p + Vector3(0, 1.0, 1.2)
		elif angle == 7:  # drone, almost straight above
			want = p + Vector3(0, 17.0, -4.0) * size
			look = p + Vector3(0, 0, 4.0)
		elif angle == 8:  # close-up of the front wheel and headlight
			want = p + Vector3((target.size.x * 0.5 + 1.8) * _side_of(), 0.75, target.front_offset + 1.3)
			look = p + Vector3(target.size.x * 0.3 * _side_of(), 0.6, target.front_offset * 0.45)
		elif angle == 9:  # behind and low, looking up the road at midnight
			want = p + Vector3(2.4, 2.7, -8.0) * size
			look = p + Vector3(0, 2.4, 14.0)
		elif angle == 3:  # jumps: behind and to one side, rising with the car
			want = p + Vector3(5.4, 4.6, -10.0) * size
			look = p + Vector3(0, 0.3, 6.0)
		elif angle == 4:  # bridges: high from the side, the planks and the drop stay visible
			want = p + Vector3(-7.6, 7.8, -7.0) * size
			want.x = clampf(want.x, -8.5, 8.5)
			look = p + Vector3(0, -0.4, 4.0)
		else:
			var side := 1.0 if angle == 1 else -1.0  # +x is the left side of the car
			want = p + Vector3(8.2 * side, 4.4, -3.4) * size
			want.x = clampf(want.x, -8.5, 8.5)  # big vehicles: stay at the guardrail, not in the forest
			look = p + Vector3(0, 1.9, 2.2)
	var k := 1.0 if _snap else 1.0 - exp(-real * 7.0)
	_snap = false
	var pos := global_position.lerp(want, k) - Vector3(0, _lift, 0)
	# keep up with fast vehicles along the track axis
	if mode == "chase":
		pos.z = want.z  # never lag behind along the track, or the car leaves the narrow 9:16 frame
	pos.y = maxf(pos.y, 0.6)
	if clear_view:
		var blocked := mode == "chase" and angle < 6 and _view_blocked(pos, p + Vector3(0, target.size.y * 0.6, 0))
		_lift = move_toward(_lift, 3.5 if blocked else 0.0, real * (9.0 if blocked else 3.0))
		pos.y += _lift
		_hide_close_debris(pos)
	else:
		_lift = 0.0
	global_position = pos
	_shake = maxf(0.0, _shake - real * 1.6)
	if global_position.distance_to(look) > 0.1:
		look_at(look + Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * _shake * 0.45)

## is a piece of debris (layer 2) between the camera and the car, well short of the car?
func _view_blocked(from: Vector3, to: Vector3) -> bool:
	var query := PhysicsRayQueryParameters3D.create(from, to, 2)
	var found := get_world_3d().direct_space_state.intersect_ray(query)
	return not found.is_empty() and (found.position as Vector3).distance_to(to) > 3.0

## bricks and barrels flying right past the lens would cover the whole frame
func _hide_close_debris(at: Vector3) -> void:
	var shape := SphereShape3D.new()
	shape.radius = 3.2
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape
	query.transform = Transform3D(Basis.IDENTITY, at)
	query.collision_mask = 2
	var near: Array = []
	for found in get_world_3d().direct_space_state.intersect_shape(query, 32):
		near.append(found.collider)
	for body in _hidden:
		if is_instance_valid(body) and not near.has(body):
			body.visible = true
	for body in near:
		body.visible = false
	_hidden = near

func _show_hidden() -> void:
	for body in _hidden:
		if is_instance_valid(body):
			body.visible = true
	_hidden = []
