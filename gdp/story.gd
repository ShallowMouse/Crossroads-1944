extends Control
## The story: one battle leads to the next, and what the father told his son comes in between.
## Words on a dark screen, spoken; any key goes on. Inside a memory he talks over it.
const CH := [{"b": "The Drop"}, {"b": "Memory", "card": ["h1", "d0"], "talk": ["d1", "d2", "d3", "d4"], "after": ["d5"]}, {"b": "Carentan", "card": ["h2"]},
	{"b": "Boards", "card": ["h3", "e0"], "talk": ["e1", "e2", "e3", "e4"], "after": ["e5", "h4"]}]
const NAME := ["The night drop", "The wall", "Carentan", "The boards"]
const LINE := {
	"h1": "There was a ladder against the church at Beuzeville. Somebody had been mending the roof when the war got in the way. I stood and looked at it longer than I should have. My father could never walk past a ladder.",
	"d0": "You want to hear about the wall. Everybody wants to hear about the wall. Well. It was a ladder, son. One ladder, and a whole town sitting up there behind it.",
	"d1": "There was fog. Maybe there was fog. There is now, whenever I think about it.",
	"d2": "Then there was another wall. Or it was the same wall twice. I’ve told it both ways.",
	"d3": "The last one, the ladder only reached from a little stone bridge. Now that part’s true. I could draw you that bridge.",
	"d4": "And then we were in. A street. Some doors. I never did learn the name of it. There were people down in the cellars, and they’d been waiting four years.",
	"d5": "They came out and kissed us. I had mud up to here. I don’t think I’ve been looked at like that since. Your mother says I ought to start with that part.",
	"h2": "He always stopped there. If you asked him who was on the ladder before him, he would go out and see to the garden. It was getting light. Somebody said Carentan was south of us, so we picked up our things.",
	"h3": "Behind Carentan the fields were under water. Four of us carried a man out across one, and it was hardly past our knees. My father told me once that it took eight. I asked him, eight what? He got up and shut the window.",
	"e0": "No. Not that one.",
	"e1": "You stay on the boards. That is all I’m going to tell you about it. You stay on the boards.",
	"e2": "They said it had been a farm.",
	"e3": "It hadn’t been cut. Somebody knew that. Somebody must have known that.",
	"e4": "The next day they stopped shooting. They stood up and watched us. They let us do it. I’ve never known where to put that.",
	"e5": "Go to bed, son.",
	"h4": "He only ever told it the once. In the morning he asked me not to say anything to my mother, and I never have. I had not thought about it in years."}
var hud
var menu
var vo := AudioStreamPlayer.new()
var dark := ColorRect.new()
var say := Label.new()
var low := Label.new()
var skip := false
var last := -1
var wait := 0.0
var on := false
signal went

func setup(h) -> void:
	hud = h; menu = h.menu; set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; add_child(vo); vo.volume_db = 2.0
	dark.color = Color("0b0b09"); dark.set_anchors_and_offsets_preset(PRESET_FULL_RECT); dark.visible = false; dark.mouse_filter = MOUSE_FILTER_STOP; add_child(dark)
	menu._dress(say, hud.st, 44, menu.BONE, 1180); say.set_anchors_preset(PRESET_CENTER); say.grow_horizontal = GROW_DIRECTION_BOTH; say.grow_vertical = GROW_DIRECTION_BOTH; say.add_theme_constant_override("line_spacing", 10); dark.add_child(say)
	menu._dress(low, hud.b5, 27, menu.BONE, 1060); low.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; low.add_theme_constant_override("outline_size", 9); low.add_theme_color_override("font_outline_color", Color(0, 0, 0, .55)); low.set_anchors_preset(PRESET_CENTER_BOTTOM); low.grow_horizontal = GROW_DIRECTION_BOTH; low.grow_vertical = GROW_DIRECTION_BEGIN; low.offset_bottom = -120; low.modulate.a = 0.0; low.mouse_filter = MOUSE_FILTER_IGNORE; add_child(low)

