class_name Sfx
extends Node
## Sounds are synthesised at start-up, so the project needs no audio files. Licensed recordings put
## into audio/sfx_local/<name>.mp3 (not part of the repository) replace the synthesised ones.

const RATE := 22050
const LOCAL := "res://audio/sfx_local/%s.mp3"

var _streams := {}
var _players: Array[AudioStreamPlayer] = []
var _next := 0
var engine: AudioStreamPlayer

## "SFX" ducks under "Voice"; a limiter on the master keeps explosions from clipping.
static func setup_buses() -> void:
	if AudioServer.get_bus_index("Voice") >= 0:
		return
	for bus in ["Voice", "SFX", "Engine", "Ambience", "Music"]:
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, bus)
		AudioServer.set_bus_send(i, "Master")
	var duck := AudioEffectCompressor.new()
	duck.sidechain = &"Voice"
	duck.threshold = -28.0
	duck.ratio = 5.0
	duck.attack_us = 2000.0
	duck.release_ms = 260.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index("SFX"), duck)
	var soft := duck.duplicate()  # the music steps back further under the narrator
	soft.threshold = -34.0
	soft.ratio = 4.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Music"), soft)
	AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())
	AudioServer.set_bus_volume_db(0, -2.0)

func _ready() -> void:
	setup_buses()
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var noise := func() -> float: return rng.randf_range(-1.0, 1.0)
	_streams["beep"] = _make(0.18, func(t): return sin(TAU * 620.0 * t) * 0.4 * minf(1.0, (0.18 - t) * 20.0))
	_streams["go"] = _make(0.5, func(t): return (sin(TAU * 930.0 * t) + sin(TAU * 1240.0 * t)) * 0.25 * (1.0 - t / 0.5))
	var lp := [0.0, 0.0, 0.0, 0.0, 0.0]
	_streams["crash"] = _make(0.9, func(t):
		lp[0] = lerpf(lp[0], noise.call(), 0.35)
		var thud := sin(TAU * (70.0 - 30.0 * t) * t) * exp(-t * 7.0)
		var clatter: float = noise.call() * (1.0 if rng.randf() < 0.012 * exp(-t * 2.0) * 20.0 else 0.0)
		return clampf(lp[0] * exp(-t * 5.0) * 1.2 + thud * 0.8 + clatter * 0.3 * exp(-t * 3.0), -1.0, 1.0))
	_streams["explosion"] = _make(1.8, func(t):
		lp[1] = lerpf(lp[1], noise.call(), 0.06 + 0.5 * exp(-t * 6.0))
		var boom := sin(TAU * (55.0 - 14.0 * t) * t) * exp(-t * 2.6)
		return clampf((lp[1] * 2.6 * exp(-t * 2.4) + boom * 0.95) * minf(1.0, t * 400.0), -1.0, 1.0))
	var chimes := []
	for i in 46:
		chimes.append([rng.randf() * rng.randf() * 0.7, rng.randf_range(2100.0, 7600.0), rng.randf_range(12.0, 40.0)])
	_streams["glass"] = _make(1.1, func(t):
		var v: float = noise.call() * exp(-t * 22.0) * 0.8
		for c in chimes:
			if t > c[0] and t - c[0] < 0.25:
				v += sin(TAU * c[1] * (t - c[0])) * exp(-(t - c[0]) * c[2]) * 0.13
		return clampf(v, -1.0, 1.0))
	var cracks := []
	for i in 9:
		cracks.append(rng.randf() * rng.randf() * 0.6)
	_streams["snap"] = _make(0.9, func(t):
		var v := 0.0
		for c in cracks:
			if t > c:
				v += noise.call() * exp(-(t - c) * 60.0) * 0.7
		lp[2] = lerpf(lp[2], v, 0.55)
		return clampf(lp[2] * 1.3 + sin(TAU * 130.0 * t) * exp(-t * 9.0) * 0.4, -1.0, 1.0))
	_streams["clang"] = _make(1.3, func(t):
		var v := 0.0
		for f in [182.0, 419.0, 663.0, 1127.0, 1790.0]:
			v += sin(TAU * f * t) * exp(-t * (2.0 + f * 0.003)) * 0.24
		return clampf(v + noise.call() * exp(-t * 30.0) * 0.6, -1.0, 1.0))
	_streams["splash"] = _make(1.6, func(t):
		lp[3] = lerpf(lp[3], noise.call(), 0.12)
		var hiss: float = noise.call() * 0.22 * exp(-t * 1.5)
		var bubble := sin(TAU * (90.0 + 40.0 * sin(t * 37.0)) * t) * 0.35 * maxf(0.0, sin(t * 23.0))
		return clampf((lp[3] * 1.8 * exp(-t * 3.0) + hiss + bubble * exp(-t * 1.4)) * minf(1.0, t * 90.0), -1.0, 1.0))
	_streams["whoosh"] = _make(0.45, func(t):
		var k: float = sin(PI * t / 0.45)
		lp[4] = lerpf(lp[4], noise.call(), 0.04 + 0.3 * k * k)
		return clampf(lp[4] * 2.0 * k * k, -1.0, 1.0))
	_streams["boom"] = _make(1.0, func(t): return sin(TAU * (60.0 - 25.0 * t) * t) * exp(-t * 4.0) * 0.9)
	_streams["win"] = _make(1.4, func(t):
		var notes := [523.0, 659.0, 784.0, 1046.0]
		var f: float = notes[mini(int(t / 0.16), 3)]
		return (sin(TAU * f * t) + 0.3 * sin(TAU * f * 2.0 * t)) * 0.3 * minf(1.0, (1.4 - t) * 2.0))
	_streams["fail"] = _make(1.1, func(t):
		var f: float = 260.0 - 130.0 * t
		return signf(sin(TAU * f * t)) * 0.18 * (1.0 - t / 1.1))
	for name in _streams.keys() + ["cheer", "bricks", "bells"]:
		var path: String = LOCAL % name
		if FileAccess.file_exists(path):
			var recording := AudioStreamMP3.new()
			recording.data = FileAccess.get_file_as_bytes(path)
			_streams[name] = recording
	for i in 14:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_players.append(p)
	_streams["tick"] = _make(0.35, func(t): return (sin(TAU * 1175.0 * t) + 0.5 * sin(TAU * 2350.0 * t)) * 0.35 * exp(-t * 9.0))
	var burst := [0.0]
	_streams["firework"] = _make(1.5, func(t):
		if t < 0.45:  # the whistle on the way up
			return sin(TAU * (700.0 + 1500.0 * t) * t) * 0.1 * (t / 0.45)
		var k: float = t - 0.45
		burst[0] = lerpf(burst[0], rng.randf_range(-1.0, 1.0), 0.45)
		var crackle: float = rng.randf_range(-1.0, 1.0) if rng.randf() < 0.02 else 0.0
		return clampf(burst[0] * exp(-k * 7.0) * 1.3 + sin(TAU * 70.0 * k) * exp(-k * 8.0) * 0.7 + crackle * exp(-k * 2.2), -1.0, 1.0))
	var grit := [0.0]
	_tyres = _loop(_looped(1.0, func(t):
		grit[0] = lerpf(grit[0], rng.randf_range(-1.0, 1.0), 0.22)
		return grit[0] * (1.1 + 0.35 * sin(TAU * t * 13.0))), "Engine", -20.0)
	_whine = _loop(_looped(0.5, func(t):
		return sin(TAU * 224.0 * t) * 0.16 + (fmod(t * 168.0, 1.0) - 0.5) * 0.18), "Engine", -17.0)
	engine = AudioStreamPlayer.new()
	engine.bus = "Engine"
	var loop := _make(0.5, func(t):
		return (fmod(t * 56.0, 1.0) - 0.5) * 0.5 + sin(TAU * 112.0 * t) * 0.2 + rng.randf_range(-0.05, 0.05))
	loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
	loop.loop_end = int(0.5 * RATE)
	engine.stream = loop
	engine.volume_db = -13.0
	add_child(engine)

