"""What stood about a Norman yard, lane and field in June 1944, and what the fighting had left there. Real sizes in metres, standing on y=0. After period photographs of Carentan, Sainte-Mere-Eglise and the bocage."""
from furn import *
from furn44 import soft,outw,lathey
from soldier_n import dec1
import furn
Y={}
GAL='#8d9396';RUST='#5b3a28';FG='#4d5342';SAND='#9b8a5c';OD='#4a4c34';STN='#b3a88f';MUD='#4b3c2b';STRAW='#b39a5c'
def fin_(n,l,aod=.35,wear=.12,cap=6500,mud=.35,hang=False):
    o=join([weld(a) for a in l if a is not None]);T=o.tri()
    if len(T)>cap:
        q=dec1(o,vnorm(o.X,T),cap/len(T));o=M(q['X'],q['T'].tolist(),q['C'],q['m']);T=q['T']
    N=vnorm(o.X,T);k=ao(o.X+0,N,bvh(o.X,T.tolist()),30,aod);C=o.C*(1+wear*noise(o.X,9,2)+wear*.7*noise(o.X,55,4))[:,None]*(.38+.62*k)[:,None]
    if not hang:   # splashed earth along the bottom
        m=np.clip(1-o.X[:,1]/mud+.5*noise(o.X,6,7),0,1)[:,None]*.55;C=C*(1-m)+lin(MUD)*m*(.5+.5*k)[:,None]
    Y[n]=dict(X=o.X,N=N,C=np.clip(C,0,1),m=o.m,T=T);e=o.X.max(0)-o.X.min(0);print(n,len(T),e.round(2),flush=True)
bar=lambda a,c,r=.02,n=8,col=OAK2,m=WD:tube([a,[(p+q)/2 for p,q in zip(a,c)],c],r,n,3,col,m)
def plank(a,c,w,t,col=OAK2,up=(0,1,0)):
    """a board from a to c"""
    a=np.array(a,float);c=np.array(c,float);d=c-a;L=np.linalg.norm(d);z=d/L;x=np.cross(up,z);x/=np.linalg.norm(x);y=np.cross(z,x);return rbox(w,t,L,min(t,w)*.18,col,WD,1).tr(np.stack([x,y,z],1),(a+c)/2)
def wheel_(r,w=.075,spokes=12,c=OAK2,hub=.11):
    l=[lathe([(r-.085,-w/2),(r-.012,-w/2),(r-.012,w/2),(r-.085,w/2),(r-.085,-w/2)],44,c,WD,'x'),lathe([(r-.012,-w/2-.003),(r,-w/2-.003),(r,w/2+.003),(r-.012,w/2+.003)],44,IRON,BM,'x'),lathe([(1e-6,-.17),(hub*.62,-.17),(hub,-.06),(hub,.06),(hub*.62,.17),(1e-6,.17)],20,c,WD,'x'),lathe([(hub*.66,-.15),(hub*.72,-.15),(hub*.72,-.11),(hub*.80,-.11)],20,IRON,BM,'x')]
    for i in range(spokes):a=i/spokes*6.2832;l.append(tube([(0,math.cos(a)*hub*.8,math.sin(a)*hub*.8),(0,math.cos(a)*(r*.5),math.sin(a)*(r*.5)),(0,math.cos(a)*(r-.07),math.sin(a)*(r-.07))],[.030,.023,.021],8,5,c,WD))
    return l
mv=lambda l,R=None,t=(0,0,0):[o.tr(R,t) for o in l]
def cart():  # tombereau: two tall wheels, a tipping box, shafts down on the ground
    c='#6f5a42';g='#55646a';tilt=Rx(.16);l=[];r=.72
    for s in(1,-1):l+=mv(wheel_(r),None,(s*.83,r,0))
    l.append(cyl(.035,-.92,.92,.004,14,IRON,BM,'x').tr(None,(0,r,0)));B=[]
    for s in(1,-1):
        B+=[plank((s*.60,.30+k*.155,-1.05),(s*.60,.30+k*.155,1.00),.030,.150,g if k<3 else c,(1,0,0)) for k in range(3)];B+=[bar((s*.63,.10,z),(s*.66,.76,z),.028,8,c) for z in(-.85,0,.80)]
        B.append(tube([(s*.44,.10,-1.0),(s*.46,.12,.6),(s*.42,.10,1.5),(s*.36,.05,2.75)],[.055,.055,.045,.032],10,12,c,WD))
    B+=[wd(.155,.035,2.05,-.52+k*.17,.19,0,c if k%2 else OAK) for k in range(7)]+[plank((-.58,.30+k*.155,-1.06),(.58,.30+k*.155,-1.06),.030,.150,g,(0,0,1)) for k in range(3)]+[plank((-.58,.34+k*.17,1.02),(.58,.34+k*.17,1.02),.030,.160,c,(0,0,1)) for k in range(2)]
    l+=mv(B,tilt,(0,r-.04,-.02));l.append(bar((.30,.0,-.9),(.30,.62,-.9),.03,8,c));fin_('cart',l,.45)
