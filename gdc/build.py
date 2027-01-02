import re,shutil,os,subprocess
os.chdir('/home/claude');D='/home/claude/gdc/';subprocess.run(['python3','fps/build.py'],check=True,stdout=subprocess.DEVNULL)
s=open('/tmp/chk.mjs').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]);s=s.replace(a,b)
r("import * as T from 'three';","import * as T from 'three';import './shim.mjs';import{Bridge,StubRen,NT,CTX}from'./bridge.mjs';import{send}from'./net.mjs';import{Ctx,key as bufKey,play as sndPlay,Q as SQ}from'./sound.mjs';")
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
r("requestAnimationFrame(t=>{last=t;loop(t);","const BRG=new Bridge({look:()=>[.0021*(+S.sens.slice(0,-1)||1)*lerp(1,.55,P.ads),S.inv=='On'?-1:1,lerp(1,.36,P.ads)*psV],reachMan,T,G,S,scene,cam,SUN,sun,flashL,fireL,BNC,VMg,smk,P,FM,skT,ROWT,hTx,VISB,noiseT,CLT,smU,cast,castAll,RES,H,OPT,sync,save,size,WEP,keys,aids,nades,lots});G.BRG=BRG;BRG.DET=isNZ()?['us18','de18']:['us','de'];G.LIST=LIST;\nrequestAnimationFrame(t=>{last=t;loop(t);")
s=s.replace("import('./a/","import('./a/")
# rigid bodies
r("HOOK.add=b=>{NVM?.add(b);SA?.wall?.()};HOOK.del=b=>{NVM?.del(b);SA?.wall?.()};","HOOK.add=b=>{NVM?.add(b);SA?.wall?.();G.occ?.(b)};HOOK.del=b=>{NVM?.del(b);SA?.wall?.();G.occ?.(b)};")
s="import RAPIER from '@dimforge/rapier3d-simd-compat';\n"+s
r("const qi=new T.Quaternion(),t1=V(),t2=V(),t3=V(),live_=[];","await RAPIER.init();const qi=new T.Quaternion(),t1=V(),t2=V(),t3=V(),live_=[];")
i=s.index(" spawn(p,q,v,w,s=1,c){this.p.copy(p)");j=s.index(" show(){if(this.obj)",i);s=s[:i]+" spawn(p,q,v,w,s=1,c){this.p.copy(p);this.q.copy(q).normalize();this.v.copy(v);this.w.copy(w);this.lv??=V();this.lv.copy(v);this.s=s;this.t=0;this.z=0;this.hits=0;const h=this.sv?[this.sv.x/2,this.sv.y/2,this.sv.z/2]:this.h.map(x=>x*s);this.rb=phMake(this.p,this.q,v,w,...h,this.sv?1/this.im:s*s*s/this.im,this,this.rb);if(!this.on){this.on=true;live_.push(this)}if(this.obj)this.obj.visible=true;if(c&&this.mesh){this.mesh.setColorAt(this.i,_c.set(c));this.mesh.instanceColor.needsUpdate=true}this.show();return this}\n"+s[j:]
i=s.index(" step(dt){this.t+=dt;const p=this.p,v=this.v,w=this.w;");j=s.index(" bang(v){",i);s=s[:i]+s[j:]
r("clear(){for(const b of l){if(b.on)b.off();","clear(){for(const b of l){if(b.on)b.off();if(b.rb){PW.removeRigidBody(b.rb);b.rb=null}")
r("const n=dt>.02?2:1;for(let q=0;q<n;q++)for(let i=live_.length-1;i>=0;i--)live_[i]&&live_[i].step(dt/n);","physStep(dt);")
r("for(const b of live_){const d=b.p.distanceTo(p);if(d<4&&d>.05&&b.t>.05)b.v.addScaledVector(t1.copy(b.p).sub(p).normalize(),8*(1-d/4))}","phBlast(p,pw);")
r("function rebuild(){","function rebuild(){phClear();")
r("HOOK.add=b=>{NVM?.add(b);",open(D+'phys.js').read()+"HOOK.add=b=>{phAdd(b);NVM?.add(b);");r("HOOK.del=b=>{NVM?.del(b);","HOOK.del=b=>{phDel(b);NVM?.del(b);")
# walls that lose their support come down as themselves
i=s.index("f.forEach((b,i)=>later(.12+(b.y-p.y>0?");j=s.index("}))}",i)+4;s=s[:i]+"f.forEach((b,i)=>later(.02+(b.y-p.y>0?(b.y-p.y)*.045:0)+Math.random()*.05,()=>{if(b.dead)return;const v=b.hx*b.hy*b.hz*8;strip(b.x,b.y,b.z,max(b.hx,b.hz)+.2);G.cov=1;if(Math.random()<.4)puff(b.x,b.y,b.z,rnd(.5),-.2,rnd(.5),.4,1.8,2,.4,DU[b.m]||DU.stone);if(!fallB(b,V(rnd(.3),0,rnd(.3)),V(rnd(.7),rnd(.3),rnd(.7)))){if(!b.sp)broken.push(b);unreg(b);hideInst(b);rubble(b.m,b.x,b.z,b.s,b.c,v*.8,H(b.x,b.z))}}))}"+s[j:]
r("nx=max(1,Math.round(Ln*2/.42)),ny=max(1,Math.round(b.hy*2/.34));if(nx*ny<2)return false","nx=max(1,Math.round(Ln*2/.62)),ny=max(1,Math.round(b.hy*2/.44));if(nx*ny<2)return false")
r("lump(b,x,Y,z,V((x-p.x)*q,1.2+(Y-p.y)*q*.5,(z-p.z)*q),1,[w,h,th]);cut.push([x,Y,z]);continue}","const vv=V((x-p.x)*q*.8,.6+(Y-p.y)*q*.45,(z-p.z)*q*.8).clampLength(0,7);let bk=null;if(w*h>.012&&FB.length<FBN-20&&MESH[M.core||b.m]&&nfb<26){bk=block(M.core||b.m,x,Y,z,X?w:b.hx*2*.8,h,X?b.hz*2*.8:w,b.c,b.s,M.core?M.c[Math.random()*M.c.length|0]:b.col,{chip:true})}if(bk){nfb++;fallB(bk,vv,V(rnd(5),rnd(3),rnd(5)));vol-=w*h*th*2*.75}else lump(b,x,Y,z,vv,1,[w,h,th]);cut.push([x,Y,z]);continue}")
r("budget=max(budget,46);const cut=[];","budget=max(budget,46);let nfb=0;const cut=[];")
# men fall where they are hit: a bullet stops a man, it does not throw him, and a wall holds him without flinging him off
r("if(t2.x!==x||t2.z!==z){p.x=t2.x;p.z=t2.z}}}","if(t2.x!==x||t2.z!==z){const o=this.o[i],nx=t2.x-x,nz=t2.z-z,l=hypot(nx,nz)||1,vx=x-o.x,vz=z-o.z,vn=min(0,(vx*nx+vz*nz)/l);p.x=t2.x;p.z=t2.z;o.x=p.x-(vx-vn*nx/l)*.7;o.z=p.z-(vz-vn*nz/l)*.7}}\n   for(let i=0;i<15;i++){const p=this.j[i],o=this.o[i],dx=p.x-o.x,dy=p.y-o.y,dz=p.z-o.z,d=hypot(dx,dy,dz),m=(dy<0?7.5:3.2)*h;if(d>m){const k=m/d;o.x=p.x-dx*k;o.y=p.y-dy*k;o.z=p.z-dz*k}}}")
r("const imp=d.clone().multiplyScalar(2+7*k).setY(1.2+4.2*k)","const imp=d.clone().multiplyScalar(.7+2.1*k).setY(.25+1.1*k)")
r("if(p.y<f){p.y=f;","if(p.y<f){if(f-p.y>.12){o.y+=min(f-p.y,.5)}p.y=f;")
r("B=A.c.createBuffer(1,b-a,r.sr)","B=Object.assign(A.c.createBuffer(1,b-a,r.sr),{live:1})")
# the place decides the echo: its size by rays, what the walls are made of, how much is open (Sabine's formula)
i=s.index("function hearRoom(){");j=s.index("\n",i);s=s[:i]+"""const SOAK={stone:.05,stone2:.05,brick:.06,plaster:.11,lime:.12,wood:.16,bag:.6,metal:.05,dirt:.5};function hearRoom(){if(!A)return;const x=cam.position.x,y=cam.position.y,z=cam.position.z;let n=0,m=0,nr=45,ab=0;for(let i=0;i<16;i++){const a=i*PI/8+.1;if(cast(x,y,z,cos(a),0,sin(a),34)&&RES.b.hy>.7){n++;m+=RES.t;ab+=SOAK[RES.b.m]??.15;if(RES.t>.8)nr=min(nr,RES.t)}else ab+=.0}let roof=cast(x,y,z,0,1,0,7)?RES.t:0;if(!roof)for(const r of roofs){const a=x-r.f.x,b=z-r.f.z;if(abs(a*cos(r.f.a)-b*sin(r.f.a))<r.w/2&&abs(a*sin(r.f.a)+b*cos(r.f.a))<r.d/2){roof=max(2,r.f.y+r.y+r.h*.5-y);break}}
 const mean=n?m/n:34,open=1-n/16;if(roof&&open<.6){const L=max(2,mean*1.9),h=1.5+roof,V_=L*L*h,Sf=2*L*L+4*L*h,al=(n?ab/n:.2)*.7+.21/* floor, beds, cloth, people */+open*.55;G.env=[clamp(.161*V_/(Sf*al),.08,1.6),1-open,0,min(nr,8)]}else G.env=[.12,0,clamp(n/16*1.3-.25)*clamp(1.3-mean/30),nr]}"""+s[j:]
