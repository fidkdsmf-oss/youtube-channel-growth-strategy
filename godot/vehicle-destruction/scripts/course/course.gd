class_name Course
## A scenario: which cars, which trials, in what order. Built from a mode and a seed, or from a JSON file.

const FIRST_Z := 30.0
const GAP := 10.0
const RUNWAY := 16.0  # after a jump or a bridge, to get back up to speed
const FLIGHT := 52.0  # the fastest car lands this far behind the start of a ramp

const MODES := {
	"walls": {"name": "Ten walls", "question": "WHICH ONE BREAKS\nALL 10 WALLS?", "hook": "hook_any"},
	"gauntlet": {"name": "Gauntlet", "harsh": 1.5, "question": "WHICH ONE\nSURVIVES?", "hook": "hook_any"},
	"lava": {"name": "Lava jumps", "question": "WHO CAN JUMP\nTHE LAVA?", "hook": "hook_lava"},
	"bridge": {"name": "Bridge", "question": "WHO MAKES IT\nACROSS?", "hook": "hook_bridge"},
	"boom": {"name": "Explosions", "harsh": 1.6, "question": "WHO SURVIVES\nTHE BLASTS?", "hook": "hook_boom"},
}

static func _wall(tier: int) -> Dictionary:
	return {"type": "wall", "tier": tier}

static func _lava(width: float) -> Dictionary:
	return {"type": "lava", "width": width}

static func _bridge(length: float, capacity: float) -> Dictionary:
	return {"type": "bridge", "length": length, "capacity": capacity}

static func _shuffled(list: Array, rng: RandomNumberGenerator) -> Array:
	var out := list.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var j := rng.randi() % (i + 1)
		var t = out[i]
		out[i] = out[j]
		out[j] = t
	return out

static func _trials(mode: String, rng: RandomNumberGenerator) -> Array:
	var glass := {"type": "glass"}
	var boom := {"type": "barrels"}
	var hammer := {"type": "hammer"}
	match mode:
		"walls":
			return Challenge.LAYOUT.map(func(tier): return _wall(tier))
		"lava":  # a warm-up jump, some damage, then the big one
			return [_lava(rng.randf_range(17, 23)), glass, boom, _lava(rng.randf_range(31, 42))]
		"bridge":
			var limits := _shuffled([1200.0, 2000.0, 4000.0], rng)
			limits.sort()
			limits.reverse()  # every bridge is weaker than the one before
			return [glass, _bridge(16, limits[0]), boom, _bridge(18, limits[1]), _bridge(20, limits[2])]
		"boom":
			return [boom, glass, boom, _wall(rng.randi_range(2, 3)), boom, _lava(rng.randf_range(16, 24))]
		_:  # gauntlet: glass to warm up, three random trials, a long jump to finish
			var middle := _shuffled([boom, hammer, _wall(rng.randi_range(3, 4)), _bridge(16, [2000.0, 4000.0][rng.randi() % 2])], rng)
			var out: Array = [glass]
			out.append_array(middle.slice(0, 3))
			out.append(_lava(rng.randf_range(23, 33)))
			return out

static func make(mode: String, seed_value: int, cars: Array = []) -> Dictionary:
	if not MODES.has(mode):
		mode = "gauntlet"
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("%s/%d" % [mode, seed_value])
	if cars.is_empty():
		var pick := RandomNumberGenerator.new()  # its own dice: naming the cars must not change the course
		pick.seed = hash("cars/%d" % seed_value)
		cars = _shuffled(VehicleCatalog.ORDER, pick).slice(0, 4)
	var course := {"mode": mode, "seed": seed_value, "cars": cars.duplicate()}
	course.merge(MODES[mode])
	_place(course, _trials(mode, rng), rng)
	return course

## A scenario written by hand, see scenarios/example.json
static func from_file(path: String, seed_value: int) -> Dictionary:
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		push_error("Cannot read scenario " + path)
		return make("gauntlet", seed_value)
	var course := make(data.get("mode", "gauntlet"), seed_value, data.get("cars", []))
	if data.has("question"):
		course.question = data.question
	if data.has("trials"):
		var rng := RandomNumberGenerator.new()
		rng.seed = seed_value
		var list := []
		for t in data.trials:
			var d: Dictionary = {"type": t} if t is String else t.duplicate()
			match d.type:
				"wall":
					d.tier = int(d.get("tier", 1))
				"lava":
					d.width = float(d.get("width", 18))
				"bridge":
					d.length = float(d.get("length", 20))
					d.capacity = float(d.get("capacity", 2000))
			list.append(d)
		_place(course, list, rng)
	return course

static func _place(course: Dictionary, trials: Array, rng: RandomNumberGenerator) -> void:
	var z := FIRST_Z
	var out := []
	var gaps: Array[Vector2] = []
	var landed := 0.0  # from here on every car is back on the ground
	for t in trials:
		var d: Dictionary = t.duplicate()
		# glass and hammers may be hit in mid-air, anything else waits for the car to land
		if d.type == "lava":
			z = maxf(z, landed + 12.0)
		elif d.type in ["wall", "barrels", "bridge"]:
			z = maxf(z, landed + 4.0)
		d.z = z
		var length := 2.0
		match d.type:
			"wall":
				d.luck = rng.randf_range(0.8, 1.2)
				length = 1.0
			"hammer":
				d.phase = rng.randf_range(0.0, TAU)
			"lava":
				length = ObLava.RAMP + d.width
				gaps.append(Vector2(z + ObLava.RAMP, z + length))
				landed = z + FLIGHT
			"bridge":
				length = d.length
				gaps.append(Vector2(z, z + length))
		out.append(d)
		z += length + (RUNWAY if d.type in ["lava", "bridge"] else GAP)
	course.trials = out
	course.gaps = gaps
	# no long run-out after a last jump: the video moves on as soon as the car is down
	course.finish = z - 5.0 if not trials.is_empty() and trials[-1].type == "lava" else z + 3.0

static func obstacle(d: Dictionary, number: int) -> Obstacle:
	var o: Obstacle
	match d.type:
		"wall":
			o = ObWall.new()
		"glass":
			o = ObGlass.new()
		"barrels":
			o = ObBarrels.new()
		"hammer":
			o = ObHammer.new()
		"lava":
			o = ObLava.new()
		"bridge":
			o = ObBridge.new()
	o.setup(d, number)
	return o