def handcart():  # a family's goods on a two-wheeled barrow: mattress, bundles, a chair, a bucket
    l=[];r=.33
    for s in(1,-1):l+=mv(wheel_(r,.05,10,'#5d4a36',.07),None,(s*.46,r,-.1))
    l.append(cyl(.02,-.5,.5,.003,10,IRON,BM,'x').tr(None,(0,r,-.1)));l+=[wd(.14,.025,1.35,-.35+k*.14,.47,-.05,OAK) for k in range(6)]+[wd(.045,.07,2.1,s*.38,.42,.22,OAK2) for s in(1,-1)]+[wd(.84,.05,.05,0,.42,z,OAK2) for z in(-.68,.55)]
    l+=[soft(.82,.20,1.30,0,.60,-.05,'#b9b1a0',.06,.02,4),soft(.80,.17,1.20,.02,.77,-.08,'#8c8f9a',.06,.025,4,.2,5),soft(.50,.36,.46,-.14,1.00,-.35,'#7f3e36',.1,.05,5,.2,8),soft(.44,.32,.40,.20,.98,.18,'#4f5a4c',.1,.05,5,.2,11),soft(.38,.26,.36,-.18,.97,.28,'#c6bda8',.1,.04,6,.2,13)]
    l+=[tube([(-.44,.45,z),(-.43,.95,z),(0,1.14+.05*k,z+.04),(.43,.92,z),(.44,.45,z)],.008,6,22,'#8a7350',WB) for k,z in enumerate((-.42,.1))];l+=[lathey([(1e-6,0),(.10,0),(.145,.24),(.150,.245),(.137,.24),(.094,.01),(1e-6,.01)],GAL,PW,20,(.52,.22,.35)),wd(.05,.42,.05,0,.21,.95,OAK2)];fin_('handcart',l,.3)
def bike():
    l=[];r=.34
    def w_(z):
        q=[lathe([(r-.020,-.016),(r,-.019),(r+.016,0),(r,.019),(r-.020,.016),(r-.020,-.016)],40,'#1d1c1a',LE,'x'),lathe([(r-.026,-.014),(r-.020,-.016),(r-.020,.016),(r-.026,.014),(r-.026,-.014)],36,'#8d8f8c',BM,'x'),cyl(.018,-.045,.045,.002,10,'#77797a',BM,'x')]
        for i in range(24):a=i/24*6.2832;q.append(tube([((-1)**i*.022,0,0),(0,math.cos(a)*(r-.02)*.5,math.sin(a)*(r-.02)*.5),(0,math.cos(a)*(r-.02),math.sin(a)*(r-.02))],.0013,4,2,'#9a9c9c',BM))
        return mv(q,None,(0,r+.016,z))
    K='#20242a';l+=w_(-.52)+w_(.56);B=(0,.29,-.06);S=(0,.80,-.20);H1=(0,.84,.34);H0=(0,.68,.39);R1=(0,.356,-.52)
    l+=[bar(B,S,.0145,8,K,PM),bar((0,.77,-.19),H1,.0135,8,K,PM),bar(B,H0,.0155,8,K,PM),bar(H0,H1,.018,8,K,PM),bar(S,(0,.96,-.245),.012,8,'#8b8d8c',BM)]+[bar((s*.04,.29,-.1),(s*.045,.356,-.52),.009,6,K,PM) for s in(1,-1)]+[bar((s*.025,.78,-.2),(s*.045,.356,-.52),.008,6,K,PM) for s in(1,-1)]+[tube([(s*.045,.66,.395),(s*.05,.5,.46),(s*.05,.356,.56)],.010,7,6,K,PM) for s in(1,-1)]
    l+=[tube([(-.27,.99,.20),(-.24,1.0,.33),(-.06,1.0,.38),(.06,1.0,.38),(.24,1.0,.33),(.27,.99,.20)],.011,8,18,'#8b8d8c',BM),bar(H1,(0,1.0,.325),.012,8,'#8b8d8c',BM),soft(.17,.06,.26,0,.985,-.25,'#3a2519',.03,.004)]+[cyl(.016,-.05,.05,.003,8,'#2a2320',LE,'z').tr(None,(s*.27,.985,.16)) for s in(1,-1)]
    l+=[lathe([(.082,-.003),(.092,-.003),(.092,.003),(.082,.003),(.082,-.003)],26,'#77797a',BM,'x').tr(None,(.045,.29,-.06)),bar((.06,.29,-.06),(.075,.14,.02),.008,6,'#77797a',BM),bar((-.06,.29,-.06),(-.075,.44,-.14),.008,6,'#77797a',BM),wd(.09,.02,.06,.115,.14,.02,'#222222'),wd(.09,.02,.06,-.115,.44,-.14,'#222222'),wd(.13,.012,.34,0,.72,-.52,'#55585a')]
    fin_('bike',[o.tr(Rz(-.11)) for o in l],.12,.06,9000,.2)
