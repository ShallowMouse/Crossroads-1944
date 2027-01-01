extends SceneTree
## shows the menus alone, over a still picture
func key(k: int, down := true) -> void:
	for d in [true, false]:
		var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = d; Input.parse_input_event(e); await _w(.12)
func joy(b: int) -> void:
	for d in [true, false]:
		var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = d; Input.parse_input_event(e); await _w(.12)
func say(h, t: String) -> void:
	var f = root.gui_get_focus_owner(); print("AT ", t, " -> ", h.menu.now, " | ", (f.get("name_") if f and f.get("name_") else f.text if f and f.get("text") else f), " = ", f.get("val") if f else "")
func ways(h) -> void:
	var u = h.menu; h.state({"mode": "menu", "menu": true}); await say(h, "title"); await key(KEY_B); await _w(.4); await say(h, "any key"); await key(KEY_DOWN); await say(h, "down"); await key(KEY_ENTER); await _w(.4); await say(h, "enter")
	await key(KEY_RIGHT); await say(h, "right"); await key(KEY_E); await _w(.4); await key(KEY_RIGHT); await say(h, "controls, look speed up"); await key(KEY_DOWN); await key(KEY_DOWN); await say(h, "to Forward"); await key(KEY_ENTER); await say(h, "waiting"); await key(KEY_S); await say(h, "now S"); print("BINDS ", u.binds, " W->", u.action(KEY_W, "KeyW"), " S->", u.action(KEY_S, "KeyS"), " names ", u.keyname("KeyW"), u.keyname("KeyS")); u.binds.clear(); u.keep()
	await key(KEY_ESCAPE); await _w(.4); await say(h, "esc"); await joy(JOY_BUTTON_DPAD_DOWN); await say(h, "pad down"); await joy(JOY_BUTTON_DPAD_UP); await joy(JOY_BUTTON_A); await _w(.4); await say(h, "pad A"); await joy(JOY_BUTTON_B); await _w(.4); await say(h, "pad B")
	h.state({"mode": "play", "hud": true}); await _w(.3); await say(h, "playing"); h.state({"mode": "play", "hud": true, "panel": true, "ph": 0}); await _w(.3); await say(h, "paused"); await key(KEY_DOWN); await key(KEY_ENTER); await _w(.3); await say(h, "settings from pause"); await key(KEY_ESCAPE); await _w(.3); await say(h, "back"); await key(KEY_ESCAPE)
	u.show_("settings"); await _w(.4)
	var e := InputEventMouseMotion.new(); e.position = Vector2(700, 340); e.global_position = e.position; Input.parse_input_event(e); await _w(.2); await say(h, "mouse over")
	for d in [true, false]: var c := InputEventMouseButton.new(); c.button_index = 1; c.pressed = d; c.position = Vector2(1090, 340); c.global_position = c.position; Input.parse_input_event(c); await _w(.1)
	await say(h, "mouse click right arrow"); quit()
class M extends Node:
	var st := {}
	var pad = load("res://pad.gd").new(); var ev := []
	var srv; var t_logic := 0.0; var we
	const KEYS := {KEY_ESCAPE: "Escape", KEY_SPACE: "Space", KEY_SHIFT: "ShiftLeft", KEY_CTRL: "ControlLeft", KEY_ALT: "AltLeft", KEY_TAB: "Tab"}
	func tell(o) -> void: if not o.has("ui"): print("TELL ", o)
