extends RefCounted
## Controller. Turns sticks and buttons into the same actions the keyboard gives, so everything in the game can be reached.
##   Left stick move (press: run, or steady the aim)    Right stick look (press and hold: compass)
##   Left trigger aim        Right trigger fire          Left bumper hold to speak an order      Right bumper grenade
##   A climb over   B crouch, hold: lie down   X reload or use, hold: check ammunition   Y other weapon
##   D-pad up send, left hold, down follow, right mortars; while aiming, left and right lean
##   View (or the PlayStation touchpad) held: A drag a man, B morphine, X check ammunition, Y smoke            Menu pause
var main
var hud
var dev := -1
var on := false                 # the controller was the last thing touched
var was := {}
var t := {}
var held := {}                  # keys now down for the game
var run := false
var using := false
var look := Vector2.ZERO
var card := false
var fresh := true                # a button still down from the menus is not a new press
var rn := 0
const XB := {"A": "A", "B": "B", "X": "X", "Y": "Y", "LB": "LB", "RB": "RB", "LT": "LT", "RT": "RT", "LS": "Left stick", "RS": "Right stick", "VIEW": "View", "MENU": "Menu"}
const PS := {"A": "Cross", "B": "Circle", "X": "Square", "Y": "Triangle", "LB": "L1", "RB": "R1", "LT": "L2", "RT": "R2", "LS": "Left stick", "RS": "Right stick", "VIEW": "Create", "MENU": "Options"}

func sony() -> bool:
	var g: String = hud.menu.cfg.glyph
	if g != "Auto": return g == "PlayStation"
	var n := Input.get_joy_name(maxi(dev, 0)).to_lower(); return "ps3" in n or "ps4" in n or "ps5" in n or "dualsense" in n or "dualshock" in n or "sony" in n or "playstation" in n
func named(b: String) -> String: return (PS if sony() else XB).get(b, b)

func seen(e: InputEvent) -> void:
	if e is InputEventJoypadButton and e.pressed or e is InputEventJoypadMotion and absf(e.axis_value) > .4: on = true; dev = e.device
	elif e is InputEventKey or e is InputEventMouseButton or e is InputEventMouseMotion and e.relative.length() > 3: on = false

func _key(c: String, down: bool) -> void:
	if held.get(c, false) == down: return
	held[c] = down; main.ev.append(["kd" if down else "ku", c])
func _tap(c: String) -> void: main.ev.append(["kd", c]); main.ev.append(["ku", c])
func drop() -> void:
	for c in held: if held[c]: main.ev.append(["ku", c])
	held.clear(); t.clear(); was.clear(); run = false; using = false; look = Vector2.ZERO; card = false

static func stick(v: Vector2, dead: float) -> Vector2:
	var l := v.length(); if l < dead: return Vector2.ZERO
	return v / l * clampf((l - dead) / (.96 - dead), 0, 1)