def heap(n,w,h,d,c,seed,rough=.07,straw=0,cap=4200):
    a=26;b_=44;P_=np.zeros((a,b_,3))
    for i in range(a):
        q=i/(a-1)
        for j in range(b_):t=j/b_*6.2832;r=math.cos(q*math.pi/2)**.62;P_[i,j]=[math.cos(t)*r*w/2,(math.sin(q*math.pi/2)**.9)*h-.04,math.sin(t)*r*d/2]
    X,F=grid(P_,cv=True);X=X+np.stack([noise(X,2.2,seed+k) for k in range(3)],1)*rough*1.7*np.array([1,.8,1])+np.stack([noise(X,9,seed+5+k) for k in range(3)],1)*rough*.55;o=outw(M(X,F,c,HA if straw else LE));o.C=o.C*(1+.35*noise(X,5,seed+9)+.25*noise(X,16,seed+12))[:,None];l=[o];g=np.random.default_rng(seed)
    for i in range(straw):
        t=g.random()*6.28;q=g.random()**.7;r=math.cos(q*1.45)**.62;p=np.array([math.cos(t)*r*w/2,math.sin(q*1.45)**.9*h,math.sin(t)*r*d/2]);v=g.normal(size=3)*np.array([1,.5,1]);v/=np.linalg.norm(v);L=.10+.16*g.random();l.append(tube([p-v*L*.5,p+np.array([0,.015,0]),p+v*L*.5],.0045,3,3,STRAW if g.random()<.7 else '#7a6537',HA))
    fin_(n,l,.3,.14,cap,.15)
def hay():  # a stack, combed down and thatched to a point round its pole
    pr=[(1e-6,0),(1.35,0),(1.52,.35),(1.62,1.0),(1.55,1.65),(1.28,2.20),(.88,2.72),(.42,3.15),(.06,3.45),(1e-6,3.46)];o=lathe([(r,h) for r,h in pr],46,'#ab9152',HA,'y');o=tess(o,.30);a=np.arctan2(o.X[:,2],o.X[:,0]);k=noise(o.X*np.array([6,1,6]),2.2,3);R=np.linalg.norm(o.X[:,[0,2]],axis=1,keepdims=True);o.X[:,[0,2]]*=1+(.05*k+.03*noise(o.X,1.1,5))[:,None];o.C=o.C*(1+.26*noise(o.X*np.array([9,.9,9]),3,7)+.15*k-.10*(o.X[:,1]>2))[:,None]
    l=[outw(o),bar((0,3.2,0),(.03,3.95,.02),.035,8,OAK2)];g=np.random.default_rng(4)
    for i in range(260):t=g.random()*6.28;h=g.random()*2.9;r=np.interp(h,[p[1] for p in pr],[p[0] for p in pr]);p=np.array([math.cos(t)*r,h,math.sin(t)*r]);e=np.array([math.cos(t)*.09,-.14-.1*g.random(),math.sin(t)*.09]);l.append(tube([p*.99,p+e*.5,p+e],.006,3,3,STRAW,HA))
    fin_('hay',l,.5,.1,6000,.3)
def pile():  # cordwood between stakes
    l=[];g=np.random.default_rng(9);y=.07
    for k in range(8):
        x=-1.0+.06*(k%2)
        while x<1.0:
            r=.045+.035*g.random();c=['#6a5640','#5c4a38','#766048','#4f4234'][g.integers(4)];q=cyl(r,-.5+.03*g.random(),.5-.03*g.random(),.004,9,c,WD,'z');q.C[np.abs(q.X[:,2])>.44]=lin('#a98a5f');l.append(q.tr(Ry(g.normal()*.03),(x+r,y+g.normal()*.012,0)));x+=2*r+.006
        y+=.118
    l+=[bar((s*1.08,0,z),(s*1.14,1.15,z),.035,8,OAK2) for s in(1,-1) for z in(-.3,.3)];fin_('pile',l,.25,.12,7000)
def well():  # round kerb of stone, two posts, little slate roof, windlass and bucket
    l=[]
    for k in range(4):
        for i in range(11):a=(i+.5*(k%2))/11*6.2832;q=stone_(.40,.20,.24,i+k*11);l.append(q.tr(Ry(-a+math.pi/2)).tr(None,(math.cos(a)*.66,.10+k*.205,math.sin(a)*.66)))
    l.append(lathey([(.53,.80),(.80,.80),(.82,.84),(.80,.90),(.53,.90),(.53,.80)],STN,PW,30));l.append(lathey([(1e-6,.30),(.54,.30)],'#0b0d0c',PW,24));l+=[wd(.11,1.35,.11,s*.70,1.50,0,OAK2,.01) for s in(1,-1)]+[cyl(.07,-.62,.62,.006,14,OAK,WD,'x').tr(None,(0,1.55,0)),tube([(.70,1.55,0),(.86,1.55,0),(.88,1.36,.05),(1.0,1.36,.05)],.013,8,10,IRON,BM)]
    for s in(1,-1):
        for k in range(5):l.append(rbox(1.80,.022,.20,.004,['#5a6068','#50565e','#646a70'][k%3],PW,1).tr(Rx(s*.72)).tr(None,(0,2.52-.118*k,s*(.07+.135*k))))
    l+=[wd(1.5,.08,.06,0,2.50,0,OAK2)]+[plank((s*.70,2.14,-.42*q),(s*.70,2.52,0),.06,.07,OAK2) for s in(1,-1) for q in(1,-1)];l+=[tube([(.05,1.48,.07),(.05,1.2,.08),(.05,1.10,.07)],.009,6,6,'#8a7350',WB),lathey([(1e-6,0),(.11,0),(.15,.25),(.155,.255),(.14,.25),(.10,.012),(1e-6,.012)],GAL,PW,20,(.05,.86,.07))];fin_('well',l,.5,.1,9000)
