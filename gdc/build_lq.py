# The second battle: Le Quesnoy, 4 November 1918. Takes the finished Carentan logic (core.mjs) and gives it another place, day and mission.
import sys,re,math,json,numpy as np
sys.path.insert(0,'/home/claude/lq');import survey as Q
D='/home/claude/gdc/';s=open(D+'core.mjs').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]);s=s.replace(a,b)
def cut(a,b,new,keep=True):
    """replace everything from a up to b"""
    global s
    assert s.count(a)>=1,a[:90];i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+new+s[j if keep else j+len(b):]
J=lambda o:json.dumps(o,separators=(',',':'))
rel=lambda L:[[x,z,round(h-118,2)] for x,z,h in L]
g=np.array(Q.G).reshape(13,18)-118;gx=list(Q.GX);gz=list(Q.GZ)
def lev(x,z):
    i=min(max((x+190)/20,0),16.999);j=min(max((z+110)/20,0),11.999);a,b=i%1,j%1;i,j=int(i),int(j)
    return float((g[j,i]*(1-a)+g[j,i+1]*a)*(1-b)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*b)
RD=[[list(p) for p in L] for L in Q.STREETS.values()]
RH=[[round(max(lev(x,z),6.2),2) for x,z in L] for L in RD]
TEN=rel(Q.TENAILLE)[:-1]+[[-1.6,75.4,5.6],[1.5,60,4],[1.5,30,4],[-2,12,4],[-6,2,4],[-12,-12,5]]
# ---------- ground
cut("/* ---------- Carentan: the junction","/* shallow ditches on both sides",f"""/* ---------- Le Quesnoy, 4 November 1918: the western ramparts ----------
   Walls, levels, streets and houses from the French national survey (IGN BD TOPO and RGE ALTI, Licence Ouverte 2.0). Metres: x east, z south, height above 118 m.
   The moats have silted up since; they are dug out here to the depth the attackers met. */
const MAINW={J(rel(Q.MAIN))},TENW={J(TEN)},DEMW={J(rel(Q.DEMILUNE))};
const NTEN={len(Q.TENAILLE)-1};/* walls of the inner work that are faced with brick; the rest is a grass bank down to the moat */
const poly=(L,x,z)=>{{let c=false;for(let i=0,j=L.length-1;i<L.length;j=i++)if((L[i][1]>z)!=(L[j][1]>z)&&x<(L[j][0]-L[i][0])*(z-L[i][1])/(L[j][1]-L[i][1])+L[i][0])c=!c;return c}};
const nq={{d:0,h:0,i:0}};function near2(L,x,z,a=0,b=L.length-1){{let m=1e9;for(let i=a;i<b;i++){{const p=L[i],q=L[(i+1)%L.length],ex=q[0]-p[0],ez=q[1]-p[1],t=clamp(((x-p[0])*ex+(z-p[1])*ez)/(ex*ex+ez*ez)),d=hypot(x-p[0]-ex*t,z-p[1]-ez*t);if(d<m){{m=d;nq.d=d;nq.h=lerp(p[2],q[2],t);nq.i=i}}}}return nq}}
const MAINP=[...MAINW,[260,187,8],[260,-194,8]];
const RD={J(RD)};
const RH={J(RH)},RW=[2.6,2.4,2.1];
const RS=[];RD.forEach((r,k)=>{{for(let i=1;i<r.length;i++)RS.push([...r[i-1],...r[i],RH[k][i-1],RH[k][i],k,RW[k]])}});
const rq={{d:0,h:0,k:0,t:0,s:0}};function road(x,z){{let b=1e9;for(const q of RS){{const ex=q[2]-q[0],ez=q[3]-q[1],l2=ex*ex+ez*ez,t=clamp(((x-q[0])*ex+(z-q[1])*ez)/l2),dx=x-q[0]-ex*t,dz=z-q[1]-ez*t,d=hypot(dx,dz)-q[7];if(d<b){{b=d;rq.d=d;rq.h=lerp(q[4],q[5],t);rq.k=q[6];rq.t=t;rq.s=sign(ex*dz-ez*dx)}}}}return rq}}
const GG={J([[round(float(v),2) for v in row] for row in g])};const sv=(x,z)=>{{let i=clamp((x+190)/20,0,16.999),j=clamp((z+110)/20,0,11.999);const a=i%1,b=j%1;i|=0;j|=0;return(GG[j][i]*(1-a)+GG[j][i+1]*a)*(1-b)+(GG[j+1][i]*(1-a)+GG[j+1][i+1]*a)*b}};
const TOWN=(x,z)=>ss(26,40,x)*(poly(MAINP,x,z)?1:0);
const CR=[[-140,30,2.4,.7],[-146,52,2,.55],[-135,18,2.2,.6],[-151,38,1.8,.45],[-100,26,1.9,.5],[-84,44,2.2,.6],[-34,38,2,.55],[-26,60,2.4,.7],[-38,70,1.7,.4],[14,34,1.7,.45],[-104,40,1.6,.4],[-158,28,2.6,.75],[-148,24,1.8,.5],[-162,44,2.2,.6],[-143,38,1.7,.45],[-154,58,2.8,.8],[-137,56,2.0,.55],[-160,14,2.1,.55],[-145,8,2.5,.7],[-134,43.5,1.4,.35],[-150,72,2.2,.6],[-166,60,2.4,.65],[-166,8,1.9,.5],[-113,24,1.8,.5],[-92,12,2.3,.6],[-80,30,1.6,.4],[-74,36,1.9,.5],[-64,46,1.7,.45],[-44,50,2.1,.55],[-30,62,1.9,.5],[-33,46,1.5,.35],[-24,34,1.7,.4],[19,-14,1.5,.35],[22,4,1.7,.4],[17,26,1.6,.4]];
const WAY18=[[[-172,41],[-160,39],[-150,41],[-136,41],[-130,41]],[[-122,39],[-108,36],[-92,36],[-76,43],[-60,40],[-52,40]],[[-100,34],[-95,12]],[[-46,42],[-30,46],[-15,46]],[[-7,62],[-7,44],[-7,30]],[[9,-30],[13,-8],[17,8],[21,20],[25,36]],[[16,-2],[30,-14]],[[60,30],[72,34]]],way18=(x,z)=>{{let m=99;for(const l of WAY18)for(let i=1;i<l.length;i++){{const[a,b]=l[i-1],[c,d]=l[i],ex=c-a,ez=d-b,t=clamp(((x-a)*ex+(z-b)*ez)/(ex*ex+ez*ez));m=min(m,hypot(x-a-ex*t,z-b-ez*t))}}return m}};
/* rampart: the coping, a bank of turf two feet high behind it, then the walk */
const crest=d=>.6*ss(.9,1.8,d)*ss(5.2,3.4,d);
function H0(x,z){{let y;const n=(fbm(x*.09+30,z*.09+80,3)-.5);
 if(poly(MAINP,x,z)){{near2(MAINW,x,z);const d=nq.d,t=max(sv(x,z),6.2);y=lerp(nq.h,t,ss(9,24,d))+crest(d)+n*.3;const r=road(x,z);y=lerp(y,r.h,ss(6,.8,r.d));if(r.d<0)y+=.05*(1-ss(-2.6,0,-abs(r.d+1.4)-1.2))}}
 else if(poly(DEMW,x,z)){{near2(DEMW,x,z);const d=nq.d,h=nq.h,q=DEMW[DEMW.length-1],p=DEMW[0],e=abs((q[0]-p[0])*(z-p[1])-(q[1]-p[1])*(x-p[0]))/hypot(q[0]-p[0],q[1]-p[1]);y=4.6+(h-4.6)*exp(-((d/11)**2))+crest(d)+n*.5;y=lerp(1.5,y,ss(0,13,e))}}
 else if(poly(TENW,x,z)){{near2(TENW,x,z,0,NTEN);const h=nq.h,c=crest(nq.d);near2(TENW,x,z,NTEN,TENW.length);const e=nq.d;y=lerp(-3.7,h+c+n*.3,ss(-1,8.5,e))}}
 else{{const w=near2(MAINW,x,z).d;near2(DEMW,x,z);const dd=nq.d;y=lerp(1.5,2,ss(-60,-90,x));y+=ss(9,34,dd)*ss(-84,-112,x)*max(0,sv(x,z)-2)+n*.5;{{const k=ss(-10,-18,z);y=lerp(-4,y,ss(9.5+7*k,17+8*k,w+(x<-10&&z>-10&&z<84?3:0)))}}if(x>-10&&z>-17&&z<86)y=-4;y=lerp(y,-3.9,ss(76.5,81.5,z+5.5*ss(-30,-16,x))*ss(-84,-75,x))}}
""")
cut("/* shallow ditches on both sides"," for(const c of CR)","")
r("const out=ss(120,300,hypot(x,z));return y+out*(fbm(x*.008+4,z*.008+4,4)*26-9)}","const out=ss(210,420,hypot(x+30,z));return y+out*(fbm(x*.008+4,z*.008+4,4)*16-5)}")
r("const HX0=-124,HZ0=-150,HS=.5,HW=432,HD=572","const HX0=-190,HZ0=-90,HS=.5,HW=620,HD=420")
r("const XB=[-106,84],ZB=[-122,120]","const XB=[-172,104],ZB=[-62,98]")
r("const NX=400,NZ=500,X0=-112,Z0=-126","const NX=580,NZ=340,X0=-178,Z0=-68")
r("[[16.8,7.6,-48.8,1.2],[-21.4,6.2,23.4,1.1],[12.2,4.4,-2.6,.55],[-51.6,4.2,33,.6],[56,4.6,-84,.6]]","[[88,12,-14,1.1],[400,6,400,1],[401,6,400,1],[402,6,400,1],[403,6,400,1]]")
# ---------- houses
def rect(P):
    P=np.array([(e-130,690-n) for e,n in P]);best=None
    for i in range(len(P)):
        d=P[(i+1)%len(P)]-P[i];t=math.atan2(d[1],d[0]);R=np.array([[math.cos(t),math.sin(t)],[-math.sin(t),math.cos(t)]]);Y=P@R.T;lo,hi=Y.min(0),Y.max(0);a=(hi-lo).prod()
        if best is None or a<best[0]:best=(a,hi-lo,((lo+hi)/2)@R,t)
    _,sz,c,t=best;w,d=sz;ux=(math.cos(t),math.sin(t))
    if w>d:w,d=d,w;ax=ux            # ridge along the long side
    else:ax=(-ux[1],ux[0])
    return c[0],c[1],w,d,math.atan2(ax[0],ax[1])
