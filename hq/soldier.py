import os
import sys;sys.path.insert(0,'/home/claude/hq')
import bpy,numpy as np,math,human
from mathutils.kdtree import KDTree
from kitlib import *
from human import PARTS
import pack
P=PARTS.index;ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(4)
def noise(X,s,seed=0):
    r=np.random.default_rng(seed);v=np.zeros(len(X))
    for k in range(10):d=r.normal(size=3)*s;v+=np.sin(X@d+r.random()*7)*np.sin(X@(r.normal(size=3)*s)+r.random()*7)
    return v/10**.5
def one(*k):
    w=np.zeros(len(PARTS))
    for n,a in k:w[P(n)]=a
    return w
TOR,HIP=one(('torso',1)),one(('hips',1))
def subdiv(X,F,extra):
    """one Catmull-Clark level, carrying extra per-vertex arrays"""
    bpy.ops.wm.read_factory_settings(use_empty=True);out=[]
    def go(x):
        me=bpy.data.meshes.new('a');me.from_pydata(x.tolist(),[],F);o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('s','SUBSURF');m.levels=1;d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d).to_mesh();a=np.empty(len(e.vertices)*3,'f4');e.vertices.foreach_get('co',a);f=[tuple(p.vertices) for p in e.polygons];o.evaluated_get(d).to_mesh_clear() if 0 else None;bpy.data.objects.remove(o);return a.reshape(-1,3).astype(float),f
    x,f=go(X)
    for e in extra:
        k=e.shape[1];q=np.zeros((len(x),0))
        for i in range(0,k,3):
            c=e[:,i:i+3];pad=3-c.shape[1];q=np.c_[q,go(np.c_[c,np.zeros((len(c),pad))])[0][:,:c.shape[1]]]
        out.append(q)
    return x,f,out
# twenty to thirty years old, short of sleep, no spare flesh: jaw, cheekbones, lids and brow
LR=lambda n,w:[(n%'l',w),(n%'r',w)]
FACE=[] if os.environ.get('WHO','soldier')!='soldier' else [('chin/chin-prominent-incr',.35),('chin/chin-width-incr',.38),('chin/chin-bones-incr',.35),('head/head-age-incr',.26),('eyebrows/eyebrows-trans-down',.35),('eyebrows/eyebrows-trans-forward',.35),('mouth/mouth-scale-vert-decr',.25),('mouth/mouth-angles-down',.15),('nose/nose-hump-incr',.15),('neck/neck-scale-horiz-incr',.2),*LR('cheek/%s-cheek-volume-decr',.45),*LR('cheek/%s-cheek-bones-incr',.35),*LR('eyes/%s-eye-scale-decr',.35),*LR('eyes/%s-eye-bag-incr',.35),*LR('eyes/%s-eye-height2-decr',.25)]
A=human.build(FACE);V,F,FU,G,UV,W,ok,V0,C0=A
YOUNG=[(n,w*.25) for n,w in FACE]+[('head/head-oval',.55),('head/head-fat-incr',.28),*LR('cheek/%s-cheek-volume-incr',.55),*LR('eyes/%s-eye-scale-incr',.2),('nose/nose-base-up',.3),('nose/nose-scale-vert-decr',.25),('mouth/mouth-scale-vert-incr',.2)]
WORN=[*FACE,('head/head-square',.45),('nose/nose-hump-incr',.45),('head/head-age-incr',.38),('eyebrows/eyebrows-trans-down',.25),('mouth/mouth-laugh-lines-in',.5),('mouth/mouth-angles-down',.25),*LR('cheek/%s-cheek-volume-decr',.40),*LR('cheek/%s-cheek-inner-decr',.35),*LR('eyes/%s-eye-bag-incr',.5),*LR('eyes/%s-eye-push2-in',.3)]
if not FACE:YOUNG,WORN=[('head/head-oval',.6),('head/head-fat-incr',.35),('nose/nose-base-up',.4),('nose/nose-compression-uncompress',.5)],[('head/head-square',.7),('nose/nose-hump-incr',.6),('head/head-age-incr',.35),('eyebrows/eyebrows-trans-down',.5)]
VAR=[human.build(WORN)[0],human.build(YOUNG)[0]]
OPEN=V+0;_t=np.zeros_like(V);human.target(_t,'expression/units/caucasian/mouth-open',1);human.target(_t,'expression/units/caucasian/eyebrows-left-inner-up',.6);human.target(_t,'expression/units/caucasian/eyebrows-right-inner-up',.6)
DL=np.stack([VAR[0]-V,VAR[1]-V,_t*.1],1)
HM=human.gframes()['head'];HI=np.linalg.inv(HM);loc=lambda X:X@HI[:3,:3].T+HI[:3,3]
body=[f for f,g in zip(F,G) if g=='body']
def pick(mask,faces=body):
    fs=[f for f in faces if all(mask[i] for i in f)];u=sorted({i for f in fs for i in f});r={a:b for b,a in enumerate(u)};return np.array(u),[tuple(r[i] for i in f) for f in fs]
