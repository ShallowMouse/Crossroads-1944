import re,shutil,os,subprocess
os.chdir('/home/claude');D='/home/claude/gdc/';subprocess.run(['python3','fps/build.py'],check=True,stdout=subprocess.DEVNULL)
s=open('/tmp/chk.mjs').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]);s=s.replace(a,b)
r("import * as T from 'three';","import * as T from 'three';import './shim.mjs';import{Bridge,StubRen,NT,CTX}from'./bridge.mjs';import{send}from'./net.mjs';")
r("lprog=t=>{const g=$('go');if(g&&g.disabled)g.textContent=t}","lprog=t=>{send(7,t)}");r("new T.WebGLRenderer(","new StubRen(");r("new T.PMREMGenerator(ren)","{fromScene:()=>({texture:null,dispose(){}})}")
i=s.index("async function tex(n,rep=1){");j=s.index("TXS[n]={c:set(ct,true),n:nt}}",i)+len("TXS[n]={c:set(ct,true),n:nt}}");s=s[:i]+"async function tex(n){TXS[n]={c:NT(n+'_c',1),n:NT(n+'_n')}}"+s[j:]
i=s.index("const skyT=await(async()=>");j=s.index("return t})();",i)+len("return t})();");s=s[:i]+"const skyT=NT('sky');"+s[j:]
def fn(a,new):
    global s
    i=s.index(a);j=s.index('\n',i);s=s[:i]+new+s[j:]
fn("const imgT=async n=>{","const imgT=async n=>NT(n.split('.')[0],1);");fn("const jpgT=async n=>{","const jpgT=async n=>NT(n.split('.')[0],1);")
i=s.index("['leaf_oak_n.jpg','leaf_hed_n.jpg'].map(");j=s.index("return t}));",i)+len("return t}));");s=s[:i]+"['leaf_oak_n','leaf_hed_n'].map(n=>NT(n)));"+s[j:]
i=s.index("{const PT=async(n,s)=>{");j=s.index("return t},LP={}",i);s=s[:i]+"{const PT=async(n,s)=>{return NT(`p_${n}_${s}`,s=='c'?1:0)"+s[j+8:]
r("const t=fin(new T.DataTexture(d,w,h),true);t.wrapS=t.wrapT=T.ClampToEdgeWrapping;return t}","return CTX(d&&0)}");r("f(c.getContext('2d'),w,h);return fin(new T.CanvasTexture(c),true)}","f(c.getContext('2d'),w,h);return CTX()}")
# large sets stay whole: Godot does the sorting out of what is in view
i=s.index("const CULL=[];function culled(m,o={}){");j=s.index("\n",s.index("return d}",i));s=s[:i]+"const CULL=[];function culled(m,o={}){m.gdc=o;return m}"+s[j:]
i=s.index("function cull(cam,sunv,ctr,half){");j=s.index("/* ---------- models and textures made outside",i);s=s[:i]+"function cull(){}\n"+s[j:]
# trees: full crowns close by, light ones further off
r("if(a.length){inst(leafG(k+'L'),lf,a);inst(pgeo(k+'B').clone(),barkM,a)}","if(a.length){const D_=k=='bush'?24:34;inst(leafG(k+'L'),lf,a).gdc={cell:12,far:()=>D_};inst(leafG(k+'FL'),lf,a).gdc={cell:12,near:()=>D_};inst(pgeo(k+'B').clone(),barkM,a).gdc={cell:12}}")
r("({Low:0,Medium:9,High:14,Ultra:19}[S.quality])","({Low:6,Medium:13,High:22,Ultra:34}[S.quality])")
# what each material is, in words Godot understands
r("m.customProgramCacheKey=()=>k+frag+rel;return m}","m.gd={sh:'box',k,rel,frag};return m}");r("m.customProgramCacheKey=()=>'rig'+JSON.stringify(o);return m}","m.gd={sh:'rigid',o};return m}")
r("m.customProgramCacheKey=()=>'skin'+de+(m.defines?.MORPH??'');return m}","m.gd={sh:'skin',de};return m}");r("m.customProgramCacheKey=()=>'fol'+k+cut+gr+(nm?1:0);return m};","m.gd={sh:'foli',k:+k,cut,gr,nm};return m};")
r("m.customProgramCacheKey=()=>'w'+k+gr;return m};","m.gd={sh:'wind',k:+k,gr};return m};");r("const landM=std({roughness:.95});","const landM=std({roughness:.95});landM.gd={sh:'land',su:SU};")
r("const ID1={value:.55},vmat=o=>{const m=std(o);","const ID1={value:.55},vmat=o=>{const m=std(o);m.gd={sh:'vm'};")
r("glM.defines.GLASS='';","glM.gd={sh:'glass'};");s=s.replace("m.customProgramCacheKey=()=>'tuftcard'","m.gd={...m.gd,sh:'tuft'}")
for a in["m.instanceMatrix.array.set(m.home)","MESH[k].instanceMatrix.array.set(MESH[k].home)","bagsMesh.instanceMatrix.array.set(bagHome)"]:
    assert a in s,a;s=s.replace(a,a+";"+a.split('.instanceMatrix')[0]+"._full=1")
