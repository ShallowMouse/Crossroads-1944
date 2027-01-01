"""For the drop, 6 June 1944: a C-47 inside and out, the T-5 parachute open and on the ground, the harness a man jumps in, and a 2 cm flak gun.
Aeroplane frame: x forward, y up from the cabin floor, door on the left (-z). Sizes from the published C-47 data: span 29 m, length 19.4 m."""
import sys;sys.path.insert(0,'/home/claude/hq')
from tank import *
from soldier_n import dec1
def noise(X,s,seed=0):
    r=np.random.default_rng(seed);v=np.zeros(len(X))
    for k in range(10):d=r.normal(size=3)*s;v+=np.sin(X@d+r.random()*7)*np.sin(X@(r.normal(size=3)*s)+r.random()*7)
    return v/10**.5
CY=.85;OD,GY,BLK,WHT='#4a4933','#63686a','#1b1b1c','#c9c7bd'
DX0,DX1,DY0,DY1=-4.35,-2.75,.0,1.78   # the doorway
ST=[(9.05,.04,.72),(8.95,.20,.74),(8.7,.40,.77),(8.3,.60,.80),(7.7,.80,.85),(7.0,.99,.90),(6.2,1.13,.90),(5.2,1.22,.87),(4.0,1.25,CY),(-3.0,1.25,CY),(-4.6,1.21,CY+.02),(-6.0,1.06,CY+.10),(-7.4,.82,CY+.22),(-8.8,.52,CY+.36),(-9.9,.26,CY+.46),(-10.35,.05,CY+.5)]
def prof(x):
    a=np.array(ST[::-1]);return np.interp(x,a[:,0],a[:,1]),np.interp(x,a[:,0],a[:,2])
def skin(r_off,xs,na,col,flip=False,cap=None):
    A=np.arange(na)/na*2*math.pi;P=np.zeros((len(xs),na,3))
    for i,x in enumerate(xs):r,c=prof(x);r=max(.02,r-r_off);P[i]=np.c_[np.full(na,x),c+np.cos(A)*r,-np.sin(A)*r]
    X,F=grid(P,cv=True);o=M(X,F,'#ffffff',PM);N=vnorm(X,o.tri());out=((X-np.c_[X[:,0],prof(X[:,0])[1],np.zeros(len(X))])*N).sum()
    if (out<0)!=flip:o.F=[f[::-1] for f in o.F]
    f2=[]
    for f in o.F:
        m=X[list(f)].mean(0)
        if DX0<m[0]<DX1 and DY0<m[1]<DY1 and m[2]<-.3:continue
        if cap and cap(m):continue
        f2.append(f)
    o.F=f2;return o