def stone_(w,h,d,k):o=weld(rbox(w,h,d,.025,STN,PW,2));X=o.X;N=vnorm(X,o.tri());o.X=X+N*(.011*noise(X+k*3.1,7,3))[:,None];o.C=o.C*(1+.10*noise(X+k*1.7,4,9)+.05*((k*37%7)/3-1))[:,None];return o
def trough():
    l=[stone_(1.7,.50,.10,1).tr(None,(0,.27,.27)),stone_(1.7,.50,.10,2).tr(None,(0,.27,-.27)),stone_(.10,.50,.62,3).tr(None,(.84,.27,0)),stone_(.10,.50,.62,4).tr(None,(-.84,.27,0)),stone_(1.64,.10,.5,5).tr(None,(0,.07,0)),rbox(1.58,.01,.46,.002,'#1f2a25',EY,1).tr(None,(0,.42,0))];fin_('trough',l,.3)
def henhouse():
    c='#6d6a58';l=[wd(1.5,.03,.155,0,.52+.155*k,.50,c if k%2 else '#77735f',R=Rx(math.pi/2)) for k in range(5)]+[wd(1.5,.03,.155,0,.52+.155*k,-.50,c if k%2 else '#77735f',R=Rx(math.pi/2)) for k in range(6)]+[wd(1.0,.03,.155,s*.74,.52+.155*k,0,c if k%2 else '#77735f',R=Ry(math.pi/2)@Rx(math.pi/2)) for s in(1,-1) for k in range(5)]
    l+=[wd(.07,1.15,.07,sx*.72,.57,sz*.47,OAK2) for sx in(1,-1) for sz in(1,-1)]+[wd(1.5,.04,1.0,0,.43,0,OAK2)];l+=[rbox(1.72,.015,1.25,.003,'#7d6a58',PW,1).tr(Rx(-.20),(0,1.34,0)),wd(.30,.36,.02,.35,.66,.522,'#3b3326'),plank((.35,.02,1.15),(.35,.44,.54),.22,.025,OAK)]+[wd(.22,.015,.025,.35,.08+.075*k,1.08-.10*k,OAK2) for k in range(5)];fin_('henhouse',l,.35)
def ladder():
    L=4.2;l=[bar((s*.20,0,0),(s*.17,L,0),.027,8,OAK2) for s in(1,-1)]+[bar((-.19,.28+.29*k,0),(.19,.28+.29*k,0),.014,7,OAK) for k in range(13)];fin_('ladder',l,.1)
def barrow():
    l=mv(wheel_(.21,.045,8,'#5d4a36',.05),None,(0,.21,.72))+[tube([(s*.10,.21,.74),(s*.22,.34,.3),(s*.27,.46,-.35),(s*.29,.58,-.95)],[.022,.024,.024,.017],8,12,OAK2,WD) for s in(1,-1)]+[wd(.54,.025,.72,0,.40,.06,OAK,R=Rx(.14))]+[plank((s*.28,.47,.42),(s*.33,.60,-.32),.02,.24,'#55646a',(1,0,0)) for s in(1,-1)]+[plank((-.26,.53,.46),(.26,.53,.46),.02,.30,'#55646a',(0,.3,1))]+[bar((s*.24,.44,-.3),(s*.25,0,-.34),.02,7,OAK2) for s in(1,-1)];fin_('barrow',l,.25)
def hutch():
    c='#74664f';l=[wd(1.6,.03,.55,0,y,0,c) for y in(.42,.92,1.42)]+[wd(.03,1.0,.55,x,.92,0,c) for x in(-.79,0,.79)]+[wd(1.6,1.02,.02,0,.92,-.27,OAK2)]+[wd(.06,1.45,.06,s*.77,.72,z,OAK2) for s in(1,-1) for z in(-.24,.24)]+[rbox(1.78,.02,.75,.003,'#5e6468',PW,1).tr(Rx(-.10),(0,1.48,0))]
    for x in(-.395,.395):
        for y in(.67,1.17):l+=[wd(.74,.035,.03,x,y+q*.21,.275,c) for q in(1,-1)]+[wd(.035,.45,.03,x+q*.355,y,.275,c) for q in(1,-1)]+[bar((x-.33+.055*i,y-.2,.275),(x-.33+.055*i,y+.2,.275),.0022,4,GAL,BM) for i in range(13)]+[bar((x-.34,y-.18+.06*i,.275),(x+.34,y-.18+.06*i,.275),.0022,4,GAL,BM) for i in range(7)]
    l+=[soft(.22,.14,.14,-.45,.52,.02,'#b9ad98',.05,.01),soft(.20,.13,.14,.3,1.02,.05,'#6e5f4e',.05,.01)];fin_('hutch',l,.3,.1,8000)
