class_name ObHammer
extends Obstacle
## A wrecking ball swinging across the road. Arrive at the wrong moment and it hits.

const PIVOT := 8.4
const ARM := 6.4
const BALL := 1.15
const SWING := 1.05
const SPEED := 2.3

var _arm: Node3D
var _phase := 0.0
var _angle := 0.0
var _rate := 0.0
var _hit := false

func _ready() -> void:
	title = "HAMMER!"
	voice = "ob_hammer"
	color = Color("ffd21f")
	_phase = data.phase
	var steel := Util.textured("steel", 0.8, Color(0.8, 0.8, 0.85))
	var iron := Util.textured("steel", 0.6, Color(0.28, 0.29, 0.32))
	var yellow := Util.material(Color(1.0, 0.7, 0.02), 0.5, 0.2)
	for x in [-6.9, 6.9]:
		Util.textured_box(self, Vector3(0.4, PIVOT + 0.3, 0.4), Vector3(x, (PIVOT + 0.3) / 2.0, 0), steel)
	Util.textured_box(self, Vector3(14.2, 0.4, 0.45), Vector3(0, PIVOT + 0.3, 0), steel)
	for i in 14:
		Util.box(self, Vector3(0.5, 0.42, 0.47), Vector3(-6.5 + i * 1.0, PIVOT + 0.3, 0), Color(1.0, 0.7, 0.02))
	_arm = Node3D.new()
	_arm.position.y = PIVOT
	add_child(_arm)
	Util.cylinder(_arm, 0.09, ARM - BALL, Vector3(0, -(ARM - BALL) / 2.0, 0), Color(0.1, 0.1, 0.11))
	var sphere := SphereMesh.new()
	sphere.radius = BALL
	sphere.height = BALL * 2.0
	sphere.material = iron
	var ball := MeshInstance3D.new()
	ball.mesh = sphere
	ball.position.y = -ARM
	_arm.add_child(ball)
	var belt := TorusMesh.new()
	belt.inner_radius = BALL - 0.08
	belt.outer_radius = BALL + 0.1
	belt.material = yellow
	var b := MeshInstance3D.new()
	b.mesh = belt
	b.position.y = -ARM
	_arm.add_child(b)
	signpost("HAMMER")
	animate(0.0)

func animate(t: float) -> void:
	_angle = SWING * sin(SPEED * t + _phase)
	_rate = SWING * SPEED * cos(SPEED * t + _phase)
	_arm.rotation.z = _angle

func ball_position() -> Vector3:
	return global_position + Vector3(sin(_angle) * ARM, PIVOT - cos(_angle) * ARM, 0)

func track(run: CourseRun) -> void:
	if _hit:
		return
	var v := run.vehicle
	var ball := ball_position()
	var rear := v.global_position.z - v.size.z / 2.0
	if ball.z < rear - 0.5 or ball.z > run.front_z() + 0.5:
		return
	if absf(ball.x - v.global_position.x) > BALL + v.size.x / 2.0 - 0.25 or ball.y - BALL > v.size.y:
		return
	_hit = true
	var side := signf(_rate) if _rate != 0.0 else 1.0
	v.apply_central_impulse(Vector3(side * 5.5, 1.4, 0) * v.mass)
	_phase = PI - 2.0 * SPEED * run.elapsed - _phase  # the ball bounces back
	Fx.sparks(get_parent(), Vector3(ball.x, ball.y, v.global_position.z + v.size.z * 0.2), v.linear_velocity, 140)
	run.hit(self, 5.0, 0.12, "clang")