def c47():
    xs=np.unique(np.r_[np.linspace(-10.35,9.05,98),[DX0,DX1]]);o=skin(0,xs,64,OD);X=o.X;r,c=prof(X[:,0]);up=(X[:,1]-c)/np.maximum(r,.05)
    C=np.where((up<-.45)[:,None],lin(GY),lin(OD))*(1+.10*noise(X,2.2,2)+.06*noise(X,9,3))[:,None]
    seam=(np.abs((X[:,0]*1.0+50)%1.62-.81)>.785);C*=(1-.18*seam)[:,None]
    b=X[:,0];k=(b<-5.35)&(b>-8.35)
    q=np.floor((-5.35-b)/.6).astype(int);C=np.where(k[:,None],np.where((q%2==0)[:,None],lin(WHT),lin(BLK))*(1+.06*noise(X,6,4))[:,None],C)
    win=(np.abs(X[:,1]-1.28)<.15)&(np.abs((b+100)%1.08-.54)<.17)&(b<3.6)&(b>-4.9)&(np.abs(X[:,2])>.8);C[win]=lin('#0d1012')
    cock=(b>6.15)&(b<7.55)&(X[:,1]>1.28)&(X[:,1]<1.72);C[cock]=lin('#0c0f12');o.C=np.clip(C,0,1);o.ds=1;L=[o]
    # a rim round the open doorway
    for x in(DX0,DX1):L.append(rbox(.06,DY1,.07,.01,'#3b3a2a').tr(None,(x,DY1/2,-math.sqrt(1.25**2-.0)+.05)))
    def wing(z0,z1,c0,c1,x0,x1,y0,y1,t0,t1,col,stripe=None,n=26):
        pr=[(1,0),(.95,.012),(.8,.045),(.6,.085),(.4,.108),(.25,.108),(.12,.085),(.04,.05),(0,0),(.04,-.03),(.12,-.045),(.3,-.052),(.6,-.035),(.9,-.010)];L=[]
        for s in(1,-1):
            zs=np.linspace(z0,z1,n);P=np.zeros((n,len(pr),3))
            for i,z in enumerate(zs):
                t=(z-z0)/(z1-z0);c=c0+(c1-c0)*t;x=x0+(x1-x0)*t;y=y0+(y1-y0)*t;th=t0+(t1-t0)*t
                if i==n-1:c*=.86;th*=.3
                P[i]=[(x+c*(.35-u),y+v*c*th/.16,s*z) for u,v in pr]
            X,F=grid(P,cv=True);o=M(X,F,col,PM);F0=tuple((n-1)*len(pr)+j for j in range(len(pr)));o.F=o.F+[F0];N=vnorm(X,o.tri())
            if (N[:,1]*(X[:,1]-(y0+(y1-y0)*(abs(X[:,2])-z0)/(z1-z0)))).sum()<0:o.F=[f[::-1] for f in o.F];N=-N
            C=np.where((N[:,1]<-.1)[:,None],lin(GY),lin(col))*(1+.10*noise(X,1.7,2)+.05*noise(X,8,3))[:,None]
            if stripe:
                a=abs(X[:,2]);q=np.floor((a-stripe)/.61).astype(int);k=(q>=0)&(q<5);C=np.where(k[:,None],np.where((q%2==0)[:,None],lin(WHT),lin(BLK)),C)
            o.C=np.clip(C,0,1);L.append(o)
        return L
    L+=wing(0,3.9,4.35,4.35,2.3,2.3,-.12,-.12,.16,.16,OD,None,6)+wing(3.9,14.5,4.35,1.55,2.3,1.35,-.12,.95,.16,.09,OD,4.75,60)
    L+=wing(0,4.0,2.15,1.1,-8.85,-9.2,1.42,1.48,.11,.08,OD,None,8)
    # fin and rudder
    P=np.zeros((9,12,3))
    for i,t in enumerate(np.linspace(0,1,9)):
        c=3.4*(1-t)+1.35*t;x=-8.0*(1-t)-9.35*t;y=1.5+2.75*t;a=np.arange(12)/12*2*math.pi;P[i]=np.c_[x-c*.5*np.cos(a),np.full(12,y),.11*np.sin(a)*(1-.5*t)]
    X,F=grid(P,cv=True);o=M(X,F+[tuple(8*12+j for j in range(12))],OD,PM);N=vnorm(X,o.tri())
    if (N[:,2]*X[:,2]).sum()<0:o.F=[f[::-1] for f in o.F]
    L.append(o)
    for s in(1,-1):
        o=lathe([(1e-6,4.95),(.50,4.95),(.64,5.02),(.70,4.85),(.72,4.4),(.70,3.9),(.62,3.0),(.45,1.6),(.18,.4),(1e-6,.2)],40,OD,PM,'x');X=o.X;o.C=np.where((X[:,0]>4.9)[:,None]&(np.hypot(X[:,1],X[:,2])<.55)[:,None],lin('#1a1917'),o.C*(1+.1*noise(X,3,2))[:,None]);o.tr(None,(0,-.05,s*2.85));L.append(outward(o))
        L.append(outward(lathe([(1e-6,5.45),(.10,5.42),(.17,5.25),(.17,5.0),(1e-6,5.0)],20,'#57574a',PM,'x').tr(None,(0,-.05,s*2.85))))
        L.append(tube([(4.0,-.55,s*3.35),(3.0,-.62,s*3.38),(2.2,-.60,s*3.38)],[.09,.10,.10],12,12,'#3a2f28',BM))
    return L
def outward(o):
    T=o.tri();a,b,c=(o.X[T[:,i]] for i in range(3));m=o.X.mean(0)
    if np.einsum('ij,ij->i',a-m,np.cross(b-m,c-m)).sum()<0:o.F=[f[::-1] for f in o.F]
    return o
def prop():
    L=[]
    for k in range(3):
        a=k*2*math.pi/3
        for t0,t1,w0,w1,c in((.12,1.45,.16,.20,BLK),(1.45,1.70,.20,.10,'#b59a2e')):
            o=rbox(.05,t1-t0,(w0+w1)/2,.02,c).tr(Ry(.5),(0,(t0+t1)/2,0)).tr(Rx(a));L.append(o)
    return L