# distant fighting: seldom, low and from every side
r("if(Math.random()<dt*.13){const n=3+Math.random()*9|0,k=Math.random()<.5?'mg':'kar',x=rnd(90),z=-90-Math.random()*60;for(let i=0;i<n;i++)later(i*(k=='mg'?.075:RR(.3,1.1)),()=>snd(k,V(cam.position.x+x,2,cam.position.z+z),1.6))}if(Math.random()<dt*.10)snd('far',V(cam.position.x+rnd(60),20,cam.position.z-60),RR(1,3));","if(Math.random()<dt*.028){const a=Math.random()*6.28,q=RR(60,110);snd('far',V(cam.position.x+cos(a)*q,20,cam.position.z+sin(a)*q),RR(1,2.6),RR(.7,1.1))}")
# nobody opens fire the moment you arrive
r("function look(s){","function look(s){if(G.calm>0){s.see=false;return}")
r("function battlefield(dt){","function calmT(dt){if(!(G.calm>0))return;G.calm-=dt;let d=1e9;for(const s of fighting('de'))d=min(d,hypot(s.x-P.p.x,s.z-P.p.z));if(d<36||G.shots>0||G.calm<=0){G.calm=0;G.hz=RR(12,26)}}\nfunction battlefield(dt){calmT(dt);if(G.calm>0)return;")
r("P.trig=P.cr=false;setPhase(n,true);lock()}","P.trig=P.cr=false;setPhase(n,true);G.t0=G.t;G.calm=n==0?75:0;if(n==0)later(7,()=>{if(G.calm>0)note('They have not seen you yet. Look around, give your orders, then move up')});lock()}")
r("const n=dt>.02?2:1;for(let q=0;q<n;q++)for(let i=live_.length-1","const n=dt>.02?2:1;for(let q=0;q<n;q++)for(let i=live_.length-1") if "const n=dt>.02?2:1;for(let q=0;q<n;q++)for(let i=live_.length-1" in s else 0
r("const E_=layout(n);spawn(E_);","const away=l=>n||!re?l:l.filter(q=>hypot(q[0]-h.cp[0],q[1]-h.cp[1])>50),E_=away(layout(n));spawn(E_);")
r("spawn(extra(touch?2:4,h.m))","spawn(away(extra(touch?2:4,h.m)))")
# the squad carries over
r("function assign(){",open(D+'squad.js').read()+"function assign(){")
r("const w=add?l+add:touch?6:11;for(let i=l;i<w&&G.pool>0;i++){G.pool--;","const w=add?l+add:11;for(let i=l;i<w;i++){const man_=waiting();if(!man_)break;")
r("soldiers.push(new Soldier('us',X,Z,'garand',{alert:true,st:'plan',t:RR(.2,2)}))","{const q_=new Soldier('us',X,Z,'garand',{alert:true,st:'plan',t:RR(.2,2)});soldiers.push(q_);manUp(q_,man_)}")
r("G.who=Math.random()*NAMES.length|0;begin(0)}","G.who=pickWho();muster();snapSq();begin(0)}")
r("if(re){soldiers.length=0;rebuild();","if(re){if(!SQD.snap){muster();snapSq()}if(n||G.t>1){SQD.men=SQD.snap.map(m=>({...m,s:null}));SQD.fell=[...(SQD.snapF||[])]}soldiers.length=0;rebuild();")
r("function next(){for(const s of soldiers)if(s.f=='us'&&s.rd&&!s.dead)treat(s);","function next(){const hurt_=new Map(soldiers.filter(s=>s.f=='us'&&s.rd&&!s.dead).map(s=>[s,1]));for(const s of soldiers)if(s.f=='us'&&s.rd&&!s.dead)treat(s);roll();")
r("if(G.pool>0&&fighting('us').length<(touch?4:7)){squad(3);note('More men coming up')}","if(fighting('us').length<3)relief(3)")
r("if(!fighting('us').some(s=>!s.rd)&&G.pool>0)squad(4);","if(!fighting('us').some(s=>!s.rd))relief(3);")
r("const s=l[0];soldiers.splice(soldiers.indexOf(s),1);","const s=l[0];SQD.fell.push(NAMES[G.who]);if(s.man){s.man.st='you';s.man.s=null}soldiers.splice(soldiers.indexOf(s),1);")
r("if(h.s.cnt&&!own&&b.src.f&&b.src!==pl","if(h.s.cnt&&!own&&b.src.man&&!h.s.crd){h.s.crd=1;b.src.man.kills++;b.src.man.xp+=.35}if(h.s.cnt&&!own&&b.src.f&&b.src!==pl")
r("w=min(1.5,w+dl*(s.alert?2.7:1.15)*","w=min(1.5,w+dl*(s.sk===undefined?1:.6+.75*s.sk)*(s.alert?2.7:1.15)*")
r("s.rl-=dt","s.rl-=dt*(s.sk===undefined?1:.72+.5*s.sk)")
s=s.replace("s.sup=max(0,s.sup-dt);if(s.sup>1.3","if(s.man&&s.sup>.6)s.man.xp+=dt*.012;s.sup=max(0,s.sup-dt*(s.sk===undefined?1:.6+.8*s.sk));if(s.sup>1.3",1)
r("['Casualties you brought back',G.evac||0]","['Casualties you brought back',G.evac||0],['Men you started with, still here',SQD.men.filter(m=>m.org&&m.st=='fit'&&!m.s?.dead).length+' of '+SQD.first],['Those who fell',[...SQD.fell,...SQD.men.filter(m=>m.st=='fit'&&m.s?.dead).map(m=>m.n)].map(n=>n.split(' ')[1]).join(', ')||'Nobody']")
# stones: every one its own shape, laid in rough courses, coming loose one by one
i=s.index("const chipG=(()=>{");j=s.index("for(const k of['stone','stone2','brick'])if(MAT[k]){MAT[k+'_c']=MAT[k];LIST[k+'_c']=[]}",i);k=j+len("for(const k of['stone','stone2','brick'])if(MAT[k]){MAT[k+'_c']=MAT[k];LIST[k+'_c']=[]}")
s=s[:i]+"""const NCH=6,CHIPS=Array.from({length:NCH},(_,n)=>{/* a lump filling a unit box, split along a few flat faces the way quarried stone is */let sd=n*77.7+3;const rr=()=>{sd=(sd*16807+11)%2147483647;return sd/2147483647},g=new T.IcosahedronGeometry(1,3),p=g.attributes.position,pl=[];for(const[a,b,c]of[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])pl.push([V(a+(rr()-.5)*.34,b+(rr()-.5)*.26,c+(rr()-.5)*.34).normalize(),.44+rr()*.05]);for(let i=0;i<5;i++)pl.push([V(rr()-.5,rr()-.5,rr()-.5).normalize(),.56+rr()*.09]);const v=V();for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).normalize();let t=9;for(const[q,d]of pl){const c=v.dot(q);if(c>.02)t=min(t,d/c)}v.multiplyScalar(t*(.97+.05*vn(v.x*5+n*9,v.y*5+v.z*4+7)));p.setXYZ(i,clamp(v.x,-.53,.53),clamp(v.y,-.53,.53),clamp(v.z,-.53,.53))}g.computeVertexNormals();return g}),chipG=CHIPS[0],isC=k=>/_c\\d?$/.test(k),chipOf=m=>{const n=m.startsWith('stone')?Math.random()*NCH|0:0;return m+'_c'+(n||'')};for(const k of['stone','stone2','brick'])if(MAT[k])for(let n=0;n<(k=='brick'?1:NCH);n++){const q=k+'_c'+(n||'');MAT[q]=MAT[k];LIST[q]=[]}"""+s[k:]
r("PIECE.includes(k)?pgeo(k).clone():k.endsWith('_c')?chipG:UB","PIECE.includes(k)?pgeo(k).clone():isC(k)?CHIPS[+k.slice(k.lastIndexOf('_c')+2)||0]:UB")
r("const mk=o.chip&&MESH[m+'_c']?m+'_c':m,me=MESH[mk]","const mk=o.chip&&MESH[m+'_c']?chipOf(m):m,me=MESH[mk]")
r("const M=MBd(m),th=m=='lime';if(th)vol*=.35;const k0=(M.core||m)+'_c',me=MESH[k0]||MESH.stone_c,","const M=MBd(m),th=m=='lime';if(th)vol*=.35;const k0=chipOf(M.core||m),me=MESH[k0]||MESH.stone_c,")
i=s.index("function crack(b){");j=s.index("\n",i)
s=s[:i]+"""function crack(b){const X=b.la!==undefined?!b.la:b.hx>=b.hz,Ln=X?b.hx:b.hz,th=X?b.hz:b.hx,st=/^stone|^lime|^plaster/.test(b.m)&&!(b.m=='plaster'||b.m=='lime'),A=Ln*b.hy*4;if(A<.055)return false;if(!b.sp)broken.push(b);unreg(b);hideInst(b);
 /* how fine: single stones, unless so much is coming down that nobody could count them */const big=max(1,sqrt(A/(st?6.5:4))),cu=(st?.215:.16)*big,su=(st?.33:.36)*big,ny=max(1,Math.round(b.hy*2/cu));let y=-b.hy;const at=(l,yy,w,h,d,e)=>{const m=block(b.m,b.x+(X?l*b.c+e*b.s:l*b.s+e*b.c),b.y+yy,b.z+(X?-l*b.s+e*b.c:l*b.c-e*b.s),X?w:d,h,X?d:w,b.c,b.s,st?_c.set(b.col||'#ffffff').offsetHSL(rnd(.012),0,rnd(.07)).getStyle():b.col,{la:b.la,lo:b.lo,lc:b.lc,half:st&&e*(b.lo||1)>0,chip:st});if(m)m.ck=1};
 for(let j=0;j<ny;j++){const h=j==ny-1?b.hy-y:min(b.hy-y,cu*RR(.78,1.25));if(h<.03)break;let a=-Ln+(j%2?0:-su*.4);while(a<Ln-.02){const e=min(Ln,a+su*RR(.65,1.45)),a0=max(-Ln,a),w=e-a0;a=e;if(w<.05)continue;const l=(a0+e)/2,yy=y+h/2;/* a thick wall is two faces of stone with rubble between */if(st&&th>.19&&big<1.6){const f=RR(.44,.56);at(l,yy,w,h,th*2*f,-th*(1-f));at(l+rnd(.03),yy,w,h,th*2*(1-f),th*f)}else at(l,yy,w,h,th*2,0)}y+=h}return true}"""+s[j:]
