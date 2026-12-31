extends Node
## Runs a list of steps from a file: used only while building the game.
var S: Array
var i := 0
var wait := 0
var main
func _ready(): S = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("CR_TEST"))); process_priority = 100
var tt := 0
var ft := 0.0
var fn := 0
func _process(_d):
	var now := Time.get_ticks_msec(); ft += _d; fn += 1
	if now - tt > 5000: print("  frame took ", now - tt)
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
		"gd":
			var x := Expression.new(); x.parse(s[1], ["main", "RS"]); print("GD ", x.execute([main, RenderingServer], self))
