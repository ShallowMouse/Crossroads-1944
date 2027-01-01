shader_type spatial;
render_mode cull_disabled;
#include "c.gdshaderinc"
/* still water in the ditch: what stands over it is drawn a second time from below (see water.gd) and laid on the surface */
uniform sampler2D refl: filter_linear_mipmap, repeat_disable;uniform float on=0.;
varying vec3 wP;
void vertex(){wP=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){float t=TIME*.05;vec2 p=wP.xz;float dist=length(VERTEX);vec2 a=texture(g_nt,p*.11+vec2(t,t*.6)).rg-.5,b=texture(g_nt,p*.37-vec2(t*.8,t*1.3)).ba-.5;vec2 r=(a*.030+b*.018)*smoothstep(60.,4.,dist)+a*.004;
vec3 n=normalize(vec3(r.x,1.,r.y)),vN=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);NORMAL=vN;float scum=smoothstep(.60,.72,texture(g_nt,p*.045).r*.7+texture(g_nt,p*.9).g*.3);float f=.02+.98*pow(1.-clamp(dot(vN,VIEW),0.,1.),5.);
ALBEDO=mix(vec3(.020,.026,.016),vec3(.060,.075,.028),scum);ROUGHNESS=mix(.06,.6,scum);SPECULAR=on>.5?0.:.5;METALLIC=0.;
if(on>.5){vec2 s=vec2(1.-SCREEN_UV.x,SCREEN_UV.y)+vec2(-r.x,r.y)*vec2(1.2,2.4);EMISSION=min(textureLod(refl,clamp(s,.002,.998),0.).rgb,vec3(30.))*f*(1.-.85*scum);}}