r("b.hx*b.hy*b.hz*8/min(b.hx,b.hz)/2>.22&&crack(b)","b.hx*b.hy*b.hz*8/min(b.hx,b.hz)/2>.10&&crack(b)")
# the ragged edge of a hole: stones standing proud or gone, not a stair of squares
r("chip:k==3&&th>.07&&hypot(l-l0,y-y0)<sc*1.12})}","chip:k==3&&th>.07&&hypot(l-l0,y-y0)<sc*1.45})}")
r("if(w/M.u>h/M.v){const m=a+w*(w>M.u*2.7?RR(.42,.58):RR(.40,.60));","if(w/M.u>h/M.v){const m=a+w*(w>M.u*2.7?RR(.38,.62):RR(.33,.67));")
# doors, and room to move
r("const WINS=[],O_=o=>o.out||1;","const WINS=[],DOORS=[],O_=o=>o.out||1;")
i=s.index("q=sign(ag);G_('door',")+len("q=sign(ag);");s=s[:i]+"DOORS.push({f,ax,c:p.c,pw:p.w,x,z,O,t,y:yb,h:yt-yb-.04,i:LIST.door.length,q});"+s[i:]
r("if(road(x,z).d<.5||inHouse(x,z,.35))continue;","if(road(x,z).d<.5||inHouse(x,z,.35)||byDoor(x,z,1.7))continue;")
r("function wallLine(","/* the ground just outside a door stays clear */\nconst byDoor=(x,z,r)=>DOORS.some(D=>{const c=cos(D.f.a),s=sin(D.f.a),lx=D.ax?D.x+D.O*1.1:D.c,lz=D.ax?D.c:D.z+D.O*1.1;return hypot(D.f.x+lx*c+lz*s-x,D.f.z-lx*s+lz*c-z)<r});\nfunction wallLine(")
r("if(road(x,z).d<2.4||inHouse(x,z,.7)||!inside(x,z,-3))continue;","if(road(x,z).d<2.4||inHouse(x,z,.7)||byDoor(x,z,2)||!inside(x,z,-3))continue;")
r("if(road(x,z).d<2.6||inHouse(x,z,.9))continue;put('bush'","if(road(x,z).d<2.6||inHouse(x,z,.9)||byDoor(x,z,2))continue;put('bush'")
r("if(!inside(x,z,1))return;(LP[k]??=[])","if(!inside(x,z,1)||o.b&&byDoor(x,z,1.3))return;(LP[k]??=[])")
r("let a=max(-D,dc-.85),b=min(D,dc+1.55);","let a=max(-D,dc-.95),b=min(D,dc+1.95);");r("z0=z1-.92;","z0=z1-1.16;");r("dx=r.q>0?h.dx[0]:h.dx[1],pw=1.0;","dx=r.q>0?h.dx[0]:h.dx[1],pw=1.18;")
r("{c:ops[i].c,w:1.12,y0:0,","{c:ops[i].c,w:1.24,y0:0,")
r("q.door[1]+(r.hall?-q.q*.6:q.q*.6),1.1,1.2)","q.door[1]+(r.hall?-q.q*.8:q.q*.8),1.6,1.6)");r("b=e?box(x,z,w,d,.35):box(x,z,d,w,.35)","b=e?box(x,z,w,d,.72):box(x,z,d,w,.72)")
r("pushOut(P.p,.32,","pushOut(P.p,.25,")
i=s.index("function pushOut(p,r,h,vel)");j=s.index("if(b.y+b.hy<=p.y+.46",i);s=s[:j]+"if(b.door)continue;"+s[j:]
i=s.index("function floorAt(x,z,y,r=.12)");j=s.index("const t=b.y+b.hy;",i);s=s[:j]+"if(b.door)continue;"+s[j:]
r("menuScene();size();for(let i=0;i<150;i++)",open(D+'doors.js').read()+"menuScene();size();for(let i=0;i<150;i++)")
r("physStep(dt);for(const b of nades)","physStep(dt);stepDoors(dt);for(const b of nades)");r("phBlast(p,pw);","phBlast(p,pw);doorBlast(p,pw);")
r("rubH.clear();for(const q of partL)q.free();spallN.clear();","rubH.clear();for(const q of partL)q.free();spallN.clear();doorsReset();")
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
r("voice:'On',subs:'Off'","voice:'On',mic:'On',vol:1,vvol:1,inv:'Off',help:'On',out:'Windows default',inp:'Windows default',subs:'Off'");r("voice:['On','Fewer cries','Off'],","voice:['On','Fewer cries','Off'],mic:['On','Off'],inv:['Off','On'],help:['On','Off'],")
r("P.pitch-=dy*m;","if(S.inv=='On')dy=-dy;P.pitch-=dy*m;")
s=s.replace("S.sound=='On'?.7:0;","S.sound=='On'?.7*+S.vol:0;",1);r("g.gain.value=1.5*loud/","g.gain.value=1.5*+S.vvol*loud/");r("g.gain.value=1.7*loud/","g.gain.value=1.7*+S.vvol*loud/")
r("if(G.mode=='menu')cam.setViewOffset(innerWidth,innerHeight,0,innerHeight*(innerWidth>innerHeight?.24:.2),innerWidth,innerHeight);else if(cam.view)","if(cam.view)")
r("{const x=-27.5+sin(t)*1.6,z=5.2-1.0*cos(t*.8);cam.position.set(x,H(x,z)+1.75+.2*sin(t*1.7),z);cam.lookAt(8+sin(t*1.3)*2,2.3,-7)}cam.fov=innerWidth<innerHeight?66:46;","menuCam(dt);")
r("function menuScene(){","""/* the picture behind the menus: a few slow moves, each fading into the next */
const SHOT=[{l:17,a:[-29,1.75,5.6],b:[-25.4,1.9,4.7],c:[7,2.6,-7],d:[10,2.4,-6],f:[44,41]},{l:16,a:[-62,9.5,30],b:[-52,7.2,24],c:[2,3.2,-6],d:[8,3,-14],f:[34,34]},{l:16,a:[-3,1.35,7.4],b:[-1.2,1.5,4.6],c:[22,2.6,-40],d:[24,3.2,-44],f:[40,37]}];let shT=0,shI=0;
function menuCam(dt){shT+=dt;const s=SHOT[shI],k=min(1,shT/s.l),L=(p,q)=>p.map((v,i)=>lerp(v,q[i],k)),p=L(s.a,s.b),q=L(s.c,s.d);cam.position.set(p[0],H(p[0],p[2])+p[1]+.05*sin(G.t*.7),p[2]);cam.lookAt(q[0],q[1],q[2]);cam.fov=lerp(s.f[0],s.f[1],k);G.mfade=max(1-shT/1.1,1-(s.l-shT)/.9,0);if(shT>=s.l){shT=0;shI=(shI+1)%SHOT.length;cut=true}}
function menuScene(){""")
# controller: sticks come ready shaped from Godot; the look slows while aiming and, lightly, as it passes a man he can see
r("if(gp){const z=x=>abs(x)>.15?x:0;f-=z(gp.axes[1]);s+=z(gp.axes[0]);P.yaw-=z(gp.axes[2])*dt*2.6;P.pitch-=z(gp.axes[3])*dt*1.9}","if(gp){f-=gp.axes[1];s+=gp.axes[0];if(gp.axes[2]||gp.axes[3]){const k=padSlow()*dt;P.yaw-=gp.axes[2]*k;P.pitch=clamp(P.pitch-gp.axes[3]*k,-1.45,1.45)}}")
r("function stepPlayer(dt){","""let psN=0,psV=1;function padSlow(){if(S.help=='On'&&++psN%4==0){psV=1;const o=cam.position,d=V();cam.getWorldDirection(d);for(const s of fighting('de')){const x=s.x-o.x,y=s.y+1.25-(s.rd||s.low?.6:0)-o.y,z=s.z-o.z,l=hypot(x,y,z);if(l<1||l>120)continue;const c=(x*d.x+y*d.y+z*d.z)/l;if(c>cos(.022+.55/l)&&clear(o.x,o.y,o.z,s.x,s.y+1.3,s.z)){psV=.55;break}}}else if(S.help!='On')psV=1;return lerp(1,.36,P.ads)*psV}
const rum=(a,b,t)=>{const r=G.rum;G.rum=r?[max(r[0],a),max(r[1],b),max(r[2],t)]:[a,b,t]};
function stepPlayer(dt){""")
r("P.fT=G.t;P.cd=w.rate;G.shots++;","P.fT=G.t;P.cd=w.rate;G.shots++;rum(w.auto?.35:.55,w.auto?.45:.8,w.auto?.07:.12);")
r("function harm(d,from){if(G.mode!='play'||G.god)return;","function harm(d,from){if(G.mode!='play'||G.god)return;rum(.8,1,.28);")
r("br=.16*pw){","br=.16*pw){{const k=clamp(1.25-hypot(p.x-P.p.x,p.z-P.p.z)/(26*pw));if(k>.05)rum(k,k*.6,.18+.35*k)}")
r("if(e.code=='KeyR')reload();","if(e.code=='KeyR')reload();if(e.code=='Swap')swap(P.have[P.w==P.have[0]?1:0]);")
r("Object.assign(G,{HATCH,","Object.assign(G,{IT,LOAD,WEP,keys,cam,LATE,inView,setPhase,radioM,acts,assign,kd:c=>c=='KeyC'?crouchKey():proneKey(),SQD,sqList,skillOf,next,FB,Soldier,PW,V,hear:hearRoom,DOORS,stepDoors,micTick,snd,note,RS,LEAF,PH,GUNS,menuScene,pause,explode,shotTo:(i,t)=>{shI=i;shT=t},HATCH,")
r("const c=new(window.AudioContext||webkitAudioContext)(),o=c.createGain()","const c=new Ctx(),o=c.createGain()")
# sound: Steam Audio's web build answers the sound card from JavaScript and came too late one time in eight, which was heard as crackle. Direction, walls and echo are now worked out by compiled code.
r("if(A){loadVoices();steam()}","if(A){SA=0;loadVoices();for(const k in BUF)bufKey(BUF[k])}")
i=s.index("function snd(n,p,vol=1,rate=1){");j=s.index("\n",i)
s=s[:i]+"""function snd(n,p,vol=1,rate=1){if(!A||!BUF[n]||S.sound!='On')return;let d=0,hid=false;if(p){t1.copy(p).sub(cam.position);d=t1.length();hid=d>2.5&&d<160&&!clear(cam.position.x,cam.position.y,cam.position.z,p.x,p.y+.3,p.z)}let gl=vol/(1+d*d/(n=='boom'?900:260));if(gl<.004)return;if(hid)gl*=.62;sndPlay({b:bufKey(BUF[n]),v:gl,r:rate*RR(.95,1.05),d:d/340,f:p?max(420,17000*exp(-d/38)*(hid?.18:1)):20000,l:vol>.4?1:0,p:p&&d>1?[+p.x.toFixed(2),+p.y.toFixed(2),+p.z.toFixed(2)]:0})}"""+s[j:]
r("const a=A.c,n=a.createBufferSource(),g=a.createGain(),f=a.createBiquadFilter(),p=a.createStereoPanner();n.buffer=buf;f.type='lowpass';let hid=false,pan=0;","let hid=false,pan=0;")
i=s.index("f.frequency.value=max(700,(hid?2300:11500)*exp(-d/60));p.pan.value=pan;const loud=");j=s.index("n.start(a.currentTime+(me?0:d/340),at,dur+.05)}",i)+len("n.start(a.currentTime+(me?0:d/340),at,dur+.05)}")
m=re.search(r"const loud=.*?\(hid\?\.6:1\);",s[i:j]).group(0)
s=s[:i]+m+"v.h=sndPlay({b:bufKey(buf,at,dur,!!buf.live),v:1.5*+S.vvol*loud/(1+(d/13)**2),r:1,d:me?0:d/340,f:max(700,(hid?2300:11500)*exp(-d/60)),l:o.radio?0:2,p:me||o.radio?0:[+x.toFixed(2),+(s.y+1.5).toFixed(2),+z.toFixed(2)]})}"+s[j:]
r("if(v&&v.g&&A){v.g.gain.setTargetAtTime(0,A.c.currentTime,t)}","if(v&&v.h&&A)SQ.push({h:v.h,t});")
i=s.index("function tankSound(){if(!A)return;");j=s.index("\n",i);s=s[:i]+"""function tankSound(){if(!A)return;const on=TK.on&&TK.alive&&!G.paused;if(!on){if(tkA){SQ.push({k:'tank',v:0});tkA=null}return}const c=A.c;if(!BUF.tank){const n=c.sampleRate*4,b=BUF.tank=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0);let l=0,q=0;for(let i=0;i<n;i++){const t=i/c.sampleRate;l+=((Math.random()*2-1)-l)*.09;const w=l*2.4*(.55+.45*abs(sin(t*2*PI*9.5)))+.5*((t*43%1)*2-1)+.4*(t*21.5%1<.5?1:-1);q+=(w-q)*.09;d[i]=q*.8*min(1,i/900,(n-i)/900)}}tkA=1;const d=hypot(TK.x-cam.position.x,TK.z-cam.position.z);SQ.push({k:'tank',b:bufKey(BUF.tank),v:+(.9/(1+(d/14)**2)).toFixed(4),r:+(.75+TK.v*.24).toFixed(3),f:max(420,3000*exp(-d/45)),p:[TK.x,TK.gy+1,TK.z]})}"""+s[j:]
s=s.replace("if(A&&A.lp)A.lp.frequency.setTargetAtTime(20000*(1-.965*min(1,P.ring||0)),A.c.currentTime,.1)}","if(A&&(G.enT=(G.enT||0)-dt)<0){G.enT=.12;const e=G.env||[.1,0,0,20];SQ.push({e:e.map(v=>+v.toFixed(2)),lp:Math.round(20000*(1-.965*min(1,P.ring||0))),vol:S.sound=='On'?+S.vol:0})}}")
# giving up: men of a good regiment do it singly, when they are cut off, hurt and have somebody on top of them; not because they are the last two
r("if(l.length<=2&&(G.ph!=3||G.wave>=3))for(const q of l)if(q.gun!='mg'&&!q.rd&&hypot(q.x-P.p.x,q.z-P.p.z)<24&&Math.random()<.45)later(RR(.6,2),()=>yieldUp(q))","")
r("function yieldUp(s){","""const giveIn=(s,lone,d)=>{let p=.02;if(s.rd)p+=.35;if(lone)p+=.10;if(s.hits)p+=.12;if(s.sup>1)p+=.06;if(!s.see)p+=.08;if(d<5)p+=.08;return p*(PH[G.ph].will??1)};
let gvT=0;function giveUps(dt){if((gvT-=dt)>0)return;gvT=2;const de=fighting('de');for(const s of de){if(s.gun=='mg'||s.rd||!s.alert)continue;let d=1e9;for(const u of fighting('us'))d=min(d,hypot(u.x-s.x,u.z-s.z));if(G.mode=='play')d=min(d,hypot(P.p.x-s.x,P.p.z-s.z));if(d>13)continue;const lone=!de.some(q=>q!==s&&hypot(q.x-s.x,q.z-s.z)<14);if(!lone||!(s.hits||s.sup>1.4||de.length<3))continue;if(Math.random()<giveIn(s,lone,d)*.16)yieldUp(s)}}
function yieldUp(s){""")
r("function mission(dt){","function mission(dt){giveUps(dt);")
# what they carry
r("/* patch up a wounded squadmate yourself */",open(D+'gear.js').read()+"/* patch up a wounded squadmate yourself */")
r("const need=r=>!l.some(s=>s.role==r);","const need=r=>!l.some(s=>s.role==r)&&!IT.some(i=>i.k==r)&&!(r=='radio'&&P.radio)&&(G.t-(G.t0||0)<20||r=='barmate');")
r("let t=a[1];s.hot=","s.rsv??=LOAD[s.gun]??9;if(s.rsv<=0&&!resupply(s)){if(Math.random()<.02)say(s,'amm',{cd:12});return true}s.rsv--;let t=a[1];s.hot=")
r("else for(const k in WEP)while(P.mags[k].length<4)P.mags[k].push(WEP[k].mag);P.nade=max(P.nade,2);P.smk=max(P.smk,1);","")
r("if(n)G.mort=min(3,G.mort+1);","")
r("Array({garand:10,thompson:5,carbine:8,bazooka:3,pistol:2}[k])","Array({garand:15,thompson:7,carbine:7,bazooka:3,pistol:2}[k])")
r("function radioNear(){return ","function radioNear(){return P.radio?pl:")
r("c.am=clamp(1-(s.nr||0)/9)","c.am=clamp((s.rsv??LOAD[s.gun]??9)/(LOAD[s.gun]||9))")
r("const s=close_(l.filter(s=>s.gun==P.w));if(!s||hypot(s.x-P.p.x,s.z-P.p.z)>9)return ans(rep,'noam');P.mags[P.w].push(WEP[P.w].mag);snd('clack',null,.6);later(.9,()=>note(P.w=='garand'?'He throws you a clip':'He throws you a magazine'));return ans(s,'toss',.3)","const s=close_(l.filter(s=>s.gun==P.w&&(s.rsv??LOAD[s.gun])>1));if(!s||hypot(s.x-P.p.x,s.z-P.p.z)>11)return ans(rep,'noam');return giveClip(s)")
r("aidCheck(dt);battlefield(dt);","aidCheck(dt);acts(dt);stepGear(dt);battlefield(dt);")
r("if(re){fit();kit();","if(re){IT.length=0;P.radio=0;for(const s of soldiers)s.fetch=null;fit();kit();")
s=s.replace("manUp(s,m)}}\n const fit=","manUp(s,m)}}\n const fit=")
# the gun comes back against you when there is a wall in the way, instead of going through it
r("const a=ss(0,1,P.ads);VMg.visible=G.mode=='play';" if "const a=ss(0,1,P.ads);VMg.visible=G.mode=='play';" in s else "a=ss(0,1,P.ads);VMg.visible=G.mode=='play';","a=ss(0,1,P.ads);VMg.visible=G.mode=='play';")
r("const b=P.kb>.35?1:0,open=","{const d_=t1;cam.getWorldDirection(d_);const hb=cast(cam.position.x,cam.position.y-.12,cam.position.z,d_.x,d_.y,d_.z,1.05),k_=hb?clamp((1.0-RES.t)/.62):0;P.wl=lerp(P.wl||0,k_,.22);const u=P.wl;if(u>.01){g.position.z+=u*.20;g.position.y-=u*.05;g.position.x-=u*.03;g.rotation.x+=u*.62;g.rotation.y+=u*.42}if(u>.55)P.wantAds=false}const b=P.kb>.35?1:0,open=")
# movement
r("if(e.code=='KeyC'){P.cr=P.pr||!P.cr;P.pr=false}if(e.code=='KeyZ'){P.pr=!P.pr;P.cr=false}","if(e.code=='KeyC')crouchKey();if(e.code=='KeyZ')proneKey();")
r("let psN=0,psV=1;function padSlow(){",open(D+'move.js').read()+"let psN=0,psV=1;function padSlow(){")
r("const sp=(run?5.2:P.pr?.75:P.cr?1.5:2.9)*","if(P.man){stepMan(dt);P.hurtT+=dt;P.kp*=exp(-dt*7.5);P.kb*=exp(-dt*13);P.shake*=exp(-dt*4.2);P.eye=lerp(P.eye,1.5,.15);return}if(P.sl>0){P.sl-=dt;if(P.sl<=0||!P.gr&&P.v.y<-2){P.sl=0;P.cr=!(run_&&keys.ShiftLeft)}}const sp=(run?5.8:P.pr?.95:P.cr?1.9:3.35)*")
r("if(P.gr&&keys.Space&&!keys.sp0){if(P.pr)","if(P.sl>0){const k=6.9*(.45+.55*P.sl/.78);P.v.x=P.sld[0]*k;P.v.z=P.sld[1]*k}if(P.div&&P.gr){P.div=0;P.v.x*=.35;P.v.z*=.35;P.shake=max(P.shake,.35);snd('thud',null,.7);rum(.6,.6,.18)}if(keys.Space&&!keys.sp0&&!P.pr&&vault()){keys.sp0=1;return}if(P.gr&&keys.Space&&!keys.sp0){if(P.sl>0){P.sl=0;P.cr=false;P.v.y=3.9;P.gr=false}else if(P.pr)")
r("else if(P.stm>.15&&P.leg<.3){P.v.y=3.5;","else if(P.stm>.15&&P.leg<.3){P.v.y=3.9;")
r("P.eye=lerp(P.eye,P.pr?.36:P.cr?1.02:","P.eye=lerp(P.eye,P.pr?.36:P.sl>0?.74:P.cr?1.02:")
s=s.replace("(run_&&keys.ShiftLeft)","keys.ShiftLeft&&(keys.KeyW||(navigator.getGamepads?.()?.[0]?.axes[1]??0)<-.4)")
# telephone poles that break, nerve, the record of the fight
i=s.index("const w=[],PL=[[-96,16.4]");i=s.index("PL=[",i);j=s.index("],top=[];for(const[x,z]of PL){",i)+1;k=s.index("const wire=(x0,z0,x1,z1)",j)
s=s[:j]+";poles(PL);\n "+s[k:]
r("function rebuild(){phClear();",open(D+'poles.js').read()+open(D+'heart.js').read()+"function rebuild(){phClear();polesUp();")
r(" physStep(dt);stepDoors(dt);"," physStep(dt);stepPoles(dt);if(G.mode=='play')stepNerve(dt);stepDoors(dt);")
r("phBlast(p,pw);doorBlast(p,pw);","phBlast(p,pw);doorBlast(p,pw);poleBlast(p,pw,br);for(const s of soldiers)if(!s.dead){const d=hypot(s.x-p.x,s.z-p.z);if(d<12*pw)shock(s,.15*(1-d/(12*pw)))}")
r("if(s.cnt)return;s.cnt=true;","if(s.cnt)return;s.cnt=true;felt(s);")
r("s.t<0&&s.sup<=0){s.cyc=","s.t<0&&s.sup<=0&&dares(s)){s.cyc=")
r("er=B.s*lv*(1+s.sup*1.3)*","er=B.s*lv*(1+s.sup*1.3)*(1+1.5*max(0,.70-nerve(s)))*")
r("if(d<5)p+=.08;return p*","if(d<5)p+=.08;if(nerve(s)<.3)p+=.10;return p*")
r("if(!lone||!(s.hits||s.sup>1.4||de.length<3))continue;","if(!(lone&&(s.hits||s.sup>1.4||de.length<3)||nerve(s)<.16&&d<9))continue;")
r("treat(s);roll();","treat(s);logStage();roll();");r("function win(){G.mode='win';","function win(){logStage();G.mode='win';")
r("G.time=G.lost=G.dU=G.dD=G.evac=0;","G.time=G.lost=G.dU=G.dD=G.evac=G.ran=G.rpT=G.rpU=G.rpD=0;G.rep=[];")
r("$('note').textContent='';G.fuse=0;","$('note').textContent='';G.fuse=0;if(G.rep){G.rep.length=min(G.rep.length,n);G.rpT=G.time;G.rpU=(G.dU||0)+G.lost;G.rpD=G.dD||0}")
r("case'calm':{const m=","case'calm':{if(G.t>(G.hrT||0)){G.hrT=G.t+15;heartens(15,.18)}const m=");r("case'thanks':return","case'thanks':if(G.t>(G.hrT||0)){G.hrT=G.t+15;heartens(15,.12)}return")
r("SQD,sqList,","SQD,sqList,tried,wound,report,nerve,needLoad,POL:()=>POL,snapPole,")
# running gets you up: from a crouch, from the ground
r("const run=(keys.ShiftLeft||touchI.mz>.93)&&f>.5","if(!keys.ShiftLeft)P.shA=0;else if(P.shA===0||P.shA===undefined)P.shA=P.ads>.3?2:1;if(P.shA==1&&f>.5&&P.ads<.3){P.shA=2;if((P.cr||P.pr)&&!(P.sl>0)&&P.hp>=16&&P.leg<.3&&!P.dr_&&P.stm>.04)P.cr=P.pr=false}const run=(keys.ShiftLeft||touchI.mz>.93)&&f>.5")
# a wounded leg: quick off it, slow off the good one, the knee giving, the body thrown over it and a hand held to the thigh
r("function moveTo(s,x,z,sp,dt){","function moveTo(s,x,z,sp,dt){if(s.limp)sp=min(sp,1.9)*(.68+.80*(s.lb||0))*(s.leg2?.7:1);")
r("const lm=this.limp?max(0,sin(this.ph+(this.limp==1?0:PI)))*sp:0;","const bq=this.limp==1?0:1;this.lb=this.limp?lerp(this.lb||0,gw>.2?ss(-.03,.05,g[5-bq][1]-g[4+bq][1]):0,1-exp(-dt*16)):0;const lm=this.lb*gw*.92,ls=this.limp?(bq?-1:1):0;")
r("pel.addScaledVector(gL,g[11][2]*gw);","pel.addScaledVector(gL,g[11][2]*gw);if(ls)pel.addScaledVector(L,ls*(lm*.045-(1-gw)*.05));")
r("che.y+=.52*cos(lean);","che.y+=.52*cos(lean);if(ls){che.addScaledVector(L,ls*(lm*.10-(1-lm)*.02*gw));che.addScaledVector(F,lm*.07);che.y-=lm*.02}")
r("  if(this.armed!==false&&this.rl>0){/* loading","  if(ls&&this.armed!==false&&this.aim<.35&&!(this.rl>0)&&!this.arm&&this.gun!='mg'&&this.st!='drag'){const w=ss(.35,.1,this.aim)*(1-ss(.4,.8,k));if(w>.02){t1.copy(pel).addScaledVector(L,ls*.12).addScaledVector(F,.13);t1.y-=.20;if(ls<0)t1.addScaledVector(F,.05);j[7].lerp(t1,w);if(w>.5&&this.hh&&this.hh[0])this.hh[0].on=-1}}\n  if(this.armed!==false&&this.rl>0){/* loading")
r("t1.y=floorAt(t1.x,t1.z,this.y+.2)+.085+max(0,a[1]);","t1.y=floorAt(t1.x,t1.z,this.y+.2)+.085+max(0,a[1])*(ls&&q==bq?.35:1);if(ls&&q==bq)t1.addScaledVector(L,ls*.035);")
r("+sin(P.bob*2)*.022*min(1,P.spd/4)*(1-P.ads*.7)","+sin(P.bob*2)*.022*min(1,P.spd/4)*(1-P.ads*.7)-P.leg*.075*(P.mor>0?.6:1)*max(0,sin(P.bob))*min(1,P.spd/1.3)*(P.pr?0:1)")
r("+sin(P.bob)*.004*P.run","+sin(P.bob)*.004*P.run+P.leg*.030*(P.mor>0?.6:1)*max(0,sin(P.bob))*min(1,P.spd/1.3)*(P.pr?0:1)")
# what each man has left: nobody starts full after days in the line, and a man near his last clip asks for more
r("s.rsv??=LOAD[s.gun]??9;","s.rsv??=s.f=='de'?Math.round((LOAD[s.gun]??9)*RR(.5,1)):LOAD[s.gun]??9;")
r("s.rsv--;let t=a[1];","s.rsv--;if(s.rsv==1&&Math.random()<.7)later(RR(4,8),()=>{if(!s.dead&&!s.rd&&!s.out&&s.rsv<=1){s.dryT=0;resupply(s)}});let t=a[1];")
# a man who cannot get to a casualty leaves it to somebody else for a while
r("if(!m||m.dead||!m.rd||s.t<0){if(m)m.hlp=null;s.st='plan';return true}","if(!m||m.dead||!m.rd||s.t<0||abs(m.y-s.y)>2.2&&hypot(m.x-s.x,m.z-s.z)<2){if(m){m.hlp=null;s.noA=G.t+30}s.st='plan';return true}")
r("||s.pt&&s.st=='aid'||s.gun=='mg')return false;","||s.pt&&s.st=='aid'||s.gun=='mg'||s.noA>G.t)return false;")
os.makedirs(D+'a',exist_ok=True)
# ---------- light from every muzzle and every fire
r("function muzzle(p,d,big=1){","function muzzle(p,d,big=1){G.lastShot=G.t;(G.FLS??=[]).push([p.x+d.x*.25,p.y+d.y*.25,p.z+d.z*.25,42*big,G.t]);if(G.FLS.length>24)G.FLS.shift();")
r("let fiT=0;","G.FIRES=FIRES;let fiT=0;")
# ---------- faces: every man keeps his own, and it carries what he has been through (see skin.gdshader)
r("if(!this.tone){const t=RR(.80,1.05);this.tone=[t*1.02,t,RR(.92,1.12)];this.fv=[R()*R()*1.3,R()*R()*1.3];if(R()<.4)this.fv.reverse()}","if(!this.tone||this.fsk!==this.man)faceNew(this);faceSet(this);")
r("class Soldier{constructor(","""/* the same name gives the same face in every battle */
const hashN=(n,k)=>{let h=2166136261^k*7919;for(const c of String(n))h=Math.imul(h^c.charCodeAt(0),16777619);h^=h>>>13;h=Math.imul(h,1274126177);return((h^h>>>16)>>>0)/4294967296};let fcN=0;
function faceNew(s){s.fsk=s.man;const n=s.man?s.man.n:s.tone?s.fid:(s.fid='x'+fcN+++R());s.fid=n;const t=.84+.21*hashN(n,1);s.tone=[t*1.02,t,.92+.20*hashN(n,2)];s.fsd=hashN(n,3);s.fcA=.6+.6*hashN(n,4);s.fcB=.6+.6*hashN(n,5);s.vet=s.f=='us'||s.f=='de'?.22+.72*hashN(n,6):.85;s.strs=0}
/* wear: how long he has been at it, 0 to 1. strain: this moment, 0 to 1 */
function faceSet(s){const k=s.man?skillOf(s.man):s.vet,civ=s.f!='us'&&s.f!='de',want=s.dead||civ?0:s.rd?1:clamp((s.sup||0)*.42+(s.hits?.35:0)+(s.alert?.10:0))*(1.15-.55*k);s.strs=lerp(s.strs||0,want,.06);if(!civ)s.fv=[max(0,(k-.28)*1.45)*s.fcA,max(0,(.95-k)*1.25)*s.fcB];else s.fv??=[s.fcA-.6,s.fcB-.6];
 s.fw=(s.f=='cw'?100000:0)+Math.round(clamp(s.strs)*9)*10000+Math.min(99,floor(s.fsd*100))*100+Math.round(clamp((k-.2)/.75)*99)+Math.round(clamp(((s.ml||0)-450)/1750+(s.dead?min(.35,(s.tD||0)*.004):0))*9)*1000000}
class Soldier{constructor(""")
r("m.ins.setXYZW(i,row,this.mo||0,this.fv[0],this.fv[1]);","m.ins.setXYZW(i,row,this.dead?this.mo||0:max(this.mo||0,this.strs*.30),this.fv[0],this.fv[1]);(m.xw??=[])[i]=this.fw;")
# no crown may grow through a house
r("T_[k].push({x,y:H(x,z)-.12,z,r:R()*7,s,c:_c.setHSL(.20+R()*.05,RR(.05,.18),RR(.62,.92)).getHex()});","const o_={x,y:H(x,z)-.12,z,r:R()*7,s,c:_c.setHSL(.20+R()*.05,RR(.05,.18),RR(.62,.92)).getHex()};if(k!='bush'&&HOUSES.some(h=>{const a=x-h.f.x,b=z-h.f.z,c=cos(h.f.a),q=sin(h.f.a);return hypot(max(0,abs(a*c-b*q)-h.w/2),max(0,abs(a*q+b*c)-h.d/2))<(k=='apple'?3.3:5.8)*s}))return;T_[k].push(o_);")
r("function report(){","function report(){const r_=report_();r_.men=[...cmRows(),...r_.men.filter(m=>!tried().some(c=>c.n==m[0]))];r_.cv=G.cvK||0;return r_}\nfunction report_(){")
# ---------- a body keeps its own size: whatever a wall or a ledge does to one joint, the next is never further off than the bone between them
r("const REST=(()=>{","const TREE_=[[0,1],[1,2],[1,3],[1,4],[0,9],[0,10],[3,5],[5,7],[4,6],[6,8],[9,11],[11,13],[10,12],[12,14]].map(([a,b])=>[a,b,LINKS.findIndex(l=>l[0]==a&&l[1]==b)]);function tidy(s){for(const[a,b,l]of TREE_){const A=s.j[a],B=s.j[b],L=s.len[l],dx=B.x-A.x,dy=B.y-A.y,dz=B.z-A.z,d=hypot(dx,dy,dz);if(d>L*.90&&d<L*1.06)continue;const o=s.o[b];if(d<1e-4){B.y-=L*.95;o.y-=L*.95;continue}const k=(d>L?L*1.05:L*.92)/d-1;B.x+=dx*k;B.y+=dy*k;B.z+=dz*k;o.x+=dx*k;o.y+=dy*k;o.z+=dz*k}}\nconst REST=(()=>{")
r("o.y=p.y-dy*k;o.z=p.z-dz*k}}}\n  if(!this.thd","o.y=p.y-dy*k;o.z=p.z-dz*k}}}\n  tidy(this);if(!this.thd")
# ---------- fire discipline: aimed shots take time, and only two or three men at once keep an empty window busy, in short strings with long gaps
r("s.cd=s.gun=='kar'?RR(1.7,2.5):s.gun=='mp40'?.12:s.gun=='lmg'?.125:s.gun=='carbine'?RR(.3,.6):RR(.45,.95);if(s.n<=0){s.st='hide';s.t=RR(.9,2.4)}","{const D_=s.lx!==undefined?hypot(s.lx-s.x,s.lz-s.z):30,q=!s.see?1.9:D_<13?.7:D_<32?1.35:2.2;if(!s.see)s.bfT=G.t;s.cd=s.gun=='kar'?RR(1.7,2.5)*max(1,q*.8):s.gun=='mp40'?.12:s.gun=='lmg'?.125:s.gun=='carbine'?RR(.3,.6)*q:RR(.45,.95)*q;if(s.n<=0){s.st='hide';s.t=s.see?RR(.9,2.4):RR(3.5,9);if(!s.see)s.bfR=G.t+RR(7,16)}}")
r("function fire(s,blind){","function busy(s){if(s.gun=='mg')return false;if(s.bfR>G.t)return true;let n=0;for(const q of soldiers)if(q!==s&&q.f==s.f&&!q.dead&&q.gun!='mg'&&G.t-(q.bfT??-9)<2.5)n++;return n>=2}\nfunction fire(s,blind){if(blind&&busy(s))return false;")
r("if(P.stm<.55||P.lung>0)snd('breath',null,.10+.28*(1-P.stm))}","if(P.stm<.22||P.lung>0)snd('breath',null,P.lung>0?.16:.07,RR(.78,.92))}")
# ---------- wounds as they are: see skin.gdshader and decal.gdshader for what they look like
r("alphaTest:.5,roughness:.16,polygonOffset:true,polygonOffsetFactor:-7","alphaTest:.5,roughness:.48,polygonOffset:true,polygonOffsetFactor:-7")
r("r:(rf?.17:.11)*(full()?1:.7),h:rf?RR(.009,.021):RR(.0045,.008),n:'x'}]","r:(rf?.17:.11)*(full()?1:.7),h:rf?(part=='h'?RR(.020,.034):part[0]=='l'?RR(.014,.026):RR(.010,.023)):RR(.0045,.008),n:'x'}]")
r("RES.n.clone(),RR(.30,.45)+RES.t*.22,'spat')}}","RES.n.clone(),RR(.30,.45)+RES.t*.22,'spat');/* whoever stands behind him wears it */if(full())for(const q of soldiers){if(q.wall_>6||q.dead)continue;const c=q.j[1],dx=c.x-at.x,dz=c.z-at.z,l=hypot(dx,dz);if(l<.15||l>1.9||(dx*n.x+dz*n.z)/l<.72)continue;q.wall_=(q.wall_||0)+1;const k=Math.random()<.4?'head':'torso',o=q.j[k=='head'?2:1];(q.wnew??=[]).push({k,at:o.clone().addScaledVector(n,-.14).add(V(rnd(.07),rnd(.09),rnd(.07))),r:RR(.03,.06),h:0,n:'sp'+q.wall_})}}}")
# ---------- the night before: what was done after the jump tells here
# ---------- footsteps: real boots on real ground (src/steps.py), yours and everybody else's near by
r("function snd(n,p,vol=1,rate=1){if(!A||!BUF[n]||S.sound!='On')return;","""let stU=null;const STEP=load_('a/steps.bin').then(r=>r.arrayBuffer()).then(b=>{stU=b}).catch(()=>{});
function stepLoad(){if(!stU||!A)return;const n=new DataView(stU).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(stU,4,n))),d=new Int16Array(stU,4+n);for(const k in h.s){const[o,l]=h.s[k],q=A.c.createBuffer(1,l,h.r),c=q.getChannelData(0);for(let i=0;i<l;i++)c[i]=d[o+i]/32768;BUF['st_'+k]=q;bufKey(q)}stU=null}
function underfoot(x,y,z){for(const h of HOUSES)if(h.rooms||h.fl>1){const[a,b]=toL(h,x,z);if(abs(a)<h.w/2&&abs(b)<h.d/2)return y-h.f.y>1.2?'board':'stone'}if(y>H(x,z)+.45)return'stone';return road(x,z).d<-.15?(globalThis.D44||globalThis.RURAL?'earth':'stone'):road(x,z).d<.9?'earth':'grass'}
function snd(n,p,vol=1,rate=1){if(n=='step'){stepLoad();const q=p||P.p;n='st_'+underfoot(q.x,q.y+(p?0:.05),q.z)+(Math.random()*5|0);vol*=p?.9:.62;rate=(rate>1.3?1.15:rate)*RR(.93,1.07)}if(!A||!BUF[n]||S.sound!='On')return;""")
r(" /* hand over hand: a dip"," /* hand over hand: a dip") if 0 else None
r("else{brain(s,dt);if(s.dead||s.rd)s.rag(min(dt,.033));else s.pose(dt)}","else{brain(s,dt);if(s.spd>.5&&!s.dead&&!s.rd&&(s.stD=(s.stD||0)+s.spd*dt)>(s.spd>3?1.7:1.35)){s.stD=0;const d=hypot(s.x-P.p.x,s.z-P.p.z);if(d<(s.spd>3?26:13))snd('step',V(s.x,s.y+.05,s.z),s.spd>3?.55:.30)}if(s.dead||s.rd)s.rag(min(dt,.033));else s.pose(dt)}")
# ---------- every man his own: rank, kit, hair, face blacking, a cigarette ----------
r("m=AS[h.name]={n:h.n};","m=AS[h.name]={n:h.n,gk:h.gk};")
r("I[i]=Math.round(m.C[i*4+3]/20)}","if(m.gk){I[i]=m.C[i*4+3]%10;(m.gp??=new Float32Array(m.n))[i]=floor(m.C[i*4+3]/10)}else I[i]=Math.round(m.C[i*4+3]/20)}if(m.gp)g.setAttribute('gp',new T.BufferAttribute(m.gp,1));")
r("const NAMES=['Pvt. Alden','Pvt. Brill','Cpl. Carrow','Pvt. Dunmore','Pvt. Ellery','Pfc. Farrow','Pvt. Gage','Sgt. Holloway','Pvt. Ives','Pfc. Jarrett','Pvt. Kell','Pvt. Lomax','Cpl. Marsh','Pvt. Nance','Pvt. Orr','Pfc. Pruitt','Pvt. Quill','Pvt. Rusk','Pvt. Sayer','Pvt. Tolland','Pvt. Upton','Cpl. Vance','Pvt. Weller','Pvt. Yates']","const NAMES=['Pvt. Alden','Sgt. Brill','Cpl. Carrow','Pvt. Dunmore','Sgt. Ellery','Pfc. Farrow','Pvt. Gage','Sgt. Holloway','Pvt. Ives','Pfc. Jarrett','Pvt. Kell','Sgt. Lomax','Cpl. Marsh','Pvt. Nance','T/5 Orr','Pfc. Pruitt','T/5 Quill','Pvt. Rusk','Sgt. Sayer','Pfc. Tolland','Pvt. Upton','Cpl. Vance','Cpl. Weller','Pfc. Yates']")
# the job goes to the man whose rank it is
r("const s=l.find(s=>!s.role||s.role=='rifle');if(s){s.role=r;","const s=byRank(l.filter(s=>!s.role||s.role=='rifle'),r);if(s){s.role=r;")
r("const s=l[0];SQD.fell.push","l.sort((a,b)=>rankOf(b.man?.n)-rankOf(a.man?.n));const s=l[0];SQD.fell.push")
r("function brain(s,dt){handle(s,dt);","function brain(s,dt){smokeTick(s,dt);handle(s,dt);")
JS_=open('/home/claude/gdc/man.js').read();i=s.index("function faceNew(s){");s=s[:i]+JS_+s[i:]
r("(m.xw??=[])[i]=this.fw;","(m.xw??=[])[i]=this.fw;manRow(this,row);")
# ---------- weight, gaze and sense ----------
JM_=open('/home/claude/gdc/weight.js').read();i=s.index("function moveTo(s,x,z,sp,dt){");s=s[:i]+JM_+s[i:]
r("const still=()=>{s.spd=lerp(s.spd,0,1-exp(-dt*12));s.vx=s.vz=0;s.y=lerp(s.y,floorAt(s.x,s.z,s.y+.1),.3)};","const still=()=>settle_(s,dt);")
r("if(d<.12){s.vx=s.vz=0;s.spd=lerp(s.spd,0,.3);return true}const v=min(sp,d/dt);let ax=dx/d,az=dz/d;","if(d<.12){settle_(s,dt);return true}/* ease into the last step, slow for a sharp corner, and cut it a little */const nx_=!s.stt&&s.path[1]&&s.path[0]&&s.path[0][0]==x&&!s.path[1][2]?s.path[1]:null;let ax=dx/d,az=dz/d,v=min(sp,sqrt(2*5.5*max(0,d-.08))+.3);if(nx_){const bx=nx_[0]-x,bz=nx_[1]-z,bl=hypot(bx,bz)||1,cs=(ax*bx+az*bz)/bl;v=min(sp,sqrt(2*5.5*d)+lerp(1.5,sp,ss(-.4,.8,cs)));if(d<1.1&&cs>-.5){const w=(1-d/1.1)*.45;ax=lerp(ax,bx/bl,w);az=lerp(az,bz/bl,w)}}")
r("const ac_=1-exp(-dt*(v<s.spd?5.5:3.4));s.vx=lerp(s.vx,ax*v,ac_);s.vz=lerp(s.vz,az*v,ac_);","{const ux=ax*v-s.vx,uz=az*v-s.vz,ul=hypot(ux,uz),am=(v<s.spd-.2?9:s.dash?7.5:5.5)*dt,k=ul>1e-4?min(1-exp(-dt*9),am/ul):0;s.vx+=ux*k;s.vz+=uz*k}")
r("s.spd=lerp(s.spd,hypot(s.x-ox,s.z-oz)/dt,.3);return d<.25}","s.spd=lerp(s.spd,hypot(s.x-ox,s.z-oz)/dt,1-exp(-dt*18));return d<(nx_?.45:.25)}")
r("if(moveTo(s,q[0],q[1],(s.dash?5.3:s.f=='us'?4.0:3.7)*(s.limp?.42:1),dt))s.path.shift();s.crT=s.dash?.30:.20;","if(moveTo(s,q[0],q[1],pace_(s)*(s.limp?.42:1),dt))s.path.shift();s.crT=s.dash?.30:quiet_(s)?(s.f=='us'&&P.cr&&G.mode=='play'?.45:.06):.20;")
r("face=[s.x+s.vx,s.z+s.vz];if(s.see&&s.f=='de'","if(hypot(s.vx,s.vz)>.6)face=[s.x+s.vx,s.z+s.vz];if(s.see&&s.f=='de'")
r("let a=((w-s.yaw+PI)%(2*PI)+2*PI)%(2*PI)-PI;s.yaw+=clamp(a,-dt*7,dt*7);","swing_(s,w,dt,s.see||s.dash);")
r("s.aim=lerp(s.aim,aim,1-exp(-dt*9))}","else{s.yv=(s.yv||0)*exp(-dt*9);s.yaw+=s.yv*dt}damp_(s,'aim',aim,aim>s.aim?12:9,dt);gaze_(s,dt)}")
r("this.cr=lerp(this.cr,this.crT,1-exp(-dt*8));","damp_(this,'cr',this.crT,this.sup>.6?13:9,dt);alive_(this,dt);")
r("case'plan':{still();","case'plan':{still();if(!mayMove(s)){s.st='hide';s.t=RR(.5,1.3);break}")
# breathing, and shifting his weight
r("j[3].copy(che).addScaledVector(SL,.185);j[3].y-=.035;","{const br=sin(this.brp),q=.0035+.011*this.puf;che.y+=br*q*.6;che.addScaledVector(F,br*q*.5);const w_=(1-gw)*(1-k)*(1-this.aim*.7);if(w_>.02){const u=sin(this.swT*.31)*.6+sin(this.swT*.13+2)*.6;pel.addScaledVector(L,u*.022*w_);che.addScaledVector(L,u*.014*w_);che.addScaledVector(F,sin(this.swT*.23+1)*.010*w_)}this.brU=max(0,br)*q}j[3].copy(che).addScaledVector(SL,.185);j[3].y-=.035-this.brU;")
# the head turns on its own
r("hfw=L_?tf:V(this.gd.x,0,this.gd.z);","hfw=L_?tf:V(this.gd.x,0,this.gd.z);if(!L_&&this.hy){const a=this.hy,c=cos(a),q_=sin(a),x=hfw.x,z=hfw.z;hfw.set(x*c+z*q_,0,z*c-x*q_);if(this.hp_){const l=hypot(hfw.x,hfw.z)||1;hu.addScaledVector(t1.set(hfw.x/l,0,hfw.z/l),-this.hp_).normalize()}}")
# the left hand comes up to the cigarette
r("  ik(j[4],j[8],.29,.27,V(-L.x*.6","  {const on=this.cig>0&&!(this.rl>0)&&this.aim<.3&&this.spd<.5&&!this.arm&&(this.cgB??9)<1.7;damp_(this,'cgH',on?1:0,5,dt);if(this.cgH>.01){{const hy=this.hy||0,c_=cos(hy),s_=sin(hy);t1.copy(j[2]).addScaledVector(F,.150*c_-.070*s_).addScaledVector(L,.150*s_+.070*c_);t1.y-=.135}t2.copy(j[7]).lerp(t1,this.cgH);t2.addScaledVector(F,sin(this.cgH*PI)*.07);j[7].copy(t2);if(this.cgH>.25&&this.hh&&this.hh[0])this.hh[0].on=-1}}\n  ik(j[4],j[8],.29,.27,V(-L.x*.6")
r("if(!q||s.t<0){s.st='hide';s.t=RR(.4,1.3);break}","if(!q||s.t<0){still();s.st='hide';s.t=RR(.4,1.3);break}")
# ---------- any gun on the ground can be picked up, and eats only its own ammunition ----------
r(" bazooka:{n:'M1A1 bazooka',","""/* theirs: nothing you carry fits any of these, so what you find on the dead is all there is */
 kar:{n:'Karabiner 98k',geo:pgeo('kar'),mag:5,res:0,rate:1.30,auto:false,ba:1,dmg:74,hip:[.105,-.122,-.31],ads:[0,-.0455,-.275],lh:[.0,-.046,-.20,.024],rh:[.03,-.03,.10],kick:1.35,spread:.026,snd:'kar',rel:3.0,fov:46,muz:[0,.014,-.77],ej:[.03,.03,-.04],mv:[0,0,0]},
 mp40:{n:'MP 40',geo:pgeo('mp40'),mag:32,res:0,rate:.118,auto:true,dmg:34,hip:[.105,-.120,-.27],ads:[0,-.0500,-.26],lh:[.0,-.06,-.06,.022],rh:[.04,-.066,.08],kick:.50,spread:.036,snd:'smg',rel:2.6,fov:50,muz:[0,.014,-.45],ej:[.03,.02,-.09],mv:[0,0,0]},
 lmg:{n:'M1919A4 machine gun',geo:pgeo('lmg'),mag:100,res:0,rate:.125,auto:true,hv:1,dmg:74,hip:[.15,-.215,-.26],ads:[.0,-.1330,-.30],lh:[.02,-.10,-.14,.022],rh:[.04,-.07,.18],kick:1.05,spread:.060,snd:'lmg',rel:8.5,fov:54,muz:[0,.020,-.78],ej:[.05,-.02,-.05],mv:[0,0,0]},
 mg:{n:'MG 42',geo:pgeo('mg'),mag:50,res:0,rate:.050,auto:true,hv:1,dmg:74,hip:[.15,-.190,-.24],ads:[.0,-.0790,-.24],lh:[.02,-.08,-.04,.022],rh:[.04,-.08,.08],kick:1.0,spread:.068,snd:'mg',rel:5.5,fov:54,muz:[0,.020,-.66],ej:[0,-.10,-.05],mv:[0,0,0]},
 bazooka:{n:'M1A1 bazooka',""")