SKIN=lin('#b98a70')
def head(hair):
    u,f=pick((W[:,P('head')]>.05)&(V[:,1]>1.485)|(V[:,1]>1.52));X,f,(D,w)=subdiv(V[u],f,[DL[u].reshape(len(u),9),W[u]]);L=loc(X);x,y,z=abs(L[:,0]),L[:,1],L[:,2];o=M(X,f,m=SK);o.D=D.reshape(-1,3,3);w=np.clip(w,0,1);o.W=w/w.sum(1,keepdims=True)
    g=lambda a,b,s,t,v=x,u_=y:np.exp(-((v-a)/s)**2-((u_-b)/t)**2);fr=ss(.03,.07,z)
    c=np.tile(SKIN,(len(X),1))*(1+.10*noise(X,60,1)+.07*noise(X,190,2))[:,None]
    mix=lambda col,k:c+(lin(col)-c)*np.clip(k,0,1)[:,None]
    c=mix('#b06f5c',fr*.45*(g(.045,-.022,.022,.018)+g(0,-.028,.014,.016)+.6*g(.075,-.01,.02,.03)))      # cheeks, nose, ears
    c=mix('#75594d',(0 if os.environ.get('WHO')=='woman' else 1)*fr*.52*ss(-.026,-.056,y)*(.92+.12*noise(X,500,3)))                                 # stubble
    c=mix('#83736b',(0 if os.environ.get('WHO')=='woman' else 1)*.20*ss(.09,.0,z)*ss(-.04,-.09,y))
    lipw=.0265*(1-.0*y);k=ss(1.1,.75,np.hypot(x/lipw,(y+.0592)/(.0098-.0045*(x/lipw)**2)))*fr;c=mix('#96574b',.62*k)
    c=mix('#5b3a30',.8*fr*np.exp(-((y+.0590)/.0016)**2)*ss(.027,.022,x))
    c=mix('#8a5a4c',.45*fr*g(.030,.000,.017,.007));c=mix('#6f4638',.55*fr*g(.030,.0225,.017,.0030))
    c=mix(hair,.88*fr*ss(.22,.6,g(.030,.0335+.0*x,.0165,.0042,x,y+.10*abs(x-.036)*(x>.036)))*(.8+.35*noise(X,700,5)))
    c=mix('#a87a62',.0*x)
    h=np.maximum(ss(.070,.082,y+.10*(x>.05)*(x-.05)),ss(.034,.008,z)*ss(-.040,-.018,y)*1.)*(1-g(.082,.0,.016,.034)*(z<.045)*(z>-.03));h=np.where((z>.02)&(x>.05)&(y<.07),h*ss(.032,.012,z+.0*y),h)
    c=mix(hair,h*(.92+.1*noise(X,400,6)));o.m=np.where(h>.55,HA,SK);N=vnorm(X,o.tri());o.X=X+N*(.0035*h*(1+.35*noise(X,240,7)))[:,None];o.C=np.clip(c,0,1);o.lod=(1,.32,.10);R=[o]
    for s,n in((1,'l'),(-1,'r')):
        q=[i for i in range(len(V)) if 0] or sorted({i for f_,g_ in zip(F,G) if g_==f'helper-{n}-eye' for i in f_});e=V[q];ce=(e.min(0)+e.max(0))/2;r=(e.max(0)-e.min(0))[0]/2
        pr=[0,.09,.155,.175,.24,.33,.395,.43,.6,.9,1.3,1.8];X=[];C=[]
        for a in pr:
            for j in range(20):
                t=j/20*2*math.pi;X.append(ce+r*np.array([math.sin(a)*math.cos(t),math.sin(a)*math.sin(t),math.cos(a)*(1+(.035*max(0,1-(a/.45)**2)))]));C.append(lin('#060505') if a<.16 else lin('#1e2529') if a>.38 and a<.44 else lin('#46565e')*(.75+.5*((j*7)%5)/5) if a<.4 else lin('#c9bfb4') if a<.8 else lin('#b08a80'))
        x_,f_=grid(np.array(X).reshape(len(pr),20,3),cv=True);k=M(x_,f_,np.array(C),EY).w(one(('head',1)));k.D[:]=DL[q].mean(0);k.D[:,2]*=.0;k.lod=(1,.5,.0);R.append(k)
    for g_,c_ in(('helper-upper-teeth','#b8ad97'),('helper-lower-teeth','#a99e88'),('helper-tongue','#7d3f3a')):
        u,f=pick(np.ones(len(V),bool),[f for f,h in zip(F,G) if h==g_]);k=M(V[u],f,c_,EY).w(one(('head',1)));k.D=DL[u].copy()
        if g_!='helper-upper-teeth' :k.D[:,2]=np.where(True,k.D[:,2],0)
        else:k.D[:,2]*=0
        k.lod=(1,0,0);R.append(k)
    b_=bvh(R[0].X,R[0].F);h_=hit(b_,np.array([.013,HM[1,3]-.0592,.4]),np.array([0,0,-1.]))
    if h_ and os.environ.get('WHO','soldier')=='soldier':
        p0=h_[0]-[0,0,.006];d_=np.array([.22,-.20,1.]);d_/=np.linalg.norm(d_)
        for a_,b2,c_,r_ in((0,.058,'#d8d2c0',.0038),(.058,.0625,'#8b877f',.0036),(.0610,.0640,'#ff4a10',.0031)):
            k=tube([p0+d_*t for t in np.linspace(a_,b2,4)],r_,8,None,c_,PW);N_=vnorm(k.X,k.tri());k.w(one(('head',1)));k.lod=(1,.5,0);k.grp=12;R.append(k)
    return R
def hands():
    R=[]
    for s in'01':
        u,f=pick((W[:,P('hand'+s)]+W[:,P('farm'+s)]>.6)&(human_arm(V,s)>.90));o=M(V[u],f,m=SK);x=o.X;c=np.tile(lin('#ad7d64'),(len(x),1))*(1+.16*noise(x,90,8)+.10*noise(x,300,9))[:,None];o.C=np.clip(c,0,1);o.W=W[u];o.lod=(1,.4,.12);R.append(o)
    return R
J=human.J
def human_arm(X,q):a,b=J['el'+q],J['ha'+q];d=b-a;return((X-a)@d)/(d@d)
def cloth(n,c,cut=None,shrink=0,lod=(.34,.07,.018)):
    d=np.load(f'out/{n}.npz');X=d['X'].copy();f=[tuple(a) for a in d['F']];w=d['W']
    o=M(X,f,m=CL);N=vnorm(X,o.tri())
    if cut:k=ss(cut-.03,cut+.03,X[:,1]);X-=N*(k*shrink)[:,None]
    if n in('ust','det'):
        L_=w[:,P('thigh0')]+w[:,P('shin0')]>w[:,P('thigh1')]+w[:,P('shin1')];f=[a for a in f if not(len({bool(L_[i]) for i in a})>1 and min(X[i,1] for i in a)<.74)];o.F=f
        top=.262 if n=='ust' else .345
        for q in'01':
            a,b=J['ft'+q],J['kn'+q];t=((X[:,1]-a[1])/(b[1]-a[1]))[:,None];ax=a+(b-a)*t;ax[:,2]-=.010;d_=(X-ax)*[1,0,1];rr=np.linalg.norm(d_,axis=1);side=L_==(q=='0');want=.055+.075*ss(top-.015,top+.085,X[:,1]);k=side&(X[:,1]<top+.085)&(rr>want);X[k]=(ax+d_/np.maximum(rr,1e-6)[:,None]*want[:,None])[k]*[1,0,1]+X[k]*[0,1,0]
    o.X=X;o.N=vnorm(X,o.tri());o.W=w;o.C=np.clip(np.tile(lin(c),(len(X),1))*(1+.10*noise(X,22,3)+.05*noise(X,80,4))[:,None],0,1);
    y=X[:,1];md=np.zeros(len(X))
    if n in('ust','det'):md=.55*ss(.62,.24,y+.10*noise(X,16,5))+.35*np.exp(-((y-.50)/.09)**2)*ss(.0,.10,X[:,2])
    else:
        for q in'01':t=human_arm(X,q);md+=.40*(w[:,P('farm'+q)]+w[:,P('uarm'+q)]>.5)*np.exp(-((t-.05)/.35)**2)*ss(.02,-.06,X[:,2]-J['el'+q][2])
        md+=.28*ss(.95,.72,y)
    md=np.clip(md*(1+.5*noise(X,26,7)),0,.8);o.C=np.clip(o.C*(1-md[:,None])+lin('#5d4e39')*md[:,None],0,1);o.lod=lod;return o
def skirtw(o,k=.5): # the skirt of a jacket follows the thighs a little
    X=o.X;y=ss(.95,.78,X[:,1]);
    for s,q in((1,'0'),(-1,'1')):
        a=y*k*ss(-.02,.06,X[:,0]*s);o.W[:,P('thigh'+q)]+=a
    o.W/=o.W.sum(1,keepdims=True)
def surf(b,o,n,off=0):
    h=hit(b,np.array(o)+np.array(n)*.25,-np.array(n));
    if h is None:
        q=b.find_nearest(Vector(o));m=np.array(q[1]);h=(np.array(q[0]),m if m@np.array(n)>0 else -m)
    return (h[0]+h[1]*off,h[1])
def near(kd,g,X):
    return np.array([g.W[kd.find(Vector(x))[1]] for x in X])
