class_name Sfx
extends Node
## All sounds are synthesised at start-up, so the project needs no audio files.

const RATE := 22050
var _streams := {}
var _players: Array[AudioStreamPlayer] = []
var _next := 0
var engine: AudioStreamPlayer

func _ready() -> void:
	AudioServer.set_bus_volume_db(0, -4.0)  # headroom so recordings do not clip
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	_streams["beep"] = _make(0.18, func(t): return sin(TAU * 620.0 * t) * 0.4 * minf(1.0, (0.18 - t) * 20.0))
	_streams["go"] = _make(0.5, func(t): return (sin(TAU * 930.0 * t) + sin(TAU * 1240.0 * t)) * 0.25 * (1.0 - t / 0.5))
	var lp := [0.0]
	_streams["crash"] = _make(0.9, func(t):
		lp[0] = lerpf(lp[0], rng.randf_range(-1.0, 1.0), 0.35)
		var thud := sin(TAU * (70.0 - 30.0 * t) * t) * exp(-t * 7.0)
		var clatter := rng.randf_range(-1.0, 1.0) * (1.0 if rng.randf() < 0.012 * exp(-t * 2.0) * 20.0 else 0.0)
		return clampf(lp[0] * exp(-t * 5.0) * 1.2 + thud * 0.8 + clatter * 0.3 * exp(-t * 3.0), -1.0, 1.0))
	_streams["win"] = _make(1.4, func(t):
		var notes := [523.0, 659.0, 784.0, 1046.0]
		var f: float = notes[mini(int(t / 0.16), 3)]
		return (sin(TAU * f * t) + 0.3 * sin(TAU * f * 2.0 * t)) * 0.3 * minf(1.0, (1.4 - t) * 2.0))
	_streams["fail"] = _make(1.1, func(t):
		var f: float = 260.0 - 130.0 * t
		return signf(sin(TAU * f * t)) * 0.18 * (1.0 - t / 1.1))
	for i in 6:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_players.append(p)
	engine = AudioStreamPlayer.new()
	var loop := _make(0.5, func(t):
		return (fmod(t * 56.0, 1.0) - 0.5) * 0.5 + sin(TAU * 112.0 * t) * 0.2 + rng.randf_range(-0.05, 0.05))
	loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
	loop.loop_end = int(0.5 * RATE)
	engine.stream = loop
	engine.volume_db = -12.0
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

func play(sound: String, volume := 0.0, pitch := 1.0) -> void:
	var p := _players[_next]
	_next = (_next + 1) % _players.size()
	p.stream = _streams[sound]
	p.volume_db = volume
	p.pitch_scale = pitch
	p.play()

func engine_sound(on: bool, speed := 0.0) -> void:
	if on and not engine.playing:
		engine.play()
	elif not on and engine.playing:
		engine.stop()
	engine.pitch_scale = 0.8 + clampf(speed / 22.0, 0.0, 1.6)