r("for(const k in WEP){const w=WEP[k],g=w.g=new T.Group();","const NZ_=0,HMESH={bazooka:['carbine','garand'],kar:['garand','garand'],mp40:['thompson','thompson'],lmg:['carbine','garand'],mg:['carbine','garand']},GNAME={garand:'Garand',carbine:'carbine',thompson:'Thompson',kar:'K98k',mp40:'MP 40',lmg:'machine gun',mg:'MG 42',bazooka:'bazooka'};if(NZ_){Object.assign(GNAME,{garand:'Lee-Enfield',kar:'Gewehr 98',lmg:'Lewis gun',mg:'MG 08/15'});Object.assign(WEP.kar,{n:'Gewehr 98',ads:[0,-.0565,-.275],muz:[0,.017,-.90]});Object.assign(WEP.lmg,{n:'Lewis gun',mag:47,rate:.115,rel:5,ads:[0,-.1120,-.26],muz:[0,.045,-.82]});Object.assign(WEP.mg,{n:'MG 08/15',mag:100,rate:.125,rel:8,ads:[0,-.1080,-.26],muz:[0,.03,-.77]})}const clipW=k=>k=='garand'||k=='kar'?'clips':k=='mg'||k=='lmg'?'belts':'magazines';\nfor(const k in WEP){const w=WEP[k],g=w.g=new T.Group();")
r("if(k=='bazooka'){put(w.R,'carbineR',f.R,w.rh);put(w.L,'garandL',f.L,w.lh)}","if(HMESH[k]){put(w.R,HMESH[k][0]+'R',f.R,w.rh);put(w.L,HMESH[k][1]+'L',f.L,w.lh)}")
r("{garand:15,thompson:7,carbine:7,bazooka:3,pistol:2}[k])","{garand:15,thompson:7,carbine:7,bazooka:3,pistol:2}[k]??0)")
r("['carbine','garand','thompson'].includes(d.k)&&d.k!=P.have[0]","WEP[d.k]&&d.k!='pistol'&&d.k!=P.have[0]")
r("{carbine:'carbine',garand:'Garand',thompson:'Thompson'}[m.e.k]","GNAME[m.e.k]")
# what is in it is what he left in it; yours goes down in its place with what you left in yours
r("else{const o=P.have[0];P.have[0]=m.e.k;const k=m.e.k;m.e.obj.visible=false;swap(k)}","else{const o=P.have[0],k=m.e.k,at=m.e.p.clone(),am=m.e.am;m.e.obj.visible=false;m.e.am=undefined;const g=dropG[dgN++%dropG.length];g.swap(o);g.am=P.mag[o];g.spawn(at.setY(at.y+.35),new T.Quaternion().setFromAxisAngle(UP,P.yaw+1.2),V(rnd(.4),.3,rnd(.4)),V(rnd(1),rnd(1),rnd(1)));P.have[0]=k;P.mag[k]=clamp(am??Math.ceil(WEP[k].mag*RR(.3,1)),0,WEP[k].mag);P.mags[k]??=[];swap(k);if(!lots())note('What is in it is all you have. Look on the dead for more '+clipW(k))}")
r("g.swap(s.gun);s.dg=g;","g.swap(s.gun);g.am=s.am;s.dg=g;")
r("const w=P.w=='garand'?'clips':'magazines';if(s.dead||s.out)","const w=clipW(P.w);if(s.dead||s.out)")
r("${n} ${P.w=='garand'?'clips':'magazines'} from","${n} ${clipW(P.w)} from")
r("k=P.w=='garand'?'clip':'magazine';note(","k=clipW(P.w).slice(0,-1);note(")
# a machine gun from the hip goes everywhere; lying down behind its legs it goes where you look
r("P.pitch+=w.kick*.004;P.yaw+=rnd(w.kick*.008);","P.pitch+=w.kick*.004*(w.hv?P.pr?.25:P.cr?1.3:2.2:1);P.yaw+=rnd(w.kick*.008*(w.hv?P.pr?.3:P.cr?1.3:2.4:1));if(w.ba){const n_=P.fT;later(.28,()=>P.fT==n_&&snd('clack',null,.5));later(.72,()=>P.fT==n_&&snd('clack',null,.42))}")
r("const sp=(run?5.8:P.pr?.95:P.cr?1.9:3.35)*","const sp=(run?5.8:P.pr?.95:P.cr?1.9:3.35)*(WEP[P.w].hv?.74:1)*")
r("w.R.position.set(...w.rh);\n let L=","w.R.position.set(...w.rh);if(w.ba){/* his hand leaves the grip, lifts the bolt, draws it, and shuts it on the next round */const q=(t-(P.fT??-9)-.20)/.85,on=q>0&&q<1&&!P.rel,u=on?sin(PI*q):0,b=on?ss(.15,.42,q)-ss(.52,.80,q):0;w.R.position.set(w.rh[0]+u*.030,w.rh[1]+u*.055,w.rh[2]-u*.050+b*.085);w.R.rotation.set(0,0,-.35*u);g.rotation.z+=.11*u;g.position.y-=.012*u}\n let L=")
# ---------- fear, and a head that belongs to a body ----------
JF_=open('/home/claude/gdc/fear.js').read();i=s.index("function body(dt,run){");s=s[:i]+JF_+s[i:]
r("function body(dt,run){","function body(dt,run){fearStep(dt);")
r("+.005*P.sup+(P.mor>0?.0022:0))","+.005*P.sup+.0052*(P.fear||0)**2+(P.mor>0?.0022:0))")
r(" mk('step',.16,"," /* a heart heard from the inside: two soft knocks and nothing above them */mk('heart',.5,t=>{const k=(a,f,w)=>t>a?sin(2*PI*f*(t-a))*exp(-(t-a)*w)*min(1,(t-a)*90):0;return k(0,46,17)*.95+k(.17,58,24)*.55});mk('step',.16,")
r("+s*-.008*(1-P.ads),'YXZ');","+s*-.008*(1-P.ads),'YXZ');headCam();")
# ---------- weapons traced from museum photographs (hq/arms44): each has one baked skin (gun_<s>_c/n/o) and its bolt and trigger apart. k+'N' whole, 'A' frame, 'B' what runs back with the bolt, 'T' trigger
r("if(m.gp)g.setAttribute('gp'","if(m.uv&&I[0]>9)g.setAttribute('uv',new T.BufferAttribute(m.uv,2));if(m.gp)g.setAttribute('gp'")
r("const GUNS={};","/*WPN_*/const WPN_={garand:{s:'garand',t:.092,ads:-.0462,tg:[-.039,0],lock:1,by:'m1bay'},thompson:{s:'thompson',t:.094,ads:-.0448,z:-.33,tg:[-.029,.004],lock:1,open:1,mz:-.38,mt:[0,-.185,-.055]},carbine:{s:'carbine',t:.065,ads:-.0370,tg:[-.028,.001],mz:-.58,mt:[0,-.085,-.083]},pistol:{s:'m1911',t:.046,ads:-.0303,tg:[-.013,.016],lock:1,mz:-.13,mt:[-.01,-.10,.07]},kar:{s:'kar98k',t:.105,ads:-.0372,rh:[.004,-.018,.010],tg:[-.038,.002],turn:1.25,mz:-.77,mt:[0,.075,-.09]},mp40:{s:'mp40',t:.145,ads:-.0455,tg:[-.045,.001],open:1,mz:-.54,mt:[0,-.215,-.257]},mg:{s:'mg42',t:0,ads:-.0882,tg:[-.027,.010],mz:-.82,mt:[-.09,-.05,-.08]},lmg:{s:'m1919',t:.085,ads:-.1006,tg:[.011,.170],mz:-.75,mt:[-.09,-.03,-.12]},bazooka:{s:'bazooka',t:0,ads:-.0940,tg:[-.025,.002]},nade:{s:'mk2'}};/*WPN_*/for(const k in WPN_)if(!AS[k+'N'])delete WPN_[k];const GUNS={};")
r("GUNS[k]=pgeo(touch?k+'1':k);const gunM=rigid({ws:7})","GUNS[k]=pgeo(WPN_[k]?k+'N':touch?k+'1':k);const gunM=rigid({ws:7}),GMT=Object.fromEntries(Object.keys(WPN_).map(k=>[k,rigid({ws:7,skin:WPN_[k].s})]))")
r("new T.InstancedMesh(GUNS[k],gunM,MAXS)","new T.InstancedMesh(GUNS[k],GMT[k]||gunM,MAXS)")
r("new T.Mesh(GUNS[k],gunM);m.castShadow=m.receiveShadow=true;m.name=k","new T.Mesh(GUNS[k],GMT[k]||gunM);m.castShadow=m.receiveShadow=true;m.name=k")
r("w.bolt.visible=false;","w.bolt.visible=false;if(WPN_[k]){const q=WPN_[k],M_=rigid({id:.55,ws:14,skin:q.s});w.real=q;if(q.rh)w.rh=w.rh.map((v,i)=>v+q.rh[i]);if(q.lh)w.lh=w.lh.map((v,i)=>i<3?v+q.lh[i]:v);w.ads=[w.ads[0],q.ads,q.z||w.ads[2]];if(q.mz)w.muz=[w.muz[0],w.muz[1],q.mz];w.body.geometry=pgeo(k+'A');w.body.material=M_;if(q.by&&AS.bayA){w.by=vmesh(pgeo('bayA'),q.by===1?M_:rigid({id:.55,ws:14,skin:q.by}),g);w.by.visible=false}g.remove(w.bolt);w.bolt=AS[k+'B']?vmesh(pgeo(k+'B'),M_,g):new T.Group();if(AS[k+'M'])w.mg_=vmesh(pgeo(k+'M'),M_,g);if(AS[k+'T']){w.tg=vmesh(pgeo(k+'T'),M_,g);w.tg.position.set(0,...q.tg)}}")
r("w.bolt.position.z=(max(b,open*","if(w.tg)w.tg.rotation.x=lerp(w.tg.rotation.x,P.trig?-.17:0,.55);if(w.real){const q=w.real,e=open&&!(r>.8);/* an open bolt waits at the back and goes forward to fire; a closed one is thrown back by the shot */if(q.turn){/* lift, draw, push home, close: with the hand that does it */const T_=(G.t-(P.fT??-9)-.20)/.82,on=T_>0&&T_<1&&!r,a=q.turn*(on?ss(.05,.20,T_)-ss(.82,.95,T_):r?ss(.04,.12,r)-ss(.86,.94,r):0),d=on?ss(.20,.44,T_)-ss(.52,.80,T_):r?ss(.10,.18,r)-ss(.76,.86,r):0;w.bolt.rotation.z=a;w.bolt.position.set(.017*sin(a),.017*(1-cos(a)),q.t*d)}else w.bolt.position.z=q.t*(q.open?(e?(q.lock?1:0):1-ss(.30,.72,P.kb)):max(ss(.30,.72,P.kb),q.lock&&e?1:0));if(w.mg_)w.mg_.position.set(0,0,0)}else w.bolt.position.z=(max(b,open*")
r("tgt=P.w=='garand'?[.0,.075,.015]","tgt=w.real?.mt||P.w=='garand'?w.real?.mt||[.0,.075,w.real?-.055:.015]")
r("k=='garand'?[box(.018,.03,.036,0,0,0,'#77776f'),...[0,1,2,3].map(i=>tubeZ(.0048,-.03,.045,0,-.012+i*.008,'#b98d45',.003,8))]","WPN_[k]?.turn?[box(.0125,.058,.010,0,0,.036,'#6a6b66'),...[0,1,2,3,4].flatMap(i=>{const y=-.0236+i*.0118;return[tubeZ(.0059,-.040,.012,0,y,'#b08742',.0057,12),tubeZ(.0057,.012,.020,0,y,'#b08742',.0043,12),tubeZ(.0040,.020,.040,0,y,'#a8683c',.0012,10)]})]:k=='garand'?[box(.0225,.040,.030,0,-.002,.020,'#5d5f5c'),...[0,1,2,3,4,5,6,7].flatMap(i=>{const x=i%2?.0056:-.0056,y=-.021+(i>>1)*.0118+(i%2)*.0052;return[tubeZ(.0059,-.043,.010,x,y,'#b08742',.0057,12),tubeZ(.0057,.010,.018,x,y,'#b08742',.0043,12),tubeZ(.0039,.018,.042,x,y,'#a8683c',.0009,10)]})]")
r("if(r>.28&&r<.6){w.clip.visible=true;","if(w.real?.up)L.y+=dn*.66;if(w.mg_&&!w.real.keep){/* the magazine goes and comes with his hand; the empty one is let fall */w.mg_.position.set(0,dn*(w.real.up?.34:-.32),dn*.10);w.mg_.visible=!(r>.26&&r<.36)}else if(r>.28&&r<.6){w.clip.visible=true;")
r("nadeG=pgeo('nade')","nadeG=pgeo(AS.nadeN?'nadeN':'nade')")
r("new T.Mesh(nadeG,gunM)","new T.Mesh(nadeG,GMT.nade||gunM)")
r("vmesh(nadeG,vRig)","vmesh(nadeG,WPN_.nade?rigid({id:.55,ws:14,skin:WPN_.nade.s}):vRig)")

