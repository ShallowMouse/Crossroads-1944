extends CanvasLayer
## Menus, the few things shown while playing, and what pain, fear and darkness do to the eye.

var main
var o := {}
var stats := false
const PA := Color("ece6d6")
const INK := Color("17180f")
const OL := Color("181914")
const GOLD := Color("e8b13a")
var st: FontFile = load("res://font/st.woff2")
var b5: FontFile = load("res://font/b5.woff2")
var b6: FontFile = load("res://font/b6.woff2")
var th := Theme.new()
var root := Control.new()
var over := ColorRect.new()
var draw_ := Control.new()
var note := Label.new()
var bt := Label.new()
var bd := Label.new()
var ban := VBoxContainer.new()
var subs := VBoxContainer.new()
var ammo := VBoxContainer.new()
var am := Label.new()
var wn := Label.new()
var use := Label.new()
var bar := ColorRect.new()
var stat := Label.new()
var menu
var story
var lvl: ProgressBar
var lvt: Label
var hm_t := 0.0
var hm_k := false
var dl
var upd
var ban_a := 0.0
var wrote := false

func _font(f: FontFile, n: String) -> void:
	f.antialiasing = TextServer.FONT_ANTIALIASING_GRAY

func _box(c: Color, pad := 20.0, r := 3) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.set_content_margin_all(pad); return s

func _lab(l: Label, f: FontFile, size: int, shadow := true) -> Label:
	l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", PA)
	if shadow: l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .8)); l.add_theme_constant_override("shadow_offset_y", 1); l.add_theme_constant_override("shadow_outline_size", 4)
	return l

func _btn(t: String, f: Callable, primary := false) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_ALL; _style(b, primary); b.pressed.connect(f); return b

func _style(b: Button, on: bool) -> void:
	for s in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]:
		var c := PA if on else Color(INK, .7)
		if s == "hover": c = c.lightened(.12)
		var x := _box(c, 0); x.content_margin_left = 16; x.content_margin_right = 16; x.content_margin_top = 9; x.content_margin_bottom = 9
		if s == "focus": x.draw_center = false; x.set_border_width_all(2); x.border_color = Color.WHITE
		b.add_theme_stylebox_override(s, x)
	for s in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]: b.add_theme_color_override(s, INK if on else PA)
	b.add_theme_font_override("font", b6); b.add_theme_font_size_override("font_size", 18)

func _ready() -> void:
	_font(st, "st.woff2"); _font(b5, "b5.woff2"); _font(b6, "b6.woff2")
	th.default_font = b5; th.default_font_size = 18
	root.theme = th; root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.set_anchors_preset(Control.PRESET_FULL_RECT); over.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var om := ShaderMaterial.new(); om.shader = load("res://sh/eye.gdshader"); over.material = om
	add_child(over); add_child(root)
	draw_.set_anchors_preset(Control.PRESET_FULL_RECT); draw_.mouse_filter = Control.MOUSE_FILTER_IGNORE; draw_.draw.connect(_draw_marks); root.add_child(draw_)
	_lab(note, b5, 21); note.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE); note.offset_top = 70; note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; root.add_child(note)
	_lab(bt, st, 42); _lab(bd, b5, 19); bd.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; bt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	ban.add_child(bt); ban.add_child(bd); ban.anchor_left = .04; ban.anchor_right = .04; ban.anchor_top = .16; ban.offset_right = 430; root.add_child(ban)
	subs.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); subs.offset_bottom = -90; subs.grow_vertical = Control.GROW_DIRECTION_BEGIN; subs.alignment = BoxContainer.ALIGNMENT_END; root.add_child(subs)
	_lab(am, st, 54); _lab(wn, b5, 19); am.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; wn.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	ammo.add_child(am); ammo.add_child(wn); ammo.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT); ammo.offset_left = -330; ammo.offset_right = -22; ammo.offset_bottom = -14; ammo.grow_vertical = Control.GROW_DIRECTION_BEGIN; root.add_child(ammo)
	_lab(use, b6, 19); use.add_theme_stylebox_override("normal", _box(Color(INK, .7), 13)); use.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; use.anchor_left = .5; use.anchor_right = .5; use.anchor_top = .74; use.anchor_bottom = .74; use.grow_horizontal = Control.GROW_DIRECTION_BOTH; use.custom_minimum_size = Vector2(230, 0); root.add_child(use)
	bar.color = GOLD; use.add_child(bar)
	_lab(stat, b5, 16); stat.position = Vector2(12, 8); root.add_child(stat)
	upd = load("res://updater.gd").new(); upd.hud = self; add_child(upd)
	menu = load("res://menu.gd").new(); menu.hud = self; root.add_child(menu)
	story = load("res://story.gd").new(); root.add_child(story); story.setup(self)
	state({"mode": "load"})

