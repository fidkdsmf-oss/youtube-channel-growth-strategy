class_name Recorder
## Record Video: starts a second, hidden copy of the game that runs the Maker (see maker.gd).

static func record(mode: String, cars: Array, seed_value: int) -> Dictionary:
	var status := "user://maker_status.txt"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(status))
	var args := ["--headless", "--path", ProjectSettings.globalize_path("res://"), "--", "--autorun=make",
		"--mode=" + mode, "--cars=" + ",".join(cars), "--seed=%d" % seed_value, "--status=" + status]
	var pid := OS.create_process(OS.get_executable_path(), args)
	return {"pid": pid, "status": status}
