shader_type spatial;
render_mode cull_back;
#include "c.gdshaderinc"
uniform sampler2D cT: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nT: filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D brick: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float k=.5;uniform float rel=0.;uniform int kind=0;uniform float rough=.9;uniform float metal=0.;
varying vec2 tu;varying vec3 vW;
const vec4 uF[5]={vec4(16.8,7.6,-48.8,1.2),vec4(-21.4,6.2,23.4,1.1),vec4(12.2,4.4,-2.6,.55),vec4(-51.6,4.2,33.,.6),vec4(56.,4.6,-84.,.6)};
void vertex(){vec3 s=max(vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz)),vec3(1e-6)),q=VERTEX*s,a=abs(NORMAL),w=MODEL_MATRIX[3].xyz;vec3 X=MODEL_MATRIX[0].xyz/s.x,Z=MODEL_MATRIX[2].xyz/s.z;float ox=dot(w,X),oz=dot(w,Z);
tu=(a.x>.6?vec2(q.z+oz,q.y+w.y):a.y>.6?vec2(q.x+ox,q.z+oz):vec2(q.x+ox,q.y+w.y))*k;vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
vec2 pom(sampler2D t,vec2 uv,vec3 P,vec3 cam,float depth,float mxd){vec3 V=P-cam;float ds=length(V);if(ds>mxd)return uv;V/=ds;vec3 a=dFdx(P),b=dFdy(P);vec2 c=dFdx(uv),d=dFdy(uv);vec3 N=normalize(cross(a,b));if(dot(N,V)>0.)N=-N;float D=c.x*d.y-c.y*d.x;if(abs(D)<1e-12)return uv;vec3 Tn=(a*d.y-b*c.y)/D,Bn=(b*c.x-a*d.x)/D;float vn=-dot(V,N);vec3 s=(V+N*vn)/max(vn,.18);vec2 st=vec2(dot(s,Tn)/dot(Tn,Tn),dot(s,Bn)/dot(Bn,Bn))*depth*smoothstep(mxd,mxd*.6,ds);
float n=16.,h=1.,q=0.,ph=1.;vec2 u=uv;for(int i=0;i<16;i++){q=textureGrad(t,u,c,d).a;if(q>=h)break;ph=q-h;h-=1./n;u+=st/n;}float e=q-h;return u-st/n*(e/max(e-ph,1e-4));}
void fragment(){vec2 u=tu;if(rel>0.)u=pom(nT,tu,vW,CAMERA_POSITION_WORLD,rel,14.);vec3 vc=COLOR.rgb*COLOR.rgb,d=texture(cT,u).rgb*vc;float peel=0.;bool hp=false;float rg=rough;
if(kind==1){hp=true;float gK=vW.y-gY(vW.xz);vec4 a=texture(g_nt,vW.xy*.055+vW.zz*.055),b=texture(g_nt,vW.zy*.21+vW.xx*.21);float w=a.r*.75+b.g*.25+(1.-smoothstep(.2,1.9,gK))*.10,p=smoothstep(.615,.635,w),ed=smoothstep(.59,.615,w)*(1.-p);vec3 bk=texture(brick,u*1.5625).rgb;d=mix(d*(1.-.35*ed),bk*(.75+.5*b.g),p);float lb=dot(bk,vec3(.33));peel=mix(.035+.012*texture(g_nt,vW.xy*.9+vW.zz*.9).r,smoothstep(.30,.42,1.-lb)*.012,p);
float ck=abs(texture(g_nt,vW.xy*.16+vW.zz*.16).b-.5)+.35*abs(texture(g_nt,vW.xy*.9+vW.zz*.9).a-.5);float cr=smoothstep(.035,.012,ck)*smoothstep(.45,.6,a.g)*(1.-p);d*=1.-.55*cr;peel-=.008*cr;float st=texture(g_nt,vec2((vW.x+vW.z)*.45,vW.y*.02)).g;d*=.80+.36*st;}
else if(kind==2)d=vec3(dot(d,vec3(.6)))*vc*2.;
else if(kind==3){float gK=vW.y-gY(vW.xz);float l=dot(d,vec3(.33))/.42;vec4 b=texture(g_nt,vW.xy*.11+vW.zz*.13);d=vc*mix(.80,.92,clamp(l,.0,1.4))*(.86+.24*b.g);d*=mix(vec3(1.),vec3(.86,.78,.62),smoothstep(.56,.74,b.r)*.6);float dm=smoothstep(.75,.0,gK)*texture(g_nt,vW.xz*.6+vW.y*.4).r;d*=1.-.45*dm;}
else if(kind==4)d*=vec3(1.02,.95,.85)*(.78+.44*texture(g_nt,vW.xz*.7).g);
for(int i=0;i<5;i++){vec3 q=vW-uF[i].xyz;float up=smoothstep(-.6,.5,q.y)*smoothstep(4.6,.3,q.y),wd=length(q.xz);float s=up*smoothstep(4.6+uF[i].w,2.6,wd+(texture(g_nt,vW.xz*.12+vW.y*.07).r-.5)*3.);d*=1.-.86*s*clamp(uF[i].w,0.,1.);}
{float gh=vW.y-gY(vW.xz),dn=texture(g_nt,vW.xz*.2+vW.y*.1).r-.5;d=mix(d*vec3(.50,.47,.40),d,smoothstep(-.1,1.0,gh+dn*1.4));if(kind!=4){float ms=smoothstep(.55,.0,gh+dn*.9)*smoothstep(.45,.62,texture(g_nt,vW.xz*.7+vW.y*.5).g);d=mix(d,vec3(.085,.105,.045),ms*.55);}}
vec3 N=nmap(NORMAL,VERTEX,u,texture(nT,u).xyz,1.);if(hp)N=bmpN(N,VERTEX,peel);NORMAL=N;ALBEDO=d;ROUGHNESS=rg;METALLIC=metal;SPECULAR=.45;vec3 wN=normalize((INV_VIEW_MATRIX*vec4(N,0.)).xyz);float ao;vec3 em;daylight(vW,wN,CAMERA_POSITION_WORLD,d,metal,ao,em);AO=ao;EMISSION=em;}
