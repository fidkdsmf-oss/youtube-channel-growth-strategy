class_name VehicleCatalog
## Data only. strength = how much wall "toughness" the vehicle survives before it is wrecked.

const ORDER := ["mini", "taxi", "monster", "bus"]

const DATA := {
	"mini": {"name": "MINI CAR", "color": Color("ffd21f"), "mass": 900.0, "strength": 7.0,
		"size": Vector3(1.9, 1.0, 3.0), "wheel_radius": 0.42, "wheel_width": 0.3, "engine": 4200.0, "top_speed": 30.0},
	"taxi": {"name": "TAXI", "color": Color("ff9a14"), "mass": 1500.0, "strength": 12.5,
		"size": Vector3(2.2, 1.05, 4.3), "wheel_radius": 0.48, "wheel_width": 0.34, "engine": 6600.0, "top_speed": 28.0},
	"monster": {"name": "MONSTER TRUCK", "color": Color("32c24d"), "mass": 3500.0, "strength": 22.0,
		"size": Vector3(2.6, 1.25, 4.4), "wheel_radius": 1.0, "wheel_width": 0.75, "engine": 15000.0, "top_speed": 25.0},
	"bus": {"name": "BUS", "color": Color("ee3b2b"), "mass": 7000.0, "strength": 27.5,
		"size": Vector3(2.8, 2.4, 8.4), "wheel_radius": 0.65, "wheel_width": 0.5, "engine": 28000.0, "top_speed": 23.0},
}
