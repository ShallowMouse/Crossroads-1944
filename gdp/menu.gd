extends Control
## Title, briefing, settings, pause and debrief. One screen at a time over the live scene.
## Orders are drawn on the map the way they were in 1944: ourselves in blue pencil, the enemy in red.

const BONE := Color("ece6d6")
const DIM := Color("a8a496")
const FAINT := Color("ece6d6", .16)
const COAL := Color("0c0d0a")
const RED := Color("d5482f")
const BLUE := Color("2c56a0")
const CFG := "user://options.cfg"
var hud
var main
var st: FontFile
var b5: FontFile
var b6: FontFile
var bg := ColorRect.new()
var hold := Control.new()          # the screen now showing
var foot := HBoxContainer.new()
var now := ""
var back_to := ""
var ready_ := false
var pad := false
var tab := 0
var bad := ""
var load_t := "Loading"
var load_p := 0.0
var binding = null
var picker = null
var cfg := {"mode": "Fullscreen", "res": "Your screen", "story": 0, "told": false, "vsync": "On", "speed": "Faster", "cap": "Off", "fov": 62.0, "bright": 1.0, "psens": 1.0, "dead": .12, "pinv": "Off", "rumble": "On", "sticks": "Normal", "trig": "Normal", "glyph": "Auto", "lay": "Default", "pad": "Any", "mus": .6, "duck": "On", "battle": "Carentan"}
var binds := {}
var des := Label.new()
var dtt := Label.new()
var dex := VBoxContainer.new()
var amt := {"blur": 0.0, "dim": 1.0, "side": 0.0}
var goal := {"blur": 0.0, "dim": 1.0, "side": 0.0}

const ACT := [["KeyW", "Forward"], ["KeyS", "Back"], ["KeyA", "Left"], ["KeyD", "Right"], ["ShiftLeft", "Run, or steady your aim"], ["KeyC", "Crouch"], ["KeyZ", "Lie down"], ["Space", "Climb over"], ["KeyQ", "Lean left"], ["KeyE", "Lean right"], ["KeyR", "Reload"], ["KeyT", "Check ammunition"], ["Digit1", "First weapon"], ["Digit2", "Second weapon"], ["KeyG", "Throw grenade"], ["KeyH", "Throw smoke"], ["Digit3", "Bayonet, or rifle butt"], ["KeyF", "Use, treat or pick up"], ["KeyJ", "Take morphine"], ["KeyY", "Drag a wounded man"], ["Tab", "Speak an order"], ["KeyV", "Send the squad"], ["KeyX", "Squad, hold"], ["KeyB", "Squad, follow"], ["KeyN", "Call the mortars"], ["KeyM", "Compass"]]
## the battles. Each has its own logic file, map, light and words
const BT := {
	"The Drop": {"js": "drop.mjs", "map": "map44", "mus": "m1944", "box": [-118.0, 140.0, -55.1, 196.0], "place": "Over the Cotentin, Normandy. 6 June 1944, 0115.",
		"go": "Jump into Normandy", "hint": "6 June 1944, a quarter past one in the morning. Jump with the 506th, land alone in the wrong place, and find your squad in the dark.",
		"head": "The night drop", "brief": "The 2nd Battalion, 506th is to land west of Sainte-Marie-du-Mont. Cloud and flak will see to it that you do not. One click of the cricket asks who is there, and two clicks is a friend. Anyone without a cricket gets Flash, and answers Thunder.",
		"obj": ["Jump, and call in whoever is near", "Gun, wires, bundle, crossroads: do what you can, then report at the church"],
		"end": "No longer alone", "endt": "You have part of a squad again, and you have already done some harm. It is still dark. Somewhere to the south is Carentan.",
		"way": [[[-112, 6], [-84, 4], [-58, 2]], [[-36, 14], [34, 52], [88, 128]]], "aim": [[-44, 2], [104, 146]], "num": [[-20, 110], [-130, -30]], "hold": -1},
	"Carentan": {"js": "core.mjs", "map": "map", "mus": "m1944", "box": [-118.0, 104.0, -132.0, 84.0], "place": "Carentan, Normandy. 12 June 1944.",
		"go": "Fight for Carentan", "hint": "June 1944. Take the junction with the 506th, street by street, and hold it against the counter-attack.",
		"head": "The road junction", "brief": "The 506th comes down the road from Auvers at first light. The junction outside Carentan has to be ours, and stay ours. If you fall, the next man carries on.",
		"obj": ["Get down the road and into the houses at the fork", "Clear the Rue de l’Octroi, house by house", "Put a charge on the anti-tank gun", "Hold the junction until the 2nd Armored arrives"],
		"end": "The junction held", "endt": "Shermans of the 2nd Armored are coming up through Carentan. The road between the beaches stays open.",
		"way": [[[-78, 18.4], [-17.3, 3.6], [-4, .6]], [[-1, -3], [15, -29], [30, -55]], [[34.4, -63], [45, -80], [49, -88]], []], "aim": [[4, -3], [33, -60], [50.6, -92.2], [0, 3]], "num": [[-20, -62], [-104, 16], [64, 24], [84, 74]], "hold": 3},
	"Le Quesnoy": {"js": "quesnoy.mjs", "map": "map18", "mus": "m1918", "box": [-176.0, 104.0, -118.0, 154.4], "place": "Le Quesnoy, France. 4 November 1918.",
		"go": "Storm Le Quesnoy", "hint": "November 1918. Go over the walls of a fortress town with the New Zealand Rifle Brigade, by ladder.",
		"head": "Over the walls", "brief": "The town is surrounded, and the garrison will not give in. Our guns must leave it alone: thousands of French people live inside. The New Zealand Rifle Brigade will have to climb.",
		"obj": ["Put the ladder up and clear the outer work", "Do it again at the second wall", "Climb from the sluice bridge onto the ramparts", "Take the guard post and get into the town"],
		"end": "Le Quesnoy is free", "endt": "The garrison has laid down its arms, and people are coming out of the cellars. One week later the war was over.",
		"way": [[[-157, 38], [-133, 41], [-104, 36]], [[-90, 36], [-50, 45], [-16, 45]], [[-8, 38], [-6, 14], [1, 1], [6, -6]], [[13, -8], [32, -10], [52, 3]]], "aim": [[-112, 38], [-7, 47], [11, -9], [61, 6]], "num": [[-10, -76], [-6, 56], [-66, -44], [44, -40]], "hold": -1},
	"New ground": {"js": "skirmish.mjs", "map": "gen", "mus": "m1944", "box": [-118.0, 140.0, -55.1, 196.0], "place": "Somewhere in the hedges, Normandy. June 1944.",
		"go": "New ground", "hint": "A test battle on ground that has never existed before. The lanes, hedges, farms, hamlet, weather and enemy are made new every time, by the rules of the real country.",
		"head": "New ground", "brief": "No photographs, no good map, and nobody who has been up there and come back. This is what the scouts could draw. You will not know where they are until they fire.",
		"obj": ["Get up the lane", "Clear the hamlet", "Follow them to the far end", "Hold it when they come back"],
		"end": "You held it", "endt": "Nobody will remember the name of this place. Make new ground from the briefing and it will be somewhere else.",
		"way": [[], [], [], []], "aim": [[0, 0], [0, 0], [0, 0], [0, 0]], "num": [[40, -40], [-110, 30], [40, 60], [60, -60]], "hold": 3}}
const MEM := {"place": "As he told it.", "go": "", "head": "As he told it", "brief": "", "end": "", "endt": "", "mem": true}
const BRD := {"js": "bellevue.mjs", "map": "gen", "way": [[], [], [], []], "aim": [[0, 0], [0, 0], [0, 0], [0, 0]]}
func bt() -> Dictionary: return BT["Le Quesnoy"].merged(MEM, true).merged(BRD, true) if cfg.battle == "Boards" else BT["Le Quesnoy"].merged(MEM, true) if cfg.battle == "Memory" else BT.get(cfg.battle, BT["Carentan"])
## the other battle needs its own ground and its own men, so the old ones are cleared away and the new ones loaded in their place, in the same window
## the builder's check that changing battle really brings the game back
func _swaptest() -> void:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < 15000: await get_tree().process_frame
	printerr("SWITCHING after ", Time.get_ticks_msec(), " ms"); battle(OS.get_environment("CR_SWAP") if OS.has_environment("CR_SWAP") else "Le Quesnoy" if cfg.battle != "Le Quesnoy" else "Carentan")
func battle(k: String) -> void:
	if k == cfg.battle: show_("brief"); return
	cfg.battle = k; keep(); printerr("SWITCH ", k); show_("load"); await get_tree().process_frame; await get_tree().process_frame; main.swap()

const GUN := {"SMLE": ["smle", "Short Magazine Lee-Enfield", "Ten rounds, loaded five at a time, and a bolt worked by hand between shots. A trained man gets off fifteen aimed shots a minute."], "Rifle": ["garand", "M1 Garand", "Eight rounds, one shot for each pull of the trigger. It hits hard right across this town, and the empty clip rings out when it is done."], "Carbine": ["carbine", "M1A1 carbine", "Fifteen light rounds and a folding stock, made for men who jump. Quick to bring up, weaker at a distance."], "Thompson": ["thompson", "M1A1 Thompson", "Thirty rounds, fully automatic. The best thing to be holding inside a house, and little use down a long street."]}

