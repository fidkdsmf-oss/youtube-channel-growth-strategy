class_name ObWall
extends Obstacle
## One of the five brick walls of the classic game.

var wall: BrickWall
var _run: CourseRun

func _ready() -> void:
	wall = BrickWall.new()
	wall.setup(number - 1, data.tier, data.luck)
	wall.reached.connect(_on_reached)
	add_child(wall)
	title = wall.tier.name + "!"
	voice = "t_%d" % data.tier
	color = ChooseDirector.TIER_COLORS[data.tier]

func track(run: CourseRun) -> void:
	_run = run
	wall.track(run.front_z(), run.vehicle.speed())

func _on_reached(w: BrickWall) -> void:
	var drag := clampf(w.toughness * 260.0 / _run.vehicle.mass, 0.04, 0.55)
	_run.hit(self, w.toughness, drag, "wall")
