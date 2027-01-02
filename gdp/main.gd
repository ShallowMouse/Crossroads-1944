extends Node3D
## Draws, plays the menus and takes the controls. The mission itself runs beside this in a small process of its own ("logic").

var srv := TCPServer.new()
var peer: StreamPeerTCP
var pid := -1
var ready_ := false
var hud
var cam := Camera3D.new()
var sun := DirectionalLight3D.new()
var flash := OmniLight3D.new()
var fire := OmniLight3D.new()
var env := Environment.new()
var we := WorldEnvironment.new()
var skym := ShaderMaterial.new()
var ev: Array = []
var tx := {}
var mats := {}
var geo := {}
var geo_dq := {}
var obj := {}
var sk_img: Array[Image] = []
var sk_tex: Array[ImageTexture] = []
var snd := preload("res://snd.gd").new()
var sk_now := PackedFloat32Array()
var sk_w := 64
var smoke_mm: RID
var smoke_inst: RID
var pend := false
var scen: RID
var st := {"S": {}, "OPT": {}}
var look := 0.0
var waited := 0.0
var t_logic := 0.0
var dlss = null
var gfx_done := ""
var eval_cb: Callable
var frames := 0
var started := Time.get_ticks_msec()
var ups_scale := 0.0
var slow := 0.0
var expo_k := 1.46

func _ready() -> void:
	get_window().title = "Rendezvous With Destiny"
	snd.main = self; add_child(snd)
	scen = get_world_3d().scenario
	Engine.max_fps = 0
	for g in [["g_nt", RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2D, null], ["g_h", RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2D, null], ["g_vis", RenderingServer.GLOBAL_VAR_TYPE_SAMPLER3D, null], ["g_vo", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4()], ["g_hr", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4(-124, -150, 216, 286)], ["g_wy", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, -9999.0], ["g_vk", RenderingServer.GLOBAL_VAR_TYPE_VEC2, Vector2(1, 1)], ["g_bnc", RenderingServer.GLOBAL_VAR_TYPE_VEC3, Vector3()], ["g_sun", RenderingServer.GLOBAL_VAR_TYPE_VEC3, Vector3(0, 1, 0)], ["g_fl", RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4()]]:
		if not again_: RenderingServer.global_shader_parameter_add(g[0], g[1], g[2])
		elif g[2] != null: RenderingServer.global_shader_parameter_set(g[0], g[2])
	_world()
	pad.main = self
	hud = load("res://hud.gd").new(); pad.hud = hud
	hud.main = self
	add_child(hud)
	if ClassDB.class_exists("LatencyUpscaling") or Engine.has_singleton("LatencyUpscaling"):
		dlss = Engine.get_singleton("LatencyUpscaling")
	srv.listen(0, "127.0.0.1")
	if hud.menu.cfg.battle in ["Le Quesnoy", "Memory", "Boards"]: _dull()
	if hud.menu.bt().has("mem"): env.adjustment_saturation = .60; env.adjustment_contrast *= .95
	elif hud.menu.cfg.battle == "The Drop": _night()
	if hud.menu.cfg.battle == "Boards": _rain()
	water.setup(env)
	snd.mus.stream = load("res://mu/%s.ogg" % hud.menu.bt().mus)
	_launch()

## 4 November 1918: low cloud and mist hanging over the ditches
func _dull() -> void:
	skym.set_shader_parameter("ov", 1.0); env.fog_density = 0.0034; env.fog_light_color = Color(.50, .53, .55).linear_to_srgb(); env.fog_sun_scatter = .06; env.fog_sky_affect = .25; env.adjustment_saturation = .94; env.ambient_light_energy = 1.0; sun.light_specular = .0; sun.light_angular_distance = 6.0

## thin rain, blown a little. It falls round the eye, and is only seen: no sound of its own
var rain: GPUParticles3D
var dusk := 1.0                                                        # first light: the eye gets used to it, but never quite enough
func _rain() -> void:
	dusk = .36
	rain = GPUParticles3D.new(); rain.amount = 1500; rain.lifetime = .8; rain.preprocess = 1.0; rain.local_coords = false; rain.visibility_aabb = AABB(Vector3(-12, -12, -12), Vector3(24, 24, 24)); rain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var p := ParticleProcessMaterial.new(); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = Vector3(9, 1.5, 9); p.direction = Vector3(-.16, -1, .08); p.spread = 1.5; p.initial_velocity_min = 8.0; p.initial_velocity_max = 10.5; p.gravity = Vector3.ZERO; p.particle_flag_align_y = true; rain.process_material = p
	var q := QuadMesh.new(); q.size = Vector2(.0035, .16); var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(.62, .66, .70, .17); m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y; m.billboard_keep_scale = true; m.disable_receive_shadows = true; m.proximity_fade_enabled = false; q.material = m; rain.draw_pass_1 = q; add_child(rain)

## the small hours of 6 June 1944
func _night() -> void:
	room = AABB(Vector3(-1200, -60, -700), Vector3(2400, 420, 1400))
	skym.set_shader_parameter("ni", 1.0); env.fog_density = .0026; env.fog_light_color = Color(.0235, .032, .048).linear_to_srgb(); env.fog_sun_scatter = .05; env.fog_sky_affect = .0; env.adjustment_saturation = .86; env.ambient_light_energy = 1.0; sun.light_angular_distance = .6; sun.light_specular = .5
	env.volumetric_fog_ambient_inject = .6; cam.far = 1500.0
var nt := []
var room := AABB(Vector3(-400, -60, -400), Vector3(800, 200, 800))   # everything that moves stays inside this
var water := preload("res://water.gd").new()
var guns: Array[OmniLight3D] = []                                        # other men's muzzles, lit for the instant they fire
var fires: Array[OmniLight3D] = []
func _more(l) -> void:
	var a: Array = l[0] if l is Array else []
	var b: Array = l[1] if l is Array else []
	for i in guns.size():
		guns[i].visible = i < a.size()
		if i < a.size(): guns[i].position = Vector3(a[i][0], a[i][1], a[i][2]); guns[i].light_energy = a[i][3] / PI
	for i in fires.size():
		fires[i].visible = i < b.size()
		if i < b.size(): fires[i].position = Vector3(b[i][0], b[i][1], b[i][2]); fires[i].light_energy = b[i][3] / PI

func _lamps() -> void:                                                 # what the logic says about the cloud outside and the lamp by the door
	var q = hud.o.get("nt"); if not q is Array or q == nt: return
	nt = q; env.fog_density = q[0]
	if q.size() > 5:                                                     # thick mist hides the sky too, and gives it its own colour
		var c := Vector3(.50, .535, .56) * clampf(sun.light_energy, .15, 1.0); var k := clampf((q[0] - .002) * 110.0, 0.0, .96)
		if k > .2:
			env.fog_sky_affect = 0.0; env.fog_light_color = Color(c.x, c.y, c.z).linear_to_srgb()
			skym.set_shader_parameter("mc", c); skym.set_shader_parameter("mi", k)
	fire.light_color = Color(q[1], q[2], q[3]); fire.omni_range = 9.0
	if q[4] > 0: nl = q[4]
	else: nl = 0.0
var nl := 0.0

