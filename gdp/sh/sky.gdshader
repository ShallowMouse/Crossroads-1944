shader_type sky;
uniform sampler2D st: filter_linear, repeat_enable;uniform vec3 sun=vec3(.5,.4,-.5);uniform float ov=0.;uniform float ni=0.;uniform float mi=0.;uniform vec3 mc=vec3(.5);
float hs(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+vec2(1.,1.)),f.x),f.y);}
float fb(vec2 p){float a=0.,w=.5;for(int i=0;i<5;i++){a+=w*ns(p);p=p*2.07+vec2(17.3,9.1);w*=.5;}return a;}
/* a lid of low cloud, lit from behind where the sun stands */
vec3 lid(vec3 d,float s){vec2 p=d.xz/(max(d.y,0.)+.16);float a=fb(p*.55+fb(p*.35)*1.3),b=fb(p*1.7+4.);float c=smoothstep(.22,.80,a*.75+b*.25);vec3 x=mix(vec3(.33,.36,.40),vec3(.86,.88,.89),c);x*=.80+.55*pow(s,5.)+.9*pow(s,40.);return mix(vec3(.66,.69,.71),x,smoothstep(.0,.20,d.y));}
/* the night of 5 to 6 June: a full moon low in the south, broken cloud, a few stars */
vec3 night(vec3 d){float s=max(dot(d,sun),0.),h=clamp(d.y,0.,1.);vec3 x=mix(vec3(.030,.041,.062),vec3(.0055,.0085,.019),pow(h,.45));x+=vec3(.55,.66,.85)*(.05*pow(s,6.)+.10*pow(s,40.));
vec2 g=d.xz/(abs(d.y)+.35)*95.,c=floor(g);float r=hs(c+3.);vec2 o=fract(g)-.5-(vec2(hs(c+7.),hs(c+11.))-.5)*.7;x+=step(.962,r)*smoothstep(.16,.0,length(o))*(.05+.5*pow(hs(c+19.),6.))*smoothstep(.04,.30,d.y);
vec2 p=d.xz/(max(d.y,0.)+.20);float a=fb(p*.8+fb(p*.5)*1.1),k=smoothstep(.46,.72,a)*smoothstep(.0,.12,d.y);vec3 cl=vec3(.020,.026,.038)+vec3(.50,.60,.78)*(.045+.22*pow(s,8.)+.55*pow(s,60.))*(1.15-a);x=mix(x,cl,k*.86);
float m=acos(clamp(dot(d,sun),-1.,1.));x+=vec3(1.,.97,.90)*9.*smoothstep(.0062,.0050,m)*(.72+.28*ns(d.xy*420.))*(1.-k*.55);return x;}
void sky(){vec3 d=EYEDIR;if(ni>.5){vec3 x=night(d);x=mix(x,AT_CUBEMAP_PASS?vec3(.010,.014,.020):vec3(.0235,.032,.048),smoothstep(.012,-.012,d.y));COLOR=x;}else{float e=asin(clamp(d.y,-1.,1.)),s=max(dot(d,sun),0.),se=asin(sun.y),k=.1412,ee=e<se?e*k/se:k+(e-se)*(1.5708-k)/(1.5708-se);float u=atan(d.x,d.z)/6.2831853-atan(sun.x,sun.z)/6.2831853+.5;ee=clamp(ee,.0025,1.566);vec3 x=textureLod(st,vec2(u,1.-ee/1.5708),0.).rgb;
if(ov>.5)x=lid(d,s);else{/* high ice cloud, drawn out by the wind and lit through by the sun */vec2 p=d.xz/(max(d.y,0.)+.13);p=mat2(vec2(.81,.59),vec2(-.59,.81))*p;float w=fb(p*vec2(.42,1.9)+fb(p*.6)*1.4),ci=smoothstep(.50,.86,w)*(.35+.65*fb(p*vec2(1.3,9.)+3.))*smoothstep(.03,.22,d.y);x=mix(x,x*.55+vec3(.50,.50,.52)*(.55+.9*pow(s,6.)),ci*.50);x+=vec3(1.,.86,.66)*(pow(s,2200.)*16.+pow(s,140.)*.35);x*=mix(vec3(1.),vec3(1.12,1.,.86),smoothstep(.5,.0,e)*.6);}
if(AT_CUBEMAP_PASS){float l=dot(x,vec3(.25,.6,.15));x=mix(vec3(l)*vec3(1.04,1.,.95),x,.42)*1.5;x=mix(x,vec3(.13+.16*sun.y,.11+.13*sun.y,.09+.09*sun.y),smoothstep(.0,-.08,d.y));}else x=mix(x,vec3(.40,.42,.42),smoothstep(0.,-.08,d.y))*.94;COLOR=mix(x,mc*(.86+.22*clamp(d.y,0.,1.)+.30*pow(s,5.)),mi*(1.-.25*smoothstep(.35,1.,d.y)));}}
