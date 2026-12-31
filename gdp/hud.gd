extends CanvasLayer
## Menus, the few things shown while playing, and what pain, fear and darkness do to the eye.

var main
var o := {}
var stats := false
const PA := Color("efe9d6")
const INK := Color("17180f")
const OL := Color("3f4a2c")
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
var menu := PanelContainer.new()
var intro := Label.new()
var keys := Label.new()
var go := Button.new()
var armb := HBoxContainer.new()
var panel := PanelContainer.new()
var plist := VBoxContainer.new()
var dead := PanelContainer.new()
var end_ := PanelContainer.new()
var elist := GridContainer.new()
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
	_menus()
	state({"mode": "load", "menu": true})

func _menus() -> void:
	menu.add_theme_stylebox_override("panel", _box(Color(OL, .94), 24, 0)); menu.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); menu.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 32); var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.add_theme_constant_override("separation", 9)
	v.add_child(_lab(Label.new(), st, 84, false)); v.get_child(0).text = "Crossroads 1944"
	for l in [[intro, 19], [keys, 16]]: _lab(l[0], b5, l[1], false); l[0].autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(intro); armb.add_theme_constant_override("separation", 7); v.add_child(armb); v.add_child(keys); h.add_child(v)
	var c := VBoxContainer.new(); c.alignment = BoxContainer.ALIGNMENT_END; c.add_theme_constant_override("separation", 8)
	_style(go, true); go.text = "Loading"; go.disabled = true; go.custom_minimum_size = Vector2(230, 60); go.add_theme_font_size_override("font_size", 24); go.add_theme_color_override("font_disabled_color", INK); go.pressed.connect(func(): click("go"))
	c.add_child(go); c.add_child(_btn("Settings", func(): show_panel(true))); upd = load("res://updater.gd").new(); upd.hud = self; add_child(upd); c.add_child(upd.button()); c.add_child(_btn("Quit", func(): get_tree().quit())); h.add_child(c); menu.add_child(h); root.add_child(menu)
	var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; plist.size_flags_horizontal = Control.SIZE_EXPAND_FILL; plist.add_theme_constant_override("separation", 12); sc.add_child(plist); panel.add_child(sc)
	panel.add_theme_stylebox_override("panel", _box(Color(OL, .97), 22)); panel.anchor_left = .5; panel.anchor_right = .5; panel.anchor_top = .06; panel.anchor_bottom = .94; panel.offset_left = -310; panel.offset_right = 310; root.add_child(panel)
	for q in [[dead, "The platoon is finished", "Nobody is left to carry on. Command sends up a fresh group to try this stage again.", "Try again", "retry"], [end_, "You held", "Shermans of the 2nd Armored are coming up through Carentan.", "Play again", "again"]]:
		var p: PanelContainer = q[0]; p.add_theme_stylebox_override("panel", _box(Color(OL, .97), 24)); p.set_anchors_preset(Control.PRESET_CENTER); p.grow_horizontal = Control.GROW_DIRECTION_BOTH; p.grow_vertical = Control.GROW_DIRECTION_BOTH; p.custom_minimum_size = Vector2(460, 0)
		var x := VBoxContainer.new(); x.add_theme_constant_override("separation", 14); var t := _lab(Label.new(), st, 46, false); t.text = q[1]; x.add_child(t)
		var d := _lab(Label.new(), b5, 19, false); d.text = q[2]; d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; x.add_child(d)
		if p == end_: elist.columns = 2; x.add_child(elist)
		var id: String = q[4]; x.add_child(_btn(q[3], func(): click(id), true)); p.add_child(x); root.add_child(p)

func click(id: String) -> void: main.tell({"click": id})
var forced := false
func show_panel(on: bool) -> void: forced = on; _apply()

const NAMES_ := {"level": "Difficulty", "aids": "Game aids: crosshair, ammo count, slow healing", "sens": "Look speed", "voice": "Voices", "mic": "Microphone: hold Tab, or a side mouse button, and speak your orders. Sound stays on this computer and is not saved", "subs": "Subtitles", "blood": "Blood", "quality": "Picture quality", "ups": "Sharp upscaling: draws fewer pixels, rebuilds the detail", "sound": "Sound"}

func _row(k: String, box: Container) -> void:
	for v in main.st.OPT[k]:
		var val: String = v
		box.add_child(_btn(val, func(): main.tell({"opt": {"k": k, "v": val}}), main.st.S[k] == val))

