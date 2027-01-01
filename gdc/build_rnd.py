# New ground: a battlefield made fresh each time by gen.js. The ground rules (banked hedges, sunken lanes) are those of the drop; the fight is the ordinary one of Carentan.
import re
T=open('/home/claude/gdc/build_drop.py').read();D='/home/claude/gdc/'
i=T.index("# ---------- the mission");T=T[:i]
def t(a,b,n=1):
    global T
    assert T.count(a)==n,(T.count(a),a[:100]);T=T.replace(a,b)
t("const HEDGE={J(L)},GATE={J(gate)};","globalThis.RURAL=1;const HEDGE=GN.hedge,GATE=GN.gate;")
t("const RD={J(Q.ROAD)};","const RD=GN.road;")
t("-(k==1?.75:.35))),RW=[2.0,1.45,2.0];","-(k==1?.55:.40))),RW=[2.1,1.6];")
t("3.2*ss(-120,150,z+x*.35)+1.6*sin(x*.021+1)*sin(z*.017)+.8*sin(x*.05+z*.03)","GN.lift[0]*ss(-130,150,z*cos(GN.lift[2])+x*sin(GN.lift[2]))+GN.lift[1]*sin(x*.023+GN.lift[2])*sin(z*.019+GN.lift[3])+.8*sin(x*.05+z*.03)")
t("Beuzeville-au-Plain, 6 June 1944","New ground, June 1944")
# houses and yards
a=T.index("hs=[]\ncx,cz=Q.CHURCH");b=T.index('cut("const HMG=house(",',a);c=T.index("/* gateposts, and the gates standing open */",b)
T=T[:a]+'''cut("const HMG=house(","/* kerbs up the Rue de l'Octroi */","""const DR_='#ded3ba';GN.H.forEach((h,i)=>house(h.x,h.z,h.w,h.d,h.a,h.barn?4.6:h.fl*2.85,{fl:h.fl,doors:h.barn?'c':'ce',bl:h.barn?'e':'',dress:DR_,shut:GN.shut[i],chim:h.barn?[]:[-1,1],mat:i%3==1&&h.town?'plaster':'stone2',...(i%3==1&&h.town?{col:['#ffffff','#f3e6cf','#e9dcc4'][i%3]}:{})}));
for(const[x,z,a]of GN.farms){const k=GN.pick([1,-1]);crate(x+cos(a)*k*6,z-sin(a)*k*6,.9,.3);crate(x+cos(a)*k*6.9,z-sin(a)*k*6.6,.7,.9)}
'''+T[c:]
t("[[45,191],[78,179],[108,163],[129,132]]","GN.road[0].filter((p,i)=>inside(p[0],p[1],6)).map((p,i,L)=>{const q=L[i+1]||L[i-1],d=hypot(q[0]-p[0],q[1]-p[1]),s=i+1<L.length?1:-1;return[+(p[0]-(q[1]-p[1])/d*3.3*s).toFixed(1),+(p[1]+(q[0]-p[0])/d*3.3*s).toFixed(1)]}).filter(p=>!inHouse(p[0],p[1],1)&&road(p[0],p[1]).d>.6)")
t("const GX=430,GZ=430","const GX=430,GZ=430")
t("t+=in_?1.35:3)","t+=in_?2.05:5)");t("put('bush',x,z,.72,1.22,0)","put('bush',x,z,1.0,1.5,0)");t("if(R()<(in_?.085:.16)","if(R()<(in_?.11:.16)")
exec(compile(T,'rnd','exec'))
s=s.replace("/* ---------- New ground, June 1944 ----------",open(D+'gen.js').read()+"/* ---------- New ground, June 1944 ----------",1)
# ---------- the mission
cut("const PH=[\n","/* nearest open ground to a point */","""const PH=[
 {t:'The lane',d:'Nobody has been up here yet. There is a machine gun somewhere ahead. Feel your way up the lane, or go through the fields.',m:GN.mid,hr:GN.hr,cp:GN.cp,e:GN.e0},
 {t:'The hamlet',d:'They are in the houses. Clear them one at a time.',m:GN.J.map(v=>+v.toFixed(1)),hr:GN.hr+.5,cp:GN.mid,e:GN.e1},
 {t:'The far end',d:'They have pulled back along the lane. Do not give them time to dig in.',m:GN.far,hr:GN.hr+.9,cp:GN.J.map(v=>+v.toFixed(1)),e:GN.e2},
 {t:'Hold it',d:'They want it back. Get into the houses and hold.',m:GN.J.map(v=>+v.toFixed(1)),hr:GN.hr+1.3,cp:GN.J.map(v=>+v.toFixed(1)),e:[],waves:GN.waves}];
for(const h of PH){const q=snap0(...h.cp);h.cp=q}
""")
r("const POSTS=WINS","const POSTS=WINS")
s=s.replace("for(const h of PH){const q=snap0(...h.cp);h.cp=q}\n","",1)
r("if(G.ph<2&&G.n0&&","if(G.ph<2&&G.n0&&");r("if(G.ph<2){if(!en.length)return next();","if(G.ph<3){if(!en.length)return next();")
r("if(G.wave==2)later(4,tankOn);","")
r("if(G.mode=='menu')return[-22,2,14];","if(G.mode=='menu')return[GN.J[0],2,GN.J[1]];")
r("for(const[x,z]of[[-30,1.2],[-26,8.6],[-21,-7.4],[-34,12]])soldiers.push","for(const[x,z]of[[4,3],[-5,6],[7,-6],[-8,-4]].map(([a,b])=>snap(GN.mid[0]+a,GN.mid[1]+b)))soldiers.push")
for a in("[[16.8,7.6,-48.8,1.2],[-21.4,6.2,23.4,1.1],[12.2,4.4,-2.6,.55],[-51.6,4.2,33,.6],[56,4.6,-84,.6]]",):r(a,"[[400,6,400,1],[401,6,400,1],[402,6,400,1],[403,6,400,1],[404,6,400,1]]")
r("[[16.8,6.1,-48.8,1.2],[-21.4,3.5,23.4,1]]","GN.fire.filter(Boolean).map((h,i)=>[h.x,h.fl*2.85+.6,h.z,i?.9:1.2])")
r("P={p:V(-78,4,18)","P={p:V(GN.cp[0],4,GN.cp[1])")
r("spawn([[8,-22,'kar'],[14,-26,'mp40'],[6,-16,'kar']],{alert:true,st:'plan'})","0");r("while(fighting('us').length<6){soldiers.push(new Soldier('us',-52+rnd(3),12+rnd(2),'garand',{alert:true,st:'plan'}));trim()}","")
i=s.index("const SHOT=[{l:17");j=s.index("];",i);s=s[:i]+"const SHOT=[GN.cp,GN.mid,GN.far].map((p,i)=>{const q=i==1?GN.cp:GN.J,d=hypot(q[0]-p[0],q[1]-p[1])||1,u=(q[0]-p[0])/d,v=(q[1]-p[1])/d,y=H(...p)+2.2;return{l:19,a:[p[0],y,p[1]],b:[p[0]+u*7,y+.3,p[1]+v*7],c:[q[0],H(...q)+2,q[1]],d:[q[0]+4,H(...q)+2.4,q[1]-3],f:[44,42]}})"+s[j+1:]
r("'Building Carentan'","'Making new ground'")
r("try{const r=await load_('a/vis.bin');if(!r.ok)throw 0;","try{throw 0;const r=0;")
# mist, and the dark before sunrise or after sunset
s+="""
/* the air that day */G.nt=[GN.mist,1,.54,.21,0,1];G.seed=GN.seed;G.GN=GN;
"""
open(D+'skirmish.mjs','w').write(s);print('skirmish',len(s))
