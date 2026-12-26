extends SceneTree
## Renders the car pictures used in the choice cells: assets/ui/car_<id>.png
##   godot -s res://tools/make_portraits.gd      (needs a display, not --headless)

const SIZE := Vector2i(480, 340)
const VIEW := Vector3(1.0, 0.42, 0.8)  # from the front left, slightly above

var _ids: Array = []
var _view: SubViewport
var _frames := 0

func _initialize() -> void:
	_ids = ["mini", "taxi", "super", "monster", "bus"]

func _next() -> void:
	if _view:
		_view.queue_free()
	_view = SubViewport.new()
	_view.size = SIZE
	_view.own_world_3d = true
	_view.transparent_bg = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	var env := Environment.new()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.8, 0.9)
	env.ambient_light_energy = 0.9
	var world := WorldEnvironment.new()
	world.environment = env
	_view.add_child(world)
	for dir in [Vector3(-40, 35, 0), Vector3(-25, -60, 0)]:
		var light := DirectionalLight3D.new()
		light.rotation_degrees = dir
		light.light_energy = 0.9
		_view.add_child(light)
	var id: String = _ids[_frames / 8]
	var model: Node3D = load("res://assets/vehicles/%s.glb" % id).instantiate()
	_view.add_child(model)
	if id == "taxi":
		var v := Vehicle.new()
		v.setup(id)
		var sign_node: Node3D = v._sign
		sign_node.get_parent().remove_child(sign_node)
		model.add_child(sign_node)
		v.free()
	var box := AABB()
	for m in model.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = m.global_transform * m.get_aabb()
		box = b if box.size == Vector3.ZERO else box.merge(b)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	_view.add_child(cam)
	cam.position = box.get_center() + VIEW.normalized() * 30.0
	cam.look_at(box.get_center())
	var low := Vector2(1e9, 1e9)
	var high := -low
	for i in 8:
		var p: Vector3 = cam.global_transform.affine_inverse() * box.get_endpoint(i)
		low = low.min(Vector2(p.x, p.y))
		high = high.max(Vector2(p.x, p.y))
	var middle := (low + high) / 2.0
	cam.position += cam.global_transform.basis.x * middle.x + cam.global_transform.basis.y * middle.y
	var extent := high - low
	cam.size = maxf(extent.y, extent.x * SIZE.y / SIZE.x) * 1.04
	cam.current = true

func _process(_delta: float) -> bool:
	if _view == null:  # the root viewport is only in the tree from the first frame on
		_next()
		return false
	_frames += 1
	if _frames % 8 == 0:
		var id: String = _ids[_frames / 8 - 1]
		_view.get_texture().get_image().save_png("res://assets/ui/car_%s.png" % id)
		if _frames / 8 >= _ids.size():
			return true
		_next()
	return false
