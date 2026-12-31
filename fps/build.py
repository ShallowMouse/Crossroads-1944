s=open('/home/claude/game/index.html').read()
def seg(a,b):
    i=s.index(a);return s[i:s.index(b,i)]
def rep(t,a,b,n=1):
    assert t.count(a)==n,(t.count(a),a[:80]);return t.replace(a,b)
D='/home/claude/fps/'
imp="import * as T from 'three';\n"
util=seg("const $=i=>","/* ---------- settings")
settings="""/* a first guess at picture quality from the name of the graphics card; the player can change it */
const GPUN=(()=>{try{const g=document.createElement('canvas').getContext('webgl2',{powerPreference:'high-performance'}),e=g.getExtension('WEBGL_debug_renderer_info'),n=String(g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER));g.getExtension('WEBGL_lose_context')?.loseContext();return n}catch(e){return''}})();
const GPU0=/RTX\\s*(A?[2-9]\\d{3}|PRO)|RX\\s*(6[6-9]|7[6-9]|9)\\d{2}|M[1-5] (Pro|Max|Ultra)/i.test(GPUN)?'Ultra':/NVIDIA|GeForce|GTX|Radeon RX|Arc|Apple/i.test(GPUN)?'High':/Intel|Vega|Radeon|Adreno|Mali/i.test(GPUN)?'Medium':'High';
const mod=(a,n)=>((a%n)+n)%n;
/* every file is checked for a newer copy, and tried three times before giving up */
async function load_(u,mode){let e_;for(let i=0;i<3;i++){try{const r=await fetch(u,{cache:i?'reload':mode||'no-cache'});if(r.ok)return r;e_=new Error(u+' answered '+r.status)}catch(e){e_=new Error(u+': '+(e&&e.message||e))}await new Promise(r=>setTimeout(r,250*(i+1)))}throw e_}
const S={look:'My own eyes',grain:'On',shutter:'1/125',film:'Colour',quality:touch?'Medium':GPU0,ups:'Auto',sound:'On',level:'Normal',sens:'1x',assist:'On',blood:'Full',voice:'On',subs:'Off',arm:'Rifle',aids:touch?'On':'Off'};
try{Object.assign(S,JSON.parse(localStorage.cr44s||'{}'));if(S.arm=='BAR')S.arm='Rifle'}catch(e){}
const save=()=>{try{localStorage.cr44s=JSON.stringify(S)}catch(e){}};
const OPT={look:['My own eyes','Film camera'],grain:['On','Off'],shutter:['1/60','1/125','1/500'],film:['Colour','Black and white'],quality:['Low','Medium','High','Ultra'],ups:['Auto','Off','Quality','Balanced','Performance'],sound:['On','Off'],level:['Easy','Normal','Hard'],sens:['0.5x','1x','1.5x','2x'],assist:['On','Off'],blood:['Full','Reduced','Off'],voice:['On','Fewer cries','Off'],subs:['Off','On'],arm:['Rifle','Carbine','Thompson'],aids:['Off','On']};
"""
EYE="""/* what a person standing there would see: no lens, no film stock, just light on the eye */
vec3 seen(vec3 x){/* neutral shoulder that keeps hue, after the AgX idea */const mat3 I=mat3(.8566,.1373,.1119,.0951,.7612,.0768,.0483,.1014,.8113),O=mat3(1.1271,-.1413,-.1413,-.1106,1.1578,-.1106,-.0165,-.0165,1.2519);x=I*max(x,1e-5);x=clamp((log2(x)+10.2)/14.6,0.,1.);vec3 a=x*x,b=a*a;x=15.5*b*a-40.14*b*x+31.96*b-6.868*a*x+.4298*a+.1191*x-.00232;return pow(max(O*x,0.),vec3(1.));}
void eyes(){vec2 c=v-.5;float r2=dot(c,c);vec2 e=1./res;vec3 x=texture2D(tC,v).rgb,n=texture2D(tC,v+vec2(e.x,0.)).rgb+texture2D(tC,v-vec2(e.x,0.)).rgb+texture2D(tC,v+vec2(0.,e.y)).rgb+texture2D(tC,v-vec2(0.,e.y)).rgb;x=max(x+clamp((x-n*.25)*.40,-.08,.08)*min(vec3(1.),x+.2),0.);
x+=texture2D(tB,v).rgb*.035+texture2D(tB2,v).rgb*.045;x*=1.80*expo*clamp(pow(.115/max(texture2D(tE,vec2(.5)).r,.004),.74),.45,9.);x=seen(x);float l=dot(x,vec3(.3,.59,.11));/* colour fades as the light goes, the way it does to a real eye */x=mix(vec3(l),x,mix(.70,1.14,smoothstep(.015,.22,l)));x=clamp(x,0.,1.);x=mix(x,x*x*(3.-2.*x),.30);
x=mix(x,vec3(l)*mix(vec3(1.),vec3(1.1,.62,.5),smoothstep(.1,.45,r2)),hurt*.6);x*=1.-hurt*smoothstep(.12,.5,r2)*.7;x*=1.-sp*smoothstep(.08,.45,r2)*.55;x*=1.-dn;x+=(h(gl_FragCoord.xy)-.5)/255.;gl_FragColor=vec4(clamp(x,0.,1.),1.);}
void main(){if(eye>.5){eyes();return;}float ft=floor(t*24.);"""
PCSS="""
	/* contact-hardening shadow: sharp where the caster touches, soft further away */
	float rn=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+shadowRadius*.381966)*6.2832;vec2 tx=vec2(1.)/shadowMapSize;float K=shadowMapSize.x/2048.;float bk=0.,bn=0.;
	for(int i=0;i<8;i++){float r=sqrt((float(i)+.5)/8.),a=float(i)*2.39996+rn;float d=unpackRGBAToDepth(texture2D(shadowMap,shadowCoord.xy+vec2(cos(a),sin(a))*r*tx*11.*K));if(d<shadowCoord.z-.0002){bk+=d;bn++;}}
	if(bn<.5)shadow=1.;else{float pr=clamp((shadowCoord.z-bk/bn)*259.*.022/72.*shadowMapSize.x,.8,13.*K);shadow=0.;for(int i=0;i<14;i++){float r=sqrt((float(i)+.5)/14.),a=float(i)*2.39996+rn*1.7;shadow+=texture2DCompare(shadowMap,shadowCoord.xy+vec2(cos(a),sin(a))*r*tx*pr,shadowCoord.z);}shadow/=14.;}
"""
rend=seg("/* ---------- renderer ---------- */","/* ---------- track ---------- */")
geo=seg("/* ---------- geometry helpers ---------- */","/* ---------- road ---------- */")
q=seg("const quadCam=","/* ---------- geometry helpers")
q=rep(q,"vec3(.86,.74,.60),vec3(.16,.34,.66)","vec3(.80,.72,.62),vec3(.24,.38,.60)")
q=rep(q,"smoothstep(.47,.70,n)","smoothstep(.40,.66,n)")
q=rep(q,"vec3(.42,.43,.52),vec3(1.5,1.22,.95)","vec3(.36,.38,.45),vec3(1.3,1.08,.86)")
q=rep(q,"new T.Color(.30,.27,.17)","new T.Color(.24,.20,.15)")
q=rep(q,"scene.environmentIntensity=.95","scene.environmentIntensity=.80")
tree=seg("const cutTex=","const trunkM=")
tree=rep(tree,"side:T.DoubleSide,vertexColors:true","side:T.DoubleSide,vertexColors:true")
tree=rep(tree,"canTex(256,256" if "canTex(256,256" in tree else "cutTex(256,256,d,(g)=>{for(let i=0;i<n;i++)","cutTex(512,512,d,(g)=>{g.scale(2,2);for(let i=0;i<n*1.05;i++)")
tree=rep(tree,"g.ellipse(0,0,l,","g.ellipse(0,0,l*.55,")
tree=rep(tree,"l*.2,0,0,7);g.fill()","l*.62,0,0,7);g.fill();g.fillStyle=`rgba(255,255,210,.10)`;g.beginPath();g.ellipse(0,-l*.05,l*.4,l*.07,0,0,7);g.fill()".replace("l*.62","l*.24"))
smoke=seg("/* ---------- smoke ---------- */","function emit(")
smoke=rep(smoke,"float d=smoothstep(1.,.1,r+(.5-n)*1.5+(.5-n2)*.7);","float d=smoothstep(1.,-.1,r+(.5-n)*1.7+(.5-n2)*.8)*smoothstep(1.,.1,r)*.95;")
smoke=rep(smoke,"touch?220:340","touch?300:900")
smoke=rep(smoke,"(p.vx-.7)*f+.7","(p.vx-.45)*f+.45")
smoke=rep(smoke,"nf:{value:new T.Vector2()}}","nf:{value:new T.Vector2()},fl:{value:V()},fi:{value:0}}")
smoke=rep(smoke,"uniform vec3 sv;uniform vec2 sr,nf;","uniform vec3 sv,fl;uniform float fi;uniform vec2 sr,nf;varying vec3 vP;")
smoke=rep(smoke,"varying float z;void main(){q=uv*2.-1.;","varying float z;varying vec3 vP;void main(){q=uv*2.-1.;")
smoke=rep(smoke,"z=-p.z;gl_Position","z=-p.z;vP=p.xyz;gl_Position")
smoke=rep(smoke,"gl_FragColor=vec4(c.rgb*L,a);}","""vec3 col;if(c.r>2.){/* flame: hottest where it is thickest, ragged and red at the edge */float ht=clamp(d*1.15+(n2-.5)*1.1+(n-.5)*.8,0.,1.);col=mix(vec3(.42,.035,.004),vec3(2.6,.62,.07),smoothstep(.12,.55,ht));col=mix(col,vec3(6.5,3.2,.85),smoothstep(.58,.95,ht));col*=c.r/13.;a*=smoothstep(.02,.30,ht);}else{vec3 dl=fl-vP;L+=vec3(1.,.56,.24)*fi*.055/(1.+dot(dl,dl)*.55)*(.45+.55*max(dot(nn,normalize(dl)),0.));col=c.rgb*L*.55;}gl_FragColor=vec4(col,a);}""")
film=seg("/* ---------- film pipeline ---------- */","let RTs={}")
film=rep(film,"new T.PerspectiveCamera(50,1,.15,3200)","new T.PerspectiveCamera(50,1,.045,900)")
film=rep(film,"for(int i=0;i<SMP;i++){float t=","j=fract(j+fr*.381966);for(int i=0;i<SMP;i++){float t=")
film=rep(film,"touch?10:16}});\nconst giB","touch?10:20}});\nconst giB")
film=rep(film,"/* lighting composite","""/* sunlight shafts: march each view ray through the shadow map */
const voM=pass('#include <packing>\\n'+depthG+`uniform sampler2D sm,nt;uniform mat4 cW,sM;uniform float tm,fr;float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){vec3 p=vp(v);float d=min(length(p),58.);vec3 o=cW[3].xyz,r=normalize(mat3(cW)*p);float j=fract(ign(gl_FragCoord.xy)+fr*.381966),a=0.,st=d/float(VST);for(int i=0;i<VST;i++){float t=(float(i)+j)*st;vec3 w=o+r*t;vec4 s=sM*vec4(w,1.);s.xy+=(vec2(fract(j*7.13+float(i)*.618),fract(j*3.71+float(i)*.367))-.5)*.010;float l=1.;if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.&&s.z<1.)l=step(s.z-.0008,unpackRGBAToDepth(texture2D(sm,s.xy)));
float n=texture2D(nt,w.xz*.018+vec2(tm*.004,w.y*.03)).r;a+=l*st*(.35+1.5*smoothstep(.35,.7,n))*exp(-max(w.y,0.)*.10);}gl_FragColor=vec4(a*.02,0.,0.,1.);}`,u({tD:null,iP:new T.Matrix4(),sm:null,nt:noiseT,cW:new T.Matrix4(),sM:new T.Matrix4(),tm:0,fr:0}),{defines:{VST:touch?9:22}});
/* lighting composite""")
film=rep(film,"uniform sampler2D tC,tA,tG,sky,nt;","uniform sampler2D tC,tA,tG,tV,sky,nt;")
film=rep(film,"tG:null,sky:skyRT","tG:null,tV:null,sky:skyRT")
film=rep(film,"if(d>=1.){gl_FragColor=vec4(col,3000.);return;}\nvec3 p=vp(v);","vec3 p=vp(v);float vo=texture2D(tV,v).r;vec3 vr=normalize(mat3(cW)*p);float vs=max(dot(vr,sun),0.);vec3 vol=vec3(1.20,.98,.74)*vo*(.018+.20*pow(vs,5.)+0.6*pow(vs,24.));\nif(d>=1.){gl_FragColor=vec4(col*.94+vol,3000.);return;}\n")
film=rep(film,"max(dist-12.,0.)*.00062","max(dist-14.,0.)*.00085")
film=rep(film,"vec3(.50,.58,.68),vec3(1.25,.92,.62)","vec3(.40,.50,.62),vec3(1.05,.90,.72)")
film=rep(film,"col=mix(col,fc,f*.88);","col=mix(col,fc,f*.88)+vol;")
film=rep(film,"float dc=length(vp(v)),k=coc(dc),","float dc=length(vp(v)),k=c.a<0.?min(coc(dc)*.35,.0035):coc(dc),")
film=rep(film,"uniform float t,mono,cur,expo;","uniform float t,mono,cur,expo,hurt,dn,sp,gr;")
film=rep(film,"mono:0,cur:-1,expo:.92","mono:0,cur:-1,expo:1.0,hurt:0,dn:0,sp:0,gr:0")
film=rep(film,"uniform float t,mono,cur,expo,hurt,dn,sp,gr;","uniform float t,mono,cur,expo,hurt,dn,sp,gr,eye,gn;")
film=rep(film,"hurt:0,dn:0,sp:0,gr:0","hurt:0,dn:0,sp:0,gr:0,eye:1,gn:1")
film=rep(film,"float am=mix(.050,.085,mono)","float am=gn*mix(.050,.085,mono)")
film=rep(film,"void main(){float ft=floor(t*24.);",EYE)
film=rep(film,"float e=cur<0.","x=mix(x,vec3(l)*vec3(1.,.96,.90),.20);x=mix(x,vec3(dot(x,vec3(.33)))*mix(vec3(1.),vec3(1.15,.55,.42),smoothstep(.08,.45,r2)),hurt*.75);x*=1.-hurt*smoothstep(.1,.5,r2)*.75;x=clamp(x,0.,1.);x=mix(x,x*x*(3.-2.*x),.42);x*=mix(vec3(.93,1.,1.07),vec3(1.02,1.,.97),smoothstep(.1,.6,l));x=mix(x,vec3(dot(x,vec3(.33))),sp*.45);x*=1.-sp*smoothstep(.05,.42,r2)*.85;if(gr>.01){vec2 a=v*vec2(res.x/res.y,1.);float n=texture2D(nt,a*.9).r*.55+texture2D(nt,a*4.1).a*.45,m=smoothstep(.66-.05*gr,.76-.05*gr,n)*smoothstep(.02,.32,r2);x=mix(x,x*vec3(.42,.35,.27)+vec3(.03,.025,.018),m*min(1.,gr*1.6)*.7);}x*=1.-dn;\nfloat e=cur<0.")
film=rep(film,"/* focal-plane shutter","""/* temporal resolve: follow each point back to where it was, keep what still agrees */
const taM=pass(depthG+`uniform sampler2D tC,tH;uniform mat4 cW,cv,rp[7];uniform vec2 px,jt;uniform float k;
vec3 Y(vec3 c){c=c/(1.+max(c.r,max(c.g,c.b)));return vec3(dot(c,vec3(.25,.5,.25)),c.r-c.b,-.25*c.r+.5*c.g-.25*c.b);}
vec3 iY(vec3 y){float t=y.x-y.z;vec3 c=vec3(t+y.y*.5,y.x+y.z,t-y.y*.5);c=max(c,0.);return c/max(1.-max(c.r,max(c.g,c.b)),.004);}
void main(){vec2 u0=v+jt,uc=(floor(u0/px)+.5)*px;vec4 c=k>.9?texture2D(tC,u0):texture2D(tC,uc);vec3 m=vec3(0.),s=vec3(0.);float dm=2.;vec2 o=vec2(0.);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){vec2 q=vec2(i,j)*px;vec3 y=Y(texture2D(tC,uc+q).rgb);m+=y;s+=y*y;float d=texture2D(tD,uc+q).r;if(d<dm){dm=d;o=q;}}m/=9.;s=sqrt(max(s/9.-m*m,0.));
vec3 p=vp(uc+o);vec4 w=cW*vec4(p,1.);float tag=texture2D(tC,uc+o).a;vec4 a=cv*w,b=(tag<0.?rp[1]:rp[0])*w;vec2 vel=a.xy/a.w*.5-b.xy/b.w*.5,h=v-vel;vec3 cy=Y(c.rgb);vec2 dq=(u0-uc)/px;float kk=k>.9?1.:clamp(k*1.7*exp(-dot(dq,dq)*3.2),.012,1.);if(h.x<0.||h.x>1.||h.y<0.||h.y>1.||b.w<.02)kk=1.;
vec3 hy=Y(texture2D(tH,h).rgb),e=s*1.15+.002;hy=clamp(hy,m-e,m+e);kk=max(kk,min(.35,length(vel/px)*.012));gl_FragColor=vec4(iY(mix(hy,cy,kk)),c.a);}`,{...u({tD:null,tC:null,tH:null,iP:new T.Matrix4(),cW:new T.Matrix4(),cv:new T.Matrix4(),px:new T.Vector2(),jt:new T.Vector2(),k:1}),rp:{value:null}});
const adM=pass(`uniform sampler2D tC,tP;uniform float k;void main(){float s=0.,w=0.;for(int i=0;i<7;i++)for(int j=0;j<5;j++){vec2 q=(vec2(i,j)+.5)/vec2(7.,5.);float g=1.-.6*length(q-.5);s+=log(dot(texture2D(tC,q).rgb,vec3(.25,.6,.15))+.02)*g;w+=g;}float a=exp(s/w);gl_FragColor=vec4(mix(texture2D(tP,vec2(.5)).r,a,k));}`,u({tC:null,tP:null,k:1}));
/* focal-plane shutter""")
film=rep(film,"rp:{value:reproj}}","rp:{value:taM.uniforms.rp.value=reproj}}")
film=rep(film,"uniform sampler2D tC,tB,tB2,nt;","uniform sampler2D tC,tB,tB2,nt,tE;")
film=rep(film,"tB2:null,nt:noiseT","tB2:null,tE:null,nt:noiseT")
film=rep(film,"vec3 b=texture2D(tB,q).rgb","{vec2 e=1./res;vec3 n=texture2D(tC,q+vec2(e.x,0.)).rgb+texture2D(tC,q-vec2(e.x,0.)).rgb+texture2D(tC,q+vec2(0.,e.y)).rgb+texture2D(tC,q-vec2(0.,e.y)).rgb;x=max(x+clamp((x-n*.25)*.55,-.12,.12)*min(vec3(1.),x+.2),0.);}vec3 b=texture2D(tB,q).rgb")
film=rep(film,"x*=expo*(1.-r2*.95);","x*=expo*(1.-r2*.95)*clamp(pow(.115/max(texture2D(tE,vec2(.5)).r,.01),.50),.50,1.7);")
q=rep(q,"blit(pass(`uniform sampler2D nt;uniform vec3 sun;","const skyP=pass(`uniform sampler2D nt;uniform vec3 sun;")
q=rep(q,"{nt:{value:noiseT},sun:{value:SUN}}),skyRT);","{nt:{value:noiseT},sun:{value:SUN}});blit(skyP,skyRT);")
a0=q.index("const skyP=pass(");a1=q.index("blit(skyP,skyRT);",a0)
q=q[:a0]+"""/* a photographed morning sky (Poly Haven, CC0), turned and stretched so its sun stands where ours does; the sun's own disc is drawn on top */
const skyT=await(async()=>{const b=await createImageBitmap(await(await load_('a/sky.jpg')).blob(),{imageOrientation:'flipY',colorSpaceConversion:'none'}),c=document.createElement('canvas');c.width=b.width;c.height=b.height;const g=c.getContext('2d');g.drawImage(b,0,0);const t=new T.DataTexture(new Uint8Array(g.getImageData(0,0,c.width,c.height).data.buffer),c.width,c.height);t.wrapS=T.RepeatWrapping;t.minFilter=t.magFilter=T.LinearFilter;t.needsUpdate=true;return t})();
const skyP=pass(`uniform sampler2D st;uniform vec3 sun;uniform float env;void main(){float a=(v.x-.5)*6.2831853,e=(v.y-.5)*3.14159265;vec3 d=vec3(cos(e)*sin(a),sin(e),cos(e)*cos(a));float s=max(dot(d,sun),0.);
float se=asin(sun.y),k=.5097,ee=e<se?e*k/se:k+(e-se)*(1.5708-k)/(1.5708-se);float u=v.x-(atan(sun.x,sun.z)/6.2831853+.5)+.86323;ee=max(ee,.004);vec3 x=texture2D(st,vec2(u,1.-(1.5708-ee)/(1.5708*1.0391))).rgb;x=x*x*3.;
x+=vec3(1.,.86,.66)*(pow(s,900.)*7.+pow(s,90.)*.8);x*=mix(vec3(1.),vec3(1.12,1.,.86),smoothstep(.5,.0,e)*.6);
if(env>.5){float l=dot(x,vec3(.25,.6,.15));x=mix(vec3(l)*vec3(1.04,1.,.95),x,.42)*1.5;}x=mix(x,vec3(.40,.42,.42),smoothstep(0.,-.08,d.y));gl_FragColor=vec4(x,1.);}`,{env:{value:0},st:{value:skyT},sun:{value:SUN}});"""+q[a1:]
i=q.index("{ /* ambient light probe");q=q[:i]+"""const envS=new T.Scene(),envG=new T.Mesh(new T.SphereGeometry(9,32,16,0,PI*2,PI*.52,PI*.48),new T.MeshBasicMaterial({color:new T.Color(.24,.20,.15),side:T.BackSide}));envS.add(dome.clone(),envG);const pmG=new T.PMREMGenerator(ren);let envT=null;scene.environmentIntensity=.80;
function bakeSky(){const a=ren.getRenderTarget();skyP.uniforms.env.value=1;blit(skyP,skyRT);if(VISB)BNC.set(.36,.33,.27).multiplyScalar(.35+1.9*max(0,SUN.y));envG.material.color.setRGB(.13+.16*SUN.y,.11+.13*SUN.y,.09+.09*SUN.y);const n=pmG.fromScene(envS,0,.1,50);scene.environment=n.texture;if(envT)envT.dispose();envT=n;skyP.uniforms.env.value=0;blit(skyP,skyRT);ren.setRenderTarget(a)}bakeSky();
"""
w=open(D+'world.js').read();w=rep(w,"/*QUAD*/",q)
w2=rep(open(D+'world2.js').read(),"/*TREEFN*/",tree)
rend+="""\n{const K="shadowmap_pars_fragment",s=T.ShaderChunk[K],i=s.indexOf("#elif defined( SHADOWMAP_TYPE_PCF_SOFT )"),j=s.indexOf("#elif defined( SHADOWMAP_TYPE_VSM )",i);if(i>0&&j>i)T.ShaderChunk[K]=s.slice(0,i)+"#elif defined( SHADOWMAP_TYPE_PCF_SOFT )\\n"+`"""+PCSS+"""`+s.slice(j);else console.log("shadow patch missed")}\n"""
js=imp+util+settings+rend+geo.replace("/* ---------- geometry helpers ---------- */","/* ---------- geometry helpers ---------- */")
# scene must exist before helpers' use, helpers before the world
light,rest=w.split("/* ---------- ground shape ---------- */",1+0) if 0 else (w[:w.index("/* ---------- ground shape")],w[w.index("/* ---------- ground shape"):])
rend+="""\n{const K="shadowmap_pars_fragment",s=T.ShaderChunk[K],i=s.indexOf("#elif defined( SHADOWMAP_TYPE_PCF_SOFT )"),j=s.indexOf("#elif defined( SHADOWMAP_TYPE_VSM )",i);if(i>0&&j>i)T.ShaderChunk[K]=s.slice(0,i)+"#elif defined( SHADOWMAP_TYPE_PCF_SOFT )\\n"+`"""+PCSS+"""`+s.slice(j);else console.log("shadow patch missed")}\n"""
geo=rep(geo,"o.frustumCulled=false;scene.add(o);return o}","o.frustumCulled=false;scene.add(list.length>150?culled(o):o);return o}")
geo+="""
/* large sets of copies are kept whole, and only the squares in view, or near enough to throw a shadow into it, are sent to the graphics card */
const CULL=[];function culled(m,o={}){const c=o.cell||12,n=m.base??m.count,a=m.instanceMatrix.array,K=new Map();if(!m.instanceColor)m.instanceColor=null;m.geometry.computeBoundingSphere();const br=m.geometry.boundingSphere.radius+m.geometry.boundingSphere.center.length();
 for(let i=0;i<n;i++){const q=i*16,x=a[q+12],z=a[q+14],k=floor(x/c)*4096+floor(z/c);let e=K.get(k);if(!e)K.set(k,e={x:(floor(x/c)+.5)*c,z:(floor(z/c)+.5)*c,y0:1e9,y1:-1e9,r:0,l:[],on:false});const s=max(hypot(a[q],a[q+1],a[q+2]),hypot(a[q+4],a[q+5],a[q+6]),hypot(a[q+8],a[q+9],a[q+10]));e.y0=min(e.y0,a[q+13]);e.y1=max(e.y1,a[q+13]);e.r=max(e.r,s*br);e.l.push(i)}
 const d=new T.InstancedMesh(m.geometry,m.material,m.instanceMatrix.count);d.castShadow=m.castShadow;d.receiveShadow=m.receiveShadow;d.frustumCulled=false;d.layers.mask=m.layers.mask;if(m.instanceColor)d.instanceColor=new T.InstancedBufferAttribute(new Float32Array(m.instanceColor.array.length),3);d.instanceMatrix.setUsage(T.DynamicDrawUsage);
 CULL.push({m,d,n,o,cells:[...K.values()].map(e=>{e.y=(e.y0+e.y1)/2;e.R=hypot(c*.7072,(e.y1-e.y0)/2)+e.r;e.l=Int32Array.from(e.l);return e}),v:-1,cv:-1,cnt:-1});return d}
const cuF=new T.Frustum(),cuM=new T.Matrix4(),cuS=new T.Sphere();
function cull(cam,sunv,ctr,half){cuF.setFromProjectionMatrix(cuM.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));const rx=sunv.z,rz=-sunv.x,rl=hypot(rx,rz)||1,ux=-sunv.y*sunv.x/rl,uz=-sunv.y*sunv.z/rl,uy=rl,cx=cam.position.x,cz=cam.position.z;
 for(const c of CULL){let ch=false;const sh=c.m.castShadow,lo=c.o.near?.()??0,hi=c.o.far?.()??1e9;for(const e of c.cells){cuS.center.set(e.x,e.y,e.z);cuS.radius=e.R;let v=cuF.intersectsSphere(cuS);if(!v&&sh){const dx=e.x-ctr.x,dy=e.y-ctr.y,dz=e.z-ctr.z;v=abs((dx*rx+dz*rz)/rl)<half+e.R&&abs(dx*ux+dy*uy+dz*uz)<half+e.R}if(v&&(lo||hi<1e9)){const q=hypot(e.x-cx,e.z-cz);v=q>=lo&&q<hi}if(v!==e.on){e.on=v;ch=true}}
  const M=c.m.instanceMatrix,C=c.m.instanceColor,cnt=c.m.count;if(!ch&&M.version===c.v&&(!C||C.version===c.cv)&&cnt===c.cnt)continue;c.v=M.version;if(C)c.cv=C.version;c.cnt=cnt;const a=M.array,b=c.d.instanceMatrix.array,p=C&&C.array,q=C&&c.d.instanceColor.array;let k=0;const put=i=>{const s=i*16;if(a[s]===0&&a[s+5]===0&&a[s+10]===0)return;const t=k*16;for(let j=0;j<16;j++)b[t+j]=a[s+j];if(p){q[k*3]=p[i*3];q[k*3+1]=p[i*3+1];q[k*3+2]=p[i*3+2]}k++};
  for(const e of c.cells)if(e.on)for(const i of e.l)if(i<cnt)put(i);for(let i=c.n;i<cnt;i++)put(i);c.d.count=k;c.d.visible=k>0;const I=c.d.instanceMatrix;I.clearUpdateRanges();I.addUpdateRange(0,k*16);I.needsUpdate=true;if(p){const J=c.d.instanceColor;J.clearUpdateRanges();J.addUpdateRange(0,k*3);J.needsUpdate=true}}}
"""
rend+="""
/* baked light: for every half metre of the town, how much open sky there is and in which direction (traced offline against the whole town). Shade is lit by the sky it can really see, plus light thrown back by the ground */
const VISB=await(async()=>{try{const r=await load_('a/vis.bin');if(!r.ok)throw 0;const b=await r.arrayBuffer(),h=new Float32Array(b,0,8),t=new T.Data3DTexture(new Uint8Array(b,32),h[0],h[1],h[2]);t.format=T.RGBAFormat;t.minFilter=t.magFilter=T.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;return{t,o:new T.Vector4(h[3],h[4],1/(h[0]*h[5]),1/(h[2]*h[5])),k:h[6],ny:h[1]}}catch(e){console.warn('no baked light');return null}})();
const BNC=new T.Vector3(.27,.245,.20);
if(VISB){const L=T.ShaderLib.physical,U=T.ShaderLib.standard.uniforms;for(const u of[U,L.uniforms]){u.visT={value:VISB.t};u.visO={value:VISB.o};u.visB={value:BNC};u.visH={value:null}}
 L.fragmentShader=L.fragmentShader.replace('void main() {',`uniform highp sampler3D visT;uniform vec4 visO;uniform vec3 visB;uniform highp sampler2D visH;
vec4 visAt(vec3 p,vec3 n){vec3 q=p+n*.38;vec2 g=(q.xz-visO.xy);float h=q.y-texture2D(visH,(g)*vec2(${(1/216).toFixed(8)},${(1/286).toFixed(8)})).r;vec3 c=vec3(g.x*visO.z,(sqrt(clamp(h,0.,24.))*${VISB.k.toFixed(4)}+.5)/${VISB.ny.toFixed(1)},g.y*visO.w);if(c.x<.004||c.x>.996||c.z<.004||c.z>.996)return vec4(.5,0.,.5,0.);vec4 v=texture(visT,c);return vec4(v.x,v.yzw*2.-1.);}
float visN(vec4 v,vec3 n){return clamp((v.x+dot(v.yzw,n))/(.5+.5*n.y+.06),0.,1.);}
void main() {`).replace('#include <lights_fragment_maps>',`#include <lights_fragment_maps>
{vec3 wN=inverseTransformDirection(normal,viewMatrix),wP=cameraPosition+inverseTransformDirection(-vViewPosition,viewMatrix)*length(vViewPosition);vec3 gN=normalize(cross(dFdx(wP),dFdy(wP)));if(dot(gN,cameraPosition-wP)<0.)gN=-gN;vec4 vs_=visAt(wP,gN);float a=visN(vs_,wN);
#if defined( USE_ENVMAP )
iblIrradiance=iblIrradiance*a*a*(1.6-.6*a)+visB*(1.-a)*(1.-a*.75)*(.55+1.6*vs_.x);
#ifdef STANDARD
radiance*=visN(vs_,reflect(normalize(wP-cameraPosition),wN));
#endif
#endif
}`)}
"""
js=imp+util+settings+rend+light+geo+open(D+'assets.js').read()+rest+w2+open(D+'nav.js').read()+open(D+'actors.js').read()+smoke+film+open(D+'game.js').read().replace('/* ---------- effects ---------- */',open(D+'steam.js').read()+'/* ---------- effects ---------- */',1)
html=open(D+'head.html').read()+js+"\n</script>\n</body>\n</html>\n"
open(D+'index.html','w').write(html);open('/tmp/chk.mjs','w').write(js);print(len(html))
