class_name VehicleCatalog
## Data only. strength = how much wall "toughness" the vehicle survives before it is wrecked.
## Body size and wheel positions come from the 3D models in assets/vehicles/.

const ORDER := ["mini", "taxi", "super", "monster", "bus"]

const DATA := {
	"mini": {"name": "MINI CAR", "color": Color(0.02, 0.36, 0.09), "mass": 900.0, "strength": 7.0,
		"engine": 4200.0, "top_speed": 30.0},
	"taxi": {"name": "TAXI", "color": Color(0.85, 0.48, 0.01), "mass": 1500.0, "strength": 12.5,
		"engine": 6600.0, "top_speed": 28.0},
	"super": {"name": "SUPERCAR", "color": Color(0.17, 0.02, 0.4), "mass": 1400.0, "strength": 15.0,
		"engine": 8200.0, "top_speed": 34.0},
	"monster": {"name": "MONSTER TRUCK", "color": Color(0.6, 0.03, 0.02), "mass": 3500.0, "strength": 22.0,
		"engine": 15000.0, "top_speed": 25.0},
	"bus": {"name": "BUS", "color": Color(0.015, 0.13, 0.4), "mass": 7000.0, "strength": 27.5,
		"engine": 28000.0, "top_speed": 23.0},
}