def patch(b,kd,g,c,n,u,w,h,th,col,m=CL,bul=.004,nu=13,nv=13,round_=.10,flap=0,rot=0,axis=None,sm=5):
    n=np.array(n,float);n/=np.linalg.norm(n);u=np.array(u,float);u-=n*(u@n);u/=np.linalg.norm(u);v=np.cross(n,u)
    if rot:u,v=u*math.cos(rot)+v*math.sin(rot),v*math.cos(rot)-u*math.sin(rot)
    def layer(cx,cy,w,h,th,bul,nu,nv,lift=0):
        t=np.r_[-1,-1,-1,np.linspace(-.97,.97,nu),1,1,1];q=np.r_[-1,-1,-1,np.linspace(-.97,.97,nv),1,1,1];E=lambda k,n_:-.5 if k in(0,n_-1) else .25 if k in(1,n_-2) else .85 if k in(2,n_-3) else 1.
        Q=np.zeros((len(t),len(q),3));S=np.zeros_like(Q);NN=np.zeros_like(Q)
        if axis is not None:
            A,B=np.array(axis[0],float),np.array(axis[1],float);ad=(B-A)/np.linalg.norm(B-A);c0=np.array(c)-A;c0=c0-ad*(c0@ad);n0=n-ad*(n@ad);n0/=np.linalg.norm(n0);t0=np.cross(ad,n0);t0*=np.sign(t0@u) or 1;v0=ad*(np.sign(ad@v) or 1);y0=(np.array(c)-A)@ad
            h0=hit(b,A+ad*y0+n0*.30,-n0);R0=np.linalg.norm(h0[0]-A-ad*y0) if h0 else .08
        G_=np.full(S.shape[:2],np.nan);O_=np.zeros_like(S)
        for i,a in enumerate(t):
            for j,d in enumerate(q):
                k=1-round_*max(0,abs(a)+abs(d)-1.55)
                if axis is None:o_=np.array(c)+u*(cx+a*w/2*k)+v*(cy+d*h/2*k);dr=n
                else:an=(cx+a*w/2*k)/R0;dr=n0*math.cos(an)+t0*math.sin(an);o_=A+ad*y0+v0*(cy+d*h/2*k)
                h_=hit(b,o_+dr*.30,-dr);O_[i,j]=o_;NN[i,j]=dr
                if h_:G_[i,j]=(h_[0]-o_)@dr
        from scipy.ndimage import median_filter,gaussian_filter
        gq=G_[2:-2,2:-2];ok=np.isfinite(gq);md=np.median(gq[ok]);ok&=abs(gq-md)<(.05 if axis is None else R0*.40)
        ii,jj=np.nonzero(ok);A2=lambda x_,y_:np.c_[np.ones(len(x_)),x_,y_,x_*x_,y_*y_,x_*y_];xs=ii/gq.shape[0]-.5;ys=jj/gq.shape[1]-.5;cf=np.linalg.lstsq(A2(xs,ys),gq[ok],rcond=None)[0]
        I_,J2=np.meshgrid(np.arange(gq.shape[0]),np.arange(gq.shape[1]),indexing='ij');fit=(A2(I_.ravel()/gq.shape[0]-.5,J2.ravel()/gq.shape[1]-.5)@cf).reshape(gq.shape);ok&=abs(np.where(np.isfinite(gq),gq,0)-fit)<.022
        g1=np.where(ok,gq,fit);g2=gaussian_filter(median_filter(g1,5 if min(gq.shape)>6 else 3,mode='nearest'),1.1,mode='nearest');g2=g2+np.clip(g1-g2,0,.0045);g2=g2+np.clip(gaussian_filter(np.clip(g1-g2,0,.01),1.0),0,.006)
        S[2:-2,2:-2]=O_[2:-2,2:-2]+NN[2:-2,2:-2]*g2[...,None];
        for z_ in(NN,):
            pass
        for e0,e1 in((0,2),(1,2),(-1,-3),(-2,-3)):S[e0]=S[e1];
        for e0,e1 in((0,2),(1,2),(-1,-3),(-2,-3)):S[:,e0]=S[:,e1]
        if axis is None:
            Nm=np.zeros_like(S);Nm[:]=n;gu=np.gradient(S[2:-2,2:-2],axis=0);gv=np.gradient(S[2:-2,2:-2],axis=1);g3=np.cross(gu,gv);g3/=np.maximum(np.linalg.norm(g3,axis=2,keepdims=True),1e-9);g3*=np.sign((g3*n).sum(2,keepdims=True));Nm[2:-2,2:-2]=g3
            for e0,e1 in((0,2),(1,2),(-1,-3),(-2,-3)):Nm[e0]=Nm[e1]
            for e0,e1 in((0,2),(1,2),(-1,-3),(-2,-3)):Nm[:,e0]=Nm[:,e1]
            NN=Nm
        for i,a in enumerate(t):
            for j,d in enumerate(q):
                s,nn=S[i,j],NN[i,j];e=min(E(i,len(t)),E(j,len(q)));Q[i,j]=s+nn*(th*e+lift*(e>.2)+bul*max(0,1-a*a)*max(0,1-d*d))
        X,f=grid(Q);o=M(X,f,col,m);o.W=near(kd,g,X);return o
    R=[layer(0,0,w,h,th,bul,nu,nv)]
    if flap:R.append(layer(0,h/2-flap/2+.004,w*1.04,flap,th*.9,.001,nu,5,lift=th+bul*.45))
    for o in R:o.C=np.clip(o.C*(1+.10*noise(o.X,60,5))[:,None],0,1);o.lod=(1,.3,.1)
    return R
def snap(p,n,r=.006,c='#6d6446',m=BM):
    o=lathe([(1e-6,.0035),(r*.5,.0033),(r*.85,.0022),(r,0),(r,-.002)],12,c,m);n=np.array(n)/np.linalg.norm(n);x=np.cross((0,1,0),n);x/=np.linalg.norm(x);o.X=o.X@np.stack([x,np.cross(n,x),n])+p;o.lod=(1,0,0);return o