cols=["mat:'brick'","mat:'brick',col:'#e6cfc0'","mat:'plaster',col:'#e3d5bb'","mat:'brick',col:'#d8b8a8'"];sh=['#6d7060','#7a4f42','#747768','#5d6b66'];hs=[]
for k,(P,h,y) in enumerate(Q.B):
    if k==1:continue                              # the survey and the old photograph disagree here: this row would stand in the middle of the Rue Baillon
    x,z,w,d,a=rect(P);w=min(max(w,4.6),9.2)
    n=max(1,round(d/30));L=d/n                       # very long rows are built as neighbours under one line
    for q in range(n):
        o=(q-(n-1)/2)*L;X=x+math.sin(a)*o;Z=z+math.cos(a)*o
        if X>175 or Z<-95:continue
        fl=max(1,round(h/2.9));bl=('a' if q else '')+('b' if q<n-1 else '')
        hs.append(f"house({X:.1f},{Z:.1f},{w:.1f},{L-.05:.1f},{a:.4f},{h},{{fl:{fl},doors:'ce',bl:'{bl}',{cols[k%4]},shut:'{sh[k%4]}',dress:DR,chim:[-1,1]{',attic:1' if fl>2 else ''}{',rh:2.2' if h<3.5 else ''}}});")
# plots along the streets where the survey shows only later building: a house front on every one, as the 1950s photograph has it
OCC=[]
def corners(x,z,w,d,a,m=0):
    c,s_=math.cos(a),math.sin(a);return [(x+u*(w/2+m)*c+v*(d/2+m)*s_,z-u*(w/2+m)*s_+v*(d/2+m)*c) for u,v in((1,1),(1,-1),(-1,-1),(-1,1))]
def hit(A,B):
    for P in(A,B):
        for i in range(4):
            ex,ez=P[(i+1)%4][0]-P[i][0],P[(i+1)%4][1]-P[i][1];p=[ex*q[1]-ez*q[0] for q in A];q_=[ex*q[1]-ez*q[0] for q in B]
            if max(p)<=min(q_) or max(q_)<=min(p):return False
    return True
import re as _re
for h in hs:
    x,z,w,d,a=map(float,_re.match(r'house\(([^,]+),([^,]+),([^,]+),([^,]+),([^,]+),',h).groups());OCC.append(corners(x,z,w,d,a,.4))
import random as _r;_r.seed(1918)
def rdist(x,z):
    m=1e9
    for k,L_ in enumerate(RD):
        for (ax,az),(bx,bz) in zip(L_[:-1],L_[1:]):
            ex,ez=bx-ax,bz-az;t=max(0,min(1,((x-ax)*ex+(z-az)*ez)/(ex*ex+ez*ez)));m=min(m,math.hypot(x-ax-ex*t,z-az-ez*t)-(2.6,2.4,2.1)[k])
    return m
wallp=rel(Q.MAIN);nin=0
for k,L_ in enumerate(RD):
    for (ax,az),(bx,bz) in zip(L_[:-1],L_[1:]):
        L=math.hypot(bx-ax,bz-az);ux,uz=(bx-ax)/L,(bz-az)/L
        for sd in(1,-1):
            if k==0 and (uz*0+1) and sd*( -uz)<0 and False:continue
            t=4
            while t<L-4:
                Dp=_r.uniform(7.2,11.5);W=_r.uniform(6.4,8.2);o=(2.6,2.4,2.1)[k]+1.5+W/2;mx,mz=ax+ux*(t+Dp/2)-uz*sd*o,az+uz*(t+Dp/2)+ux*sd*o;ang=math.atan2(ux,uz);C=corners(mx,mz,W,Dp,ang)
                near=min(math.hypot(mx-p[0],mz-p[1]) for p in wallp)
                ok=25<mx<112 and -62<mz<72 and not any(hit(C,q) for q in OCC) and min(rdist(*c) for c in C)>1.0 and rdist(mx,mz)>W/2 and not(mx<34 and -14<mz<20) and not(math.hypot(mx-56,mz-9)<9)
                # keep clear of the back of the rampart
                if ok:
                    d=min(abs((q[0]-p[0])*(mz-p[1])-(q[1]-p[1])*(mx-p[0]))/max(.1,math.hypot(q[0]-p[0],q[1]-p[1])) for p,q in zip(wallp[:-1],wallp[1:]) if min(p[1],q[1])-8<mz<max(p[1],q[1])+8) if any(min(p[1],q[1])-8<mz<max(p[1],q[1])+8 for p,q in zip(wallp[:-1],wallp[1:])) else 99
                    ok=d>19
                if ok:
                    fl=_r.choice((2,2,2,3));e=round(fl*_r.uniform(2.75,3.0),1);kk=_r.randrange(4)
                    hs.append(f"house({mx:.1f},{mz:.1f},{W:.1f},{Dp-.1:.1f},{ang:.4f},{e},{{fl:{fl},doors:'ce',bl:'',{cols[kk]},shut:'{_r.choice(sh)}',dress:DR,chim:[{_r.choice((-1,1))}]{',attic:1' if fl>2 else ''}}});");OCC.append(corners(mx,mz,W,Dp,ang,.15));nin+=1;t+=Dp+_r.choice((.3,.3,.3,3.2))
                else:t+=1.5