def c47i():
    IN='#70765a';xs=np.unique(np.r_[np.linspace(-5.2,4.35,60),[DX0,DX1]]);o=skin(.07,xs,56,IN,flip=True,cap=lambda m:m[1]<-.03);X=o.X;k=(np.abs((X[:,0]+100)%.54-.27)>.24);o.C=np.clip(np.tile(lin(IN),(len(X),1))*(1+.14*noise(X,5,2)+.10*noise(X,30,3)-.25*k)[:,None],0,1)
    L=[o]
    L.append(rbox(9.6,.05,1.86,.01,'#55574a').tr(None,(-.43,-.025,0)))
    for z in np.linspace(-.75,.75,7):L.append(rbox(9.5,.012,.05,.004,'#3f4138').tr(None,(-.43,.006,z)))
    for x in np.arange(-5.0,4.3,.54):   # frames
        if DX0-.1<x<DX1+.1:an=np.linspace(-2.28,1.2,30)
        else:an=np.linspace(-2.28,2.28,44)
        r,c=prof(x);r=r-.082;p=np.array([(x,c+math.cos(a)*r,math.sin(a)*r) for a in an[::-1]*-1]);nn=np.array([(0,-math.cos(a),-math.sin(a)) for a in an[::-1]*-1])
        k=ribbon(p,nn,.055,.05,'#5f654c',PM);k.ds=1;L.append(k)
    for s in(1,-1):
        for x in np.arange(-2.55 if s<0 else -4.9,4.0,.50):   # pan seats along the sides
            L.append(rbox(.47,.035,.40,.015,'#6c7159',PM,2,0).tr(Rx(s*.06),(x+.25,.44,s*.86)));L.append(rbox(.46,.40,.02,.01,'#4d5138',CL).tr(Rx(-s*.12),(x+.25,.72,s*1.06)))
            L.append(cyl(.012,.0,.44,.002,8,'#8b8d84',BM,'y').tr(None,(x,0,s*.68)))
    L.append(cyl(.006,-4.9,4.2,.001,8,'#b9bab4',BM,'x').tr(None,(0,1.98,-.16)))      # the cable
    for x in(-4.85,-1.6,1.4,4.15):L.append(rbox(.03,.10,.03,.005,'#8b8d84',BM).tr(None,(x,2.02,-.16)))
    L.append(rbox(.05,2.05,2.2,.01,'#666b52').tr(None,(4.33,.95,0)));L.append(rbox(.06,1.72,.62,.01,'#23241f').tr(None,(4.30,.86,.1)))   # bulkhead and the way to the cockpit
    r,c=prof(-5.2);L.append(lathe([(1e-6,0),(r-.07,0),(r-.07,.03),(1e-6,.03)],40,'#666b52',PM,'x').tr(None,(-5.2,c,0)))
    for s in(1,-1):
        for x in np.arange(-4.32+1.62,3.7,1.08):
            if s<0 and DX0-.3<x<DX1+.3:continue
            r,c=prof(x);r-=.085;L.append(rbox(.36,.36,.03,.01,'#8b8f79').tr(Rx(-s*.36),(x,1.28,s*math.sqrt(r*r-(1.28-c)**2))));L.append(rbox(.29,.29,.036,.01,'#06090e').tr(Rx(-s*.36),(x,1.28,s*math.sqrt(r*r-(1.28-c)**2))))
    L.append(rbox(.10,.34,.16,.02,'#2b2c26').tr(None,(DX1+.28,1.52,-1.00)))        # the light box beside the door
    for x in(DX0,DX1):L.append(rbox(.05,DY1,.10,.015,'#7c8068').tr(None,(x,DY1/2,-1.13)))
    L.append(rbox(DX1-DX0,.06,.10,.015,'#7c8068').tr(None,((DX0+DX1)/2,DY1+.0,-.84)));L.append(rbox(DX1-DX0,.03,.16,.01,'#8c8f80',BM).tr(None,((DX0+DX1)/2,.0,-.97)))
    return L
def lamp():return[cyl(.045,-.012,.012,.004,20,'#ffffff',PM,'x').tr(Ry(math.pi/2*0),(0,0,0))]
def sline():  # hook, and the strap down to a man's back
    return[tube([(0,0,0),(.0,-.05,.0),(.02,-.10,0)],.010,8,8,'#a9aaa2',BM),ribbon(spline([(.02,-.10,0),(.10,-.34,.06),(.16,-.30,.12),(.10,-.52,.10)],20),np.tile([0,0,1.],(20,1)),.030,.003,'#c8bd98',WB)]