def washing():  # a line between two poles, with a prop
    l=[bar((s*2.6,0,0),(s*2.64,2.05,0),.035,8,OAK2) for s in(1,-1)]+[tube([(-2.63,2.0,0),(-1.3,1.90,0),(0,1.95,0),(1.3,1.88,0),(2.63,2.0,0)],.004,5,30,'#8a7d66',WB),bar((.0,0,.45),(0,1.96,0),.018,7,OAK)];yl=lambda x:np.interp(x,[-2.63,-1.3,0,1.3,2.63],[2.0,1.90,1.95,1.88,2.0]);g=np.random.default_rng(6)
    for x0,w,h,c in((-2.25,1.05,1.25,'#d9d4c6'),(-1.05,.34,.55,'#b9b3a4'),(-.62,.34,.55,'#c9c3b4'),(.15,.85,.95,'#5b6d86'),(1.12,.95,1.15,'#cfc9ba'),(2.15,.30,.60,'#7b4a42')):
        n,m_=10,20;P_=np.zeros((n,m_,3));ph=g.random()*6
        for i in range(n):
            for j in range(m_):u=j/(m_-1);v=i/(n-1);P_[i,j]=[x0+w*u+.01*math.sin(v*7),yl(x0+w*u)-h*v-.015*math.sin(u*9+ph)*v,(.05+.04*v)*math.sin(u*13+ph+v*1.5)*v**.5+.14*v*math.sin(u*2.2+ph)]
        X,F=grid(P_);o=M(X,F,c,CL);N=vnorm(X,o.tri());o2=M(X-N*.004,[q[::-1] for q in F],c,CL);l+=[o,o2]
    fin_('washing',l,.15,.06,6000,.1)
def calvaire():  # wayside cross on its steps
    l=[stone_(1.7,.24,1.7,1).tr(None,(0,.12,0)),stone_(1.2,.24,1.2,2).tr(None,(0,.36,0)),stone_(.72,.62,.72,3).tr(None,(0,.79,0)),stone_(.88,.10,.88,4).tr(None,(0,1.14,0))];g='#a59e8e'
    l+=[lathey([(.15,1.18),(.15,1.30),(.115,1.36),(.10,2.5),(.085,3.5),(.11,3.54),(.12,3.60),(1e-6,3.60)],g,PW,16),rbox(.15,1.05,.13,.025,g,PW,2).tr(None,(0,4.10,0)),rbox(.72,.14,.12,.025,g,PW,2).tr(None,(0,4.25,0)),soft(.09,.50,.07,0,4.05,.09,'#8d8778',.03,.004),tube([(-.28,4.30,.08),(0,4.22,.10),(.28,4.30,.08)],.022,7,10,'#8d8778',PW),soft(.08,.10,.08,.01,4.33,.11,'#8d8778',.03,.003)];fin_('calvaire',l,.4,.14,6000)
def borne():  # kilometre stone, white with a yellow head
    a=np.linspace(0,math.pi,15);poly=[(-.15,0),(.15,0),(.15,.42)]+[(math.cos(t)*.15,.42+math.sin(t)*.15) for t in a[1:-1]]+[(-.15,.42)];o=tess(extrude(poly,-.09,.09,.018,'#d8d3c4',PW),.06);o.C[o.X[:,1]>.40]=lin('#c9a53c');fin_('borne',[o],.1,.12,1500,.18)
def riders():  # knife-rest: two X frames on a pole, wound with wire
    l=[bar((-1.6,.55,0),(1.6,.55,0),.05,9,'#6b5a42')]
    for x in(-1.35,0,1.35):l+=[bar((x,0,s*.55),(x,1.15,-s*.55),.035,8,'#6b5a42') for s in(1,-1)]
    g=np.random.default_rng(2)
    for k in range(4):P_=[(-1.5+3.0*i/70,.55+math.cos(i*.9+k*1.6)*(.42+.05*g.random()),math.sin(i*.9+k*1.6)*(.46+.05*g.random())) for i in range(71)];l.append(tube(P_,.0035,3,210,'#5f5148',BM))
    fin_('riders',l,.2,.1,7000)
def drums():  # Wehrmacht 200-litre fuel drums, one on its side
    def d(c):
        o=lathey([(1e-6,.015),(.27,.015),(.285,0),(.292,.02),(.285,.04),(.285,.28),(.295,.295),(.285,.31),(.285,.58),(.295,.595),(.285,.61),(.285,.85),(.292,.87),(.285,.89),(.27,.875),(1e-6,.875)],c,PM,30);return [o,cyl(.03,.875,.892,.003,10,IRON,BM,'y').tr(None,(.17,0,0))]
    l=mv(d('#5a5f4c'),None,(-.35,0,.05))+mv(d('#6b6250'),Ry(1.2),(.30,0,-.16))+mv(mv(d('#55594a'),Rz(math.pi/2)),Ry(.5),(.75,.29,.66));fin_('drums',l,.35)
def reel():  # drum of field telephone wire
    l=[lathe([(1e-6,s*.20-.015),(.30,s*.20-.015),(.30,s*.20+.015),(1e-6,s*.20+.015)],28,'#6a5d45',WD,'x') for s in(1,-1)]+[lathe([(.08,-.185),(.21,-.185),(.215,0),(.21,.185),(.08,.185)],28,'#232220',LE,'x')];l=mv(l,None,(0,.30,0))+[tube([(.05,.5,.1),(.1,.3,.4),(.3,.02,.7),(.1,.012,1.1),(.5,.012,1.5)],.004,5,30,'#232220',LE)];fin_('reel',l,.2)