print('houses',len(hs),'of which infill',nin)
cut("const HMG=house(","/* kerbs up the Rue de l'Octroi */","\n".join(hs)+"""
wallLine([[30,-52],[36,-34]],1.5,'brick');wallLine([[62,-44],[52,-26],[47,-12]],1.9,'brick');wallLine([[52,24],[60,42],[70,58]],1.7,'brick');wallLine([[74,8],[96,-2]],1.5,'brick');
/* ---------- the ramparts: brick on a stone footing, a stone coping, laid in rows so that a shell can open them ---------- */
const DECK=[],LAD=[];
function rampart(L,i0,i1,skip){for(let i=i0;i<i1;i++){const p=L[i],q=L[(i+1)%L.length],ex=q[0]-p[0],ez=q[1]-p[1],l=hypot(ex,ez),n=max(1,Math.round(l/2.4)),a=Math.atan2(-ez,ex);let ox=ez/l,oz=-ex/l;{const mx=(p[0]+q[0])/2,mz=(p[1]+q[1])/2;if(poly(L===MAINW?MAINP:L,mx+ox*.3,mz+oz*.3)){ox=-ox;oz=-oz}}
 for(let k=0;k<n;k++){const t=(k+.5)/n,x=p[0]+ex*t+ox*.35,z=p[1]+ez*t+oz*.35;if(!inside(x,z,-5)||skip&&skip(x,z))continue;const top=lerp(p[2],q[2],t),bot=min(H(x+ox*1.4,z+oz*1.4),H(x+ox*2.4,z+oz*2.4))-.8,hh=top-bot;if(hh<.6)continue;const m=max(1,Math.round((hh-1.2)/2.1)),w=l/n+.04;
  bx('stone2',x+ox*.06,bot+.6,z+oz*.06,w,1.2,1.5,{a,hp:900,c:'#d2c6ac'});for(let j=0;j<m;j++){const h=(hh-1.2)/m;bx('brick',x,bot+1.2+h*(j+.5),z,w,h,1.4,{a,hp:700,c:['#f0dab4','#ebd4ac','#f3deba','#e6cfa8'][(i*7+k*3+j)%4]})}
  bx('sill',x+ox*.70,top-.62,z+oz*.70,w,.22,.24,{a:a+(ox*sin(a)+oz*cos(a)>0?0:PI),ghost:true,c:'#d9cdb2'});bx('stone2',x,top+.03,z,w,.09,1.56,{a,ghost:true,c:'#cfc3a9'})}}}
rampart(MAINW,0,MAINW.length-1);rampart(TENW,0,NTEN);rampart(DEMW,0,DEMW.length-1);
/* the wall across the ditch between the two outworks, and the narrow bridge to the sluice */
{const dam=(x0,z0,x1,z1,top,th,m,deck,hp)=>{const l=hypot(x1-x0,z1-z0),n=Math.round(l/2),a=Math.atan2(-(z1-z0),x1-x0);for(let k=0;k<n;k++){const t=(k+.5)/n,x=lerp(x0,x1,t),z=lerp(z0,z1,t),b=min(H(x,z)-1,top-1.2);const o=bx(m,x,(top+b)/2,z,l/n+.04,top-b,th,{a,hp});if(deck){navBox(o,-1);o.nonav=true}}if(deck)DECK.push([x0,z0,x1,z1,th/2])};
 dam(-14.9,14.7,-47.4,21.6,8.6,1.1,'brick',0,700);dam(-47.4,21.6,-54,18.6,6.4,1.1,'brick',0,700);dam(-7.7,7.1,3.9,-1.2,0,.8,'stone2',1);dam(4.2,1.2,1.2,-10,0,1.5,'stone2',1);
 /* the arched way in, blocked with timber and stone */
 const a=Math.atan2(-7.6,2.5);for(let k=0;k<9;k++){const q=PI*k/8,e=1.05*cos(q);bx('ash',5.25+e*.31-.95*.5,1.7+sin(q)*1.05,-4.3+3+e*.95+.31*.5,.34,.4,.4,{a:a,ghost:true,c:'#cfc3a9'})}for(let k=0;k<5;k++)bx('wood',4.62,.35+k*.46,-1.15,2.0,.42,.12,{a,ghost:true,c:k%2?'#6b5a45':'#5c4d3c'})}
/* German posts */
bags(-119,38,2.8,1.4,4);bags(-120.6,47,2.4,1.9,4);bags(-104,14,2.6,.95,3);bags(-9.6,38,2.4,1.55,4);bags(-9.4,58,2.6,1.55,4);bags(8.6,-13,3,1.25,5);bags(12.6,4,2.4,1.25,4);bags(18.6,23,2.6,1.25,4);bags(29.6,-25,2.8,.3,5);bags(31.4,-28,2.2,1.6,5);bags(54,10,3,.5,4);bags(47,16,2.6,.9,4);bags(80,-6,2.6,.5,4);
crate(-116,34,.9,.3);crate(-94,37,.8,.7);crate(-7.6,48,.8,.2);crate(11.5,-15.2,.9,.4);crate(12.2,-14.4,.7,.9);crate(33.6,-26,.9,.2);crate(56,12.6,.8,.5);
for(const[x,z,r]of[[-134,26,1.2],[-90,52,1.2],[-24,52,1.3],[20,40,1.3],[48,-20,1.2]])heap(x,z,r);
"""+open(D+'dress18.js').read()+open(D+'civ18.js').read()+"""
LAD.push({b:[-128.75,41.25],t:[-124.55,40.15],up:false},{b:[-14.3,45],t:[-9.9,45],up:false},{b:[2.95,-5.1],t:[6.55,-6.3],up:false});
""")
r("[[-96,16.4],[-66,9.6],[-37,3.2],[-7.6,-6.4],[8.4,-24.6],[25.6,-55.4],[37.6,-74.6],[53,-104]]","[[20.5,-58],[29.6,-24],[41,10],[65,4.2],[98,-17]]")
r("wire(-6,-3.6,-10,-8);wire(-22,-6,-24,-12);wire(-3,12,-7,16);","wire(-137,20,-134,34);wire(-134,46,-128,58);wire(-133,36,-133,45);wire(-32,30,-30,44);wire(-30,48,-32,64);")
r("const x=-43,z=13.6,y=H(x,z),s=new T.Group()","const x=400,z=400,y=H(x,z),s=new T.Group()")
r("const GX=50.6,GZ=-92.2","const GX=430,GZ=430")
r("for(const c of CR)e=max(e,","e=max(e,ss(1.9,.5,way18(x,z))*.95);for(const c of CR)e=max(e,");r("d[o+1]=(r.k>1?ss(-3,3,hypot(x+2,z)-6+0*tw):0)*255","d[o+1]=255")
# ---------- trees, water, things lying about
i=s.index(" const HL=[[[-100,6]");j=s.index("\n",i);s=s[:i]+" const HL=[[[-170,58],[-160,66],[-150,78],[-140,94]],[[-170,14],[-156,4],[-148,-12],[-150,-40]],[[-172,-30],[-150,-55]]];"+s[j:]
r("[[-24,-84,18,14],[-2,-60,7,9],[20,34,14,16],[48,-52,5,8],[-46,-100,14,12]][floor(R()*5)]","[[62,-30,10,9],[72,40,9,12],[48,40,6,12],[90,24,8,10],[60,-48,12,8]][floor(R()*5)]")
r("[[-88,28],[-70,24.5],[-30,12.5],[-33,42],[41.5,-52],[66,-92],[71,-96],[76,-90],[79,-97],[24,-106],[-16,-68]]","[[-100,38],[-92,20],[-86,34],[-78,12],[-72,52],[-96,6],[-66,30],[-80,-8],[-34,34],[-30,56],[-40,48],[-22,70],[-28,-24],[-40,-32],[-20,-4],[-36,-12],[16,-22],[13,-44],[20,16],[27,44],[24,64],[14,-34],[-158,50],[-150,22],[-165,34],[-60,-30],[-54,-48],[-96,-44],[-120,-30],[-134,-8],"+",".join("[%.1f,%.1f]"%(15.5+ox,z) for z,ox in((-52,4),(-28,3),(6,6.5),(30,10),(40,13),(50,15),(74,14)))+"]")
r("if(inside(x,z,-6)||road(x,z).d<6)continue;put(R()<.6","if(inside(x,z,-6)||road(x,z).d<6||x>90&&abs(z)<110)continue;put(R()<.6")
r("[[XB[0]-1,0,1.2,140],[XB[1]+1,0,1.2,140],[0,ZB[0]-1,140,1.2],[0,ZB[1]+1,140,1.2]]","[[XB[0]-1,0,1.2,140],[XB[1]+1,0,1.2,140],[-34,ZB[0]-1,180,1.2],[-34,ZB[1]+1,180,1.2]]")
i=s.index("  for(const[q,a]of[[[[-60,-110]");j=s.index("\n",i);s=s[:i]+s[i:j].replace(s[i+len("  for(const[q,a]of"):s.index(")for(let u=-90",i)],"[[[[50,-42],[74,-34],[70,-22],[52,-24]],-.3],[[[62,34],[84,28],[88,46],[72,52]],.4]]")+s[j:]
r("RS[[2,3,6,7,8,9,10,11][floor(R()*8)]]||RS[7]","RS[floor(R()*RS.length)]")
r("[[-34.6,2.2],[-12.6,5.2],[5.6,-6],[8.6,-11.4],[52.4,-90],[49.4,-89.4],[26,-46.5],[-50.4,19.6]]","[[-117,41],[-101,12],[-7,40],[-6.6,60],[11,-11],[14.6,6],[32.4,-23],[55.6,8]]")
r("pr('trunk',-49,1.5,.5,1.3,{b:[1.6,.17,.2]});pr('trunk',18,33,2.1,1.2);","pr('trunk',-140,44,.5,1.3,{b:[1.6,.17,.2]});pr('trunk',-24,40,2.1,1.2);")
r("/* places a soldier can shelter: beside low walls","""/* the moat, and cells nobody can walk: water, except where something bridges it */
{const g=new T.BufferGeometry(),P=[],I=[],st=2;for(let x=XB[0]-8;x<=XB[1]+8;x+=st)for(let z=ZB[0]-8;z<=ZB[1]+8;z+=st){let w=false;for(const[a,b]of[[0,0],[st,0],[0,st],[st,st]])if(H(x+a,z+b)<-3.05)w=true;if(!w)continue;const n=P.length/3;for(const[a,b]of[[0,0],[st,0],[0,st],[st,st]])P.push(x+a,-3.15,z+b);I.push(n,n+2,n+1,n+1,n+2,n+3)}g.setAttribute('position',new T.BufferAttribute(new Float32Array(P),3));g.setIndex(I);g.computeVertexNormals();const m=new T.Mesh(g,std({color:0x1c211b,roughness:.07,metalness:0}));m.material.water=1;m.receiveShadow=true;scene.add(m);
 const deck=(x,z)=>DECK.some(([a,b,c,d,h])=>{const ex=c-a,ez=d-b,t=clamp(((x-a)*ex+(z-b)*ez)/(ex*ex+ez*ez));return hypot(x-a-ex*t,z-b-ez*t)<h+.05});for(let j=0;j<NZ;j++)for(let i=0;i<NX;i++){const x=X0+i/2+.25,z=Z0+j/2+.25;if(H(x,z)<-1.6&&!deck(x,z)&&!nav[j*NX+i])nav[j*NX+i]=1}}
/* places a soldier can shelter: beside low walls""")
# ---------- ladders
r("n++<22000","n++<90000")
r("function moveTo(s,x,z,sp,dt){","""/* the engineers' ladder: nine metres, one man at a time */
const ladM=(()=>{const G_=[],w=std({map:woodT,color:0xb59b74,roughness:.85});for(const L of LAD){const y0=floorAt(L.b[0],L.b[1],L===LAD[2]?0:H(...L.b)+.3),y1=H(...L.t),dx=L.t[0]-L.b[0],dz=L.t[1]-L.b[1],d=hypot(dx,dz),ux=dx/d,uz=dz/d;/* the head rests on the coping */const hx=L.b[0]+ux*(d-1.55),hz=L.b[1]+uz*(d-1.55),top=y1+.55,g=new T.Group(),A=V(L.b[0]+ux*.1,y0,L.b[1]+uz*.1),B=V(hx-ux*.55,top,hz-uz*.55),e=B.clone().sub(A),l=e.length(),p=[];L.y0=y0;L.y1=y1;L.u=[ux,uz];L.h=[B.x-ux*.28,B.z-uz*.28];L.n=max(2.5,l/1.35);
 for(const q of[-.2,.2])p.push(rod(V(q,0,0),V(q*.82,l,0),.032,'#c9b48c',8));for(let y=.3;y<l;y+=.29)p.push(rod(V(-.2,y,0),V(.2,y,0),.017,'#a8926c',6));const m=new T.Mesh(merge(p),std({vertexColors:true,roughness:.85}));m.quaternion.setFromUnitVectors(V(0,1,0),e.clone().normalize());const yaw=new T.Quaternion().setFromAxisAngle(V(0,1,0),Math.atan2(ux,uz));m.quaternion.multiply(yaw);m.position.copy(A);m.castShadow=true;m.visible=false;scene.add(m);L.m=m}return 1})();
const ladPos=(L,k)=>{/* foot, up the rungs, over the top */const a=.86;if(k<a){const e=k/a;return[lerp(L.b[0],L.h[0],e),lerp(L.y0,L.y1-.15,e),lerp(L.b[1],L.h[1],e)]}const e=(k-a)/(1-a);return[lerp(L.h[0],L.t[0],e),lerp(L.y1-.15,L.y1+.1,min(1,e*2.2)),lerp(L.h[1],L.t[1],e)]};
function raise(i,say_){const L=LAD[i];if(!L||L.up)return;L.up=true;L.m.visible=true;snd('clack',V(L.b[0],L.y0+1,L.b[1]),1);later(.35,()=>snd('clack',V(L.h[0],L.y1,L.h[1]),.9));for(const s of fighting('us'))if(!s.rd){s.t=min(s.t||0,.5);if(s.st=='hide')s.st='plan'}if(say_)note(say_)}
function moveTo(s,x,z,sp,dt){if(s.vt?.lad!==undefined){const v=s.vt,L=LAD[v.lad];if(!v.on){if(L.who&&L.who!==s&&!L.who.dead&&!L.who.rd&&L.who.vt?.on&&L.who.vt.lad===v.lad||P.lad?.i===v.lad){s.spd=0;s.vx=s.vz=0;s.crT=.8;return false}L.who=s;v.on=1}v.t+=dt/L.n;const k=clamp(v.t),p=ladPos(L,v.d>0?k:1-k);s.x=p[0];s.y=p[1];s.z=p[2];s.yaw=Math.atan2(L.u[0],L.u[1]);s.vx=s.vz=0;s.spd=1.1;s.crT=.25;if(k>=1){L.who=null;s.vt=null;return true}return false}
 if(s.path[0]&&s.path[0][2]>=100&&s.path[0][0]==x&&hypot(x-s.x,z-s.z)<7){const i=s.path[0][2]-100,L=LAD[i];if(!L.up){s.path.length=0;return true}s.vt={lad:i,t:0,d:hypot(s.x-L.b[0],s.z-L.b[1])<hypot(s.x-L.t[0],s.z-L.t[1])?1:-1};return false}
""")
r("function brain(s,dt){","function brain(s,dt){if(s.vt?.lad!==undefined){if(s.vt.on){moveTo(s,0,0,0,dt);if(s.vt)return}else if(s.st!='run')s.vt=null}")
# the walls cut the ground into separate pieces; only the ladders join them, so a route is worked out piece by piece
r("function path(ax,az,bx_,bz){const r=","""const RG=new Uint8Array(NX*NZ);let rgN=-1;function regions(){rgN=boxes.length;RG.fill(0);let id=0;const st=[],D=[1,-1,NX,-NX];const cnt=[0];for(let k0=0;k0<NX*NZ;k0++){if(RG[k0]||nav[k0])continue;const a=[];id=min(254,id+1);RG[k0]=id;st.push(k0);let n=0;while(st.length){const k=st.pop();n++;if(n<60)a.push(k);const i=k%NX;for(const d of D){const q=k+d;if(q<0||q>=NX*NZ||d==1&&i==NX-1||d==-1&&!i||nav[q]||RG[q])continue;RG[q]=id;st.push(q)}const v=vlt.get(k);if(v)for(const[q,t]of v)if(t<100&&!RG[q]&&!nav[q]){RG[q]=id;st.push(q)}}if(n<60){for(const k of a)RG[k]=255;id--}}}
function regAt(x,z){const i=ni(x),j=nj(z);for(let r=0;r<5;r++)for(let dj=-r;dj<=r;dj++)for(let di=-r;di<=r;di++){if(max(abs(di),abs(dj))!=r)continue;const q=RG[clamp(j+dj,0,NZ-1)*NX+clamp(i+di,0,NX-1)];if(q&&q<255)return q}return 0}
/* the first ladder on the way from one place to another: [number, going up] */
function ladNext(ax,az,cx,cz){if(rgN!=boxes.length&&rgN>=0&&Math.random()<.02||rgN<0)regions();const a=regAt(ax,az),b=regAt(cx,cz);if(!a||!b||a==b)return null;const seen=new Set([a]);let q=[[a,null]];while(q.length){const n=[];for(const[r,f]of q)for(let i=0;i<LAD.length;i++){const L=LAD[i],u=regAt(...L.b),v=regAt(...L.t),o=r==u?v:r==v?u:0;if(!o||seen.has(o))continue;const g=f||[i,r==u];if(o==b)return g;seen.add(o);n.push([o,g])}q=n}return null}
function path(ax,az,bx_,bz){const o=[];for(let k=0;k<4;k++){const n=ladNext(ax,az,bx_,bz);if(!n)break;const L=LAD[n[0]],a=n[1]?L.b:L.t,c=n[1]?L.t:L.b;o.push(...path1(ax,az,...a));if(hypot((o.length?o[o.length-1][0]:ax)-a[0],(o.length?o[o.length-1][1]:az)-a[1])>.3)o.push([...a]);if(!L.up)return o;o.push([c[0],c[1],100+n[0]]);[ax,az]=c}o.push(...path1(ax,az,bx_,bz));return o}
function path1(ax,az,bx_,bz){const r=""")
r("q=covers.filter(c=>{const a=c.x-P.p.x","q=covers.filter(c=>{if(regOf(c)!=regAt(P.p.x,P.p.z))return false;const a=c.x-P.p.x")
r("for(const c of covers){const ds=hypot(c.x-s.x,c.z-s.z);if(ds>reach)continue;","const rs=regAt(s.x,s.z);for(const c of covers){const ds=hypot(c.x-s.x,c.z-s.z);if(ds>reach||rs&&regOf(c)!=rs)continue;")
r("extra(touch?2:4,h.m)","extra(2,h.m)")
r("function path1(","const regOf=c=>{if(c.rn!==rgN){c.rn=rgN;c.rg=regAt(c.x,c.z)}return c.rg};\nfunction path1(")
# where the way on is a ladder: work up to its foot from cover to cover, then climb, no more than three men at a time
r("function anchor(s){","""function ladWay(s){if(s.f!='us'||s.ord?.m=='hold'||G.mode!='play')return null;const g=s.ord&&s.ord.m!='follow'?[s.ord.x,s.ord.z]:[P.p.x,P.p.z],nx=ladNext(s.x,s.z,g[0],g[1]);if(!nx||!LAD[nx[0]].up)return null;const p=path(s.x,s.z,g[0],g[1]);const i=p.findIndex(q=>q[2]>=100);if(i<0)return null;const li=p[i][2]-100,L=LAD[li];let l=0,x=s.x,z=s.z;const at=[];for(let k=0;k<i;k++){const d=hypot(p[k][0]-x,p[k][1]-z);at.push([l,l+d,x,z,p[k][0],p[k][1]]);l+=d;x=p[k][0];z=p[k][1]}
 const on=soldiers.filter(q=>q!==s&&q.lw===li&&fitUS(q)&&q.st=='run').length;if(l<16){if(on>=3)return{wait:1};return{climb:p,li}}const w=min(l-5,10);for(const a of at)if(a[1]>=w){const k=(w-a[0])/max(.01,a[1]-a[0]);return{x:lerp(a[2],a[4],k),z:lerp(a[3],a[5],k)}}return null}
function anchor(s){""")
r("const[ax,az,r]=anchor(s),hot=s.sup>.9,","s.lw=-1;const W=ladWay(s);if(W?.climb){s.cv=null;s.hs=null;s.path=W.climb;s.lw=W.li;s.st='run';s.t=45;s.dash=0;s.stt=1;s.low=false;s.cyc=0;break}if(W?.wait){s.st=canSup(s)?'fire':'hide';s.bld=true;s.pre=.4;s.n=s.gun=='lmg'?10:4;s.t=RR(2.5,4);break}const[ax,az,r]=W?[W.x,W.z,8]:anchor(s),hot=s.sup>.9,")
r("c=pickCover(s,ax,az,r,hot);if(c){s.cv=c;","c=(c=>{if(!W||c&&hypot(c.x-W.x,c.z-W.z)<hypot(s.x-W.x,s.z-W.z)-1.5)return c;const[x,z]=snap(W.x+rnd(2.5),W.z+rnd(2.5));return{x,z,fx:x,fz:z,low:true}})(pickCover(s,ax,az,r,hot));if(c){s.cv=c;")
k=s.index("N.generateTileCache(");i=s.rindex("I.push(a,a+nx,a+1,a+1,a+nx,a+nx+1)",0,k);s=s[:i]+"if(![a,a+1,a+nx,a+nx+1].some(k=>P[k*3+1]<-1.4))"+s[i:]
# the player: raise it, climb it
r("function stepPlayer(dt){const w=WEP[P.w];","""function wish(){const gp=navigator.getGamepads?.()?.[0];let f=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)-(gp?gp.axes[1]:0)+touchI.mz,s=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+(gp?gp.axes[0]:0);return[clamp(f,-1,1),clamp(s,-1,1)]}
/* walk into the foot, or back over the top, and you are on it. Raising one still takes the action button */
function ladders(dt){if(P.lad||P.man)return;P.ladT=max(0,(P.ladT||0)-dt);const[f,sd]=wish(),c=cos(P.yaw),n=sin(P.yaw),wx=-n*f+c*sd,wz=-c*f-n*sd;let R_=-1,Nr=0;if(!keys.KeyF)P.ladF=0;for(let i=0;i<LAD.length;i++){const q=LAD[i],a=hypot(q.b[0]-P.p.x,q.b[1]-P.p.z),b=hypot(q.t[0]-P.p.x,q.t[1]-P.p.z),lo=a<3.2&&abs(P.p.y-q.y0)<1.6;if(!q.up){if(lo&&G.ph==i)R_=i;continue}if(P.ladT>0)continue;
  /* near the foot, or squeezed in between it and the wall: walk at it, or press the action button. The same from the top. */const off=(x,z)=>abs((P.p.x-x)*q.u[1]-(P.p.z-z)*q.u[0]),al=(x,z)=>(P.p.x-x)*q.u[0]+(P.p.z-z)*q.u[1],go=wx*q.u[0]+wz*q.u[1],us=(keys.KeyF||touchI.use)&&!P.ladF,
   nl=lo&&off(...q.b)<1.35&&al(...q.b)>-2.3&&al(...q.b)<2.2,nt=abs(P.p.y-q.y1)<1.6&&off(...q.t)<1.35&&abs(al(...q.t))<2.4,at=nl&&(us||al(...q.b)>-1.1&&go>.3),down=!at&&nt&&(us||al(...q.t)<1.1&&go<-.5);if(nl||nt)Nr=nl?1:2;if(!at&&!down)continue;if(q.who&&!q.who.dead&&q.who.vt?.on&&q.who.vt.lad===i&&abs((q.who.vt.d>0?q.who.vt.t:1-q.who.vt.t)-(down?1:0))<.22){if(!(P.ladN>G.t)){P.ladN=G.t+3;note('Wait for the man on the ladder')}continue}
  P.lad={i,k:down?.985:.02,b:0,f:[P.p.x,P.p.y,P.p.z],y:P.yaw,fl:down&&f>.25?1:0};if(!G.ladH){G.ladH=1;note('Forward climbs, back goes down, jump lets go')}P.wantAds=false;P.rel=0;P.pr=P.cr=false;P.sl=0;P.ladF=1;snd('clack',null,.35,.8);break}
 const can=(R_>=0||Nr>0)&&!P.lad;if(can!==!!G.ladP||can){if(!G.aidM||can)$('use').hidden=!can}G.ladP=can;G.canP=can;if(!can)return;if(R_<0){$('ut').textContent=(touch?'Tap to ':'F to ')+(Nr==1?'climb the ladder':'go down the ladder');$('bar').style.width='0%';return}P.ladF=1;$('ut').textContent=(touch?'Hold to ':'Hold F to ')+'raise the ladder';if(keys.KeyF||touchI.use){G.plant+=dt/2.4;if(G.plant>=1){G.plant=0;raise(R_,'Ladder up')}}else G.plant=max(0,G.plant-dt);$('bar').style.width=min(1,G.plant)*100+'%'}
function stepPlayer(dt){const w=WEP[P.w];if(P.lad&&G.mode=='play'){const gp=navigator.getGamepads?.()?.[0],q=P.lad,L=LAD[q.i],W=Math.atan2(-L.u[0],-L.u[1]);let[f]=wish();/* forward is up and back is down, wherever you look. Only if you walked off the top going forward does holding it carry on down, until you let go */if(q.fl){if(f<.25)q.fl=0;else f=-f}const fast=keys.ShiftLeft&&abs(f)>.5&&P.stm>.04;body(dt,fast&&!q.sl);q.b=min(1,q.b+dt/.24);
  if(keys.Space&&!keys.sp0&&q.b>=1){/* push off and drop */keys.sp0=1;P.lad=null;P.ladT=.7;P.v.set(-L.u[0]*2.6,1.4,-L.u[1]*2.6);P.p.x-=L.u[0]*.12;P.p.z-=L.u[1]*.12;P.gr=false;return}keys.sp0=keys.Space;
  const v=q.sl?-5.2:f*(fast?2.35:1.5)*(1-.45*P.leg)*(1-.3*(P.aL||0));q.k=clamp(q.k+(q.b>=.5||q.sl?v:0)*dt/L.n);const p=ladPos(L,q.k),e=ss(0,1,q.b);P.p.set(lerp(q.f[0],p[0],e),lerp(q.f[1],p[1],e),lerp(q.f[2],p[2],e));P.v.set(0,0,0);P.gr=true;P.wantAds=false;P.cr=P.pr=false;P.spd=abs(v);P.run=lerp(P.run||0,1,.16);P.eye=lerp(P.eye,1.55,.2);
  /* hand over hand: a dip and a small roll with each rung */P.ladS=(P.ladS||0)+v*dt;const r_=P.ladS/.62;P.p.y+=.028*sin(r_*2*PI)*e;P.kr=lerp(P.kr||0,sin(r_*PI)*.5*min(1,abs(v)),.2);P.stepD+=abs(v)*dt;if(P.stepD>(q.sl?.8:.36)){P.stepD=0;snd('step',null,q.sl?.25:.34,1.5)}
  if(gp&&(gp.axes[2]||gp.axes[3])){const k=padSlow()*dt;P.yaw-=gp.axes[2]*k;P.pitch=clamp(P.pitch-gp.axes[3]*k,-1.45,1.45)}let a=mod(P.yaw-W+PI,2*PI)-PI;if(q.b<1)a=lerp(a,clamp(a,-.5,.5),.22);P.yaw=W+clamp(a,-1.75,1.75);
  if(v>0&&q.k>=1||v<0&&q.k<=0){if(q.sl){snd('thud',null,.5);rum(.3,.3,.12)}P.lad=null;P.ladT=v>0?.8:1.3;if(v<0){P.p.x-=L.u[0]*.55;P.p.z-=L.u[1]*.55}P.p.y=floorAt(P.p.x,P.p.z,P.p.y+.3)}P.hurtT+=dt;P.kp*=exp(-dt*7.5);P.kb*=exp(-dt*13);P.shake*=exp(-dt*4.2);P.sw=0;P.ads=max(0,P.ads-dt*5);return}""")
