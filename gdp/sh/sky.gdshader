shader_type sky;
uniform sampler2D st: filter_linear, repeat_enable;uniform vec3 sun=vec3(.5,.4,-.5);
void sky(){vec3 d=EYEDIR;float e=asin(clamp(d.y,-1.,1.)),s=max(dot(d,sun),0.),se=asin(sun.y),k=.5097,ee=e<se?e*k/se:k+(e-se)*(1.5708-k)/(1.5708-se);float u=atan(d.x,d.z)/6.2831853+.5-(atan(sun.x,sun.z)/6.2831853+.5)+.86323;ee=max(ee,.004);vec3 x=textureLod(st,vec2(u,1.-(1.5708-ee)/(1.5708*1.0391)),0.).rgb;x=x*x*3.;
x+=vec3(1.,.86,.66)*(pow(s,900.)*7.+pow(s,90.)*.8);x*=mix(vec3(1.),vec3(1.12,1.,.86),smoothstep(.5,.0,e)*.6);
if(AT_CUBEMAP_PASS){float l=dot(x,vec3(.25,.6,.15));x=mix(vec3(l)*vec3(1.04,1.,.95),x,.42)*1.5;x=mix(x,vec3(.13+.16*sun.y,.11+.13*sun.y,.09+.09*sun.y),smoothstep(.0,-.08,d.y));}else x=mix(x,vec3(.40,.42,.42),smoothstep(0.,-.08,d.y))*.94;COLOR=x;}