# ---------------------------------------------------------------- drawing by hand
static func _h(n: int) -> float: return fposmod(sin(float(n) * 127.1) * 43758.5453, 1.0) - .5
## a soft wax pencil line, drawn as far as t
static func pencil(c: CanvasItem, p: PackedVector2Array, col: Color, w: float, t := 1.0, sd := 1) -> void:
	var L := 0.0; for i in range(1, p.size()): L += p[i].distance_to(p[i - 1])
	if L < 1 or t <= 0: return
	var q := PackedVector2Array(); var step := 7.0; var left := L * minf(t, 1.0); var i := 1; var a := p[0]; q.append(a)
	while left > 0 and i < p.size():
		var d := a.distance_to(p[i])
		if d <= step: a = p[i]; left -= d; i += 1
		else: a = a.move_toward(p[i], minf(step, left)); left -= step
		q.append(a)
	if q.size() < 2: return
	for k in 3:
		var o := PackedVector2Array()
		for j in q.size(): o.append(q[j] + Vector2(_h(sd * 31 + k * 977 + j / 3), _h(sd * 57 + k * 613 + j / 3 + 9)) * w * .62)
		c.draw_polyline(o, Color(col, [.50, .42, .38][k]), w * [1.0, .62, .34][k], true)

class MapView extends Control:
	var m
	var tx: Texture2D
	var t := 0.0
	var hot := -1
	var you = null
	var yaw := 0.0
	var ph := -1            # -1 shows all four
	var pan := false
	var X0: float; var X1: float; var Z0: float; var Z1: float; var WAY: Array; var AIM: Array; var B: Dictionary
	func _ready() -> void: B = m.bt(); tx = null if B.map == "gen" else load("res://tx/%s.jpg" % B.map); X0 = B.box[0]; X1 = B.box[1]; Z0 = B.box[2]; Z1 = B.box[3]; WAY = B.way; AIM = B.aim
	## a scout's sketch of ground nobody has mapped, from what the game has just made
	func _sketch(r: Rect2, k: float) -> void:
		draw_rect(r, Color("b9b08c")); for i in 9: draw_line(Vector2(size.x * (i + 1) / 10.0, 0), Vector2(size.x * (i + 1) / 10.0, size.y), Color(.2, .2, .1, .10), 1.0); draw_line(Vector2(0, size.y * (i + 1) / 10.0), Vector2(size.x, size.y * (i + 1) / 10.0), Color(.2, .2, .1, .10), 1.0)
		var g = m.hud.o.get("gmap"); if not g is Dictionary: return
		var inb := func(a: Vector2, b: Vector2) -> bool: return r.grow(-4).has_point(a) and r.grow(-4).has_point(b)
		for l in g.road:
			for i in range(1, l.size()):
				var a := at(l[i - 1][0], l[i - 1][1]); var b := at(l[i][0], l[i][1]); if inb.call(a, b): draw_line(a, b, Color("3a3626"), 17 * k, true)
			for i in range(1, l.size()):
				var a := at(l[i - 1][0], l[i - 1][1]); var b := at(l[i][0], l[i][1]); if inb.call(a, b): draw_line(a, b, Color("d9d1ae"), 11 * k, true)
		for l in g.hedge:
			for i in range(1, l.size()):
				var a := at(l[i - 1][0], l[i - 1][1]); var b := at(l[i][0], l[i][1]); if inb.call(a, b): draw_line(a, b, Color("4f5a34"), 5 * k, true)
		for h in g.H:
			var c := at(h[0], h[1]); if not r.grow(-16).has_point(c): continue
			draw_set_transform(c, -h[4], Vector2.ONE); var s := Vector2(h[2] / (X1 - X0) * size.x, h[3] / (Z1 - Z0) * size.y); draw_rect(Rect2(-s / 2, s), Color("2c261d") if not h[5] else Color("6b5a43")); draw_set_transform(Vector2.ZERO)
		if WAY[0].is_empty() and g.has("cp"): WAY = [[g.cp, g.mid], [g.mid, g.J], [g.J, g.far], []]; AIM = [g.mid, g.J, g.far, g.J]
	func at(x: float, z: float) -> Vector2: return Vector2((x - X0) / (X1 - X0) * size.x, (z - Z0) / (Z1 - Z0) * size.y)
	func _process(dt: float) -> void:
		t += dt; queue_redraw()
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		for i in 9: draw_rect(r.grow(3 + i * 5).grow_individual(0, -6, 0, 8), Color(0, 0, 0, .055))
		var k := size.x / 1000.0
		if tx: draw_texture_rect(tx, r, false); draw_rect(r, Color(.05, .05, .02, .16))
		else: _sketch(r, k)
		for i in AIM.size():
			if ph >= 0 and i != ph: continue
			var s := (t - .5 - i * .75) if ph < 0 else t - .3
			var strong := hot < 0 or hot == i
			var bl := Color(m.BLUE, 1.0 if strong else .35); var rd := Color(m.RED.darkened(.1), 1.0 if strong else .35)
			var w := PackedVector2Array(); for q in WAY[i]: w.append(at(q[0], q[1]))
			if w.size():
				m.pencil(self, w, bl, 9 * k, s / .7, i + 3)
				if s > .7:
					var e := w[-1]; var d := (e - w[-2]).normalized(); m.pencil(self, PackedVector2Array([e - d.rotated(.55) * 30 * k, e, e - d.rotated(-.55) * 30 * k]), bl, 9 * k, (s - .7) / .15, i + 9)
			if i == B.hold:
				for a in [[[-52, 102], [-31, 62], [-9, 17]], [[-90, 36], [-52, 27], [-20, 13]]]:
					var v := PackedVector2Array(); for q in a: v.append(at(q[0], q[1]))
					if v[0].y > size.y: v[0] = v[0].lerp(v[1], (v[0].y - size.y + 14) / (v[0].y - v[1].y))
					m.pencil(self, v, rd, 8 * k, s / .7, 21); var e := v[-1]; var d := (e - v[-2]).normalized()
					if s > .7: m.pencil(self, PackedVector2Array([e - d.rotated(.55) * 28 * k, e, e - d.rotated(-.55) * 28 * k]), rd, 8 * k, (s - .7) / .15, 22)
			var c := at(AIM[i][0], AIM[i][1]); var ring := PackedVector2Array(); var R := (44.0 if i != B.hold else 72.0) * k
			for j in 34: var a := j / 30.0 * TAU - 1.9; ring.append(c + Vector2(cos(a), sin(a) * .9) * R * (1 + .05 * sin(a * 2 + i) + j * .0028))
			m.pencil(self, ring, bl if i == B.hold else rd, 7 * k, (s - .75) / .5, i + 40)
			if s > 1.1 and ph < 0:
				var n: Vector2 = c + (Vector2(B.num[i][0], B.num[i][1])) * k
				draw_string(m.st, n, str(i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, int(62 * k), Color(m.BLUE.darkened(.25) if i == B.hold else rd.darkened(.12), .92 if strong else .35))
		if you != null:
			var p := at(you[0], you[1]).clamp(Vector2(20, 20), size - Vector2(20, 20)); var f := Vector2(-sin(yaw), -cos(yaw)); var g := f.orthogonal(); var u := 26 * k
			var w := u * 1.5
			var q := func(z: float) -> PackedVector2Array: return PackedVector2Array([p + f * z * 1.25, p - f * z * .8 + g * z * .78, p - f * z * .35, p - f * z * .8 - g * z * .78])
			var o: PackedVector2Array = q.call(w * 1.28); draw_colored_polygon(o, m.COAL); draw_colored_polygon(q.call(w), m.BONE)

## a line of the main menus
class Item extends Control:
	var m
	var text := ""
	var hint := ""
	var act: Callable
	var size_ := 40
	var a := 0.0
	var off := false
	var strong := false
	func _init(_m, t: String, f: Callable, h := "", s := 40) -> void:
		m = _m; text = t; act = f; hint = h; size_ = s; focus_mode = FOCUS_ALL; mouse_filter = MOUSE_FILTER_STOP; mouse_default_cursor_shape = CURSOR_POINTING_HAND; custom_minimum_size = Vector2(520, s * 1.55)
		mouse_entered.connect(func(): if not off: grab_focus()); focus_entered.connect(func(): m.moved(self)); focus_exited.connect(queue_redraw)
	func _gui_input(e: InputEvent) -> void:
		if off: return
		if e.is_action_pressed("ui_accept") or e is InputEventMouseButton and e.pressed and e.button_index == 1: accept_event(); m.ui("ok"); act.call()
	func _process(dt: float) -> void:
		var g := 1.0 if has_focus() and not off else 0.0
		if a != g: a = lerpf(a, g, 1 - exp(-dt * 16)); queue_redraw(); if absf(a - g) < .004: a = g
	func _draw() -> void:
		var y := size.y * .5 + size_ * .35; var x := 26 * a
		if strong:
			var w: float = m.b6.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x + 76
			draw_rect(Rect2(0, 0, w, size.y), Color(m.BONE, .92 + .08 * a)); draw_string(m.b6, Vector2(38, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, m.COAL)
			if a > .02: m.pencil(self, PackedVector2Array([Vector2(0, size.y + 9), Vector2(w * a, size.y + 6)]), m.RED, 6, 1, 4)
			return
		if a > .02: m.pencil(self, PackedVector2Array([Vector2(2, size.y * .5 - size_ * .30), Vector2(6, size.y * .5 + size_ * .36 * a)]), m.RED, size_ * .17, 1, 7)
		draw_string(m.b6, Vector2(x, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, Color(m.DIM, .35) if off else m.DIM.lerp(m.BONE, a))

## one setting: name on the left, what it is set to on the right
class Row extends Control:
	var m
	var name_ := ""
	var kind := "pick"        # pick, slide, key, act, list
	var opts: Array = []
	var val
	var lo := 0.0
	var hi := 1.0
	var st_ := .05
	var show_: Callable
	var put: Callable
	var hint := ""
	var extra: Callable
	var a := 0.0
	var drag := false
	func _init() -> void:
		focus_mode = FOCUS_ALL; mouse_filter = MOUSE_FILTER_STOP; custom_minimum_size = Vector2(0, 58); size_flags_horizontal = SIZE_EXPAND_FILL
		focus_entered.connect(func(): m.moved(self)); mouse_entered.connect(func(): if m.picker == null and m.binding == null: grab_focus())
	func _process(dt: float) -> void:
		var g := 1.0 if has_focus() else 0.0
		if a != g: a = lerpf(a, g, 1 - exp(-dt * 18)); queue_redraw(); if absf(a - g) < .004: a = g
	func _x0() -> float: return size.x * .50
	func step(d: int) -> void:
		if kind == "pick":
			var i := opts.find(val); var n := clampi(i + d, 0, opts.size() - 1) if i >= 0 else 0
			if n != i: val = opts[n]; m.ui("move"); put.call(val); queue_redraw()
		elif kind == "slide": setv(val + d * st_, true)
	func setv(v: float, snd := false) -> void:
		v = clampf(snappedf(v, st_), lo, hi)
		if v != val: val = v; put.call(v); queue_redraw(); if snd: m.ui("move")
	func _track() -> Rect2: return Rect2(_x0(), size.y / 2 - 3, size.x * .5 - 118, 6)
	func _gui_input(e: InputEvent) -> void:
		if e.is_action_pressed("ui_left", true): accept_event(); step(-1)
		elif e.is_action_pressed("ui_right", true): accept_event(); step(1)
		elif e.is_action_pressed("ui_accept"):
			accept_event()
			if kind == "pick": val = opts[(opts.find(val) + 1) % opts.size()]; m.ui("ok"); put.call(val); queue_redraw()
			elif kind != "slide": m.ui("ok"); put.call(self)
		elif e is InputEventMouseButton and e.button_index == 1:
			accept_event()
			if not e.pressed: drag = false; return
			if kind == "slide":
				if e.position.x > _x0() - 20: drag = true; var t := _track(); setv(lerpf(lo, hi, (e.position.x - t.position.x) / t.size.x))
			elif kind == "pick":
				if e.position.x > _x0(): step(-1 if e.position.x < _x0() + size.x * .22 else 1)
			else: m.ui("ok"); put.call(self)
		elif e is InputEventMouseMotion and drag: var t := _track(); setv(lerpf(lo, hi, (e.position.x - t.position.x) / t.size.x))
	func _draw() -> void:
		var y := size.y * .5 + 8; var c: Color = m.DIM.lerp(m.BONE, a); var x := _x0()
		draw_rect(Rect2(0, 0, size.x, size.y - 4), Color(m.BONE, .035 + .075 * a))
		if a > .02: m.pencil(self, PackedVector2Array([Vector2(3, 9), Vector2(5, 9 + (size.y - 22) * a)]), m.RED, 6, 1, 5)
		draw_string(m.b5, Vector2(24, y), name_, HORIZONTAL_ALIGNMENT_LEFT, x - 34, 22, c)
		var w := size.x - x - 22; var v: String = show_.call(val) if show_.is_valid() else str(val)
		match kind:
			"slide":
				var t := _track(); var k: float = (val - lo) / (hi - lo)
				draw_rect(t, Color(m.BONE, .18)); draw_rect(Rect2(t.position, Vector2(t.size.x * k, t.size.y)), c); draw_rect(Rect2(t.position.x + t.size.x * k - 4, t.position.y - 8, 8, 22), m.BONE)
				draw_string(m.b6, Vector2(size.x - 104, y), v, HORIZONTAL_ALIGNMENT_RIGHT, 82, 21, c)
			"pick":
				var i := opts.find(val); draw_string(m.b6, Vector2(x + 30, y - (4 if opts.size() > 2 else 0)), v, HORIZONTAL_ALIGNMENT_CENTER, w - 60, 21, c)
				for d in [-1, 1]:
					var on: bool = (i > 0) if d < 0 else (i < opts.size() - 1); var q := Vector2(x + 10 if d < 0 else size.x - 32, size.y / 2 - 2)
					draw_polyline(PackedVector2Array([q + Vector2(-5 * d, -8), q + Vector2(4 * d, 0), q + Vector2(-5 * d, 8)]), Color(c, 1.0 if on else .18), 2.5, true)
				if opts.size() > 2:
					var n := opts.size(); var pw := minf(26, (w - 80) / n)
					for j in n: draw_rect(Rect2(x + 30 + (w - 60) / 2 - n * pw / 2 + j * pw + 2, size.y - 16, pw - 4, 3), Color(m.BONE, .9 if j == i else .2))
			_:
				if kind == "key": draw_rect(Rect2(x + w / 2 - 84, 8, 168, size.y - 20), Color(m.BONE, .10 + .06 * a))
				draw_string(m.b6, Vector2(x + 10, y), "Press a key" if m.binding == self else v, HORIZONTAL_ALIGNMENT_CENTER, w - 20, 21, m.RED.lightened(.25) if m.binding == self else c)

# ---------------------------------------------------------------- set up
func _ready() -> void:
	st = hud.st; b5 = hud.b5; b6 = hud.b6; main = hud.main
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
	bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT); bg.mouse_filter = MOUSE_FILTER_IGNORE; var sm := ShaderMaterial.new(); sm.shader = load("res://sh/menu.gdshader"); bg.material = sm; add_child(bg)
	hold.set_anchors_and_offsets_preset(PRESET_FULL_RECT); hold.mouse_filter = MOUSE_FILTER_IGNORE; add_child(hold)
	foot.add_theme_constant_override("separation", 34); foot.anchor_left = 0; foot.anchor_right = 1; foot.anchor_top = 1; foot.anchor_bottom = 1; foot.offset_left = 120; foot.offset_right = -120; foot.offset_top = -66; foot.offset_bottom = -30; add_child(foot)
	var c := ConfigFile.new()
	if c.load(CFG) == OK:
		for k in cfg: cfg[k] = c.get_value("display", k, cfg[k])
		if c.has_section("keys"): for k in c.get_section_keys("keys"): binds[k] = int(c.get_value("keys", k))
	for q in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:
		var j := InputEventJoypadButton.new(); j.button_index = q[1]; j.device = -1; if not InputMap.action_has_event(q[0], j): InputMap.action_add_event(q[0], j)
	if "swaptest" in OS.get_cmdline_user_args() and not main.again_: _swaptest()
	display(); show_("load")

func keep() -> void:
	var c := ConfigFile.new(); for k in cfg: c.set_value("display", k, cfg[k])
	for k in binds: c.set_value("keys", k, binds[k])
	c.save(CFG)

func display() -> void:
	var w := get_window(); var want := Window.MODE_WINDOWED if cfg.mode == "Window" else Window.MODE_FULLSCREEN
	if not OS.has_environment("CR_TEST"):
		if w.mode != want: w.mode = want
		var R := _res(cfg.res); var own := R == Vector2i.ZERO
		if want == Window.MODE_WINDOWED and not own:
			var lim := DisplayServer.screen_get_usable_rect(w.current_screen).size; var k := minf(1.0, minf(float(lim.x) / R.x, float(lim.y) / R.y)); w.size = Vector2i(Vector2(R) * k); w.move_to_center()
		## at any size but the screen's own, the whole picture is made at that size and then fitted to the screen
		var cm := Window.CONTENT_SCALE_MODE_CANVAS_ITEMS if own or want == Window.MODE_WINDOWED else Window.CONTENT_SCALE_MODE_VIEWPORT; var cs := Vector2i(1920, 1080) if cm == Window.CONTENT_SCALE_MODE_CANVAS_ITEMS else R
		if w.content_scale_mode != cm or w.content_scale_size != cs: w.content_scale_mode = cm; w.content_scale_size = cs; if main.st.has("S"): main.upscaling.call_deferred(str(main.st.S.ups))
		DisplayServer.window_set_vsync_mode({"On": DisplayServer.VSYNC_ENABLED, "Low delay": DisplayServer.VSYNC_MAILBOX, "Off": DisplayServer.VSYNC_DISABLED}.get(cfg.vsync, DisplayServer.VSYNC_ENABLED))
	var fa: bool = cfg.get("speed", "Faster") == "Faster"; main.flow = "Smooth" if fa and not OS.has_environment("FILM") else "Wait"
	if fa != main.fast: main.fast = fa; if main.st.has("S") and main.st.S.has("quality"): main.quality.call_deferred(str(main.st.S.quality))
	Engine.max_fps = 0 if cfg.cap == "Off" else int(cfg.cap)

func fov(f: float) -> float: return rad_to_deg(2 * atan(tan(deg_to_rad(f) / 2) * tan(deg_to_rad(cfg.fov) / 2) / tan(deg_to_rad(62.0) / 2))) if now == "" or now == "pause" else f

func ui(k: String) -> void: main.tell({"ui": k})
func moved(c: Control) -> void:
	ui("move"); c.queue_redraw()
	if now in ["main", "chap", "pause"] and des.is_inside_tree(): des.text = c.hint
	if now == "settings" and c is Row:
		dtt.text = c.name_; des.text = c.hint
		for x in dex.get_children(): x.queue_free()
		hud.lvl = null
		if c.extra.is_valid(): c.extra.call(dex)

# ---------------------------------------------------------------- which screen
func update(o: Dictionary) -> void:
	if not ready_ or now in ["load", "title"]: return
	var want := ""
	if o.get("menu", false): want = "main"
	elif o.get("end", false): want = "end"
	elif o.get("dead", false): want = "dead"
	elif o.get("panel", false): want = "pause"
	if want == "":
		if now != "": show_("")
		return
	var fresh := now == ""                                             # straight out of the fighting
	fresh = fresh or want in ["dead", "end"] and now != want
	fresh = fresh or want == "pause" and not now in ["pause", "settings"]
	fresh = fresh or want == "main" and (now in ["pause", "dead", "end"] or now == "settings" and back_to == "pause")
	if fresh: back_to = ""; show_(want)

func open() -> bool: return now != ""

func show_(s: String) -> void:
	var old := hold; now = s; picker = null; binding = null
	if old.get_child_count():
		hold = Control.new(); hold.set_anchors_and_offsets_preset(PRESET_FULL_RECT); hold.mouse_filter = MOUSE_FILTER_IGNORE; add_child(hold); move_child(foot, -1)
		old.process_mode = PROCESS_MODE_DISABLED; var w := create_tween(); w.tween_property(old, "modulate:a", 0.0, .16); w.tween_callback(old.queue_free)
		for c in old.find_children("*", "Control", true, false): c.focus_mode = FOCUS_NONE; c.mouse_filter = MOUSE_FILTER_IGNORE
	for c in foot.get_children(): c.queue_free()
	des = Label.new(); dtt = Label.new(); dex = VBoxContainer.new(); hud.lvl = null
	var gl: Array = {"load": [0, 1, 0], "title": [0, 0, .55], "main": [0, .04, 1], "chap": [0, .04, 1], "brief": [4.2, .66, .3], "settings": [4.6, .74, 0], "pause": [3.4, .5, .8], "dead": [4.4, .72, .3], "end": [4.2, .6, .5], "": [0, 0, 0]}[s]; goal = {"blur": float(gl[0]), "dim": float(gl[1]), "side": float(gl[2])}
	main.tell({"mon": s == "settings" and tab == 4})
	match s:
		"load": _load()
		"title": _title()
		"main": _main()
		"chap": _chap()
		"brief": _brief()
		"settings": main.tell({"dev": 1}); _settings()
		"pause": _pause()
		"dead": _dead()
		"end": _end() if not bt().has("mem") else hud.story.over()
	_foot()

func _foot() -> void:
	for c in foot.get_children(): c.queue_free()
	var L: Array = {"main": [["Enter", "A", "Select"]], "chap": [["Enter", "A", "Select"], ["Esc", "B", "Back"]], "brief": [["Enter", "A", "Select"], ["Esc", "B", "Back"]], "settings": [["Q  E", "LB  RB", "Change page"], ["Left  Right", "Left  Right", "Change"], ["Esc", "B", "Back"]], "pause": [["Enter", "A", "Select"], ["Esc", "B", "Back to it"]], "dead": [["Enter", "A", "Select"]], "end": [["Enter", "A", "Select"]]}.get(now, [])
	if pad and main.get("pad"):
		for q in L:
			for b in [["LB  RB", "LB", "RB"], ["A", "A"], ["B", "B"]]: if q[1] == b[0]: q[1] = "  ".join(b.slice(1).map(main.pad.named)); break
	for q in L:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 10); var k := _t(q[1] if pad else q[0], b6, 17, COAL); k.add_theme_stylebox_override("normal", _flat(Color(DIM, .9), 9, 2)); h.add_child(k); h.add_child(_t(q[2], b5, 18, DIM)); foot.add_child(h)
	if now == "main":
		var s := Control.new(); s.size_flags_horizontal = SIZE_EXPAND_FILL; foot.add_child(s); hud.upd.mark = _t("Version %s is out. Update from the main menu" % hud.upd.ver if hud.upd.url != "" else "Version " + hud.upd.mine(), b5, 18, BONE if hud.upd.url != "" else DIM); foot.add_child(hud.upd.mark); hud.upd.idle.call_deferred()

func _flat(c: Color, px := 0.0, py := 0.0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = c; s.content_margin_left = px; s.content_margin_right = px; s.content_margin_top = py; s.content_margin_bottom = py; return s
func _t(t: String, f: FontFile, s: int, c := BONE, wrap := 0.0) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", s); l.add_theme_color_override("font_color", c); l.mouse_filter = MOUSE_FILTER_IGNORE
	if wrap > 0: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = wrap
	return l
func _dress(l: Label, f: FontFile, s: int, c: Color, wrap: float) -> Label:
	l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", s); l.add_theme_color_override("font_color", c); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = wrap; return l

## things arrive one after another, from the left
func _enter(l: Array, from := .05, gap := .045, dx := -26.0) -> void:
	for i in l.size():
		var c: Control = l[i]; c.modulate.a = 0.0; var w := create_tween().set_parallel(true).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		w.tween_property(c, "modulate:a", 1.0, .32).set_delay(from + i * gap)
		if not c.get_parent() is Container: var x := c.position.x; c.position.x = x + dx; w.tween_property(c, "position:x", x, .42).set_delay(from + i * gap)

func _name(big: int) -> Control:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", int(-big * .34)); v.mouse_filter = MOUSE_FILTER_IGNORE; v.add_child(_t("Rendezvous", st, big)); v.add_child(_t("With Destiny", st, big)); return v

func _load() -> void:
	var m := MapView.new(); m.m = self; m.t = -99; m.size = Vector2(2300, 2238); m.position = Vector2(-120, -620); m.modulate = Color(.30, .31, .27); hold.add_child(m)
	create_tween().tween_property(m, "position", Vector2(-330, -760), 40.0)
	var n := _name(132); n.position = Vector2(116, 590); hold.add_child(n)
	var l := _t(load_t, b5, 22, DIM); l.position = Vector2(122, 912); l.name = "say"; hold.add_child(l)
	var b := Control.new(); b.position = Vector2(122, 966); b.name = "line"; b.set_meta("p", 0.0); b.draw.connect(func(): pencil(b, PackedVector2Array([Vector2(0, 0), Vector2(1676, 2)]), Color(BONE, .16), 5, 1, 2); pencil(b, PackedVector2Array([Vector2(0, 0), Vector2(1676, 2)]), RED, 7, b.get_meta("p"), 2)); hold.add_child(b)

func progress(t: String) -> void:
	load_t = t; load_p = minf(load_p + (.96 - load_p) * .16, .96)
func loaded() -> void:
	ready_ = true; load_p = 1.0
	await get_tree().create_timer(.35).timeout
	if now == "load" and main.again_: printerr("SWITCHED ready ", cfg.battle)
	if now == "load" and main.again_ and not OS.has_environment("CR_TEST") and hud.story.telling(): hud.story.opened(); return
	if now == "load": show_("brief" if main.again_ or "brief" in OS.get_cmdline_user_args() else "title"); if OS.has_environment("CR_TEST"): return
func fatal(t: String) -> void:
	bad = t; if now != "load": show_("load")
	hold.get_node("say").queue_free(); var l := _t("The game could not start.\n" + t + "\nPlease send this text.", b5, 22, BONE, 1100); l.position = Vector2(122, 200); hold.add_child(l)

func _title() -> void:
	var n := _name(190); n.position = Vector2(112, 452); hold.add_child(n)
	var d := _t(bt().place, b5, 28, BONE); d.position = Vector2(122, 890); hold.add_child(d)
	var p := _t("Press any key", b6, 24, BONE); p.position = Vector2(122, 966); p.name = "any"; hold.add_child(p); _enter([n, d, p], .3, .25)

func _main() -> void:
	var n := _name(118); n.position = Vector2(114, 92); hold.add_child(n)
	var ch := clampi(int(cfg.story), 0, hud.story.CH.size() - 1); var pick := func(k): cfg.told = false; battle(k)
	var L: Array = [["Begin the story" if ch == 0 else "Go on with the story", func(): hud.story.begin(ch), "June 1944, and what his father told him about the other one." if ch == 0 else "Carry on from where you left it."], [BT["The Drop"].go, func(): pick.call("The Drop"), BT["The Drop"].hint], [BT["Carentan"].go, func(): pick.call("Carentan"), BT["Carentan"].hint], [BT["New ground"].go, func(): pick.call("New ground"), BT["New ground"].hint], [BT["Le Quesnoy"].go, func(): pick.call("Le Quesnoy"), BT["Le Quesnoy"].hint], ["Settings", func(): back_to = "main"; show_("settings"), "Picture, sound, controls and your microphone."]]
	var v := VBoxContainer.new(); v.position = Vector2(120, 430); v.add_theme_constant_override("separation", 4); hold.add_child(v); var it: Array = []
	for q in L: var i := Item.new(self, q[0], q[1], q[2]); v.add_child(i); it.append(i)
	var rs := Item.new(self, "Chapters", func(): show_("chap"), "Every part of the story so far. Start from any of them."); v.add_child(rs); v.move_child(rs, 1); it.insert(1, rs)
	var u: Item = Item.new(self, "Update", hud.upd.press, ""); u.name = "upd"; v.add_child(u); it.append(u); hud.upd.item = u; hud.upd.paint()
	var x := Item.new(self, "Quit", func(): get_tree().quit(), "Leave the game."); v.add_child(x); it.append(x)
	_dress(des, b5, 22, BONE, 520); des.position = Vector2(620, 446); hold.add_child(des); _enter([n] + it + [des]); it[0].grab_focus.call_deferred()

func _chap() -> void:
	var t := _t("Chapters", st, 92); t.position = Vector2(114, 150); hold.add_child(t); var v := VBoxContainer.new(); v.position = Vector2(120, 330); v.add_theme_constant_override("separation", 4); hold.add_child(v); var it: Array = []
	var D := ["6 June 1944. Out of the door over Normandy, alone, in the dark.", "Something his father used to tell him, about a ladder.", "12 June 1944. House by house to the road junction.", "The one his father did not like to tell."]
	for i in hud.story.CH.size(): var q := Item.new(self, hud.story.NAME[i], hud.story.begin.bind(i), D[i]); v.add_child(q); it.append(q)
	var b := Item.new(self, "Back", func(): show_("main")); v.add_child(b); it.append(b)
	_dress(des, b5, 22, BONE, 520); des.position = Vector2(620, 346); hold.add_child(des); _enter([t] + it + [des]); it[clampi(int(cfg.story), 0, 3)].grab_focus.call_deferred()

func _brief() -> void:
	var mv := MapView.new(); mv.m = self; mv.size = Vector2(900, 876); mv.position = Vector2(908, 92); mv.pivot_offset = mv.size / 2; mv.rotation = deg_to_rad(1.1); hold.add_child(mv)
	mv.modulate.a = 0.0; create_tween().tween_property(mv, "modulate:a", 1.0, .4)
	var t := _t(bt().head, st, 74); t.position = Vector2(116, 72); hold.add_child(t)
	var d := _t(bt().brief, b5, 22, DIM, 700); d.position = Vector2(120, 172); hold.add_child(d)
	var ob := VBoxContainer.new(); ob.position = Vector2(120, 290); ob.add_theme_constant_override("separation", 6); hold.add_child(ob)
	for i in bt().obj.size():
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 20); h.mouse_filter = MOUSE_FILTER_STOP; var num := _t(str(i + 1), st, 32, RED.lightened(.12) if i != bt().hold else BLUE.lightened(.42)); num.custom_minimum_size.x = 26; h.add_child(num)
		h.add_child(_t(bt().obj[i], b5, 23)); h.mouse_entered.connect(func(): mv.hot = i); h.mouse_exited.connect(func(): mv.hot = -1); ob.add_child(h)
	var g := Control.new(); g.position = Vector2(120, 486); g.size = Vector2(700, 236); hold.add_child(g); var im := TextureRect.new(); im.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; im.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; im.position = Vector2(0, 0); im.size = Vector2(700, 160); g.add_child(im)
	var gt := _t("", b5, 20, DIM, 700); gt.position = Vector2(0, 168); g.add_child(gt)
	var gk := func(k): return "SMLE" if cfg.battle in ["Le Quesnoy", "Memory", "Boards"] else k
	var set_gun := func(k0: String): var k: String = gk.call(k0); im.texture = load("res://tx/gun_%s.png" % GUN[k][0]); gt.text = GUN[k][2]; im.modulate.a = 0; im.position.x = 30; var w := create_tween().set_parallel(true).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); w.tween_property(im, "modulate:a", 1.0, .25); w.tween_property(im, "position:x", 0.0, .35)
	var S: Dictionary = main.st.S; var rows := VBoxContainer.new(); rows.position = Vector2(120, 734); rows.size.x = 700; rows.custom_minimum_size.x = 700; rows.add_theme_constant_override("separation", 0); hold.add_child(rows)
	var a := _row("You carry", "pick", S.arm, func(v): js("arm", v); set_gun.call(v)); a.opts = main.st.OPT.arm; a.show_ = func(v): return GUN[gk.call(v)][1]
	var b := _row("Difficulty", "pick", S.level, func(v): js("level", v)); b.opts = main.st.OPT.level
	rows.add_child(a); rows.add_child(b); set_gun.call(S.arm)
	var go := Item.new(self, "Start mission", func(): main.tell({"click": "go"}), "", 32); go.strong = true; go.position = Vector2(120, 876); go.size = Vector2(320, 66); go.custom_minimum_size = Vector2(320, 66); hold.add_child(go)
	if cfg.battle == "New ground":
		var ng := Item.new(self, "Make new ground", func(): show_("load"); await get_tree().process_frame; await get_tree().process_frame; main.swap(), "", 26); ng.position = Vector2(480, 884); ng.size = Vector2(320, 52); ng.custom_minimum_size = Vector2(320, 52); hold.add_child(ng)
	_enter([t, d, ob, g, rows, go]); go.grab_focus.call_deferred()