# ---------- the mission
cut("const PH=[\n","/* nearest open ground to a point */",r"""const PH=[
 {t:'4 November 1918, 1130. The outer work',d:'The town is surrounded and will not give in. Our guns must leave it alone: thousands of French people live inside. Get the ladder against the first wall and clear the top.',m:[-98,34],hr:11.5,cp:[-157,38],lad:0,e:[[-119.6,40,'mg'],[-121,46.4,'kar'],[-116,33,'kar'],[-108,14,'kar'],[-100,50,'kar'],[-92,24,'kar'],[-84,50,'kar'],[-76,34,'mp40'],[-88,4,'kar']]},
 {t:'1230. The second wall',d:'Pull the ladder up behind you and go down the grass bank. Another wall, the same again. Put a Lewis gun on top.',m:[-6.5,45],hr:12.5,cp:[-74,44],lad:1,e:[[-8.8,40,'mg'],[-8.6,57,'kar'],[-8.4,31,'kar'],[-8,66,'kar'],[-22,58,'kar'],[-28,36,'kar'],[-6,24,'kar']]},
 {t:'1600. The sluice bridge',d:'The last wall is too high from the moat. The ladder only reaches from a stone bridge a foot or two wide, by the sluice. Keep their heads down on the rampart, then climb.',m:[11,-7],hr:15.9,cp:[-7,34],lad:2,e:[[9.4,-14.4,'mg'],[11,3,'kar'],[17,20,'kar'],[7,-24,'kar'],[21,34,'kar'],[15,-10,'kar'],[22,2,'kar']]},
 {t:'1620. Into the town',d:'You are over. Take the guard post on the boulevard before they wake up to it, and get into the Rue Baillon. Mind the people in the houses.',m:[60,6],hr:16.3,cp:[12,-8],e:[[30.6,-26.6,'kar'],[33,-24,'kar'],[53,11.6,'mg'],[40,0,'kar'],[48,18,'kar'],[62,-12,'kar'],[70,8,'mp40'],[80,-4,'kar'],[60,22,'kar'],[44,-10,'kar']]}];
""")
r("if(n==3){G.bz=snap(7.6,-13.8)}","G.plant=0;P.lad=null;LAD.forEach((L,i)=>{const u=i<n;if(L.up!==u){L.up=u;L.m.visible=u}L.who=null});regions();G.stk=0;G.surr=0;G.cfT=0;lowerFlags();civOff();")
s=s.replace("if(G.ph<2&&G.n0&&","if(G.ph<3&&G.n0&&",1);r("if(G.ph<2){if(!en.length)return next();","if(h.lad!==undefined){ladders(dt);if(!LAD[h.lad].up)mk=LAD[h.lad].b}else ladders(dt);stepFlags();deckKeep(dt);if(h.lad!==undefined&&!(G.stk>>h.lad&1)){const L=LAD[h.lad],d=hypot(P.p.x-L.t[0],P.p.z-L.t[1]);if(d<(h.lad==2?30:27)&&G.calm<=0){G.stk|=1<<h.lad;stokes(h.lad)}}if(G.ph==3)crowdLoad();if(G.ph<4){/* a position is carried when you stand on it: up on the ramparts they lost heart quickly, as they did on the day */const own=hypot(P.p.x-h.m[0],P.p.z-h.m[1])<9&&P.p.y>H(...h.m)-1.5&&!en.some(s=>hypot(s.x-P.p.x,s.z-P.p.z)<(G.ph>1?9:13)&&s.sup<2);G.own=own?(G.own||0)+dt:max(0,(G.own||0)-dt*.5);if(!en.length||G.own>7&&en.length<=G.n0*(G.ph>1?.85:.5)){G.own=0;return G.ph==3?surrender():next()}")
r("function next(){","""/* the garrison gives in: the men still under arms come out with their hands up, and it is over */
function surrender(){if(G.surr)return;G.surr=1;note('They are giving up all over the town');crowdLoad();raiseFlags();for(const q of fighting('de'))later(RR(.3,5),()=>{if(!q.dead&&!q.out&&!q.rd){if(q.st=='mg')q.st='plan';yieldUp(q)}});civPeep(5,48);civOut();later(15.6,()=>{BUF.crowd&&snd('crowd',V(P.p.x+4,P.p.y+1,P.p.z-3),1.6)});later(1.5,()=>{BUF.bell&&snd('bell',V(120,14,-20),1.6)});later(2.2,()=>{BUF.crowd&&snd('crowd',V(66,3,-2),1.5)});later(6,()=>note('Shutters are opening. People are coming out into the street'));const at=[[64,-4],[66,-2.6],[69,-5],[72,-6.4],[75,-5],[62,-2]];at.forEach(([x,z],i)=>later(.5+i*.9,()=>{const[a,b]=snap(x,z),q=new Soldier('de',a,b,'kar',{alert:true,st:'plan'});q.quiet=true;soldiers.push(q);later(.4,()=>{if(!q.dead)yieldUp(q)})}));later(31,()=>{G.surr=0;if(G.mode=='play')win()})}
function next(){""")
r("function battlefield(dt){","function battlefield(dt){if(G.ph>1)return;")
r("const d=hypot(P.p.x-GX","const d=hypot(P.p.x-GX")
r("[[16.8,6.1,-48.8,1.2],[-21.4,3.5,23.4,1]]","[[88,4.5,-14,1.1],[-150,.3,-20,.5]]")
r("P={p:V(-78,4,18)","P={p:V(-157,4,38)")
r("if(G.mode=='menu')return[-22,2,14];","if(G.mode=='menu')return[-140,40,12];")
r("[[-30,1.2],[-26,8.6],[-21,-7.4],[-34,12]]","[[-141,36],[-139,43],[-145,30],[-147,46]]")
i=s.index("const SHOT=[{l:17");j=s.index("];",i);s=s[:i]+"const SHOT=[{l:17,a:[-150,1.7,33],b:[-146,1.9,35],c:[-124,8,41],d:[-122,8.4,42],f:[46,43]},{l:16,a:[-28,4.5,10],b:[-22,4.2,16],c:[6,5,-6],d:[8,5,2],f:[44,42]},{l:16,a:[20,1.8,-12],b:[24,1.7,-14],c:[60,8,6],d:[64,8,0],f:[42,40]}"+s[j:]
# ---------- the light: 4 November, French time was Greenwich time then; a dull autumn day
r("164+(h-14)/24","308+(h-12)/24");r("((h-2)*60+eq-4.96)/4","(h*60+eq+14.53)/4");r("la=49.3*PI/180","la=50.2466*PI/180")
r("sun.intensity=lerp(4.6,5.8,k)","sun.intensity=lerp(3.4,4.4,k)")
r("Object.assign(G,{IT,LOAD,","Object.assign(G,{LAD,raise,regAt,ladNext,ladPos,surrender,IT,LOAD,")

