## Mirror for still water. The scene is drawn again, at half size, from where the eye would be if it hung upside down below the surface.
extends Node
var vp := SubViewport.new()
var cam := Camera3D.new()
var env := Environment.new()
var mats: Array[ShaderMaterial] = []
var boxes: Array[AABB] = []
var want := false
var fast := true
var odd := false
var y := 0.0

func setup(main_env: Environment) -> void:
	env.background_mode = Environment.BG_SKY; env.sky = main_env.sky
	env.ambient_light_source = main_env.ambient_light_source; env.ambient_light_energy = main_env.ambient_light_energy; env.ambient_light_color = main_env.ambient_light_color; env.ambient_light_sky_contribution = main_env.ambient_light_sky_contribution
	env.reflected_light_source = main_env.reflected_light_source; env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.fog_enabled = main_env.fog_enabled; env.fog_density = main_env.fog_density; env.fog_light_color = main_env.fog_light_color; env.fog_light_energy = main_env.fog_light_energy; env.fog_sky_affect = main_env.fog_sky_affect
	vp.use_hdr_2d = true; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; vp.msaa_3d = Viewport.MSAA_DISABLED; vp.positional_shadow_atlas_size = 0
	vp.mesh_lod_threshold = 6.0; vp.handle_input_locally = false; vp.gui_disable_input = true
	cam.environment = env; cam.cull_mask = 1; cam.near = .1; cam.far = 600.0
	vp.add_child(cam); add_child(vp); cam.current = true

func add(m: ShaderMaterial, box: AABB, h: float) -> void:
	mats.append(m); boxes.append(box); y = h; m.set_shader_parameter("refl", vp.get_texture())

func follow(eye: Camera3D, size: Vector2i) -> void:
	var see := want and mats.size() > 0 and eye.global_position.y > y
	if see:
		var o := eye.global_position; var pl := eye.get_frustum(); see = false
		for b in boxes:
			var near := Vector3(clampf(o.x, b.position.x, b.end.x), y, clampf(o.z, b.position.z, b.end.z))
			if near.distance_to(o) > 110.0: continue
			var out := false
			for p in pl:
				var far_in := true
				for i in 8:
					if not p.is_point_over(b.get_endpoint(i)): far_in = false; break
				if far_in: out = true; break
			if not out: see = true; break
	for m in mats: m.set_shader_parameter("on", 1.0 if see else 0.0)
	odd = not odd
	if see and fast and odd: vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; return      # the mirror is drawn every other time
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if see else SubViewport.UPDATE_DISABLED
	if not see: return
	var q := 3 if fast else 2; var w := Vector2i(maxi(320, size.x / q), maxi(180, size.y / q))
	if vp.size != w: vp.size = w
	var t := eye.global_transform; var b2 := t.basis
	# mirrored in the surface, then turned left for right so that the picture is not inside out
	cam.global_transform = Transform3D(Basis(Vector3(-b2.x.x, b2.x.y, -b2.x.z), Vector3(b2.y.x, -b2.y.y, b2.y.z), Vector3(b2.z.x, -b2.z.y, b2.z.z)), Vector3(t.origin.x, 2.0 * y - t.origin.y, t.origin.z))
	cam.fov = eye.fov; cam.keep_aspect = eye.keep_aspect
