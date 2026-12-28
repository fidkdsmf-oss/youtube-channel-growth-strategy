class_name Voice
extends Node
## Narration from the recorded lines in audio/voice. Lines never overlap; a line that would
## come too late to make sense is dropped. words.json holds the timing of every spoken word.

var key := ""  # the line being spoken now, "" when silent

var _player: AudioStreamPlayer
var _queue := []  # [key, stream, latest start]
var _free_at := 0.0
var _now := 0.0
var _from := 0.0
var _until := 0.0

static var _words := {}

func _ready() -> void:
	Sfx.setup_buses()
	_player = AudioStreamPlayer.new()
	_player.bus = "Voice"
	add_child(_player)

static func line(name: String) -> AudioStream:
	var path := "res://audio/voice/%s.mp3" % name
	return load(path) if ResourceLoader.exists(path) else null

## [[word, start, end], ...] in seconds from the start of the line
static func words(name: String) -> Array:
	if _words.is_empty():
		var data = JSON.parse_string(FileAccess.get_file_as_string("res://audio/voice/words.json"))
		if data is Dictionary:
			_words = data
	return _words.get(name, [])

func say(name: String, patience := 8.0) -> void:
	var stream := line(name)
	if stream:
		_queue.append([name, stream, _now + patience])

## true while a line is being spoken or waits its turn
func busy() -> bool:
	return not _queue.is_empty() or _now < _until

## seconds into the current line
func position() -> float:
	return _now - _from

## drops whatever is being said: results and the ending must not wait
func interrupt() -> void:
	if key != "" and _now < _until - 0.1:
		print("VOICE cut %s at %.2f, %.2f s unsaid" % [key, _now, _until - _now])
	_queue.clear()
	_player.stop()
	key = ""
	_free_at = _now
	_until = _now

## t = seconds of finished video (slow motion does not stretch it)
func tick(t: float) -> void:
	_now = t
	if key != "" and t >= _until:
		key = ""
	while not _queue.is_empty() and t >= _free_at:
		var item: Array = _queue.pop_front()
		if t > item[2]:
			continue
		key = item[0]
		_player.stream = item[1]
		_player.play()
		_from = t
		_until = t + item[1].get_length()
		_free_at = _until + 0.04
		print("VOICE start %s %.2f length %.2f" % [key, t, item[1].get_length()])
