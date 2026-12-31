shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,depth_test_disabled,shadows_disabled,fog_disabled;
global uniform sampler2D g_nt: filter_linear_mipmap, repeat_enable;global uniform vec3 g_sun;global uniform vec4 g_fl;
uniform sampler2D dt: hint_depth_texture, filter_nearest;
varying vec2 q;varying flat vec4 c;varying flat vec2 k;varying vec3 vP;
void vertex(){q=UV*2.-1.;c=COLOR;k=INSTANCE_CUSTOM.xy;float s=sin(k.x),o=cos(k.x);float z=length(MODEL_MATRIX[0].xyz);vec4 p=VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.);p.xy+=mat2(vec2(o,s),vec2(-s,o))*VERTEX.xy*z;vP=p.xyz;POSITION=PROJECTION_MATRIX*p;}
void fragment(){float r=dot(q,q);if(r>1.)discard;float n=texture(g_nt,q*.11+k.yy).r,n2=texture(g_nt,q*.3+k.yx*.05).g;float d=smoothstep(1.,-.1,r+(.5-n)*1.7+(.5-n2)*.8)*smoothstep(1.,.1,r)*.95;
vec4 w4=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,texture(dt,SCREEN_UV).r,1.);float ez=-w4.z/w4.w,z=-vP.z;float a=c.a*d*clamp((ez-z)*1.6,0.,1.)*clamp((z-.5)*.6,0.,1.);if(a<.003)discard;
float s=sin(k.x),o=cos(k.x);vec2 w=mat2(vec2(o,s),vec2(-s,o))*q;vec3 nn=normalize(vec3(w+(vec2(n,n2)-.5)*1.6,sqrt(max(0.,1.-r))));vec3 sv=normalize((VIEW_MATRIX*vec4(g_sun,0.)).xyz),fl=(VIEW_MATRIX*vec4(g_fl.xyz,1.)).xyz;
float l=clamp(dot(nn,sv)*.5+.5,0.,1.);float rim=pow(clamp(-sv.z,0.,1.),2.)*(1.-d)*1.2;
vec3 L=vec3(.36,.40,.48)+vec3(1.55,1.18,.82)*(l*l+rim);vec3 col;if(c.r>2.){float ht=clamp(d*1.15+(n2-.5)*1.1+(n-.5)*.8,0.,1.);col=mix(vec3(.42,.035,.004),vec3(2.6,.62,.07),smoothstep(.12,.55,ht));col=mix(col,vec3(6.5,3.2,.85),smoothstep(.58,.95,ht));col*=c.r/13.;a*=smoothstep(.02,.30,ht);}else{vec3 dl=fl-vP;L+=vec3(1.,.56,.24)*min(g_fl.w,320.)*.055/(1.+dot(dl,dl)*.55)*(.45+.55*max(dot(nn,normalize(dl)),0.));col=c.rgb*L*.55;}ALBEDO=col;ALPHA=a;}