func options() -> void:
	intro.text = main.st.get("intro", ""); keys.text = main.st.get("keys", "") + " Hold Tab and speak to give orders in your own words. F11 window, F3 speed."
	for c in armb.get_children(): c.queue_free()
	var l := _lab(Label.new(), b5, 19, false); l.text = "You carry "; armb.add_child(l); _row("arm", armb)
	for c in plist.get_children(): c.queue_free()
	var t := _lab(Label.new(), st, 36, false); t.text = "Settings" if o.get("menu") else "Paused"; plist.add_child(t)
	var f := HFlowContainer.new(); f.add_theme_constant_override("h_separation", 7); f.add_theme_constant_override("v_separation", 7); plist.add_child(f)
	if o.get("menu"): f.add_child(_btn("Done", func(): show_panel(false), true))
	else:
		f.add_child(_btn("Back to it", func(): click("bres"), true)); f.add_child(_btn("Restart this objective", func(): click("bcp"))); f.add_child(_btn("Restart mission", func(): click("bnew"))); f.add_child(_btn("Quit to desktop", func(): get_tree().quit()))
	for k in NAMES_:
		if not main.st.OPT.has(k): continue
		var b := VBoxContainer.new(); var n := _lab(Label.new(), b6, 18, false); n.text = NAMES_[k]; n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; b.add_child(n)
		var r := HFlowContainer.new(); r.add_theme_constant_override("h_separation", 6); r.add_theme_constant_override("v_separation", 6); _row(k, r); b.add_child(r); plist.add_child(b)
		if k == "ups":
			if dl == null: dl = load("res://dlss.gd").new(); dl.hud = self
			dl.row(b)

func apply_dlss(u: String) -> void:
	if dl == null: dl = load("res://dlss.gd").new(); dl.hud = self
	dl.apply(u)

func progress(t: String) -> void: go.text = t
func loaded() -> void: go.text = "Start mission"; go.disabled = false; go.grab_focus.call_deferred()
func fatal(t: String) -> void:
	go.text = "Could not start"; go.disabled = true; var lg := OS.get_environment("APPDATA").path_join("Crossroads 1944 Godot/logic.log"); intro.text = t + "\n" + (FileAccess.get_file_as_string(lg).right(600) if FileAccess.file_exists(lg) else "") + "\nPlease send this text."; menu.visible = true; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func state(n: Dictionary) -> void:
	var was: bool = o.get("menu", false); o = n; _apply()
	if n.get("panel") and (was or not wrote): options()
	wrote = n.get("panel", false)

func _apply() -> void:
	var play: bool = o.get("hud", false) and not o.get("menu", false)
	menu.visible = o.get("menu", false) and not forced; panel.visible = o.get("panel", false) or forced; dead.visible = o.get("dead", false)
	if end_.visible != o.get("end", false):
		end_.visible = o.get("end", false)
		for c in elist.get_children(): c.queue_free()
		if end_.visible: for r in o.es: for x in r: var l := _lab(Label.new(), b5, 19, false); l.text = str(x); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; elist.add_child(l)
	note.visible = play; note.text = o.get("note", ""); bt.text = o.get("bt", ""); bd.text = o.get("bd", "")
	ammo.visible = play and o.get("aids", false); am.text = "%s  %s" % [o.get("am", ""), o.get("rs", "")]; wn.text = "%s\nGrenades %s" % [o.get("wn", ""), o.get("gn", "")]
	use.visible = play and o.get("use", "") != ""; use.text = o.get("use", ""); bar.size = Vector2(use.size.x * o.get("bar", 0) / 100.0, 5); bar.position = Vector2(0, use.size.y - 5)
	for c in subs.get_children(): c.queue_free()
	if play:
		for s in o.get("subs", []):
			var l := _lab(Label.new(), b5, 20, false); l.text = s; l.add_theme_stylebox_override("normal", _box(Color(INK, .72), 6)); l.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; subs.add_child(l)
	if o.get("hm", "") != "": hm_t = .28; hm_k = o.hm.begins_with("k")
	var cap: bool = o.get("lock", false) and not forced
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
	var on: bool = o.get("ban", false) and o.get("hud", false)
	ban_a = move_toward(ban_a, 1.0 if on else 0.0, dt * 2.0); ban.modulate.a = ban_a
	if hm_t > 0: hm_t -= dt; draw_.queue_redraw()
	draw_.modulate.a = move_toward(draw_.modulate.a, 0.0 if o.get("blk", false) else 1.0, dt * 1.7)
	stat.visible = stats
	if stats: stat.text = "%d frames a second, logic %.1f ms, %s\n%s" % [Engine.get_frames_per_second(), main.t_logic, RenderingServer.get_video_adapter_name(), dl.status() if dl else ""]

func _draw_marks() -> void:
	if not o.get("hud", false): return
	var c := draw_.size / 2.0
	var tk: int = o.get("talk", 0)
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
		if o.get("mk") != null:
			var dx: float = o.mk[0]; var dz: float = o.mk[1]
			var d := clampf(fposmod(rad_to_deg(atan2(dx, -dz)) - hd + 540, 360.0) - 180.0, -56, 56); var x := c.x + d * 2.8
			draw_.draw_colored_polygon(PackedVector2Array([Vector2(x, 24), Vector2(x - 6, 13), Vector2(x + 6, 13)]), GOLD); draw_.draw_string(b5, Vector2(x - 30, 53), "%d m" % roundi(Vector2(dx, dz).length()), HORIZONTAL_ALIGNMENT_CENTER, 60, 13, GOLD)
