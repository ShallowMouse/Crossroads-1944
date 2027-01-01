"""More of a Norman house, 1900 to 1944, after the collections of the farm museum at Sainte-Mere-Eglise and the 'interieur normand' postcards: box bed, copper, clogs, milk can, cider barrel, blackout cloth."""
from furn import *
import furn
COP='#a8592f';BRS='#a88a45';BLU='#4b5f6b'
def low(l,h):
    for o in l:o.tr(None,(0,-h/2,0))
    return l
def soft(w,h,d,x,y,z,c,r=.05,n1=.018,f1=5,t=.2,sd=3):
    n,m_=11,30;P_=np.zeros((n,m_,3));e=lambda v,k:np.sign(v)*np.abs(v)**k
    for i in range(n):
        q=-math.pi/2+math.pi*i/(n-1)
        for j in range(m_):a=2*math.pi*j/m_;k=abs(math.cos(q))**.45;P_[i,j]=[e(math.cos(a),.35)*k*w/2,e(math.sin(q),.8)*h/2,e(math.sin(a),.35)*k*d/2]
    X,F=grid(P_,cv=True);X[:,1]+=n1*noise(X,f1,sd)+n1*.5*noise(X,f1*2.6,sd+4);return outw(M(X,F,c,CL)).tr(None,(x,y,z))
def litclos():
    c=WAL;W,H_,D=1.98,2.0,1.20;f=D/2-.03;l=[wd(.06,H_-.1,D-.06,s*(W/2-.03),H_/2-.05,0,c) for s in(1,-1)]+[wd(W,.05,D,0,H_-.12,0,c),wd(W-.1,H_-.15,.03,0,H_/2-.05,-D/2+.04,OAK2)]+cornice(W,D,H_-.09,c)
    l+=[wd(W,.16,.05,0,.08,f,c)]+panel(.56,.34,-.66,.33,f,c)+panel(.66,.34,0,.33,f,c)+panel(.56,.34,.66,.33,f,c)+[wd(W-.02,.05,.07,0,.525,f,c,.014,seg=2)]
    for s in(1,-1):l+=panel(.50,1.32,s*.70,1.20,f,c,True)+[wd(.06,1.32,.05,s*.95,1.20,f,c)]
    l+=[wd(W-.02,.10,.05,0,1.845,f,c)]
    for i in range(9):x=-.40+i*.10;l.append(lathe([(1e-6,-.045),(.012,-.03),(.018,0),(.012,.03),(1e-6,.045)],10,c,WD,'y').tr(None,(x,1.76,f)))
    for s in(1,-1):   # curtains of blue checked cotton, drawn back
        n,m_=14,34;P_=np.zeros((n,m_,3))
        for i in range(n):
            u=i/(n-1);w=.34*(1-.50*math.exp(-((u-.60)/.18)**2))
            for j in range(m_):v=j/(m_-1);P_[i,j]=[s*(.44-w*v),1.72-1.17*u,f-.05+.018*math.sin(v*30+u*2)]
        X,F=grid(P_,flip=s>0);o=M(X,F,'#7d3a34',CL);N=vnorm(X,o.tri());ck=(np.floor(X[:,1]/.05)+np.floor(np.arange(len(X))%m_/4))%2;o.C*=(1-.28*ck)[:,None];o.ds=1;o2=M(X-N*.002,[q[::-1] for q in F],'#6a302b',CL);o.X=X+N*.002;l+=[o,o2]
    l+=[soft(W-.16,.24,D-.16,0,.62,-.02,LIN,.07,.006),soft(W-.20,.20,D-.20,-.02,.80,.0,'#8c2f2a',.09,.028,4,.16),soft(.52,.17,.72,-.66,.86,-.04,'#ddd6c6',.08,.014,7,.16,5)]
    fin('litclos',low(l,2.04),(2.11,2.04,1.29),aod=.35)