func _launch() -> void:
	var base := OS.get_executable_path().get_base_dir().path_join("logic")
	var exe := base.path_join("node.exe" if OS.has_feature("windows") else "node")
	var js := base.path_join(hud.menu.bt().js)
	if OS.has_environment("CR_LOGIC"):
		js = OS.get_environment("CR_LOGIC"); exe = "node"
	if OS.has_environment("CR_TEST"): add_child(load("res://test.gd").new())
	if hud.menu.bt().has("mem"): OS.set_environment("CR_MEM", str(randi() % 1000000 + 1))
	else: OS.unset_environment("CR_MEM")
	pid = OS.create_process(exe, [js, str(srv.get_local_port())])
	if pid <= 0: hud.fatal("The game's logic could not start.\n" + exe)

## another battle: everything that belongs to this one goes, and the scene is built again for the new one. The window never closes
static var again_ := false
func swap() -> void:
	set_process(false); ready_ = false
	if pid > 0: OS.kill(pid); pid = -1
	_cut()
	srv.stop()
	for id in obj.keys(): _free(id)
	for k in occ: RenderingServer.free_rid(occ[k][1]); RenderingServer.free_rid(occ[k][0])
	occ.clear()
	if smoke_inst.is_valid(): RenderingServer.free_rid(smoke_inst); RenderingServer.free_rid(smoke_mm)
	for g in ["g_nt", "g_h", "g_vis"]: RenderingServer.global_shader_parameter_set(g, null)
	while AudioServer.bus_count > 1: AudioServer.remove_bus(1)
	while AudioServer.get_bus_effect_count(0) > 0: AudioServer.remove_bus_effect(0, 0)
	again_ = true; get_tree().reload_current_scene()

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST or w == NOTIFICATION_PREDELETE:
		if pid > 0: OS.kill(pid); pid = -1
		_cut()
	elif w == NOTIFICATION_APPLICATION_FOCUS_OUT: ev.append(["blur"])

func _world() -> void:
	cam.near = 0.045; cam.far = 900.0; cam.fov = 50.0
	add_child(cam); cam.make_current()
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 130.0
	sun.directional_shadow_split_1 = 0.06; sun.directional_shadow_split_2 = 0.18; sun.directional_shadow_split_3 = 0.45
	sun.directional_shadow_blend_splits = true
	sun.light_angular_distance = 0.53
	sun.shadow_bias = 0.03; sun.shadow_normal_bias = 1.2
	add_child(sun)
	for l in [flash, fire]:
		add_child(l); l.light_energy = 0.0; l.omni_range = 18.0; l.omni_attenuation = 1.4; l.light_specular = 0.3
	flash.light_color = Color(1, .70, .35); fire.light_color = Color(1, .54, .21); fire.omni_range = 20.0
	flash.shadow_enabled = true
	for i in 6:
		var l := OmniLight3D.new(); l.visible = false; l.omni_range = 11.0 if i < 4 else 18.0; l.light_color = Color(1, .70, .35) if i < 4 else Color(1, .54, .21); l.shadow_enabled = i > 3; l.shadow_bias = .06
		l.light_volumetric_fog_energy = 1.6; add_child(l); (guns if i < 4 else fires).append(l)
	skym.shader = load("res://sh/sky.gdshader")
	skym.set_shader_parameter("st", load("res://tx/sky_hdr.exr"))
	var sky := Sky.new(); sky.sky_material = skym; sky.process_mode = Sky.PROCESS_MODE_QUALITY; sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.background_mode = Environment.BG_SKY; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = 0.80; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.0; env.tonemap_white = 6.0
	env.ssao_enabled = true; env.ssao_radius = 1.2; env.ssao_intensity = 1.6; env.ssao_light_affect = 0.0
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_density = 0.0010; env.fog_light_color = Color(.40, .50, .62).linear_to_srgb(); env.fog_sun_scatter = 0.25; env.fog_sky_affect = 0.0
	env.glow_enabled = true; env.glow_intensity = 0.35; env.glow_bloom = 0.0; env.glow_hdr_threshold = 1.6; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	env.adjustment_enabled = true; env.adjustment_contrast = 1.12; env.adjustment_saturation = .92
	var at := CameraAttributesPractical.new()
	we.environment = env; we.camera_attributes = at
	add_child(we); add_child(water)

func quality(q: String) -> void:
	var v := {"Low": 0, "Medium": 1, "High": 2, "Ultra": 3}
	var n: int = v.get(q, 2)
	RenderingServer.directional_shadow_atlas_set_size([2048, 4096, 4096, 8192][n], false)
	RenderingServer.directional_soft_shadow_filter_set_quality([1, 2, 3, 4][n])
	RenderingServer.positional_soft_shadow_filter_set_quality([1, 2, 3, 3][n])
	sun.directional_shadow_max_distance = [60.0, 80.0, 100.0, 150.0][n]; sun.directional_shadow_blend_splits = n > 2
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_split_1 = .06; flash.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	for l in fires: l.omni_shadow_mode = OmniLight3D.SHADOW_CUBE
	if fast:                                                             # fewer passes over the scene; "As it was" in the settings puts them back
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sun.directional_shadow_split_1 = .22; sun.directional_shadow_max_distance = [45.0, 50.0, 60.0, 80.0][n]; sun.directional_shadow_blend_splits = true
		flash.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
		for l in fires: l.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID
	water.fast = fast
	get_viewport().mesh_lod_threshold = 2.5 if fast else 1.0
	RenderingServer.environment_set_ssr_half_size(n < 3)
	env.ssao_enabled = n > 0; water.want = n > 1
	RenderingServer.environment_set_ssao_quality([0, 1, 2, 3][n], n < 3, 0.5, 2, 50, 300)
	env.ssil_enabled = n > 1; env.ssil_radius = 4.0; env.ssil_intensity = 1.0
	RenderingServer.environment_set_ssil_quality([0, 0, 1, 2][n], true, 0.5, 4, 50, 300)
	env.ssr_enabled = n > 1; env.ssr_max_steps = 48 if n < 3 else 80
	env.volumetric_fog_enabled = n > 0; env.volumetric_fog_density = 0.0045; env.volumetric_fog_albedo = Color(.95, .93, .9); env.volumetric_fog_anisotropy = 0.72; env.volumetric_fog_length = 90.0; env.volumetric_fog_ambient_inject = 0.12; env.volumetric_fog_sky_affect = 0.35
	RenderingServer.environment_set_volumetric_fog_volume_size([48, 64, 96, 128][n], [48, 64, 64, 96][n])
	get_viewport().mesh_lod_threshold = [3.0, 2.0, 1.2, 0.8][n]
	fire.shadow_enabled = true; fire.shadow_bias = .06; fire.shadow_normal_bias = 1.5; fire.omni_shadow_mode = OmniLight3D.SHADOW_DUAL_PARABOLOID if n < 2 or fast else OmniLight3D.SHADOW_CUBE

