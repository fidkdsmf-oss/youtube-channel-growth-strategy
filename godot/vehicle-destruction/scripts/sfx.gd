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
	for bus in ["Voice", "SFX"]:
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
	engine = AudioStreamPlayer.new()
	engine.bus = "SFX"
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
	engine.stop()
	sleigh_bells(false)

var _bells: AudioStreamPlayer

## Looping sleigh bells under a New Year video; silent without the recording.
func sleigh_bells(on: bool) -> void:
	if on and _streams.has("bells"):
		if not _bells:
			_bells = AudioStreamPlayer.new()
			_bells.bus = "SFX"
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
	engine.pitch_scale = 0.8 + clampf(speed / 22.0, 0.0, 1.6)