# ---------- the bayonet, and the butt when there is none
r("function swap(k){if(!k||","function swap(k){if(P.stb||P.fix)return;if(!k||")
r("function reload(){const w=WEP[P.w];if(","function reload(){const w=WEP[P.w];if(P.stb||P.fix||")
r("/* something to get over straight in front:","""/* Close quarters. A bayonet is fixed by hand, once, and stays on. With one the rifle is a spear: it kills by bleeding, quietly and not at once. Without one there is the butt. */
let bayOn=/*BAY*/false/*BAY*/,stab=false,bayT=false;const byUp=()=>!!WEP[P.w].by&&bayOn;
function reachMan(R){const d=V();cam.getWorldDirection(d);const o=cam.position;let b=null,bs=9;for(const s of soldiers){if(s.dead||s.f!='de')continue;const c=s.j[1],x=c.x-o.x,y=c.y-o.y,z=c.z-o.z,h=hypot(x,z);if(h>R||abs(c.y-o.y)>1.9)continue;const a=(x*d.x+z*d.z)/((h||1)*(hypot(d.x,d.z)||1));if(a<(h<1?.55:s.st=='yield'||s.rd?.95:.86)||!clear(o.x,o.y,o.z,c.x,c.y+.1,c.z))continue;const q=h+(1-a)*4+(s.rd?1:0)+(s.st=='yield'?3:0);if(q<bs){bs=q;b=s}}return b}
function bayonet(){if(G.mode!='play'||G.paused||P.man||P.lad||P.nt||P.sw||P.stb||P.fix||P.sl>0)return;const w=WEP[P.w],s=reachMan(3.4);if(w.hv&&!w.by)return;P.rel=0;P.wantAds=P.mAds=false;if(w.by&&!bayOn&&!s){P.fix=.0001;snd('click',null,.35,.7);return}
 P.stb=.0001;P.stT=s;P.stK=byUp()?1:0;P.stH=0;P.stm=max(0,P.stm-.07);snd('breath',null,.55,1.5)}
function strike(){const B=P.stK,d=V();cam.getWorldDirection(d);const o=cam.position,R=B?2.45:1.75;let s=P.stT&&!P.stT.dead&&hypot(P.stT.x-o.x,P.stT.z-o.z)<R?P.stT:reachMan(R),h=rayHit(o,d,R+.2,null,true);if(h&&h.s.f!='de')h=null;if(h)s=h.s;
 if(!s){cast(o.x,o.y-.1,o.z,d.x,d.y,d.z,B?1.9:1.1);if(RES.b){const e=o.clone().addScaledVector(d,RES.t);if(RES.b!='ground'&&RES.b.m!='ground')snd('clack',e,.8,.8);P.shake=max(P.shake,.25);rum(.4,.3,.1)}return}
 const pt=h?h.part:s.j[1].y-s.y<.5?'c':d.y<-.35&&!s.rd?'g':'c',at=h?o.clone().addScaledVector(d,h.t):s.j[1].clone().addScaledVector(d,-.14),imp=d.clone().multiplyScalar(1.5);P.stH=1;P.shake=max(P.shake,.35);rum(.7,.6,.18);alarm(s.x,s.z,7);
 if(B){s.graze=false;stab=true;wound(s,pt[1]=='L'||pt[1]=='R'?52:78,imp,at,true,pt);stab=false;P.stB=min(1,(P.stB||0)+.5);return}
 snd('hit',at,.8,.55);if(s.st=='yield')return note('He had surrendered');if(s.rd){if(s.mode=='dazed')s.wk=max(s.wk,6);s.jerk=1;return}
 s.hp-=34;s.alert=true;if(s.hat!==false&&Math.random()<.6)flyHat(s,imp);if(s.hp<=0)return wound(s,40,imp,at,true,'h');say(s,'x_hit',{hit:1,force:1});goDown(s,{out:false,mode:'dazed',wk:RR(6,11),bleed:1e9,imp,at,drop:false});mark(false)}
function stepBay(dt){if(!bayT&&bayT!==null){const s=reachMan(4);if(s&&s.st!='yield'&&!s.rd&&(WEP[P.w].by||!WEP[P.w].hv)){bayT=null;note(WEP[P.w].by?'Press 3 for the bayonet':'Press 3 to use the butt')}}
 if(P.fix){const o=P.fix;P.fix+=dt/1.7;if(o<.34&&P.fix>=.34)snd('click',null,.4,.8);if(o<.66&&P.fix>=.66){bayOn=true;snd('clack',null,.7,1.2)}if(P.fix>=1)P.fix=0;P.cd=max(P.cd,.1)}
 if(P.stb){const o=P.stb,T_=P.stT;P.stb+=dt/(P.stK?P.stH?1.05:.88:.80);P.cd=max(P.cd,.1);P.wantAds=false;if(T_&&!T_.dead&&o<.32){const x=T_.x-P.p.x,z=T_.z-P.p.z,l=hypot(x,z)||1,w=P.stK?1.45:1.0;if(l>w){const v=min(5,(l-w)*7);P.v.x=x/l*v;P.v.z=z/l*v}const e=mod(Math.atan2(-x,-z)-P.yaw+PI,2*PI)-PI;if(abs(e)<.6)P.yaw+=e*min(1,dt*9)}if(o<.30&&P.stb>=.30)strike();if(P.stb>=1)P.stb=0}}
/* something to get over straight in front:""")
r(" const stp=max(1,Math.ceil(hypot(P.v.x,P.v.z)*dt/.12));"," stepBay(dt);const stp=max(1,Math.ceil(hypot(P.v.x,P.v.z)*dt/.12));")
r("if(e.code=='KeyH')smokeN();","if(e.code=='KeyH')smokeN();if(e.code=='Digit3')bayonet();")
r("if(e.button==0)P.trig=true;if(e.button==2)","if(e.button==1||e.button>2)bayonet();if(e.button==0)P.trig=true;if(e.button==2)")
r("s.wnew=[{k,at:at.clone(),r:.075,h:.0042}","s.wnew=stab?[{k,at:at.clone(),r:.10,h:.0125}]:[{k,at:at.clone(),r:.075,h:.0042}")
r("if(!rf&&Math.random()<.45)s.wnew.pop()","if(!stab&&!rf&&Math.random()<.45)s.wnew.pop()")
r(" /* pull the gun in when the muzzle would go through a wall */",""" if(w.by)w.by.visible=bayOn||P.fix>.48;
 if(P.fix){/* butt down beside the boot, muzzle up in front of him, and the left hand brings the bayonet on to it */const f=P.fix,u=ss(0,.22,f)-ss(.80,1,f),l=ss(.05,.26,f)-ss(.78,.96,f),on=ss(.48,.66,f);g.position.y-=.26*u;g.position.x-=.09*u;g.position.z+=.22*u;g.rotation.x+=.72*u;g.rotation.y+=.16*u;w.L.position.set(lerp(w.lh[0],0,l),lerp(w.lh[1],-.045,l)-(f<.48?ss(.26,.36,f)-ss(.38,.48,f):0)*.35,lerp(w.lh[2],-.70,l)-(1-on)*.10*l);w.by.position.z=-.10*(1-on)}else if(w.by)w.by.position.z=0;
 if(P.stb){const k=P.stb,bk=ss(0,.16,k)-ss(.17,.29,k),hd=P.stH?.14:0,th=ss(.17,.30,k)-ss(.46+hd,.84,k);if(P.stK){g.position.x-=(h[0]*pt*.45)*th;g.position.y+=-.02*bk+.012*th;g.position.z+=.15*bk-.19*th;g.rotation.x+=-.05*bk-.05*th;g.rotation.y+=.03*th;const ro=.45*th*(P.stH?1+.4*ss(.32,.44,k):1);g.rotation.z-=ro;w.L.rotation.z+=ro*.9}else if(P.w=='pistol'){g.position.y+=.10*bk-.06*th;g.position.z+=.06*bk-.10*th;g.rotation.x+=.8*bk-.35*th}else{g.position.x-=.02*bk+.10*th;g.position.y+=.05*bk+.06*th;g.position.z+=.06*bk-.20*th;g.position.x-=.10*th;g.rotation.y+=.30*bk+2.5*th;g.rotation.x+=.20*bk+.10*th;g.rotation.z+=.35*th}}
 /* pull the gun in when the muzzle would go through a wall */""")
