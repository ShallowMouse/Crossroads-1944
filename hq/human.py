"""MakeHuman base body (CC0) -> game skeleton rest pose, with 16-part weights."""
import numpy as np, json, os
D='/home/claude/hq/mh/makehuman-master/makehuman/data/'
def load():
    V=[];F=[];G=[];UV=[];FU=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        if l[:2]=='v ':V.append([float(x) for x in l.split()[1:4]])
        elif l[:3]=='vt ':UV.append([float(x) for x in l.split()[1:3]])
        elif l[:2]=='g ':g=l.split()[1]
        elif l[:2]=='f ':
            p=[q.split('/') for q in l.split()[1:]];F.append([int(q[0])-1 for q in p]);FU.append([int(q[1])-1 for q in p]);G.append(g)
    return np.array(V),F,FU,G,np.array(UV)
def target(V,name,w):
    p=D+'targets/'+name+'.target'
    for l in open(p):
        if l[0]=='#' or not l.strip():continue
        a=l.split();V[int(a[0])]+=w*np.array([float(x) for x in a[1:4]])
def nrm(v):return v/np.linalg.norm(v)
PARTS=['torso','hips','head','uarm0','farm0','hand0','thigh0','shin0','boot0','uarm1','farm1','hand1','thigh1','shin1','boot1'] # 0=left(+x),1=right
def part(b):
    s='0' if b.endswith('.L') else '1';n=b.split('.')[0]
    if n.startswith(('upperarm',)):return[('uarm'+s,1)]
    if n.startswith('lowerarm'):return[('farm'+s,1)]
    if n.startswith(('wrist','metacarpal','finger')):return[('hand'+s,1)]
    if n.startswith('upperleg'):return[('thigh'+s,1)]
    if n.startswith('lowerleg'):return[('shin'+s,1)]
    if n.startswith(('foot','toe')):return[('boot'+s,1)]
    if n.startswith(('clavicle','shoulder','breast')):return[('torso',1)]
    if n=='neck01':return[('torso',.8),('head',.2)]
    if n=='neck02':return[('torso',.35),('head',.65)]
    if n in('pelvis','root','spine05'):return[('hips',1)]
    if n=='spine04':return[('hips',.65),('torso',.35)]
    if n=='spine03':return[('hips',.2),('torso',.8)]
    if n.startswith('spine'):return[('torso',1)]
    return[('head',1)]
# game rest joints (left +x), arms a little away from the body
import math
A=math.radians(16)
che=np.array([0,1.47,0.]);pel=np.array([0,.95,0.])
J={'che':che,'pel':pel}
for s,q in((1,'0'),(-1,'1')):
    sh=che+[s*.185,-.035,0];el=sh+.29*np.array([s*math.sin(A),-math.cos(A),0]);ha=el+.27*np.array([s*math.sin(A*.7),-math.cos(A*.7),.0])
    hp=pel+[s*.095,-.05,0];kn=hp+.45*np.array([s*.03,-.9995,0]);ft=kn+.44*np.array([s*.03,-.9995,0])
    J.update({'sh'+q:sh,'el'+q:el,'ha'+q:ha,'hp'+q:hp,'kn'+q:kn,'ft'+q:ft})
HEAD=che+[0,.137+.05,.05]
def frame(o,y,z=(0,0,1)):
    y=nrm(np.array(y,float));x=nrm(np.cross(y,z));Z=np.cross(x,y);M=np.eye(4);M[:3,0]=x;M[:3,1]=y;M[:3,2]=Z;M[:3,3]=o;return M
def gframes():
    M={'torso':frame(che,(0,1,0)),'hips':frame(pel,(0,1,0)),'head':frame(HEAD,(0,1,0))}
    for q in'01':
        M['uarm'+q]=frame(J['sh'+q],J['sh'+q]-J['el'+q]);M['farm'+q]=frame(J['el'+q],J['el'+q]-J['ha'+q]);M['hand'+q]=frame(J['ha'+q],J['el'+q]-J['ha'+q])
        M['thigh'+q]=frame(J['hp'+q],J['hp'+q]-J['kn'+q]);M['shin'+q]=frame(J['kn'+q],J['kn'+q]-J['ft'+q]);M['boot'+q]=frame(J['ft'+q],(0,1,0))
    return M
THUMB=[.78,.45,.45]
import os as _os,json as _js
CR=[float(v) for v in _os.environ['CRADLE'].split(',')] if _os.environ.get('CRADLE') else None # open supporting hand: 3 finger bends, 3 thumb turns, spread
HP=_js.loads(_os.environ['HANDS']) if _os.environ.get('HANDS') else None
def rot(ax,a):
    ax=nrm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
WHO={'soldier':[('macrodetails/caucasian-male-young',1),('macrodetails/universal-male-young-averagemuscle-averageweight',.55),('macrodetails/universal-male-young-maxmuscle-averageweight',.45)],
 'man':[('macrodetails/caucasian-male-young',.3),('macrodetails/caucasian-male-old',.7),('macrodetails/universal-male-young-averagemuscle-averageweight',.8),('macrodetails/universal-male-old-averagemuscle-averageweight',.2)],
 'woman':[('macrodetails/caucasian-female-young',.62),('macrodetails/caucasian-female-old',.38),('macrodetails/universal-female-young-averagemuscle-averageweight',1)]}
