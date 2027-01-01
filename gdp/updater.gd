extends Node
## Updates from GitHub, the same way as MELVILLE: looks at the releases page a few seconds after the start, whenever a menu or the pause screen opens, and every few minutes while one stays open. Never during the fighting.
## The UPDATE button lights up when there is a newer version. Pressing it downloads the installer, checks it, runs it and closes the game; the installer starts the new one.
const REPO := "ShallowMouse/Crossroads-1944-Releases"
const SETUP := "Crossroads-1944-Setup"
var hud
var ver := ""
var url := ""
var file := ""
var sha := ""
var size := 0
var notes := ""
var busy := false
var tries := 0
var down: HTTPRequest
var said := ""

static func mine() -> String: return str(ProjectSettings.get_setting("application/config/version", "1.0.0"))
static func newer(a: String, than: String) -> bool:
	var x := a.lstrip("vV").split("."); var y := than.lstrip("vV").split(".")
	for i in maxi(x.size(), y.size()):
		var p := int(x[i]) if i < x.size() else 0; var q := int(y[i]) if i < y.size() else 0
		if p != q: return p > q
	return false

func _host() -> String:
	# a stand-in address is for trying this out while building the game; a finished game only ever asks GitHub
	return OS.get_environment("CR_UPD_API") if not OS.has_feature("template") and OS.get_environment("CR_UPD_API") != "" else "https://api.github.com"

func _ready() -> void:
	var t := Timer.new(); t.wait_time = 60; t.autostart = true; t.timeout.connect(func(): idle(300)); add_child(t); get_tree().create_timer(4).timeout.connect(func(): idle(20)); paint()

static var last := -1000000
## a quiet moment: nobody is playing, and it is a while since the last look
func idle(gap := 90) -> void:
	if hud.menu == null or hud.menu.now in ["", "load"] or Time.get_ticks_msec() - last < gap * 1000: return
	check()

var item
var mark: Label
var tip := ""
func paint(t := "") -> void:
	if item == null or not is_instance_valid(item): return
	item.off = url == "" and not busy; item.focus_mode = Control.FOCUS_NONE if item.off else Control.FOCUS_ALL
	item.text = t if t != "" else said if said != "" else ("Update to " + ver if url != "" else "Up to date")
	item.hint = tip if tip != "" else ("Version %s is out. You have %s.\n%s" % [ver, mine(), notes] if url != "" else ""); item.queue_redraw()

func _get_json(path: String, done: Callable) -> void:
	var h := HTTPRequest.new(); h.timeout = 15; add_child(h)
	h.request_completed.connect(func(r: int, code: int, _hd, body: PackedByteArray): h.queue_free(); done.call(JSON.parse_string(body.get_string_from_utf8()) if r == OK and code == 200 else null))
	if h.request(_host() + "/repos/" + REPO + path, ["User-Agent: Crossroads1944", "Accept: application/vnd.github+json"]) != OK: h.queue_free()

func check() -> void:
	if busy: return
	last = Time.get_ticks_msec()
	_get_json("/releases/latest", func(j):
		if not j is Dictionary: return
		var v := str(j.get("tag_name", "")).lstrip("vV")
		if v == "" or not newer(v, mine()) or v == ver: return
		for a in j.get("assets", []):
			var n := str(a.name)
			if n.begins_with(SETUP) and n.ends_with(".exe"):
				url = a.browser_download_url; file = n; size = int(a.get("size", 0)); var d = a.get("digest"); sha = d.trim_prefix("sha256:") if d is String and d.begins_with("sha256:") else ""
		if url == "": return
		if not _ours(url): url = ""; return
		ver = v; notes = _line(str(j.get("body", ""))); paint(); if is_instance_valid(mark): mark.text = "Version %s is out. Update from the main menu" % ver
		_get_json("/releases?per_page=30", func(l):
			if not l is Array: return
			var o: Array[String] = []
			for r in l:
				var w := str(r.get("tag_name", "")).lstrip("vV"); var s := _line(str(r.get("body", "")))
				if newer(w, mine()) and not newer(w, ver) and s != "" and not s in o and o.size() < 10: o.append(s)
			if o.size(): notes = "\n".join(o); paint()))

func _ours(u: String) -> bool: return u.begins_with("https://github.com/" + REPO + "/releases/download/") or _host() != "https://api.github.com"

static func _line(s: String) -> String:
	for l in s.split("\n"):
		var x := l.strip_edges().lstrip("-*# ").strip_edges()
		if x != "" and not x.to_lower().begins_with("co-authored") and not x.to_lower().begins_with("claude-"): return x
	return ""

func press() -> void:
	if url == "" or busy: return
	busy = true; tries = 0; _fetch()

func _fetch() -> void:
	tries += 1; said = "Downloading"; paint()
	var to := OS.get_cache_dir().path_join("%s-%d.exe" % [file.get_basename(), int(Time.get_unix_time_from_system())])
	down = HTTPRequest.new(); down.download_file = to; down.use_threads = true; down.max_redirects = 10; down.body_size_limit = -1; add_child(down)
	down.request_completed.connect(func(r: int, code: int, _hd, _bd):
		down.queue_free(); down = null; var why := ""
		if r != OK: why = "no connection to GitHub"
		elif code != 200: why = "GitHub answered %d" % code
		else:
			var f := FileAccess.open(to, FileAccess.READ); var n := f.get_length() if f else 0; if f: f.close()
			if n < 100000 or size > 0 and n != size: why = "it stopped part-way"
			elif sha != "" and FileAccess.get_sha256(to) != sha: why = "the file was damaged on the way"
		if why == "": _run(to); return
		DirAccess.remove_absolute(to)
		if tries < 3: get_tree().create_timer(1.5 * tries).timeout.connect(_fetch); return
		busy = false; said = ""; tip = "The update could not be downloaded (%s). Opening it in your browser instead." % why; paint(); OS.shell_open("https://github.com/" + REPO + "/releases/latest"))
	if down.request(url, ["User-Agent: Crossroads1944", "Accept: application/octet-stream"]) != OK: busy = false; said = ""; paint()

func _run(p: String) -> void:
	said = "Installing"; paint()
	if OS.has_feature("windows"):
		# closes this game, puts the new one in its place and starts it
		if OS.create_process(p, ["/SILENT", "/SP-", "/SUPPRESSMSGBOXES", "/CLOSEAPPLICATIONS"]) > 0: get_tree().quit(); return
	else: print("UPDATE ready ", p); DirAccess.remove_absolute(p)
	busy = false; said = ""; tip = "The installer could not be started. It is saved at " + p; paint()

func _process(_d: float) -> void:
	if down:
		var t := down.get_body_size() if down.get_body_size() > 0 else size
		if t > 0: paint("Downloading %d%%" % int(100.0 * down.get_downloaded_bytes() / t))
