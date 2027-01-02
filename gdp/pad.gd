extends RefCounted
## Controller. Turns sticks and buttons into the same actions the keyboard gives, so everything in the game can be reached.
## Every layout is a list of what each button does; the menu shows the one in use.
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

const DO := {"jump": "Jump, or climb over a wall", "crouch": "Crouch, hold to lie down. Running: slide, hold to dive", "use": "Reload or use. Hold to check ammunition", "swap": "Other weapon", "smoke": "Throw smoke", "nade": "Throw grenade", "talk": "Hold and speak an order", "map": "Hold for the compass"}
const LAY := {
	"Default": {"a": "jump", "b": "crouch", "x": "use", "y": "swap", "lb": "smoke", "rb": "nade", "r3": "talk"},
	"Tactical": {"a": "jump", "b": "talk", "x": "use", "y": "swap", "lb": "smoke", "rb": "nade", "r3": "crouch"},
	"Bumper jumper": {"a": "smoke", "b": "crouch", "x": "use", "y": "swap", "lb": "jump", "rb": "nade", "r3": "talk"},
	"Bumper jumper tactical": {"a": "smoke", "b": "talk", "x": "use", "y": "swap", "lb": "jump", "rb": "nade", "r3": "crouch"},
	"One hand on the sights": {"a": "crouch", "b": "nade", "x": "use", "y": "swap", "lb": "jump", "rb": "smoke", "r3": "talk"},
	"Squad leader": {"a": "jump", "b": "crouch", "x": "use", "y": "swap", "lb": "talk", "rb": "nade", "r3": "map"},
	"Squad leader tactical": {"a": "jump", "b": "map", "x": "use", "y": "swap", "lb": "talk", "rb": "nade", "r3": "crouch"}}
## the button other shooters use for it: the compass where there is one, otherwise the spoken order
func melee() -> String: return "map" if "map" in layout().values() else "talk"
func says(a: String) -> String: return DO[a] + (". Tap for the bayonet or rifle butt" if a == melee() else "")
func layout() -> Dictionary: return LAY.get(hud.menu.cfg.lay, LAY.Default)
## which button does this, by its printed name
func who(act: String) -> String:
	var L := layout()
	for k in L: if L[k] == act: return "Right stick in" if k == "r3" else named({"a": "A", "b": "B", "x": "X", "y": "Y", "lb": "LB", "rb": "RB"}[k])
	return ""

## the controllers plugged in, told apart by number when two are the same
func list() -> Array:
	var out := []; var seen_ := {}
	for d in Input.get_connected_joypads():
		var n := Input.get_joy_name(d).strip_edges(); if n == "": n = "Controller"
		seen_[n] = seen_.get(n, 0) + 1; out.append([d, n if seen_[n] == 1 else "%s (%d)" % [n, seen_[n]]])
	return out
func _mine(d: int) -> bool:
	var w: String = hud.menu.cfg.pad; if w == "Any": return true
	var L := list(); var any := false
	for q in L:
		if q[1] == w: any = true
		if q[0] == d and q[1] == w: return true
	return not any                                              # the chosen one is unplugged: take whatever is there

func sony() -> bool:
	var g: String = hud.menu.cfg.glyph
	if g != "Auto": return g == "PlayStation"
	var n := Input.get_joy_name(maxi(dev, 0)).to_lower(); return "ps3" in n or "ps4" in n or "ps5" in n or "dualsense" in n or "dualshock" in n or "sony" in n or "playstation" in n
func named(b: String) -> String: return (PS if sony() else XB).get(b, b)

