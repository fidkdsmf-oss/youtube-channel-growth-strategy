class_name Recorder
## Record Mode: starts a second copy of the game with Godot's Movie Maker, which renders
## frame-perfect 1080x1920 video with sound to <project>/recordings, then quits by itself.

static func record(mode: String, seed_value: int) -> Dictionary:
	var project := ProjectSettings.globalize_path("res://")
	var dir := project.path_join("recordings")
	DirAccess.make_dir_recursive_absolute(dir)
	var stamp := Time.get_datetime_string_from_system().replace(":", "-").replace("T", "_")
	var file := dir.path_join("%s_%s.avi" % [mode, stamp])
	var args := ["--path", project, "--write-movie", file, "--fixed-fps", "60", "--",
		"--autorun=" + mode, "--seed=%d" % seed_value]
	var pid := OS.create_process(OS.get_executable_path(), args)
	return {"pid": pid, "file": file}
