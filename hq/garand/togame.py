"""baked.blend -> fps/a/garand.bin (whole rifle for soldiers and the ground; frame, bolt and trigger apart for your own hands) and gdp/tx/gun_garand_{c,n,o}"""
import bpy,numpy as np,sys
sys.path.insert(0,'/home/claude/hq');import pack
bpy.ops.wm.open_mainfile(filepath='baked.blend');me=bpy.data.objects['garand'].data;me.calc_loop_triangles()
nl=len(me.loops);V=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);li=np.zeros(nl,int);me.loops.foreach_get('vertex_index',li);N=np.zeros(nl*3);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3);uv=np.zeros(nl*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
T=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('loops',T);T=T.reshape(-1,3);pi=np.zeros(len(T),int);me.loop_triangles.foreach_get('polygon_index',pi);pt=np.zeros(len(me.polygons),int);me.attributes['part'].data.foreach_get('value',pt);pt=pt[pi]
X=V[li];X=np.c_[X[:,0],X[:,2]+.017,-X[:,1]];N=np.c_[N[:,0],N[:,2],-N[:,1]];uv=np.c_[uv[:,0],1-uv[:,1]]
PIV=np.array([0,.017-.0560,0.])
def sub(sel,off=0):
    t=T[sel];k=np.c_[np.round(X[t.ravel()],6),np.round(N[t.ravel()],2),np.round(uv[t.ravel()],5)];_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);l=t.ravel()[a];n=len(l)
    return dict(X=X[l]-off,N=N[l],C=np.ones((n,3)),m=np.full(n,10),T=b.reshape(-1,3),uv=uv[l])
a=X[T];print('wound outwards:',(np.einsum('ij,ij->i',np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),N[T].mean(1))>0).mean())
pack.write('/home/claude/fps/a/garand.bin',dict(garandN=sub(pt>=0),garandA=sub(pt==0),garandB=sub(pt==1),garandT=sub(pt==2,PIV)))
from PIL import Image
t='/home/claude/gdp/tx/gun_garand_';Image.open('g_color.png').convert('RGB').save(t+'c.jpg',quality=94,subsampling=0);Image.open('g_normal.png').convert('RGB').save(t+'n.jpg',quality=96,subsampling=0);Image.open('g_orm.png').convert('RGB').resize((2048,2048),Image.LANCZOS).save(t+'o.jpg',quality=93,subsampling=0)
