class_name Challenge
## Generates a run: which vehicle, how tough the walls are, engine power. Deterministic for a seed.

const MODIFIERS := [
	{"id": "normal", "title": "10 WALLS. HOW FAR?", "toughness": 1.0, "power": 1.0},
	{"id": "turbo", "title": "TURBO MODE!", "toughness": 1.0, "power": 1.3, "strength": 1.2},
	{"id": "reinforced", "title": "REINFORCED WALLS!", "toughness": 1.3, "power": 1.0},
	{"id": "weak", "title": "CHEAP WALLS!", "toughness": 0.75, "power": 1.0},
	{"id": "armored", "title": "ARMORED CAR!", "toughness": 1.0, "power": 1.0, "strength": 1.45},
	{"id": "low_fuel", "title": "WEAK ENGINE!", "toughness": 1.0, "power": 0.7, "strength": 0.9},
]

## material tier of each of the 10 walls: they get harder
const LAYOUT := [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]

static func make(vehicle_id: String, seed_value: int, modifier_id := "") -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	if vehicle_id == "":
		vehicle_id = VehicleCatalog.ORDER[rng.randi() % VehicleCatalog.ORDER.size()]
	var mod: Dictionary = MODIFIERS[rng.randi() % MODIFIERS.size()]
	for m in MODIFIERS:
		if m.id == modifier_id:
			mod = m
	var luck: Array[float] = []
	for i in LAYOUT.size():
		luck.append(rng.randf_range(0.8, 1.2))
	return {"vehicle": vehicle_id, "seed": seed_value, "modifier": mod.id, "title": mod.title,
		"toughness": mod.toughness, "power": mod.power, "strength": mod.get("strength", 1.0), "luck": luck}
