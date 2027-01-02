shader_type spatial;
#include "c.gdshaderinc"
uniform sampler2D su: filter_linear, repeat_disable;uniform vec4 sr;uniform float sog=0.;
uniform sampler2D aC: source_color, filter_linear_mipmap_anisotropic, repeat_enable;uniform sampler2D aN: filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tC: source_color, filter_linear_mipmap_anisotropic, repeat_enable;uniform sampler2D tN: filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mC: source_color, filter_linear_mipmap_anisotropic, repeat_enable;uniform sampler2D mN: filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gC: source_color, filter_linear_mipmap_anisotropic, repeat_enable;uniform sampler2D gN: filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 vW;void vertex(){vW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
vec4 two(sampler2D t,vec2 u,float k){vec2 b=mat2(vec2(.8,-.6),vec2(.6,.8))*u*.83+7.3;return mix(texture(t,u),texture(t,b),k);}
vec2 pom(sampler2D t,vec2 uv,vec3 P,vec3 cam,float depth,float mxd){vec3 V=P-cam;float ds=length(V);if(ds>mxd)return uv;V/=ds;vec3 a=dFdx(P),b=dFdy(P);vec2 c=dFdx(uv),d=dFdy(uv);vec3 N=normalize(cross(a,b));if(dot(N,V)>0.)N=-N;float D=c.x*d.y-c.y*d.x;if(abs(D)<1e-12)return uv;vec3 Tn=(a*d.y-b*c.y)/D,Bn=(b*c.x-a*d.x)/D;float vn=-dot(V,N);vec3 s=(V+N*vn)/max(vn,.18);vec2 st=vec2(dot(s,Tn)/dot(Tn,Tn),dot(s,Bn)/dot(Bn,Bn))*depth*smoothstep(mxd,mxd*.6,ds);
float n=14.,h=1.,q=0.,ph=1.;vec2 u=uv;for(int i=0;i<14;i++){q=textureGrad(t,u,c,d).a;if(q>=h)break;ph=q-h;h-=1./n;u+=st/n;}float e=q-h;return u-st/n*(e/max(e-ph,1e-4));}
void fragment(){if(CAMERA_POSITION_WORLD.y<g_wy&&vW.y<g_wy+.05)discard;/* the bed of the ditch is not in the way of the mirror */vec2 P=vW.xz;vec4 n1=texture(g_nt,P*.021),n2=texture(g_nt,P*.13),n3=texture(g_nt,P*.6);vec2 q=(P-sr.xy)/sr.zw;bool far=q.x<0.||q.x>1.||q.y<0.||q.y>1.;vec4 s=far?vec4(1.,0.,0.,1.):texture(su,q);float dr=(s.r-.5)*12.;
float hk=smoothstep(.40,.60,n2.g);vec4 mh=two(mN,P/2.2,hk),gh=two(gN,P/1.7,hk);float ed=(n3.r-.5)*.9+(n2.r-.5)*.8;
vec2 up=P/2.4;float isS=step(.5,s.g+(n3.g-.5)*.15);float inR=1.-smoothstep(-.18,.12,dr+ed*(1.-isS*.75)*.7);if(inR*isS>.3)up=pom(tN,P/2.4,vW,CAMERA_POSITION_WORLD,.020,13.);vec4 ch=texture(tN,up),ah=two(aN,P/3.,hk);
float ea=clamp(s.b+(n2.r-.5)*.9+(mh.a-gh.a)*.25+(n1.g-.5)*.5,0.,1.);ea=smoothstep(.38,.60,ea);vec3 mc=two(mC,P/2.2,hk).rgb*(.75+.5*n1.b),gc=two(gC,P/1.7,hk).rgb*(.72+.6*n1.r);gc=mix(gc,gc*vec3(1.35,1.15,.70),smoothstep(.45,.7,n1.a)*.6);
vec3 base=mix(gc,mc,ea);vec3 dN=mix(gh.xyz,mh.xyz,ea);
vec3 rc=mix(two(aC,P/3.,hk).rgb,texture(tC,up).rgb,isS);vec3 rn=mix(ah.xyz,ch.xyz,isS);float rh_=mix(ah.a,ch.a,isS);float mud=smoothstep(.50,.72,n2.r*.55+n1.g*.45+(1.-rh_)*.18)*(isS>.5?.55:.75);rc=mix(rc,mc*.95,mud);rn=mix(rn,mh.xyz,mud*.8);rc*=1.-.16*smoothstep(.55,.0,abs(abs(dr+1.5)-.75))*(1.-isS);
vec3 d=mix(base,rc,inR);dN=mix(dN,rn,inR);float m=n1.r*.62+n2.g*.24+.10*smoothstep(-.5,.1,-abs(dr+.35))+.06*(1.-rh_);float wet=smoothstep(.668,.700,m)*max(inR,ea*.8),damp=smoothstep(.44,.60,m)*max(inR,ea);if(sog>.5){/* weeks of rain: everything is soaked, and every low place shines */float lo=smoothstep(.62,.30,mh.a*.6+n2.g*.4);d=mix(d,mc*vec3(1.02,.92,.78),.55);damp=max(damp,.72+.28*n1.r);float fl=smoothstep(.955,.995,normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz).y);wet=max(wet*fl,smoothstep(.50,.92,lo*.62+n2.b*.42)*.70*fl);}d*=mix(1.,.52,max(damp,wet));
vec3 a=dN*2.-1.;a.xy*=(1.-wet*.97)*1.1/(1.+length(VERTEX)*.035);vec3 wn=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz),wN=normalize(vec3(wn.x+a.x,wn.y,wn.z-a.y));NORMAL=normalize((VIEW_MATRIX*vec4(wN,0.)).xyz);ALBEDO=d;ROUGHNESS=mix(mix(.94,.58,damp),.05,wet);SPECULAR=.45;float ao;vec3 em;daylight(vW,wN,CAMERA_POSITION_WORLD,d,0.,ao,em);AO=ao;EMISSION=em;}
