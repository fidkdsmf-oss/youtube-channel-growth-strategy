class_name Maker
extends Node
## Turns scenarios into finished videos without any editing:
##   godot --headless --path . -- --autorun=make --mode=lava
##   godot --headless --path . -- --autorun=make --mode=mix --count=7
##   godot --headless --path . -- --autorun=make --plan=../../strategy/plan.json --day=3
## Add --dry=1 to only see which scenario would be picked.
## For every video it first plays scenarios without graphics until one is worth watching (someone wins,
## someone fails), then records it, converts it to MP4 (needs ffmpeg) and writes title and description.

const MIX := ["lava", "gauntlet", "boom", "bridge", "walls"]
const TRIES := 14

var main: Node
var _options: Dictionary

func _ready() -> void:
	_options = main.options
	Engine.max_fps = 0
	_work.call_deferred()

func _say(text: String) -> void:
	print(text)
	if _options.has("status"):
		var f := FileAccess.open(_options.status, FileAccess.WRITE)
		if f:
			f.store_string(text)

func _jobs() -> Array:
	var jobs := []
	if _options.has("plan"):
		var plan = JSON.parse_string(FileAccess.get_file_as_string(_options.plan))
		if not plan is Dictionary:
			_say("Cannot read the plan " + _options.plan)
			return []
		for day in plan.days:
			if int(day.day) == int(_options.get("day", 1)):
				for v in day.videos:
					var job := {"mode": v.mode, "cars": v.get("cars", []), "seed": int(v.get("seed", int(day.day) * 100))}
					for key in ["title", "question"]:
						if v.has(key):
							job[key] = v[key]
					jobs.append(job)
		return jobs
	var mode: String = _options.get("mode", "mix")
	var cars: Array = Array(String(_options.get("cars", "")).split(",", false))
	var first := int(_options.get("seed", randi() % 100000))
	for i in int(_options.get("count", 1)):
		jobs.append({"mode": MIX[(first + i) % MIX.size()] if mode == "mix" else mode, "cars": cars, "seed": first + i * 100})
	return jobs

## plays seeds without graphics until the outcome is interesting; puts a winner last
func _pick(job: Dictionary) -> Dictionary:
	var fallback: Dictionary = {}
	for n in TRIES:
		var course := Course.make(job.mode, job.seed + n, job.cars)
		_say("Looking for a good scenario: %s, try %d" % [course.mode, n + 1])
		var director: CourseDirector = main.film_course(course, "", [], "", false)
		var results: Array = await director.filmed
		await get_tree().process_frame  # let the director finish before it is removed
		main.stop_film()
		var winners: Array = results.filter(func(r): return r.success).map(func(r): return r.vehicle)
		var scores := {}
		for r in results:
			scores[r.cleared] = true
		if winners.is_empty() or winners.size() == results.size():
			continue
		var cars: Array = course.cars.duplicate()
		cars.erase(winners[-1])
		cars.append(winners[-1])
		var found := {"mode": course.mode, "seed": course.seed, "cars": cars, "winners": winners}
		if winners.size() == 1 and scores.size() >= 3:
			return found
		if fallback.is_empty() or winners.size() < fallback.winners.size():
			fallback = found
	if fallback.is_empty():
		var course := Course.make(job.mode, job.seed, job.cars)
		fallback = {"mode": course.mode, "seed": course.seed, "cars": course.cars, "winners": []}
	return fallback

func _ffmpeg() -> String:
	for path in ["ffmpeg", "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"]:
		var out := []
		if OS.execute(path, ["-version"], out) == 0:
			return path
	return ""

func _work() -> void:
	var project := ProjectSettings.globalize_path("res://")
	var dir: String = _options.get("out", project.path_join("recordings"))
	DirAccess.make_dir_recursive_absolute(dir)
	var saved := []
	for job in _jobs():
		var found: Dictionary = await _pick(job)
		if _options.has("dry"):  # only show which scenario would be recorded
			_say("PICKED " + JSON.stringify(found))
			saved.append(found.mode)
			continue
		var name := "%s_%d" % [found.mode, found.seed]
		var avi := dir.path_join(name + ".avi")
		var mp4 := dir.path_join(name + ".mp4")
		_say("Recording %s (cars: %s)..." % [name, ", ".join(found.cars)])
		var args := ["--path", project, "--write-movie", avi, "--fixed-fps", "30", "--resolution", "1080x1920", "--",
			"--autorun=course", "--mode=" + found.mode, "--seed=%d" % found.seed, "--cars=" + ",".join(found.cars),
			"--meta=" + dir.path_join(name + ".txt")]
		for key in ["title", "question"]:
			if job.has(key):
				args.append("--%s=%s" % [key, job[key]])
		if _options.has("theme"):
			args.append("--theme=" + _options.theme)
		var out := []
		var code := OS.execute(OS.get_executable_path(), args, out)
		if code != 0 or not FileAccess.file_exists(avi):
			_say("Recording failed (%d)" % code)
			continue
		var ffmpeg := _ffmpeg()
		if ffmpeg != "":
			_say("Converting %s to MP4..." % name)
			code = OS.execute(ffmpeg, ["-y", "-v", "error", "-i", avi, "-c:v", "libx264", "-preset", "medium", "-crf", "21",
				"-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
				"-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], out)
			if code == 0:
				DirAccess.remove_absolute(avi)
				saved.append(mp4)
				continue
		saved.append(avi)
	_say("SAVED:\n" + "\n".join(saved) if not saved.is_empty() else "Nothing was saved.")
	get_tree().quit(0 if not saved.is_empty() else 1)
