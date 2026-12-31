shader_type canvas_item;
render_mode unshaded;
uniform sampler2D scr: hint_screen_texture, filter_linear_mipmap;uniform float hurt=0.;uniform float sp=0.;uniform float dn=0.;uniform float ring=0.;
void fragment(){vec2 c=SCREEN_UV-.5;float r2=dot(c,c);vec3 x=textureLod(scr,SCREEN_UV,ring*2.5+sp*smoothstep(.05,.45,r2)*1.6).rgb;float l=dot(x,vec3(.3,.59,.11));x=mix(x,vec3(l)*mix(vec3(1.),vec3(1.1,.62,.5),smoothstep(.1,.45,r2)),hurt*.6);x*=1.-hurt*smoothstep(.12,.5,r2)*.7;x*=1.-sp*smoothstep(.08,.45,r2)*.55;x*=1.-dn;COLOR=vec4(x,1.);}