func options() -> void: menu.devices()
func dlss_row(b: VBoxContainer) -> void:
	if dl == null: dl = load("res://dlss.gd").new(); dl.hud = self
	dl.row(b)

func apply_dlss(u: String) -> void:
	if dl == null: dl = load("res://dlss.gd").new(); dl.hud = self
	dl.apply(u)

func progress(t: String) -> void: menu.progress(t)
func loaded() -> void: menu.loaded()
func fatal(t: String) -> void:
	var lg := OS.get_environment("APPDATA").path_join("Crossroads 1944 Godot/logic.log"); menu.fatal(t + "\n" + (FileAccess.get_file_as_string(lg).right(600) if FileAccess.file_exists(lg) else "")); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func state(n: Dictionary) -> void: o = n; _apply()

func _level() -> void:
	if lvl == null or not is_instance_valid(lvl): return
	lvl.value = clampf(sqrt(float(o.get("lv", 0))) * 1.1, 0, 1)
	lvt.text = {"bad": "This microphone could not be opened. Check that Windows lets desktop apps use it.", "miss": "That microphone is not connected, so the Windows default is used."}.get(o.get("mst", ""), "Say something: the bar should move.")

func _apply() -> void:
	var play: bool = o.get("hud", false) and not o.get("menu", false) and not o.get("panel", false)
	menu.update(o); _level()
	note.visible = play; note.text = main.pad.words(o.get("note", "")); bt.text = o.get("bt", ""); bd.text = o.get("bd", "")
	ammo.visible = play and o.get("aids", false); am.text = "%s  %s" % [o.get("am", ""), o.get("rs", "")]; wn.text = "%s\nGrenades %s" % [o.get("wn", ""), o.get("gn", "")]
	use.visible = play and o.get("use", "") != "" and not main.pad.card; use.text = main.pad.words(o.get("use", "")); bar.size = Vector2(use.size.x * o.get("bar", 0) / 100.0, 5); bar.position = Vector2(0, use.size.y - 5)
	for c in subs.get_children(): c.queue_free()
	if play:
		for s in o.get("subs", []):
			var l := _lab(Label.new(), b5, 20, false); l.text = s; l.add_theme_stylebox_override("normal", _box(Color(INK, .72), 6)); l.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; subs.add_child(l)
	if o.get("hm", "") != "": hm_t = .28; hm_k = o.hm.begins_with("k")
	var cap: bool = o.get("lock", false) and not menu.open()
	var m := Input.MOUSE_MODE_CAPTURED if cap else Input.MOUSE_MODE_VISIBLE
	if Input.mouse_mode != m: Input.mouse_mode = m
	draw_.queue_redraw()

func post(hurt: float, sp: float, gr: float, dn: float, ring: float, ads: float, _focus: float) -> void:
	var m: ShaderMaterial = over.material
	over.visible = hurt + sp + dn + gr + ring > .004
	if over.visible: m.set_shader_parameter("hurt", hurt); m.set_shader_parameter("sp", sp); m.set_shader_parameter("dn", dn); m.set_shader_parameter("ring", minf(ring, 1.0))
	var a = main.we.camera_attributes
	a.dof_blur_far_enabled = false

func _process(dt: float) -> void:
	var on: bool = o.get("ban", false) and o.get("hud", false) and not menu.open()
	ban_a = move_toward(ban_a, 1.0 if on else 0.0, dt * 2.0); ban.modulate.a = ban_a
	if hm_t > 0: hm_t -= dt; draw_.queue_redraw()
	draw_.modulate.a = move_toward(draw_.modulate.a, 0.0 if o.get("blk", false) else 1.0, dt * 1.7)
	if stats != stat.visible: RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), stats)
	stat.visible = stats
	if stats:
		var vp := get_viewport(); var o: Vector2i = main.out(); var q := Vector2i(Vector2(o) * vp.scaling_3d_scale)
		stat.text = "%d frames a second, graphics %.1f ms\nLogic: thinking %.1f ms, hand-over %.1f ms, applying %.1f ms, late %.0f%%\nDrawn at %d x %d, picture %d x %d, screen %d x %d\n%s, %d cores\n%s" % [Engine.get_frames_per_second(), RenderingServer.viewport_get_measured_render_time_gpu(vp.get_viewport_rid()), main.t_think, main.t_link, main.t_apply, main.late, q.x, q.y, o.x, o.y, get_window().size.x, get_window().size.y, RenderingServer.get_video_adapter_name(), OS.get_processor_count(), dl.status() if dl else ""]

