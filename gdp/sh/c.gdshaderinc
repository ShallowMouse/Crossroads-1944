global uniform sampler2D g_nt: filter_linear_mipmap, repeat_enable;
global uniform sampler2D g_h: filter_linear, repeat_disable;
global uniform sampler3D g_vis: filter_linear, repeat_disable;
global uniform vec4 g_vo;
global uniform vec2 g_vk;
global uniform vec3 g_bnc;
global uniform vec4 g_hr;
global uniform float g_wy;
float gY(vec2 p){return textureLod(g_h,(p-g_hr.xy)/g_hr.zw,0.).r;}
vec3 dY(vec3 v){return -dFdy(v);} vec2 dY2(vec2 v){return -dFdy(v);} float dY1(float v){return -dFdy(v);}
vec3 bmpN(vec3 N,vec3 P,float h){vec3 sX=dFdx(P),sY=dY(P),R1=cross(sY,N),R2=cross(N,sX);float d=dot(sX,R1);return normalize(abs(d)*N-sign(d)*(clamp(dFdx(h),-.02,.02)*R1+clamp(dY1(h),-.02,.02)*R2));}
/* tangent frame from the picture itself, so no tangents need storing */
vec3 nmap(vec3 N,vec3 P,vec2 uv,vec3 t,float k){vec3 q0=dFdx(P),q1=dY(P);vec2 s0=dFdx(uv),s1=dY2(uv);vec3 a=cross(q1,N),b=cross(N,q0),T=a*s0.x+b*s1.x,B=a*s0.y+b*s1.y;float d=max(dot(T,T),dot(B,B));float s=d<=0.?0.:inversesqrt(d);vec3 m=t*2.-1.;m.xy*=k;return normalize(T*s*m.x+B*s*m.y+N*m.z);}
vec4 visAt(vec3 p,vec3 n){vec3 q=p+n*.38;vec2 g=q.xz-g_vo.xy;float h=q.y-gY(q.xz);vec3 c=vec3(g.x*g_vo.z,(sqrt(clamp(h,0.,24.))*g_vk.x+.5)/g_vk.y,g.y*g_vo.w);if(c.x<.004||c.x>.996||c.z<.004||c.z>.996)return vec4(.5,0.,.5,0.);vec4 v=textureLod(g_vis,c,0.);return vec4(v.x,v.yzw*2.-1.);}
float visN(vec4 v,vec3 n){return clamp((v.x+dot(v.yzw,n))/(.5+.5*n.y+.06),0.,1.);}
/* how much sky a point really sees, and what the ground throws back at it */
void daylight(vec3 wP,vec3 wN,vec3 cam,vec3 alb,float met,out float ao,out vec3 em){vec3 gN=normalize(cross(dFdx(wP),dFdy(wP)));if(dot(gN,cam-wP)<0.)gN=-gN;vec4 v=visAt(wP,gN);float a=visN(v,wN);ao=a*a*(1.6-.6*a);em=alb*(1.-met)*g_bnc*(1.-a)*(1.-a*.75)*(.34+2.5*v.x)*.3183;}

float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
/* oiled or waxed wood. g: along the grain, across it. Returns how dark the figure is (x), pores (y), and a slow change of tone (z) */
vec3 timber(vec2 g,float seed){float wv=texture(g_nt,vec2(g.x*.9,g.y*2.3)+seed).r-.5,w2=texture(g_nt,vec2(g.x*.27,g.y*.8)+seed*1.7).g-.5;float q=(g.y+wv*.020+w2*.045)*95.;float ring=.5+.5*sin(q*6.2832*.45+w2*9.);ring=pow(ring,2.2);float fw=fwidth(q);ring=mix(ring,.35,smoothstep(.6,1.8,fw));
float po=texture(g_nt,vec2(g.x*5.5,g.y*150.)+seed).a;po=smoothstep(.60,.74,po)*(1.-smoothstep(.9,2.5,fwidth(g.y*150.)*64.*.02));return vec3(ring,po,w2+.5);}
/* how sharply the surface turns here: edges and corners, where hands and slings rub the finish away */
float edgeK(vec3 n,vec3 p){return length(fwidth(n))/max(length(fwidth(p)),1e-6);}
