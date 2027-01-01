shader_type spatial;
render_mode cull_back;
#include "c.gdshaderinc"
uniform sampler2D clT: filter_linear_mipmap, repeat_enable;
uniform sampler2D sC: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sN: filter_linear_mipmap_anisotropic, repeat_enable;
uniform float WS=9.;uniform int scan=0;uniform float sk=1.;uniform vec3 sm=vec3(1.);uniform float sa=1.;uniform float sd=0.;uniform bool loc=false;uniform int only=-1;uniform int fr=0;uniform float glow=0.;
varying float vI;varying vec3 vO;varying vec3 vRN;varying vec3 vSW;varying vec3 vSN;
void vertex(){vI=UV2.x;vO=VERTEX;vRN=NORMAL;vec3 s=max(vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz)),vec3(1e-6));if(loc){vSW=VERTEX*s+fract(MODEL_MATRIX[3].xyz*3.7)*5.;vSN=NORMAL;}else{vSW=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;vSN=mat3(MODEL_MATRIX)*(NORMAL/(s*s));}}
void fragment(){vec3 vc=COLOR.rgb*COLOR.rgb,d=vc;int mI=int(vI+.5);vec3 an=abs(vRN);vec2 dU=an.x>an.y&&an.x>an.z?vO.zy:an.y>an.z?vO.xz:vO.xy;float dH=0.;
if(mI==0||mI==3){vec4 w=texture(clT,dU*(mI==0?9.:6.));float big=texture(g_nt,dU*3.1).r-.5;dH=w.a*.00042+big*.0016;d*=.80+.42*w.a;d*=1.+.30*(texture(g_nt,dU*1.7).g-.5);d=mix(d,vec3(.115,.085,.055)*(.7+.6*w.a),smoothstep(.50,.72,texture(g_nt,dU*1.1+3.).r)*.62);}
else if(mI==1){vec4 w=texture(g_nt,dU*21.);dH=(w.b*.6+w.a*.4)*.00022;d*=.90+.20*w.b;float gr=smoothstep(.52,.74,texture(g_nt,dU*6.).r*.6+texture(g_nt,dU*13.+2.).g*.4);d=mix(d,vec3(.125,.085,.055),gr*.42);}
else if(mI==2){vec4 w=texture(g_nt,dU*17.);dH=w.b*.00045+w.a*.0003;d*=.82+.36*w.a;}
else if(mI==4||mI==8){vec4 w=texture(g_nt,dU*WS);float ch=smoothstep(.66,.70,w.r*.7+w.a*.3);d=mix(d*(.86+.28*w.b),vec3(.12,.075,.045),ch*.55);dH=-ch*.0004+w.b*.00012;}
else if(mI==5){vec4 w=texture(g_nt,dU*9.);d*=.8+.4*w.r;}
float wrg=-1.,wme=-1.;float far=smoothstep(9.,4.,length(VERTEX));
if(mI==9){vec2 g=WS>5.5?vec2(vO.z,an.y>an.x?vO.x+.2:vO.y):(an.y>an.x&&an.y>an.z?vO.xz:dU);vec3 w=timber(g,floor(dot(vc,vec3(37.,91.,53.))*9.)*.137);d*=mix(1.22,.66,w.x*.75)*(.84+.34*w.z);d*=1.-.22*w.y;d*=mix(vec3(1.),vec3(1.10,.98,.84),w.z);
 float ed=smoothstep(55.,260.,edgeK(vRN,vO))*far;float nk=texture(g_nt,dU*7.+3.).r;d=mix(d,d*1.45+vec3(.035,.022,.010),ed*smoothstep(.40,.62,nk)*.65);float dent=smoothstep(.58,.92,texture(g_nt,dU*2.1+8.).r)*far;d*=1.-.22*dent;dH=-w.y*.00004-w.x*.000015-dent*.00018;wrg=mix(.40,.62,texture(g_nt,dU*2.1).g)+.10*w.y;}
else if(mI==5&&WS>5.5){/* blued or parkerised steel: a fine grey grain, oil, and bright metal on the corners */float l5=dot(vc,vec3(.33)),ed=smoothstep(70.,420.,edgeK(vRN,vO))*far,nk=texture(g_nt,dU*9.).r*.6+texture(g_nt,dU*31.).a*.4;float wr=ed*smoothstep(.38,.60,nk);float gr=texture(g_nt,vec2(dU.x*6.,dU.y*90.)).a;d*=.88+.22*gr;d=mix(d,vec3(.36,.35,.33),wr*.55);float sc=smoothstep(.70,.80,texture(g_nt,vec2(dU.x*5.+dU.y*13.,dU.y*130.)).b)*smoothstep(.50,.66,texture(g_nt,dU*3.7).r)*far;d=mix(d,vec3(.26,.255,.25),sc*.16);float ru=smoothstep(.66,.74,texture(g_nt,dU*2.7+5.).g);d=mix(d,vec3(.085,.045,.022),ru*.28*(1.-wr));
 wrg=mix(.50,.30,smoothstep(.06,.22,l5))+(gr-.5)*.10-.10*wr+.20*ru;wme=mix(.55,.92,max(smoothstep(.06,.22,l5),wr));dH=gr*.00001-sc*.00002;}
const float rA[10]={.94,.56,.50,.90,.66,.34,.10,.70,.80,.52};float rg=rA[clamp(mI,0,9)],hB=dH;if(mI==5){float l5=dot(vc,vec3(.33));rg=mix(.58,.30,smoothstep(.06,.22,l5))+(texture(g_nt,vO.zy*7.+vO.xx*5.).r-.5)*.16;}if(wrg>=0.)rg=wrg;
if(scan==1&&(only<0||mI==only)){vec3 wa=abs(vSN);vec2 u=(wa.y>wa.x&&wa.y>wa.z?vSW.xz:wa.x>wa.z?vSW.zy:vSW.xy)/sk;vec3 c=texture(sC,u).rgb/sm;d*=mix(vec3(1.),c,sa);hB+=(texture(sN,u).a-.5)*sd;rg=only>=0?mix(.62,.42,texture(g_nt,u*3.).r):mix(rg,.93,.7);}
if(fr==1){vec4 a=texture(g_nt,vec2(atan(vO.x,vO.z)*1.3,vO.y*.35));d=mix(d,d*vec3(.8,1.1,.6),smoothstep(.5,.7,a.g));rg=.95;}
else if(fr==2){vec4 b=texture(g_nt,vO.zy*.9+vO.xx*.7);float du=smoothstep(.9,.1,vO.y+(b.g-.5)*.8);d=mix(d*(.8+.4*b.r),vec3(.20,.150,.092),du*.7);}
else if(fr==3){vec4 a=texture(g_nt,vO.zy*.13+vO.xx*.09),b=texture(g_nt,vO.zy*.9+vO.xx*.7);if(mI==4){float l=dot(d,vec3(.33))/.21;d=mix(d,vec3(.075,.095,.045)*l,smoothstep(.500,.515,a.r)*.9);d=mix(d,vec3(.150,.066,.034)*l,smoothstep(.540,.555,a.g)*.8);}d*=.80+.40*b.r;float du=smoothstep(1.35,.25,vO.y+(b.g-.5)*.9);d=mix(d,vec3(.20,.150,.092),du*.7);}
float met=mI==5?mix(.30,.88,smoothstep(.06,.22,dot(vc,vec3(.33)))):0.;if(wme>=0.)met=wme;vec3 N=length(VERTEX)<14.?bmpN(NORMAL,VERTEX,hB):NORMAL;NORMAL=N;ALBEDO=d;ROUGHNESS=rg;METALLIC=met;SPECULAR=.45;vec3 wN=normalize((INV_VIEW_MATRIX*vec4(N,0.)).xyz),wP=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz;float ao;vec3 em;daylight(wP,wN,CAMERA_POSITION_WORLD,d,met,ao,em);AO=ao;EMISSION=em;}
