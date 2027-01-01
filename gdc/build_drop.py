# The drop, 6 June 1944. Takes the finished Carentan logic (core.mjs) and gives it the fields north-east of Sainte-Mere-Eglise, the night, an aeroplane and a parachute.
import sys,json,math
sys.path.insert(0,'/home/claude/d44');import survey as Q
D='/home/claude/gdc/';s=open(D+'core.mjs').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]);s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)>=1,a[:90];i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+new+s[j:]
def line(a,new):
    global s
    assert s.count(a)==1,(s.count(a),a);i=s.index(a);j=s.index('\n',i);s=s[:i]+new+s[j:]
J=lambda o:json.dumps(o,separators=(',',':'))
XB,ZB=(-118,140),(-140,196)
L=[]
for h in Q.HEDGE:
    k=[p for p in h if -230<p[0]<250 and -250<p[1]<310]
    if len(k)>1:L.append(k)
gate=[]
for h in L:
    d=[math.dist(a,b) for a,b in zip(h,h[1:])];T=sum(d)
    for f in ((.5,) if 30<T<90 else (.3,.68) if T<170 and T>=90 else (.2,.5,.8) if T>=170 else ()):
        t=T*f
        for (a,b),q in zip(zip(h,h[1:]),d):
            if t<=q:gate.append([round(a[0]+(b[0]-a[0])*t/q,1),round(a[1]+(b[1]-a[1])*t/q,1),round(math.atan2(-(b[1]-a[1]),b[0]-a[0]),3)]);break
            t-=q