## the size of the finished picture, which need not be the size of the window
func out() -> Vector2i: return Vector2i(get_viewport().get_texture().get_size()) if get_window().content_scale_mode == Window.CONTENT_SCALE_MODE_VIEWPORT else get_window().size
func upscaling(u: String) -> void:
	var vp := get_viewport()
	if dlss: dlss.set("dlss_mode", 0)
	vp.use_taa = false; vp.msaa_3d = Viewport.MSAA_DISABLED; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	var h := float(out().y) * float(out().x)
	var s: float = {"Off": 1.0, "Quality": .67, "Balanced": .59, "Performance": .5}.get(u, 0.67 if h > 1.9e6 else 0.77)
	if u == "Off":
		vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR; vp.scaling_3d_scale = 1.0; vp.use_taa = true
	else:
		vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2; vp.scaling_3d_scale = s; vp.fsr_sharpness = 0.4
	hud.apply_dlss(u)

# ---------------------------------------------------------------- link
func tell(o: Dictionary) -> void:
	if not peer: return
	var b := JSON.stringify(o).to_utf8_buffer()
	peer.put_u32(b.size()); peer.put_data(b)

## What the logic sends is taken in by a thread of its own as fast as it comes, so the picture never stands waiting for it
class Link extends RefCounted:
	var p: StreamPeerTCP; var mx := Mutex.new(); var box := []; var held := 0; var down := false; var th := Thread.new()
	func _init(s: StreamPeerTCP) -> void: p = s
	func go() -> void: th.start(_run)
	func _run() -> void:
		while true:
			var h: Array = p.get_data(8)
			if h[0] != OK or h[1].size() < 8: break
			var n: int = h[1].decode_u32(0); var b := PackedByteArray()
			if n:
				var d: Array = p.get_data(n)
				if d[0] != OK or d[1].size() < n: break
				b = d[1]
			mx.lock(); box.append([h[1].decode_u32(4), b, Time.get_ticks_usec()]); held += n; var big := held; mx.unlock()
			while big > 200000000 and not down: OS.delay_msec(2); mx.lock(); big = held; mx.unlock()
		mx.lock(); down = true; mx.unlock()
	func next():
		mx.lock(); var m = box.pop_front(); if m: held -= m[1].size()
		mx.unlock(); return m
	func lost() -> bool: mx.lock(); var d := down and box.is_empty(); mx.unlock(); return d
	func stop() -> void:
		down = true; p.disconnect_from_host()
var link: Link

func _read(q: Array) -> int:
	var k: int = q[0]; var b: PackedByteArray = q[1]
	match k:
		1: _tex(b)
		2: _mat(JSON.parse_string(b.get_string_from_utf8()))
		3: _geo(b)
		4: _obj(JSON.parse_string(b.get_string_from_utf8()))
		5: _frame(b)
		6: hud.state(JSON.parse_string(b.get_string_from_utf8()))
		7: hud.progress(b.get_string_from_utf8())
		8: _opts(JSON.parse_string(b.get_string_from_utf8()))
		9: ready_ = true; tell({"hello": 1}); hud.loaded()
		12: snd.queue(JSON.parse_string(b.get_string_from_utf8()))
		13: snd.sample(b)
		11: _walls(JSON.parse_string(b.get_string_from_utf8()))
		10: if eval_cb: eval_cb.call(JSON.parse_string(b.get_string_from_utf8()).r)
	return k

## walls hide what is behind them: each solid piece is one upright sheet, so a window or a hole blown in the wall lets the view through
var occ := {}
func _walls(o: Dictionary) -> void:
	for k in o:
		var l: Array = o[k]
		if not occ.has(k):
			var r := RenderingServer.occluder_create(); var i := RenderingServer.instance_create2(r, scen); occ[k] = [r, i]
		var v := PackedVector3Array(); var x := PackedInt32Array()
		for q in range(0, l.size(), 6):
			var c := Vector3(l[q], l[q + 1], l[q + 2]); var u := Vector3(l[q + 3], 0, l[q + 4]); var h := Vector3(0, l[q + 5], 0); var n := v.size()
			v.append_array([c - u - h, c + u - h, c + u + h, c - u + h]); x.append_array([n, n + 1, n + 2, n, n + 2, n + 3])
		RenderingServer.occluder_set_mesh(occ[k][0], v, x)

func _opts(o: Dictionary) -> void:
	o.dev.out = snd.outputs(); snd.use(str(o.S.get("out", "Windows default")))
	var a = st.S.get("quality"); var b = st.S.get("ups")
	st = o; hud.options()
	if a != o.S.quality: quality(o.S.quality)
	if b != o.S.ups or a != o.S.quality: upscaling(o.S.ups)

func _process(dt: float) -> void:
	if not peer:
		if srv.is_connection_available():
			peer = srv.take_connection(); peer.set_no_delay(true); link = Link.new(peer); link.go()
		elif pid > 0 and not OS.is_process_running(pid) and frames > 30: hud.fatal("The game's logic stopped while starting."); pid = -1
		frames += 1
		return
	if link.lost():
		hud.fatal("The game's logic stopped."); _cut(); set_process(false); return
	if not ready_:
		var t := Time.get_ticks_msec()
		while not ready_ and Time.get_ticks_msec() - t < 30:
			var m = link.next()
			if m == null: break
			_read(m)
		return
	# The logic works out the next moment while this one is being drawn. Nobody waits: if it is late, the picture goes on with your head turning as you turn it
	var wait: bool = flow == "Wait"
	owed += dt; var p = _pad(); if p: padv = p
	for e in ev: if e[0] == "mm": mlook += Vector2(e[1], e[2])
	queued.append_array(ev); ev = []
	if p: stick += Vector2(p[0][2], p[0][3]) * dt
	else: padv = null
	var fresh := false
	if not wait: fresh = _take()
	if not out_ or wait:
		var s := out()
		tell({"f": {"dt": clampf(owed, .001, .1), "w": s.x, "h": s.y, "ev": queued, "pad": padv}}); queued = []; out_ = true; sent = Time.get_ticks_usec(); gone = [mlook, stick, owed]; owed = 0.0
	if wait:
		while out_:
			if not _take(): OS.delay_usec(60)
			if link.lost(): return
		mlook = Vector2.ZERO; stick = Vector2.ZERO; fresh = true
	t_apply = lerpf(t_apply, apply_ms if fresh else 0.0, .05)
	_ahead(dt, fresh); water.follow(cam, out())
	frames += 1

var fast := true
var flow := "Smooth"                                                    # "Wait" is how it was before: the picture stands still until the logic has answered
var owed := 0.0; var padv = null; var queued := []; var out_ := false; var sent := 0
var mlook := Vector2.ZERO; var stick := Vector2.ZERO; var gone := [Vector2.ZERO, Vector2.ZERO, 0.0]
var t_think := 0.0; var t_link := 0.0; var t_apply := 0.0; var apply_ms := 0.0; var late_n := 0; var late := 0.0
var gain := [0.0, 1.0, 0.0]                                              # how far a movement of the mouse turns him, which way up, and the same for the stick
var eye0 := Transform3D(); var eyev := Vector3.ZERO; var age := 0.0; var still := false
var vms := {}