func _draw_marks() -> void:
	if not o.get("hud", false) or menu.open(): return
	var c := draw_.size / 2.0
	var tk: int = o.get("talk", 0)
	if main.get("pad") and main.pad.card:
		var ls := [["A", "Drag a wounded man"], ["B", "Take morphine"], ["X", "Check ammunition"], ["Y", "Throw smoke"]]
		var q := Vector2(c.x - 170, draw_.size.y - 250); draw_.draw_rect(Rect2(q, Vector2(340, 164)), Color(INK, .74))
		for i in 4: draw_.draw_string(b6, q + Vector2(22, 38 + i * 36), main.pad.named(ls[i][0]), HORIZONTAL_ALIGNMENT_LEFT, 90, 19, PA); draw_.draw_string(b5, q + Vector2(112, 38 + i * 36), ls[i][1], HORIZONTAL_ALIGNMENT_LEFT, 220, 19, PA)
	if tk > 0:
		var w := 190.0; var q := Vector2(c.x - w / 2, draw_.size.y - 74)
		draw_.draw_rect(Rect2(q, Vector2(w, 40)), Color(INK, .72)); draw_.draw_string(b6, q + Vector2(0, 24), "Listening" if tk == 1 else "One moment", HORIZONTAL_ALIGNMENT_CENTER, w, 18, PA)
		if tk == 1: draw_.draw_rect(Rect2(q + Vector2(0, 36), Vector2(w * clampf(sqrt(float(o.get("lv", 0))) * 1.1, 0, 1), 4)), PA)
	if o.get("aids", false):
		var g: float = o.g; var a: float = o.xo
		for d in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]: draw_.draw_line(c + d * g, c + d * (g + 9), Color(PA, a), 2.0)
		if hm_t > 0:
			var hc := (Color("d8492c") if hm_k else Color.WHITE)
			for d in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]: draw_.draw_line(c + d * 5, c + d * 12, Color(hc, minf(1, hm_t * 7)), 2.0)
		if o.get("gw") != null:
			var p := c + Vector2(sin(o.gw) * 110, -cos(o.gw) * 90); draw_.draw_rect(Rect2(p - Vector2(42, 15), Vector2(84, 30)), Color("d8492c")); draw_.draw_string(b6, p + Vector2(-34, 7), "Grenade", HORIZONTAL_ALIGNMENT_CENTER, 68, 18)
	if o.get("cmp", false):
		var W := 340.0; var x0 := c.x - W / 2; var hd := fposmod(rad_to_deg(-float(o.yaw)), 360.0)
		for i in 34: var t := i / 34.0; draw_.draw_rect(Rect2(x0 + t * W, 10, W / 34 + .5, 46), Color(INK, .6 * clampf(minf(t, 1 - t) * 4, 0, 1)))
		for a in range(0, 360, 15):
			var d := fposmod(a - hd + 540, 360.0) - 180.0
			if absf(d) > 58: continue
			var x := c.x + d * 2.8; var al := 1 - absf(d) / 62; var m := a % 90 == 0
			draw_.draw_line(Vector2(x, 14), Vector2(x, 22 if m else 19), Color(PA, al), 2.0 if m else 1.0)
			if a % 45 == 0: draw_.draw_string(b6 if m else b5, Vector2(x - 20, 37), ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][a / 45], HORIZONTAL_ALIGNMENT_CENTER, 40, 17 if m else 13, Color(PA, al))
		if o.get("mks") is Array:
			var k := 0
			for m in o.mks:
				var dr := fposmod(rad_to_deg(atan2(m[0], -m[1])) - hd + 540, 360.0) - 180.0; var x2 := c.x + clampf(dr, -56, 56) * 2.8; var al2 := 1.0 if absf(dr) < 50 else .45
				draw_.draw_colored_polygon(PackedVector2Array([Vector2(x2, 24), Vector2(x2 - 6, 13), Vector2(x2 + 6, 13)]), Color(GOLD, al2))
				if absf(dr) < 17: draw_.draw_string(b5, Vector2(x2 - 130, 118 + k * 21), "%s, %d m" % [m[2], roundi(Vector2(m[0], m[1]).length())], HORIZONTAL_ALIGNMENT_CENTER, 260, 17, GOLD); k += 1
		elif o.get("mk") != null:
			var dx: float = o.mk[0]; var dz: float = o.mk[1]
			var d := clampf(fposmod(rad_to_deg(atan2(dx, -dz)) - hd + 540, 360.0) - 180.0, -56, 56); var x := c.x + d * 2.8
			draw_.draw_colored_polygon(PackedVector2Array([Vector2(x, 24), Vector2(x - 6, 13), Vector2(x + 6, 13)]), GOLD); draw_.draw_string(b5, Vector2(x - 30, 53), "%d m" % roundi(Vector2(dx, dz).length()), HORIZONTAL_ALIGNMENT_CENTER, 60, 13, GOLD)