func _make(length: float, wave: Callable) -> AudioStreamWAV:
	var n := int(length * RATE)
	var data := PackedByteArray()
	data.resize(n * 2)
	for i in n:
		var v: float = wave.call(float(i) / RATE)
		data.encode_s16(i * 2, int(clampf(v, -1.0, 1.0) * 30000.0))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = RATE
	s.data = data
	return s

const CHANNELS := ["Voice", "Music", "SFX", "Engine", "Ambience"]
const SETTINGS := "user://volume.cfg"

## 0..100 per channel, 100 = as mixed
static func volume(channel: String) -> float:
	var file := ConfigFile.new()
	file.load(SETTINGS)
	return float(file.get_value("volume", channel, 100.0))

static func set_volume(channel: String, percent: float, remember := true) -> void:
	setup_buses()
	var i := AudioServer.get_bus_index(channel)
	AudioServer.set_bus_mute(i, percent <= 0.0)
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(percent, 0.1) / 100.0))
	if remember:
		var file := ConfigFile.new()
		file.load(SETTINGS)
		file.set_value("volume", channel, percent)
		file.save(SETTINGS)

## A looping player for one of the continuous sounds.
func _loop(stream: AudioStream, bus: String, volume_db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	p.volume_db = volume_db
	p.stream = stream
	add_child(p)
	return p

func _looped(length: float, wave: Callable) -> AudioStreamWAV:
	var s := _make(length, wave)
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = int(length * RATE)
	return s

var _wind: AudioStreamPlayer
var _music: AudioStreamPlayer
var _whine: AudioStreamPlayer
var _tyres: AudioStreamPlayer

## Wind over snow and the sleigh bells.
func winter_ambience(on: bool) -> void:
	sleigh_bells(on)
	if on and not _wind:
		var rng := RandomNumberGenerator.new()
		rng.seed = 21
		var lp := [0.0, 0.0]
		_wind = _loop(_looped(6.0, func(t):
			lp[0] = lerpf(lp[0], rng.randf_range(-1.0, 1.0), 0.05 + 0.03 * sin(TAU * t / 3.0))
			lp[1] = lerpf(lp[1], lp[0], 0.2)
			return lp[1] * (2.2 + 1.1 * sin(TAU * t / 6.0))), "Ambience", -15.0)
	if _wind:
		if on:
			_wind.play()
		else:
			_wind.stop()

func music(on: bool) -> void:
	var path := "res://audio/music_newyear.mp3"
	if on and not _music and ResourceLoader.exists(path):
		var stream: AudioStreamMP3 = load(path)
		stream.loop = true
		_music = _loop(stream, "Music", -10.0)
	if _music:
		if on:
			_music.play()
		else:
			_music.stop()

## sounds that only exist as recordings ("cheer", "bricks") are silent without them
func play(sound: String, volume := 0.0, pitch := 1.0) -> void:
	if not _streams.has(sound):
		return
	var p := _players[_next]
	_next = (_next + 1) % _players.size()
	p.stream = _streams[sound]
	p.volume_db = volume
	p.pitch_scale = pitch
	p.play()

func stop_all() -> void:
	for p in _players:
		p.stop()
	engine_sound(false)
	winter_ambience(false)
	music(false)

var _bells: AudioStreamPlayer

## Looping sleigh bells under a New Year video; silent without the recording.
func sleigh_bells(on: bool) -> void:
	if on and _streams.has("bells"):
		if not _bells:
			_bells = AudioStreamPlayer.new()
			_bells.bus = "Ambience"
			_bells.volume_db = -12.0
			add_child(_bells)
		_streams["bells"].loop = true
		_bells.stream = _streams["bells"]
		_bells.play()
	elif _bells:
		_bells.stop()

func engine_sound(on: bool, speed := 0.0) -> void:
	if on and not engine.playing:
		engine.play()
	elif not on and engine.playing:
		engine.stop()
	for extra in [_tyres, _whine]:
		if on and not extra.playing:
			extra.play()
		elif not on and extra.playing:
			extra.stop()
	# three gears: the revs climb, drop at the shift and climb again
	var gears := clampf(speed / 9.0, 0.0, 2.99)
	var revs := 0.75 + int(gears) * 0.2 + fmod(gears, 1.0) * 0.55
	engine.pitch_scale = revs
	_whine.pitch_scale = revs * 1.01
	_tyres.volume_db = -30.0 + clampf(speed / 25.0, 0.0, 1.0) * 15.0
