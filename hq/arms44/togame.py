"""baked mesh -> fps/a/w_<name>.bin (k+N whole, A frame, B bolt, T trigger, M magazine) and gdp/tx/gun_<name>_{c,n,o}"""
import numpy as np,sys
sys.path.insert(0,'/home/claude/hq');import pack
from PIL import Image
def go(me,Q,name,W):
    me.calc_loop_triangles();nl=len(me.loops);V=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);li=np.zeros(nl,int);me.loops.foreach_get('vertex_index',li);N=np.zeros(nl*3);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3);uv=np.zeros(nl*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
    T=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('loops',T);T=T.reshape(-1,3);pi=np.zeros(len(T),int);me.loop_triangles.foreach_get('polygon_index',pi);pt=np.zeros(len(me.polygons),int);me.attributes['part'].data.foreach_get('value',pt);pt=pt[pi]
    X=V[li];X=np.c_[X[:,0],X[:,2]+.017,-X[:,1]];N=np.c_[N[:,0],N[:,2],-N[:,1]];uv=np.c_[uv[:,0],1-uv[:,1]]
    PV=Q.PIVOT if hasattr(Q,'PIVOT') else (0,0);PIV=np.array([0,.017+PV[1],-PV[0]]);KEY=getattr(Q,'KEY',name)
    def sub(sel,off=0):
        t=T[sel];k=np.c_[np.round(X[t.ravel()],6),np.round(N[t.ravel()],2),np.round(uv[t.ravel()],5)];_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);l=t.ravel()[a];n=len(l)
        return dict(X=X[l]-off,N=N[l],C=np.ones((n,3)),m=np.full(n,10),T=b.reshape(-1,3),uv=uv[l])
    a=X[T];print('outwards',(np.einsum('ij,ij->i',np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),N[T].mean(1))>0).mean().round(3))
    d={KEY+'N':sub(pt>=0),KEY+'A':sub(pt==0)}
    for p,c in((1,'B'),(2,'T'),(3,'M')):
        if (pt==p).any():d[KEY+c]=sub(pt==p,PIV if p==2 else 0)
    if getattr(Q,'BAY',0):d['bayA']=sub(pt==4)
    pack.write(f'/home/claude/fps/a/w_{name}.bin',d);t=f'/home/claude/gdp/tx/gun_{name}_';R=getattr(Q,'RES',4096)
    def sv(a,b,q,r):
        i=Image.open(W+a).convert('RGB');i=i if i.width<=r else i.resize((r,r),Image.LANCZOS);i.save(t+b,quality=q,subsampling=0)
    sv('g_color.png','c.jpg',94,R);sv('g_normal.png','n.jpg',96,R);sv('g_orm.png','o.jpg',93,R//2)
