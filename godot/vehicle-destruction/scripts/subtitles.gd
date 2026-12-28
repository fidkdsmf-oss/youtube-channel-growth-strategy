class_name Subtitles
extends RichTextLabel
## Shows the line the narrator is saying, a few words at a time, and lights up the spoken word.
## Sits above the bottom area that Shorts covers with its own buttons.

const CHUNK := 4  # words on screen at once

var voice: Voice
var _shown := ""

func _init() -> void:
	bbcode_enabled = true
	scroll_active = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	position = Vector2(60, 1370)
	size = Vector2(900, 190)
	add_theme_font_size_override("normal_font_size", 66)
	add_theme_color_override("default_color", Color.WHITE)
	add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.95))
	add_theme_constant_override("outline_size", 18)

func _process(_delta: float) -> void:
	var out := ""
	var list: Array = Voice.words(voice.key) if voice and voice.key != "" else []
	if not list.is_empty():
		var t := voice.position()
		var current := 0
		for i in list.size():
			if t >= list[i][1]:
				current = i
		# a new group of words starts after CHUNK words or at the end of a sentence
		var from := 0
		var to := list.size()
		var count := 0
		for i in list.size():
			count += 1
			var ends: bool = count >= CHUNK or String(list[i][0]).right(1) in [".", "?", "!", ","] and count >= 2
			if ends or i == list.size() - 1:
				if current <= i:
					to = i + 1
					break
				from = i + 1
				count = 0
		for i in range(from, to):
			var word := String(list[i][0]).to_upper()
			out += ("[color=#ffd21a]%s[/color] " % word) if i == current else (word + " ")
		out = "[center]%s[/center]" % out.strip_edges()
	if out != _shown:
		_shown = out
		text = out
