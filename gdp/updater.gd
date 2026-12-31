extends Node
## Updates from GitHub, the same way as MELVILLE: looks at the releases page a few seconds after the start and then every half hour.
## The UPDATE button lights up when there is a newer version. Pressing it downloads the installer, checks it, runs it and closes the game; the installer starts the new one.
const REPO := "ShallowMouse/Crossroads-1944-Releases"
const SETUP := "Crossroads-1944-Setup"
var hud
var b: Button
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
	var t := Timer.new(); t.wait_time = 1800; t.autostart = true; t.timeout.connect(check); add_child(t); get_tree().create_timer(4).timeout.connect(check); paint()

func button() -> Button:
	b = hud._btn("Update", press); paint(); return b

func paint() -> void:
	if b == null: return
	b.disabled = url == "" or busy; b.modulate.a = .45 if url == "" else 1.0; b.tooltip_text = ("Version %s is out. You have %s.\n%s" % [ver, mine(), notes]) if url != "" else "You have version %s. This lights up when a newer one is out." % mine()
	b.text = said if said != "" else ("Update to " + ver if url != "" else "Update")

func _get_json(path: String, done: Callable) -> void:
	var h := HTTPRequest.new(); h.timeout = 15; add_child(h)
	h.request_completed.connect(func(r: int, code: int, _hd, body: PackedByteArray): h.queue_free(); done.call(JSON.parse_string(body.get_string_from_utf8()) if r == OK and code == 200 else null))
	if h.request(_host() + "/repos/" + REPO + path, ["User-Agent: Crossroads1944", "Accept: application/vnd.github+json"]) != OK: h.queue_free()

func check() -> void:
	if busy or url != "": return
	_get_json("/releases/latest", func(j):
		if not j is Dictionary: return
		var v := str(j.get("tag_name", "")).lstrip("vV")
		if v == "" or not newer(v, mine()): return
		for a in j.get("assets", []):
			var n := str(a.name)
			if n.begins_with(SETUP) and n.ends_with(".exe"):
				url = a.browser_download_url; file = n; size = int(a.get("size", 0)); var d = a.get("digest"); sha = d.trim_prefix("sha256:") if d is String and d.begins_with("sha256:") else ""
		if url == "": return
		if not _ours(url): url = ""; return
		ver = v; notes = _line(str(j.get("body", ""))); paint()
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
		busy = false; said = ""; paint(); b.tooltip_text = "The update could not be downloaded (%s). Opening it in your browser instead." % why; OS.shell_open("https://github.com/" + REPO + "/releases/latest"))
	if down.request(url, ["User-Agent: Crossroads1944", "Accept: application/octet-stream"]) != OK: busy = false; said = ""; paint()

func _run(p: String) -> void:
	said = "Installing"; paint()
	if OS.has_feature("windows"):
		# closes this game, puts the new one in its place and starts it
		if OS.create_process(p, ["/SILENT", "/SP-", "/SUPPRESSMSGBOXES", "/CLOSEAPPLICATIONS"]) > 0: get_tree().quit(); return
	else: print("UPDATE ready ", p); DirAccess.remove_absolute(p)
	busy = false; said = ""; paint(); b.tooltip_text = "The installer could not be started. It is saved at " + p

func _process(_d: float) -> void:
	if down and b:
		var t := down.get_body_size() if down.get_body_size() > 0 else size
		if t > 0: b.text = "Downloading %d%%" % int(100.0 * down.get_downloaded_bytes() / t)