def canopy(R_=22,G_=6,far=0):
    pr=spline([(.02,2.62),(.9,2.56),(1.75,2.28),(2.45,1.76),(2.92,1.05),(3.08,.42),(3.02,.0)],R_);nu=28*G_;A=np.arange(nu)/nu*2*math.pi;P=np.zeros((R_,nu,3));g=np.abs(np.sin(A*14))
    for i,(r,y) in enumerate(pr):
        k=min(1,r/1.5);rr=r*(1+.045*k*(g-.5));yy=y-(1-g)*.10*k*(i/(R_-1))**3+ (0);P[i]=np.c_[np.sin(A)*rr,np.full(nu,0)+yy+.0,np.cos(A)*rr]
    X,F=grid(P,cv=True);o=M(X,F,'#ffffff',CL);N=vnorm(X,o.tri())
    if (N*(X-[0,.5,0])).sum()<0:o.F=[f[::-1] for f in o.F]
    n=noise(X,1.25,6)+.5*noise(X,2.6,7);C=np.where((n>.42)[:,None],lin('#5d6a44'),np.where((n<-.45)[:,None],lin('#8a8259'),lin('#3f4a30')));a=np.arctan2(X[:,0],X[:,2]);seam=np.abs(np.sin(a*14))<.06;o.C=np.clip(C*(1-.22*seam)[:,None],0,1);o.ds=1;L=[o]
    for k in range(0,28,2 if far else 1):
        a=k/28*2*math.pi;q=(1 if math.sin(a+.0)>0 else -1,1 if math.cos(a)>0 else -1);R=(q[0]*.25,-5.55,q[1]*.07);L.append(tube([(math.sin(a)*3.0,.02,math.cos(a)*3.0),((math.sin(a)*3.0+R[0])/2,-2.76,(math.cos(a)*3.0+R[2])/2),R],.014 if far else .0045,3 if far else 4,3 if far else 5,'#b9b294',WB))
    for x in(-1,1):
        for z in(-1,1):
            p=np.array([(x*.25,-5.55,z*.07),(x*.235,-5.9,z*.04),(x*.20,-6.35,z*.01)]);k=ribbon(spline(p,8),np.tile([0,0,1.],(8,1)),.034,.004,'#a39a72',WB);k.ds=1;L.append(k)
    return L
def canopy1():return canopy(9,2,1)
def fallen():
    n=70;u=np.linspace(-1,1,n);P=np.zeros((n,n,3))
    for i,a in enumerate(u):
        for j,b_ in enumerate(u):
            r=math.hypot(a,b_);k=max(abs(a),abs(b_));f=(k/r if r>1e-6 else 1);x,z=a*f,b_*f;q=math.hypot(x,z);P[i,j]=(x*3.0*(1+.12*math.sin(math.atan2(z,x)*3+1)),0,z*2.3*(1+.10*math.sin(math.atan2(z,x)*5)))
    X=P.reshape(-1,3);h=.07+.10*np.abs(noise(X,1.5,3))+.07*np.abs(noise(X,4.,5))+.03*noise(X,11,6);q=np.hypot(X[:,0]/3.0,X[:,2]/2.3);X[:,1]=h*np.clip((1.05-q)*5,0,1)+.01;_,F=grid(P);o=M(X,F,'#ffffff',CL);N=vnorm(X,o.tri())
    if N[:,1].sum()<0:o.F=[f[::-1] for f in o.F]
    k=noise(X,1.25,6)+.5*noise(X,2.6,7);o.C=np.where((k>.42)[:,None],lin('#5d6a44'),np.where((k<-.45)[:,None],lin('#8a8259'),lin('#3f4a30')));L=[o]
    for k in range(14):
        a=-.5+k/13*1.0;L.append(tube([(2.8*math.cos(a),.06,2.1*math.sin(a)),(4.2+.3*math.sin(k*3),.03,.9*math.sin(a*2+k)),(5.6,.03,.25*math.sin(k*2.1))],.005,4,9,'#b9b294',WB))
    return L
def pack_():  # worn: main on the back, reserve across the belly, the straps of the harness. Origin at the breastbone joint, z forward
    W='#a39a72';L=[rbox(.40,.36,.15,.035,'#6d6746',WB,3,.012).tr(None,(0,-.14,-.235)),rbox(.36,.33,.02,.008,'#7a7350',WB).tr(None,(0,-.14,-.318))]
    L+=[rbox(.40,.205,.15,.03,'#6d6746',WB,3,.010).tr(None,(0,-.335,.215)),rbox(.10,.05,.02,.008,'#a93226',PM).tr(None,(.15,-.33,.30)),rbox(.40,.03,.17,.006,W,WB).tr(None,(0,-.335,.215))]
    for s in(1,-1):
        for p in([(s*.10,-.25,.135),(s*.115,-.06,.155),(s*.115,.08,.105),(s*.11,.125,.0),(s*.10,.06,-.10),(s*.09,-.02,-.155)],[(s*.10,-.25,.135),(s*.16,-.42,.12),(s*.17,-.60,.05),(s*.13,-.70,-.06),(s*.10,-.55,-.15),(s*.09,-.32,-.17)]):
            q=spline(p,26);c=np.array([0,-.25,0]);nn=(q-c)*[1,.35,1];nn/=np.linalg.norm(nn,axis=1,keepdims=True);k=ribbon(q,nn,.044,.004,W,WB);k.ds=1;L.append(k)
    k=ribbon(spline([(-.11,-.02,.160),(0,-.02,.172),(.11,-.02,.160)],8),np.tile([0,0,1.],(8,1)),.044,.004,W,WB);k.ds=1;L.append(k);return L
