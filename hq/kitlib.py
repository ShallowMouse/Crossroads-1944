import numpy as np, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
CL,SK,LE,WB,PM,BM,EY,HA,PW,WD=range(10) # cloth skin leather webbing painted-metal bare-metal eye hair paint wood
def lin(h):
    c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
class M: # mesh with per-vertex colour and material
    def __init__(s,X,F,c='#ffffff',m=CL,N=None):
        s.X=np.asarray(X,float);s.F=[tuple(f) for f in F];n=len(s.X);s.C=np.tile(lin(c) if isinstance(c,str) else c,(n,1)) if np.ndim(c)<2 else np.array(c);s.m=np.full(n,m) if np.isscalar(m) else np.array(m);s.W=None;s.D=np.zeros((n,3,3));s.N=N;s.lod=(1,.3,.08)
    def tr(s,R=None,t=(0,0,0)):
        if R is not None:s.X=s.X@np.asarray(R).T
        s.X=s.X+np.array(t);return s
    def w(s,W):s.W=np.tile(W,(len(s.X),1)) if np.ndim(W)==1 else W;return s
    def tri(s):
        o=[]
        for f in s.F:
            for i in range(1,len(f)-1):o.append((f[0],f[i],f[i+1]))
        return np.array(o,int).reshape(-1,3)
def join(l):
    l=[a for a in l if a is not None and len(a.X)];o=M(np.concatenate([a.X for a in l]),[]);k=0;F=[]
    for a in l:F+=[tuple(i+k for i in f) for f in a.F];k+=len(a.X)
    o.F=F;o.C=np.concatenate([a.C for a in l]);o.m=np.concatenate([a.m for a in l]);o.D=np.concatenate([a.D for a in l]);o.W=np.concatenate([a.W for a in l]) if all(a.W is not None for a in l) else None;o.N=None;return o
def Rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def grid(P,cu=False,cv=False,flip=False):
    a,b=P.shape[:2];F=[]
    for i in range(a if cu else a-1):
        for j in range(b if cv else b-1):
            q=(i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+(j+1)%b,i*b+(j+1)%b);F.append(q[::-1] if flip else q)
    return P.reshape(-1,3),F
def rbox(w,h,d,r=.004,c='#888888',m=PM,seg=2,bul=0):
    """box with properly rounded edges; bul puffs the big faces out"""
    H=np.array([w,h,d])/2;r=min(r,*(H*.98));ax=[]
    for k in range(3):
        e=[-H[k]+r*(1-math.cos(math.pi/2*i/seg)) for i in range(seg+1)];mid=np.linspace(-H[k]+r,H[k]-r,3+(4 if bul else 0))[1:-1];ax.append(np.unique(np.round(np.r_[e,mid,[-x for x in e]],7)))
    X=[];F=[]
    for k in range(3):
        u,v=(k+1)%3,(k+2)%3
        for s in(-1,1):
            P=np.zeros((len(ax[u]),len(ax[v]),3));P[...,u]=ax[u][:,None];P[...,v]=ax[v][None];P[...,k]=s*H[k];x,f=grid(P,flip=s<0);n=sum(map(len,X));X.append(x);F+=[tuple(i+n for i in q) for q in f]
    X=np.concatenate(X);I=np.clip(X,-(H-r),H-r);d_=X-I;l=np.linalg.norm(d_,axis=1,keepdims=True);X=I+d_/np.maximum(l,1e-9)*r
    if bul:
        q=X/H;X[:,2]+=np.sign(q[:,2])*bul*np.clip(1-q[:,0]**2,0,1)*np.clip(1-q[:,1]**2,0,1)*(abs(q[:,2])>.5)
    return weld(M(X,F,c,m))
def weld(o,e=1e-5):
    k=np.round(o.X/e).astype(np.int64);u,i,v=np.unique(k,axis=0,return_index=True,return_inverse=True);v=v.ravel();o2=M(o.X[i],[],o.C[i],o.m[i]);o2.D=o.D[i];o2.W=None if o.W is None else o.W[i];F=[]
    for f in o.F:
        g=[]
        for a in f:
            if v[a] not in g:g.append(v[a])
        if len(g)>2:F.append(tuple(g))
    o2.F=F;o2.lod=o.lod;return o2
def lathe(pr,n=32,c='#888888',m=PM,axis='z'):
    """profile [(r,h),...] turned about an axis"""
    P=np.zeros((len(pr),n,3));t=np.arange(n)/n*2*math.pi
    for i,(r,h) in enumerate(pr):P[i,:,0]=np.cos(t)*r;P[i,:,1]=np.sin(t)*r;P[i,:,2]=h
    X,F=grid(P,cv=True);o=M(X,F,c,m)
    if axis=='y':o.X=o.X[:,[1,2,0]]
    if axis=='x':o.X=o.X[:,[2,0,1]]
    return o
def cyl(r,h0,h1,b=.001,n=24,c='#888888',m=PM,axis='z',r2=None):
    r2=r if r2 is None else r2;b=min(b,abs(h1-h0)*.45,r*.5,r2*.5);return lathe([(1e-6,h0),(r-b,h0),(r-b*.3,h0+b*.3),(r,h0+b),(r2,h1-b),(r2-b*.3,h1-b*.3),(r2-b,h1),(1e-6,h1)],n,c,m,axis)
def pipe(r0,r1,h0,h1,n=24,**k): # hollow
    b=min(.0008,(r1-r0)*.4);return lathe([(r0,h0),(r0+b,h0),(r1-b,h0),(r1,h0+b),(r1,h1-b),(r1-b,h1),(r0+b,h1),(r0,h1-b),(r0,h0)],n,**k)