func _initialize() -> void:
	var m := M.new(); root.add_child(m); var im := TextureRect.new(); im.texture = ImageTexture.create_from_image(Image.load_from_file("/tmp/scene1.png")); im.set_anchors_preset(Control.PRESET_FULL_RECT); im.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; im.expand_mode = 1
	var cl := CanvasLayer.new(); cl.layer = -1; cl.add_child(im); m.add_child(cl)
	m.st = JSON.parse_string(FileAccess.get_file_as_string("/tmp/mst.json"))
	var h = load("res://hud.gd").new(); h.main = m; m.pad.main = m; m.pad.hud = h; m.add_child(h); await _w(.2)
	var u = h.menu; u.progress("Opening the picture"); await _w(.6); await shot("load"); h.loaded(); await _w(3.0); await shot("title")
	if OS.has_environment("STICK"):
		h.state({"mode": "menu", "menu": true}); u.show_("main"); await _w(1.0); await say(h, "start")
		for v in [.3, .7, .9, 1.0, .95, 1.0, .6, .4, .2, 0.0]: var e := InputEventJoypadMotion.new(); e.axis = 1; e.axis_value = v; Input.parse_input_event(e); await _w(.03)
		await say(h, "one push down"); u.show_("settings"); await _w(.6); await say(h, "settings")
		for v in [.5, 1.0, 1.0]: var e := InputEventJoypadMotion.new(); e.axis = 1; e.axis_value = v; Input.parse_input_event(e); await _w(.03)
		await _w(.9); var e2 := InputEventJoypadMotion.new(); e2.axis = 1; e2.axis_value = 0; Input.parse_input_event(e2); await say(h, "held about a second"); quit(); return
	if OS.has_environment("WAYS"): await ways(h); return
	var o := {"mode": "menu", "menu": true}; h.state(o); u.show_("main"); await _w(1.2); await shot("main")
	u.show_("brief"); await _w(4.5); await shot("brief")
	if OS.has_environment("REP"):
		var men := []; var nm := ["Aitken", "Barlow", "Cullen", "Duggan", "Eastwood", "Fenton", "Gillies", "Harcourt", "Inglis", "Jamieson", "Keogh", "Lawson", "Mcleod", "Naylor", "Ogilvie", "Parata", "Quinlan"]
		for i2 in nm.size(): men.append(["Rfn. " + nm[i2], ["Lewis gun", "Lewis No 2", "Rifle"][mini(i2, 2)], ["Killed", "Unhurt", "Wounded", "Hit, stayed"][i2 % 4], "In the left leg" if i2 % 2 == 0 else "", "The second wall" if i2 % 2 == 0 else "", i2 % 5, 1])
		h.state({"mode": "win", "end": true, "es": [["Time in action", "14 min 20 s"], ["Our dead and wounded", "9"], ["Prisoners", "6"]], "rp": {"st": [["The outer work", 240, 4, 8], ["The second wall", 187, 7, 7], ["The sluice bridge", 307, 2, 12], ["Into the town", 120, 1, 6]], "you": [164, 20, 1, 5, 6, 2], "men": men}}); await _w(3.0); await shot("end"); u._report("end"); await _w(2.0); await shot("rep"); quit(); return
	for i in 6: u.tab = i; u.show_("settings"); await _w(.9); await shot("set%d" % i)
	for r in u.hold.find_children("*", "", true, false): if r.get("kind") == "list": u._choose(r, "inp"); break
	h.o.lv = .1; h.o.mst = "ok"; await _w(.5); await shot("pick")
	var p := {"mode": "play", "hud": true, "panel": true, "paused": true, "ph": 1, "pos": [12.0, -18.0], "yaw": -.5, "men": 9, "bt": "0715. Rue de l'Octroi", "bd": "They have pulled back up the street. Clear it house by house."}
	p.sq = [["Sgt. Holloway", "Machine gun", "Veteran", .84, 5], ["Pfc. Jarrett", "Radio", "Seasoned", .7, 1], ["Pvt. Brill", "Rifle", "Hit", .6, 2], ["Pvt. Orr", "Bazooka", "Killed", .5, 0], ["Pvt. Abbott", "Rifle", "New", .2, 0], ["Pvt. Pell", "Rifle", "New", .2, 0], ["Cpl. Vance", "Rifle", "Steady", .5, 0], ["Pvt. Upton", "Rifle", "Steady", .5, 3], ["Pvt. Sayer", "Rifle", "Sent back", .5, 0], ["Pfc. Pruitt", "Ammunition", "Down", .5, 1], ["Pvt. Tolland", "Rifle", "Steady", .5, 0]]; u.back_to = ""; u.now = ""; h.state(p); await _w(2.0); await shot("pause")
	h.state({"mode": "dead", "dead": true}); await _w(1.5); await shot("dead")
	h.state({"mode": "win", "end": true, "es": [["Time in action", "31 min 12 s"], ["Our dead and wounded", 14], ["Still standing", 9], ["Enemy dead and wounded", 38], ["Casualties you brought back", 2], ["Prisoners", 3], ["Shots fired", 146], ["Hits", 31]]}); await _w(2.0); await shot("end")
	m.pad.card = true; m.pad.on = true; h.state({"mode": "play", "hud": true, "use": "Hold F to treat his wound", "note": "Squad, move up there", "g": 14, "xo": 0, "talk": 1, "lv": .1}); await _w(1.0); await shot("play"); quit()
func _w(s: float): await create_timer(s).timeout
func shot(n: String): await process_frame; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png("/tmp/k_%s.png" % n)
