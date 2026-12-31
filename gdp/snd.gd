extends Node
## Everything that is heard. The logic says what, where, how loud and how muffled; Godot's own mixer does the rest.
const CUT := [20000.0, 6000.0, 2300.0, 850.0]
var main
var st := {}                    # samples by number
var p3: Array[AudioStreamPlayer3D] = []
var p2: Array[AudioStreamPlayer] = []
var wait := []                  # sounds still on their way
var live := {}                  # play number -> player
var rev: Array[AudioEffectReverb] = []
var slap: AudioEffectDelay
var ring: AudioEffectLowPassFilter
var tank: AudioStreamPlayer3D
var env := [0.1, 0.0, 0.0, 20.0]
var dev := "?"
var mus: AudioStreamPlayer
var mvol := 0.0
var mgoal := 0.0
var duck := 0.0
var vol := 1.0
var rest := 0.6

func _bus(n: String, to: String) -> int:
	var i := AudioServer.bus_count; AudioServer.add_bus(i); AudioServer.set_bus_name(i, n); AudioServer.set_bus_send(i, to); return i

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	ring = AudioEffectLowPassFilter.new(); ring.cutoff_hz = 20000; ring.resonance = .3
	_bus("Game", "Master"); AudioServer.add_bus_effect(1, ring); AudioServer.set_bus_effect_enabled(1, 0, false)
	var lim := AudioEffectHardLimiter.new(); lim.ceiling_db = -1.0; lim.pre_gain_db = 0.0; lim.release = .12; AudioServer.add_bus_effect(0, lim)
	for n in ["Soft", "Loud"]:
		var b := _bus(n, "Game")
		if n == "Loud":
			slap = AudioEffectDelay.new(); slap.dry = 1.0; slap.tap2_active = false; slap.feedback_active = false; slap.tap1_active = true; slap.tap1_pan = .25; slap.tap1_level_db = -60; slap.tap1_delay_ms = 140; AudioServer.add_bus_effect(b, slap)
		var r := AudioEffectReverb.new(); r.dry = 1.0; r.wet = 0.05; r.hipass = .12; r.spread = 1.0; AudioServer.add_bus_effect(b, r); rev.append(r)
	for g in ["Soft", "Loud"]:
		for i in 4:
			var b := _bus("%s%d" % [g, i], g)
			if i: var f := AudioEffectLowPassFilter.new(); f.cutoff_hz = CUT[i]; f.resonance = .35; f.db = AudioEffectFilter.FILTER_12DB; AudioServer.add_bus_effect(b, f)
	_bus("Music", "Master")
	for i in 40: var p := AudioStreamPlayer3D.new(); p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED; p.panning_strength = 1.15; p.max_db = 6.0; p.attenuation_filter_cutoff_hz = 20500; p.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_DISABLED; add_child(p); p3.append(p)
	for i in 14: var p := AudioStreamPlayer.new(); add_child(p); p2.append(p)
	tank = AudioStreamPlayer3D.new(); tank.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED; tank.bus = "Soft0"; add_child(tank)
	mus = AudioStreamPlayer.new(); mus.bus = "Music"; mus.volume_db = -60; mus.stream = load("res://mu/m1944.ogg"); add_child(mus)

func sample(b: PackedByteArray) -> void:
	var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = b.decode_u32(4); w.stereo = false; w.data = b.slice(16)
	st[b.decode_u32(0)] = [w, b.decode_u32(12) == 1]

func queue(L: Array) -> void:
	var now := Time.get_ticks_usec() / 1e6
	for o in L:
		if o.has("b") and not o.has("k"):
			if o.get("d", 0.0) > .012: wait.append([now + o.d, o])
			else: _play(o)
		elif o.has("h"):
			var p = live.get(int(o.h))
			if p and p.playing and p.get_meta("n", 0) == int(o.h):
				var t := create_tween(); t.tween_property(p, "volume_db", -60.0, clampf(float(o.t) * 3.2, .04, 1.2)); t.tween_callback(p.stop); p.set_meta("t", t)
			for i in range(wait.size() - 1, -1, -1): if int(wait[i][1].i) == int(o.h): wait.remove_at(i)
		elif o.has("e"):
			for i in 4: env[i] = lerpf(env[i], float(o.e[i]), .45)
			_room(); ring.cutoff_hz = maxf(500, o.lp); AudioServer.set_bus_effect_enabled(1, 0, o.lp < 19000)
			vol = float(o.vol)
		elif o.has("k"):
			if o.v <= .003: tank.stop(); continue
			if not tank.playing and st.has(int(o.b)):
				var w: AudioStreamWAV = st[int(o.b)][0]; w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_begin = 0; w.loop_end = w.data.size() / 2; tank.stream = w; tank.play()
			tank.volume_db = linear_to_db(o.v); tank.pitch_scale = maxf(.2, o.r); tank.global_position = Vector3(o.p[0], o.p[1], o.p[2]); tank.bus = _cut("Soft", o.f)