def ltable():
    l=[wd(2.40,.045,.158,0,.735,(k-2)*.160,OAK if k%2 else OAK2,.006) for k in range(5)]+[wd(.10,.05,.80,s*1.17,.735,0,OAK2,.006) for s in(1,-1)]+[wd(2.1,.13,.028,0,.645,s*.32,OAK2) for s in(1,-1)]+[wd(.028,.13,.62,s*1.05,.645,0,OAK2) for s in(1,-1)]+[wd(.085,.70,.085,sx*1.03,.35,sz*.31,OAK2,.014,seg=2) for sx in(1,-1) for sz in(1,-1)]+[wd(1.98,.055,.05,0,.14,0,OAK2)]+[wd(.05,.055,.56,s*1.03,.14,0,OAK2) for s in(1,-1)]+[lathe([(1e-6,0),(.012,.003),(.016,.016),(1e-6,.022)],10,BRS,BM).tr(None,(.3,.645,.335))]
    fin('ltable',low(l,.76),(2.44,.76,.82))
def lathey(pr,c,m=PW,n=22,t=(0,0,0)):return lathe(pr,n,c,m,'y').tr(None,t)
def meal():
    l=[soft(.30,.11,.17,-.22,.060,.02,'#a8743c',.05,.006,14,.16)]+[b(.007,.010,.11,-.29+.05*i,.1115,.02,'#d9b988',.003,CL,Ry(.5)) for i in range(4)]
    l+=[lathey([(1e-6,0),(.055,0),(.085,.05),(.088,.13),(.060,.20),(.052,.25),(.058,.262),(.050,.262),(.046,.25),(1e-6,.10)],'#8b6b4d',t=(.12,0,-.10)),tube([(.20,.22,-.10),(.235,.19,-.10),(.225,.12,-.10),(.20,.08,-.10)],.009,8,14,'#8b6b4d',PW)]
    for x,z in((.02,.14),(.30,.10)):l+=[lathey([(1e-6,0),(.035,0),(.075,.045),(.08,.055),(.073,.055),(.03,.010),(1e-6,.010)],'#cfc9b6',t=(x,0,z))]
    l+=[lathey([(1e-6,0),(.030,0),(.034,.10),(.030,.10),(.027,.01),(1e-6,.01)],'#9fb0a4',t=(-.02,0,-.12)),b(.20,.002,.018,-.12,.003,.15,'#8e9194',.001,BM,Ry(.5)),b(.09,.014,.022,-.23,.007,.21,OAK2,.005,WD,Ry(.5)),lathey([(1e-6,0),(.05,0),(.055,.012),(.012,.02),(.011,.09),(.026,.10),(.011,.105),(.010,.17),(1e-6,.172)],BRS,BM,t=(.36,0,-.06)),cyl(.009,.17,.25,.002,10,'#e4dcc4',PW,'y').tr(None,(.36,0,-.06))]
    fin('meal',low(l,.28),(.84,.28,.46),aod=.1)
def copper():
    l=[wd(1.0,.06,.022,0,.33,-.045,OAK2,.006)]
    for i,x in enumerate((-.40,-.19,.03,.26)):
        r=.095-.013*i;y=.13+.018*i;l+=[lathe([(1e-6,.0),(r*.86,.0),(r,.02),(r*1.02,.085),(r*.96,.085),(r*.9,.02),(1e-6,.016)],26,COP,BM).tr(None,(x,y,-.045)),tube([(x,y+r,-.03),(x,y+r+.06,-.028),(x,.335,-.022)],[.007,.005,.006],8,8,'#34302c',BM)]
    l+=[tube([(.44,.335,-.03),(.44,.18,-.03)],.005,6,4,IRON,BM),lathe([(1e-6,0),(.05,.0),(.052,.01),(1e-6,.014)],18,COP,BM).tr(None,(.44,.13,-.035))]
    fin('copper',low(l,.36),(1.02,.38,.14),aod=.1)