func _side(l: Array) -> Array:
	var v := VBoxContainer.new(); v.position = Vector2(120, 330); v.add_theme_constant_override("separation", 2); hold.add_child(v); var it: Array = []
	for q in l: var i := Item.new(self, q[0], q[1], q[2], 36); v.add_child(i); it.append(i)
	_dress(des, b5, 21, DIM, 480); des.position = Vector2(122, 760); hold.add_child(des); it[0].grab_focus.call_deferred(); return it

func _pause() -> void:
	var o: Dictionary = hud.o; var ph: int = o.get("ph", 0)
	var t := _t("Paused", st, 92); t.position = Vector2(114, 150); hold.add_child(t)
	var it := _side([["Back to it", func(): main.tell({"click": "bres"}), "Carry on where you left off."], ["Settings", func(): back_to = "pause"; show_("settings"), "Picture, sound, controls and your microphone."], ["Restart this objective", func(): main.tell({"click": "bcp"}), "Start again from the beginning of this objective."], ["Restart mission", func(): main.tell({"click": "bnew"}), "Start this battle again from the beginning."], ["Main menu", func(): main.tell({"click": "tomenu"}), "Leave this mission. What you have done so far is lost."], ["Quit to desktop", func(): get_tree().quit(), "Leave the game."]])
	var mv := MapView.new(); mv.m = self; mv.size = Vector2(640, 623); mv.position = Vector2(1130, 104); mv.pivot_offset = mv.size / 2; mv.rotation = deg_to_rad(-1.2); mv.ph = ph; mv.you = o.get("pos"); mv.yaw = o.get("yaw", 0.0); hold.add_child(mv)
	var w := _t(str(o.get("bt", "")).replace("'", "’"), st, 34, BONE, 660); w.position = Vector2(1124, 762); hold.add_child(w)
	var d := _t(str(o.get("bd", "")), b5, 21, DIM, 640); d.position = Vector2(1126, 820); hold.add_child(d)
	var ro := _roster(o.get("sq", [])); ro.position = Vector2(560, 300); hold.add_child(ro); _enter([t] + it + [ro, mv, w, d], .02, .03)

