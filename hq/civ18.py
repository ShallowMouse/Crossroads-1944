"""Le Quesnoy, November 1918: the people of the town. Four years of occupation; the men of fighting age were away, so the men are old. Run once for each: WHO=man, WHO=woman."""
import os
WH=os.environ['WHO']
from soldier import *
import soldier as S,human
from soldier18 import onhead
K=lambda *n:sum(W[:,P(a)] for a in n)
def shell(sel,off,col,m=CL,lod=(.9,.30,.09),sm=6,keep=None):
    """a garment laid over the body: lifted off the skin, its creases smoothed, hanging where the body falls in"""
    u,f=pick(sel);X,f,(w,)=subdiv(V[u],f,[W[u]]);w=np.clip(w,0,1);w/=w.sum(1,keepdims=True);X0=X.copy()
    nb=[[] for _ in X]
    for q in f:
        for i,a in enumerate(q):nb[a]+=[q[i-1],q[(i+1)%len(q)]]
    L=max(map(len,nb));ix=np.array([(l+l*L)[:L] if l else [i]*L for i,l in enumerate(nb)])
    o=M(X,f,m=m);N=vnorm(X,o.tri());X=X+N*off(X,w)[:,None]
    for _ in range(sm):X=X*.45+X[ix].mean(1)*.55
    D_=((X-X0)*N).sum(1);X+=N*np.maximum(0,.005-D_)[:,None]
    N=vnorm(X,o.tri());X+=N*(.0035*noise(X*[1,.45,1],38,11)+.002*noise(X,70,12))[:,None]
    o.X=X;o.N=vnorm(X,o.tri());o.W=w;o.C=np.clip(np.tile(lin(col),(len(X),1))*(1+.12*noise(X,22,3)+.06*noise(X,90,4))[:,None],0,1);o.lod=lod;o.ds=True;return o