# ---------- ground
cut("/* ---------- Carentan: the junction","/* shallow ditches on both sides",f"""/* ---------- Beuzeville-au-Plain, 6 June 1944 ----------
   Hedges, lanes, church and farms from the French national survey (IGN BD TOPO, Licence Ouverte 2.0). Metres: x east, z south. Every field boundary is a bank of earth
   with a hedge on top, as it was then and largely still is; the lanes run sunken between them. The fall of the ground is gentle and only approximate. */
const HEDGE={J(L)},GATE={J(gate)};
const lift44=(x,z)=>3.2*ss(-120,150,z+x*.35)+1.6*sin(x*.021+1)*sin(z*.017)+.8*sin(x*.05+z*.03);
const RD={J(Q.ROAD)};const RH=RD.map((l,k)=>l.map(p=>lift44(...p)-(k==1?.75:.35))),RW=[2.0,1.45,2.0];
const RS=[];RD.forEach((r,k)=>{{for(let i=1;i<r.length;i++)RS.push([...r[i-1],...r[i],RH[k][i-1],RH[k][i],k,RW[k]])}});
const rq={{d:0,h:0,k:0,t:0,s:0}};function road(x,z){{let b=1e9;for(const q of RS){{const ex=q[2]-q[0],ez=q[3]-q[1],l2=ex*ex+ez*ez,t=clamp(((x-q[0])*ex+(z-q[1])*ez)/l2),dx=x-q[0]-ex*t,dz=z-q[1]-ez*t,d=hypot(dx,dz)-q[7];if(d<b){{b=d;rq.d=d;rq.h=lerp(q[4],q[5],t);rq.k=q[6];rq.t=t;rq.s=sign(ex*dz-ez*dx)}}}}return rq}}
const TOWN=()=>0,CR=[];
const HC=new Map();for(const l of HEDGE)for(let i=1;i<l.length;i++){{const a=l[i-1],b=l[i];for(let u=floor((min(a[0],b[0])-7)/8);u<=floor((max(a[0],b[0])+7)/8);u++)for(let v=floor((min(a[1],b[1])-7)/8);v<=floor((max(a[1],b[1])+7)/8);v++){{const k=u*4096+v;let q=HC.get(k);if(!q)HC.set(k,q=[]);q.push([...a,...b])}}}}
function hedgeD(x,z){{const q=HC.get(floor(x/8)*4096+floor(z/8));let m=7;if(q)for(const[a,b,c,d]of q){{const ex=c-a,ez=d-b,t=clamp(((x-a)*ex+(z-b)*ez)/(ex*ex+ez*ez));m=min(m,hypot(x-a-ex*t,z-b-ez*t))}}return m}}
const gateD=(x,z)=>{{let m=9;for(const g of GATE)m=min(m,hypot(x-g[0],z-g[1]));return m}};
function H0(x,z){{const r=road(x,z),d=r.d,hr=r.h,tw=0;let y=lift44(x,z);y+=(fbm(x*.09+30,z*.09+80,3)-.5)*.35*ss(.2,3,d);y=lerp(y,hr,ss(3.2,.3,d));
 /* the bank, and the ditch it was dug from */const h=hedgeD(x,z);if(h<6.9){{const k=ss(1.7,3.1,gateD(x,z))*ss(-.2,1.1,d);y+=k*(1.05*exp(-((h/.95)**4))-.30*exp(-(((h-1.95)/.6)**2)))}}
""")
cut("/* shallow ditches on both sides"," for(const c of CR)","")
r("const out=ss(120,300,hypot(x,z));return y+out*(fbm(x*.008+4,z*.008+4,4)*26-9)}","const out=ss(260,480,hypot(x,z-20));return y+out*(fbm(x*.008+4,z*.008+4,4)*14-5)}")
r("const HX0=-124,HZ0=-150,HS=.5,HW=432,HD=572","const HX0=-134,HZ0=-156,HS=.5,HW=580,HD=740")
r("const XB=[-106,84],ZB=[-122,120]",f"const XB=[{XB[0]},{XB[1]}],ZB=[{ZB[0]},{ZB[1]}]")
r("const NX=400,NZ=500,X0=-112,Z0=-126","const NX=532,NZ=688,X0=-124,Z0=-146")
# ---------- the hamlet: the old church, and the farm beside it
hs=[]
cx,cz=Q.CHURCH;a=math.atan2(.945,-.326)
ux,uz=math.sin(a),math.cos(a)
hs.append(f"house({cx},{cz},8.4,19,{a:.4f},5.7,{{fl:1,doors:'c',bl:'b',dress:DR_,chim:[],mat:'stone2',rh:5.2,shut:'#4c4f48'}});house({cx+ux*12.3:.1f},{cz+uz*12.3:.1f},5.6,5.6,{a:.4f},11.5,{{fl:3,doors:'',bl:'abce',dress:DR_,chim:[],mat:'stone2',rh:4.6}});")
for x,z,w,d,ax,h,f in Q.HOUSES:hs.append(f"house({x},{z},{w},{d},{math.atan2(ax[0],ax[1]):.4f},{h},{{fl:{f},doors:'ce',bl:'',dress:DR_,shut:'#6d7060',chim:[-1,1],mat:'stone2'}});")
cut("const HMG=house(","/* kerbs up the Rue de l'Octroi */","const DR_=DR44D;".replace('DR44D',"'#ded3ba'")+"\n".join(hs)+"""
/* the churchyard wall, graves, and the farmyard */
wallLine([[56,170],[64,178],[84,172],[94,158]],1.15);wallLine([[36,140],[30,150],[32,164]],1.3);
for(const[x,z]of[[62,172],[65,173.5],[68,172.6],[72,171],[76,170],[79,168.6],[82,167]])bx('stone2',x,H(x,z)+.45,z,.6,.95,.14,{a:-.32+RR(-.12,.12)});
crate(44,143,.9,.3);crate(45,143.6,.7,.9);crate(54,142,.8,.5);
/* gateposts, and the gates standing open */
for(const[x,z,a]of GATE)if(inside(x,z,3)&&road(x,z).d>1.2)for(const q of[-1.9,1.9])bx('wood',x+cos(a)*q,H(x+cos(a)*q,z-sin(a)*q)+.62,z-sin(a)*q,.17,1.35,.17,{a,hp:80,c:'#6a5f4e'});
""")
r("if(q[6]==2){const L=hypot(q[2]-q[0]","if(0){const L=hypot(q[2]-q[0]")
r("[[-96,16.4],[-66,9.6],[-37,3.2],[-7.6,-6.4],[8.4,-24.6],[25.6,-55.4],[37.6,-74.6],[53,-104]]","[[45,191],[78,179],[108,163],[129,132]]")
r("wire(-6,-3.6,-10,-8);wire(-22,-6,-24,-12);wire(-3,12,-7,16);","")
r("const x=-43,z=13.6,y=H(x,z),s=new T.Group()","const x=400,z=400,y=H(x,z),s=new T.Group()")
r("const GX=50.6,GZ=-92.2","const GX=430,GZ=430")
r("d[o+1]=(r.k>1?ss(-3,3,hypot(x+2,z)-6+0*tw):0)*255","d[o+1]=0")
line(" const HL=[[[-100,6]"," const HL=HEDGE;")
line(" for(const l of HL)for(let i=1;i<l.length;i++){const[a,b]",""" for(const l of HL)for(let i=1;i<l.length;i++){const[a,b]=l[i-1],[c,d]=l[i],L=hypot(c-a,d-b),in_=inside((a+c)/2,(b+d)/2,-14);for(let t=R()*.8;t<L;t+=in_?1.35:3){const x=lerp(a,c,t/L)+RR(-.3,.3),z=lerp(b,d,t/L)+RR(-.3,.3);if(road(x,z).d<1.1||gateD(x,z)<2.4||inHouse(x,z,.9)||byDoor(x,z,2))continue;put('bush',x,z,.72,1.22,0);if(R()<(in_?.085:.16)&&road(x,z).d>1.5)put(R()<.6?'oak':'elm',x,z,.75,1.2)}const n=max(1,Math.round(L/2)),an=Math.atan2(-(d-b),c-a);for(let k=0;k<n;k++){const t=(k+.5)/n,x=lerp(a,c,t),z=lerp(b,d,t);if(gateD(x,z)<2.3||road(x,z).d<.9||inHouse(x,z,.7)||byDoor(x,z,2)||!inside(x,z,-3))continue;reg({x,y:H(x,z)+.10,z,hx:L/n/2+.02,hy:.85,hz:.5,c:cos(an),s:sin(an),m:'dirt'})}}""")
r("[[-24,-84,18,14],[-2,-60,7,9],[20,34,14,16],[48,-52,5,8],[-46,-100,14,12]][floor(R()*5)]","[[14,160,16,14],[18,140,14,10],[92,104,10,10],[14,168,14,12],[30,120,10,8]][floor(R()*5)]")
r("[[-88,28],[-70,24.5],[-30,12.5],[-33,42],[41.5,-52],[66,-92],[71,-96],[76,-90],[79,-97],[24,-106],[-16,-68]]","[[98,170],[58,182],[90,150],[-64,-60],[20,64]]")
r("for(let i=0;i<230;i++){const a=R()*7,q=RR(112,360)","for(let i=0;i<120;i++){const a=R()*7,q=RR(230,420)")
r("[[XB[0]-1,0,1.2,140],[XB[1]+1,0,1.2,140],[0,ZB[0]-1,140,1.2],[0,ZB[1]+1,140,1.2]]","[[XB[0]-1,28,1.2,190],[XB[1]+1,28,1.2,190],[11,ZB[0]-1,150,1.2],[11,ZB[1]+1,150,1.2]]")
i=s.index("  for(const[q,a]of[[[[-60,-110]");j=s.index("\n",i);ln=s[i:j];k=ln.index(")for(let u=-90");s=s[:i]+"  for(const[q,a]of[[[[30,126],[44,122],[50,132],[36,138]],.3]]"+ln[k:]+s[j:]
r("RS[[2,3,6,7,8,9,10,11][floor(R()*8)]]||RS[7]","RS[floor(R()*RS.length)]")
r("[[-34.6,2.2],[-12.6,5.2],[5.6,-6],[8.6,-11.4],[52.4,-90],[49.4,-89.4],[26,-46.5],[-50.4,19.6]]","[[48,141],[20,-94]]")
r("pr('trunk',-49,1.5,.5,1.3,{b:[1.6,.17,.2]});pr('trunk',18,33,2.1,1.2);","pr('trunk',-49,1.5,.5,1.3,{b:[1.6,.17,.2]});")
# ---------- the mission
cut("const PH=[\n","/* nearest open ground to a point */","""const PH=[
 {t:'6 June 1944, 0115. Over the Cotentin',d:'Second Battalion, 506th Parachute Infantry. Drop Zone C, one mile west of Sainte-Marie-du-Mont.',m:[104,146],hr:1.25,cp:[-40,0],e:[]}];
""")
r("function setSun(h){","/* the moon: full that night, low in the south, behind broken cloud */function setSun(h){SUN.set(.13*.934,.358,.991*.934).normalize();sun.color.setRGB(.62,.76,1);sun.intensity=.62;BNC.set(.010,.013,.018);G.sun=[21,172];bakeSky()}function setSun0(h){")
r("function mission(dt){","function mission(dt){return mission44(dt)}function mission0(dt){")
r("function brain(s,dt){","function brain(s,dt){const q44=globalThis.D44?.brain?.(s,dt);if(q44)return;")
r("}else{brain(s,dt);if(s.dead||s.rd)","}else{brain(s,dt);if(s.tree)continue;if(s.dead||s.rd)")
r("function floorAt(x,z,y,r=.12){","function floorAt(x,z,y,r=.12){if(globalThis._pf!=null)return globalThis._pf;")
r("function stepPlayer(dt){","function stepPlayer(dt){if(globalThis.D44?.st&&D44.st!='go'&&step44(dt))return;if(D44.st=='go'){tracers(dt);ride44(dt)}")
r("if(this.armed===false){const up=","if(this.s44)arms44(this,L,F,che,dt);else if(this.armed===false){const up=")
r("for(const s of soldiers){if(!s.rd&&!s.dead&&hypot(s.x-cam.position.x","if(G.mode!='menu')D44.draw(ix);for(const s of soldiers){if(!s.rd&&!s.dead&&hypot(s.x-cam.position.x")
r("VMg.visible=G.mode=='play';","VMg.visible=G.mode=='play'&&!D44.hide;")
r("function shoot(){","function shoot(){if(D44.noGun){P.cd=.5;return}")
r("if(e.code=='KeyV')order('go');","if(e.code=='KeyV'&&!password())order('go');");r("if(e.code=='KeyN')callFire();","")
r("d<(s.alert?125:s.gun=='mg'?70:42)","d<(s.alert?62:s.stray?20:s.gun=='mg'?34:21)");r("...fighting('us')]:fighting('de')","...fighting('us').filter(q=>!q.stray||q.hot&&G.t-q.hot<12||hypot(q.x-s.x,q.z-s.z)<8)]:fighting('de')");r("clamp(24/d,.16,7)","clamp(11/d,.10,7)")
r("setPhase(n,true);G.t0=G.t;","setPhase(n,true);G.t0=G.t;drop44();")
r("G.calm=n==0?75:0;if(n==0)later(7,","G.calm=0;if(0)later(7,")
r("P.radio=1;note('You have the radio. You can call the mortars yourself')","P.radio=1;note('You have the radio, and nobody to talk to')")
r("if(G.mode=='menu')return[-22,2,14];","if(G.mode=='menu')return[40,2,120];")
r("[[16.8,7.6,-48.8,1.2],[-21.4,6.2,23.4,1.1],[12.2,4.4,-2.6,.55],[-51.6,4.2,33,.6],[56,4.6,-84,.6]]","[[400,6,400,1],[401,6,400,1],[402,6,400,1],[403,6,400,1],[404,6,400,1]]")
r("[[16.8,6.1,-48.8,1.2],[-21.4,3.5,23.4,1]]","[[400,1,400,.1],[401,1,400,.1]]")
r("P={p:V(-78,4,18)","P={p:V(-40,4,0)")
r("spawn([[8,-22,'kar'],[14,-26,'mp40'],[6,-16,'kar']],{alert:true,st:'plan'})","0");r("while(fighting('us').length<6){soldiers.push(new Soldier('us',-52+rnd(3),12+rnd(2),'garand',{alert:true,st:'plan'}));trim()}","")
i=s.index("const SHOT=[{l:17");j=s.index("];",i);s=s[:i]+"const SHOT=[{l:22,a:[112,4.4,146],b:[106,4.6,150],c:[76,6,160],d:[74,6.5,160],f:[44,42]},{l:22,a:[70,3.0,52],b:[66,3.0,46],c:[34,2,4],d:[30,2,-2],f:[46,43]},{l:20,a:[-40,2.6,20],b:[-34,2.7,24],c:[0,3,60],d:[6,3,66],f:[44,42]}"+s[j:]
r("['us.bin','de.bin','guns.bin','tank.bin'","['us.bin','de.bin','guns.bin','tank.bin','drop44.bin'");r("'Building Carentan'","'Building Beuzeville-au-Plain'")
r("if(VISB)BNC.set(.36,.33,.27).multiplyScalar(.35+1.9*max(0,SUN.y));","if(VISB)BNC.set(.010,.013,.018);")
r("try{const r=await load_('a/vis.bin');if(!r.ok)throw 0;","try{const r=await load_('a/vis44.bin');if(!r.ok)throw 0;")
s+="\n"+open(D+'drop44.js').read()
open(D+'drop.mjs','w').write(s);print('drop',len(s),'hedges',len(L),'gates',len(gate))
