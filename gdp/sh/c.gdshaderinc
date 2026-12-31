global uniform sampler2D g_nt: filter_linear_mipmap, repeat_enable;
global uniform sampler2D g_h: filter_linear, repeat_disable;
global uniform sampler3D g_vis: filter_linear, repeat_disable;
global uniform vec4 g_vo;
global uniform vec2 g_vk;
global uniform vec3 g_bnc;
float gY(vec2 p){return textureLod(g_h,(p-vec2(-124.,-150.))/vec2(216.,286.),0.).r;}
vec3 dY(vec3 v){return -dFdy(v);} vec2 dY2(vec2 v){return -dFdy(v);} float dY1(float v){return -dFdy(v);}
vec3 bmpN(vec3 N,vec3 P,float h){vec3 sX=dFdx(P),sY=dY(P),R1=cross(sY,N),R2=cross(N,sX);float d=dot(sX,R1);return normalize(abs(d)*N-sign(d)*(clamp(dFdx(h),-.02,.02)*R1+clamp(dY1(h),-.02,.02)*R2));}
/* tangent frame from the picture itself, so no tangents need storing */
vec3 nmap(vec3 N,vec3 P,vec2 uv,vec3 t,float k){vec3 q0=dFdx(P),q1=dY(P);vec2 s0=dFdx(uv),s1=dY2(uv);vec3 a=cross(q1,N),b=cross(N,q0),T=a*s0.x+b*s1.x,B=a*s0.y+b*s1.y;float d=max(dot(T,T),dot(B,B));float s=d<=0.?0.:inversesqrt(d);vec3 m=t*2.-1.;m.xy*=k;return normalize(T*s*m.x+B*s*m.y+N*m.z);}
vec4 visAt(vec3 p,vec3 n){vec3 q=p+n*.38;vec2 g=q.xz-g_vo.xy;float h=q.y-gY(q.xz);vec3 c=vec3(g.x*g_vo.z,(sqrt(clamp(h,0.,24.))*g_vk.x+.5)/g_vk.y,g.y*g_vo.w);if(c.x<.004||c.x>.996||c.z<.004||c.z>.996)return vec4(.5,0.,.5,0.);vec4 v=textureLod(g_vis,c,0.);return vec4(v.x,v.yzw*2.-1.);}
float visN(vec4 v,vec3 n){return clamp((v.x+dot(v.yzw,n))/(.5+.5*n.y+.06),0.,1.);}
/* how much sky a point really sees, and what the ground throws back at it */
void daylight(vec3 wP,vec3 wN,vec3 cam,vec3 alb,float met,out float ao,out vec3 em){vec3 gN=normalize(cross(dFdx(wP),dFdy(wP)));if(dot(gN,cam-wP)<0.)gN=-gN;vec4 v=visAt(wP,gN);float a=visN(v,wN);ao=a*a*(1.6-.6*a);em=alb*(1.-met)*g_bnc*(1.-a)*(1.-a*.75)*(.55+1.6*v.x)*.3183;}