## the men: name, job, how much they have been through, and whom they have accounted for
func _roster(L: Array) -> Control:
	var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 26); g.add_theme_constant_override("v_separation", 7)
	for h in ["Your squad", "", "", "Hits"]: g.add_child(_t(h, b6, 19, BONE))
	for q in L:
		var off: bool = q[2] in ["Killed", "Sent back", "Court-martialled"]; var c := Color(DIM, .5) if off else DIM
		g.add_child(_t(str(q[0]), b6, 20, Color(BONE, .45) if off else BONE)); g.add_child(_t(str(q[1]), b5, 19, c))
		var w := _t(str(q[2]), b5, 19, Color("#c4543c") if q[2] in ["Killed", "Down", "Hit", "Shaken", "Court-martialled", "Under charge"] else c); w.custom_minimum_size.x = 92; g.add_child(w); g.add_child(_t(str(int(q[4])) if int(q[4]) else "", b5, 19, c))
	return g

func _dead() -> void:
	var t := _t("The platoon is finished", st, 92); t.position = Vector2(114, 250); hold.add_child(t)
	var d := _t("Nobody is left to carry on. Command can send a fresh group to try this stage again.", b5, 26, DIM, 900); d.position = Vector2(120, 376); hold.add_child(d)
	var v := VBoxContainer.new(); v.position = Vector2(120, 520); hold.add_child(v); var a := Item.new(self, "Try again", func(): main.tell({"click": "retry"})); var b := Item.new(self, "Main menu", func(): main.tell({"click": "tomenu"})); v.add_child(a); var c := Item.new(self, "Report so far", func(): _report("dead")); v.add_child(c); v.add_child(b); _enter([t, d, a, c, b], .3, .12); a.grab_focus.call_deferred()

