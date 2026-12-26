class_name ResultsLog
## Appends every finished run to user://results.json

const PATH := "user://results.json"

static func read() -> Array:
	if not FileAccess.file_exists(PATH):
		return []
	var data = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return data if data is Array else []

static func add(result: Dictionary) -> void:
	var all := read()
	var entry := result.duplicate()
	entry["date"] = Time.get_datetime_string_from_system()
	all.append(entry)
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(all, "  "))