func seen(e: InputEvent) -> void:
	if (e is InputEventJoypadButton or e is InputEventJoypadMotion) and not _mine(e.device): return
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
	if dev >= 0 and not _mine(dev) and not OS.has_environment("CR_TEST"):
		for d in j: if _mine(d): dev = d; break
	if dev < 0 or not (main.get_window().has_focus() or OS.has_environment("CR_TEST")):
		if held.size(): drop()
		return null
	var ax := func(i: int) -> float: return Input.get_joy_axis(dev, i)
	var bt := func(i: int) -> bool: return Input.is_joy_button_pressed(dev, i)
	var L := Vector2(ax.call(0), ax.call(1)); var R := Vector2(ax.call(2), ax.call(3))
	if c.sticks.ends_with("wapped"): var q := L; L = R; R = q
	if c.sticks.begins_with("Legacy"): var q := L.x; L.x = R.x; R.x = q
	var lt: float = ax.call(4); var rt: float = ax.call(5); var lb: bool = bt.call(JOY_BUTTON_LEFT_SHOULDER); var rb: bool = bt.call(JOY_BUTTON_RIGHT_SHOULDER)
	if c.trig == "Swapped": var a := lt; var b := rt; lt = 1.0 if lb else 0.0; rt = 1.0 if rb else 0.0; lb = a > .4; rb = b > .4
	var l3: bool = bt.call(JOY_BUTTON_RIGHT_STICK if c.sticks.ends_with("wapped") else JOY_BUTTON_LEFT_STICK); var r3: bool = bt.call(JOY_BUTTON_LEFT_STICK if c.sticks.ends_with("wapped") else JOY_BUTTON_RIGHT_STICK)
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
	if fresh:
		fresh = false; was = n.duplicate(); var F := {}; var Y := layout()
		for k in Y: F[Y[k]] = n[k]
		was.does = F
	var A := layout(); var does := {}                             # what is being asked for, whichever button asks
	for k in A: if not (n.v and k in ["a", "b", "x", "y"]): does[A[k]] = n[k]
	var wd: Dictionary = was.get("does", {}); n.does = does
	var ask := func(k: String) -> bool: return does.get(k, false) and not wd.get(k, false)
	var end := func(k: String) -> bool: return not does.get(k, false) and wd.get(k, false)
	for k in ["crouch", "use"]:
		if ask.call(k):
			t[k] = 0.0
			if k == "crouch" and run and mv.length() > .5: _tap("KeyC"); t.slid = true
		elif does.get(k, false) and t.has(k): t[k] += dt
	card = n.v
	if hit.call("s"): _tap("Escape")
	if n.v:                                                    # the second set of buttons
		t.erase("crouch"); t.erase("use")
		if hit.call("a"): _tap("KeyY")
		if hit.call("b"): _tap("KeyJ")
		if hit.call("x"): _tap("KeyT")
		if hit.call("y"): _tap("KeyH")
	if ask.call("jump"): _key("Space", true)
	if not does.get("jump", false): _key("Space", false)
	if ask.call("swap"): _tap("Swap")
	if ask.call("nade"): _tap("KeyG")
	if ask.call("smoke"): _tap("KeyH")
	if t.has("crouch"):
		if end.call("crouch"):
			if not t.get("slid", false): _tap("KeyC")
			t.erase("crouch"); t.erase("slid")
		elif t.crouch > (.22 if t.get("slid", false) else .33): _tap("KeyZ"); run = false; t.erase("crouch"); t.erase("slid")
	if ask.call("use") and hud.o.get("use", "") != "": using = true; t.erase("use")
	if t.has("use"):
		if end.call("use"): _tap("KeyR"); t.erase("use")
		elif t.use > .45: _tap("KeyT"); t.erase("use")
	if not n.v:
		if hit.call("u"): _tap("KeyV")
		if hit.call("d"): _tap("KeyX")
		if not aim:
			if hit.call("l"): _tap("KeyB")
			if hit.call("r"): _tap("KeyN")
	if not does.get("use", false): using = false
	# a tap on the melee button is the bayonet, or at once with a man in reach; held, it does what it always did
	var mb := melee()
	if ask.call(mb):
		t.mel = 0.0
		if hud.o.get("mel", 0) == 1: _tap("Digit3"); t.mel = -1.0
	elif t.has("mel"):
		if end.call(mb):
			if t.mel >= 0 and t.mel < .22: _tap("Digit3")
			t.erase("mel")
		elif t.mel >= 0: t.mel += dt
	var stabbing: bool = t.get("mel", 0.0) < 0
	_key("KeyF", using); _key("Tab", does.get("talk", false) and not (stabbing and mb == "talk")); _key("KeyM", does.get("map", false) and not (stabbing and mb == "map") or n.v)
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
	if "Press N" in s: s = s.replace("Press N", "Press " + ("D-pad right" if on else hud.menu.keyname("KeyN")))
	if "Press 3" in s: s = s.replace("Press 3", "Tap " + who(melee()) if on else "Press " + hud.menu.keyname("Digit3"))
	if "Press V" in s: s = s.replace("Press V", "Press " + ("D-pad up" if on else hud.menu.keyname("KeyV")))
	if s.begins_with("F to "): return (who("use") if on else hud.menu.keyname("KeyF")) + s.substr(1)
	if not ("Hold F " in s): return s
	return s.replace("Hold F ", "Hold %s " % (who("use") if on else hud.menu.keyname("KeyF")))