def ring(b,y,wd,th,c,m,tilt=0,n=96,cen=(0,0,.01),off=.003,sm=5):
    a=np.arange(n)/n*2*math.pi;R=[];
    for t in a:
        d=np.array([math.sin(t),0,math.cos(t)]);h=hit(b,np.array(cen)*[1,0,1]+[0,y,0]+d*.6,-d);R.append(np.linalg.norm((h[0]-np.array(cen)*[1,0,1]-[0,y,0])) if h else .16)
    R=np.array(R);mx=np.max([np.roll(R,k) for k in range(-2,3)],0);R=mx
    for _ in range(sm):R=(np.roll(R,1)+2*R+np.roll(R,-1))/4
    R+=off;Q=np.stack([np.sin(a)*R+cen[0],np.full(n,y)+tilt*np.cos(a),np.cos(a)*R+cen[2]],1);T=np.roll(Q,-1,0)-np.roll(Q,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.cross(T,np.tile((0,1.,0),(n,1)))*-1;N/=np.linalg.norm(N,axis=1,keepdims=True);N*=np.sign((N*(Q-[cen[0],y,cen[2]])).sum(1,keepdims=True))
    pr=[(-.5,-.2),(-.5,.8),(-.47,1),(0,1.05),(.47,1),(.5,.8),(.5,-.2)];X,f=grid(np.stack([Q+[0,1,0]*np.array(p_)*wd+N*q_*th for p_,q_ in pr],1),cu=True);o=M(X,f,c,m);fl=(vnorm(X,o.tri())*np.repeat(N,len(pr),0)).sum()
    if fl<0:o.F=[f_[::-1] for f_ in o.F]
    at=lambda ang:(lambda i:(Q[i],N[i]))(int(round(ang/(2*math.pi)*n))%n)
    return o,at
def place(o,p,n,lift=0,up=(0,1,0),spin=0):
    n=np.array(n,float);n/=np.linalg.norm(n);x=np.cross(up,n);x/=np.linalg.norm(x);y=np.cross(n,x);o.X=(o.X@Rz(spin).T)@np.stack([x,y,n])+np.array(p)+n*lift;return o
def strap(b,pts,wd,th,c,m=WB,off=.003,n=46,ax=(0,0,.0)):
    Q=spline(pts,n);X=[];N=[]
    for q in Q:
        d=np.array([q[0]*.5,0,q[2]-ax[2]]) if abs(q[1]-1.5)>.045 or 1 else None
        d=d/np.linalg.norm(d);up=ss(1.40,1.47,np.array([q[1]]))[0];d=d*(1-up)+np.array([0,1,0])*up;d/=np.linalg.norm(d);h=hit(b,q+d*.2,-d);X.append(h[0]+d*off if h else q);N.append(d)
    X=np.array(X);N=np.array(N)
    for _ in range(4):X[1:-1]=(X[:-2]+2*X[1:-1]+X[2:])/4;N[1:-1]=N[:-2]+2*N[1:-1]+N[2:];N/=np.linalg.norm(N,axis=1,keepdims=True)
    o=ribbon(X,N,wd,th,c,m);T=vnorm(o.X,o.tri())
    if (T*np.repeat(N,7,0)).sum()<0:o.F=[f[::-1] for f in o.F]
    y=o.X[:,1];h_=ss(1.12,1.0,y);o.W=TOR*(1-h_[:,None])+HIP*h_[:,None];o.lod=(1,.35,.0);return o
def boots(top,col,lace,rows=52):
    R=[]
    for s,q in((1,'0'),(-1,'1')):
        a=J['ft'+q];x0=a[0];ang=s*.16;rg=[]
        kn=J['kn'+q];cx=lambda y:x0+(kn[0]-x0)*(y-a[1])/(kn[1]-a[1])
        for y,rx,rf,rb,cz in((top,.061,.064,.068,-.012),(top-.006,.0625,.065,.069,-.012),(top-.05,.058,.061,.066,-.012),(.17,.051,.056,.060,-.008),(.12,.0455,.054,.054,-.004),(.085,.043,.056,.050,.000),(.055,.0425,.062,.052,.002)):
            rg.append(((cx(y),y,cz),0,rx,rf,rb))
        rg+=[((x0,.030,.008),.35,.0425,.066,.066),((x0,.006,.026),.80,.0430,.054,.094),((x0,-.012,.058),1.22,.0445,.046,.088),((x0,-.020,.092),1.45,.0485,.040,.046),((x0,-.026,.124),1.55,.0495,.035,.040),((x0,-.030,.150),1.57,.0465,.031,.036),((x0,-.034,.172),1.57,.039,.026,.031),((x0,-.038,.186),1.57,.027,.018,.024),((x0,-.040,.191),1.57,.006,.004,.006)]
        n=30;Q=np.zeros((len(rg),n,3))
        for i,(c,t,rx,rf,rb) in enumerate(rg):
            for j in range(n):
                th=j/n*2*math.pi;u=math.cos(th);v=math.sin(th);e=.86;u=math.copysign(abs(u)**e,u);v=math.copysign(abs(v)**e,v);r=rf if v>0 else rb;Q[i,j]=np.array(c)+[u*rx,v*r*math.sin(t),v*r*math.cos(t)]
        # refine along the length
        k=rows;q2=np.stack([spline(Q[:,j],k) for j in range(n)],1);q2[...,1]=np.maximum(q2[...,1],-.060);X,f=grid(q2,cv=True,flip=True);
        o=M(X,f,col,LE);y=X[:,1];z=X[:,2]-a[2]
        cr=np.exp(-((y-.075)/.022)**2)*.0028*np.sin(y*330+z*60)+np.exp(-((z-.10)/.016)**2)*.0016*np.sin(z*520)*(y>-.04)
        N=vnorm(X,o.tri());cs=((X-X.mean(0))*N).sum()
        if cs<0:o.F=[g[::-1] for g in o.F];N=-N
        cap=.0016*(z>.138)*(y>-.055);o.X=X+N*(cr+cap+.0007*noise(X,90,3))[:,None];o.C=np.clip(o.C*(1+.18*noise(X,45,2)+.10*noise(X,160,3))[:,None]*(1-.35*ss(.0,-.06,y))[:,None],0,1);md=np.clip(ss(.10,-.05,y+.05*noise(X,38,6))*.75+.25*ss(.3,1.2,noise(X,30,8)),0,.85);o.C=o.C*(1-md[:,None])+lin('#6b5b43')*(.8+.2*noise(X,120,9))[:,None]*md[:,None];o.C=np.clip(o.C,0,1);pr=[o]
        from scipy.spatial import ConvexHull
        foot=o.X[(o.X[:,1]<-.022)][:,[0,2]];hu=foot[ConvexHull(foot).vertices];ce=hu.mean(0);hu=ce+(hu-ce)*(1+.0030/np.linalg.norm(hu-ce,axis=1,keepdims=True));dn=np.r_[hu,hu[:1]];L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(dn,axis=0),axis=1))];hu=np.stack([np.interp(np.linspace(0,L_[-1],41)[:-1],L_,dn[:,k_]) for k_ in(0,1)],1)
        zb=hu[:,1].min();wl=a[2]+.050;hu[:,0]=x0+(hu[:,0]-x0)*(1-.15*np.exp(-((hu[:,1]-wl)/.030)**2))
        def slab(pl,y0,y1,c_,bv=.0015):
            k_=extrude([(float(x_),float(z_)) for x_,z_ in pl],0,y1-y0,bv,c_,LE);X_=k_.X;k_.X=np.c_[X_[:,0],X_[:,2]+y0,X_[:,1]];N_=vnorm(k_.X,k_.tri())
            if ((k_.X-k_.X.mean(0))*N_).sum()<0:k_.F=[g[::-1] for g in k_.F]
            return k_
        so=slab(hu,-.0735,-.0560,'#241a13');hl=hu.copy();hl[:,1]=np.minimum(hl[:,1],zb+.078);he=slab(hl[np.r_[True,np.linalg.norm(np.diff(hl,axis=0),axis=1)>1e-6]],-.0865,-.0730,'#17120f');pr+=[so,he]
        if lace:
            b=bvh(o.X,o.F)
            for i in range(9):
                yy=.05+i*(top-.075)/8.5
                for sg in(1,-1):
                    pts=[]
                    for t in np.linspace(-1,1,9):
                        h=hit(b,(cx(yy)+t*.019,yy+sg*t*.009,.3),(0,-.25 if yy<.09 else 0,-1));
                        if h:pts.append(h[0]+h[1]*(.0030 if sg>0 else .0018))
                    if len(pts)>6:
                        k=tube(pts,.0016,6,12,'#1b120c',LE);k.lod=(1,0,0);pr.append(k)
        for k in pr:
            c=np.array([x0,0,a[2]]);k.X=(k.X-c)@Ry(ang).T+c;y=k.X[:,1];w=ss(.03,.10,y);k.W=one(('boot'+q,1))*(1-w[:,None])+one(('shin'+q,1))*w[:,None]
        for k in pr[:3]:k.lod=(1,.35,.10)
        R+=pr
    return R
def collar(col,h,fold,gap,nb,tilt=.0):
    cen=np.array([0,1.52,-.012]);a=np.linspace(gap,2*math.pi-gap,46);R=[]
    for t in a:
        d=np.array([math.sin(t),0,math.cos(t)]);r=[]
        for y in(1.535,1.548):
            q=hit(nb,cen*[1,0,1]+[0,y+.010*math.cos(t)*-1.6,0]+d*.4,-d);r.append(np.linalg.norm((q[0]-cen)*[1,0,1]) if q else .07)
        r0=max(r)+.020;yb=1.522-.034*math.cos(t);R.append([cen*[1,0,1]+d*(r0+.016)+[0,yb-.016,0],cen*[1,0,1]+d*(r0+.006)+[0,yb,0],cen*[1,0,1]+d*(r0+.001)+[0,yb+h*.55,0],cen*[1,0,1]+d*(r0-.001)+[0,yb+h,0],cen*[1,0,1]+d*(r0+.002)+[0,yb+h+.004,0],cen*[1,0,1]+d*(r0+.007)+[0,yb+h+.001,0],cen*[1,0,1]+d*(r0+.016)+[0,yb+h-fold*.45,0],cen*[1,0,1]+d*(r0+.024)+[0,yb+h-fold,0],cen*[1,0,1]+d*(r0+.0225)+[0,yb+h-fold-.001,0],cen*[1,0,1]+d*(r0+.012)+[0,yb+h-fold*.5,0]])
    R=np.array(R)
    for _ in range(3):R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4
    X,f=grid(R);o=M(X,f,col,CL);N=vnorm(X,o.tri());o.C=np.clip(o.C*(1+.1*noise(X,40,2))[:,None],0,1);m=(X[:,1]>1.5);o.W=np.tile(TOR,(len(X),1));o.lod=(1,.4,.1);o.ds=True;return o