# ---------- the people of the town (civ18.js)
r("new Float32Array(ROWT*MAXS*2*4);skT.value=new T.DataTexture(skD,ROWT,MAXS*2","new Float32Array(ROWT*MAXS*3*4);skT.value=new T.DataTexture(skD,ROWT,MAXS*3")
r("for(const k of['us','de']){const de=k=='de';FM[k]","for(const k of['us','de','cm','cw']){const de=k=='de';FM[k]")
r("row=(f=='de'?MAXS:0)+n","row=(f=='de'?MAXS:f=='cm'?MAXS*2:f=='cw'?MAXS*2+14:0)+n")
r("const ix={us:0,de:0};for(const f of['us','de'])for(const l of FM[f])for(const m of l)m.count=0;","const ix={us:0,de:0,cm:0,cw:0};for(const f in FM)for(const l of FM[f])for(const m of l)m.count=0;for(const c of CIV)if(!c.win||c.lo<1)c.draw(ix);")
r("skT.value.needsUpdate=true;for(const f of['us','de'])for(const l of FM[f])","skT.value.needsUpdate=true;for(const f in FM)for(const l of FM[f])")
r("if(this.armed===false){const up=","if(this.civ)civArms(this,g,gF,gL,L,F,che,gw,dt);else if(this.armed===false){const up=")
r("function shoot(){const w=WEP[P.w];","function shoot(){const w=WEP[P.w];if(G.surr&&!G.cfT){G.cfT=1;note('Cease fire. They have given up')}")
# ---------- a bullet does not ask whom it hits
r("function rayHit(o,d,mx,skip,all){let b=null,bt=mx,part='',gz=false;for(const s of soldiers){","function rayHit(o,d,mx,skip,all){let b=null,bt=mx,part='',gz=false;for(const s of CIV.length?soldiers.concat(CIV.filter(c=>!c.win||c.lo<.7)):soldiers){")
r("for(const s of soldiers){const c=t3.copy(s.j[1]),d=c.distanceTo(p);if(d<R_","for(const s of CIV.length?soldiers.concat(CIV):soldiers){const c=t3.copy(s.j[1]),d=c.distanceTo(p);if(d<R_")
r("function blasted(s,k,d,byP){","function blasted(s,k,d,byP){if(s.civ&&k>.22)civHit(s,byP);")
r("function wound(s,dm,imp,at,byP,part='c',en=1){if(s.dead)return;","function wound(s,dm,imp,at,byP,part='c',en=1){if(s.dead)return;if(s.civ)civHit(s,byP);")
r(" if(s.rd&&part!='x'){/* already on the ground */"," if(s.civ&&!s.rd){if(part=='h'||part=='c'&&big){s.die(imp.clone().multiplyScalar(.3),at);return}goDown(s,{bleed:part=='c'||part=='g'?RR(12,30):RR(60,120),mode:'hurt',imp:imp.clone().multiplyScalar(.2),at});return}\n if(s.rd&&part!='x'){/* already on the ground */")
r("function counted(s,byP){if(s.cnt)return;s.cnt=true;","function counted(s,byP){if(s.cnt)return;s.cnt=true;if(s.civ)return;")
r("function flyHat(s,imp){if(s.hat===false)return;s.hat=false;","function flyHat(s,imp){if(s.hat===false)return;s.hat=false;if(s.civ)return;")
r("function say(s,key,o={}){if(S.voice=='Off'||s.dead&&!o.last)return false;","function say(s,key,o={}){if(S.voice=='Off'||s.civ||s.dead&&!o.last)return false;")
r("['Those who fell',","...(G.cvK?[['Civilians you shot',G.cvK]]:[]),['Those who fell',")
r("Object.assign(G,{LAD,","Object.assign(G,{inHouse,road,CIV,civPeep,civOut,stepCiv,LAD,")
r("G.tick=dt=>{if(!G.paused&&G.mode!='win')step(dt);","G.tick=dt=>{if(!G.paused&&G.mode!='win'){step(dt);if(G.mode=='play')stepCiv(dt)}")
# ---------- 1918: models, weapons, men and what they say
WNZ="const WPN_={garand:{s:'smle',by:1,t:.095,ads:-.0410,tg:[-.035,.002],turn:1.1,keep:1,mz:-.78,mt:[0,.075,-.08]},kar:{s:'gew98',t:.105,ads:-.0374,rh:[.004,-.018,.010],tg:[-.038,.002],turn:1.5,mz:-.91,mt:[0,.075,-.09]},lmg:{s:'lewis',t:.10,ads:-.0775,tg:[-.023,0],open:1,up:1,mz:-.89,mt:[0,.085,-.108]},mg:{s:'mg0815',t:0,ads:-.1010,tg:[-.027,.006],mz:-.95,mt:[.09,-.04,-.178]},pistol:{s:'webley',t:0,ads:-.0336,tg:[-.023,-.006],mz:-.19},nade:{s:'mills'}};";r("'yard44.bin',","");i=s.index("/*L44*/");j=s.index("/*L44*/",i+7);s=s[:i]+"function stepHens(){}\n"+s[j+7:];i=s.index(",'garand.bin'");j=s.index('/*W44*/');s=s[:i]+",...['smle','gew98','lewis','mg0815','webley','mills','s8498'].map(n=>`w_${n}.bin`)"+s[j:];i=s.index('/*WPN_*/');j=s.index('/*WPN_*/',i+8);s=s[:i]+WNZ+s[j+8:];s=s.replace('/*BAY*/false/*BAY*/','true',1);r("['us.bin','de.bin','guns.bin','tank.bin'","['us18.bin','de18.bin','cm18.bin','cw18.bin','guns18.bin','tank.bin'");r("'Building Carentan'","'Building Le Quesnoy'")
r("function pgeo(n){const m=AS[n];","const AS18={carbine:'garand',thompson:'garand',bazooka:'garand',mp40:'kar',carbine1:'garand1',thompson1:'garand1',bazooka1:'garand1',mp401:'kar1'};function pgeo(n){n=AS18[n]||n;const m=AS[n];")
r("const HS44=true;","const HS44=false;")
r("if(VISB)BNC.set(.36,.33,.27).multiplyScalar(.35+1.9*max(0,SUN.y));","if(VISB)BNC.set(.34,.36,.37).multiplyScalar(.55);")
r("try{const r=await load_('a/vis.bin');if(!r.ok)throw 0;","try{const r=await load_('a/vis18.bin');if(!r.ok)throw 0;")
r("{n:'M1 Garand',geo:pgeo('garand'),mag:8,res:88,rate:.17,auto:false,dmg:72,hip:[.105,-.128,-.31],ads:[0,-.0521,-.275]","{n:'SMLE No 1 Mk III*',geo:pgeo('garand'),mag:10,res:120,rate:1.15,auto:false,dmg:80,hip:[.105,-.128,-.31],ads:[0,-.0488,-.29]")
r("kick:1.25,spread:.028,snd:'garand',rel:2.0,fov:46,muz:[0,.017,-.78]","kick:1.35,spread:.024,snd:'kar',rel:3.4,fov:46,muz:[0,.017,-.79]")
r("{n:'M1911',geo:pgeo('pistol'),mag:7,res:35,rate:.15","{n:'Webley Mk VI',geo:pgeo('pistol'),mag:6,res:18,rate:.32")
r("ads:[0,-.0335,-.42]","ads:[0,-.0380,-.42]");r("rel:1.5,fov:54,muz:[0,.014,-.15]","rel:3.2,fov:54,muz:[0,.014,-.24]")
r("Array({garand:15,","Array({garand:17,");r("P.w=m;P.have=[m];P.nade=3;P.smk=2;","P.w='garand';P.have=['garand','pistol'];P.nade=3;P.smk=2;P.radio=1;")
r("arm:['Rifle','Carbine','Thompson']","arm:['Rifle']");r("if(S.arm=='BAR')S.arm='Rifle'","S.arm='Rifle'")
r("const clipW=k=>k=='garand'||k=='kar'?'clips':k=='mg'||k=='lmg'?'belts':'magazines';","const clipW=k=>k=='garand'?'magazines':k=='kar'?'clips':k=='mg'?'belts':k=='lmg'?'drums':'cylinders';");r("const NZ_=0,","const NZ_=1,")
# working the bolt: the right hand leaves the grip, lifts and draws, and the rifle tips a little
r("let L=w.L.position.set(...w.lh.slice(0,3));","{const q=P.w=='garand'?(G.t-(P.fT??-9)-.22)/.72:-1,on=q>0&&q<1&&!P.rel,u=on?sin(PI*q):0,b=on?ss(.10,.38,q)-ss(.48,.78,q):0;w.R.position.set(w.rh[0]+.030*u,w.rh[1]+.050*u,w.rh[2]-.030*u+.075*b);w.R.rotation.set(0,0,-.35*u);w.g.rotation.z+=.10*u;w.g.position.y-=.010*u;if(on&&!P.bltS&&q>.12){P.bltS=1;snd('clack',null,.45)}if(q<0||q>=1)P.bltS=0}let L=w.L.position.set(...w.lh.slice(0,3));")
r("s.n=s.gun=='kar'?(R()<.5?1:2)","s.n=s.gun=='kar'||s.gun=='garand'?(R()<.5?1:2)");r("s.cd=s.gun=='kar'?RR(1.7,2.5)","s.cd=s.gun=='kar'?RR(1.9,2.9):s.gun=='garand'?RR(1.5,2.3)");r("if(s.gun=='kar')s.bolt=1","if(s.gun=='kar'||s.gun=='garand')s.bolt=1")
r("const AM={kar:[5,3.3],garand:[8,2.2],mp40:[32,2.8],thompson:[20,2.7],carbine:[15,2.4],lmg:[250,8.5],mg:[50,5.2]}","const AM={kar:[5,3.3],garand:[10,3.6],mp40:[5,3.3],thompson:[10,3.6],carbine:[10,3.6],lmg:[47,4.2],mg:[100,7.5]}")
s=s.replace("s.gun='lmg';s.am=250","s.gun='lmg';s.am=47").replace("q.gun='lmg';q.am=100","q.gun='lmg';q.am=47").replace("s.gun='lmg';s.am=150","s.gun='lmg';s.am=47")
r("const LOAD={garand:16,thompson:8,carbine:6,lmg:4,kar:12,mp40:6,mg:14}","const LOAD={garand:16,thompson:16,carbine:16,lmg:12,kar:18,mp40:18,mg:9}")
r("garand:{v:853,d:66,p:1.05,s:.0095}","garand:{v:744,d:68,p:1,s:.0095}");r("kar:{v:760,d:68,p:1,s:.0100}","kar:{v:880,d:68,p:1.05,s:.0100}");r("mg:{v:755,d:62,p:1,s:.0150}","mg:{v:880,d:64,p:1.05,s:.0150}");r("lmg:{v:850,d:68,p:1,s:.0135}","lmg:{v:744,d:66,p:1,s:.0135}")
r("s.gun=='mp40'||s.gun=='thompson'?'smg':s.gun,o,","s.gun=='garand'||s.gun=='mp40'?'kar':s.gun=='mg'?'lmg':s.gun,o,")
r("lmg:[-.19,-.10,.12,-.10]","lmg:[-.105,-.108,.14,-.075]")
s=s.replace("s.role='bar';s.gun='lmg'","s.role='bar';s.gun='lmg'")
r("for(const r of['bar','radio','rocket','barmate'])if(need(r))","for(const r of['bar','barmate'])if(need(r))");s=s.replace("{bar:'Machine gun',barmate:'Ammunition'","{bar:'Lewis gun',barmate:'Lewis No 2'")
s=s.replace("gun:pk(['garand','carbine'])","gun:'garand'")
# no wireless down here: a signaller passes the word back to the Stokes mortars, and they may not touch the town
r("if(!radioNear())return note('You need the radio man beside you, alive or dead');","")
r("if(hypot(p.x-P.p.x,p.z-P.p.z)<28)return note('Too close to call that in');","if(hypot(p.x-P.p.x,p.z-P.p.z)<28)return note('Too close to call that in');if(p.x>24)return note('The mortars may not fire into the town. There are French people in every cellar');")
r("['Fire mission. Rounds on the way.','Roger. Fire mission, over.','Shot, over. Rounds on the way.']","['Signal the Stokes guns! There! Rapid fire!','Get word to the mortars! On that wall!','Stokes guns! Give them a dozen, there!']")
i=s.index("const NAMES=[");j=s.index("];",i)+2
s=s[:i]+"const NAMES='Sgt. Aitken,Rfn. Barlow,Cpl. Cullen,Rfn. Duggan,Rfn. Eastwood,L/Cpl. Fenton,Rfn. Gillies,Rfn. Harcourt,Rfn. Inglis,Rfn. Jamieson,Rfn. Keogh,Cpl. Lawson,Rfn. Mcleod,Rfn. Naylor,Rfn. Ogilvie,L/Cpl. Paterson,Rfn. Quinlan,Rfn. Rennie,Rfn. Sinclair,Rfn. Tasker,Rfn. Urquhart,Rfn. Vickery,Rfn. Wishart,Rfn. Yule'.split(',');"+s[j:]
i=s.index("NAMES.push(...[");j=s.index("]);",i)+3
s=s[:i]+"NAMES.push(...'Rfn. Alloway,Rfn. Begg,Rfn. Corrigan,Rfn. Dalziel,Rfn. Elder,Rfn. Forsyth,Rfn. Garvey,Rfn. Haddon,Rfn. Irvine,Rfn. Jessop,Rfn. Kinnaird,Rfn. Laing,Rfn. Mackie,Rfn. Nairn,Rfn. Orchard,Rfn. Parata,Rfn. Rutledge,Rfn. Sherwin,Rfn. Tulloch,Rfn. Upham,Rfn. Vernon,Rfn. Winter,Rfn. Yarrow,Rfn. Zeal'.split(','));"+s[j:]
i=s.index("const SAY={us:{");j=s.index("},de:{",i);k=s.index("\n}};",j);U=s[i:j];Z=s[j:k]
for a,b in [("a whole bunch of \\'em","a whole crowd of \\'em"),('Krauts, a lot of','Fritzes, a lot of'),(' Krauts',' Fritzes'),("'Kraut'","'Fritz'"),('Pour it on!','Give it to him!'),('Stay off the road!','Keep behind the bank!'),("He\\'s got the whole street!","He\\'s got the whole ditch covered!"),('New clip! Hold on!','New charger! Hold on!'),("Changing mags!","Half a tick! Loading!"),("I\\'m dry! Reloading!","I\\'m empty! Loading!"),('Give me a second! Loading!','Two ticks! Loading!'),("Potato masher! Move!","Stick bomb! Move!"),('Grenade! Move!','Bomb! Look out!'),('Grenade! Get back!','Bomb! Get back!'),('Grenade! Get down!','Bomb! Get down!'),('Get a medic up here!','Stretcher-bearer!'),('Hey, ${w}! Medic!','${w}! Stretcher-bearer!'),('We got a man down!','We\\\'ve a man down!'),('Medic! Man down over here!','Stretcher-bearer! Man down over here!'),('Aw, hell,','Oh, hell,'),('Medic! Medic!','Stretcher-bearer! Stretcher-bearer!'),('Medic! Over here!','Stretcher-bearer! Over here!'),('${p}! Medic!','${p}! Stretcher-bearer!'),('Mama... Mama...','Mum... Mum...'),('Okay, moving!','Right, moving!'),('Second squad, on me! Move!','Section, on me! Move!'),('Okay, dig in!','Right, hold on here!'),('Okay, coming to you!','Right, coming to you!'),('I got you covered! Go!','I\\\'ve got you covered! Go!'),('Eighty-eights! Get down!','Whizz-bangs! Get down!'),('Shells! Hit the dirt!','Shells! Get down!'),("Somebody hit that guy!","Somebody get that beggar!"),("You\\'re okay. Let me see it.","You\\'re all right. Let me see it."),("'buddy'","'mate'"),("okay?'","all right?'"),('Hey, hey, eyes open.','Come on, eyes open.'),('Okay, your turn! Go!','Right, your turn! Go!'),('Go! We got you!',"Go! We\\'ve got you!"),("I got ${n>1","I\\'ve got ${n>1"),('Damn it!','Bloody hell!'),('Got one! Got one!','Got one! Got the beggar!'),("Hit \\'em!","Get \\'em!"),('Get on it!','Get onto it!')]:
    n=0
    for f in(lambda q:q.replace(chr(92)*3+"'",chr(92)+"'"),lambda q:q.replace(chr(92),'')):
        if f(a) in U:U=U.replace(f(a),f(b));n+=1
    if not n:print('line not found:',a)