def ration():  # American equipment bundle container, open, and what spilled
    l=[cyl(.19,-.65,.65,.03,22,OD,CL,'z').tr(None,(0,.19,0))]+[lathe([(.194,z-.018),(.199,z-.018),(.199,z+.018),(.194,z+.018)],22,'#857c56',WB).tr(None,(0,.19,0)) for z in(-.45,-.15,.15,.45)];l+=[soft(.34,.20,.24,.42,.10,.30,'#6f6a4a',.04,.01),soft(.30,.16,.22,.50,.08,-.22,'#857c56',.04,.01),wd(.36,.16,.26,-.46,.08,.25,'#8b7a52'),tube([(.1,.03,.8),(.5,.02,1.1),(1.1,.02,.9),(1.5,.03,1.3)],.006,5,20,'#a59c78',WB)];fin_('bundle',l,.25)
def cow():  # on her side, legs out stiff, blown up by two days of sun
    l=[];g=np.random.default_rng(7);n=34;m_=28;c=[(-1.18,.30,.00,.10,.11),(-1.05,.36,.0,.24,.27),(-.8,.42,.0,.34,.36),(-.45,.47,.03,.43,.43),(-.1,.49,.05,.46,.46),(.25,.46,.04,.43,.42),(.55,.42,.0,.34,.38),(.80,.38,-.04,.24,.30),(1.02,.30,-.14,.15,.21),(1.2,.24,-.24,.12,.16)];c=np.array(c);C_=spline(c,n);P_=np.zeros((n,m_,3))
    for i,(x,y,z,h,w) in enumerate(C_):
        for j in range(m_):t=j/m_*6.2832;P_[i,j]=[x,max(.01,y+math.sin(t)*h),z+math.cos(t)*w]
    X,F=grid(P_,cv=True);X+=np.stack([noise(X,3,k) for k in range(3)],1)*.014;F+=[tuple(range(m_)),tuple((n-1)*m_+i for i in range(m_))[::-1]];o=outw(M(X,F,'#d6cfbf',SK));l.append(o)
    hd=[(1.16,.24,-.24,.12,.15),(1.32,.20,-.32,.125,.15),(1.46,.16,-.40,.10,.115),(1.60,.12,-.48,.078,.085),(1.72,.10,-.55,.075,.085),(1.77,.10,-.58,.04,.05)];C_=spline(np.array(hd),16);P_=np.zeros((16,18,3))
    for i,(x,y,z,h,w) in enumerate(C_):
        for j in range(18):t=j/18*6.2832;P_[i,j]=[x+math.cos(t)*w*.45,max(.005,y+math.sin(t)*h),z+math.cos(t)*w*.88]
    X,F=grid(P_,cv=True);l.append(outw(M(X,F+[tuple(range(18)),tuple(15*18+i for i in range(18))[::-1]],'#8a5a3a',SK)));l+=[tube([(1.24,.30,-.20),(1.27,.40,-.12),(1.36,.46,-.10)],[.022,.017,.005],7,8,'#b8ab8c',BM),tube([(1.22,.10,-.38),(1.24,.06,-.50),(1.33,.05,-.57)],[.022,.017,.005],7,8,'#b8ab8c',BM),soft(.05,.15,.17,1.15,.34,-.12,'#6e4630',.02,.006)]
    for(x,y,z,L,a)in((.62,.62,.30,.86,.10),(.50,.24,.32,.84,-.06),(-.78,.66,.30,.92,.14),(-.92,.22,.30,.88,-.08)):
        q=[(x,y,z),(x+.02,y+a*.5,z+L*.35),(x-.02,y+a*.9,z+L*.55),(x+.0,y+a*1.2,z+L*.86),(x+.05,y+a*1.3,z+L)];l+=[tube(q,[.13,.075,.052,.040,.048],12,18,'#d2cab9',SK),cyl(.05,0,.08,.01,10,'#2c2621',BM,'z').tr(None,(q[-1][0],q[-1][1],q[-1][2]-.02))]
    l+=[soft(.30,.17,.24,-.72,.34,.44,'#c9a08c',.08,.012),tube([(-1.17,.34,.0),(-1.32,.18,.06),(-1.42,.04,.20),(-1.52,.025,.42)],[.028,.018,.014,.03],7,14,'#8a7f70',HA)]
    o=join([weld(a) for a in l]);b_=noise(o.X+3.3,1.25,21)+.45*noise(o.X,2.9,22);k=np.clip((b_-.10)*9,0,1)*(o.m==SK);o.C=o.C*(1-k[:,None])+lin('#6b3f26')*k[:,None];o.C[(o.m==SK)&(o.X[:,1]<.07)]*=.45;fin_('cow',[o],.3,.08,7000,.14)