func _cut(g: String, f: float) -> String: return g + ("0" if f > 9500 else "1" if f > 3600 else "2" if f > 1300 else "3")

## env: how long a sound lingers here in seconds (from the size of the place and what its walls are made of), how shut in it is, how much of a street it is, metres to the nearest wall
func _room() -> void:
	var rt: float = maxf(env[0], .05); var shut: float = env[1]; var st_: float = env[2]; var near: float = env[3]
	var size := clampf((pow(10.0, -.09 / rt) - .70) / .28, 0.0, 1.0); var w := clampf(rt * .16, .008, .16) * shut
	for i in 2:
		var e := rev[i]; e.room_size = size; e.damping = clampf(1.05 - rt * .35, .35, 1.0); e.predelay_msec = clampf(near * 5.8, 4, 60); e.predelay_feedback = 0.0
		e.wet = w * (.55 if i == 0 else 1.0) + (0.0 if i == 0 else st_ * .012)
	slap.tap1_delay_ms = clampf(near * 5.8, 18, 420); slap.tap1_level_db = linear_to_db(maxf(.0006, st_ * .055 * (1.0 - shut)))

func _play(o: Dictionary) -> void:
	var q = st.get(int(o.b)); if q == null: return
	var at = o.get("p"); var three := at is Array; var P: Array = p3 if three else p2; var b = null; var old := 1e18
	for p in P:
		if not p.playing: b = p; break
		var s: float = p.get_meta("s", 0.0) + (3000.0 if int(p.get_meta("l", 0)) == 2 else 0.0)
		if s < old: old = s; b = p
	var t = b.get_meta("t") if b.has_meta("t") else null
	if t and t.is_valid(): t.kill()
	live.erase(b.get_meta("n", 0)); b.stream = q[0]; b.volume_db = linear_to_db(maxf(.0005, o.v)); b.pitch_scale = clampf(o.get("r", 1.0), .1, 4.0); b.bus = _cut("Soft" if int(o.get("l", 0)) == 0 else "Loud" if int(o.l) == 1 else "Soft", o.get("f", 20000.0))
	if three: b.global_position = Vector3(at[0], at[1], at[2])
	b.set_meta("n", int(o.i)); b.set_meta("s", float(Time.get_ticks_msec())); b.set_meta("l", int(o.get("l", 0))); live[int(o.i)] = b; b.play()
	if q[1]: st.erase(int(o.b))

func _process(dt: float) -> void:
	var now := Time.get_ticks_usec() / 1e6
	for i in range(wait.size() - 1, -1, -1):
		if wait[i][0] <= now: _play(wait[i][1]); wait.remove_at(i)
	var t := 1.0 if main.hud and int(main.hud.o.get("talk", 0)) == 1 and main.hud.menu.cfg.duck == "On" else 0.0
	duck = move_toward(duck, t, dt * (14.0 if t > duck else 2.4)); AudioServer.set_bus_volume_db(1, linear_to_db(maxf(.0001, vol)) - 26.0 * duck)
	if mus.stream:
		mvol = move_toward(mvol, mgoal, dt * (.45 if mgoal > mvol else .6)); mus.volume_db = linear_to_db(maxf(.0005, mvol))
		if mvol > .001 and not mus.playing:
			rest -= dt
			if rest <= 0: rest = 5.0; mus.play()
		elif mvol <= .001 and mus.playing and mgoal == 0: mus.stop()

func outputs() -> Array: var L := Array(AudioServer.get_output_device_list()); L.erase("Default"); return L
func use(n: String) -> void:
	if n == dev: return
	dev = n; var want := "Default" if n == "Windows default" or not n in AudioServer.get_output_device_list() else n
	if AudioServer.output_device != want: AudioServer.output_device = want
