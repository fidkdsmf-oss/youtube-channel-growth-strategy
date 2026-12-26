extends SceneTree
## Headless: runs every vehicle and prints outcomes.
## godot --headless --fixed-fps 120 -s tests/balance_test.gd
var queue := []
var run: Run

func _initialize() -> void:
	root.add_child(load("res://scripts/arena.gd").new())
	for mod in ["normal", "turbo", "reinforced"]:
		for id in VehicleCatalog.ORDER:
			queue.append([id, mod])
	_next()

func _next() -> void:
	if run:
		run.free()
		run = null
	if queue.is_empty():
		quit()
		return
	var q: Array = queue.pop_front()
	run = Run.new()
	run.setup(Challenge.make(q[0], 11, q[1]))
	run.finished.connect(func(r):
		print("%-10s %-14s walls=%d %s t=%.1f z=%.0f" % [r.modifier, r.name, r.walls, r.reason, r.time, run.vehicle.global_position.z])
		_next.call_deferred())
	root.add_child(run)