def spline(p,n):
    p=np.array(p,float);t=np.linspace(0,len(p)-1,n);i=np.clip(t.astype(int),0,len(p)-2);f=(t-i)[:,None];g=lambda k:p[np.clip(k,0,len(p)-1)];a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def tube(p,r,n=10,k=None,c='#888888',m=PM,up=(0,1,0)):
    P=spline(p,k or len(p)*6);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);r=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r));u=np.array(up,float);R=[]
    for t,q,a in zip(T,P,r):
        x=np.cross(t,u);
        if np.linalg.norm(x)<1e-4:x=np.cross(t,(1,0,0))
        x/=np.linalg.norm(x);u=np.cross(x,t);an=np.arange(n)/n*2*math.pi;R.append(q+a*(np.cos(an)[:,None]*x+np.sin(an)[:,None]*u))
    X,F=grid(np.array(R),cv=True);o=M(X,F,c,m);k0=len(X)-n;o.F+=[tuple(range(n))[::-1],tuple(k0+i for i in range(n))];return o
def ribbon(P,Nn,wd,th,c,m=WB,n=5):
    """strap along points P lying on a surface with outward normals"""
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);S=np.cross(T,Nn);S/=np.linalg.norm(S,axis=1,keepdims=True);wd=np.broadcast_to(wd,(len(P),))
    pr=[(-.5,-.3),(-.5,.7),(-.46,1),(0,1.12),(.46,1),(.5,.7),(.5,-.3)];R=np.stack([P+S*(a*wd)[:,None]+Nn*b*th for a,b in pr],1);X,F=grid(R);return M(X,F,c,m)
def bvh(X,F):return BVHTree.FromPolygons([tuple(x) for x in X],[tuple(int(i) for i in f) for f in F])
def hit(b,o,d):
    d=np.array(d,float);d/=np.linalg.norm(d);r=b.ray_cast(Vector(o),Vector(d));return (np.array(r[0]),np.array(r[1])) if r[0] is not None else None
def vnorm(X,T):
    n=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);N=np.zeros_like(X)
    for k in range(3):np.add.at(N,T[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def extrude(poly,z0,z1,b=.002,c='#888888',m=PM):
    """flat outline (x,y) counter-clockwise -> bevelled solid between z0 and z1"""
    from mathutils.geometry import tessellate_polygon
    p=np.array(poly,float);a=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
    if a<0:p=p[::-1]
    e=np.roll(p,-1,0)-p;n=np.stack([e[:,1],-e[:,0]],1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);v=n+np.roll(n,1,0);v/=np.maximum((v*n).sum(1,keepdims=True),.35)
    L=[(b,z0),(b*.3,z0+b*.3),(0,z0+b),(0,z1-b),(b*.3,z1-b*.3),(b,z1)];P=np.stack([np.c_[p-v*i,np.full(len(p),z)] for i,z in L]);X,F=grid(P,cv=True,flip=True);F=[f[::-1] for f in F];T=tessellate_polygon([[Vector((x,y,0)) for x,y in P[0,:,:2]]]);k=(len(L)-1)*len(p)
    q=P[0,:,:2]
    for t in T:
        a_=q[t[1]]-q[t[0]];b_=q[t[2]]-q[t[0]];s=a_[0]*b_[1]-a_[1]*b_[0];t=t if s>0 else t[::-1];F+=[(t[2],t[1],t[0]),(t[0]+k,t[1]+k,t[2]+k)]
    return M(X,F,c,m)
def ao(X,N,b,n=40,dist=.5,seed=1):
    g=np.random.default_rng(seed);d=g.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);o=np.ones(len(X))
    for i,(x,m) in enumerate(zip(X,N)):
        s=0.;w=0.;p=Vector(x+m*.0025)
        for q in d:
            k=float(q@m)
            if k<0:q=-q;k=-k
            w+=k;r=b.ray_cast(p,Vector(q),dist)
            if r[0] is None:s+=k
            else:s+=k*min(1,r[3]/dist)**.7*.8
        o[i]=s/max(w,1e-6)
    return o

def tess(o,L):
    """split long edges so shading and occlusion have somewhere to live"""
    X=o.X;C=o.C;m=o.m;T=o.tri()
    for _ in range(9):
        E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();ln=np.linalg.norm(X[u[:,0]]-X[u[:,1]],axis=1);mk=ln>L
        if not mk.any():break
        n=len(X);idx=np.full(len(u),-1);idx[mk]=n+np.arange(mk.sum());a,b=u[mk].T;X=np.r_[X,(X[a]+X[b])/2];C=np.r_[C,(C[a]+C[b])/2];m=np.r_[m,m[a]];k=len(T);e=idx[inv].reshape(3,k).T;R=[]
        for (p,q,r),(x,y,z) in zip(T,e):
            s=(x>=0)+(y>=0)+(z>=0)
            if s==0:R.append((p,q,r))
            elif s==3:R+=[(p,x,z),(x,q,y),(z,y,r),(x,y,z)]
            else:
                while x<0 or (s==2 and z>=0):p,q,r,x,y,z=q,r,p,y,z,x
                if s==1:R+=[(p,x,r),(x,q,r)]
                else:R+=[(x,q,y),(p,x,y),(p,y,r)]
        T=np.array(R)
    r=M(X,T.tolist(),C,m);r.lod=o.lod;return r