for a,b in [('Amerikaner','Engländer'),("'Ami'","'Tommy'"),('Americans','Englishmen'),('one American','one Englishman'),('Granatwerfer! Volle Deckung!','Minen! Volle Deckung!'),('Magazin leer!','Leer geschossen!'),('Magazine empty!',"I\\'m empty!"),('Dauerfeuer! Los!','Schnellfeuer! Los!'),('Continuous fire!','Rapid fire!')]:
    n=0
    for f in(lambda q:q.replace(chr(92)*3+"'",chr(92)+"'"),lambda q:q.replace(chr(92),'')):
        if f(a) in Z:Z=Z.replace(f(a),f(b));n+=1
    if not n:print('line not found:',a)
s=s[:i]+U+Z+s[k:]

# the bolt itself: lifted, drawn, pushed home and turned down; the empty case comes out as it is drawn
r("w.bolt.visible=false;","w.bolt.visible=false;if(k=='garand'&&!WPN_.garand){g.remove(w.body,w.bolt);w.body=vmesh(pgeo('garandv'),vRig,g);w.bolt=vmesh(pgeo('garandb'),vRig,g)}")
r("w.R.position.set(w.rh[0]+.030*u","{const z=P.w=='garand'&&P.rel>0,hi=z?ss(.05,.12,P.rel)-ss(.90,.97,P.rel):on?ss(.04,.14,q)-ss(.78,.90,q):0,dr=z?ss(.10,.18,P.rel)-ss(.84,.92,P.rel):b,a=1.15*hi,py=.022;if(P.w=='garand'){w.bolt.rotation.z=a;w.bolt.position.set(py*sin(a),py-py*cos(a),.082*dr)}}w.R.position.set(w.rh[0]+.030*u")
r("casing.next().spawn(e,cam.quaternion.clone(),r.multiplyScalar(RR(1.6,2.6)).add(V(P.v.x,RR(1.5,2.4),P.v.z)),V(rnd(20),rnd(20),rnd(20)));","if(P.w=='garand')later(.46,()=>{if(P.w!='garand'||G.mode!='play')return;w.g.updateMatrixWorld(true);casing.next().spawn(V(.02,.03,-.02).applyMatrix4(w.g.matrixWorld),cam.quaternion.clone(),V(cos(P.yaw),0,-sin(P.yaw)).multiplyScalar(RR(.9,1.5)).add(V(P.v.x,RR(1.1,1.7),P.v.z)),V(rnd(14),rnd(14),rnd(14)))});")
r("if(P.mag[P.w]==0&&P.w=='garand'){snd('ping'","if(false){snd('ping'")

