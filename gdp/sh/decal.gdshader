shader_type spatial;
render_mode cull_disabled,depth_draw_never;
#include "c.gdshaderinc"
uniform sampler2D cT: source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D nT: filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rT: filter_linear_mipmap, repeat_enable, hint_default_white;
uniform bool hn=false;uniform bool hr=false;uniform vec3 col=vec3(1.);uniform vec3 emi=vec3(0.);uniform float rough=1.;uniform float metal=0.;uniform float cut=0.;uniform float ns=1.;
void vertex(){/* sits a hair in front of the wall it marks */vec4 p=PROJECTION_MATRIX*(MODELVIEW_MATRIX*vec4(VERTEX,1.));POSITION=p;POSITION.z+=p.w*.00012+.00002;}
void fragment(){vec4 t=texture(cT,UV);if(t.a<cut)discard;ALPHA=1.;vec3 d=t.rgb*col*COLOR.rgb*COLOR.rgb,N=NORMAL;if(hn)N=nmap(N,VERTEX,UV,texture(nT,UV).xyz,ns);NORMAL=N;float met=metal,rg=rough;if(hr){vec3 m=texture(rT,UV).rgb;rg*=m.g;met*=m.b;}ALBEDO=d;ROUGHNESS=rg;METALLIC=met;vec3 wN=normalize((INV_VIEW_MATRIX*vec4(N,0.)).xyz),wP=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz;float ao;vec3 em;daylight(wP,wN,CAMERA_POSITION_WORLD,d,met,ao,em);AO=ao;EMISSION=em+emi;}