## everything that has come since last time; true when a new moment was among it
func _take() -> bool:
	var got := false
	while true:
		var m = link.next()
		if m == null: break
		var t0 := Time.get_ticks_usec(); var was := eye0.origin
		if _read(m) == 5:
			got = true; out_ = false; apply_ms = (Time.get_ticks_usec() - t0) / 1000.0
			var all := (int(m[2]) - sent) / 1000.0; t_logic = lerpf(t_logic, all, .05); t_think = lerpf(t_think, think, .05); t_link = lerpf(t_link, maxf(0.0, all - think), .05)
			mlook -= gone[0]; stick -= gone[1]
			var v: Vector3 = (eye0.origin - was) / maxf(gone[2], .004); eyev = v if v.length() < 9.0 else Vector3.ZERO
			var lat := (t0 - sent) / 1e6; age = clampf(lat - lag, -.05, .1); lag = lerpf(lag, lat, .05) if absf(lat - lag) < .2 else lat; still = false   # an answer that took longer than most shows an older moment: make up the difference
			if flow == "Wait": break
	return got
var think := 0.0

## between answers: his head follows the mouse at once, he keeps walking, and what he holds goes with him
func _ahead(dt: float, fresh: bool) -> void:
	if not fresh: age += dt; late_n += 1; _hold()
	late = lerpf(late, 0.0 if fresh else 100.0, .02)
	if gain[0] == 0.0: mlook = Vector2.ZERO if not out_ else mlook; stick = Vector2.ZERO if not out_ else stick; cam.global_transform = eye0; _carry(Transform3D()); return
	var y: float = -mlook.x * gain[0] - stick.x * gain[2]; var x: float = -mlook.y * gain[0] * gain[1] - stick.y * gain[2]
	var now_ := eye0.basis.get_euler().x; x = clampf(x, -1.45 - now_, 1.45 - now_) if absf(now_) < 1.45 else 0.0
	var t := Transform3D(Basis(Vector3.UP, clampf(y, -1.2, 1.2)) * eye0.basis * Basis(Vector3.RIGHT, x), eye0.origin + eyev * Vector3(1, 0, 1) * minf(age, .12))
	cam.global_transform = t; _carry(t * eye0.affine_inverse())
var lag := 0.0
var carried := Transform3D()
func _carry(d: Transform3D) -> void:
	if d.is_equal_approx(carried) and d == Transform3D(): return
	carried = d
	for id in vms:
		var e = vms[id]
		if e.vis and e.inst.is_valid(): RenderingServer.instance_set_transform(e.inst, d * e.xf)
## nobody has moved since the last picture, and the upscaler must be told so, or it would smear them
func _hold() -> void:
	if still or sk_tex.is_empty(): return
	still = true; var b := sk_img[sk_par].get_data(); sk_img[1 - sk_par].set_data(sk_w, sk_img[sk_par].get_height(), false, Image.FORMAT_RGBAF, b); sk_tex[1 - sk_par].update(sk_img[1 - sk_par])
var sk_par := 0
func _cut() -> void:
	if link: link.stop(); var l := link; link = null; if l.th.is_started(): l.th.wait_to_finish()
	peer = null

var pad = load("res://pad.gd").new()
var pad_t := 0.0
func _pad():
	if hud.menu.open():
		if not pad.fresh: pad.drop(); pad.fresh = true
		return null
	return pad.step(get_process_delta_time())

const KEYS := {KEY_ESCAPE: "Escape", KEY_SPACE: "Space", KEY_SHIFT: "ShiftLeft", KEY_CTRL: "ControlLeft", KEY_ALT: "AltLeft", KEY_TAB: "Tab", KEY_ENTER: "Enter", KEY_UP: "ArrowUp", KEY_DOWN: "ArrowDown", KEY_LEFT: "ArrowLeft", KEY_RIGHT: "ArrowRight"}

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11: hud.menu.cfg.mode = "Window" if hud.menu.cfg.mode != "Window" else "Fullscreen"; hud.menu.keep(); hud.menu.display(); return
	pad.seen(e)
	if hud.menu.open(): return
	if e is InputEventMouseMotion:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			if ev.size() and ev[-1][0] == "mm": ev[-1][1] += e.screen_relative.x; ev[-1][2] += e.screen_relative.y
			else: ev.append(["mm", e.screen_relative.x, e.screen_relative.y])
	elif e is InputEventMouseButton:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and e.pressed: return
		if e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			if e.pressed: ev.append(["wh"])
		else:
			var b: int = {MOUSE_BUTTON_LEFT: 0, MOUSE_BUTTON_MIDDLE: 1, MOUSE_BUTTON_RIGHT: 2}.get(e.button_index, 3)
			ev.append(["md" if e.pressed else "mu", b])
	elif e is InputEventKey and not e.echo:
		if e.physical_keycode == KEY_F3 and e.pressed: hud.stats = not hud.stats
		var k: int = e.physical_keycode
		var c := ""
		if k >= KEY_A and k <= KEY_Z: c = "Key" + char(k)
		elif k >= KEY_0 and k <= KEY_9: c = "Digit" + char(k)
		else: c = KEYS.get(k, "")
		if c == "ShiftLeft" and e.location == KEY_LOCATION_RIGHT: c = "ShiftRight"
		c = hud.menu.action(k, c)
		if c != "": ev.append(["kd" if e.pressed else "ku", c])

# ---------------------------------------------------------------- things to draw
func _split(b: PackedByteArray) -> Array:
	var i := b.find(10)
	return [JSON.parse_string(b.slice(0, i).get_string_from_utf8()), i + 1]

func _tex(b: PackedByteArray) -> void:
	var q := _split(b)
	var h: Dictionary = q[0]
	var d := b.slice(q[1])
	if h.fmt == "vol":
		var im: Array[Image] = []
		var w := int(h.w); var hh := int(h.h); var n := w * hh * 4
		for z in int(h.d): im.append(Image.create_from_data(w, hh, false, Image.FORMAT_RGBA8, d.slice(z * n, z * n + n)))
		var t3 := ImageTexture3D.new(); t3.create(Image.FORMAT_RGBA8, w, hh, int(h.d), false, im)
		tx["vis"] = t3
		RenderingServer.global_shader_parameter_set("g_vis", t3); RenderingServer.global_shader_parameter_set("g_vo", Vector4(h.o[0], h.o[1], h.o[2], h.o[3])); RenderingServer.global_shader_parameter_set("g_vk", Vector2(h.k, h.ny))
		return
	var i := Image.create_from_data(int(h.w), int(h.h), false, Image.FORMAT_RF if h.fmt == "rf" else Image.FORMAT_RGBA8, d)
	if h.get("mip"): i.generate_mipmaps()
	var t := ImageTexture.create_from_image(i)
	tx[h.id] = t
	if h.id == "height": RenderingServer.global_shader_parameter_set("g_h", t)
	if h.id == "height" and h.has("o"): RenderingServer.global_shader_parameter_set("g_hr", Vector4(h.o[0], h.o[1], h.o[2], h.o[3]))
	if h.id == "noise": RenderingServer.global_shader_parameter_set("g_nt", t)
	if h.id == "cloth": tx["cloth"] = t

func T_(n):
	if n == null: return null
	if tx.has(n): return tx[n]
	for e in [".png", ".jpg"]:
		var p: String = "res://tx/" + n + e
		if ResourceLoader.exists(p): tx[n] = load(p); return tx[n]
	push_warning("no texture " + n)
	return null