def build(face=()):
    V,F,FU,G,UV=load()
    for n,w in(*WHO[_os.environ.get('WHO','soldier')],*face):target(V,n,w)
    V=V*.1
    jt={}
    for f,g in zip(F,G):
        if g.startswith('joint-'):jt.setdefault(g[6:],set()).update(f)
    C={k:V[list(v)].mean(0) for k,v in jt.items()}
    W=json.load(open(D+'rigs/default_weights.mhw'))['weights'];n=len(V);w=np.zeros((n,len(PARTS)))
    # curl the fingers round a gun stock
    sk=json.load(open(D+'rigs/default.mhskel'));B=sk['bones'];jj=sk['joints'];P=lambda j:V[jj[j]].mean(0)
    V0=V.copy();fr={}
    for q,s in(('L',1),('R',-1)):
        el=P(B['lowerarm01.'+q]['head']);wr=P(B['wrist.'+q]['head']);d=nrm(wr-el)
        kn=[P(B[f'finger{i}-1.{q}']['head']) for i in(2,5)];across=nrm(kn[1]-kn[0]) # index to little finger
        for i in range(1,6):
            T=np.eye(4)
            for k in(1,2,3):
                b=B[f'finger{i}-{k}.{q}'];h=P(b['head']);t=P(b['tail'])
                if i==1:
                    n_=nrm(np.cross(across,d));A_=[(d*s,THUMB[0]),(n_*s,THUMB[1]),(n_*s,THUMB[2])][k-1];ax,ang=A_
                else:ax=across*s;ang=[.95,1.05,.62][k-1]
                if CR and s==1:
                    if i==1:ang=CR[2+k]
                    else:ang=CR[k-1]*(1+.06*(i-3))

                if HP and q in HP: # fitted grip: [bend1,bend2,bend3,spread] per finger, thumb [roll,flex,tip,cmc]
                    v=HP[q][i-1];ang=v[k-1]
                Rm=rot(ax,ang)
                if HP and q in HP and k==1:Rm=Rm@rot(nrm(np.cross(across,d))*s,HP[q][i-1][3])
                R=np.eye(4);R[:3,:3]=Rm;R[:3,3]=h-R[:3,:3]@h;T=T@R;fr[f'finger{i}-{k}.{q}']=T.copy()
    acc=np.zeros_like(V);tw=np.zeros(n);h4=np.c_[V0,np.ones(n)]
    for b,l in W.items():
        l=np.array(l)
        if not len(l):continue
        ix=l[:,0].astype(int);T=fr.get(b);p=h4[ix] if T is None else h4[ix]@T.T
        acc[ix]+=p[:,:3]*l[:,1:2];tw[ix]+=l[:,1]
        for p_,k in part(b):w[ix,PARTS.index(p_)]+=l[:,1]*k
    ok=tw>0;V[ok]=acc[ok]/tw[ok,None];w[ok]/=w[ok].sum(1,keepdims=True)
    # move MakeHuman's bones onto the game's bones
    c=lambda k:V0[list(jt[k])].mean(0)
    M={}
    for q,s in(('0','l'),('1','r')):
        sh,el,ha=c(f'{s}-shoulder'),c(f'{s}-elbow'),c(f'{s}-hand');hp,kn,an=c(f'{s}-upper-leg'),c(f'{s}-knee'),c(f'{s}-ankle')
        M['uarm'+q]=(frame(sh,sh-el),np.linalg.norm(sh-el)/.29);M['farm'+q]=(frame(el,el-ha),np.linalg.norm(el-ha)/.27);M['hand'+q]=(frame(ha,el-ha),1)
        M['thigh'+q]=(frame(hp,hp-kn),np.linalg.norm(hp-kn)/.45);M['shin'+q]=(frame(kn,kn-an),np.linalg.norm(kn-an)/.44);M['boot'+q]=(frame(an,(0,1,0)),1)
    s0=(c('l-shoulder')+c('r-shoulder'))/2;h0=(c('l-upper-leg')+c('r-upper-leg'))/2
    ky=(s0[1]-h0[1])/(.52-.035+.05);kx=abs(c('l-shoulder')[0]-s0[0])/.185
    eye=(c('l-eye')+c('r-eye'))/2
    out=np.zeros((n,4));H=np.c_[V,np.ones(n)];g=gframes()
    for i,p in enumerate(PARTS):
        if p in M:
            m,ks=M[p];L=np.linalg.inv(m)@H.T;L[1]/=ks;X=g[p]@L
        elif p=='head':
            L=H.copy();L[:,:3]-=eye;L[:,:3]*=1.0;L[:,1]+=.0115;L[:,2]+=.078;X=g[p]@np.c_[L[:,:3],np.ones(n)].T
        else:
            Y=H.copy();Y[:,0]=(Y[:,0]-s0[0])/kx;Y[:,1]=(Y[:,1]-h0[1])/ky+(pel[1]-.05);Y[:,2]-=(s0[2]*.4+h0[2]*.6);X=Y.T
        out+=(X*w[:,i]).T
    return out[:,:3],F,FU,G,UV,w,ok,V0,C
if __name__=='__main__':
    V,F,FU,G,UV,w,ok,V0,C=build()
    print({g for g in G if not g.startswith('joint')});b=sorted({i for f,g in zip(F,G) if g=='body' for i in f});print(len(b),V[b].min(0),V[b].max(0),'shape height',(V0[b].max(0)-V0[b].min(0)))
