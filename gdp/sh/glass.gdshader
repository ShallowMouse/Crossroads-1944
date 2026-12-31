shader_type spatial;
render_mode cull_disabled,depth_draw_never;
void fragment(){float f=pow(1.-abs(dot(normalize(NORMAL),normalize(VIEW))),4.);ALBEDO=vec3(.10,.12,.12);ROUGHNESS=.04;SPECULAR=.6;ALPHA=.16+.55*f;}