func _sh(n: String) -> Shader: return load("res://sh/" + n + ".gdshader")

func _mat(o: Dictionary) -> void:
	var m := ShaderMaterial.new()
	var P := func(k, v): m.set_shader_parameter(k, v)
	var col := Vector3(o.color[0], o.color[1], o.color[2])
	match o.sh:
		"box":
			m.shader = _sh("box"); P.call("cT", T_(o.map)); P.call("nT", T_(o.nor)); P.call("brick", T_("brick_c")); P.call("k", o.k); P.call("rel", o.rel); P.call("kind", int(o.kind)); P.call("rough", o.rough); P.call("metal", o.metal)
		"rigid":
			m.shader = _sh("rigid"); P.call("clT", tx.get("cloth")); P.call("WS", o.o.get("ws", 9)); P.call("fr", int(o.frag))
			if o.o.has("skin"): for q in [["gC", "_c"], ["gN", "_n"], ["gO", "_o"]]: P.call(q[0], T_("gun_" + str(o.o.skin) + q[1]))
			if o.o.has("scan"):
				var s: Dictionary = o.o.scan
				P.call("scan", 1); P.call("sC", T_(s.t + "_c")); P.call("sN", T_(s.t + "_n")); P.call("sk", s.k); P.call("sm", Vector3(s.m[0], s.m[1], s.m[2])); P.call("sa", s.a); P.call("sd", s.d); P.call("loc", s.has("local")); P.call("only", int(s.get("only", -1)))
		"skin":
			m.shader = _sh("skin"); P.call("clT", tx.get("cloth")); P.call("de", o.de == 1)
			if o.get("det"): P.call("det", load("res://tx/det_%s.png" % o.det)); P.call("hasD", true)
		"land":
			m.shader = _sh("land"); P.call("sog", 1.0 if hud.menu.cfg.battle == "Boards" else 0.0); P.call("su", T_(o.su.t)); P.call("sr", Vector4(o.su.r[0], o.su.r[1], o.su.r[2], o.su.r[3]))
			for z in [["aC", "road_c"], ["aN", "road_n"], ["tC", "setts_c"], ["tN", "setts_n"], ["mC", "earth_c"], ["mN", "earth_n"], ["gC", "grass_c"], ["gN", "grass_n"]]: P.call(z[0], T_(z[1]))
		"glass": m.shader = _sh("glass")
		"foli", "wind", "tuft":
			m.shader = _sh("foli"); P.call("cT", T_(o.map)); P.call("hn", o.nor != null); P.call("nT", T_(o.nor)); P.call("cutm", o.cutm == 1); P.call("tuft", o.sh == "tuft" ); P.call("col", col); P.call("wk", o.wk); P.call("gr", int(o.gr)); P.call("rough", o.rough); P.call("fall", (1.0 if o.sh == "foli" else .28) if hud.menu.cfg.battle == "Le Quesnoy" else 0.0)
		"std" when o.get("wt", 0) == 1:
			m.shader = _sh("water")
		_:
			m.shader = _sh("decal" if o.po == 1 else "std"); P.call("cT", T_(o.map)); P.call("hn", o.nor != null); P.call("nT", T_(o.nor)); P.call("hr", o.rm != null); P.call("rT", T_(o.rm)); P.call("col", col); P.call("emi", Vector3(o.em[0], o.em[1], o.em[2])); P.call("rough", o.rough); P.call("metal", o.metal); P.call("cut", o.cut); P.call("ns", o.ns)
	mats[int(o.id)] = [m, o.sh]

func _geo(b: PackedByteArray) -> void:
	var q := _split(b)
	var h: Dictionary = q[0]
	var p: int = q[1]
	var a := []; a.resize(Mesh.ARRAY_MAX)
	var fl := 0
	for x in h.a:
		var d := b.slice(p, p + int(x[1])); p += int(x[1])
		match x[0]:
			"v": a[Mesh.ARRAY_VERTEX] = d.to_vector3_array()
			"n": a[Mesh.ARRAY_NORMAL] = d.to_vector3_array()
			"c": a[Mesh.ARRAY_COLOR] = d.to_color_array()
			"u": a[Mesh.ARRAY_TEX_UV] = d.to_vector2_array()
			"u2": a[Mesh.ARRAY_TEX_UV2] = d.to_vector2_array()
			"i": a[Mesh.ARRAY_INDEX] = d.to_int32_array()
			"c0": a[Mesh.ARRAY_CUSTOM0] = d; fl |= Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
			"c1": a[Mesh.ARRAY_CUSTOM1] = d; fl |= Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT
			"c2": a[Mesh.ARRAY_CUSTOM2] = d; fl |= Mesh.ARRAY_CUSTOM_RGBA8_SNORM << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT
			"c3": a[Mesh.ARRAY_CUSTOM3] = d; fl |= Mesh.ARRAY_CUSTOM_RGBA8_SNORM << Mesh.ARRAY_FORMAT_CUSTOM3_SHIFT
	var m: ArrayMesh
	var tri: int = a[Mesh.ARRAY_INDEX].size() / 3
	if a[Mesh.ARRAY_VERTEX].size() == 0 or tri == 0: m = ArrayMesh.new()
	elif tri > 500 and (a[Mesh.ARRAY_TEX_UV] == null or a[Mesh.ARRAY_TEX_UV2] != null and a[Mesh.ARRAY_TEX_UV2][0].x > 9.5) and a[Mesh.ARRAY_CUSTOM0] == null:
		## simpler shapes for further off, picked by Godot as each thing shrinks on the screen
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", fl); im.generate_lods(25.0, 60.0, [])
		m = im.get_mesh()
	else:
		m = ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fl)
	geo[int(h.id)] = m
	if h.get("morph"): geo_dq[int(h.id)] = h.dq

func _obj(o: Dictionary) -> void:
	var id := int(o.id); var mesh: ArrayMesh = geo[int(o.g)]; var mt = mats[int(o.m)]
	var e := {"k": int(o.k), "mesh": mesh, "mat": mt[0], "sh": int(o.sh), "vis": true, "cap": int(o.cap), "base": int(o.base), "cell": maxf(float(o.cell), 7.0), "near": float(o.near), "far": float(o.far), "inst": RID(), "mm": RID(), "ch": [], "of": PackedInt32Array(), "lo": PackedInt32Array(), "xf": Transform3D(), "vm": o.vm == 1}
	obj[id] = e
	if e.vm and e.k == 0: vms[id] = e
	match e.k:
		0:
			e.inst = _inst(mesh.get_rid(), e)
			if e.mat.shader.resource_path.ends_with("water.gdshader"): water.add(e.mat, mesh.get_aabb(), mesh.get_aabb().end.y); RenderingServer.instance_set_layer_mask(e.inst, 2); RenderingServer.global_shader_parameter_set("g_wy", mesh.get_aabb().end.y)
		2, 3:
			var mm := RenderingServer.multimesh_create()
			RenderingServer.multimesh_allocate_data(mm, maxi(1, e.cap), RenderingServer.MULTIMESH_TRANSFORM_3D, e.k == 2, e.k == 3)
			RenderingServer.multimesh_set_mesh(mm, mesh.get_rid()); RenderingServer.multimesh_set_custom_aabb(mm, room)
			e.mm = mm
			if e.k == 3:
				var m: ShaderMaterial = e.mat.duplicate(); e.mat = m
				m.set_shader_parameter("morph", geo_dq.has(int(o.g))); m.set_shader_parameter("dq", geo_dq.get(int(o.g), 0.0))
				if sk_tex.size(): m.set_shader_parameter("skA", sk_tex[0]); m.set_shader_parameter("skB", sk_tex[1])
			e.inst = _inst(mm, e)
			if e.sh and not e.vm: _tiers(e)