def truck():  # an Opel Blitz that burned: bare steel, no glass, rims on the ground
    c='#6a4a36';c2='#4c3a30';l=[];g=np.random.default_rng(3);P=lambda *a,**k:b(*a,**k)
    bx=lambda w,h,d,x,y,z,col=c,r=.02,R=None:b(w,h,d,x,y,z,col,r,PM,R,2)
    l+=[bx(.10,.16,5.6,s*.42,.62,-.1,c2) for s in(1,-1)]+[bx(.9,.10,.10,0,.62,z,c2) for z in(-2.5,-1.4,0,1.2,2.5)]
    for x,z,r in((.80,1.85,.36),(-.80,1.85,.36),(.80,-1.55,.37),(-.80,-1.55,.37)):
        l+=[lathe([(.0,-.02),(.14,-.05),(.16,.05),(.24,.06),(.25,-.10),(r-.07,-.11),(r-.04,-.13),(r-.07,-.09),(r-.08,.09),(r-.04,.13),(r-.08,.11),(.26,.10)],28,'#55402f',BM,'x').tr(None,(x,r-.05,z))]
        l+=[lathe([(r-.07,-.10),(r-.01,-.09),(r,0),(r-.01,.09),(r-.07,.10)],20,'#191817',LE,'x').tr(None,(x,.02+r*.35,z)) if z>0 else None]
    l+=[cyl(.05,-.85,.85,.01,12,c2,BM,'x').tr(None,(0,.33,z)) for z in(1.85,-1.55)]
    # bonnet, radiator, wings
    l+=[bx(.05,.52,1.15,s*.42,1.05,2.05,c) for s in(1,-1)]+[bx(.88,.04,1.15,0,1.33,2.02,c,.015,Rx(.05)),bx(.86,.62,.06,0,1.02,2.64,c2)]+[bx(.018,.50,.03,-.32+.08*k,1.02,2.69,c) for k in range(9)]+[bx(1.75,.09,.05,0,.56,2.82,c2)]
    for s in(1,-1):
        t=np.linspace(-.25,math.pi*.93,13);P_=np.array([[[s*(.52+w),.40+math.sin(a)*.52,1.85+math.cos(a)*.62] for w in(0,.14,.28,.36)] for a in t]);P_[:,3,1]-=.06;X,F=grid(P_,flip=s>0);o=M(X,F,c,PM);N=vnorm(X,o.tri());l+=[o,M(X-N*.006,[q[::-1] for q in F],c2,PM)];l.append(cyl(.10,0,.14,.02,16,c2,BM,'z').tr(None,(s*.68,1.02,2.55)))
    # cab: pillars, buckled roof, open doorways
    l+=[bx(.05,.95,.05,s*.78,1.80,z,c,.01,Rx(a)) for s in(1,-1) for z,a in((1.38,-.16),(.48,0))]+[bx(1.66,.05,1.05,0,2.28,.88,c,.02,Rz(.03)),bx(1.62,.62,.04,0,1.10,1.46,c),bx(1.62,1.0,.04,0,1.28,.42,c),bx(1.5,.05,.04,0,2.20,1.30,c)]+[bx(.04,.62,.92,-.80,1.05,.95,c),bx(.04,.60,.90,1.12,1.02,1.18,c2,.01,Ry(.9))]+[bx(1.3,.10,.45,0,1.02,.72,c2)]+[tube([(-.42,1.35,1.30),(-.40,1.62,1.02)],.018,8,4,c2,BM),lathe([(.19,-.012),(.205,0),(.19,.012),(.175,0),(.19,-.012)],24,c2,BM).tr(Rx(.75)).tr(None,(-.40,1.63,1.01))]
    # springs where the seat was
    for i in range(5):l.append(tube([(-.5+.25*i+math.cos(k*.9)*.05,1.07+k*.006,.72+math.sin(k*.9)*.05) for k in range(24)],.004,3,40,c2,BM))
    # bed: sills, a few charred planks, hoops
    l+=[bx(2.0,.08,.08,0,.84,z,c2) for z in(-2.75,-1.9,-1.0,-.1)]+[bx(.07,.10,3.0,s*.98,.88,-1.4,c2) for s in(1,-1)];l+=[wd(.17,.03,1.0+1.6*g.random(),-.85+.19*k,.90,-2.0+.4*g.random(),'#1d1916') for k in range(10) if k not in(3,7)];l+=[wd(.03,.16,2.2,s*1.0,1.02,-1.7,'#1f1a17') for s in(1,)]
    l+=[tube([(-1.0,.92,z),(-1.0+d_,1.7,z+.04),(-.6+d_,2.18,z+.06),(.6+d_,2.18,z+.05),(1.0+d_,1.7,z+.03),(1.0,.92,z)],.018,7,26,c,BM) for z,d_ in((-.35,.02),(-1.4,.10),(-2.5,-.06))]
    l=[q for q in l if q is not None];o=join([weld(tess(q,.55)) for q in l]);X=o.X;o.X=X+np.stack([noise(X,1.3,k+40) for k in range(3)],1)*.022;s_=np.clip(noise(X,1.1,60)*.9+.45,0,1)[:,None];o.C=o.C*(1-.55*s_)+lin('#8b7f74')*s_*.25+lin('#1a1716')*s_*.35;fin_('truck',[o],.6,.22,12000,.3)
def sign(): # a post with three finger boards, blank: the lettering is laid on in the game
    l=[wd(.09,2.5,.09,0,1.25,0,'#4d4438',.008)];fin_('post44',l,.1,.1,400)
def stretcher():
    l=[bar((s*.27,.16,-1.15),(s*.27,.16,1.15),.019,8,OAK) for s in(1,-1)];n,m_=14,8;P_=np.array([[[-.27+.54*j/(m_-1),.165-.035*math.sin(j/(m_-1)*math.pi),-.92+1.84*i/(n-1)] for j in range(m_)] for i in range(n)]);X,F=grid(P_);o=M(X,F,'#77714f',CL);l+=[o,M(X-np.array([0,.005,0]),[q[::-1] for q in F],'#5f5a40',CL)]+[tube([(s*.27,.15,z),(s*.26,.0,z),(-s*.0,.0,z)],.01,6,8,IRON,BM) for s in(1,-1) for z in(-.75,.75)];l.append(soft(.44,.10,.34,0,.22,.68,'#4c4b36',.05,.02));fin_('stretcher',l,.15)
