extends Node
## Runs a list of steps from a file: used only while building the game.
var S: Array
var i := 0
var wait := 0
var main
func _ready(): process_priority = 100; S = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("CR_TEST"))) if not OS.has_environment("FILM") else []
var tt := 0
var rec: AudioEffectRecord
var ft := 0.0
var fn := 0
var fi := 0
var F := {}
## draws a recorded fight to numbered pictures, carrying on from the last one already drawn
## the same fight again at full speed with nothing drawn, to take down what is heard
var t0 := 0
func _heard() -> void:
	fi += 1; if fi == 2: main.hud.menu.show_("")
	Engine.max_fps = 0
	if fi == 20:
		rec = AudioEffectRecord.new(); AudioServer.add_bus_effect(0, rec)
	if fi == int(F.from): rec.set_recording_active(true); t0 = Time.get_ticks_usec(); print("HEARD from ", fi)
	if fi >= int(F.to): rec.set_recording_active(false); rec.get_recording().save_to_wav(F.wav); print("HEARD to ", fi, " in ", (Time.get_ticks_usec() - t0) / 1e6); get_tree().quit(); return
	var goal: int = t0 + int((fi - int(F.from) + 1) * 1e6 / 24.0) if t0 else 0
	if t0 and Time.get_ticks_usec() < goal: OS.delay_usec(goal - Time.get_ticks_usec())
func _film() -> void:
	fi += 1; if fi == 2: main.hud.menu.show_("")
	var vp := get_viewport(); var on: bool = fi >= int(F.from) and (fi % int(F.every) == 0 or fi < int(F.from) + 3)
	if FileAccess.file_exists("/tmp/fset.json"): F.merge(JSON.parse_string(FileAccess.get_file_as_string("/tmp/fset.json")), true)
	if F.get("keep", 0):
		if F.has("sf"): RenderingServer.directional_soft_shadow_filter_set_quality(int(F.sf)); RenderingServer.positional_soft_shadow_filter_set_quality(int(F.sf))
		if F.get("cheap", 0): main.env.ssil_enabled = false; main.env.ssr_enabled = false; main.env.volumetric_fog_enabled = false; main.sun.directional_shadow_max_distance = F.sh; main.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		vp.use_taa = false; vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR; vp.scaling_3d_scale = F.scale; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA
	else:
		if vp.scaling_3d_scale != F.scale: vp.scaling_3d_scale = F.scale
		if F.has("fxaa"): vp.screen_space_aa = int(F.fxaa)
		if F.has("fog"): main.env.volumetric_fog_enabled = F.fog > 0
		if F.has("ssao"): main.env.ssao_enabled = F.ssao > 0
		if F.has("lod"): vp.mesh_lod_threshold = F.lod
		vp.use_taa = false; main.sun.shadow_enabled = F.sh > 0
		if F.sh > 0: main.sun.directional_shadow_max_distance = F.sh; main.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	if F.has("seq"):
		var q = F.seq.get(str(fi), {})
		main.fire.visible = not q.has("nofire")
		if q.has("nofire"): for l in main.fires: l.visible = false
		if q.has("nob"): RenderingServer.global_shader_parameter_set("g_bnc", Vector3())
		main.env.ambient_light_energy = 0.0 if q.has("noamb") else main.env.ambient_light_energy
		if q.has("nosun"): main.sun.visible = false
		if q.has("info"): printerr("INFO fire ", main.fire.position, " ", main.fire.light_energy, " ", main.fires.map(func(l): return [l.visible, l.position, l.light_energy]), " guns ", main.guns.map(func(l): return [l.visible, l.position, l.light_energy]), " exp ", main.env.tonemap_exposure, " sun ", main.sun.light_energy, " cam ", main.cam.global_position, " water ", main.water.want, main.water.boxes, main.water.y, main.water.vp.size)
		if q.has("mir"): main.water.vp.get_texture().get_image().save_png("/tmp/mir.png")
	if F.has("tm"): main.env.tonemap_mode = int(F.tm)
	if F.has("look"): main.env.adjustment_contrast = F.look[0]; main.env.adjustment_saturation = F.look[1]; main.env.tonemap_exposure *= F.look[2]; main.env.glow_intensity = F.look[3]
	if F.get("noarm", 0): main.cam.cull_mask = 1
	if F.get("hq", 0): main.water.want = true
	RenderingServer.render_loop_enabled = on
	if on:
		var n := fi; var tt := Time.get_ticks_msec(); await RenderingServer.frame_post_draw; printerr("drew ", n, " ", Time.get_ticks_msec() - tt)
		if n >= int(F.from) + int(F.warm) and n % int(F.every) == 0: vp.get_texture().get_image().save_jpg("%s/%05d.jpg" % [F.dir, n], .95); print("F ", n)
	if fi >= int(F.to): get_tree().quit()