## Men and their kit are full of small detail nobody can see from across the street. Each set is shared out by distance:
## full detail close by, a quarter of it further off, less again far away; shadows are cast from the lighter shapes.
var light := {}                                                          # mesh -> [quarter, far]
var tiered := []
func _lighter(mesh: ArrayMesh) -> Array:
	if light.has(mesh): return light[mesh]
	var out := []; light[mesh] = out
	var a := mesh.surface_get_arrays(0); var tri: int = a[Mesh.ARRAY_INDEX].size() / 3
	if tri < 1400: return out
	var fl := mesh.surface_get_format(0) & ~((1 << Mesh.ARRAY_FORMAT_CUSTOM_BASE) - 1) & 0xffffff
	var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", fl); im.generate_lods(25.0, 60.0, [])
	for want in [.27, .09]:
		var best := -1; var bd := 1e9
		for l in im.get_surface_lod_count(0):
			var d := absf(log(im.get_surface_lod_indices(0, l).size() / 3.0 / tri / want))
			if d < bd: bd = d; best = l
		if best < 0: out.clear(); return out
		var b := a.duplicate(); b[Mesh.ARRAY_INDEX] = im.get_surface_lod_indices(0, best)
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, fl); out.append(m)
	return out

func _tiers(e: Dictionary) -> void:
	var L := _lighter(e.mesh); if L.is_empty(): return
	e.t = []; e.b = PackedFloat32Array(); e.c = 0; e.last = []; e.same = 0
	for j in 3:                                                          # quarter, far, shadows of the near ones
		var mm := RenderingServer.multimesh_create()
		RenderingServer.multimesh_allocate_data(mm, maxi(1, e.cap), RenderingServer.MULTIMESH_TRANSFORM_3D, e.k == 2, e.k == 3)
		RenderingServer.multimesh_set_mesh(mm, L[[0, 1, 1 if fast else 0][j]].get_rid()); RenderingServer.multimesh_set_custom_aabb(mm, room)
		RenderingServer.multimesh_set_visible_instances(mm, 0)
		var i := _inst(mm, e); RenderingServer.instance_geometry_set_cast_shadows_setting(i, [RenderingServer.SHADOW_CASTING_SETTING_OFF, RenderingServer.SHADOW_CASTING_SETTING_ON, RenderingServer.SHADOW_CASTING_SETTING_SHADOWS_ONLY][j])
		e.t.append([mm, i])
	RenderingServer.instance_geometry_set_cast_shadows_setting(e.inst, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	RenderingServer.multimesh_set_visible_instances(e.mm, 0); tiered.append(e)

func _share() -> void:
	var eye := cam.global_position; var zoom := 50.0 / maxf(cam.fov, 5.0); var n1 := (4.5 if fast else 7.0) * zoom; var n2 := (17.0 if fast else 28.0) * zoom
	for e in tiered:
		if not e.vis or e.b.is_empty(): continue
		var G := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
		for i in e.c:
			var q: int = i * 16; var at := Vector3(e.b[q + 3], e.b[q + 7], e.b[q + 11])
			if e.k == 3:                                                 # his place is in the pose, not here
				var y: int = int(e.b[q + 12] + .5) * sk_w * 4
				if y + 11 < sk_now.size(): at = Vector3(sk_now[y + 1] + sk_now[y + 3], sk_now[y + 5] + sk_now[y + 7], sk_now[y + 9] + sk_now[y + 11])
			var d := at.distance_to(eye); var w := 0 if d < n1 else 1 if d < n2 else 2; var one: PackedFloat32Array = e.b.slice(q, q + 16)
			G[w].append_array(one); if w < 2: G[3].append_array(one)
		if G == e.last: e.same += 1
		else: e.same = 0; e.last = G
		if e.same > 2: continue
		for j in 4:
			var mm: RID = e.mm if j == 0 else e.t[j - 1][0]; var f: PackedFloat32Array = G[j].duplicate(); var n := f.size() / 16
			if n: f.resize(maxi(1, e.cap) * 16); RenderingServer.multimesh_set_buffer(mm, f)
			RenderingServer.multimesh_set_visible_instances(mm, n)

func _inst(base: RID, e: Dictionary) -> RID:
	var i := RenderingServer.instance_create2(base, scen)
	RenderingServer.instance_geometry_set_material_override(i, e.mat.get_rid())
	RenderingServer.instance_geometry_set_cast_shadows_setting(i, RenderingServer.SHADOW_CASTING_SETTING_ON if e.sh else RenderingServer.SHADOW_CASTING_SETTING_OFF)
	if e.vm: RenderingServer.instance_set_layer_mask(i, 2)
	if e.far > 0 or e.near > 0: _range(i, e)
	return i

func _range(i: RID, e: Dictionary) -> void:
	RenderingServer.instance_geometry_set_visibility_range(i, e.near, e.far, 1.0 if e.near > 0 else 0.0, 1.0 if e.far > 1 else 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)

func _free(id: int) -> void:
	var e = obj.get(id)
	if e == null: return
	if e.inst.is_valid(): RenderingServer.free_rid(e.inst)
	for c in e.get("t", []): RenderingServer.free_rid(c[1]); RenderingServer.free_rid(c[0])
	tiered.erase(e)
	if e.mm.is_valid(): RenderingServer.free_rid(e.mm)
	for c in e.ch:
		again.erase(c.mm); RenderingServer.free_rid(c.inst); RenderingServer.free_rid(c.mm)
		if c.has("i2") and not c.has("solo"): RenderingServer.free_rid(c.i2)
		if c.has("i3"): RenderingServer.free_rid(c.i3)
		if c.has("m2"): RenderingServer.free_rid(c.m2)
	obj.erase(id); vms.erase(id)

## Grass and leaves for further off: a third of the blades, each that much broader, so that it covers as much as before. Plants are loose leaves, which the usual way of simplifying cannot touch
var thin := {}
func _thin(mesh: ArrayMesh) -> ArrayMesh:
	if thin.has(mesh): return thin[mesh]
	thin[mesh] = null; if mesh.get_surface_count() == 0: return null
	var a := mesh.surface_get_arrays(0); var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var I: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	if I.size() < 900: return null
	var P := PackedInt32Array(); P.resize(V.size())
	for i in V.size(): P[i] = i
	for t in range(0, I.size(), 3):                                      # which corners hang together
		var x := I[t]; var y := I[t + 1]; var z := I[t + 2]
		while P[x] != x: P[x] = P[P[x]]; x = P[x]
		while P[y] != y: P[y] = P[P[y]]; y = P[y]
		while P[z] != z: P[z] = P[P[z]]; z = P[z]
		var m := mini(x, mini(y, z)); P[x] = m; P[y] = m; P[z] = m
	var C := {}; var N := {}
	for i in V.size():
		var x := i
		while P[x] != x: x = P[x]
		P[i] = x; C[x] = C.get(x, Vector3.ZERO) + V[i]; N[x] = N.get(x, 0) + 1
	if C.size() < 24: return null
	var keep_ := {}; var k := 0
	for x in C:
		if k % 3 == 0: keep_[x] = C[x] / N[x]
		k += 1
	for i in V.size():
		var c = keep_.get(P[i]); if c != null: V[i] = Vector3(c.x + (V[i].x - c.x) * 1.7, c.y + (V[i].y - c.y) * 1.12, c.z + (V[i].z - c.z) * 1.7)
	var J := PackedInt32Array()
	for t in range(0, I.size(), 3): if keep_.has(P[I[t]]): J.append(I[t]); J.append(I[t + 1]); J.append(I[t + 2])
	a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_INDEX] = J
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, mesh.surface_get_format(0) & ~((1 << Mesh.ARRAY_FORMAT_CUSTOM_BASE) - 1) & 0xffffff); thin[mesh] = m
	return m