r(" {const put=(p,n,h,at)=>{const m=vmesh(pgeo(n),vRig,p)",""" {/* the sleeve goes on up to the elbow, so that an arm at full stretch does not end in the air */const long=n=>{const c=LARM[n];if(c)return c;const g=pgeo(n).clone(),a=g.attributes.position,N=a.count,A=new Float32Array(N*3),v=V();let far=0;for(let i=0;i<N;i++){v.fromBufferAttribute(a,i).toArray(A,i*3);far=max(far,v.length())}const x=V();let m=0;for(let i=0;i<N;i++){v.fromArray(A,i*3);if(v.length()>far*.93){x.add(v);m++}}x.multiplyScalar(1/m).normalize();for(let i=0;i<N;i++){v.fromArray(A,i*3);const t=clamp((v.dot(x)/far-.70)/.30);if(t>0)v.addScaledVector(x,.55*t*t).toArray(A,i*3)}g.setAttribute('position',new T.BufferAttribute(A,3));return LARM[n]=g};const put=(p,n,h,at)=>{const m=vmesh(long(n),vRig,p)""")
r("for(const k in WEP){const w=WEP[k],g=w.g=new T.Group();","const LARM={};for(const k in WEP){const w=WEP[k],g=w.g=new T.Group();")
# a slow frame is caught up in two steps, so that the fight keeps its pace
r("const dt=clamp(raw,.002,.05);if(free_look&&!G.paused)turn(ex*dt*900,ey*dt*600);G.tick(dt);","const dt=clamp(raw,.002,.05);if(free_look&&!G.paused)turn(ex*dt*900,ey*dt*600);G.tick(dt);if(raw>.056&&raw<.5&&(BRG.think||0)<45&&G.mode=='play'&&!G.paused)G.tick(min(.05,raw-.05));")
# ---------- honest eyes
i=s.index("const LEAF=new Map();for(const[k,x,y,z,sc]of TREES)");j=s.index("const spdOf=t=>t.player",i)
s=s[:i]+"const LEAF=new Map();\n"+open('/home/claude/gdc/eyes.js').read()+s[j:]