def helmet(us):
    if us:
        n_=72;a=np.arange(n_)/n_*2*math.pi;hw,hl,ht=.1165,.1385,.112;y0=.068
        tq=lambda t:np.abs((t+math.pi)%(2*math.pi)-math.pi);rimf=lambda t:.050-.036*ss(.55,1.55,tq(t))-.006*ss(1.9,3.1,tq(t));flf=lambda t:.021*np.exp(-(tq(t)/.62)**2)+.0045+.006*ss(2.0,3.0,tq(t))
        def shell(e,t,off=0):
            # e from 0 at the crown to 1 where the sides run straight, and on to 2 at the rim
            t=np.asarray(t,float)
            if e<=1:ph=e*math.pi/2;q=math.sin(ph)**.90;return np.stack([np.sin(t)*(hw*q+off*math.sin(ph)),y0+math.cos(ph)*(ht+off)*np.ones_like(t),np.cos(t)*(hl*q+off*math.sin(ph))-.004],-1)
            k=e-1;f=flf(t)*k**2.6+off;return np.stack([np.sin(t)*(hw+f),y0+(rimf(t)-y0)*k,np.cos(t)*(hl+f)-.004],-1)
        es=[*np.linspace(0,1,15),1.25,1.5,1.72,1.88,1.96,2.];top=np.array([shell(e,a) for e in es]);m_=len(es);lip=top[-1:]+[0,-.0026,0];inn=top[::-1]*[.975,1,.975]-[0,.0035,0];X,f=grid(np.concatenate([top,lip,inn]),cv=True);o=M(X,f,'#45493a',PM);N=vnorm(X,o.tri())
        if (N[:n_*10]*(X[:n_*10]-[0,.05,0])).sum()<0:o.F=[g[::-1] for g in o.F]
        ix_=np.arange(len(X));o.C[ix_>=n_*(m_+1)]=lin('#3a3426');o.C=np.clip(o.C*(1+.14*noise(X,30,3)+.10*noise(X,120,4))[:,None],0,1);ed=(ix_>=n_*(m_-1))&(ix_<n_*(m_+1))&(noise(X,60,8)>.15);o.C[ed]=lin('#6e6c60');R=[o];o.lod=(1,.5,.2);hb=bvh(X[:n_*m_],[f_ for f_ in f if max(f_)<n_*m_])
    else:
        a=np.arange(48)/48*2*math.pi;L=[];hw,hl,ht=(.1185,.142,.139) if us else (.120,.139,.128)
        P_=[]
        for i,e in enumerate(np.r_[np.linspace(0,1,15)]):
            row=[]
            for t in a:
                f=math.cos(t);sd=abs(math.sin(t))
                rim=(.052+.0*f if f>0 else .052)-(.030*sd**2)-(.040*max(0,-f)**1.5) if us else .036-.012*sd**2-.026*max(0,-f)**1.5+.010*max(0,f)
                ph=e*math.pi/2;r=math.sin(ph)**.92;y=.052+math.cos(ph)*ht if e<1 else .052;drop=(.052-rim)*ss(.62,1,np.array([e]))[0];fl=(.013 if us else .004)*ss(.80,1,np.array([e]))[0]*(1+.9*max(0,f)**3*(1 if us else .2));row.append([math.sin(t)*(hw*r+fl),y-drop,math.cos(t)*(hl*r+fl)-.004])
            P_.append(row)
        top=np.array(P_);inn=top[::-1].copy();k=np.linspace(0,1,15)[::-1][:,None,None];inn=inn*[.972,1,.972]-[0,.0035,0];lip=top[-1:]+[0,-.0032,0];Q=np.concatenate([top,lip,inn+[0,0,0]]);X,f=grid(Q,cv=True,flip=False);o=M(X,f,'#4a4d38' if us else '#565b45',PM);N=vnorm(X,o.tri())
        if (N[:48*12]*(X[:48*12]-[0,.05,0])).sum()<0:o.F=[g[::-1] for g in o.F]
        n=len(X);iq=np.arange(n)>=48*16;o.C[iq]=lin('#2e2a22');o.C=np.clip(o.C*(1+.14*noise(X,30,3)+.10*noise(X,120,4))[:,None],0,1);R=[o];o.lod=(1,.5,.2);hb=bvh(X[:48*15],[f_ for f_ in f if max(f_)<48*15])
    if us:
        # string net with half-inch mesh: two families of cords wound over the shell
        for fam in(1,-1):
            for i in range(44):
                pts=[shell(e,i/44*2*math.pi+fam*(e-.1)*.46,.0007 if fam>0 else .0013) for e in np.linspace(.14,1.93,20)]
                k=tube([np.array(q) for q in pts],.00085,4,34,'#57563c',WB);k.lod=(1,0,0);R.append(k)
        # the white spade of the 506th, with the 2nd Battalion tick below
        for s in(1,-1):
            def sp(q):
                X=[];
                for x_,y_ in q:
                    h=hit(hb,(s*.4,y_+.106,-x_*s+.0),(-s,0,0));X.append(h[0]+np.array([s,0,0])*.0011)
                return np.array(X)
            m_=26
            Z=[]
            for i in range(m_):
                v=i/(m_-1);y_=.030-.056*v;wv=.0012+.0235*math.sin(min(1,v/.62)*math.pi/2)**1.15 if v<.62 else max(.0045,.0247*math.sqrt(max(0,1-((v-.62)/.20)**2))) if v<.82 else .0045+.006*((v-.82)/.18)
                Z.append([(t*wv,y_) for t in np.linspace(-1,1,9)])
            Z=np.array(Z);X_,f_=grid(np.array([sp(z) for z in Z]));k=M(X_,f_,'#cdc8b6',PW);N=vnorm(X_,k.tri())
            if (N[:,0]*s).sum()<0:k.F=[g[::-1] for g in k.F]
            k.C=np.clip(k.C*(1+.12*noise(X_,150,1))[:,None],0,1);k.lod=(1,.4,.15);R.append(k)
            X_,f_=grid(np.array([sp([(t*.0032,-.032-v*.011) for t in(-1,0,1)]) for v in np.linspace(0,1,4)]));k=M(X_,f_,'#cdc8b6',PW);N=vnorm(X_,k.tri())
            if (N[:,0]*s).sum()<0:k.F=[g[::-1] for g in k.F]
            k.lod=(1,.5,0);R.append(k)
        c='#7d7550'
    else:c='#4a3828'
    hx=lambda s:[(s*.108,.030,.006),(s*.0955,-.004,.020),(s*.083,-.045,.036),(s*.060,-.088,.060),(s*.028,-.111,.086),(0,-.116,.092)]
    for s in(1,-1):
        P2=spline(hx(s),16);N2=np.array([[s*.9,-.1-.6*i/15,.5*i/15] for i in range(16)]);N2/=np.linalg.norm(N2,axis=1,keepdims=True);k=ribbon(P2,N2,.014,.0018,c,WB if us else LE)
        if (vnorm(k.X,k.tri())*np.repeat(N2,7,0)).sum()<0:k.F=[g[::-1] for g in k.F]
        k.lod=(1,.5,0);k.ds=True;R.append(k)
    k=rbox(.046,.026,.007,.003,'#4b3a2a',LE,2);k.X[:,2]-=(k.X[:,0]/.023)**2*.010;k.tr(Rx(.55),(0,-.107,.102));k.lod=(1,.5,0);R.append(k)
    for k in R:k.X=k.X+HM[:3,3]+[0,.018,0]*np.where((k.X[:,1:2]>.02),1,.0+np.clip((k.X[:,1:2]+.10)/.12,0,1));k.W=np.tile(one(('head',1)),(len(k.X),1))
    return R