## the second copy of a square: the same plants, thinned, from a few paces off and for all shadows
func _far_off(e: Dictionary, c: Dictionary) -> void:
	var L := _thin(e.mesh); if L == null: return
	var n: int = c.b.size() / 16; if n == 0: return
	var mm := RenderingServer.multimesh_create(); RenderingServer.multimesh_allocate_data(mm, n, RenderingServer.MULTIMESH_TRANSFORM_3D, true, false); RenderingServer.multimesh_set_mesh(mm, L.get_rid())
	if c.get("tail"): RenderingServer.multimesh_set_custom_aabb(mm, AABB(Vector3(-200, -20, -200), Vector3(400, 60, 400)))
	var lim: float = e.far if e.far > 1 else 1e4; var cut := clampf(lim * .4, 9.0, 16.0)
	if e.near < cut:
		c.m2 = mm; c.i2 = RenderingServer.instance_create2(mm, scen); RenderingServer.instance_geometry_set_material_override(c.i2, e.mat.get_rid())
		RenderingServer.instance_geometry_set_visibility_range(c.i2, cut, e.far, 1.0, 1.0 if e.far > 1 else 0.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
		RenderingServer.instance_geometry_set_visibility_range(c.inst, e.near, cut, 1.0 if e.near > 0 else 0.0, 1.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
		RenderingServer.instance_geometry_set_cast_shadows_setting(c.i2, RenderingServer.SHADOW_CASTING_SETTING_ON if e.sh else RenderingServer.SHADOW_CASTING_SETTING_OFF)
		if e.sh:                                                          # near ones are drawn whole, but their shadow comes from the thin one
			RenderingServer.instance_geometry_set_cast_shadows_setting(c.inst, RenderingServer.SHADOW_CASTING_SETTING_OFF)
			c.i3 = RenderingServer.instance_create2(mm, scen); RenderingServer.instance_geometry_set_material_override(c.i3, e.mat.get_rid()); RenderingServer.instance_geometry_set_cast_shadows_setting(c.i3, RenderingServer.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
			RenderingServer.instance_geometry_set_visibility_range(c.i3, e.near, cut, 1.0 if e.near > 0 else 0.0, 1.0, RenderingServer.VISIBILITY_RANGE_FADE_DISABLED)
	else:                                                                # a set meant only for far off is thinned altogether
		c.m2 = mm; c.i2 = c.inst; RenderingServer.instance_set_base(c.inst, mm); c.solo = true
	if not e.vis: for z in ["i2", "i3"]: if c.has(z): RenderingServer.instance_set_visible(c[z], false)
func _foliage(e: Dictionary) -> bool: return fast and e.mat is ShaderMaterial and e.mat.shader.resource_path.ends_with("foli.gdshader")

## a large set of copies is cut into squares, each found or skipped as a whole
func _full(e: Dictionary, n: int, f: PackedFloat32Array) -> void:
	var base := mini(e.base, n)
	if e.ch.is_empty():
		var K := {}; var c: float = e.cell
		e.of.resize(e.cap); e.lo.resize(e.cap)
		for i in base:
			var k := Vector2i(int(floor(f[i * 16 + 3] / c)), int(floor(f[i * 16 + 11] / c)))
			if not K.has(k): K[k] = PackedInt32Array()
			K[k].append(i)
		var L := []
		for k in K: L.append(K[k])
		var extra: int = e.cap - base
		for l in L:
			var mm := RenderingServer.multimesh_create()
			RenderingServer.multimesh_allocate_data(mm, l.size(), RenderingServer.MULTIMESH_TRANSFORM_3D, true, false); RenderingServer.multimesh_set_mesh(mm, e.mesh.get_rid())
			var ci: int = e.ch.size()
			for j in l.size(): e.of[l[j]] = ci; e.lo[l[j]] = j
			e.ch.append({"mm": mm, "l": l, "inst": RID()})
		if extra > 0:
			var mm := RenderingServer.multimesh_create()
			RenderingServer.multimesh_allocate_data(mm, extra, RenderingServer.MULTIMESH_TRANSFORM_3D, true, false); RenderingServer.multimesh_set_mesh(mm, e.mesh.get_rid()); RenderingServer.multimesh_set_custom_aabb(mm, AABB(Vector3(-200, -20, -200), Vector3(400, 60, 400)))
			var ci: int = e.ch.size()
			for j in extra: e.of[base + j] = ci; e.lo[base + j] = j
			RenderingServer.multimesh_set_visible_instances(mm, 0)
			e.ch.append({"mm": mm, "l": PackedInt32Array(), "inst": RID(), "tail": true})
	var leafy := _foliage(e)
	for c in e.ch:
		var b := PackedFloat32Array()
		if c.get("tail"):
			b = f.slice(base * 16, n * 16); b.resize((e.cap - base) * 16)
			RenderingServer.multimesh_set_visible_instances(c.mm, maxi(0, n - base)); if c.has("m2"): RenderingServer.multimesh_set_visible_instances(c.m2, maxi(0, n - base))
		else:
			for i in c.l: b.append_array(f.slice(i * 16, i * 16 + 16))
		c.b = b; _touch(c)
		if not c.inst.is_valid():
			c.inst = _inst(c.mm, e)
			if leafy: _far_off(e, c)

## Godot keeps two copies of every set, to know how things moved between frames; a single change can be left in only one of them, so it is repeated
var again := {}
func _touch(c: Dictionary) -> void: again[c.mm] = [c, 3]

func _resend() -> void:
	for k in again.keys():
		var a = again[k]
		if a[0].mm.is_valid():
			RenderingServer.multimesh_set_buffer(a[0].mm, a[0].b)
			if a[0].has("m2"): RenderingServer.multimesh_set_buffer(a[0].m2, a[0].b)
		a[1] -= 1
		if a[1] <= 0: again.erase(k)

func _some(e: Dictionary, n: int, ids: PackedInt32Array, f: PackedFloat32Array) -> void:
	for q in ids.size():
		var c = e.ch[e.of[ids[q]]]; var o: int = e.lo[ids[q]] * 16; var b: PackedFloat32Array = c.b
		for z in 16: b[o + z] = f[q * 16 + z]
		c.b = b; _touch(c)
	if e.ch.size() and e.ch[-1].get("tail"):
		for z in ["mm", "m2"]: if e.ch[-1].has(z): RenderingServer.multimesh_set_visible_instances(e.ch[-1][z], maxi(0, n - e.base))

func _xf(f: PackedFloat32Array, o: int) -> Transform3D:
	return Transform3D(Vector3(f[o], f[o + 4], f[o + 8]), Vector3(f[o + 1], f[o + 5], f[o + 9]), Vector3(f[o + 2], f[o + 6], f[o + 10]), Vector3(f[o + 3], f[o + 7], f[o + 11]))

const HEAD := 47
func _frame(b: PackedByteArray) -> void:
	var f := b.slice(0, HEAD * 4).to_float32_array()
	eye0 = _xf(f, 0); cam.global_transform = eye0; think = f[43]; gain = [f[44], f[45], f[46]]; if rain: rain.global_position = cam.global_position + Vector3(.6, 5.5, -.3)
	cam.fov = hud.menu.fov(clampf(f[12], 1, 120))
	var S := Vector3(f[14], f[15], f[16])
	if S != skym.get_shader_parameter("sun"):
		skym.set_shader_parameter("sun", S); RenderingServer.global_shader_parameter_set("g_sun", S)
		sun.global_transform = Transform3D(Basis.looking_at(-S, Vector3.UP), Vector3.ZERO)
		sun.light_color = Color(f[17], f[18], f[19]).linear_to_srgb(); sun.light_energy = f[20] / PI
		RenderingServer.global_shader_parameter_set("g_bnc", Vector3(f[21], f[22], f[23]))
	flash.position = Vector3(f[24], f[25], f[26]); flash.light_energy = f[27] / PI; flash.visible = f[27] > 0.0
	fire.position = Vector3(f[28], f[29], f[30]); fire.light_energy = f[31] / PI if nl == 0.0 else nl
	if not hud.o.get("nt") == null: _lamps()
	_more(hud.o.get("ls"))
	RenderingServer.global_shader_parameter_set("g_fl", Vector4(f[24], f[25], f[26], f[27]))
	hud.post(f[32], f[33], f[34], f[35], f[36], f[37], f[38])
	if rain: dusk = move_toward(dusk, [.36, .46, .58, .66, .66][clampi(int(hud.o.get("ph", 0)), 0, 4)], .0004)
	env.tonemap_exposure = f[42] * dusk * expo_k * hud.menu.cfg.bright
	var p := HEAD * 4
	var sw := b.decode_u32(p); var sh := b.decode_u32(p + 4); p += 8
	var n := sw * sh * 16
	var bones := b.slice(p, p + n); p += n
	var par := b.decode_u32(p); p += 4
	if sk_tex.is_empty():
		for i in 2:
			sk_img.append(Image.create_from_data(sw, sh, false, Image.FORMAT_RGBAF, bones)); sk_tex.append(ImageTexture.create_from_image(sk_img[i]))
		for id in obj:
			if obj[id].k == 3: obj[id].mat.set_shader_parameter("skA", sk_tex[0]); obj[id].mat.set_shader_parameter("skB", sk_tex[1])
	sk_now = bones.to_float32_array(); sk_w = sw
	sk_par = par; sk_img[par].set_data(sw, sh, false, Image.FORMAT_RGBAF, bones); sk_tex[par].update(sk_img[par])
	var ops := b.decode_u32(p); p += 4
	for q in ops:
		var k := b.decode_u32(p)
		if k == 7:
			var cnt := b.decode_u32(p + 4); p += 8
			if not smoke_mm.is_valid():
				smoke_mm = RenderingServer.multimesh_create(); RenderingServer.multimesh_allocate_data(smoke_mm, 900, RenderingServer.MULTIMESH_TRANSFORM_3D, true, true)
				var qm := QuadMesh.new(); geo["smoke"] = qm; RenderingServer.multimesh_set_mesh(smoke_mm, qm.get_rid()); RenderingServer.multimesh_set_custom_aabb(smoke_mm, room)
				var m := ShaderMaterial.new(); m.shader = _sh("smoke"); mats["smoke"] = m; m.render_priority = 10
				smoke_inst = RenderingServer.instance_create2(smoke_mm, scen); RenderingServer.instance_geometry_set_material_override(smoke_inst, m.get_rid()); RenderingServer.instance_geometry_set_cast_shadows_setting(smoke_inst, RenderingServer.SHADOW_CASTING_SETTING_OFF)
			if cnt:
				var sb := b.slice(p, p + cnt * 80).to_float32_array(); sb.resize(900 * 20); RenderingServer.multimesh_set_buffer(smoke_mm, sb)
			RenderingServer.multimesh_set_visible_instances(smoke_mm, cnt)
			p += cnt * 80
			continue
		var id := b.decode_u32(p + 4); p += 8
		var e = obj.get(id)
		match k:
			1:
				e.vis = b.decode_u32(p) == 1; p += 4
				if e.inst.is_valid(): RenderingServer.instance_set_visible(e.inst, e.vis)
				for c in e.ch: for z in ["inst", "i2", "i3"]: if c.has(z) and c[z].is_valid(): RenderingServer.instance_set_visible(c[z], e.vis)
				for c in e.get("t", []): RenderingServer.instance_set_visible(c[1], e.vis)
			2:
				var m := _xf(b.slice(p, p + 48).to_float32_array(), 0); p += 48
				e.xf = m
				if e.inst.is_valid(): RenderingServer.instance_set_transform(e.inst, m)
			3:
				var c := b.decode_u32(p); p += 4
				_full(e, c, b.slice(p, p + c * 64).to_float32_array()); p += c * 64
			4:
				var c := b.decode_u32(p); var m := b.decode_u32(p + 4); p += 8
				var ids := PackedInt32Array(); var d := PackedFloat32Array()
				for i in m: ids.append(b.decode_u32(p)); d.append_array(b.slice(p + 4, p + 68).to_float32_array()); p += 68
				_some(e, c, ids, d)
			5, 6:
				var c := b.decode_u32(p); var cap := b.decode_u32(p + 4); p += 8
				var buf := b.slice(p, p + cap * 64).to_float32_array(); p += cap * 64; e.n = c
				if e.has("t"): e.b = buf; e.c = c
				elif cap == 0: RenderingServer.multimesh_set_visible_instances(e.mm, 0)
				else: buf.resize(maxi(1, e.cap) * 16); RenderingServer.multimesh_set_buffer(e.mm, buf); RenderingServer.multimesh_set_visible_instances(e.mm, c)
			8: _free(id)
			9:
				e.near = b.decode_float(p); e.far = b.decode_float(p + 4); p += 8
				for c in e.ch: if c.inst.is_valid() and not c.has("i2"): _range(c.inst, e)
				if e.inst.is_valid(): _range(e.inst, e)
	_share(); _resend()
