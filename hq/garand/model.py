"""M1 Garand, outside shape only, traced from the Armemuseum photos and scaled to TM 9-1275 (43.6 in).
X = right, Y = forward of the trigger, Z = above the bore. Metres."""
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
    c=prof(pts,x0,x1,'dark',r);OBJ.remove(c);boolean(o,c)
def boolean(o,c):
    m=o.modifiers.new('b','BOOLEAN');m.object=c;m.operation='DIFFERENCE';m.solver='EXACT';bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(c)
def cyl_cut(o,c,r,x0,x1,axis='x',n=24):
    k=lathe([(x0,r),(x1,r)],'dark',c,axis,n);OBJ.remove(k);boolean(o,k)
def screw(x,f,z,r,side=1,ang=.5,mat='park'):
    o=lathe([(x-side*.002,r),(x+side*.0002,r),(x+side*.0006,r*.84)],mat,(f,z),'x',20);c,s=math.cos(ang),math.sin(ang);w=r*.11
    q=[(f+c*a-s*b,z+s*a+c*b) for a,b in((-r*1.1,-w),(r*1.1,-w),(r*1.1,w),(-r*1.1,w))];cut(o,q,*sorted((x+side*.0001,x+side*.002)));return o
def build():
    OBJ.clear();PART[0]=0
    # ---------------- walnut stock
    top=[(-.336,-.0354),(-.24,-.0325),(-.141,-.0296),(-.1235,-.0300),(-.112,-.0325),(-.1035,-.0348),(-.0945,-.0354),(-.083,-.0336),(-.060,-.0228),(-.040,-.0125),(-.030,-.0112),(.05,-.0110),(.168,-.0110),(.176,-.0045),(.25,-.0034),(.412,-.0022)]
    bot=[(-.336,-.1645),(-.324,-.1612),(-.2585,-.1410),(-.188,-.1158),(-.160,-.1060),(-.148,-.1030),(-.1297,-.1022),(-.112,-.1050),(-.0985,-.1072),(-.0935,-.1050),(-.0875,-.0975),(-.071,-.0790),(-.0524,-.0675),(-.0325,-.0617),(.00,-.0595),(.0236,-.0592),(.05,-.0592),(.100,-.0630),(.136,-.0672),(.148,-.0678),(.164,-.0652),(.1875,-.0598),(.234,-.0550),(.32,-.0479),(.412,-.0392)]
    wid=[(-.336,.0208),(-.25,.0212),(-.16,.0192),(-.125,.0178),(-.100,.0172),(-.075,.0182),(-.04,.0222),(0,.0236),(.08,.0240),(.16,.0240),(.22,.0230),(.32,.0216),(.412,.0200)]
    eu=curve([(-.34,.80),(-.14,.86),(-.10,.92),(-.05,.72),(-.02,.42),(.16,.42),(.185,.52),(.42,.55)]);el=curve([(-.34,.72),(-.20,.84),(-.12,.95),(-.08,.95),(-.03,.72),(.05,.56),(.14,.60),(.2,.78),(.42,.84)])
    hump=lambda z:-.0052*(1-((z+.098)/.066)**2)
    st=np.r_[np.linspace(-.3320,-.15,26),np.linspace(-.146,-.03,54),np.linspace(-.026,.412,58)]
    s=loft(top,bot,wid,'wood',0,0,m=56,eu=eu,el=el,mid=curve([(-.34,.5),(-.1,.5),(0,.56),(.2,.55),(.42,.6)]),taper=curve([(-.34,.16),(-.16,.24),(-.1,.10),(-.04,.0),(.42,0)]),st=st,warp=lambda y,z:hump(z)*min(1,max(0,(-.27-y)/.062)),name='stock')
    cut(s,[(.0475,-.0900),(.0475,-.0585),(.0560,-.0510),(.1362,-.0510),(.1362,-.0900)],-.04,.04)
    # butt plate follows the curved end, pressed steel with a chequered face
    Y=-.3325;loft(top,bot,[(a,b+.0004) for a,b in wid],'park',Y-.0042,Y,n=8,m=56,eu=eu,el=el,mid=.5,taper=.16,rnd=.0014,warp=lambda y,z:hump(z),name='butt')
    for z in(-.052,-.143):
        o=lathe([(-.3365+hump(z)-.0012,.0036),(-.3365+hump(z)-.0004,.0044),(-.3365+hump(z)+.002,.0044)],'park',(0,z),'y',20);k=box(-.006,.006,-.345,-.3365+hump(z)-.0005,z-.0005,z+.0005,'dark',0);OBJ.remove(k);boolean(o,k)
    # ---------------- hand guards and bands
    loft([(.17,.0166),(.42,.0150)],[(.17,-.0180),(.42,-.0160)],[(.17,.0208),(.42,.0196)],'wood',.1785,.4178,n=34,m=48,eu=.96,el=.5,mid=.42,rnd=.0008,name='hg_rear')
    loft([(.17,.0171),(.42,.0155)],[(.17,-.0030),(.42,-.0030)],[(.17,.0212),(.42,.0200)],'park',.2212,.2302,n=4,m=48,eu=.96,el=.3,mid=.05,rnd=.0004,name='clip')
    fh=loft([(.42,.0147),(.61,.0136)],[(.42,-.0267),(.61,-.0252)],[(.42,.0198),(.61,.0186)],'wood',.4285,.6072,n=26,m=48,eu=.98,el=.88,rnd=.0008,name='hg_front');cut(fh,[(.40,-.05),(.70,-.05),(.70,-.0165),(.40,-.0165)],-.0075,.0075)
    loft([(.41,.0158),(.43,.0156)],[(.41,-.0275),(.43,-.0273)],[(.41,.0208),(.43,.0206)],'park',.4186,.4284,n=5,m=48,eu=.98,el=.88,rnd=.0007,name='lband')
    loft([(.60,.0146),(.62,.0143)],[(.60,-.0262),(.62,-.0260)],[(.60,.0196),(.62,.0194)],'park',.6072,.6158,n=5,m=48,eu=.98,el=.88,rnd=.0007,name='uband')
    loft([(.40,-.0016),(.42,-.0016)],[(.40,-.0400),(.42,-.0398)],[(.40,.0207),(.42,.0206)],'park',.4108,.4184,n=4,m=48,eu=.55,el=.84,mid=.6,rnd=.0006,name='ferrule')
    # ---------------- barrel, gas cylinder, front sight
    b=lathe([(.60,.0071),(.7515,.0071),(.7517,.0060),(.7585,.0060),(.7588,.0066),(.7592,.0069),(.7668,.0069),(.7680,.0058),(.7680,.0042),(.7672,.0038),(.700,.0038)],'park',n=40,caps=False,name='barrel');lathe([(.7005,.0038),(.7006,.0001)],'dark',n=12,caps=False)
    lathe([(.6150,.0076),(.6152,.0087),(.6212,.0087),(.6220,.0076)],'black',n=40)
    cy=-.0164;lathe([(.6160,.0079),(.6168,.0088),(.6300,.0088),(.6312,.0084),(.7150,.0084),(.7162,.0089),(.7430,.0089),(.7436,.0084),(.7442,.0084),(.7448,.0091),(.7500,.0091),(.7512,.0083),(.7512,.0064),(.7504,.0062),(.7500,.0001)],'black',(0,cy),n=44,name='gas')
    o=lathe([(.7490,.0058),(.7516,.0058),(.7522,.0052)],'black',(0,cy),n=28);cut(o,[(.7508,cy-.0007),(.76,cy-.0007),(.76,cy+.0007),(.7508,cy+.0007)],-.01,.01)
    lathe([(.7160,.0088),(.7166,.0097),(.7366,.0097),(.7372,.0090)],'black',n=40);lathe([(.7384,.0086),(.7390,.0094),(.7496,.0094),(.7508,.0085)],'black',n=40)
    for f0,f1 in((.7168,.7368),(.7388,.7500),(.6172,.6290)):box(-.0052,.0052,f0,f1,cy+.004,-.003,'black',.0008)
    box(-.0062,.0062,.7176,.7362,.0070,.0126,'black',.0008)
    ear=[(.7178,.0105),(.7174,.0215),(.7186,.0268),(.7215,.0302),(.7258,.0316),(.7305,.0313),(.7345,.0288),(.7364,.0245),(.7368,.0105)]
    ear=ear[:1]+[tuple(q) for q in sm(ear[1:-1],22)]+ear[-1:]
    for s_ in(1,-1):prof(ear,*sorted((s_*.0040,s_*.0062)),'black',.0006,shear=lambda f,z,s_=s_:s_*max(0,z-.0125)*.24,name='ear')
    prof([(.7205,.0115),(.7222,.0288),(.7226,.0290),(.7290,.0290),(.7310,.0115)],-.00095,.00095,'black',.0002,name='post');screw(0,0,0,.001) if 0 else None
    box(-.0042,.0042,.6636,.6800,-.0290,-.0235,'black',.0006);box(-.0062,.0062,.6625,.6806,-.0314,-.0282,'black',.0006)
    # ---------------- receiver
    loft([(-.037,.0006),(-.034,.0019),(.000,.0062),(.0125,.0080)],[(-.037,-.0165),(.0125,-.0165)],[(-.037,.0160),(-.030,.0175),(.0125,.0188)],'park',-.0358,.0125,n=12,m=48,eu=.52,el=.3,mid=.45,rnd=.0012,name='heel')
    top_r=[(.066,.0016),(.117,.0018),(.128,.0052),(.143,.0100),(.150,.0125)];top_l=[(.066,.0068),(.104,.0068),(.120,.0078),(.135,.0110),(.150,.0135)]
    prof([(.010,-.0165),(.1765,-.0165),(.1765,.0000),(.150,.0125)]+top_r[::-1][1:]+[(.010,.0016)],.0112,.0186,'park',.0009,3,name='railR')
    L=prof([(.010,-.0165),(.1765,-.0165),(.1765,.0000),(.150,.0135)]+top_l[::-1][1:]+[(.010,.0068)],-.0194,-.0112,'park',.0009,3,name='railL')
    cut(L,[(.0800,-.0090),(.0800,-.0035),(.0818,-.0018),(.0945,-.0018),(.0962,-.0040),(.1515,-.0040),(.1530,-.0055),(.1530,-.0075),(.1515,-.0090)],-.03,-.0178)
    prof([(.0950,-.0082),(.0950,-.0048),(.1500,-.0048),(.1515,-.0060),(.1515,-.0070),(.1500,-.0082)],-.0200,-.0175,'park',.0004,name='latch');prof([(.0815,-.0082),(.0815,-.0040),(.0830,-.0026),(.0930,-.0026),(.0940,-.0036),(.0940,-.0082)],-.0228,-.0175,'park',.0008,3)
    box(-.0125,.0125,.010,.176,-.0165,-.0108,'dark',.0003)
    loft([(.13,.0085),(.146,.0128),(.156,.0166),(.18,.0167)],[(.13,-.0165),(.18,-.0165)],[(.13,.0178),(.15,.0190),(.18,.0192)],'park',.1440,.1784,n=14,m=48,eu=.92,el=.3,mid=.42,rnd=.0008,name='ring')
    # rear sight: protecting wings, base, aperture and knurled knobs
    wing=[(.0110,.0010),(.0120,.0205),(.0140,.0278),(.0172,.0311),(.0212,.0322),(.0256,.0311),(.0300,.0272),(.0340,.0222),(.0435,.0193),(.0560,.0190),(.0600,.0203),(.0692,.0118),(.0696,.0055),(.0665,.0055),(.0630,.0098),(.0450,.0108),(.0410,.0088),(.0404,.0010)]
    prof(wing,.0128,.0184,'park',.0008,3,name='wingR');prof(wing[:12]+[(.0735,.0060),(.0735,.0010)],-.0190,-.0130,'park',.0008,3,name='wingL')
    lathe([(-.0135,.0074),(.0135,.0074)],'park',(.0225,.0190),'x',32);prof([(.0140,.0080),(.0140,.0235),(.0180,.0262),(.0262,.0262),(.0320,.0200),(.0400,.0120),(.0400,.0060),(.0140,.0060)],-.0128,.0128,'park',.0008,3,name='sbase')
    a=prof([(.0184,.0200),(.0184,.0340),(.0192,.0352),(.0206,.0352),(.0214,.0340),(.0214,.0200)],-.0062,.0062,'park',.0009,3,name='apert');k=lathe([(.01,.0029),(.03,.0029)],'dark',(0,.0292),'y',28);OBJ.remove(k);boolean(a,k)
    kn=lambda a,t:1-.045*max(0,math.cos(t*32))**2
    for s_,R in((1,.0102),(-1,.0098)):
        c=(.0225,.0190);x=lambda q:s_*q
        lathe([(x(.0178),R*.80),(x(.0196),R*.80),(x(.0197),R*.95),(x(.0202),R),(x(.0258),R),(x(.0265),R*.93),(x(.0268),R*.80),(x(.0262),R*.72),(x(.0262),R*.40)],'park',c,'x',96,mod=lambda a,t,R=R:kn(a,t) if .0199<abs(a)<.0262 else 1,name='knob');screw(x(.0262),*c,R*.42,s_,.9)
    PART[0]=1 # everything that runs back with the bolt
    # bolt (closed): bare steel, with lug, extractor and the curved rear
    lathe([(.0440,.0040),(.0445,.0056),(.0500,.0062),(.0505,.0084),(.0520,.0093),(.1480,.0093)],'bare',(0,.0004),n=40,name='bolt');prof([(.110,.0040),(.1140,.0092),(.1380,.0112),(.1470,.0112),(.1470,.0040)],.0015,.0108,'bare',.0008,3);box(-.0108,-.0040,.1330,.1470,-.0020,.0080,'bare',.0008);box(-.0016,.0016,.0760,.1470,.0085,.0104,'bare',.0005)
    lathe([(.0402,.0021),(.0408,.0026),(.046,.0026)],'bare',(0,.0004),n=16)
    # operating rod: cam block, curved handle and the flat side arm
    prof([(.1375,-.0030),(.1375,.0068),(.1400,.0076),(.1560,.0112),(.1610,.0158),(.1655,.0174),(.1745,.0174),(.1790,.0160),(.1802,-.0030)],.0184,.0258,'park',.0011,3,name='cam')
    sweep([(.0215,.1480,.0030),(.0260,.1415,.0036),(.0320,.1368,.0056),(.0372,.1350,.0096),(.0392,.1352,.0128)],[.0066,.0062,.0058,.0058,.0046],[.0046,.0034,.0027,.0027,.0022],'bare',n=26,m=18,e=.9,flat=(0,.2,1),name='hook')
    prof([(.1780,-.0036),(.1780,.0062),(.3000,.0062),(.3130,-.0036)],.0172,.0222,'park',.0006,name='arm')
    lathe([(.40,.0056),(.617,.0056)],'park',(0,-.0172),n=24,name='oprod')
    PART[0]=0
    # ---------------- trigger group
    prof([(.0420,-.0592),(.0440,-.0645),(.0490,-.0672),(.1360,-.0672),(.1360,-.0512),(.0575,-.0512),(.0500,-.0592)],-.0228,.0228,'park',.0010,3,name='floor')
    for s_ in(1,-1):prof([(.0560,-.0592),(.0560,-.0573),(.1345,-.0573),(.1345,-.0592)],*sorted((s_*.0220,s_*.0236)),'park',.0005)
    box(-.0078,.0078,-.0300,.0460,-.0606,-.0560,'park',.0008)
    sweep([(0,-.0292,-.0585),(0,-.0300,-.0640),(0,-.0262,-.0722),(0,-.0150,-.0820),(0,.0000,-.0862),(0,.0130,-.0855),(0,.0222,-.0770),(0,.0258,-.0680),(0,.0262,-.0585)],[.0052,.0052,.0060,.0070,.0070,.0070,.0062,.0056,.0056],[.0016]*9,'park',n=52,m=16,e=.45,name='guard')
    e_=lathe([(-.0050,.0050),(-.0044,.0056),(.0044,.0056),(.0050,.0050)],'park',(-.0248,-.0632),'x',28,name='eye');cyl_cut(e_,(-.0248,-.0632),.0030,-.02,.02)
    PART[0]=2
    sweep([(0,.0015,-.0570),(0,.0006,-.0630),(0,-.0028,-.0705),(0,-.0034,-.0770),(0,-.0008,-.0832)],[.0036,.0036,.0040,.0040,.0030],[.0026,.0026,.0020,.0017,.0012],'park',n=26,m=16,e=.7,name='trigger')
    PART[0]=0
    sf=prof([(.0272,-.0570),(.0272,-.0762),(.0288,-.0780),(.0335,-.0776),(.0350,-.0760),(.0360,-.0570)],-.0030,.0030,'park',.0006,name='safety');cyl_cut(sf,(.0314,-.0700),.0029,-.02,.02)
    # ---------------- sling swivels
    def swivel(f,z,df,dz,w=.0165,wl=.017):
        for s_ in(1,-1):box(*sorted((s_*.0026,s_*.0050)),f-.0035,f+.0035,z-.0034,z+.0062,'park',.0008)
        lathe([(-.0062,.0026),(-.0056,.0031),(.0056,.0031),(.0062,.0026)],'bare',(f,z),'x',18);n=Vector((0,df,dz)).normalized();P=[]
        for x,d in((-.004,0),(-.0125,.003),(-w,.009),(-w,.014),(-.0120,.0200),(0,.0205),(.0120,.0200),(w,.014),(w,.009),(.0125,.003),(.004,0)):P.append((x,f+n.y*d,z+n.z*d))
        sweep(P,.0018,.0018,'bare',n=46,m=10,e=1,flat=(0,-n.z,n.y),name='swivel')
    swivel(.6232,-.0285,-.75,-.66);swivel(.4150,-.0440,-.75,-.66)
    box(-.0085,.0085,-.2820,-.2380,-.1455,-.1400,'park',.0008) if 0 else None
    zb=float(curve(bot)(-.262));prof([(-.283,float(curve(bot)(-.283))-.0009),(-.240,float(curve(bot)(-.240))-.0009),(-.240,float(curve(bot)(-.240))+.004),(-.283,float(curve(bot)(-.283))+.004)],-.0085,.0085,'park',.0006);swivel(-.262,zb-.0046,.72,-.69)
    # web sling
    A=(0,.4010,-.0580);B_=(0,-.2480,zb-.0190)
    sweep([(0,.3965,-.0545),(0,.4035,-.0560),(0,.4020,-.0605),(0,.3900,-.0660),(0,.30,-.0955),(0,.15,-.1300),(0,0,-.1540),(0,-.13,-.1690),(0,-.2250,-.1745),(0,-.2460,zb-.0195),(0,-.2510,zb-.0170),(0,-.2460,zb-.0135)],.0154,.0011,'web',n=120,m=16,e=.35,name='sling')
    # fixed pins and screws that show
    for s_ in(1,-1):screw(s_*.0228,.0640,-.0628,.0026,s_,.3)
    return OBJ
def finish():
    """one mesh, welded, hard edges kept crisp by weighted normals"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in OBJ:o.select_set(True)
    bpy.context.view_layer.objects.active=OBJ[0];bpy.ops.object.join();o=bpy.context.object;o.name='garand';me=o.data
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=1e-6,edges=bm.edges);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);
    for e in bm.edges:e.smooth=len(e.link_faces)==2 and math.degrees(e.calc_face_angle(0))<42
    bm.to_mesh(me);bm.free();m=o.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=60;bpy.ops.object.modifier_apply(modifier='w');return o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);build();o=finish();me=o.data;me.calc_loop_triangles();V=np.array([v.co for v in me.vertices]);print('tris',len(me.loop_triangles),'verts',len(V),V.min(0),V.max(0),'length',np.ptp(V[:,1]));print([m.name for m in me.materials]);bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hq/garand/garand.blend')
