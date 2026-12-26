extends SceneTree
## Headless: runs every vehicle over every course mode and prints what happens.
## godot --headless --fixed-fps 30 -s tests/course_test.gd -- [--seeds=3] [--mode=lava]
var queue := []
var run: CourseRun
var arena: Arena
var frames := 0

func _initialize() -> void:
	var seeds := 1
	var modes := Course.MODES.keys()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--seeds="):
			seeds = int(a.get_slice("=", 1))
		elif a.begins_with("--mode="):
			modes = [a.get_slice("=", 1)]
	arena = Arena.new()
	root.add_child(arena)
	for m in modes:
		for s in range(1, seeds + 1):
			for id in VehicleCatalog.ORDER:
				queue.append([m, s, id])
	_next.call_deferred()

func _next() -> void:
	if run:
		run.free()
		run = null
	if queue.is_empty():
		quit()
		return
	var q: Array = queue.pop_front()
	var course := Course.make(q[0], q[1], VehicleCatalog.ORDER)
	arena.configure(course.gaps, course.finish, course.trials.map(func(t): return t.z))
	run = CourseRun.new()
	run.setup(course, q[2])
	var hits := []
	run.impact.connect(func(o, kind): hits.append("%d:%s@%.0f" % [o.number, kind, run.vehicle.speed()]))
	run.finished.connect(func(r):
		print("%-8s s%d %-8s %d/%d %-9s t=%.1f  %s" % [q[0], q[1], q[2], r.cleared, r.total, r.reason, r.time, " ".join(hits)])
		_next.call_deferred())
	root.add_child(run)
	run.go()