def tuck(ja,tr_):
    hem=ja.X[ja.W[:,[P('torso'),P('hips'),P('thigh0'),P('thigh1')]].sum(1)>.6][:,1].min();jt=bvh(ja.X,[f for f in ja.F if sum(ja.W[i,[P(a+q) for a in('uarm','farm','hand') for q in'01']].sum() for i in f)<.6])
    for i in np.nonzero((tr_.X[:,1]>hem-.05))[0]:
        x=tr_.X[i];y=max(x[1],hem+.012);d=np.array([x[0],0,x[2]-.005]);l=np.linalg.norm(d)
        if l<.01:continue
        d/=l;h=hit(jt,np.array([0,y,.005])+d*.5,-d)
        if h:
            lim=np.linalg.norm((h[0]-[0,y,.005]))-.011-.030*ss(hem-.005,hem+.05,np.array([x[1]]))[0]
            if l>lim:k_=ss(hem-.05,hem,np.array([x[1]]))[0];x[[0,2]]=np.array([0,.005])+d[[0,2]]*(l+(lim-l)*k_)
    tr_.F=[f for f in tr_.F if max(tr_.X[i,1] for i in f)<hem+.075]
    # the cloth under the belt lies in flat gathers, not in a knot
    nb_=[set() for _ in ja.X]
    for f in ja.F:
        for a,b_ in zip(f,f[1:]+f[:1]):nb_[a].add(b_);nb_[b_].add(a)
    wk_=np.exp(-((ja.X[:,1]-1.03)/.045)**2)*(ja.W[:,[P('torso'),P('hips')]].sum(1)>.5);ix=np.nonzero(wk_>.05)[0]
    for _ in range(14):
        m_=np.array([ja.X[list(nb_[i])].mean(0) for i in ix]);ja.X[ix]+=(m_-ja.X[ix])*wk_[ix,None]*.8
    ja.N=vnorm(ja.X,ja.tri());tr_.N=vnorm(tr_.X,tr_.tri())
