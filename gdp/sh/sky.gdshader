shader_type sky;
uniform sampler2D st: filter_linear, repeat_enable;uniform vec3 sun=vec3(.5,.4,-.5);uniform float ov=0.;
float hs(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+vec2(1.,1.)),f.x),f.y);}
float fb(vec2 p){float a=0.,w=.5;for(int i=0;i<5;i++){a+=w*ns(p);p=p*2.07+vec2(17.3,9.1);w*=.5;}return a;}
/* a lid of low cloud, lit from behind where the sun stands */
vec3 lid(vec3 d,float s){vec2 p=d.xz/(max(d.y,0.)+.16);float a=fb(p*.55+fb(p*.35)*1.3),b=fb(p*1.7+4.);float c=smoothstep(.22,.80,a*.75+b*.25);vec3 x=mix(vec3(.33,.36,.40),vec3(.86,.88,.89),c);x*=.80+.55*pow(s,5.)+.9*pow(s,40.);return mix(vec3(.66,.69,.71),x,smoothstep(.0,.20,d.y));}
void sky(){vec3 d=EYEDIR;float e=asin(clamp(d.y,-1.,1.)),s=max(dot(d,sun),0.),se=asin(sun.y),k=.5097,ee=e<se?e*k/se:k+(e-se)*(1.5708-k)/(1.5708-se);float u=atan(d.x,d.z)/6.2831853+.5-(atan(sun.x,sun.z)/6.2831853+.5)+.86323;ee=max(ee,.004);vec3 x=textureLod(st,vec2(u,1.-(1.5708-ee)/(1.5708*1.0391)),0.).rgb;x=x*x*3.;
if(ov>.5)x=lid(d,s);else{x+=vec3(1.,.86,.66)*(pow(s,900.)*7.+pow(s,90.)*.8);x*=mix(vec3(1.),vec3(1.12,1.,.86),smoothstep(.5,.0,e)*.6);}
if(AT_CUBEMAP_PASS){float l=dot(x,vec3(.25,.6,.15));x=mix(vec3(l)*vec3(1.04,1.,.95),x,.42)*1.5;x=mix(x,vec3(.13+.16*sun.y,.11+.13*sun.y,.09+.09*sun.y),smoothstep(.0,-.08,d.y));}else x=mix(x,vec3(.40,.42,.42),smoothstep(0.,-.08,d.y))*.94;COLOR=x;}