# the picture itself is Godot's; this only gathers what moved
i=s.index("function draw(dt){frameN++;");j=s.index("/* ---------- sound, all synthesised",i)
s=s[:i]+"""function draw(dt){frameN++;cam.updateMatrixWorld();cam.updateProjectionMatrix();placeVM();P.grit=max(0,(P.grit||0)-dt*.15);BRG.post={hurt:G.mode=='play'||G.mode=='dead'?clamp(max((55-P.hp)/55,P.pain*.30*(P.mor>0?.3:1))):0,sp:G.mode=='play'?P.sup*.8:0,gr:G.mode=='play'?P.grit:0,dn:G.mode=='dead'?ss(.6,2.6,G.deadT):0,ring:P.ring||0,ads:P.ads,focus,time:G.t,cut};BRG.meter(dt,cut);cut=false}
"""+s[j:]
r("lprog('Preparing graphics');try{ren.setRenderTarget(RTs.main);","lprog('Preparing graphics');try{throw 0;")
r("catch(e){console.warn('compile',e)}","catch(e){}")
s=s.replace("const G=window.G={","const G=window.G={",1)
r("requestAnimationFrame(t=>{last=t;loop(t);","const BRG=new Bridge({T,G,S,scene,cam,SUN,sun,flashL,fireL,BNC,VMg,smk,P,FM,skT,ROWT,hTx,VISB,noiseT,CLT,smU,cast,castAll,RES,H,OPT,sync,save,size,WEP,keys,aids,nades,lots});G.BRG=BRG;\nrequestAnimationFrame(t=>{last=t;loop(t);")
s=s.replace("import('./a/","import('./a/")
# spoken orders
r("/* one team fires while the other moves, then they swap */",open(D+'orders.js').read()+"/* one team fires while the other moves, then they swap */")
r("function sendOrder(o){","function sendOrder(o,mu=1){");r("reach(P.p.x,P.p.y+P.eye,P.p.z,s,1)","reach(P.p.x,P.p.y+P.eye,P.p.z,s,mu)");r("s.ord={...o};if(!s.rd&&(s.st=='hide'","s.ord=typeof o=='function'?o(s):{...o};s.od=null;if(!s.rd&&(s.st=='hide'")
r("const canSup=s=>s.src=='see'&&G.t-(s.sT??-99)<5;","const canSup=s=>s.src=='see'&&G.t-(s.sT??-99)<5||!!s.od&&s.od.f&&G.t<s.od.t;")
r("else{s.lx=s.ly=s.lz=undefined;s.src=null}}}","else{s.lx=s.ly=s.lz=undefined;s.src=null}if(s.od){if(G.t>s.od.t)s.od=null;else if(!(s.src=='see'&&G.t-s.sT<2)){s.lx=s.od.x;s.ly=s.od.y;s.lz=s.od.z;s.src='told';s.sT=G.t}}}}")
r("function fire(s,blind){","function fire(s,blind){if(s.hf&&s.f=='us'&&!(s.see&&s.lx!==undefined&&hypot(s.lx-s.x,s.lz-s.z)<9))return false;")
r("if(s.f=='us'&&s.ord?.m=='go'&&s.tm!==G.bd&&canSup(s)){","if(s.f=='us'&&(s.od?.f&&canSup(s)||s.ord?.m=='go'&&s.tm!==G.bd&&canSup(s))){")
r("function callFire(){","function callFire(pt){");r("castAll(cam.position,d,220);const p=cam.position.clone().addScaledVector(d,min(RES.t,170));","castAll(cam.position,d,220);const p=pt?.q?V(pt.q.x,pt.q.y,pt.q.z):cam.position.clone().addScaledVector(d,min(RES.t,170));")
r("Math.random()<(s.f=='de'?.12:","Math.random()<(s.ord?.up?.95:s.f=='de'?.12:")
r("function ctxOf(s,key,o){const c={};","function ctxOf(s,key,o){const c={};if(s!==pl&&s.f=='us'&&(key=='rep'||key=='amm')){c.me=nameOf(s);c.hurt=s.hits>0||s.limp;c.am=clamp(1-(s.nr||0)/9)}")
r("s.rl=0;s.am=AM[s.gun][0];","s.rl=0;s.am=AM[s.gun][0];s.nr=(s.nr||0)+1;")
r("if(e.code=='KeyV')order('go');","if(e.code=='Tab')talk(true);if(e.code=='KeyV')order('go');");r("addEventListener('keyup',e=>{keys[e.code]=0});","addEventListener('keyup',e=>{keys[e.code]=0;if(e.code=='Tab')talk(false)});");r("addEventListener('blur',()=>{for(const k in keys)","addEventListener('blur',()=>{talk(false);for(const k in keys)")
r("voice:'On',subs:'Off'","voice:'On',mic:'On',vol:1,vvol:1,inv:'Off',help:'On',lat:'Normal',out:'Windows default',inp:'Windows default',subs:'Off'");r("voice:['On','Fewer cries','Off'],","voice:['On','Fewer cries','Off'],mic:['On','Off'],inv:['Off','On'],help:['On','Off'],lat:['Normal','Safe'],")
r("P.pitch-=dy*m;","if(S.inv=='On')dy=-dy;P.pitch-=dy*m;")
s=s.replace("S.sound=='On'?.7:0;","S.sound=='On'?.7*+S.vol:0;",1);r("g.gain.value=1.5*loud/","g.gain.value=1.5*+S.vvol*loud/");r("g.gain.value=1.7*loud/","g.gain.value=1.7*+S.vvol*loud/")
r("if(G.mode=='menu')cam.setViewOffset(innerWidth,innerHeight,0,innerHeight*(innerWidth>innerHeight?.24:.2),innerWidth,innerHeight);else if(cam.view)","if(cam.view)")
r("{const x=-27.5+sin(t)*1.6,z=5.2-1.0*cos(t*.8);cam.position.set(x,H(x,z)+1.75+.2*sin(t*1.7),z);cam.lookAt(8+sin(t*1.3)*2,2.3,-7)}cam.fov=innerWidth<innerHeight?66:46;","menuCam(dt);")
r("function menuScene(){","""/* the picture behind the menus: a few slow moves, each fading into the next */
const SHOT=[{l:17,a:[-29,1.75,5.6],b:[-25.4,1.9,4.7],c:[7,2.6,-7],d:[10,2.4,-6],f:[44,41]},{l:16,a:[-62,9.5,30],b:[-52,7.2,24],c:[2,3.2,-6],d:[8,3,-14],f:[34,34]},{l:16,a:[-3,1.35,7.4],b:[-1.2,1.5,4.6],c:[22,2.6,-40],d:[24,3.2,-44],f:[40,37]}];let shT=0,shI=0;
function menuCam(dt){shT+=dt;const s=SHOT[shI],k=min(1,shT/s.l),L=(p,q)=>p.map((v,i)=>lerp(v,q[i],k)),p=L(s.a,s.b),q=L(s.c,s.d);cam.position.set(p[0],H(p[0],p[2])+p[1]+.05*sin(G.t*.7),p[2]);cam.lookAt(q[0],q[1],q[2]);cam.fov=lerp(s.f[0],s.f[1],k);G.mfade=max(1-shT/1.1,1-(s.l-shT)/.9,0);if(shT>=s.l){shT=0;shI=(shI+1)%SHOT.length;cut=true}}
function menuScene(){""")
r("HOOK.add=b=>{NVM?.add(b);SA?.wall?.()};HOOK.del=b=>{NVM?.del(b);SA?.wall?.()};","HOOK.add=b=>{NVM?.add(b);SA?.wall?.();G.occ?.(b)};HOOK.del=b=>{NVM?.del(b);SA?.wall?.();G.occ?.(b)};")
# controller: sticks come ready shaped from Godot; the look slows while aiming and, lightly, as it passes a man he can see
r("if(gp){const z=x=>abs(x)>.15?x:0;f-=z(gp.axes[1]);s+=z(gp.axes[0]);P.yaw-=z(gp.axes[2])*dt*2.6;P.pitch-=z(gp.axes[3])*dt*1.9}","if(gp){f-=gp.axes[1];s+=gp.axes[0];if(gp.axes[2]||gp.axes[3]){const k=padSlow()*dt;P.yaw-=gp.axes[2]*k;P.pitch=clamp(P.pitch-gp.axes[3]*k,-1.45,1.45)}}")
r("function stepPlayer(dt){","""let psN=0,psV=1;function padSlow(){if(S.help=='On'&&++psN%4==0){psV=1;const o=cam.position,d=V();cam.getWorldDirection(d);for(const s of fighting('de')){const x=s.x-o.x,y=s.y+1.25-(s.rd||s.low?.6:0)-o.y,z=s.z-o.z,l=hypot(x,y,z);if(l<1||l>120)continue;const c=(x*d.x+y*d.y+z*d.z)/l;if(c>cos(.022+.55/l)&&clear(o.x,o.y,o.z,s.x,s.y+1.3,s.z)){psV=.55;break}}}else if(S.help!='On')psV=1;return lerp(1,.36,P.ads)*psV}
const rum=(a,b,t)=>{const r=G.rum;G.rum=r?[max(r[0],a),max(r[1],b),max(r[2],t)]:[a,b,t]};
function stepPlayer(dt){""")
r("P.fT=G.t;P.cd=w.rate;G.shots++;","P.fT=G.t;P.cd=w.rate;G.shots++;rum(w.auto?.35:.55,w.auto?.45:.8,w.auto?.07:.12);")
r("function harm(d,from){if(G.mode!='play'||G.god)return;","function harm(d,from){if(G.mode!='play'||G.god)return;rum(.8,1,.28);")
r("br=.16*pw){","br=.16*pw){{const k=clamp(1.25-hypot(p.x-P.p.x,p.z-P.p.z)/(26*pw));if(k>.05)rum(k,k*.6,.18+.35*k)}")
r("if(e.code=='KeyR')reload();","if(e.code=='KeyR')reload();if(e.code=='Swap')swap(P.have[P.w==P.have[0]?1:0]);")
r("Object.assign(G,{HATCH,","Object.assign(G,{micTick,snd,note,RS,LEAF,PH,GUNS,menuScene,pause,explode,shotTo:(i,t)=>{shI=i;shT=t},HATCH,")
r("const c=new(window.AudioContext||webkitAudioContext)(),o=c.createGain()","const c=soundOn(window.AudioContext,S.out,S.lat=='Safe'),o=c.createGain()")
# sound: Steam Audio's web build answers the sound card from JavaScript and came too late one time in eight, which was heard as crackle. Direction, walls and echo are now worked out by compiled code.
r("if(A){loadVoices();steam()}","if(A){SA=0;loadVoices()}")
i=s.index("function snd(n,p,vol=1,rate=1){");j=s.index("\n",i)
s=s[:i]+"""/* A fixed set of channels, used over and over: ten that place a sound around the head, twenty-four plain ones. Making new ones for every shot let finished ones pile up until the sound broke. */
let CHN=null;function chan(ear,dur){const c=A.c,t=c.currentTime;if(!CHN){CHN=[];for(let i=0;i<34;i++){const f=c.createBiquadFilter(),p=i<10?c.createPanner():c.createStereoPanner(),g=c.createGain(),w=c.createGain();f.type='lowpass';if(i<10){p.panningModel='HRTF';p.distanceModel='linear';p.rolloffFactor=0}w.gain.value=0;f.connect(p).connect(g).connect(A.o);g.connect(w).connect(A.v);CHN.push({f,p,g,w,ear:i<10,t:0,s:null})}}
 let b=null;if(ear)for(const h of CHN)if(h.ear&&h.t<t){b=h;break}if(!b)for(const h of CHN)if(!h.ear&&(h.t<t||!b||b.t>=t&&h.t<b.t)){b=h;if(h.t<t)break}if(b.s){try{b.s.onended=null;b.s.stop()}catch(e){}b.s.disconnect();b.s=null}b.t=t+dur+.08;b.own=null;b.g.gain.cancelScheduledValues(0);const s=c.createBufferSource();b.s=s;s.connect(b.f);s.onended=()=>{s.onended=null;s.disconnect();if(b.s===s)b.s=null};return b}
const erQ=new T.Quaternion(),erV=V();
/* where it comes from, as two ears hear it */
function face3(h,x,y,z,pan){if(h.ear){erV.set(x,y,z).normalize().applyQuaternion(erQ.copy(cam.quaternion).invert());h.p.positionX.value=erV.x;h.p.positionY.value=erV.y;h.p.positionZ.value=erV.z}else h.p.pan.value=pan}
function snd(n,p,vol=1,rate=1){if(!A||!BUF[n]||S.sound!='On')return;const c=A.c;let d=0,pan=0,hid=false;if(p){t1.copy(p).sub(cam.position);d=t1.length();const r=cos(P.yaw)*t1.x-sin(P.yaw)*t1.z;pan=clamp(r/(d+2),-.85,.85);hid=d>2.5&&d<160&&!clear(cam.position.x,cam.position.y,cam.position.z,p.x,p.y+.3,p.z)}let gl=vol/(1+d*d/(n=='boom'?900:260));if(gl<.004)return;if(hid)gl*=.62;const rt=rate*RR(.95,1.05),h=chan(!!p&&d>1.2&&gl>.01,d/340+BUF[n].duration/rt);h.s.buffer=BUF[n];h.s.playbackRate.value=rt;h.g.gain.value=gl;h.w.gain.value=vol>.4?1:0;h.f.frequency.value=max(420,17000*exp(-d/38)*(hid?.18:1));if(p&&d>.05)t1.copy(p).sub(cam.position);face3(h,t1.x,t1.y,t1.z,pan);h.s.start(c.currentTime+d/340)}"""+s[j:]
cut_=s.index("const a=A.c,n=a.createBufferSource(),g=a.createGain(),f=a.createBiquadFilter(),p=a.createStereoPanner();n.buffer=buf;f.type='lowpass';let hid=false,pan=0;");s=s.replace("const a=A.c,n=a.createBufferSource(),g=a.createGain(),f=a.createBiquadFilter(),p=a.createStereoPanner();n.buffer=buf;f.type='lowpass';let hid=false,pan=0;","const a=A.c,h=chan(!me&&!o.radio&&d>1.2,dur+d/340),n=h.s,g=h.g,f=h.f;n.buffer=buf;let hid=false,pan=0;")
r("p.pan.value=pan;const loud=","face3(h,x-cam.position.x,me?0:s.y+1.4-cam.position.y,z-cam.position.z,pan);const loud=")
i=s.index("v.g=g;if(!me&&!o.radio&&d>2&&SA?.take){");j=s.index("n.start(a.currentTime+(me?0:d/340),at,dur+.05)}",i);s=s[:i]+"v.g=g;v.h=h;h.own=v;h.w.gain.value=o.radio?0:.35+min(1,d/30);"+s[j:]
r("if(v&&v.g&&A){","if(v&&v.g&&A&&v.h?.own===v){")
r("o.connect(lpf).connect(cp).connect(c.destination);","cp.threshold.value=-16;cp.knee.value=12;cp.ratio.value=5;cp.attack.value=.002;cp.release.value=.16;const lim=c.createWaveShaper(),lin=c.createGain(),lc=new Float32Array(2049);/* loud peaks are rounded off, never cut square */for(let i=0;i<2049;i++){const x=(i/1024-1)*4,a=abs(x);lc[i]=sign(x)*(a<.6?a:.6+.37*Math.tanh((a-.6)/.37))}lim.curve=lc;lin.gain.value=.25;o.connect(lpf).connect(cp).connect(lin).connect(lim).connect(c.destination);c.out=lim;try{const q=c.renderCapacity;q.addEventListener('update',e=>{G.aud=[e.averageLoad,e.peakLoad,e.underrunRatio]});q.start({updateInterval:2})}catch(e){}")
os.makedirs(D+'a',exist_ok=True)
open(D+'core.mjs','w').write(s)
h=open('fps/head.html').read();h=re.sub(r'<script.*?</script>','',h,flags=re.S);h=re.sub(r'<script type="module">','',h);open(D+'page.html','w').write(h+'</body></html>')
print(len(s))
A=D+'a';
if os.path.islink(A):os.unlink(A)
shutil.rmtree(A,ignore_errors=True);os.makedirs(A)
for f in os.listdir('fps/a'):
    if f.endswith('.bin') or f in('nav.js','cellar.mp3'):shutil.copy('fps/a/'+f,A)
shutil.copytree('fps/a/sa',A+'/sa');p=A+'/sa/world-Bk9sEgRW.js';w=open(p).read()
for k in('workletUrl','ambisonicWorkletUrl'):
    assert f'addModule({k})' in w;w=w.replace(f'addModule({k})',f'addModule(decodeURIComponent({k}.pathname).replace(/^\\/([A-Za-z]:)/,"$1"))')
open(p,'w').write(w);open(A+'/package.json','w').write('{"type":"module"}')
