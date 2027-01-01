import sys;sys.path.insert(0,'/home/claude/hq')
import bpy,bmesh,numpy as np,human,time
from human import PARTS
B2=lambda X:X[:,[0,2,1]]*[1,-1,1]      # y-up -> blender
Y2=lambda X:X[:,[0,2,1]]*[1,1,-1]
V,F,FU,G,UV,W,ok,_,_=human.build()
body=[f for f,g in zip(F,G) if g=='body']
def mesh(name,X,faces,w=None):
    used=sorted({i for f in faces for i in f});r={a:b for b,a in enumerate(used)}
    me=bpy.data.meshes.new(name);me.from_pydata(B2(X[used]).tolist(),[],[[r[i] for i in f] for f in faces]);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if w is not None:
        for k,p in enumerate(PARTS):
            g=o.vertex_groups.new(name=p)
            for i,a in enumerate(used):
                if w[a,k]>.004:g.add([i],float(w[a,k]),'REPLACE')
    return o
def act(o):
    bpy.context.view_layer.objects.active=o
    for q in bpy.context.selected_objects:q.select_set(False)
    o.select_set(True)
def coords(o):
    a=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',a);return Y2(a.reshape(-1,3).astype(float))
def setc(o,X):o.data.vertices.foreach_set('co',B2(X).astype('f4').ravel());o.data.update()
def weights(o):
    w=np.zeros((len(o.data.vertices),len(PARTS)));ix={g.index:PARTS.index(g.name) for g in o.vertex_groups if g.name in PARTS}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in ix:w[v.index,ix[g.group]]=g.weight
    return w/np.maximum(w.sum(1,keepdims=True),1e-6)
def normals(o):
    a=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('normal',a);return Y2(a.reshape(-1,3).astype(float))
def smooth(o,n,f=.5):
    m=o.modifiers.new('s','SMOOTH');m.iterations=n;m.factor=f;act(o);bpy.ops.object.modifier_apply(modifier=m.name)
def garment(name,sel,off,pin,shrink,hem=None,frames=26,sub=2,sm=14,gather=None):
    t=time.time();fs=[f for f in body if all(sel[i] for i in f)];o=mesh(name,V,fs,W);act(o)
    if hem:
        bm=bmesh.new();bm.from_mesh(o.data);dl=bm.verts.layers.deform.verify();be=[e for e in bm.edges if e.is_boundary and abs((e.verts[0].co.z+e.verts[1].co.z)/2-hem['y'])<.09 and abs(e.verts[0].co.x)<.24]
        for k in range(hem['n']):
            r=bmesh.ops.extrude_edge_only(bm,edges=be);vs=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)];be=[e for e in r['geom'] if isinstance(e,bmesh.types.BMEdge)]
            for v in vs:v.co.z-=hem['h']/hem['n'];v.co.x*=1+hem['fl']/hem['n'];v.co.y*=1+hem['fl']*1.3/hem['n']
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    m=o.modifiers.new('d','SUBSURF');m.levels=m.render_levels=sub;bpy.ops.object.modifier_apply(modifier='d')
    smooth(o,sm*(4 if sub>1 else 1));X=coords(o);N=normals(o);w=weights(o);X=X+N*off(X,w)[:,None];setc(o,X);smooth(o,3);X=coords(o)
    if gather:X=gather(X,w);setc(o,X)
    p=pin(X,w);g=o.vertex_groups.new(name='PIN')
    for i in np.nonzero(p>.01)[0]:g.add([int(i)],float(p[i]),'REPLACE')
    c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=8;s.mass=.30;s.tension_stiffness=s.compression_stiffness=30;s.shear_stiffness=10;s.bending_stiffness=.35;s.tension_damping=s.compression_damping=12;s.air_damping=2;s.vertex_group_mass='PIN';s.pin_stiffness=1;s.shrink_min=shrink
    c.collision_settings.collision_quality=3;c.collision_settings.distance_min=.003;c.collision_settings.use_self_collision=False
    c.point_cache.frame_start=1;c.point_cache.frame_end=frames;sc=bpy.context.scene;sc.frame_end=frames
    for f in range(1,frames+1):sc.frame_set(f)
    act(o);bpy.ops.object.modifier_apply(modifier='c');smooth(o,1,.35);print(name,len(o.data.vertices),'%.0fs'%(time.time()-t),flush=True)
    X=coords(o);np.savez(f'/home/claude/hq/out/{name}H.npz',X=X,F=np.array([list(p.vertices) for p in o.data.polygons if len(p.vertices)==4]),W=weights(o));o.hide_render=True;o.hide_viewport=True;return o
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);b=mesh('body',V,body);b.modifiers.new('c','COLLISION');b.collision.thickness_outer=.004;b.collision.cloth_friction=12;return b
k=lambda w,*n:sum(w[:,PARTS.index(a)] for a in n)
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def along(X,a,b): # 0 at a, 1 at b
    d=b-a;return ((X-a)@d)/(d@d)
