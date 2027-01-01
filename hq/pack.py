"""mesh pack: JSON header + quantised arrays"""
import numpy as np,json,struct
def write(path,meshes):
    H=[];B=b''
    def put(a):
        nonlocal B
        B+=b'\0'*((-len(B))%4);o=len(B);B+=a.tobytes();return[o,int(a.size),a.dtype.str]
    for name,m in meshes.items():
        X=m['X'];lo=X.min(0);hi=X.max(0);s=np.maximum(hi-lo,1e-6);n=len(X);p=np.zeros((n,4),'<u2');p[:,:3]=np.round((X-lo)/s*65535);p[:,3]=0
        N=np.zeros((n,4),'i1');N[:,:3]=np.round(m['N']*127);C=np.zeros((n,4),'u1');C[:,:3]=np.round(np.sqrt(np.clip(m['C'],0,1))*255);C[:,3]=m['m']*20 if 'G' not in m else m['m']+10*m['G']
        T=np.asarray(m['T']);h=dict(name=name,**({'gk':1} if 'G' in m else {}),n=n,lo=lo.tolist(),s=s.tolist(),p=put(p),N=put(N),c=put(C),i=put(T.astype('<u4' if n>65535 else '<u2').ravel()))
        for k in('J','W'):
            if k in m:h[k]=put(m[k])
        if 'D' in m:
            q=float(abs(m['D']).max()) or 1;h['dq']=q
            for k in range(m['D'].shape[1]):
                d=np.zeros((n,4),'i1');d[:,:3]=np.round(m['D'][:,k]/q*127);h['d%d'%k]=put(d)
        if 'uv' in m:h['uv']=put(m['uv'].astype('<f4'))
        H.append(h)
    j=json.dumps(H).encode();j+=b' '*((-len(j))%4);open(path,'wb').write(struct.pack('<I',len(j))+j+B);print(path,round((len(j)+len(B))/1e6,2),'MB',{h['name']:h['i'][1]//3 for h in H})
