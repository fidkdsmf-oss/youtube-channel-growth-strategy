class_name Pit
## A trench with glowing lava, built under jumps and bridges. Local z runs from `from` to `to`.

const FLOOR := -4.6
const LEVEL := -3.5

static var _lava: ShaderMaterial

static func lava_material() -> ShaderMaterial:
	if _lava:
		return _lava
	var noise := FastNoiseLite.new()
	noise.seed = 9
	noise.frequency = 0.022
	noise.fractal_octaves = 4
	var img := noise.get_seamless_image(256, 256)
	img.generate_mipmaps()
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
varying vec3 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = world.xz;
	float a = texture(noise, p * 0.045 + vec2(TIME * 0.018, TIME * 0.011)).r;
	float b = texture(noise, p * 0.11 - vec2(TIME * 0.02, -TIME * 0.007)).r;
	float crust = smoothstep(0.38, 0.66, a * 0.55 + b * 0.45);
	float veins = 1.0 - smoothstep(0.0, 0.11, abs(a - b));
	vec3 hot = mix(vec3(1.6, 0.22, 0.0), vec3(3.2, 1.5, 0.15), veins);
	vec3 rock = vec3(0.09, 0.02, 0.01) + vec3(0.5, 0.05, 0.0) * b;
	ALBEDO = mix(hot, rock, crust * (1.0 - veins * 0.8));
}
"""
	_lava = ShaderMaterial.new()
	_lava.shader = shader
	_lava.set_shader_parameter("noise", ImageTexture.create_from_image(img))
	return _lava

static func build(parent: Node3D, from: float, to: float) -> void:
	var half := Arena.PIT_HALF
	var length := to - from
	var mid := (from + to) / 2.0
	var rock := Util.textured("stone", 0.3, Color(0.5, 0.38, 0.32), Vector3.ZERO, true)
	for z in [from - 0.3, to + 0.3]:
		Util.textured_box(parent, Vector3(half * 2.0, 4.7, 0.55), Vector3(0, -2.42, z), rock)
	for x in [-half - 0.3, half + 0.3]:
		Util.textured_box(parent, Vector3(0.55, 4.7, length + 1.2), Vector3(x, -2.42, mid), rock)
	var plane := PlaneMesh.new()
	plane.size = Vector2(half * 2.0, length)
	plane.material = lava_material()
	var mi := MeshInstance3D.new()
	mi.mesh = plane
	mi.position = Vector3(0, LEVEL, mid)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	var pit_floor := StaticBody3D.new()
	parent.add_child(pit_floor)
	Util.collision_box(pit_floor, Vector3(half * 2.0, 0.5, length), Vector3(0, FLOOR, mid))
	for i in maxi(1, int(length / 9.0)):
		var light := OmniLight3D.new()
		light.light_color = Color(1.0, 0.4, 0.08)
		light.light_energy = 3.0
		light.omni_range = 11.0
		light.position = Vector3(0, -1.6, from + (i + 0.5) * length / maxi(1, int(length / 9.0)))
		parent.add_child(light)
	Fx.embers(parent, Vector3(0, LEVEL + 0.3, mid), Vector3(7.0, 0.1, length / 2.0))
	# warning paint along both edges
	for z in [from - 0.75, to + 0.75]:
		for i in 17:
			Util.box(parent, Vector3(0.62, 0.03, 0.42), Vector3(-5.0 + i * 0.625, 0.03, z),
				Color(1.0, 0.72, 0.02) if i % 2 == 0 else Color(0.02, 0.02, 0.02))