def skirt(y0,y1,rx,rz,fl,col,folds=17,dz=0,arc=None,nu=120,nv=34,amp=.016,lift=0,seed=3,upto=1.):
    """a gathered skirt from the waist down; arc and upto = only this much of it, for an apron"""
    P_=np.zeros((nv,nu,3));r=np.random.default_rng(seed);ph=r.random(5)*7
    A=np.linspace(-arc,arc,nu) if arc else np.arange(nu)/nu*2*math.pi
    for i in range(nv):
        t=i/(nv-1)*upto;y=y0+(y1-y0)*t;g=1-math.exp(-t*7);e=fl*t**.9
        f=np.sin(A*folds+ph[0])*.6+np.sin(A*(folds*.53//1)+ph[1])*.5+np.sin(A*(folds*1.6//1)+ph[2])*.25
        R_=amp*f*min(1,t*3.5+.12)*(.5+.9*t)+lift
        P_[i]=np.c_[np.sin(A)*(rx+.038*g+e+R_),np.full(nu,y)+.004*np.sin(A*3+ph[3])*t,np.cos(A)*(rz+.032*g+e+R_)+dz]
    X,f=grid(P_,cv=not arc);o=M(X,f,m=CL);N=vnorm(X,o.tri())
    if (N*(X-[0,.6,0])*[1,0,1]).sum()<0:o.F=[q[::-1] for q in o.F]
    x,y=X[:,0],X[:,1];w=np.zeros((len(X),len(PARTS)));hip=ss(.72,.95,y);kn=ss(.56,.38,y);side=ss(-.10,.10,x)
    w[:,P('hips')]=hip+(1-hip)*.18;q=(1-hip)*.82
    for s,sd in(('0',side),('1',1-side)):w[:,P('thigh'+s)]=q*sd*(1-kn*.62);w[:,P('shin'+s)]=q*sd*kn*.62
    o.W=w/w.sum(1,keepdims=True);o.C=np.clip(np.tile(lin(col),(len(X),1))*(1+.10*noise(X,20,5)+.05*noise(X,80,6))[:,None]*(1-.25*ss(.30,.18,y)*(.6+.4*noise(X,14,8)))[:,None],0,1);o.lod=(1,.35,.10);o.ds=True;return o
def shawl(b,col):
    """a knitted square folded corner to corner over the shoulders, hanging from whatever holds it out"""
    nu,nv=110,40;P_=np.zeros((nv,nu,3));Q_=np.zeros((nv,nu));A=np.arange(nu)/nu*2*math.pi
    for j,a in enumerate(A):
        d=np.array([math.sin(a),0,math.cos(a)]);bk=max(0,-math.cos(a));fr=max(0,math.cos(a));y1=1.235-.11*bk**3-.11*fr**4+.012*math.sin(a*11);y0=1.545-.05*fr;r=.068+.012*fr
        for i in range(nv):
            t=i/(nv-1);y=y0+(y1-y0)*t;h=b.ray_cast(Vector((d*.75+[0,y,-.01]).tolist()),Vector((-d).tolist()));q=.75-h[3] if h[0] is not None else 0
            r=max(r*.997,q+.018) if i else r;P_[i,j]=d*r+[0,y,-.01];Q_[i,j]=q
    for _ in range(5):P_[1:-1]=(P_[1:-1]*2+P_[:-2]+P_[2:]+np.roll(P_[1:-1],1,1)+np.roll(P_[1:-1],-1,1))/6
    rr=np.linalg.norm(P_[:,:,[0,2]]+[0,.01],axis=2);k=np.maximum(1,(Q_+.016)/rr)[:,:,None];P_[1:]=((P_-[0,0,-.01])*(k*[1,0,1]+[0,1,0])+[0,0,-.01])[1:]
    X,f=grid(P_,cv=True);o=M(X,f,m=WB);N=vnorm(X,o.tri())
    if (N*X*[1,0,1]).sum()<0:o.F=[q[::-1] for q in o.F];N=-N
    a=np.arctan2(X[:,0],X[:,2]);X=X+N*(.007*np.sin(a*9+X[:,1]*14)*ss(1.50,1.30,X[:,1])+.007+.004*noise(X,30,4))[:,None];o.X=X
    o.C=np.clip(np.tile(lin(col),(len(X),1))*(1+.10*noise(X,24,3)+.22*np.sin(X[:,1]*420)*.5+.16*np.sin(a*130))[:,None],0,1);return o
def scalp(sel,off,col,m,sm=3,lod=(1,.4,.14)):
    u,f=pick((W[:,P('head')]>.05)&(V[:,1]>1.49));X,f,_=subdiv(V[u],f,[W[u]]);L=loc(X);k=sel(L);f=[q for q in f if all(k[i] for i in q)];u=sorted({i for q in f for i in q});r={a:b for b,a in enumerate(u)};f=[tuple(r[i] for i in q) for q in f];X=X[u];L=L[u]
    o=M(X,f,col,m);N=vnorm(X,o.tri());X=X+N*(off(L) if callable(off) else off)[:,None]
    nb=[set() for _ in X]
    for q in f:
        for i,a in enumerate(q):nb[a]|={q[i-1],q[(i+1)%len(q)]}
    for _ in range(sm):X=np.array([X[i]*.4+X[list(n)].mean(0)*.6 for i,n in enumerate(nb)])
    o.X=X;o.W=np.tile(one(('head',1)),(len(X),1));o.ds=True;o.lod=lod;return o,L
def woman():
    R=[];BL,SK_,AP,SH,HR='#4b4a4f','#2f2d31','#8f8f92','#6a4a3e','#3f2f24'
    R+=head(HR)+hands();ha=np.maximum(human_arm(V,'0'),human_arm(V,'1'));side=np.where(V[:,0]>0,human_arm(V,'0'),human_arm(V,'1'))
    b=shell((K('torso','hips','uarm0','uarm1','farm0','farm1','hand0','hand1')>.45)&((V[:,1]>1.045)|(abs(V[:,0])>.24))&(side<1.04)&~(K('head')>.40),lambda X,w:.014+.006*w[:,[P('uarm0'),P('uarm1')]].sum(1),BL,sm=24);R.append(b)
    bw=bvh(b.X,b.F);kd=KDTree(len(b.X));[kd.insert(Vector(x),i) for i,x in enumerate(b.X)];kd.balance()
    for y in(1.28,1.22,1.16):
        q,m=surf(bw,(0,y,.14),(0,0,1));k=place(lathe([(1e-6,.0045),(.0042,.004),(.0062,.0012),(.0062,-.002)],12,'#1c1b1c',BM),q,m,.0025);k.W=near(kd,b,k.X);k.lod=(1,0,0);R.append(k)
    rx,rz,cz=.158,.112,.020
    R.append(skirt(1.085,.155,rx,rz,.135,SK_,dz=cz));R.append(skirt(1.082,.155,rx,rz,.135,AP,dz=cz,arc=1.15,nu=80,lift=.010,upto=.78))
    X,f=grid(np.array([[[math.sin(a)*(rx+.022),y+.002*math.sin(a*5),math.cos(a)*(rz+.022)+cz] for a in np.arange(72)/72*2*math.pi] for y in(1.100,1.096,1.062,1.056)]),cv=True);k=M(X,f,AP,CL);N=vnorm(X,k.tri())
    if (N*(X-[0,1.08,0])).sum()<0:k.F=[q[::-1] for q in k.F]
    k.W=np.tile(one(('hips',.6),('torso',.4)),(len(X),1));k.lod=(1,.4,.15);k.ds=True;R.append(k)
    s_=shawl(bw,SH);w=near(kd,b,s_.X);w=w*.55;w[:,P('torso')]+=.45;w[:,[P(a+q) for a in('farm','hand') for q in'01']]=0;s_.W=w/w.sum(1,keepdims=True);s_.lod=(1,.35,.11);s_.ds=True;R.append(s_)
    # hair swept up and back, and pinned
    line=lambda L:(L[:,1]>.074-.25*np.maximum(0,.055-L[:,2])*(L[:,2]<.055)-.0)|((L[:,2]<.006)&(L[:,1]>-.055))
    o,L=scalp(line,lambda L:.006+.016*ss(.055,.10,L[:,1])+.012*ss(.02,-.06,L[:,2]),HR,HA,sm=4);st=np.arctan2(L[:,0],L[:,1]+.02)*34+L[:,2]*18;o.X=o.X+vnorm(o.X,o.tri())*(.0016*np.sin(st)+.0010*np.sin(st*2.7+1))[:,None];o.C=np.clip(o.C*(1+.22*np.sin(st)+.16*np.sin(st*2.7+1)+.15*noise(o.X,40,3))[:,None],0,1);R.append(o)
    X,f=grid(np.array([[[.040*math.sin(a)*math.cos(b_),.034*math.sin(a)*math.sin(b_),.032*math.cos(a)] for b_ in np.arange(22)/22*2*math.pi] for a in np.linspace(.02,math.pi-.02,14)]),cv=True);k=M(X,f,HR,HA);N=vnorm(X,k.tri())
    if (N*X).sum()<0:k.F=[q[::-1] for q in k.F]
    k.C=np.clip(k.C*(1+.25*noise(X,160,3)+.25*np.sin(np.arctan2(X[:,1],X[:,0])*5+X[:,2]*110))[:,None],0,1);k.X=X+HM[:3,3]+[0,.040,-.106];k.W=np.tile(one(('head',1)),(len(X),1));k.lod=(1,.5,.2);R.append(k)
    R+=boots(.200,'#2a221d',True)
    return R,scarf()
def scarf():
    """a square tied under the chin, for some of them"""
    sel=lambda L:(L[:,1]>.060-.30*np.maximum(0,.060-L[:,2])*(L[:,2]<.06))|(L[:,2]<.026+.35*np.minimum(0,L[:,1]+.0))&(L[:,1]>-.115)|(L[:,1]<-.088)&(L[:,1]>-.125)&(L[:,2]<.07)
    o,L=scalp(sel,lambda L:.008+.018*ss(.04,.10,L[:,1])+.008*ss(.01,-.08,L[:,2])*ss(-.10,.0,L[:,1])+.080*np.exp(-(L[:,0]/.046)**2-((L[:,1]-.03)/.045)**2)*(L[:,2]<0),'#7b7468',CL,sm=8);X=o.X;N=vnorm(X,o.tri());o.X=X+N*(.004*np.sin(L[:,1]*120+L[:,2]*70)*ss(.05,-.03,L[:,1])+.0025*noise(X,55,5))[:,None];o.C=np.clip(o.C*(1+.12*noise(X,40,3)+.05*noise(X,200,3))[:,None],0,1)
    R=[o]
    for s in(1,-1):
        k=tube(spline([(s*.004,1.545,.085),(s*.020,1.530,.098),(s*.034,1.500,.103),(s*.038,1.462,.100)],12),.010,8,c='#7b7468',m=CL);k.X=k.X;k.W=np.tile(one(('head',.5),('torso',.5)),(len(k.X),1));k.lod=(1,.5,0);R.append(k)
    return R
def man():
    R=[];JC,TC='#3b3836','#4a463f'
    ja=cloth('usj',JC)
    # no gathered waist: the jacket hangs straight
    nb_=[set() for _ in ja.X]
    for q in ja.F:
        for i,a in enumerate(q):nb_[a]|={q[i-1],q[(i+1)%len(q)]}
    L_=max(map(len,nb_));ix=np.array([(list(l)*L_)[:L_] if l else [i]*L_ for i,l in enumerate(nb_)]);y=ja.X[:,1];arm_=ja.W[:,[P(a+q) for a in('uarm','farm','hand') for q in'01']].sum(1);k=(ss(.84,.90,y)*ss(1.30,1.16,y)*(arm_<.4))[:,None]
    for _ in range(90):ja.X=ja.X+(ja.X[ix].mean(1)-ja.X)*.7*k*[1,.3,1]
    a_=np.arctan2(ja.X[:,0],ja.X[:,2]);ja.X[:,[0,2]]+=(np.c_[np.sin(a_),np.cos(a_)]*(.012*k[:,0]+.004*np.sin(a_*7+ja.X[:,1]*6)*k[:,0])[:,None]);ja.N=vnorm(ja.X,ja.tri());skirtw(ja,.45)
    side=np.where(V[:,0]>0,1,-1)
    tr_=shell((K('hips','thigh0','thigh1','shin0','shin1')+K('boot0','boot1')*(V[:,1]>.085)>.5)&(V[:,1]<.93)&(V[:,1]>.085),lambda X,w:-.006+.016*ss(.90,.80,X[:,1])+.020*ss(.60,.25,X[:,1])+.012*ss(.95,.7,X[:,1]),TC,sm=10,lod=(.8,.28,.08));tr_.ds=True
    X=tr_.X;y=X[:,1]
    for q,sg in(('0',1),('1',-1)):
        a,b=J['ft'+q],J['kn'+q];k=(X[:,0]*sg>0)&(y<.52);t=((y-a[1])/(b[1]-a[1]))[:,None];ax=a+(b-a)*np.clip(t,0,1);ax[:,2]-=.012;d_=(X-ax)*[1,0,1];rr=np.maximum(np.linalg.norm(d_,axis=1),1e-5);w_=.082+.006*np.sin(y*55+X[:,0]*30)*ss(.32,.10,y);e=ss(.52,.40,y)*k;X[:]=X+(d_/rr[:,None])*((w_-rr)*e)[:,None]
    X-=tr_.N*(.022*ss(.80,.87,y))[:,None]
    tr_.X=X;tr_.N=vnorm(X,tr_.tri());R+=[ja,tr_]
    jb=bvh(ja.X,ja.F);kd=KDTree(len(ja.X));[kd.insert(Vector(x),i) for i,x in enumerate(ja.X)];kd.balance()
    u,f=pick((W[:,P('head')]>.1)&(V[:,1]>1.50));nb=bvh(V[u],f);R+=head('#8a837b')+hands();R.append(collar('#403d3a',.030,.046,.30,nb))
    h=R[2];L=loc(h.X);x,y,z=abs(L[:,0]),L[:,1],L[:,2];k=ss(1.15,.8,np.hypot(x/.036,(y+.0455+.35*np.maximum(0,x-.012))/.0085))*(z>.06)   # a grey moustache
    h.X=h.X+vnorm(h.X,h.tri())*(.0075*k)[:,None];h.C=h.C+(lin('#9a948b')*(1+.35*noise(h.X,600,5))[:,None]-h.C)*np.clip(k*1.2,0,1)[:,None];h.m=np.where(k>.5,HA,h.m);h.C=np.clip(h.C,0,1)
    for s in(1,-1):R.extend(patch(jb,kd,ja,(s*.105,.93,.1),(s*.45,0,1),(1,0,0),.125,.120,.0022,JC,CL,flap=.030,bul=.004))
    R.extend(patch(jb,kd,ja,(.088,1.335,.1),(.25,0,1),(1,0,0),.085,.018,.0022,'#2f2c2a',CL,bul=.001,nu=9,nv=5))
    R.extend(patch(jb,kd,ja,(0,1.18,.12),(0,0,1),(1,0,0),.028,.50,.0022,JC,CL,bul=.001,nu=5,nv=22))
    for y_ in(1.40,1.28,1.16,1.04):
        q,m=surf(jb,(0,y_,.12),(0,0,1));k=place(lathe([(1e-6,.0050),(.0055,.0044),(.0085,.0015),(.0085,-.002)],14,'#1d1a18',BM),q,m,.0030);k.W=near(kd,ja,k.X);k.lod=(1,0,0);R.append(k)
    R+=boots(.150,'#2c231c',True)
    return R,cap()
def cap():
    """the workman's flat cap"""
    a=np.arange(48)/48*2*math.pi;pr=[(.0,.118),(.45,.120),(.80,.114),(1.04,.098),(1.14,.082),(1.12,.070),(1.02,.060),(.98,.050),(.97,.036),(.93,.036),(.93,.055),(.80,.080),(.0,.095)];q=spline(np.array(pr),44);P_=np.zeros((44,48,3))
    for i,(r,y) in enumerate(q):
        r=max(r,1e-4);P_[i]=np.c_[np.sin(a)*.090*r,y+(.012-.020*np.cos(a))*min(1,r)*ss(.05,.10,y)+.003*np.sin(a*3+1)*(y>.07),np.cos(a)*.108*r+.006*(y>.06)]
    X,f=grid(P_,cv=True);o=M(X,f,'#45413c',CL);N=vnorm(X,o.tri())
    if (N[:48*16]*(X[:48*16]-[0,.06,0])).sum()<0:o.F=[g[::-1] for g in o.F];N=-N
    o.X=X+N*(.0028*noise(X,45,3))[:,None];o.C=np.clip(o.C*(1+.14*noise(X,60,3)+.08*noise(X,300,4))[:,None],0,1);o.lod=(1,.45,.15)
    Q=np.zeros((10,26,3))
    for i in range(10):
        t=[0,0,.25,.5,.75,1,1,.75,.3,0][i];dn=0 if i<6 else .004
        for j in range(26):
            b=(j/25*2-1)*1.05;r=1+t*.42*math.cos(b)**.6;Q[i,j]=(math.sin(b)*.088*(1+.06*t),.050-.020*t-.010*abs(math.sin(b))*t-dn,math.cos(b)*.106*r-.0)
    X,f=grid(Q);k=M(X,f,'#3d3935',CL);N=vnorm(X,k.tri())
    if N[:26*6,1].sum()<0:k.F=[g[::-1] for g in k.F]
    k.ds=True;k.lod=(1,.5,.2);return onhead([o,k])
if __name__=='__main__':
    R,hel=(man if WH=='man' else woman)();n='cm' if WH=='man' else 'cw';bpy.ops.wm.read_factory_settings(use_empty=True);occ=join([M(a.X,a.F) for a in R]);b=bvh(occ.X,occ.F);out={}
    for lv in(0,1,2):out[f'{n}{lv}']=finish(R,lv,b);q=join([M(a.X,a.F) for a in hel]);out[f'{n}h{lv}']=finish(hel,lv,bvh(q.X,q.F))
    for a,c in out.items():print(a,len(c['X']),len(c['T']))
    pack.write(f'/home/claude/hq/out/{n}.bin',out);np.savez(f'/home/claude/hq/out/{n}_view.npz',**{f'{a}_{q}':v for a,c in out.items() for q,v in c.items()})
