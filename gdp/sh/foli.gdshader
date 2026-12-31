shader_type spatial;
render_mode cull_disabled;
#include "c.gdshaderinc"
uniform sampler2D cT: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nT: filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool hn=false;uniform bool cutm=false;uniform bool tuft=false;uniform vec3 col=vec3(1.);uniform float wk=.05;uniform int gr=0;uniform float rough=.72;
void vertex(){vec3 w=MODEL_MATRIX[3].xyz;float a=TIME*1.6+w.x*.35+w.z*.27,b=TIME*4.7+VERTEX.x*3.+VERTEX.y*2.+w.x;float f=gr==2?VERTEX.y*VERTEX.y*3.2:gr==1?UV.y*UV.y:.12+.10*VERTEX.y;VERTEX.x+=(sin(a)*.7+.3+sin(b)*.35)*f*wk;VERTEX.z+=(cos(a*.8)*.5+sin(b*1.2)*.3)*f*wk;}
void fragment(){vec4 t=texture(cT,UV);if(cutm){if(max(t.r,t.g)<.0045)discard;}else{float lod=log2(max(length(dFdx(UV)),length(dFdy(UV)))*1024.),ig=fract(52.9829189*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))));if(t.a<(tuft?.30:mix(.42,.10+.52*ig,smoothstep(.6,2.6,lod))))discard;}
vec3 vc=COLOR.rgb*COLOR.rgb,d=t.rgb*col*vc,N=FRONT_FACING?NORMAL:-NORMAL;if(hn)N=nmap(N,VERTEX,UV,texture(nT,UV).xyz,1.1);NORMAL=N;ALBEDO=d;ROUGHNESS=rough;SPECULAR=.35;BACKLIGHT=d*vec3(.9,.85,.40);vec3 wN=normalize((INV_VIEW_MATRIX*vec4(N,0.)).xyz),wP=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz;float ao;vec3 em;daylight(wP,wN,CAMERA_POSITION_WORLD,d,0.,ao,em);AO=ao;EMISSION=em;}
