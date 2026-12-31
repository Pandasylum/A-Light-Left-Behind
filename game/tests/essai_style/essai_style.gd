extends Node3D
## Essai de style : la même étagère basse, réaliste simplifiée puis peinte, propre puis sale.
## Ouvrir essai_style.tscn et lancer avec F6. Touches 1 à 4 : gros plan, 0 : vue d'ensemble.

const DIR := "res://tests/essai_style/"
const VARIANTS := [
	["reel_propre", "Réaliste - propre"], ["reel_sale", "Réaliste - sale"],
	["peint_propre", "Peint - propre"], ["peint_sale", "Peint - sale"],
]
const SPACING := 1.6

var _camera := Camera3D.new()


func _ready() -> void:
	_box(Vector3(9, 0.1, 5), Vector3(0, -0.05, 1.4), Color(0.22, 0.17, 0.13))
	_box(Vector3(9, 3, 0.1), Vector3(0, 1.5, -0.5), Color(0.55, 0.52, 0.46))
	for i in VARIANTS.size():
		_shelf(i)
	for x in [-1.6, 1.6]:
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(x, 2.1, 1.3)
		lamp.light_color = Color(1.0, 0.78, 0.52)
		lamp.light_energy = 2.2
		lamp.omni_range = 6.0
		lamp.shadow_enabled = true
		add_child(lamp)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.05, 0.05, 0.07)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.55, 0.6, 0.75)
	env.environment.ambient_light_energy = 0.45
	env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	add_child(env)
	_camera.fov = 50.0
	add_child(_camera)
	_view(-1)
	var args := OS.get_cmdline_user_args()
	if args.size() == 2:  # capture : -- <vue -1..3> <fichier.png>
		_view(args[0].to_int())
		for i in 10:
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(args[1])
		get_tree().quit()


func _unhandled_key_input(event: InputEvent) -> void:
	var key := (event as InputEventKey).physical_keycode
	if event.is_pressed() and key >= KEY_0 and key <= KEY_4:
		_view(key - KEY_1)


func _view(i: int) -> void:
	var x := (i - 1.5) * SPACING
	_camera.position = Vector3(x, 1.35, 1.7) if i >= 0 else Vector3(0, 1.7, 3.9)
	_camera.look_at(Vector3(x if i >= 0 else 0.0, 0.45, 0))


func _shelf(i: int) -> void:
	var id: String = VARIANTS[i][0]
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = load(DIR + id + ".png")
	mat.roughness = 1.0 if id.begins_with("peint") or id.ends_with("sale") else 0.7
	if id.begins_with("reel"):
		mat.normal_enabled = true
		mat.normal_texture = load(DIR + "reel_normal.png")
	var shelf: Node3D = load(DIR + "etagere_essai.glb").instantiate()
	for mesh in shelf.find_children("*", "MeshInstance3D"):
		mesh.material_override = mat
	shelf.position.x = (i - 1.5) * SPACING
	add_child(shelf)
	var label := Label3D.new()
	label.text = VARIANTS[i][1]
	label.font_size = 40
	label.pixel_size = 0.003
	label.position = Vector3(shelf.position.x, 1.08, 0)
	add_child(label)


func _box(size: Vector3, pos: Vector3, color: Color) -> void:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 1.0
	mesh.material = mat
	node.mesh = mesh
	node.position = pos
	add_child(node)