func _process(_d):
	if OS.has_environment("FILM"):
		main = get_parent()
		if not main.ready_: return
		if F.is_empty(): F = JSON.parse_string(OS.get_environment("FILM")); print("FILM ", F)
		if F.has("wav"): _heard()
		else: _film()
		return
	var now := Time.get_ticks_msec(); ft += _d; fn += 1
	if now - tt > 700: print("  frame took ", now - tt)
	tt = now
	main = get_parent()
	if not main.ready_: return
	if wait > 0: wait -= 1; return
	if i >= S.size(): get_tree().quit(); set_process(false); return
	var s = S[i]; i += 1
	match s[0]:
		"wait": wait = int(s[1]); RenderingServer.render_loop_enabled = false
		"draw": wait = int(s[1]); RenderingServer.render_loop_enabled = true
		"eval": main.tell({"eval": s[1]}); main.eval_cb = func(r): print("EVAL ", r)
		"click": main.tell({"click": s[1]})
		"opt": main.tell({"opt": {"k": s[1], "v": s[2]}})
		"shot": await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(s[1]); print("shot ", s[1], " fps ", Engine.get_frames_per_second(), " logic ", main.t_logic)
		"lods":
			var T := {}
			for id in main.obj:
				var e = main.obj[id]; var sf := RenderingServer.mesh_get_surface(e.mesh.get_rid(), 0); var ic: int = sf.index_count; var r := [ic / 3]
				for l in sf.get("lods", []): r.append([snappedf(l.edge_length, .001), l.index_data.size() / (2 if sf.vertex_count <= 65536 else 4) / 3])
				if ic > 1500: print("LOD ", maxi(1, e.base), " ", r, " far ", e.far)
		"rec": rec = AudioEffectRecord.new(); AudioServer.add_bus_effect(0, rec); rec.set_recording_active(true)
		"recstop": rec.set_recording_active(false); rec.get_recording().save_to_wav(s[1]); print("REC ", s[1], " players ", main.snd.st.size())
		"tri2":
			for id in main.obj:
				var e = main.obj[id]
				if e.has("t"): print("T2 ", e.k, " ", id, " n ", e.n, " share ", e.last.map(func(g): return g.size() / 16), light_(e), " tri ", RenderingServer.mesh_get_surface(e.mesh.get_rid(), 0).index_count / 3, " sh ", e.sh, " lods ", RenderingServer.mesh_get_surface(e.mesh.get_rid(), 0).get("lods", []).map(func(l): return [snappedf(l.edge_length, .001), l.index_data.size()]))
		"tris":
			var L := []; var tot := 0
			for id in main.obj:
				var e = main.obj[id]; if not e.vis: continue
				var ic: int = RenderingServer.mesh_get_surface(e.mesh.get_rid(), 0).index_count / 3; var n := 1
				if e.k == 1:
					n = 0
					for c in e.ch: n += c.l.size()
				elif e.k > 1: n = e.get("n", 0)
				L.append([ic * n, ic, n, e.k, e.sh, e.far, e.mat.shader.resource_path.get_file() if e.mat is ShaderMaterial else ""]); tot += ic * n
			L.sort_custom(func(a, b): return a[0] > b[0]); print("TRI total ", tot)
			for q in L.slice(0, 34): print("TRI ", q)
		"near":                                                             # what the picture is spent on: everything in view, by kind
			var pl: Array = main.cam.get_frustum(); var o: Vector3 = main.cam.global_position; var L := {}; var T := 0
			var inn := func(b: AABB) -> bool:
				for q in pl:
					var all_ := true
					for z in 8:
						if not q.is_point_over(b.get_endpoint(z)): all_ = false; break
					if all_: return false
				return true
			for id in main.obj:
				var e = main.obj[id]; if not e.vis or e.mesh.get_surface_count() == 0: continue
				var tri: int = e.mesh.surface_get_array_index_len(0) / 3; var nm: String = e.mat.shader.resource_path.get_file().get_basename() + " " + str(tri) + (" far%d" % e.far); var mb: AABB = e.mesh.get_aabb()
				if e.k == 1:
					for c in e.ch:
						var n: int = c.b.size() / 16; if n == 0 or c.get("tail"): continue
						var bb := AABB(); 
						for k in n:
							var x := Transform3D(Vector3(c.b[k * 16], c.b[k * 16 + 4], c.b[k * 16 + 8]), Vector3(c.b[k * 16 + 1], c.b[k * 16 + 5], c.b[k * 16 + 9]), Vector3(c.b[k * 16 + 2], c.b[k * 16 + 6], c.b[k * 16 + 10]), Vector3(c.b[k * 16 + 3], c.b[k * 16 + 7], c.b[k * 16 + 11])) * mb
							bb = x if k == 0 else bb.merge(x)
						var d := bb.get_center().distance_to(o)
						if d < e.near or e.far > 1 and d > e.far or not inn.call(bb): continue
						var t := tri; var w := " whole"
						if c.has("m2"):
							var cut := clampf((e.far if e.far > 1 else 1e4) * .4, 9.0, 16.0)
							if d > cut or c.has("solo"): t = main.thin[e.mesh].surface_get_array_index_len(0) / 3; w = " thin"
						L[nm + w] = L.get(nm + w, 0) + n * t; T += n * t
				elif e.k == 0 and inn.call(e.xf * mb): L[nm] = L.get(nm, 0) + tri; T += tri
				elif e.k > 1:
					var g: Array = e.get("last", []); var tt := 0
					if g.size(): tt = g[0].size() / 16 * tri + int(g[1].size() / 16 * tri * .27) + int(g[2].size() / 16 * tri * .09)
					else: tt = e.get("n", 0) * tri
					L[nm + " men"] = tt; T += tt
			var K := L.keys(); K.sort_custom(func(x, y): return L[x] > L[y]); print("NEAR total ", T)
			for x in K.slice(0, 24): print("NEAR ", L[x], "  ", x)
		"prop": (main.get(s[1]) if s[1] != "vp" else get_viewport()).set(s[2], s[3])
		"nomenu": main.hud.menu.show_(""); main.hud.visible = false
		"swap": if not main.again_: main.swap()
		"key": main.ev.append([s[1], s[2]])
		"walk":
			var Z := []; var V := []
			for n in int(s[1]): await get_tree().process_frame; Z.append(main.cam.global_position)
			for n in range(1, Z.size()): V.append((Z[n] - Z[n - 1]).dot((Z[-1] - Z[0]).normalized()) * 1000.0)
			V.sort(); print("WALK %.2f m, mm a frame: least %.0f p5 %.0f middle %.0f p95 %.0f most %.0f late %.0f%%" % [Z[0].distance_to(Z[-1]), V[0], V[V.size() / 20], V[V.size() / 2], V[V.size() * 19 / 20], V[-1], main.late])
		"flow": main.flow = s[1]
		"turn":                                                             # turns the head evenly and says how evenly the picture followed
			var Y := []; var X := []; var Z := []; var T := Time.get_ticks_usec(); var D := []
			for n in int(s[1]):
				main.ev.append(["mm", 6.0, 0.0]); await get_tree().process_frame; Y.append(main.cam.global_basis.get_euler().y); Z.append(main.cam.global_position); D.append((Time.get_ticks_usec() - T) / 1000.0); T = Time.get_ticks_usec()
			for n in range(1, Y.size()): X.append(wrapf(Y[n - 1] - Y[n], -PI, PI) * 1000.0)
			X.sort(); D.sort(); var m := 0.0
			for n in range(1, Z.size()): m = maxf(m, Z[n].distance_to(Z[n - 1]))
			print("TURN a frame, thousandths: least %.1f p5 %.1f middle %.1f p95 %.1f most %.1f | longest step %.3f m | frame ms med %.1f p95 %.1f | think %.1f link %.1f late %.0f%%" % [X[0], X[X.size() / 20], X[X.size() / 2], X[X.size() * 19 / 20], X[-1], m, D[D.size() / 2], D[D.size() * 19 / 20], main.t_think, main.t_link, main.late])
		"info":
			var vp := get_viewport().get_viewport_rid(); var R := RenderingServer
			for z in [["seen", R.VIEWPORT_RENDER_INFO_TYPE_VISIBLE], ["shadow", R.VIEWPORT_RENDER_INFO_TYPE_SHADOW]]: print("INFO ", s[1], " ", z[0], " objects ", R.viewport_get_render_info(vp, z[1], R.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME), " triangles ", R.viewport_get_render_info(vp, z[1], R.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), " calls ", R.viewport_get_render_info(vp, z[1], R.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
		"perf": print("PERF frame ", snappedf(1000.0 * ft / maxf(1, fn), .01), " ms, logic ", main.t_logic); ft = 0; fn = 0
		"chk":
			for id in main.obj:
				var e = main.obj[id]
				if e.k == 1 and e.base == int(s[1]):
					var z := 0; var tot := 0
					for c in e.ch:
						var b: PackedFloat32Array = RenderingServer.multimesh_get_buffer(c.mm); var n: int = RenderingServer.multimesh_get_visible_instances(c.mm)
						for i in (b.size() / 16 if n < 0 else n): tot += 1; z += 1 if b[i * 16] == 0 and b[i * 16 + 5] == 0 and b[i * 16 + 2] == 0 else 0
					print("CHK ", id, " ", e.cap, " total ", tot, " hidden ", z, " vis ", e.vis)
		"mem": print("MEM video ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6, " tex ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1e6, " buf ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1e6, " static ", OS.get_static_memory_usage() / 1e6)
		"info":
			for t in 2: print("INFO ", ["view", "shadow"][t], " tris ", RenderingServer.viewport_get_render_info(get_viewport().get_viewport_rid(), t, 1), " draws ", RenderingServer.viewport_get_render_info(get_viewport().get_viewport_rid(), t, 2), " objs ", RenderingServer.viewport_get_render_info(get_viewport().get_viewport_rid(), t, 0))
		"joy": var e := InputEventJoypadButton.new(); e.device = 0; e.button_index = int(s[1]); e.pressed = s[2] == 1; Input.parse_input_event(e)
		"axis": var e := InputEventJoypadMotion.new(); e.device = 0; e.axis = int(s[1]); e.axis_value = s[2]; Input.parse_input_event(e)
		"gd":
			var x := Expression.new(); x.parse(s[1], ["main", "RS"]); print("GD ", x.execute([main, RenderingServer], self))

func gunpic(id: int, path: String) -> String:
	var mesh: ArrayMesh = main.geo[id]; var mt = null
	for k in main.obj: if main.obj[k].mesh == mesh: mt = main.obj[k].mat; break
	var ab := mesh.get_aabb(); var v := SubViewport.new(); v.size = Vector2i(1800, 620); v.own_world_3d = true; v.transparent_bg = true; v.msaa_3d = Viewport.MSAA_8X; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = mt; v.add_child(m)
	var c := Camera3D.new(); v.add_child(c); c.projection = Camera3D.PROJECTION_PERSPECTIVE; c.fov = 9
	var q := ab.get_center(); var w := maxf(ab.size.z, ab.size.y * 2.9); var r := w * .54 / tan(deg_to_rad(4.5)) * 620 / 1800
	c.position = q + Vector3(1, .16, .20).normalized() * r; c.look_at_from_position(c.position, q); c.near = .05; c.far = 60
	for l in [[Vector3(.6, 1, .5), 2.6, Color(1, .95, .86)], [Vector3(.9, -.1, -.7), .7, Color(.75, .85, 1)], [Vector3(-.5, .9, -.3), 1.8, Color(1, .97, .9)]]:
		var d := DirectionalLight3D.new(); v.add_child(d); d.look_at_from_position(l[0], Vector3.ZERO); d.light_energy = l[1]; d.light_color = l[2]
	var e := WorldEnvironment.new(); var n := Environment.new(); n.background_mode = Environment.BG_COLOR; n.background_color = Color(0, 0, 0, 0); n.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; n.ambient_light_color = Color(.8, .85, .95); n.ambient_light_energy = .45
	n.sky = main.env.sky; n.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; n.tonemap_mode = Environment.TONE_MAPPER_FILMIC; e.environment = n; v.add_child(e)
	add_child(v); keep_.append([v, path]); return "%s %s" % [ab, mt]
var keep_ := []
func gunsave() -> void:
	for k in keep_: k[0].get_texture().get_image().save_png(k[1]); k[0].queue_free()
	keep_.clear()
func light_(e): return main.light[e.mesh].map(func(m): return m.surface_get_array_index_len(0) / 3)