def clog():
    l=[]
    for s in(1,-1):
        P_=[];n=18
        for z,w,h0,h1 in((-.13,.026,0,.075),(-.115,.036,0,.09),(-.06,.038,.012,.075),(0,.042,.012,.078),(.05,.046,0,.082),(.10,.038,.008,.060),(.135,.020,.028,.052),(.15,.006,.045,.055)):
            a=np.arange(n)/n*2*math.pi;P_.append(np.c_[np.cos(a)*w,(h0+h1)/2+np.sin(a)*(h1-h0)/2,np.full(n,z)])
        X,F=grid(np.array(P_),cv=True);o=M(X,F+[tuple(range(n)),tuple(7*n+i for i in range(n))[::-1]],'#a98656' if s>0 else '#a07d50',WD);o=outw(o).tr(Ry(s*.14+.05),(s*.065,0,.02*s));l.append(o);l.append(cyl(.030,.0,.006,.002,16,'#1c1613',PW,'y').tr(np.diag([.95,1,1.7]),(0,.0735,-.055)).tr(Ry(s*.14+.05),(s*.065,.006,.02*s)))
    fin('clog',low(l,.10),(.24,.10,.34),aod=.08)
def outw(o):
    T=o.tri();a,b_,c=(o.X[T[:,i]] for i in range(3));m=o.X.mean(0)
    if np.einsum('ij,ij->i',a-m,np.cross(b_-m,c-m)).sum()<0:o.F=[f[::-1] for f in o.F]
    return o
def canne():
    l=[lathey([(1e-6,0),(.13,0),(.155,.03),(.168,.13),(.155,.22),(.085,.30),(.070,.33),(.072,.38),(.088,.40),(.080,.40),(.064,.37),(1e-6,.36)],BRS,BM,30),tube([(.10,.29,0),(.17,.31,0),(.185,.25,0),(.16,.19,0)],.010,8,16,BRS,BM),lathey([(1e-6,.0),(.062,0),(.064,.02),(.02,.03),(.018,.05),(1e-6,.055)],BRS,BM,20,(0,.385,0))]
    fin('canne',low(l,.44),(.38,.44,.34),aod=.12)
def logs():
    l=[];r=np.random.default_rng(3)
    for k in range(4):
        for i in range(6-k):
            q=.050+r.random()*.018;x=-.30+k*.055+i*.118;l.append(cyl(q,-.17+r.random()*.03,.17+r.random()*.03,.006,11,'#5b4632' if r.random()<.6 else '#6c5842',WD).tr(None,(x,.055+k*.092,0)))
    fin('logs',low(l,.42),(.78,.42,.42),aod=.12)
def coats():
    l=[wd(.92,.11,.022,0,1.02,-.09,OAK2,.008)]+[tube([(x,1.0,-.08),(x,.985,-.03),(x,1.02,-.015)],.006,8,8,'#2d2a27',BM) for x in(-.36,-.12,.12,.36)]
    for x,c,h in((-.34,'#37383c',.95),(.12,'#4a4136',.80)):
        n,m_=18,30;P_=np.zeros((n,m_,3))
        for i in range(n):
            u=i/(n-1);w=.05+.125*min(1,u*3.2)+.03*u;dp=.030+.040*min(1,u*2.5)
            for j in range(m_):a=j/m_*2*math.pi;k=1+.10*math.sin(a*7+u*3)+.05*math.sin(a*11+2);P_[i,j]=[x+math.cos(a)*w*k,1.0-h*u,-.035+math.sin(a)*dp*k]
        X,F=grid(P_,cv=True);l.append(outw(M(X,F,c,CL)))
    l+=[lathey([(1e-6,.07),(.07,.065),(.10,.04),(.105,.015),(.095,0),(1e-6,0)],'#33312e',CL,24,(.37,.96,-.01)).tr(None,(0,0,0))]
    fin('coats',low(l,1.08),(.98,1.10,.20),aod=.15)
