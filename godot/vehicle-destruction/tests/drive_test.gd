extends SceneTree
## Stage 1 check: godot --headless -s tests/drive_test.gd
var v: Vehicle
var frames := 0

func _initialize() -> void:
	root.add_child(load("res://scripts/arena.gd").new())
	v = Vehicle.new()
	v.setup("taxi")
	v.position = Vector3(0, 0.2, 0)
	root.add_child(v)
	v.driving = true

func _physics_process(_d: float) -> bool:
	frames += 1
	if frames % 120 == 0:
		print("t=%ds pos=%s speed=%.1f up=%.2f" % [frames / 120, v.global_position.snappedf(0.1), v.speed(), v.global_basis.y.y])
	return frames >= 600