def build(us):
    R=[];hl=[];ja=cloth('usj' if us else 'dej','#7a7556' if us else '#8d8a6b');tr_=cloth('ust' if us else 'det','#726f52' if us else '#5e666b',cut=.84 if us else .70,shrink=.006 if us else .010,lod=(.34,.07,.018));skirtw(ja,.45);skirtw(tr_,0)
    tuck(ja,tr_);R+=[ja,tr_];ar_=ja.W[:,[P(a+q) for a in('uarm','farm','hand') for q in'01']].sum(1);jb=bvh(ja.X,[f for f in ja.F if max(ar_[i] for i in f)<.35]);jall=bvh(ja.X,ja.F);jarm=bvh(ja.X,[f for f in ja.F if max(ar_[i] for i in f)>.3]);tb=bvh(tr_.X,tr_.F);kd=KDTree(len(ja.X));[kd.insert(Vector(x),i) for i,x in enumerate(ja.X)];kd.balance();kt=KDTree(len(tr_.X));[kt.insert(Vector(x),i) for i,x in enumerate(tr_.X)];kt.balance()
    u,f=pick((W[:,P('head')]>.1)&(V[:,1]>1.50));nb=bvh(V[u],f)
    R+=head('#3a2a1e' if us else '#5a452e')+hands();R.append(collar('#746f51' if us else '#7f7d61',.030,.040 if us else .046,.26 if us else .30,nb))
    pj=lambda *a,**k:R.extend(patch(jb,kd,ja,*a,**k));pt=lambda *a,**k:R.extend(patch(tb,kt,tr_,*a,**k))
    last=[len(R)]
    def mk(n):
        for o in R[last[0]:]:o.grp=n
        last[0]=len(R)
    Fz=(0,0,1);patch_=lambda *a,**k:R.extend(patch(*a,**k))
    if us:
        for s in(1,-1):
            pj((s*.088,1.285,.1),(s*.25,0,1),(1,0,0),.128,.140,.0022,'#746f51',flap=.050,rot=s*.16,bul=.007);pj((s*.105,.875,.1),(s*.45,0,1),(1,0,0),.150,.135,.0022,'#746f51',flap=.048,rot=s*.10,bul=.008)
            for c,n in(((s*.088,1.332,.1),(s*.25,0,1)),((s*.105,.918,.1),(s*.45,0,1))):
                for dx in(-.03,.03):
                    p,m=surf(jb,np.array(c)+[dx,0,0],n);k=snap(p+m*.008,m);k.W=near(kd,ja,k.X);R.append(k)
            q='0' if s>0 else '1';lg=(J['kn'+q],J['hp'+q]+[s*.0,0,0]);tl=bvh(tr_.X,[f for f in tr_.F if sum(tr_.X[i,0] for i in f)*s>.02]);pw=lambda *a,**k:R.extend(patch(tl,kt,tr_,*a,axis=lg,**k));pw((s*.21,.63,.0),(s,0,.15),(0,0,1),.165,.205,.0026,'#6d6a4d',flap=.060,bul=.030,nu=13,nv=15)  # cargo pockets
            patch_(tl,kt,tr_,(s*.13,J['kn'+q][1]+.01,.12),(s*.10,0,1),(1,0,0),.120,.190,.0022,'#625f45',WB,bul=.0005,axis=(J['ft'+q],J['hp'+q]))                                        # green canvas knees
            c=J['el'+q]+[s*.02,0,-.06];jq=bvh(ja.X,[f for f in ja.F if max(ja.W[i,P('uarm'+q)]+ja.W[i,P('farm'+q)] for i in f)>.3]);patch_(jq,kd,ja,J['el'+q],(s*.45,0,-1),(1,0,0),.088,.150,.0022,'#625f45',WB,bul=.0005,axis=(J['ha'+q],J['el'+q]*2-J['ha'+q]))
            for y_,z_ in((.585,.0),):
                sh_=lambda n_,w_,o_:patch_(tl,kt,tr_,(s*.16,y_,z_),n_,(0,0,1) if abs(n_[0])>.5 else (1,0,0),w_,.015,o_,'#6a6647',WB,bul=.0003,nu=17,nv=3,round_=0,axis=lg,sm=2)
                sh_((s,0,.0),.20,.0215);sh_((0,0,1),.17,.0045);sh_((0,0,-1),.17,.0045)
                for d_,w_ in((.0,.10),(.014,.075)):k=rbox(.013,w_,.0016,.0006,'#6a6647',WB);hq_=hit(tl,np.array([s*.5,y_-.01,-.035-d_]),np.array([-s,0.,0.]));k.tr(Ry(math.pi/2),(0,0,0));k.tr(Rx(.12),((hq_[0][0] if hq_ else s*.17)+s*.020,y_-w_/2,-.035-d_));k.W=near(kt,tr_,k.X);k.lod=(1,.3,0);R.append(k)
            for y in(.655,):                                                                                                        # leg ties
                a_=[];o,at=ring(tb,y,.019,.002,'#8d8464',WB,cen=(J['hp'+q][0]+s*.012,0,.004),n=40,off=.002,sm=3) if 0 else (None,None)
        pj((-.205,1.375,0),(-1,.1,.1),(0,0,-1),.058,.075,.0016,'#2b2a28',CL,bul=.0,nu=7,nv=7,round_=.35) if 0 else None
    else:
        for s in(1,-1):
            pj((s*.092,1.27,.1),(s*.25,0,1),(1,0,0),.018,.155,.0030,'#77765c',WB,bul=.001,nu=5,nv=11,rot=s*.45);pj((s*.105,.90,.1),(s*.45,0,1),(1,0,0),.018,.150,.0030,'#77765c',WB,bul=.001,nu=5,nv=11,rot=s*.30)
    pj((0,1.20,.12),Fz,(1,0,0),.034,.50,.0024,'#746f51' if us else '#7b795d',CL,bul=.001,nu=5,nv=22)                              # front placket
    ob=join([M(ja.X,ja.F).w(ja.W),M(tr_.X,tr_.F).w(tr_.W)]);arm_=ob.W[:,[P(a+q) for a in('uarm','farm','hand') for q in'01']].sum(1);bb=bvh(ob.X,[f for f in ob.F if max(arm_[i] for i in f)<.25])
    belt,at=ring(bb,1.000,.056 if us else .045,.0032,'#8f8560' if us else '#1b1815',WB if us else LE,off=.004);belt.W=np.tile(HIP,(len(belt.X),1));belt.lod=(1,.4,.12);R.append(belt)
    def on(o,ang,lift,dy=0,spin=0,w=HIP,lod=(1,.35,.10)):
        p,n=at(ang);place(o,p+[0,dy,0],n*[1,0,1],lift,spin=spin);o.W=np.tile(w,(len(o.X),1));o.lod=lod;R.append(o);return p,n
    if us:
        on(rbox(.060,.062,.006,.002,'#5a5a4c',BM),0,.005);on(rbox(.030,.020,.009,.003,'#4a4a40',BM),0,.008)
        for a_ in(.46,.86,1.24,-.46,-.86,-1.24):                                                                                        # rigger-made ammunition pouches
            on(rbox(.074,.088,.034,.009,'#867b57',WB,2,.004),a_,.018,-.012);on(rbox(.077,.040,.010,.004,'#80754f',WB,2),a_,.036,.016)
            k=lathe([(1e-6,.004),(.004,.0036),(.0065,.0015),(.0065,-.002)],10,'#4b4a38',BM);on(k,a_,.043,.002,lod=(1,0,0))
        mk(0)
        cn=rbox(.118,.165,.062,.028,'#7d7450',WB,3,.004);on(cn,1.98,.036,-.075);on(rbox(.120,.050,.066,.022,'#8a815b',WB,3),1.98,.036,-.012);on(cyl(.017,-.012,.012,.003,14,'#26261f',PM,'y'),1.98,.034,.022)
        mk(10)
        mk(0)
        on(rbox(.108,.205,.020,.008,'#7a714e',WB,2,.004),2.62,.014,-.11);on(cyl(.013,-.13,.13,.003,12,'#7d5a38',WD,'y'),2.62,.026,-.18)
        mk(4)
        mk(0)
        on(rbox(.050,.200,.022,.007,'#5a3c26',LE,2),-1.72,.014,-.10);on(rbox(.022,.105,.020,.007,'#3b2a1d',LE,2),-1.72,.016,.045)
        mk(5)
        mk(0)
        on(rbox(.115,.155,.050,.016,'#807650',WB,3,.008),-2.55,.028,-.085);on(rbox(.118,.070,.054,.014,'#786e49',WB,3),-2.55,.028,-.035)
        mk(6)
        for s in(1,-1):
            R.append(strap(jall,[(s*.082,1.02,.15),(s*.085,1.20,.15),(s*.090,1.36,.14),(s*.092,1.46,.08),(s*.088,1.515,.0),(s*.085,1.46,-.08),(s*.080,1.34,-.13),(s*.078,1.15,-.13),(s*.076,1.02,-.13)],.032,.0026,'#93895f'))
            p,n=surf(jb,(s*.0905,1.375,.1),(s*.2,.25,1));k=place(rbox(.040,.030,.005,.002,'#5f5d49',BM),p,n,.008);k.W=np.tile(TOR,(len(k.X),1));k.lod=(1,0,0);R.append(k)
        mk(0)
        for k,(w_,h_,d_,y_,z_,c_) in enumerate(((.285,.270,.105,1.245,-.172,'#7f7550'),(.292,.135,.113,1.335,-.173,'#776d49'))):
            o=rbox(w_,h_,d_,.030,c_,WB,3,.012);X=o.X;X[:,2]+=.03*np.clip((X[:,0]/.14)**2,0,1);o.C=np.clip(o.C*(1+.14*noise(X,24,3))[:,None],0,1);X+=N_n(X)*0;o.tr(None,(0,y_,z_)).w(TOR);o.lod=(1,.35,.12);R.append(o)      # musette bag on the back
        for s in(1,-1):
            k=rbox(.020,.17,.004,.0015,'#93895f',WB);k.tr(None,(s*.075,1.235,-.238)).w(TOR);k.lod=(1,.4,0);R.append(k);k=rbox(.030,.022,.006,.002,'#4f4e3f',BM);k.tr(None,(s*.075,1.205,-.242)).w(TOR);k.lod=(1,0,0);R.append(k)
        mk(3)
        mk(0)
        p,n=surf(jb,(-.125,1.425,.1),(-.35,.35,1));k=place(rbox(.105,.062,.026,.010,'#6f6a48',WB,3,.005),p,n,.014,spin=.12);k.W=np.tile(TOR,(len(k.X),1));k.lod=(1,.35,.1);R.append(k)
        mk(2)
        mk(0)
        g=join([cyl(.029,-.034,.034,.013,18,'#4c5238',PM,'y'),*[cyl(.0296,-.0011,.0011,.0005,18,'#3f452e',PM,'y').tr(None,(0,y,0)) for y in(-.018,-.006,.006,.018)],cyl(.010,.034,.062,.002,12,'#77766c',BM,'y'),rbox(.010,.062,.012,.003,'#77766c',BM).tr(Rz(.18),(.022,.030,0))])
        for s,y in((1,1.17),):
            p,n=surf(jb,(s*.090,y,.1),(s*.25,0,1));k=place(M(g.X.copy(),g.F,g.C.copy(),g.m.copy()),p,n*[1,0,1],.030);k.W=np.tile(TOR,(len(k.X),1));k.lod=(1,.35,0);R.append(k)
        mk(7)
        mk(0)
        bd=[(-.060,1.515,.02),(-.045,1.44,.09),(-.01,1.36,.14),(.045,1.26,.15),(.095,1.15,.15),(.150,1.06,.10),(.16,1.06,.0),(.13,1.12,-.10),(.06,1.25,-.13),(-.01,1.39,-.13),(-.05,1.48,-.08),(-.062,1.515,-.01)]
        k=strap(jb,bd,.058,.0045,'#857b57',CL,.006,60);k.C=np.clip(k.C*(1+.12*noise(k.X,60,4))[:,None],0,1);R.append(k)
        for t_ in(.16,.235,.31,.385,.46):
            q=np.array(spline(bd,60));i_=int(t_*59);p_=q[i_];dn=q[i_+1]-q[i_-1];nn_=np.array([p_[0]*.5,0,p_[2]]);nn_/=np.linalg.norm(nn_);h=hit(jb,p_+nn_*.2,-nn_)
            if h:dn-=nn_*(dn@nn_);dn/=np.linalg.norm(dn);k=rbox(.056,.050,.019,.007,'#8a805b',CL,2,.003);k.X=k.X@np.stack([np.cross(dn,nn_),dn,nn_])+h[0]+nn_*.0145;k.W=np.tile(TOR,(len(k.X),1));k.lod=(1,.3,.1);N=vnorm(k.X,k.tri());k.F=k.F if ((k.X-k.X.mean(0))*N).sum()>0 else [g[::-1] for g in k.F];R.append(k)
        mk(1)
        mk(0)
        on(cyl(.0125,-.045,.045,.004,12,'#7d5a38',WD,'x'),2.62,.026,-.315)
        mk(4)
        R+=boots(.262,'#55301f',True)
    else:
        on(rbox(.062,.046,.007,.002,'#8c8b80',BM),0,.005)
        for a_ in(.62,-.62):                                                                                                            # leather cartridge pouches, three to a set
            for d in(-.145,.0,.145):on(rbox(.047,.080,.040,.009,'#1c1916',LE,2,.003),a_+d*1.55,.021,-.012);on(rbox(.049,.040,.043,.009,'#24201b',LE,2),a_+d*1.55,.022,.012)
        mk(0)
        k=cyl(.052,-.115,.115,.004,28,'#5a6152',PM,'x');on(k,2.62,.055,.02,spin=.35)
        for x_ in(-.08,-.03,.03,.08):on(cyl(.0535,x_-.003,x_+.003,.001,28,'#525949',PM,'x'),2.62,.055,.02,spin=.35,lod=(1,.4,0))
        on(cyl(.054,.085,.119,.003,28,'#525949',PM,'x'),2.62,.055,.02,spin=.35,lod=(1,.4,.1))
        mk(1)
        o=rbox(.215,.205,.050,.022,'#7f7a5f',WB,3,.010);on(o,-2.45,.030,-.115);o=rbox(.220,.115,.055,.022,'#76715a',WB,3,.006);on(o,-2.45,.030,-.065)      # bread bag
        mk(2)
        k=lathe([(1e-6,-.085),(.030,-.083),(.046,-.066),(.052,-.03),(.052,.02),(.043,.055),(.022,.075),(.014,.082),(.014,.098),(1e-6,.099)],24,'#5b5348',WB,'y');k.X[:,2]*=.68;on(k,-2.35,.085,-.10)
        mk(3)
        on(rbox(.034,.225,.018,.006,'#23201c',BM,2),1.85,.012,-.125);on(rbox(.024,.100,.024,.006,'#5b3a22',WD,2),1.85,.014,.030);on(rbox(.150,.180,.012,.005,'#3b3a30',LE,2),2.05,.018,-.115)      # bayonet and entrenching tool
        mk(4)
        for s in(1,-1):
            R.append(strap(jall,[(s*.095,1.02,.15),(s*.095,1.22,.15),(s*.095,1.38,.14),(s*.092,1.47,.07),(s*.085,1.515,.0),(s*.06,1.46,-.08),(s*.030,1.34,-.13),(s*.012,1.15,-.13),(s*.008,1.02,-.13)],.028,.0026,'#201c18',LE))
            p,n=surf(jb,(s*.095,1.30,.1),(s*.2,.1,1));k=place(rbox(.036,.024,.004,.0015,'#8c8b80',BM),p,n,.007);k.W=np.tile(TOR,(len(k.X),1));k.lod=(1,0,0);R.append(k)
        for s in(1,-1):                                                                                                                 # stick grenade through the belt
            pass
        p,n=at(.98);g=join([cyl(.0115,-.145,.10,.003,12,'#8a6a42',WD,'y'),cyl(.033,.10,.175,.003,20,'#4b5042',PM,'y'),cyl(.0135,-.160,-.143,.002,12,'#4b5042',PM,'y')]);place(g,p,n*[1,0,1],.052,spin=-.30);g.W=np.tile(HIP,(len(g.X),1));g.lod=(1,.4,.1);R.append(g)
        mk(5)
        R+=boots(.345,'#201a16',False)
    mk(0);hel=helmet(us)
    for k in hel:
        if us and k is not hel[0] and (k.m==WB).all() and len(k.X)<200:k.grp=11
    return R,hel