def hen():
    l=[];C_=spline(np.array([(-.17,.25,.012,.012),(-.13,.25,.05,.045),(-.05,.21,.085,.075),(.04,.20,.085,.075),(.10,.24,.055,.050),(.125,.30,.034,.030),(.135,.345,.030,.026),(.16,.355,.012,.012)]),18);P_=np.zeros((18,12,3))
    for i,(z,y,h,w) in enumerate(C_):
        for j in range(12):t=j/12*6.2832;P_[i,j]=[math.cos(t)*w,y+math.sin(t)*h,z]
    X,F=grid(P_,cv=True);l.append(outw(M(X,F+[tuple(range(12)),tuple(17*12+i for i in range(12))[::-1]],'#8a5a34',HA)));l+=[soft(.012,.035,.05,0,.385,.145,'#a02c22',.01,.003),soft(.02,.03,.02,0,.325,.165,'#a02c22',.01,.002),lathe([(.009,0),(.006,.018),(1e-6,.03)],8,'#c09a4c',BM).tr(None,(0,.348,.158))]
    for k in range(5):l.append(soft(.012,.13,.07,(k-2)*.012,.315,-.17-.006*abs(k-2),'#4e3526',.02,.004).tr(None,(0,0,0)))
    for s in(1,-1):l+=[soft(.022,.11,.17,s*.072,.215,-.02,'#6e452a',.03,.005),bar((s*.03,.13,.01),(s*.032,.01,.02),.006,5,'#b08a3c',BM)]+[bar((s*.032,.008,.02),(s*.032+a,.004,.065),.004,4,'#b08a3c',BM) for a in(-.02,0,.02)]
    fin_('hen',l,.06,.18,2200,.02)
def paling():  # two metres of chestnut paling, no two stakes alike
    g=np.random.default_rng(14);l=[bar((-1.0,y,-.015),(1.0,y+.01,-.015),.022,6,OAK2) for y in(.28,.82)]+[bar((-.98,0,-.03),(-.97,1.05,-.03),.042,8,'#5d4c3a')]
    for i in range(15):x=-.90+i*.128+g.normal()*.008;h=.98+.10*g.random();l.append(plank((x,0.03,.015),(x+g.normal()*.02,h,.015+g.normal()*.01),.055+.02*g.random(),.016,['#6f5f4b','#7a6a54','#64563f'][g.integers(3)],(0,0,1)))
    fin_('paling',l,.12,.16,900)
def bed():  # a dug bed of cabbages and leeks
    g=np.random.default_rng(15);X=np.zeros((12,26,3))
    for i in range(12):
        for j in range(26):u=i/11*2-1;v=j/25*2-1;X[i,j]=[v*1.5,.13*(1-u**4)*(1-v**8)-.03,u*.60]
    V,F=grid(X,flip=True);V+=np.stack([noise(V,7,k) for k in range(3)],1)*.03;o=M(V,F,'#4a3829',LE);N=vnorm(V,o.tri());l=[o if N[:,1].mean()>0 else M(V,[q[::-1] for q in F],'#4a3829',LE)]
    for i in range(10):
        x=-1.3+.29*i+g.normal()*.02
        if g.random()<.12:continue
        for k in range(7):   # leaves cupped round a heart
            a=k/7*6.28+g.random();r=.11+.03*g.random();P_=np.array([[[x+math.cos(a)*(t*r)+math.cos(a+1.57)*w*.065*math.sin(t*2.8+.2),.12+.10*t**.6*(1.3-t*.5),-.25+math.sin(a)*(t*r)+math.sin(a+1.57)*w*.065*math.sin(t*2.8+.2)] for w in(-1,0,1)] for t in(.05,.4,.75,1)]);V,F=grid(P_);c=['#5f7a55','#6c8860','#547050'][k%3];l+=[M(V,F,c,HA),M(V-np.array([0,.003,0]),[q[::-1] for q in F],'#7d9070',HA)]
        l.append(soft(.11,.11,.11,x,.19,-.25,'#83996f',.05,.01,9))
    for i in range(20):
        x=-1.35+.14*i+g.normal()*.01;l.append(bar((x,.08,.25),(x,.24,.25),.011,5,'#d5d8c0',HA))
        for s in(1,-1):l.append(tube([(x,.20,.25),(x+s*.05,.36,.25+g.normal()*.02),(x+s*.13,.36+.05*g.random(),.25+g.normal()*.05)],[.010,.008,.002],4,5,'#567048',HA))
    fin_('bed44',l,.15,.14,4200,.02)
if __name__=='__main__':
    import sys
    fs=[cart,handcart,bike,lambda:heap('dung',2.8,.95,2.3,'#4a3a26',5,.10,220),hay,pile,well,trough,henhouse,ladder,barrow,hutch,washing,calvaire,borne,riders,drums,reel,ration,cow,truck,sign,stretcher,hen,paling,bed,lambda:heap('spoil',2.2,.55,1.5,'#6a543a',8,.09,0,1600)]
    for f in fs:f()
    pack.write('/home/claude/fps/a/yard44.bin',Y);np.savez('/home/claude/hq/out/yard44_view.npz',**{f'{a}_{q}':v for a,c in Y.items() for q,v in c.items()})