func _end() -> void:
	var t := _t(bt().end, st, 104); t.position = Vector2(112, 130); hold.add_child(t)
	var d := _t(bt().endt, b5, 26, DIM, 900); d.position = Vector2(120, 272); hold.add_child(d)
	var g := VBoxContainer.new(); g.position = Vector2(120, 392); g.custom_minimum_size.x = 880; g.add_theme_constant_override("separation", 0); hold.add_child(g); var r: Array = []
	for q in (hud.o.es if hud.o.get("es") is Array else []):
		var h := PanelContainer.new(); h.add_theme_stylebox_override("panel", _flat(Color(BONE, .05), 22, 9)); var x := HBoxContainer.new(); var n := _t(str(q[0]), b5, 24, DIM); n.size_flags_horizontal = SIZE_EXPAND_FILL; x.add_child(n); x.add_child(_t(str(q[1]), b6, 28)); h.add_child(x); var mg := MarginContainer.new(); mg.add_theme_constant_override("margin_bottom", 4); mg.add_child(h); g.add_child(mg); r.append(mg)
	var mv := MapView.new(); mv.m = self; mv.size = Vector2(700, 681); mv.position = Vector2(1096, 176); mv.pivot_offset = mv.size / 2; mv.rotation = deg_to_rad(1.3); hold.add_child(mv)
	var v := HBoxContainer.new(); v.position = Vector2(120, 884); hold.add_child(v); var c := Item.new(self, "Full report", func(): _report("end"), "", 34); var a := Item.new(self, "Fight again", func(): main.tell({"click": "again"}), "", 34); var b := Item.new(self, "Main menu", func(): main.tell({"click": "tomenu"}), "", 34)
	var L: Array = [c, a, b]
	var fwd: bool = hud.story.more(); if fwd: L[1] = Item.new(self, "Go on", hud.story.next, "", 34)
	elif cfg.battle == "The Drop": L[1] = Item.new(self, "On to Carentan", func(): battle("Carentan"), "", 34)
	for i in L: i.custom_minimum_size.x = 290; v.add_child(i)
	_enter([t, d, mv] + r + L, .3, .09); (L[1] if fwd or cfg.battle == "The Drop" else c).grab_focus.call_deferred()

