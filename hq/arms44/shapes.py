"""Shapes for weapons traced from museum photographs. X = right, Y = forward of the trigger, Z = above the bore. Metres. PART: 0 frame, 1 what runs back with the bolt, 2 trigger"""
import bpy,bmesh,math,numpy as np
from mathutils import Vector
from scipy.interpolate import PchipInterpolator as Pc
MATS=['wood','park','black','bare','web','dark']
OBJ=[];PART=[0]
def add(bm,mat,name='p',smooth=True):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    for p in me.polygons:p.use_smooth=smooth
    at=me.attributes.new('part','INT','FACE');at.data.foreach_set('value',[PART[0]]*len(me.polygons));OBJ.append(o);return o
def bev(bm,r,seg=2,ang=28):
    if r<=0:return
    e=[x for x in bm.edges if len(x.link_faces)==2 and math.degrees(x.calc_face_angle(0))>ang]
    bmesh.ops.bevel(bm,geom=e,offset=r,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
def prof(pts,x0,x1,mat,r=.0006,seg=2,shear=None,name='prof'):
    bm=bmesh.new();a=[bm.verts.new((x0,f,z)) for f,z in pts];F=bm.faces.new(a)
    g=bmesh.ops.extrude_face_region(bm,geom=[F]);v=[q for q in g['geom'] if isinstance(q,bmesh.types.BMVert)]
    for q in v:q.co.x=x1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bev(bm,r,seg)
    if shear:
        for q in bm.verts:q.co.x+=shear(q.co.y,q.co.z)
    return add(bm,mat,name)
def box(x0,x1,f0,f1,z0,z1,mat,r=.0005,seg=2):return prof([(f0,z0),(f1,z0),(f1,z1),(f0,z1)],x0,x1,mat,r,seg,name='box')
def lathe(pr,mat,c=(0,0),axis='y',n=36,mod=None,caps=True,name='lathe'):
    """pr = [(along, radius)], centre c = (x,z) for y axis or (f,z) for x axis"""
    bm=bmesh.new();R=[]
    for a,r in pr:
        ring=[]
        for j in range(n):
            t=2*math.pi*j/n;rr=r*(mod(a,t) if mod else 1);u,v=math.cos(t)*rr,math.sin(t)*rr
            ring.append(bm.verts.new((c[0]+u,a,c[1]+v) if axis=='y' else (a,c[0]+u,c[1]+v)))
        R.append(ring)
    for p,q in zip(R,R[1:]):
        for j in range(n):bm.faces.new((p[j],p[(j+1)%n],q[(j+1)%n],q[j]))
    if caps:bm.faces.new(R[0]);bm.faces.new(R[-1])
    return add(bm,mat,name)
def sweep(pts,w,h,mat,n=40,m=12,e=.6,closed=False,flat=None,name='sweep'):
    """smooth path; section is a superellipse, w across X and h in the path's plane"""
    P=np.array(pts,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=np.linspace(0,d[-1],n)
    from scipy.interpolate import CubicSpline
    C=CubicSpline(d,P,bc_type='periodic' if closed else 'natural');Q=C(s);T=C(s,1);T/=np.linalg.norm(T,axis=1)[:,None]
    W=np.interp(s,np.linspace(0,d[-1],len(w)),w) if hasattr(w,'__len__') else np.full(n,w);H=np.interp(s,np.linspace(0,d[-1],len(h)),h) if hasattr(h,'__len__') else np.full(n,h)
    up=np.array(flat or (1,0,0),float);bm=bmesh.new();R=[]
    for i in range(n-(1 if closed else 0)):
        a=up-T[i]*(up@T[i]);a/=np.linalg.norm(a);b=np.cross(T[i],a);r=[]
        for j in range(m):
            t=2*math.pi*j/m;u=math.copysign(abs(math.cos(t))**e,math.cos(t));v=math.copysign(abs(math.sin(t))**e,math.sin(t));r.append(bm.verts.new(Q[i]+a*u*W[i]+b*v*H[i]))
        R.append(r)
    k=len(R)
    for i in range(k if closed else k-1):
        p,q=R[i],R[(i+1)%k]
        for j in range(m):bm.faces.new((p[j],p[(j+1)%m],q[(j+1)%m],q[j]))
    if not closed:bm.faces.new(R[0]);bm.faces.new(R[-1])
    return add(bm,mat,name)
def sm(p,n):
    p=np.array(p);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];from scipy.interpolate import CubicSpline;return CubicSpline(d,p)(np.linspace(0,d[-1],n))
def curve(p):
    p=sorted(p);return Pc([a for a,_ in p],[b for _,b in p])
def loft(top,bot,wid,mat,f0,f1,n=40,m=40,eu=.7,el=.8,mid=.5,taper=0,inner=None,st=None,rnd=0,warp=None,name='loft'):
    """closed section along Y. eu/el: squareness of the upper and lower halves (1 = ellipse, small = boxy); mid = height of the widest point"""
    T,L,W=curve(top),curve(bot),curve(wid);Y=np.linspace(f0,f1,n) if st is None else np.array(st);bm=bmesh.new();R=[]
    fn=lambda q,y:float(q(y)) if callable(q) else q
    def ring(y,sh):
        t_,l_,w=float(T(y))-sh,float(L(y))+sh,float(W(y))-sh;mz=l_+(t_-l_)*fn(mid,y);r=[]
        for j in range(m):
            t=2*math.pi*(j+.5)/m;c,s=math.cos(t),math.sin(t);e=fn(eu,y) if s>0 else fn(el,y);u=math.copysign(abs(c)**e,c);v=abs(s)**e;z=mz+(v*(t_-mz) if s>0 else -v*(mz-l_));x=u*w*(1-fn(taper,y)*max(0,(z-mz)/(t_-mz)))
            yy=y+(warp(y,z) if warp else 0);r.append(bm.verts.new((x,yy,z)))
        return r
    if rnd:Yl=[(Y[0],rnd),(Y[0]+rnd*.3,rnd*.3),(Y[0]+rnd,0)]+[(y,0) for y in Y if Y[0]+rnd*1.5<y<Y[-1]-rnd*1.5]+[(Y[-1]-rnd,0),(Y[-1]-rnd*.3,rnd*.3),(Y[-1],rnd)]
    else:Yl=[(y,0) for y in Y]
    R=[ring(y,s) for y,s in Yl]
    for p,q in zip(R,R[1:]):
        for j in range(m):bm.faces.new((p[j],p[(j+1)%m],q[(j+1)%m],q[j]))
    bm.faces.new(R[0]);bm.faces.new(R[-1]);return add(bm,mat,name)
def cut(o,pts,x0,x1,r=0):
    c=prof(pts,x0,x1,o.data.materials[0].name,r);OBJ.remove(c);boolean(o,c)
def boolean(o,c):
    m=o.modifiers.new('b','BOOLEAN');m.object=c;m.operation='DIFFERENCE';m.solver='EXACT';bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(c)
def cyl_cut(o,c,r,x0,x1,axis='x',n=24):
    k=lathe([(x0,r),(x1,r)],o.data.materials[0].name,c,axis,n);OBJ.remove(k);boolean(o,k)
def screw(x,f,z,r,side=1,ang=.5,mat='park'):
    o=lathe([(x-side*.002,r),(x+side*.0002,r),(x+side*.0006,r*.84)],mat,(f,z),'x',20);c,s=math.cos(ang),math.sin(ang);w=r*.11
    q=[(f+c*a-s*b,z+s*a+c*b) for a,b in((-r*1.1,-w),(r*1.1,-w),(r*1.1,w),(-r*1.1,w))];cut(o,q,*sorted((x+side*.0001,x+side*.002)));return o

def both(f):
    """the same thing on either side"""
    for s in(1,-1):f(s)
def disc(x0,x1,f,z,r,mat='park',n=28,ch=.0005):return lathe([(x0,r-ch),(x0+(ch if x1>x0 else -ch),r),(x1-(ch if x1>x0 else -ch),r),(x1,r-ch)],mat,(f,z),'x',n,name='disc')
def tube(f0,f1,r,z=0,mat='park',x=0,ch=.0006,n=36,ri=0):
    """a barrel or jacket along the gun; ri = how wide the mouth is"""
    p=[(f0,r-ch),(f0+ch,r),(f1-ch,r),(f1,r-ch)]
    if not ri:return lathe(p,mat,(x,z),n=n,name='tube')
    o=lathe(p+[(f1,ri),(f1-.025,ri)],mat,(x,z),n=n,caps=False,name='tube');lathe([(f1-.0245,ri),(f1-.0244,.0001)],'dark',(x,z),n=n,caps=False);return o
def knurl(p,mat,c,axis,k=32,d=.045,n=96):return lathe(p,mat,c,axis,n,mod=lambda a,t:1-d*max(0,math.cos(t*k))**2,name='knurl')
def holes(o,pts,r,x0=-.05,x1=.05):
    for f,z in pts:cyl_cut(o,(f,z),r,x0,x1)
def rr(f0,z0,f1,z1,r,n=5):
    """outline of a rectangle with round corners"""
    P=[]
    for cx,cz,a in((f1-r,z1-r,0),(f0+r,z1-r,1),(f0+r,z0+r,2),(f1-r,z0+r,3)):
        for i in range(n+1):t=(a+i/n)*math.pi/2;P.append((cx+math.cos(t)*r,cz+math.sin(t)*r))
    return P
def finish():
    """one mesh, welded, hard edges kept crisp by weighted normals"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in OBJ:o.select_set(True)
    bpy.context.view_layer.objects.active=OBJ[0];bpy.ops.object.join();o=bpy.context.object;o.name='garand';me=o.data
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=1e-6,edges=bm.edges);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);
    for e in bm.edges:e.smooth=len(e.link_faces)==2 and math.degrees(e.calc_face_angle(0))<42
    bm.to_mesh(me);bm.free();m=o.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=60;bpy.ops.object.modifier_apply(modifier='w');return o
def outline(pts,n,smooth=True):
    """closed outline evenly resampled; corners marked by repeating a point stay sharp"""
    from scipy.interpolate import splprep,splev
    P=np.array(pts,float)
    if smooth:
        tck,_=splprep([np.r_[P[:,0],P[0,0]],np.r_[P[:,1],P[0,1]]],s=0,per=True,k=3);u=np.linspace(0,1,4000,endpoint=False);P=np.array(splev(u,tck)).T
    Q=np.r_[P,P[:1]];d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];s=np.linspace(0,d[-1],n,endpoint=False);P=np.c_[np.interp(s,d,Q[:,0]),np.interp(s,d,Q[:,1])]
    a=(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]).sum();return P if a>0 else P[::-1]
def pillow(pts,w,r,mat,n=90,k=7,smooth=True,x=0,name='pillow'):
    """a part cut to an outline and rounded over at its edges, as grips and stocks are. w = half width (number or function of f,z), r = how far the rounding reaches"""
    P=outline(pts,n,smooth);t=np.roll(P,-1,0)-np.roll(P,1,0);t/=np.hypot(*t.T)[:,None];N=np.c_[-t[:,1],t[:,0]];W=w if callable(w) else (lambda f,z:w)
    # the rounding may not reach further in than half the way across at that point, or it would fold over itself
    D=P[None]-P[:,None];nd=(D*N[:,None]).sum(2);q=np.where(nd>1e-7,(D**2).sum(2)/(2*np.maximum(nd,1e-7)),9);m_=np.minimum(r,.80*q.min(1))
    for _ in range(14):m_=np.minimum(m_,(np.roll(m_,1)+m_*2+np.roll(m_,-1))/4+1e-5)
    for _ in range(6):m_=(np.roll(m_,1)+m_*2+np.roll(m_,-1))/4
    bm=bmesh.new();R=[]
    for i in range(-k,k+1):
        a=i/k*math.pi/2;ring=[]
        for p,m,e in zip(P,N,m_):q=p+m*e*(1-math.cos(a));ring.append(bm.verts.new((x+math.sin(a)*W(*q),q[0],q[1])))
        R.append(ring)
    for p,q in zip(R,R[1:]):
        for j in range(n):bm.faces.new((p[j],p[(j+1)%n],q[(j+1)%n],q[j]))
    bm.faces.new(R[0]);bm.faces.new(R[-1]);return add(bm,mat,name)
def groove(o,f0,f1,z0,z1,depth_x,r):
    """a round-bottomed finger groove along the side(s) of a part"""
    zc=(z0+z1)/2;h=(z1-z0)/2
    for s in(1,-1):
        k=lathe([(f0,.0002),(f0+h*.3,h*.72),(f0+h,h),(f1-h,h),(f1-h*.3,h*.72),(f1,.0002)],o.data.materials[0].name,(s*depth_x,zc),n=28);OBJ.remove(k);boolean(o,k)
def turn(o,ang,c=(0,0)):
    """turns a part about the gun's long axis"""
    a=math.radians(ang);ca,sa=math.cos(a),math.sin(a)
    for v in o.data.vertices:x,z=v.co.x-c[0],v.co.z-c[1];v.co.x=c[0]+x*ca-z*sa;v.co.z=c[1]+x*sa+z*ca
    return o
def pipe(f0,f1,ro,ri,mat,z=0,n=48,ch=.0006):
    """an open tube with a wall"""
    o=lathe([(f0,ri),(f0,ro-ch),(f0+ch,ro),(f1-ch,ro),(f1,ro-ch),(f1,ri),(f0,ri)],mat,(0,z),n=n,caps=False,name='pipe');bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
def rod3(pts,r,mat='grey',n=30,e=1,flat=None,m=14):
    L=len(pts) if hasattr(r,'__len__') else 1;rr_=r if L>1 else [r]*2;return sweep(pts,rr_,rr_,mat,n=n,m=m,e=e,flat=flat,name='rod')
def round_(x,f,z,L=.0852,r=.0060,b=.0039,mat='brass',tip='copper'):
    """a cartridge lying along the gun, base at f"""
    lathe([(f,r*.9),(f+.0005,r),(f+.0015,r*.86),(f+.0025,r),(f+L*.55,r*.95),(f+L*.64,b*1.1),(f+L*.74,b*1.08)],mat,(x,z),n=14);lathe([(f+L*.74,b),(f+L*.85,b*.86),(f+L*.96,b*.36),(f+L,b*.08)],tip,(x,z),n=12)
def upright(o,f=0,x=0):
    """a part turned along the gun is stood on end: its length becomes height"""
    for v in o.data.vertices:a,b,c=v.co;v.co=(x+a,f-c,b)
    return o
