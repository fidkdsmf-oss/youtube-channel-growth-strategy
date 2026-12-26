class_name Voice
extends Node
## Narration from the recorded lines in audio/voice. Lines never overlap; a line that would
## come too late to make sense is dropped.

var _player: AudioStreamPlayer
var _queue := []  # [stream, latest start]
var _free_at := 0.0
var _now := 0.0

func _ready() -> void:
	Sfx.setup_buses()
	_player = AudioStreamPlayer.new()
	_player.bus = "Voice"
	add_child(_player)

static func line(key: String) -> AudioStream:
	var path := "res://audio/voice/%s.mp3" % key
	return load(path) if ResourceLoader.exists(path) else null

func say(key: String, patience := 8.0) -> void:
	var stream := line(key)
	if stream:
		_queue.append([stream, _now + patience])

## drops whatever is being said: results and the ending must not wait
func interrupt() -> void:
	_queue.clear()
	_player.stop()
	_free_at = _now

## t = seconds of finished video (slow motion does not stretch it)
func tick(t: float) -> void:
	_now = t
	while not _queue.is_empty() and t >= _free_at:
		var item: Array = _queue.pop_front()
		if t > item[1]:
			continue
		_player.stream = item[0]
		_player.play()
		_free_at = t + item[0].get_length() + 0.04