## the whole record: each stage, then what became of every man who served under you
func _report(from: String) -> void:
	var rp: Dictionary = hud.o.rp if hud.o.get("rp") is Dictionary else {}
	for q in hold.get_children(): q.queue_free()
	var t := _t("After-action report", st, 76); t.position = Vector2(112, 70); hold.add_child(t)
	var d := _t(bt().place, b5, 24, DIM, 900); d.position = Vector2(120, 176); hold.add_child(d); var L: Array = []
	var g := GridContainer.new(); g.columns = 4; g.position = Vector2(120, 236); g.add_theme_constant_override("h_separation", 34); g.add_theme_constant_override("v_separation", 9); hold.add_child(g); L.append(g)
	for h in ["Stage", "Time", "Our losses", "Enemy losses"]: g.add_child(_t(h, b6, 20, BONE))
	for q in rp.get("st", []):
		var w := _t(str(q[0]), b5, 21, DIM); w.custom_minimum_size.x = 330; g.add_child(w); g.add_child(_t("%d min %02d s" % [int(q[1]) / 60, int(q[1]) % 60], b5, 21, DIM)); g.add_child(_t(str(int(q[2])), b6, 21)); g.add_child(_t(str(int(q[3])), b6, 21))
	var y: Array = rp.get("you", [0, 0, 0, 0, 0, 0]); var u := VBoxContainer.new(); u.position = Vector2(120, 470); u.add_theme_constant_override("separation", 7); hold.add_child(u); L.append(u); u.add_child(_t("You", b6, 20, BONE))
	for q in ["Rounds fired: %d" % int(y[0]), "Enemy you hit and put out of the fight: %d" % int(y[1]), "Times you fell and another man took over: %d" % int(y[2]), "Casualties you brought back: %d" % int(y[5]), "Enemy who broke and fell back: %d" % int(y[3]), "Prisoners at the end: %d" % int(y[4])] + (["Civilians you shot: %d" % int(rp.cv)] if int(rp.get("cv", 0)) else []): u.add_child(_t(q, b5, 21, DIM))
	var men: Array = rp.get("men", []); var k := men.filter(func(m): return m[2] == "Killed").size(); var wo := men.filter(func(m): return m[2] == "Wounded").size()
	var hd := _t("The men who served under you: %d. Killed %d, wounded %d" % [men.size(), k, wo], b6, 22, BONE, 860); hd.position = Vector2(960, 190); hold.add_child(hd); L.append(hd)
	var sc := ScrollContainer.new(); sc.position = Vector2(960, 236); sc.size = Vector2(880, 610); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; hold.add_child(sc); L.append(sc)
	var m := GridContainer.new(); m.columns = 5; m.add_theme_constant_override("h_separation", 22); m.add_theme_constant_override("v_separation", 5); sc.add_child(m)
	for h in ["Name", "Duty", "", "Where hit", "Hits"]: m.add_child(_t(h, b6, 18, BONE))
	men.sort_custom(func(a, b): return ["Court-martialled", "Under charge", "Killed", "Wounded", "Hit, stayed", "Unhurt"].find(a[2]) < ["Court-martialled", "Under charge", "Killed", "Wounded", "Hit, stayed", "Unhurt"].find(b[2]))
	for q in men:
		var bad: bool = q[2] in ["Killed", "Wounded", "Court-martialled", "Under charge"]; m.add_child(_t(str(q[0]), b6, 19)); m.add_child(_t(str(q[1]), b5, 18, DIM)); m.add_child(_t(str(q[2]), b5, 18, Color("#c4543c") if bad else DIM)); m.add_child(_t((str(q[3]) + (". " + str(q[4]) if q[4] else "")) if bad else "", b5, 18, DIM, 330)); m.add_child(_t(str(int(q[5])) if int(q[5]) else "", b5, 18, DIM))
	var v := HBoxContainer.new(); v.position = Vector2(120, 884); hold.add_child(v); var b := Item.new(self, "Back", func():
		for q in hold.get_children(): q.queue_free()
		if from == "end": _end()
		else: _dead(), "", 34); b.custom_minimum_size.x = 290; v.add_child(b); _enter([t, d] + L + [b], .05, .05); b.grab_focus.call_deferred(); scr = sc

# ---------------------------------------------------------------- settings
const TABS := ["Game", "Controls", "Picture", "Sound", "Microphone", "Controller"]
func js(k: String, v) -> void: main.st.S[k] = v; main.tell({"opt": {"k": k, "v": v}})
func _row(n: String, k: String, v, f: Callable, h := "") -> Row:
	var r := Row.new(); r.m = self; r.name_ = n; r.kind = k; r.val = v; r.put = f; r.hint = h; return r
## "2560 x 1440" and so on; nothing when it is the screen's own size
func _res(v) -> Vector2i:
	var p := str(v).split(" x "); if p.size() < 2: return Vector2i.ZERO
	var q := Vector2i(int(p[0]), int(p[1])); return Vector2i.ZERO if q == DisplayServer.screen_get_size() or q.y < 1080 else q
func _sizes() -> Array:
	var n := DisplayServer.screen_get_size(); var a := float(n.x) / maxf(1, n.y); var l: Array = ["Your screen"]; if a < 1.5: a = 16.0 / 9
	for h in [1080, 1440, 1600, 1800, 2160]:
		var t := "%d x %d" % [int(round(h * a / 2) * 2), h]; if h != n.y and not t in l: l.append(t)
	return l
func _pick(k: String, n: String, h: String) -> Row: var r := _row(n, "pick", main.st.S[k], func(v): js(k, v), h); r.opts = main.st.OPT[k]; return r
func _loc(k: String, n: String, l: Array, h: String) -> Row: var r := _row(n, "pick", cfg[k], _put_loc.bind(k), h); r.opts = l; return r
func _put_loc(v, k: String) -> void:
	cfg[k] = v; keep(); display(); _foot()
	if k in ["glyph", "lay", "trig", "sticks"]:
		for c in dex.get_children(): c.queue_free()
		_layout(dex)
func _slide(n: String, v: float, lo: float, hi: float, s: float, f: Callable, sh: Callable, h: String) -> Row: var r := _row(n, "slide", v, f, h); r.lo = lo; r.hi = hi; r.st_ = s; r.show_ = sh; return r

## times the graphics card on the scene behind the menus. A fight costs about half as much again, so room is left for it.
var tuning := false
const TRY := [["Ultra", "Quality"], ["High", "Quality"], ["High", "Balanced"], ["High", "Performance"], ["Medium", "Balanced"], ["Medium", "Performance"], ["Low", "Performance"]]
func tune() -> void:
	if tuning: return
	tuning = true; var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true); var keep_goal := goal.duplicate(); goal = {"blur": 0.0, "dim": .1, "side": 0.0}; hold.modulate.a = 0.0
	var l := _t("", st, 40, BONE, 1200); l.position = Vector2(120, 880); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .7)); l.add_theme_constant_override("outline_size", 8); add_child(l); var pick: Array = TRY[-1]; var got := 0.0
	for t in TRY:
		l.text = "Trying %s detail, %s upscaling" % [t[0], t[1].to_lower()]; js("quality", t[0]); js("ups", t[1])
		for i in 40: await get_tree().process_frame
		var a := []
		for i in 50: await get_tree().process_frame; a.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		a.sort(); var ms: float = a[int(a.size() * .8)]; print("TUNE ", t, " ", snappedf(ms, .1)); if ms <= .01: got = -1; break
		if ms * 1.5 <= 16.2: pick = t; got = ms; break
		got = ms
	if got < 0: pick = ["High", "Balanced"]
	js("quality", pick[0]); js("ups", pick[1]); RenderingServer.viewport_set_measure_render_time(vp, hud.stats); l.queue_free(); goal = keep_goal; tuning = false; show_("settings"); hold.modulate.a = 1.0
	await get_tree().create_timer(.3).timeout
	if now == "settings": dtt.text = "Done"; des.text = "Chosen: %s detail with %s upscaling.%s" % [pick[0], pick[1].to_lower(), "" if got <= 0 else " Your graphics card needed %.0f thousandths of a second for each picture." % got]

