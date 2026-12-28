class_name Publish
## English title, description and tags for a filmed course, ready to paste into YouTube.

const TITLES := {
	"walls": ["Which Car Breaks All 10 Walls?", "4 Cars vs 10 Walls", "Which Car Hits Hardest?"],
	"gauntlet": ["Which Car Survives EVERYTHING?", "4 Cars, 1 Impossible Road", "Can ANY Car Finish This?"],
	"lava": ["Which Car Can Jump the Lava?", "4 Cars vs Giant Lava Jumps", "Who Makes the Longest Lava Jump?"],
	"bridge": ["Which Car Can Cross This Bridge?", "Too Heavy to Cross?", "4 Cars vs The Weakest Bridge"],
	"boom": ["Which Car Survives the Explosions?", "4 Cars vs The Explosive Road", "Only the Toughest Survives"],
}
const EMOJI := {"walls": "🧱💥", "gauntlet": "🚗💥", "lava": "🌋🔥", "bridge": "🌉😳", "boom": "💣💥"}
const TAGS := {
	"walls": "car vs wall, wall crash",
	"gauntlet": "obstacle course, which car survives",
	"lava": "lava jump, car jump",
	"bridge": "bridge collapse, weight limit",
	"boom": "explosion, exploding barrels",
}
const CREDITS := {
	"mini": "\"Mazda 3 Hatchback vector\" by Antonis_zks - https://sketchfab.com/3d-models/4a169a5dec9f4407a47aa9b74f6bf5e4",
	"taxi": "\"Volvo 240 styled sedan car downloadable\" by Libau Media - https://sketchfab.com/3d-models/66697669831b47cea7874fc8c4544e74",
	"monster": "\"[Monster Truck Game] Bootleg Bigfoot\" by Jorma Rysky (Joona Venäläinen) - https://sketchfab.com/3d-models/33098ac994d7437f83c235033b849bc6",
	"bus": "\"indonesian bus Ecoline\" by agungkuncoro13021986 - https://sketchfab.com/3d-models/fda12812ab1147b79c1a6c7aa3adc5f8",
}
const SCENERY := [
	"\"Pine tree\" by Andriy Shekh - https://sketchfab.com/3d-models/e52769d653cd4e52a4acff3041961e65",
	"\"Spruce\" and \"Pine Tree\" by evolveduk - https://sketchfab.com/evolveduk",
	"\"Tree For Games\" by Daniel Gryningstjerna - https://sketchfab.com/3d-models/f91d3c3c527d47fdb217c291e4c7df4b",
	"\"Guard Rail\" by Evan Hiltz - https://sketchfab.com/3d-models/a3998ee806264420b00c245df7c46f2f",
	"\"Worn Traffic Cone\" by Kuutti Siitonen - https://sketchfab.com/3d-models/1cbffb4169684e5a84ba186882bd55d7",
]

static func car_credit(id: String) -> String:
	return CREDITS.get(id, "\"Car Concept\" by Eric Chadwick, (c) 2024 Darmstadt Graphics Group GmbH - https://github.com/KhronosGroup/glTF-Sample-Assets")

static func text(course: Dictionary) -> String:
	var mode: String = course.mode
	var titles: Array = TITLES[mode]
	var holiday: bool = course.get("theme", "") == "holiday"
	var title: String = "%s %s #shorts" % [course.get("title", titles[int(course.seed) % titles.size()]), EMOJI[mode]]
	if holiday and not course.has("title"):
		title = "Which Car Makes It to 2027? 🎆🚗 #shorts"
	var names: Array = course.cars.map(func(id): return VehicleCatalog.DATA[id].name.to_lower())
	var lineup: String = ", ".join(names.slice(0, -1)) + " or " + names[-1]
	lineup = lineup.left(1).to_upper() + lineup.substr(1)
	var lines := [
		"TITLE",
		title,
		"",
		"DESCRIPTION",
		"%s: which one did you pick? Comment your number 👇" % lineup,
		"An original crash game built in Godot. The narrator is an AI voice.",
		"#shorts #chooseone #carcrash #cargame" + (" #newyear" if holiday else ""),
		"",
		"3D models (CC BY 4.0, modified):",
	]
	for id in course.cars:
		lines.append(car_credit(id))
	lines.append_array(SCENERY)
	lines.append_array(["", "TAGS", "choose one, %s, monster truck, car crash game, shorts" % TAGS[mode],
		"", "SETTINGS", "Category: Gaming. Made for kids: No.", "Scenario: mode=%s seed=%d cars=%s" % [mode, course.seed, ",".join(course.cars)]])
	return "\n".join(lines) + "\n"