func step(dt: float):
	var c: Dictionary = hud.menu.cfg; var j := Input.get_connected_joypads()
	if dev < 0 or not (dev in j) and not OS.has_environment("CR_TEST"):
		dev = j[0] if j.size() else -1
	if dev < 0 or not (main.get_window().has_focus() or OS.has_environment("CR_TEST")):
		if held.size(): drop()
		return null
	var ax := func(i: int) -> float: return Input.get_joy_axis(dev, i)
	var bt := func(i: int) -> bool: return Input.is_joy_button_pressed(dev, i)
	var L := Vector2(ax.call(0), ax.call(1)); var R := Vector2(ax.call(2), ax.call(3))
	if c.sticks == "Swapped": var q := L; L = R; R = q
	var lt: float = ax.call(4); var rt: float = ax.call(5); var lb: bool = bt.call(JOY_BUTTON_LEFT_SHOULDER); var rb: bool = bt.call(JOY_BUTTON_RIGHT_SHOULDER)
	if c.trig == "Swapped": var a := lt; var b := rt; lt = 1.0 if lb else 0.0; rt = 1.0 if rb else 0.0; lb = a > .4; rb = b > .4
	var l3: bool = bt.call(JOY_BUTTON_RIGHT_STICK if c.sticks == "Swapped" else JOY_BUTTON_LEFT_STICK); var r3: bool = bt.call(JOY_BUTTON_LEFT_STICK if c.sticks == "Swapped" else JOY_BUTTON_RIGHT_STICK)
	var aim := lt > (.25 if was.get("aim", false) else .4); var fire := rt > (.25 if was.get("fire", false) else .4)
	var mv := stick(L, .18)
	# looking: slow and exact near the middle, quick at the edge; it gathers a little speed when held right over
	var r := stick(R, c.dead); var m := r.length(); var want := Vector2.ZERO
	if m > 0:
		var edge: float = t.get("edge", 0.0); edge = minf(edge + dt * 1.6, 1.0) if m > .97 and not aim else 0.0; t.edge = edge
		want = r / m * (.30 * m + .70 * m * m * m) * float(c.psens) * (3.1 + 1.7 * edge)
	else: t.edge = 0.0
	want.y *= .68 * (-1.0 if c.pinv == "On" else 1.0)
	look = look.lerp(want, 1 - exp(-dt * 34))
	var n := {"a": bt.call(JOY_BUTTON_A), "b": bt.call(JOY_BUTTON_B), "x": bt.call(JOY_BUTTON_X), "y": bt.call(JOY_BUTTON_Y), "v": bt.call(JOY_BUTTON_BACK) or bt.call(JOY_BUTTON_TOUCHPAD), "s": bt.call(JOY_BUTTON_START), "lb": lb, "rb": rb, "l3": l3, "r3": r3, "u": bt.call(JOY_BUTTON_DPAD_UP), "d": bt.call(JOY_BUTTON_DPAD_DOWN), "l": bt.call(JOY_BUTTON_DPAD_LEFT), "r": bt.call(JOY_BUTTON_DPAD_RIGHT), "aim": aim, "fire": fire}
	var hit := func(k: String) -> bool: return n[k] and not was.get(k, false)
	var off := func(k: String) -> bool: return not n[k] and was.get(k, false)
	if fresh: fresh = false; was = n
	for k in ["b", "x"]:
		if hit.call(k): t[k] = 0.0
		elif n[k] and t.has(k): t[k] += dt
	card = n.v
	if hit.call("s"): _tap("Escape")
	if n.v:                                                    # the second set of buttons
		if hit.call("a"): _tap("KeyY")
		if hit.call("b"): _tap("KeyJ"); t.erase("b")
		if hit.call("x"): _tap("KeyT"); t.erase("x")
		if hit.call("y"): _tap("KeyH")
	else:
		if hit.call("a"): _key("Space", true)
		if hit.call("y"): _tap("Swap")
		if t.has("b"):
			if off.call("b"): _tap("KeyC"); t.erase("b")
			elif t.b > .33: _tap("KeyZ"); t.erase("b")
		if hit.call("x") and hud.o.get("use", "") != "": using = true; t.erase("x")
		if t.has("x"):
			if off.call("x"): _tap("KeyR"); t.erase("x")
			elif t.x > .45: _tap("KeyT"); t.erase("x")
		if hit.call("u"): _tap("KeyV")
		if hit.call("d"): _tap("KeyB")
		if not aim:
			if hit.call("l"): _tap("KeyX")
			if hit.call("r"): _tap("KeyN")
	if hit.call("rb"): _tap("KeyG")
	if not n.a: _key("Space", false)
	if not n.x: using = false
	_key("KeyF", using); _key("Tab", n.lb); _key("KeyM", n.r3)
	_key("KeyQ", aim and n.l and not n.v); _key("KeyE", aim and n.r and not n.v)
	# running stays on until the stick is let go, so nobody has to keep a stick pressed in
	if hit.call("l3") and not aim: run = not run
	if mv.y > -.45 or aim or fire: run = false
	_key("ShiftLeft", run or aim and n.l3)
	was = n
	o_rumble(); _lamp(dt)
	return [[mv.x, mv.y, look.x, look.y], [1.0 if aim else 0.0, 1.0 if fire else 0.0]]

## the light on a PlayStation controller: olive, and red for a moment when he is hit
var red := 0.0
var lamp := Color.BLACK
func _lamp(dt: float) -> void:
	red = maxf(0, red - dt); var c := Color(.9, .05, .02) if red > 0 else Color(.20, .26, .08)
	if c == lamp or not Input.has_method("has_joy_light"): return
	lamp = c; if Input.has_joy_light(dev): Input.set_joy_light(dev, c)

func o_rumble() -> bool:
	var k = hud.o.get("rn", 0)
	if k == 0 or k == rn: return false
	rn = k; var q: Array = hud.o.get("rum", [0, 0, 0])
	if q[1] >= 1.0: red = .5
	if on and hud.menu.cfg.rumble == "On": Input.start_joy_vibration(dev, clampf(q[0], 0, 1), clampf(q[1], 0, 1), q[2])
	return true

## "Hold F to treat his wound" with whatever is really in his hands
func words(s: String) -> String:
	if not ("Hold F " in s): return s
	return s.replace("Hold F ", "Hold %s " % (named("X") if on else hud.menu.keyname("KeyF")))
