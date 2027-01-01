"""turns every closed piece that was built inside out the right way round, in the packed files themselves"""
import numpy as np,json,struct,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for p in sys.argv[1:]:
    b=bytearray(open(p,'rb').read());n=struct.unpack('<I',b[:4])[0];H=json.loads(b[4:4+n]);o0=4+n;tot=0;fx={}
    for h in H:
        A=lambda a:np.frombuffer(b,a[2],a[1],o0+a[0])
        if 'i' not in h:continue
        q=A(h['p']).reshape(-1,4)[:,:3];X=np.array(h['lo'])+q/65535*np.array(h['s']);I=A(h['i']).reshape(-1,3);N=A(h['N']).reshape(-1,4)
        u,iv=np.unique(q,axis=0,return_inverse=True);iv=iv.ravel();t=iv[I];ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t2=t[ok];m=len(u)
        if not len(t2):continue
        U=np.array(h['lo'])+u/65535*np.array(h['s']);g=coo_matrix((np.ones(len(t2)*2),(np.r_[t2[:,0],t2[:,1]],np.r_[t2[:,1],t2[:,2]])),shape=(m,m));nc,l=connected_components(g,False);lt=l[t2[:,0]];cen=np.stack([np.bincount(l,U[:,i],nc) for i in range(3)],1)/np.bincount(l,minlength=nc)[:,None]
        a,c,d=(U[t2[:,i]]-cen[lt] for i in range(3));v=np.bincount(lt,np.einsum('ij,ij->i',np.cross(a,c),d),nc)/6;e=np.sort(np.r_[t2[:,[0,1]],t2[:,[1,2]],t2[:,[2,0]]],1);eu,ec=np.unique(e,axis=0,return_counts=True);op=np.bincount(l[eu[ec!=2][:,0]],minlength=nc)/np.maximum(np.bincount(l[eu[:,0]],minlength=nc),1)
        bad=(v<-4e-7)&(op<.02)
        if not bad.any():continue
        fx[h['name']]=int(bad.sum());bt=bad[l[t[:,0]]];J=I.copy();J[bt]=J[bt][:,[0,2,1]];fn=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]);bv=bad[l[iv]];M=N.copy();s=np.einsum('ij,ij->i',fn[bt],N[I[bt]][:,:,:3].sum(1).astype(float)).sum()
        if s>0:M[bv,:3]=-M[bv,:3]
        b[o0+h['i'][0]:o0+h['i'][0]+J.nbytes]=J.tobytes();b[o0+h['N'][0]:o0+h['N'][0]+M.nbytes]=M.tobytes()
    open(p,'wb').write(b);print(p,sum(fx.values()),dict(list(fx.items())[:12]))