J=human.J
arm=lambda X,q:along(X,J['el'+q],J['ha'+q])
wk=W
def armsel(lim):
    s=np.zeros(len(V),bool)
    for q in'01':s|=(k(W,'farm'+q,'hand'+q)>.4)&(arm(V,q)<lim)
    return s
which=sys.argv[1:]
neck=(V[:,1]<1.60)
def jacket(name,off0,shr,hemh,sleeve,waist):
    reset();sel=((k(W,'torso','hips','uarm0','uarm1')>.5)|armsel(.97))&(V[:,1]>.905)&neck|armsel(.97)|(k(W,'uarm0','uarm1')>.4)
    sel&=~((k(W,'head')>.80)|(V[:,1]>1.548)|(k(W,'thigh0','thigh1')>.5)&(V[:,1]<.93))
    def off(X,w):
        o=np.full(len(X),off0)+.0035*k(w,'uarm0','uarm1','farm0','farm1')+.003*ss(1.2,1.35,X[:,1])*k(w,'torso')-.005*ss(1.47,1.53,X[:,1])+.007*ss(1.02,.93,X[:,1])*k(w,'hips','thigh0','thigh1')
        for q in'01':o-=sleeve*ss(.80,1.0,arm(X,q))*k(w,'farm'+q,'hand'+q)
        return o
    def pin(X,w):
        p=ss(1.50,1.53,X[:,1])*(k(w,'torso','head')>.5)*(np.abs(X[:,0])<.12)
        for q in'01':p=np.maximum(p,ss(.86,.93,arm(X,q))*k(w,'farm'+q,'hand'+q))
        tor=(k(w,'torso','hips')>.6);return np.maximum(p,waist*tor*np.exp(-((X[:,1]-1.035)/.022)**2))
    def gather(X,w):
        tor=k(w,'torso','hips');z=np.exp(-((X[:,1]-1.035)/.05)**2)*tor*waist;c=.012;X=X.copy();X[:,0]*=1-.09*z;X[:,2]=c+(X[:,2]-c)*(1-.09*z);return X
    garment(name,sel,off,pin,shr,dict(y=.92,h=hemh,n=6,fl=.10),gather=gather)
def trousers(name,off0,shr,blouse,bot):
    reset();sel=(k(W,'hips','thigh0','thigh1','shin0','shin1')>.4)&(V[:,1]<1.04)&(V[:,1]>bot)&(k(W,'hand0','hand1','farm0','farm1')<.2)
    def off(X,w):return off0+blouse*np.exp(-((X[:,1]-bot-.07)/.07)**2)-(.013+blouse*.3)*ss(bot+.035,bot,X[:,1])+.004*ss(.6,.8,X[:,1])
    def pin(X,w):return np.maximum(ss(1.0,1.03,X[:,1]),ss(bot+.03,bot+.01,X[:,1]))
    garment(name,sel,off,pin,shr)

# fine cloth for baking: cut larger than the man, so that it has to buckle
def garment_(name,sel,off,pin,shrink,hem=None,frames=26,sub=2,sm=14,gather=None,G0=garment):
    return G0(name,sel,off,pin,SH,hem=hem,frames=FR,sub=3,sm=sm,gather=gather)
garment=garment_
for n in which:
    SH,FR=(-.085,34)
    if n=='usj':jacket('usj',.0095,0,.14,.008,1)
    if n=='dej':jacket('dej',.0110,0,.21,.009,1)
    if n=='ust':trousers('ust',.0110,0,.013,.20)
    if n=='det':trousers('det',.0105,0,.003,.30)