def flak():  # 2 cm Flak 38 on its ground mount; the cradle is separate so that it can be laid
    G_='#6f6a4c';L=[]
    for a in(0,2.094,4.189):
        d=np.array([math.sin(a),0,math.cos(a)]);L+=[tube([d*.15+[0,.30,0],d*.75+[0,.20,0],d*1.25+[0,.05,0]],[.07,.06,.05],10,10,G_),cyl(.16,0,.03,.008,20,G_,PM,'y').tr(None,d*1.28)]
    L+=[cyl(.30,.24,.40,.02,28,G_,PM,'y'),cyl(.20,.40,.62,.02,24,G_,PM,'y')]
    for s in(1,-1):L.append(rbox(.05,.55,.42,.02,G_).tr(None,(s*.26,.86,0)))
    L+=[rbox(.34,.05,.34,.03,'#3c2c20',LE).tr(None,(0,.62,.82)),rbox(.30,.30,.05,.03,'#3c2c20',LE).tr(Rx(.15),(0,.86,1.0)),tube([(0,.45,.1),(0,.48,.5),(0,.60,.82)],.030,8,8,G_)]
    for s in(1,-1):L.append(rbox(.50,.95,.012,.004,G_).tr(Ry(-s*.22),(s*.42,1.08,-.42)))
    return L
def flakg():
    G_='#5e5a42';K='#26241f';return[rbox(.16,.20,.95,.03,G_).tr(None,(0,0,.05)),lathe([(1e-6,.40),(.060,.40),(.060,.95),(.034,1.0),(.026,1.85),(.040,1.87),(.046,2.05),(.030,2.07),(1e-6,2.07)],18,K,BM,'z').tr(Ry(math.pi),(0,0,0)),rbox(.10,.34,.15,.02,K).tr(None,(-.13,.10,-.05)),cyl(.035,-.10,.10,.006,16,K,BM,'x').tr(None,(.16,.17,.05)),rbox(.03,.10,.14,.01,K).tr(None,(-.16,.16,.2)),cyl(.045,-.34,.34,.005,18,G_,PM,'x')]
if __name__=='__main__':
    out={};v={}
    for n,f,occ,lo in(('c47',c47,.8,.25),('prop',prop,0,0),('c47i',c47i,.45,0),('lamp',lamp,0,0),('sline',sline,0,0),('para',canopy,1.2,0),('para1',canopy1,0,0),('paraf',fallen,.3,0),('pack',pack_,.06,.3),('flak',flak,.3,0),('flakg',flakg,.2,0)):
        L=[]
        for a in f():
            d=getattr(a,'ds',0)
            if np.ptp(a.X,0).max()>1.2 and len(a.F)<60 and not d and n!='para1':a=tess(weld(a),.35)
            if d:
                N=vnorm(a.X,a.tri());k=len(a.X);q=M(np.r_[a.X,a.X-N*.004],a.F+[tuple(i+k for i in g[::-1]) for g in a.F],np.r_[a.C,a.C*.62],np.r_[a.m,a.m]);q.N=np.r_[N,-N];a=q
            else:a.N=vnorm(a.X,a.tri())
            L.append(a)
        N=np.concatenate([a.N for a in L]);o=join(L);T=o.tri()
        if occ:b_=bvh(o.X,T.tolist());k=ao(o.X,N,b_,24,occ);o.C=o.C*(.34+.66*k)[:,None]
        out[n]=dict(X=o.X,N=N,C=np.clip(o.C,0,1),m=o.m,T=T)
        if lo:o.N=None;out[n+'1']=dec1(o,N,lo)
        print(n,len(T))
    pack.write('/home/claude/hq/out/drop44.bin',out);np.savez('/home/claude/hq/out/drop44_view.npz',**{f'{a}_{q}':v for a,c in out.items() for q,v in c.items()})