# hours pass between the stages: the section comes up and forms on you before the next one
r("$('use').hidden=true;setPhase(G.ph+1)}","$('use').hidden=true;document.body.classList.add('blk');setPhase(G.ph+1);later(.15,regroup);later(1.1,()=>document.body.classList.remove('blk'))}\nfunction regroup(){const me=regAt(P.p.x,P.p.z),q=covers.filter(c=>!c.up&&hypot(c.x-P.p.x,c.z-P.p.z)<20&&hypot(c.x-P.p.x,c.z-P.p.z)>1.6&&regOf(c)==me).sort(()=>Math.random()-.5);let k=0;for(const s of soldiers){if(!fitUS(s))continue;if(regAt(s.x,s.z)==me&&hypot(s.x-P.p.x,s.z-P.p.z)<26&&!s.vt&&s.y>-1)continue;let c=q.pop(),x,z;if(c&&!soldiers.some(o=>o!==s&&!o.dead&&hypot(o.x-c.x,o.z-c.z)<1.1)){x=c.x;z=c.z}else{c=null;[x,z]=snap(P.p.x+sin(k*2.4)*RR(3,7),P.p.z+cos(k*2.4)*RR(3,7));if(regAt(x,z)!=me){x=P.p.x+rnd(1.2);z=P.p.z+rnd(1.2)}}k++;s.vt=null;s.x=x;s.z=z;s.y=floorAt(x,z,H(x,z)+.6);s.path.length=0;s.st='hide';s.t=RR(.5,2);s.sup=0;s.cv=c?{...c,fx:c.x,fz:c.z}:null;s.low=c?c.low:true;s.fs=null}for(const L of LAD)if(L.who&&!L.who.vt)L.who=null}")
s+="""
/* ---------- as his father told it ----------
   The wall, the ladder and the little bridge are always there. The rest is never the same twice: how many there were, where they stood, what time it was, how thick the fog. */
if(process.env.CR_MEM){let a=+process.env.CR_MEM*7919>>>0;const r=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},q=(x,y)=>x+(y-x)*r();
 const at=(x,z,d)=>{const y=H(x,z);for(let i=0;i<40;i++){const X=x+q(-d,d),Z=z+q(-d,d);if(inside(X,Z,3)&&free(X,Z)&&abs(H(X,Z)-y)<.9)return[X,Z]}return[x,z]},hr=q(-3.6,.2);
 [['The wall','He was never sure how many of them there were.'],['Another wall','Or the same one twice.'],['The little bridge','He could have drawn it for you.'],['A street','He never learned the name of it.']].forEach((t,i)=>{PH[i].t=t[0];PH[i].d=t[1];PH[i].hr+=hr;
  const e=[];for(const o of PH[i].e){const[x,z,g]=o;if(g=='mg'){const p=at(x,z,2.5);e.push([p[0],p[1],g,...o.slice(3)]);continue}if(r()<.22)continue;const n=r()<.24?2:1;for(let k=0;k<n;k++){const p=at(x,z,9);e.push([p[0],p[1],g,...o.slice(3)])}}PH[i].e=e});
 G.nt=[q(.0095,.0185),1,.54,.21,0,1];G.MEM=1}
"""
open(D+'quesnoy.mjs','w').write(s);print('quesnoy',len(s))