func _settings() -> void:
	var t := _t("Settings", st, 74); t.position = Vector2(116, 62); hold.add_child(t)
	var tb := HBoxContainer.new(); tb.position = Vector2(120, 176); tb.add_theme_constant_override("separation", 44); hold.add_child(tb)
	for i in TABS.size():
		var l := _t(TABS[i], b6, 27, BONE if i == tab else DIM); l.mouse_filter = MOUSE_FILTER_STOP; l.mouse_default_cursor_shape = CURSOR_POINTING_HAND; tb.add_child(l)
		l.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == 1: page(i))
		if i == tab: l.draw.connect(func(): pencil(l, PackedVector2Array([Vector2(-2, l.size.y + 5), Vector2(l.size.x + 3, l.size.y + 2)]), RED, 6, 1, i + 2))
	var sc := ScrollContainer.new(); sc.position = Vector2(120, 248); sc.size = Vector2(1010, 740); sc.follow_focus = true; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; hold.add_child(sc)
	var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; v.add_theme_constant_override("separation", 0); sc.add_child(v)
	var rows: Array = []; var S: Dictionary = main.st.S; var pc := func(x): return "%d%%" % roundi(x * 100)
	match tab:
		0: rows = [_pick("level", "Difficulty", "How quickly and how well the enemy shoots. Men on both sides are hurt just as badly either way."), _pick("aids", "Game aids", "Shows a crosshair, an ammunition count and a mark when you hit, and wounds bleed more slowly. Without them you have your eyes and your sights."), _pick("subs", "Subtitles", "Writes out what men near you shout, with German put into English."), _pick("blood", "Blood and wounds", "Full shows wounds as they would be. Reduced leaves out the worst of it.")]
		1:
			rows = [_slide("Look speed", float(str(S.sens).trim_suffix("x")), .2, 3.0, .05, func(x): js("sens", "%.2fx" % x), func(x): return "%.2f" % x, "How far you turn when you move the mouse. It slows down by itself while you aim."), _pick("inv", "Turn look up and down around", "Push the mouse forward to look down.")]
			for a in ACT: var r := _row(a[1], "key", a[0], func(q): binding = q; q.queue_redraw(), "Press Enter or click, then press the new key. If it is already in use, the two swap. Fire, aim and Escape stay where they are."); r.show_ = keyname; rows.append(r)
			rows.append(_row("Put all keys back", "act", "Reset", func(_q): binds.clear(); keep(); page(1), "Goes back to the keys the game came with."))
		2:
			var b := _loc("mode", "Window", ["Fullscreen", "Window"], "F11 changes this at any time."); var rs := _loc("res", "Resolution", _sizes(), "The size of the finished picture, in full screen or in a window. Your screen is %d x %d, and looks sharpest at that. A larger size is drawn finer and then shrunk to fit, which is smooth but hard work. DLSS chooses its own smaller working size from this." % [DisplayServer.screen_get_size().x, DisplayServer.screen_get_size().y]); var q := _pick("quality", "Detail", "Shadows, bounced light, reflections, grass and how far fine detail reaches. High suits an RTX 2070 Super."); var u := _pick("ups", "Upscaling", "Draws fewer pixels and rebuilds the rest. NVIDIA DLSS is used when it is installed, otherwise the built-in upscaler."); u.extra = func(x): hud.dlss_row(x)
			var tu := _row("Optimise for this PC", "act", "Start", func(_v): tune(), "Tries the picture at different settings for about twenty seconds, times your graphics card, and keeps the best one that should hold 60 frames a second in a fight.")
			rows = [b, rs, tu, q, u, _slide("Field of view", cfg.fov, 50, 80, 1, func(x): cfg.fov = x; keep(), func(x): return "%d°" % x, "How wide you see, from top to bottom. 62 is close to what the eye takes in clearly at a desk."), _slide("Brightness", cfg.bright, .6, 1.6, .05, func(x): cfg.bright = x; keep(), pc, "Turn it up if you cannot make out men in dark rooms."), _loc("speed", "Speed", ["Faster", "As it was"], "Faster thins out grass and leaves from a few paces off, takes fewer passes over the shadows and the water's mirror, and never lets the picture wait for the battle. As it was puts all of that back. The plants change when the next battle loads."), _loc("vsync", "Match the screen’s refresh", ["On", "Low delay", "Off"], "On stops the picture tearing. Low delay does too, on most screens, and answers the mouse sooner. Off is quickest, but the picture may tear."), _loc("cap", "Limit frames a second", ["Off", "60", "90", "120", "144"], "Keeps the graphics card cooler and quieter.")]
		3: rows = [_slide("Volume", float(S.vol), 0, 1, .05, func(x): js("vol", x); js("sound", "On"), pc, "Everything you hear."), _slide("Voices", float(S.vvol), 0, 1.5, .05, func(x): js("vvol", x), pc, "Shouting, on both sides, against the rest of the sound."), _slide("Music", float(cfg.mus), 0, 1, .05, func(x): cfg.mus = x; keep(), pc, "The band on the menus. It stops when the mission starts."), _pick("voice", "Cries of the wounded", "On is how it was. Fewer cries leaves most of them out. Off silences all voices."), _devrow("out", "Play sound through")]
		4:
			var ex := func(x):
				x.add_child(_t("“Squad, move up to that wall”\n“Covering fire on that window”\n“Throw some smoke”\n“First team, flank left”\n“Carrow, hold there”\n“Where are they?”", b5, 21, BONE, 560))
			var lv := func(x): hud.lvt = _t("", b5, 20, DIM, 560); x.add_child(hud.lvt); hud.lvl = ProgressBar.new(); hud.lvl.show_percentage = false; hud.lvl.max_value = 1.0; hud.lvl.step = .005; hud.lvl.custom_minimum_size = Vector2(560, 14); hud.lvl.add_theme_stylebox_override("background", _flat(Color(BONE, .14))); hud.lvl.add_theme_stylebox_override("fill", _flat(BONE)); x.add_child(hud.lvl); hud._level()
			var a := _pick("mic", "Speak your orders", "Hold the key, say what you want done, and let go. Your men hear you if they are close enough. Nothing is recorded or sent anywhere."); a.extra = ex
			var k := _row("Key to hold", "key", "Tab", func(q): binding = q; q.queue_redraw(), "Press Enter or click, then press the new key. The side buttons of the mouse always work too."); k.show_ = keyname
			var d := _devrow("inp", "Listen with"); d.extra = lv; rows = [a, d, k, _loc("duck", "Quiet the game while you speak", ["On", "Off"], "Turns the battle right down while you hold the talk button, so the microphone hears you and not the guns. Off is best left for headphones.")]
		5:
			var lay := func(x): _layout(x)
			var names := ["Any"]; for q in main.pad.list(): names.append(q[1])
			if not cfg.pad in names: names.append(cfg.pad)
			rows = [_loc("pad", "Controller", names, "Any uses whichever controller you touch. If two are plugged in, or a program adds a second one, choose the right one here."), _loc("lay", "Button layout", main.pad.LAY.keys(), "What each button does. The list below shows the one chosen."), _slide("Look speed", float(cfg.psens), .3, 2.5, .05, func(x): cfg.psens = x; keep(), func(x): return "%.2f" % x, "How fast the right stick turns you. It is slow near the middle for exact aim, and slows further while you aim."), _slide("Stick dead zone", float(cfg.dead), .04, .35, .01, func(x): cfg.dead = x; keep(), pc, "Raise this if the view drifts when you let go of the stick."), _loc("pinv", "Turn look up and down around", ["Off", "On"], "Push the stick forward to look down."), _pick("help", "Slow down on target", "The view turns a little slower as it passes an enemy you can see. It never moves your aim for you."), _loc("rumble", "Vibration", ["On", "Off"], "Feel your own shots, hits and nearby explosions."), _loc("trig", "Triggers and bumpers", ["Normal", "Swapped"], "Swapped puts aim and fire on the bumpers."), _loc("sticks", "Sticks", ["Normal", "Swapped", "Legacy", "Legacy swapped"], "Swapped (southpaw) moves with the right stick. Legacy turns with the stick you walk with and steps sideways with the other."), _loc("glyph", "Button names", ["Auto", "Xbox", "PlayStation"], "Auto follows the controller. Choose PlayStation if a DualSense is being shown as an Xbox controller.")]
			for q in rows: q.extra = lay
	for r in rows: v.add_child(r)
	_dress(dtt, b6, 28, BONE, 560); _dress(des, b5, 22, DIM, 560); var side := VBoxContainer.new(); side.position = Vector2(1220, 252); side.custom_minimum_size.x = 560; side.add_theme_constant_override("separation", 16); dex.add_theme_constant_override("separation", 14); side.add_child(dtt); side.add_child(des); side.add_child(dex); hold.add_child(side)
	_enter([t, tb, sc, side], .02, .05); rows[0].grab_focus.call_deferred()