func telling() -> bool: return menu.cfg.told and int(menu.cfg.story) < CH.size() and CH[int(menu.cfg.story)].b == menu.cfg.battle
func _input(e: InputEvent) -> void:
	if on and (e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton) and e.pressed and not e.is_echo(): skip = true; get_viewport().set_input_as_handled()

## words that come as he says them
func cards(l: Array) -> void:
	on = true; Input.mouse_mode = Input.MOUSE_MODE_HIDDEN; dark.visible = true; dark.modulate.a = 1.0; menu.hold.visible = false; menu.foot.visible = false
	for k in (l if not OS.has_environment("CR_SKIP") else []):
		say.text = LINE[k]; say.visible_ratio = 0.0; say.modulate = Color(1, 1, 1, 1) if k[0] == "h" else Color(.93, .86, .72, 1); skip = false; await get_tree().create_timer(.7).timeout
		vo.stream = load("res://story/%s.ogg" % k); vo.play(); var t := 0.0; var t0 := Time.get_ticks_msec(); var len: float = vo.stream.get_length() if vo.stream else LINE[k].length() * .07
		while t < len + 1.3 and not skip: t = (Time.get_ticks_msec() - t0) / 1000.0; say.visible_ratio = clampf(t / (len * .97), 0, 1); await get_tree().process_frame
		vo.stop(); var w := create_tween(); w.tween_property(say, "modulate:a", 0.0, .5); await w.finished
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; on = false; menu.hold.visible = true; menu.foot.visible = true
func lift() -> void:
	var w := create_tween(); w.tween_property(dark, "modulate:a", 0.0, 2.2); await w.finished; dark.visible = false

## when a battle has been loaded: what comes before it
func opened() -> bool:
	if not telling(): return false
	var c: Dictionary = CH[int(menu.cfg.story)]
	if c.has("card"): await cards(c.card)
	if c.has("talk"):
		menu.now = "load"; menu.main.tell({"click": "go"}); var t := 0.0
		while t < 20.0 and not hud.o.get("hud", false): t += get_process_delta_time(); await get_tree().process_frame
		menu.show_(""); last = -1; wait = 2.5; lift(); return true
	dark.visible = false; menu.show_("brief"); return true
func begin(i: int) -> void:
	menu.cfg.story = i; menu.cfg.told = true; var k: String = CH[i].b
	if k == menu.cfg.battle and not CH[i].has("talk"): menu.keep(); menu.show_("brief")
	else: menu.cfg.battle = "" if k == menu.cfg.battle else menu.cfg.battle; menu.battle(k)
func more() -> bool: return telling() and int(menu.cfg.story) + 1 < CH.size()
func next() -> void: begin(int(menu.cfg.story) + 1)
## a memory has no reckoning at the end of it
func over() -> void:
	low.modulate.a = 0.0; var c := _mem(); await cards(c.after)
	if more(): next()
	else: menu.cfg.told = false; menu.keep(); main_back()
func main_back() -> void: menu.main.tell({"click": "tomenu"}); await get_tree().create_timer(.6).timeout; menu.show_("main"); lift()
func _mem() -> Dictionary:
	for c in CH: if c.b == menu.cfg.battle and c.has("talk"): return c
	return {}

func _process(dt: float) -> void:
	var o: Dictionary = hud.o
	if not menu.bt().has("mem") or on or dark.visible and dark.modulate.a > .9 or menu.open() or not o.get("hud", false): 
		if menu.open() and vo.playing and not on: vo.stream_paused = true
		return
	if vo.stream_paused: vo.stream_paused = false
	var ph := int(o.get("ph", 0))
	if ph != last: last = ph; wait = maxf(wait, 2.0)
	if wait > 0:
		wait -= dt
		if wait <= 0 and ph < 4: var k: String = _mem().talk[ph]; low.text = LINE[k]; vo.stream = load("res://story/%s.ogg" % k); vo.play()
	low.modulate.a = move_toward(low.modulate.a, 1.0 if vo.playing else 0.0, dt * 1.6)
