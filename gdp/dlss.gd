extends RefCounted
## NVIDIA DLSS. The game does not carry NVIDIA's files: whoever plays reads and accepts NVIDIA's licence, and they are then fetched from NVIDIA.

const Runtime := preload("res://addons/latency_upscaling/nvidia_runtime.gd")
const Q := {"Auto": 0, "Quality": 2, "Balanced": 3, "Performance": 4}
var hud
var L = Engine.get_singleton("LatencyUpscaling") if Engine.has_singleton("LatencyUpscaling") else null
var win: PanelContainer
var text := TextEdit.new()
var tick := CheckBox.new()
var ok: Button
var msg := Label.new()
var bar := ProgressBar.new()
var http: HTTPRequest
var checked := false
var busy := false
var fetched := false

func dir() -> String: return OS.get_executable_path().get_base_dir().path_join("nvidia")
func installed() -> bool: return Runtime.is_installed(dir())

func apply(u: String) -> void:
	if not L: return
	L.set("reflex_mode", 1)
	L.set("dlss_enabled", u != "Off"); L.set("dlss_quality", Q.get(u, 0))

func status() -> String:
	if not L: return "DLSS: not on this system"
	var s: Dictionary = L.get_latency_stats()
	return "DLSS %s\nReflex %s, %.0f ms" % [L.get_dlss_status(), L.get_reflex_status(), s.get("sim_start_to_gpu_end_ms", 0.0)]

func row(b: VBoxContainer) -> void:
	var t: Label = hud._lab(Label.new(), hud.b5, 16, false); t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; b.add_child(t)
	if not L: t.text = "NVIDIA DLSS needs Windows. The built-in upscaler is used here."; return
	if fetched: t.text = "NVIDIA DLSS is in place. Close the game and start it again to use it."; return
	if installed(): t.text = "NVIDIA DLSS: " + L.get_dlss_status(); return
	t.text = "NVIDIA DLSS is not set up yet, so the built-in upscaler is used. It needs a GeForce RTX card and a %d MB download from NVIDIA." % (Runtime.archive_size() / 1000000)
	b.add_child(hud._btn("Get DLSS from NVIDIA", open))

func open() -> void:
	if win: win.visible = true; return
	win = PanelContainer.new(); win.add_theme_stylebox_override("panel", hud._box(Color(hud.OL, 1), 24)); win.anchor_left = .5; win.anchor_right = .5; win.anchor_top = .05; win.anchor_bottom = .95; win.offset_left = -430; win.offset_right = 430
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 12); win.add_child(v)
	var h: Label = hud._lab(Label.new(), hud.st, 34, false); h.text = "NVIDIA DLSS"; v.add_child(h)
	var d: Label = hud._lab(Label.new(), hud.b5, 18, false); d.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; d.text = "DLSS belongs to NVIDIA and comes under NVIDIA's own licence. Please read it. If you accept it, the game downloads the files from NVIDIA's page on GitHub, checks that they are the genuine ones and puts them in the game's folder."; v.add_child(d)
	text.editable = false; text.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY; text.size_flags_vertical = Control.SIZE_EXPAND_FILL; text.text = "Fetching the licence..."; v.add_child(text)
	tick.text = "I have read and accept the NVIDIA RTX SDKs licence"; tick.disabled = true; tick.toggled.connect(func(_x): _refresh()); v.add_child(tick)
	bar.visible = false; bar.max_value = 100; v.add_child(bar)
	hud._lab(msg, hud.b5, 17, false); msg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(msg)
	var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 8); ok = hud._btn("Download and install", _go, true); r.add_child(ok); r.add_child(hud._btn("Close", _close)); v.add_child(r)
	hud.root.add_child(win); _refresh(); _licence()

func _refresh() -> void: ok.disabled = not (checked and tick.button_pressed) or busy

func _close() -> void:
	if busy and http: http.cancel_request()
	win.visible = false; hud.options()

func _fetch(url: String, to := "") -> Array:
	http = HTTPRequest.new(); http.timeout = 0.0 if to != "" else 30.0; http.use_threads = true; http.download_file = to; hud.add_child(http)
	var e := http.request(url, ["User-Agent: crossroads-1944"])
	if e != OK: http.queue_free(); return [false, PackedByteArray(), "no connection"]
	var x: Array = await http.request_completed
	http.queue_free()
	return [x[0] == HTTPRequest.RESULT_SUCCESS and x[1] == 200, x[3], "answer %d, %d" % [x[0], x[1]]]

func _licence() -> void:
	for l: Dictionary in Runtime.manifest().licences:
		if not Runtime.requires_acceptance(l): continue
		var x: Array = await _fetch(l.text)
		var bad: String = Runtime.licence_text_problem(x[1], l, Runtime.lock()) if x[0] else "The licence could not be fetched (%s)." % x[2]
		if bad != "": text.text = l.page; msg.text = bad + " Nothing can be installed until it can be shown here."; return
		text.text = x[1].get_string_from_utf8(); checked = true; tick.disabled = false

func _go() -> void:
	busy = true; _refresh(); bar.visible = true
	var lock: Dictionary = Runtime.lock(); var zip := OS.get_user_data_dir().path_join("streamline.zip")
	msg.text = "Downloading from NVIDIA..."
	var t := Timer.new(); t.wait_time = .25; t.autostart = true; t.timeout.connect(func(): if is_instance_valid(http): bar.value = 100.0 * http.get_downloaded_bytes() / maxf(1, float(lock.size)); msg.text = "Downloading from NVIDIA, %d of %d MB" % [http.get_downloaded_bytes() / 1000000, int(lock.size) / 1000000]); hud.add_child(t)
	var x: Array = await _fetch(lock.url, zip); t.queue_free()
	if x[0]:
		msg.text = "Checking and unpacking..."; await hud.get_tree().process_frame; await hud.get_tree().process_frame
		var who := OS.get_environment("USERNAME"); if who == "": who = "the player"
		DirAccess.make_dir_recursive_absolute(dir())
		var err: String = Runtime.install_from_zip(zip, dir(), true, {"accepted_by": who, "accepted_on": Time.get_date_string_from_system(), "how": "ticked the licence box in the game's settings", "recorded_with": "Crossroads 1944"}, lock)
		msg.text = "DLSS is in place. Close the game and start it again to use it." if err == "" else "It was not installed: " + err
		fetched = err == ""
	else: msg.text = "The download stopped (%s). Try again." % x[2]
	DirAccess.remove_absolute(zip); busy = false; tick.button_pressed = false; bar.visible = false; _refresh()