N_n=lambda X:np.zeros_like(X)
def dec(o,ratio):
    """Blender decimation, then colour, weights and fine normals looked up from the original"""
    T=o.tri()
    if ratio<=0:return None
    if not getattr(o,'vk',0) and not getattr(o,'ds',False):
        o.vk=1;c0=o.X.mean(0);x_=o.X-c0
        if np.einsum('ij,ij->i',np.cross(x_[T[:,0]],x_[T[:,1]]),x_[T[:,2]]).sum()/6<-1e-6:o.F=[tuple(f[::-1]) for f in o.F];T=o.tri()          # built inside out: turn it round
    N0=vnorm(o.X,T)
    if ratio>=.999:X,T2=o.X,T;ix=np.arange(len(X));N=N0
    else:
        me=bpy.data.meshes.new('d');me.from_pydata(o.X.tolist(),[],T.tolist());ob=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(ob);m=ob.modifiers.new('d','DECIMATE');m.ratio=ratio;e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();X=np.empty(len(e.vertices)*3,'f4');e.vertices.foreach_get('co',X);X=X.reshape(-1,3).astype(float);T2=np.array([[*p.vertices] for p in e.polygons if len(p.vertices)==3],int);bpy.data.objects.remove(ob)
        kd=KDTree(len(o.X));[kd.insert(Vector(x),i) for i,x in enumerate(o.X)];kd.balance();ix=np.array([kd.find(Vector(x))[1] for x in X]);N=N0[ix]
        if not len(T2):return None
    r=M(X,T2.tolist(),o.C[ix],o.m[ix]);r.N=N;r.W=o.W[ix];r.D=o.D[ix]
    if getattr(o,'ds',False):n=len(X);r.X=np.r_[X,X-N*.0004];r.N=np.r_[N,-N];r.F=r.F+[tuple(i+n for i in f[::-1]) for f in r.F];r.C=np.r_[r.C,r.C*.6];r.m=np.r_[r.m,r.m];r.W=np.r_[r.W,r.W];r.D=np.r_[r.D,r.D]
    return r
def finish(L,lv,occ):
    q=[];PI=[];GI=[]
    for i_,o_ in enumerate(L):
        a=dec(o_,o_.lod[lv])
        if a is not None:q.append(a);PI.append(np.full(len(a.X),i_));GI.append(np.full(len(a.X),getattr(o_,'grp',0)))
    o=join(q);PI=np.concatenate(PI);GI=np.concatenate(GI);N=np.concatenate([a.N for a in q]);T=np.array(o.F)
    # weld decimated parts keep their own normals; darken by real occlusion
    k=ao(o.X,N,occ,40 if lv==0 else 28,.40);C=o.C*(.18+.82*k**1.15)[:,None];W_=o.W;j=np.argsort(-W_,1)[:,:4];w=np.take_along_axis(W_,j,1);w/=w.sum(1,keepdims=True);w=np.round(w*255).astype(int);w[:,0]+=255-w.sum(1)
    d=dict(X=o.X,N=N,C=C,m=o.m,T=T,J=j.astype('u1'),W=w.astype('u1'),P=PI,G=GI)
    if lv<2 and abs(o.D).max()>1e-5:d['D']=o.D
    return d
if __name__=='__main__':
    out={}
    for k in sys.argv[1:]:
        R,hel=build(k=='us');bpy.ops.wm.read_factory_settings(use_empty=True)
        occ=join([M(a.X,a.F) for a in R]);b=bvh(occ.X,occ.F)
        for lv in(0,1,2):
            out[f'{k}{lv}']=finish(R,lv,b);out[f'{k}h{lv}']=finish(hel,lv,bvh(*[(lambda q:(q.X,q.F))(join([M(a.X,a.F) for a in hel]))][0]))
        pack.write(f'/home/claude/hq/out/{k}.bin',{a:c for a,c in out.items() if a.startswith(k)});np.savez(f'/home/claude/hq/out/{k}_view.npz',**{f'{a}_{q}':v for a,c in out.items() if a.startswith(k) for q,v in c.items()})