def blind():
    n,m_=12,26;P_=np.zeros((n,m_,3))
    for i in range(n):
        for j in range(m_):u=i/(n-1);v=j/(m_-1);P_[i,j]=[(v-.5)*1.02,.23-.46*u,.004*math.sin(v*9+u*5)+.003*math.sin(v*23-u*7)*u+.004*math.sin(u*14)]
    X,F=grid(P_);o=M(X,F,'#17181c',CL);N=vnorm(X,o.tri());o2=M(X-N*.003,[q[::-1] for q in F],'#17181c',CL);l=[o,o2,cyl(.018,-.53,.53,.003,12,'#1b1c20',CL,'x').tr(None,(0,-.23,0))];fin('blind',l,(1.06,.50,.06),aod=.05)
def mary():
    l=[lathey([(1e-6,0),(.060,0),(.062,.012),(.05,.02),(1e-6,.02)],OAK2,WD),lathey([(1e-6,.02),(.032,.02),(.036,.05),(.030,.11),(.024,.16),(.014,.185),(1e-6,.19)],'#7f98ad',n=18),lathey([(1e-6,.18),(.014,.188),(.016,.205),(.012,.222),(1e-6,.226)],'#e6ddcc',n=14)]+[tube([(s*.022,.155,.010),(s*.030,.125,.022),(s*.004,.135,.032)],.006,8,8,'#dfe3e4',PW) for s in(1,-1)]
    fin('mary',low(l,.23),(.13,.23,.13),aod=.06)
def broom():
    l=[tube([(0,.30,0),(.01,.85,0),(0,1.38,0)],.012,8,10,'#8a7350',WD)];r=np.random.default_rng(5)
    for i in range(70):a=r.random()*6.28;q=.085*r.random()**.5;l.append(tube([(math.cos(a)*.016,.36,math.sin(a)*.016),(math.cos(a)*q*.6,.18,math.sin(a)*q*.45),(math.cos(a)*q*1.25,.0+.02*r.random(),math.sin(a)*q*.9)],[.004,.003,.0015],4,5,'#6d5636' if i%3 else '#57452c',WB))
    l.append(cyl(.022,.31,.35,.004,12,'#4a3d2a',WB,'y'));fin('broom',low(l,1.38),(.22,1.38,.18),aod=.08)
def tonneau():
    pr=[(1e-6,-.36),(.235,-.36),(.245,-.33),(.285,-.15),(.295,0),(.285,.15),(.245,.33),(.235,.36),(1e-6,.36)];o=lathe(pr,34,OAK2,WD);a=np.arctan2(o.X[:,1],o.X[:,0]);o.C*=(1-.16*(np.floor(a*34/12.566)%2))[:,None];l=[o.tr(None,(0,.60,0))]
    for z in(-.30,-.17,.17,.30):rr=np.interp(abs(z),[0,.15,.33],[.295,.285,.245])+.002;l.append(lathe([(rr,-.016),(rr+.004,-.016),(rr+.004,.016),(rr,.016)],34,'#3a3532',BM).tr(None,(0,.60,z)))
    l+=[wd(.72,.08,.07,0,.28,z,OAK2) for z in(-.24,.24)]+[wd(.07,.28,.07,x,.14,z,OAK2) for x in(-.27,.27) for z in(-.24,.24)]+[wd(.16,.07,.06,x,.345,z,OAK2,.01,Rz(-s*.5)) for z in(-.24,.24) for x,s in((-.24,1),(.24,-1))]
    l+=[lathe([(1e-6,.0),(.012,0),(.014,.05),(1e-6,.052)],10,'#9a7c3e',BM).tr(None,(0,.43,.35)),lathey([(1e-6,0),(.07,0),(.085,.10),(.078,.10),(.06,.01),(1e-6,.01)],'#7b5a40',t=(0,.10,.44)) if 0 else cyl(.016,.885,.92,.003,10,'#8d7349',WD,'y')]
    fin('tonneau',low(l,.90),(.74,.90,.80),aod=.25)
if __name__=='__main__':
    out.clear()
    for f in(litclos,ltable,meal,copper,clog,canne,logs,coats,blind,mary,broom,tonneau):f()
    pack.write('/home/claude/hq/out/furn44.bin',out);np.savez('/home/claude/hq/out/furn44_view.npz',**{f'{a}_{q}':v for a,c in out.items() for q,v in c.items()})