func _layout(x: VBoxContainer) -> void:
	var p = main.pad; var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 22); g.add_theme_constant_override("v_separation", 3); x.add_child(g)
	var L: Dictionary = p.layout(); var sw: bool = cfg.trig == "Swapped"; var R := [[p.named("LB" if sw else "LT"), "Aim"], [p.named("RB" if sw else "RT"), "Fire"]]
	for k in ["lb", "rb", "a", "b", "x", "y", "r3"]: R.append(["Right stick in" if k == "r3" else p.named({"lb": "LT" if sw else "LB", "rb": "RT" if sw else "RB"}.get(k, k.to_upper())), p.says(L[k])])
	R.append_array([["Left stick in", "Run. While aiming, steady your aim"], ["D-pad", "Up send, left follow, down hold, right mortars"], ["D-pad, aiming", "Left and right to lean"], [p.named("VIEW") + (" or touchpad" if p.sony() else ""), "Hold for the compass, smoke, morphine, drag"], [p.named("MENU"), "Pause"]])
	for q in R:
		var a := _t(q[0], b6, 19, BONE); a.custom_minimum_size.x = 128; g.add_child(a); g.add_child(_t(q[1], b5, 19, DIM, 400))

func page(i: int) -> void: tab = wrapi(i, 0, TABS.size()); ui("ok"); show_("settings")

func _devrow(k: String, n: String) -> Row:
	var r := _row(n, "list", main.st.S.get(k, "Windows default"), func(q): _choose(q, k), "The names are the ones Windows uses. If a device is unplugged, the Windows default takes over.")
	r.show_ = func(v): return v if v == "Windows default" or v in main.st.get("dev", {}).get(k, [v]) else v + " (not connected)"
	return r

func _choose(r: Row, k: String) -> void:
	var l: Array = ["Windows default"]; l.append_array(main.st.get("dev", {}).get(k, [])); var p := ColorRect.new(); p.color = Color(0, 0, 0, .55); p.set_anchors_and_offsets_preset(PRESET_FULL_RECT); hold.add_child(p); picker = p
	var x := PanelContainer.new(); x.add_theme_stylebox_override("panel", _flat(Color("181914"), 44, 34)); x.position = Vector2(560, 220); x.custom_minimum_size.x = 800; p.add_child(x); var v := VBoxContainer.new(); x.add_child(v); v.add_child(_t(r.name_, st, 42)); var done := func(): picker = null; p.queue_free(); r.grab_focus()
	p.set_meta("done", done); var f: Item = null
	var sc := ScrollContainer.new(); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.follow_focus = true; sc.custom_minimum_size.y = minf(l.size() * 46 + 4, 480); v.add_child(sc); var vv := VBoxContainer.new(); vv.size_flags_horizontal = SIZE_EXPAND_FILL; vv.add_theme_constant_override("separation", 0); sc.add_child(vv)
	for n in l:
		var i := Item.new(self, n, func(): r.val = n; r.queue_redraw(); js(k, n); done.call(), "", 26); i.custom_minimum_size = Vector2(700, 46); i.clip_contents = true; vv.add_child(i); if n == r.val or f == null: f = i
	f.grab_focus.call_deferred()

func devices() -> void:
	if now == "settings": for r in hold.find_children("*", "", true, false): if r is Row: r.queue_redraw()

# ---------------------------------------------------------------- keys
func code_key(c: String) -> int:
	if binds.has(c): return binds[c]
	if c.begins_with("Key"): return c.unicode_at(3)
	if c.begins_with("Digit"): return c.unicode_at(5)
	for k in main.KEYS: if main.KEYS[k] == c: return k
	return 0
func keyname(c: String) -> String:
	var k := code_key(c); if k == KEY_SHIFT: return "Shift"
	if k == KEY_CTRL: return "Ctrl"
	if k == KEY_TAB: return "Tab"
	if k == KEY_SPACE: return "Space"
	var l := DisplayServer.keyboard_get_label_from_physical(k) if DisplayServer.get_name() != "headless" else k; return OS.get_keycode_string(l if l else k)
## what the game should be told when this key is pressed
func action(k: int, usual: String) -> String:
	if binds.is_empty(): return usual
	for c in binds: if binds[c] == k: return c
	return "" if binds.has(usual) else usual

var push := Vector2.ZERO
var pdir := ""
var prep := 0.0
## one step when the stick is pushed, then a slow repeat while it is held
var scr: ScrollContainer
func _nav(dt: float) -> void:
	if is_instance_valid(scr) and not scr.is_queued_for_deletion():
		var k := push.y if absf(push.y) > .3 else Input.get_axis("ui_up", "ui_down"); scr.scroll_vertical += int(k * dt * 900.0); return
	var d := ""
	var lim := .35 if pdir != "" else .62
	if push.length() > lim: d = ("ui_right" if push.x > 0 else "ui_left") if absf(push.x) > absf(push.y) * 1.25 else ("ui_down" if push.y > 0 else "ui_up") if absf(push.y) > absf(push.x) * 1.25 else pdir
	if d == "": pdir = ""; return
	if d == pdir:
		prep -= minf(dt, .05)
		if prep > 0: return
		prep = .13
	else: pdir = d; prep = .48
	for down in [true, false]: var a := InputEventAction.new(); a.action = d; a.pressed = down; Input.parse_input_event(a)

func _input(e: InputEvent) -> void:
	if tuning: get_viewport().set_input_as_handled(); return
	if now == "": return
	if e is InputEventJoypadMotion:                                # a stick is read as one push at a time, in _nav
		if e.axis < 2: push[e.axis] = e.axis_value
		if absf(e.axis_value) > .6 and not pad: pad = true; _foot()
		get_viewport().set_input_as_handled(); return
	var p := pad
	if e is InputEventJoypadButton or e is InputEventJoypadMotion and absf(e.axis_value) > .5: pad = true
	elif e is InputEventKey or e is InputEventMouseButton: pad = false
	if p != pad: _foot()
	if binding != null:
		if e is InputEventKey and e.pressed and not e.echo:
			get_viewport().set_input_as_handled(); var k: int = e.physical_keycode
			if k != KEY_ESCAPE and not k in [KEY_F3, KEY_F11, KEY_P]:
				var c: String = binding.val; var o := code_key(c)
				for a in ACT: if a[0] != c and code_key(a[0]) == k: binds[a[0]] = o
				binds[c] = k; keep(); ui("ok")
			binding = null; for r in hold.find_children("*", "", true, false): if r is Row: r.queue_redraw()
		elif e is InputEventMouseButton and e.pressed or e is InputEventJoypadButton and e.pressed: var b = binding; binding = null; b.queue_redraw(); get_viewport().set_input_as_handled()
		return
	if now == "title":
		if e is InputEventKey and e.pressed and not e.echo or e is InputEventMouseButton and e.pressed or e is InputEventJoypadButton and e.pressed: get_viewport().set_input_as_handled(); main.tell({"wake": 1}); ui("ok"); show_("main")
		return
	if e.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled(); if hud.dl and hud.dl.win and hud.dl.win.visible: hud.dl._close(); return
		ui("back")
		if picker: picker.get_meta("done").call()
		elif now == "settings": var b := back_to if back_to != "" else "main"; back_to = ""; show_(b)
		elif now in ["brief", "chap"]: show_("main")
		elif now == "pause": main.tell({"click": "bres"})
	elif now == "pause" and e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START: get_viewport().set_input_as_handled(); ui("back"); main.tell({"click": "bres"})
	elif now == "settings" and picker == null and not (hud.dl and hud.dl.win and hud.dl.win.visible):
		var d := 0
		if e is InputEventKey and e.pressed and not e.echo: d = -1 if e.physical_keycode == KEY_Q else 1 if e.physical_keycode == KEY_E else 0
		elif e is InputEventJoypadButton and e.pressed: d = -1 if e.button_index == JOY_BUTTON_LEFT_SHOULDER else 1 if e.button_index == JOY_BUTTON_RIGHT_SHOULDER else 0
		if d: get_viewport().set_input_as_handled(); page(tab + d)

func _process(dt: float) -> void:
	if main.get("snd"): main.snd.mgoal = float(cfg.mus) * .8 if now in ["title", "main", "chap", "brief", "end"] or now == "settings" and back_to != "pause" else 0.0
	if now != "" and binding == null: _nav(dt)
	elif push != Vector2.ZERO: push = Vector2.ZERO; pdir = ""
	var m: ShaderMaterial = bg.material; var k := 1 - exp(-dt * 7)
	for a in goal: amt[a] = lerpf(amt[a], goal[a], k); m.set_shader_parameter(a, amt[a])
	var fd: float = float(hud.o.get("mf", 0)) if now in ["title", "main"] else 0.0
	m.set_shader_parameter("fade", fd); bg.visible = now != "" or amt.dim + amt.side + amt.blur > .02
	if now == "load":
		var l := hold.get_node_or_null("line"); if l: l.set_meta("p", lerpf(l.get_meta("p"), load_p, 1 - exp(-dt * 4))); l.queue_redraw()
		var s := hold.get_node_or_null("say"); if s: s.text = load_t
	elif now == "title":
		var a := hold.get_node_or_null("any"); if a and Time.get_ticks_msec() % 1 == 0: a.self_modulate.a = .62 + .38 * sin(Time.get_ticks_msec() * .003)