# ---------- men who think together, and only with what they know
r("if(G.calm>0){s.see=false;return}","if(G.calm>90){s.see=false;return}")
r("if(d<36||G.shots>0||G.calm<=0)","if(d<36||G.shots>0||G.calm<=0||G.t-(G.lastShot??-99)<2)")
r("learn(s,t,t2.x+rnd(e),t2.y,t2.z+rnd(e),'hear')}","learn(s,t,t2.x+rnd(e),t2.y,t2.z+rnd(e),'hear')}/* running feet, when it is quiet enough to hear them */else if(d<15&&spdOf(t)>3&&shot>3&&!K.has(t)&&din(s.x,s.z)<.6&&Math.random()<.25)learn(s,t,t2.x+rnd(3),t2.y,t2.z+rnd(3),'hear')")
r("*lowOf(t)*(sp>2.4?1.7:sp<.3?.65:1)","*lowOf(t)*exp(-tau_*1.3)*(sp>2.4?1.7:sp<.3?.65:1)")
r("const sco=d*(t.player?.85:1)*(t===s.tgt?.8:1)","const sco=d*(t===s.tgt?.8:1)*(!t.player&&(t.gun=='lmg'||t.gun=='mg')?.7:1)*(shot<2?.75:1)")
i=s.index("if(!s.see&&G.t-(s.cs||-99)>20){s.cs=G.t;");j=s.index("s.tgt=b;s.see=true;",i)
s=s[:i]+"if(!s.see&&G.t-(s.cs||-99)>(s.ct===b?14:4)){s.cs=G.t;s.ct=b;const x={...K.get(b)},q_=quiet_(s)&&hypot(x.x-s.x,x.z-s.z)>25;/* unseen himself, he points instead of shouting */if(!q_)later(RR(.1,.5),()=>say(s,b.gun=='mg'&&s.f=='us'?'mg':'contact',{cd:5}));later(RR(.6,1.2),()=>spread(s,b,x,!q_))}"+s[j:]
r("if(!s.alert)alarm(s.x,s.z,26,s.f);","")
r("if(t.dead||t.out||G.t-o.t>28)","/* he may be shooting at a man who is already down: nobody has told him */if((t.dead||t.out)&&o.src=='see'&&G.t-o.t<2.5||G.t-o.t>28)")
# nobody is sent after the player
i=s.index("function hunt(dt){");j=s.index("\n",i);s=s[:i]+"function hunt(dt){}"+s[j:]
# the field gun fires at whoever its crew can see
i=s.index("if(!G.fuse){if(G.shellT<0){const a=V(");j=s.index("G.shellT=RR(6.5,9);const v=V(",i);q=s[i:j]
q2=q.replace("const a=V(","const a=V(",1).replace(",dx=P.p.x-a.x,dz=P.p.z-a.z,l=hypot(dx,dz);if(l>9&&l<62&&(dx*fx+dz*fz)/l>.90&&clear(a.x,a.y,a.z,P.p.x,P.p.y+1.2,P.p.z)){",",W_=[...fighting('us').map(s=>({x:s.x,y:s.y,z:s.z})),{x:P.p.x,y:P.p.y,z:P.p.z}].filter(o=>{const dx=o.x-a.x,dz=o.z-a.z,l=hypot(dx,dz);return l>9&&l<62&&(dx*fx+dz*fz)/l>.90&&sees(a.x,a.y,a.z,o.x,o.y+1.2,o.z)}),U_=W_[Math.random()*W_.length|0],l=U_?hypot(U_.x-a.x,U_.z-a.z):0;if(U_){")
assert q!=q2;s=s[:i]+q2+s[j:]
r("G.shellT=RR(6.5,9);const v=V(P.p.x+rnd(2.4),P.p.y+.9,P.p.z+rnd(2))","G.shellT=RR(6.5,9);const v=V(U_.x+rnd(2.4),U_.y+.9,U_.z+rnd(2))")
# harassing fire falls on the ground between the two sides, not on one man
r("const a=Math.random()*7,r=RR(10,24),n=2+Math.random()*3|0;","const A_=PH[G.ph].cp,M_=PH[G.ph].m,f_=RR(-.1,1),cx=lerp(A_[0],M_[0],f_)+rnd(26),cz=lerp(A_[1],M_[1],f_)+rnd(26),n=2+Math.random()*3|0;")
r("shell(clamp(P.p.x+cos(a)*r+rnd(6),XB[0]+3,XB[1]-3),clamp(P.p.z+sin(a)*r+rnd(6),ZB[0]+3,ZB[1]-3),'none',.95)","shell(clamp(cx+rnd(7),XB[0]+3,XB[1]-3),clamp(cz+rnd(7),ZB[0]+3,ZB[1]-3),'none',.95)")
# where a man goes, and when
r("function anchor(s){if(s.f=='us'){","function anchor(s){if(s.tk&&G.mode=='play')return[s.tk.x,s.tk.z,s.tk.r];if(s.f=='us'){")
r("if(!(s.kn&&s.kn.size)&&G.t-(G.lastShot??-99)>6)return true;let n=0;","if(!(s.kn&&s.kn.size)&&G.t-(G.lastShot??-99)>6)return true;const pl_=s.grp?.p;if(pl_&&s.tk){if(s.tk.m=='base'){if(hypot(s.x-s.tk.x,s.z-s.tk.z)<s.tk.r+2)return false}else if(pl_.mvS?.has(s)){if(pl_.go)return true;return(s.mvW=(s.mvW||0)+1)>9&&!(s.mvW=0)}else return false}let n=0;")
r("case'plan':{still();if(!mayMove(s))","case'plan':{still();{const F=form_(s);if(F){s.cv=null;s.hs=null;s.form=1;s.fmT=1;s.path=pathS(s,F[0],F[1]);s.low=true;s.st='run';s.t=9;s.cyc=0;s.dash=0;break}s.form=0}if(!mayMove(s))")
r("case'run':{s.crT=.12;const q=s.path[0];","case'run':{s.crT=.12;if(s.form&&(s.fmT-=dt)<0){s.fmT=RR(.6,1);const F=form_(s);if(F){s.path=pathS(s,F[0],F[1]);s.t=9}else if(s.kn?.size||G.t-(G.lastShot??-99)<2){s.form=0;s.st='plan';s.t=0;break}}const q=s.path[0];")
r("case'hide':{still();s.crT=1;aim=.25;face=T_;","case'hide':{still();s.crT=1;aim=.25;face=T_;if(!T_&&s.form&&G.hd!==undefined&&s.wtc!==undefined&&quiet_(s)){const a_=G.hd+s.wtc;face=[s.x+sin(a_)*5,s.z+cos(a_)*5];s.crT=P.spd>.5?.3:.62;aim=.1;if(form_(s)){s.st='plan';s.t=0;break}}")
r("(s.f=='us'&&(s.od?.f&&canSup(s)||s.ord?.m=='go'&&s.tm!==G.bd&&canSup(s)))","(s.od?.f&&canSup(s)||s.f=='us'&&s.ord?.m=='go'&&s.tm!==G.bd&&canSup(s))")
r("(G.ord?.m||'follow')=='follow'&&hypot(s.x-P.p.x,s.z-P.p.z)>26&&s.t<.3","!s.tk&&(G.ord?.m||'follow')=='follow'&&hypot(s.x-P.p.x,s.z-P.p.z)>26&&s.t<.3")
# the second half goes when the first half's fire is working, not when a clock says so
r("G.bt=(G.bt||0)-dt;if(G.bt<0){G.bt=RR(6.5,9);","G.bt=(G.bt||0)-dt;const ou_=fighting('us'),fr_=ou_.some(s=>s.tm!==G.bd&&G.t-(s.fT??-99)<2.5),kn_=new Set();for(const s of ou_)if(s.kn)for(const t of s.kn.keys())kn_.add(t);let qt_=99;for(const t of kn_)qt_=min(qt_,G.t-firedOf(t));if(G.bt<0&&(!kn_.size||fr_&&qt_>.9||qt_>4||G.bt<-9)){G.bt=RR(4.5,7);")
# firing through what only hides
r("const canSup=s=>s.src=='see'&&G.t-(s.sT??-99)<5||","/* he keeps at it longer if all that hides the man is leaves or smoke: a bullet does not care */const softT=s=>{if(G.t-(s.sfA??-9)>.7){s.sfA=G.t;eyeOf(s,t3);s.sf=s.lx!==undefined&&shootable(t3.x,t3.y,t3.z,s.lx,s.ly-.1,s.lz)}return s.sf?10:3.5};const canSup=s=>s.src=='see'&&G.t-(s.sT??-99)<softT(s)||s.src=='hear'&&G.t-(s.sT??-99)<1.6&&softT(s)>5&&hypot(s.lx-s.x,s.lz-s.z)<45||")
r("if(G.mode=='play')stepNerve(dt);","if(G.mode=='play')stepNerve(dt);stepTac(dt);")
i=s.index("function bounds(dt){");s=s[:i]+open('/home/claude/gdc/tac.js').read()+s[i:]
# ---------- lived-in places
# behind the houses it is June, and green; only what wheels and boots use is bare
r("TOWN(x,z)>.45&&R()<.93","TOWN(x,z)>.45&&R()<(r.d>6.5?.22:.93)")
r("let e=tw*.75+ss(2.4,.2,r.d)*.45;","let e=tw*lerp(.75,.16,ss(5,10,r.d))+ss(2.4,.2,r.d)*.45;")
r(" pr('trunk',-49,1.5,.5,1.3,",""" /* by every door and wall */HOUSES.forEach((h,hi)=>{const W_=h.w/2,D_=h.d/2;if(!inside(h.f.x,h.f.z,2))return;for(const[k,L]of[['e',D_],['c',D_],['a',W_],['b',W_]]){if(R()<.42)continue;let q=RR(-L+.6,L-.6);for(let i=0,n=1+floor(R()*3);i<n;i++){const[x,z]=at(hi,k,q,.42+R()*.15);q+=RR(.55,.9);if(road(x,z).d<.15||inHouse(x,z,.05)||byDoor(x,z,1.2)||boxes.some(b=>b.hx<30&&b.m=='wood'&&hypot(b.x-x,b.z-z)<.7))continue;const t=['barrel','cask','bucket','basket','basket','bucket','barrel','mcrate'][floor(R()*8)];t=='barrel'||t=='cask'?pr(t,x,z,R()*7,1,{b:BR}):pr(t,x,z,R()*7,t=='mcrate'?1.2:1)}}});
 pr('trunk',-49,1.5,.5,1.3,""")
i=s.index("/* places a soldier can shelter: beside low walls");s=s[:i]+"/*L44*/"+open('/home/claude/gdc/live44.js').read()+"/*L44*/\n"+s[i:]
r("if(G.mode=='play')stepNerve(dt);","if(G.mode=='play')stepNerve(dt);stepHens(dt);")

# ---------- hand to hand, houses, rifle grenades
r("/* something to get over straight in front:",open('/home/claude/gdc/melee.js').read()+"/* something to get over straight in front:")
r("if(hurtStates(s,dt)){s.tchk=.2;return}","if(hurtStates(s,dt)){s.tchk=.2;s.mel=s.chg=null;s.og=max(0,(s.og||0)-dt*3);return}if(melee_(s,dt)||house_(s,dt)){gaze_(s,dt);return}")
r("this.gp.copy(a1).lerp(a0,pa);","this.gp.copy(a1).lerp(a0,pa);onGuard(this,F,L,R_,che,gd,dt);")
r("+.18*k+this.fo*.85;","+.18*k+this.fo*.85+(this.og||0)*(.10+(this.mel?.34*(ss(.2,.36,this.mel.u)-ss(.55,.92,this.mel.u)):0));")
r("  else if(this.bolt>0&&this.bolt<.85&&","  else if(this.armed!==false&&this.bfx>0){/* the left hand brings it up from the belt and seats it */const u=1-this.bfx/1.6,w=ss(.25,.5,u);j[7].copy(j[0]).addScaledVector(L,.16).addScaledVector(F,.06).lerp(t1.copy(this.gp).addScaledVector(gd,.52),w*(1-ss(.9,1,u)))}\n  else if(this.bolt>0&&this.bolt<.85&&")
r("setPosition(this.gp);g.setMatrixAt(i-1,M4)}","setPosition(this.gp);g.setMatrixAt(i-1,M4);const by=BYM[this.gun];if(by&&by.count<40&&hasBay(this))by.setMatrixAt(by.count++,M4)}")
r("function drawSoldiers(){","function drawSoldiers(){for(const k in BYM)BYM[k].count=0;")
r("for(const k in GM){GM[k].count=ix[k]||0;","for(const k in BYM)BYM[k].instanceMatrix.needsUpdate=true;for(const k in GM){GM[k].count=ix[k]||0;")
r("g.swap(s.gun);g.am=s.am;","g.swap(s.gun);{const b=g.obj.children.find(c=>c.name=='by_'+s.gun);if(b)b.visible=hasBay(s)}g.am=s.am;")
r("if(s.f=='de'&&G.mode=='play'&&hypot(P.p.x-s.x,P.p.z-s.z)<9){s.fold=0;s.st='yield'}","if(s.f=='de'&&G.mode=='play'&&(hypot(P.p.x-s.x,P.p.z-s.z)<9||soldiers.some(q=>q.f=='us'&&!q.dead&&!q.out&&!q.rd&&hypot(q.x-s.x,q.z-s.z)<7))){s.fold=0;s.st='yield'}")
r(" if(B){s.graze=false;stab=true;"," if(B&&s.st!='yield'&&turned(s,{x:P.p.x,z:P.p.z,pl:1})){snd('clack',at,1,.75);snd('clank',at,.9,.8);P.stH=0;P.shake=max(P.shake,.5);if(!s.mel&&Math.random()<.6)stab_(s,pl,hasBay(s));return note('He knocked it aside')}\n if(B){s.graze=false;stab=true;")
r("(s.gr??=2),L=l","(s.gre??=2),L=l");r("return ans(rep,s);s.gr--;","return ans(rep,s);s.gre--;")

# ---------- nobody pops in or out of sight ----------
JA_=open('/home/claude/gdc/arrive.js').read();i=s.index("function spawn(l,o={}){");s=s[:i]+JA_+s[i:]
r("s.home={x:up.x,z:up.z};soldiers.push(s);continue}","s.home={x:up.x,z:up.z};if(arrive(s))soldiers.push(s);continue}")
r("s.home={x:s.x,z:s.z};soldiers.push(s)}trim()}","s.home={x:s.x,z:s.z};if(arrive(s))soldiers.push(s)}trim()}")
r("soldiers.push(q_);manUp(q_,man_)}}","manUp(q_,man_);if(G.ph||G.inP)arrive(q_);if(!LATE.some(l=>l.s===q_))soldiers.push(q_)}}")
r("const i=soldiers.findIndex(s=>s.f==f&&s.dead);if(i<0)break;","let i=soldiers.findIndex(s=>s.f==f&&s.dead&&!inView(s.x,s.y-.8,s.z));if(i<0)i=soldiers.findIndex(s=>s.f==f&&s.dead);if(i<0)break;")
r("const i=soldiers.indexOf(s);if(i>=0)soldiers.splice(i,1)}else{const old","s.gone=1;s.out=true;s.man=null;if(!s.dead&&!s.rd){s.st='idle';s.path=[]}}else{const old")
r("function battlefield(dt){","function battlefield(dt){comings(dt);")
r("function setPhase(n,re){G.ph=n;","function setPhase(n,re){G.inP=!re;if(re)LATE.length=0;G.ph=n;")
r("squad();G.n0=fighting('de').length;","squad();G.inP=true;G.n0=fighting('de').length+LATE.filter(l=>l.s.f=='de').length;")
# ---------- the dead are silent, and the red mark means dead ----------
r("if(this.vn&&(this.fp=='h'||Math.random()<.6))hush(this,this.fp=='h'?.02:.16);else if(this.rd)say(this,'x_gasp',{force:1,last:1});","if(this.vn)hush(this,this.fp=='h'?.02:.10);this.vw=0;if(this.kBy&&G.t-this.kBy<3&&this.f!='us')mark(true);")
r("if(byP){G.kills++;mark(true)}","if(byP){G.kills++;s.kBy=G.t;mark(s.dead)}")
r("s.vw=0;if(!r||","s.vw=0;if(s.dead||!r||")
r("function speakNow(s,key,o,L,buf,at,dur,env){","function speakNow(s,key,o,L,buf,at,dur,env){if(s.dead)return;")
# ---------- a fuller Norman house (hq/furn44.py), and where the height map lies
r("'prop.bin','furn.bin']","'prop.bin','furn.bin','furn44.bin','yard44.bin','garand.bin',...['thompson','carbine','m1911','kar98k','mp40','mg42','m1919','bazooka','mk2','m1bay','s8498'].map(n=>`w_${n}.bin`)/*W44*/]")
r("post:[.11,1.12,.11]};","post:[.11,1.12,.11],litclos:[2.11,2.04,1.29],ltable:[2.44,.76,.82],meal:[.84,.28,.46],copper:[1.02,.38,.14],clog:[.24,.10,.34],canne:[.38,.44,.34],logs:[.78,.42,.42],coats:[.98,1.10,.20],blind:[1.06,.50,.06],mary:[.13,.23,.13],broom:[.22,1.38,.18],tonneau:[.74,.90,.80]};")
r("bx(HS.rooms?'flag':'wood',0,-.02,0,w-.2,.18,d-.2,{f});","bx(HS.rooms?'flag':'wood',0,-.02,0,w-.2,.18,d-.2,{f,c:HS.rooms&&hi%5<3?['#cbae9c','#c4a591','#d0b3a2'][hi%3]:undefined});")
r("if(kind=='kitchen'){const m=mid('table',Q_()<.5?0:PI/2);","if(kind=='kitchen'){/* no box bed: those belong to Brittany */let T0='ltable',m=Q_()<.6?mid('ltable',Q_()<.5?0:PI/2,70):null;if(!m){T0='table';m=mid('table',Q_()<.5?0:PI/2)}")
r("b=put('table',m[1],m[2],a,0,{hp:100});used.push(a?box(m[1],m[2],.8,1.8):box(m[1],m[2],1.8,.8));if(Q_()<.85)put('tset',m[1],m[2],a,.76,{on:b});","b=put(T0,m[1],m[2],a,0,{hp:100});used.push(m[3].map((v,i)=>v+(i%2?-.7:.7)));{const q=Q_();if(q<.9)put(q<.55?'meal':'tset',m[1],m[2],a+(q<.3?PI:0),.76,{on:b})}")
r("lamp_();deco('cross',1.95);deco('frame',1.35)}\n else if(kind=='parlour')","if(Q_()<.6)wall_('logs',{sides:[gable],hp:60});if(Q_()<.3)wall_('tonneau',{hp:140,low:1});if(Q_()<.5)wall_('canne',{m:'metal'});if(Q_()<.55)wall_('broom',{ghost:1,low:1});if(Q_()<.6)wall_('clog',{ghost:1,sides:[2,3]});lamp_();deco('cross',1.95);if(Q_()<.75)deco('copper',1.45);deco('frame',1.35)}\n else if(kind=='parlour')")
r("used.push(m[3]);chairs(m[1],m[2],.6,.6,2,Q_()*.6)}wall_('clock')","used.push(m[3]);if(Q_()<.6)put('mary',m[1],m[2],Q_()*.5,.74,{on:b});chairs(m[1],m[2],.6,.6,2,Q_()*.6)}wall_('clock')")
r("else if(kind=='loft'){for(let i=0;i<5;i++)","else if(kind=='loft'){if(Q_()<.5)wall_('canne',{m:'metal'});for(let i=0;i<5;i++)")
r("if(Q_()<.6)wall_('bench',{hp:60});deco('cross',1.95)}","if(Q_()<.6)wall_('bench',{hp:60});if(Q_()<.5)wall_('clog',{ghost:1});if(!k&&Q_()<.65)deco('coats',.72);deco('cross',1.95)}")
r("const gable=r.q<0?0:1,ch=","if(HS44)for(const q of hi)if(kind!='loft'&&Q_()<.45){const w=wins.find(p=>p.lx==q.x&&p.lz==q.z),x=q.ax?q.s*(W+.02):q.x,z=q.ax?q.z:q.s*(D+.02);bx('blind',x,k*h.h+w.y1-.25,z,1.06,.5,.06,{f,a:q.ax?(q.s<0?PI/2:-PI/2):(q.s<0?0:PI),ghost:true})}\n const gable=r.q<0?0:1,ch=")
r("const PIECE=['win'","const HS44=true;/* blackout cloth at the windows */const PIECE=['win'")
r("for(let i=0;i<7;i++){const s=i%2?1:-1,x=s*(W-.3),z=QR(-D,D);if(abs(z)<1.3)continue;","if(W>1.9&&D>2.4)for(const s of[-1,1])if(Q_()<.7){const x=s*(W-.45),z=(Q_()<.5?1:-1)*(D-.55);bx('tonneau',x,.07+.45,z,.74,.90,.80,{f,a:s<0?PI/2:-PI/2,ghost:true});const i_=LIST.tonneau.length-1;reg({x:f.x+x*cos(f.a)+z*sin(f.a),y:f.y+.52,z:f.z-x*sin(f.a)+z*cos(f.a),hx:.38,hy:.45,hz:.36,c:cos(f.a),s:sin(f.a),m:'wood',i:-1,hp:140,ln:[['tonneau',i_]]})}for(let i=0;i<7;i++){const s=i%2?1:-1,x=s*(W-.3),z=QR(-D,D);if(abs(z)<1.3||abs(z)>D-1)continue;")
r("hTx.needsUpdate=true;const uH","hTx.needsUpdate=true;hTx.rect=[HX0,HZ0,HW*HS,HD*HS];const uH")
open(D+'core.mjs','w').write(s)
h=open('fps/head.html').read();h=re.sub(r'<script.*?</script>','',h,flags=re.S);h=re.sub(r'<script type="module">','',h);open(D+'page.html','w').write(h+'</body></html>')
print(len(s))
A=D+'a';
if os.path.islink(A):os.unlink(A)
shutil.rmtree(A,ignore_errors=True);os.makedirs(A)
for f in os.listdir('fps/a'):
    if f.endswith('.bin') or f in('nav.js','cellar.mp3','crowd18.mp3','drop44.mp3'):shutil.copy('fps/a/'+f,A)
shutil.copytree('fps/a/sa',A+'/sa');p=A+'/sa/world-Bk9sEgRW.js';w=open(p).read()
for k in('workletUrl','ambisonicWorkletUrl'):
    assert f'addModule({k})' in w;w=w.replace(f'addModule({k})',f'addModule(decodeURIComponent({k}.pathname).replace(/^\\/([A-Za-z]:)/,"$1"))')
open(p,'w').write(w);open(A+'/package.json','w').write('{"type":"module"}')
