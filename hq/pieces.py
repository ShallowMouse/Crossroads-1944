import sys;sys.path.insert(0,'/home/claude/hq')
import bpy,numpy as np,math
from kitlib import *
from soldier_n import noise
import pack
W_='#ffffff';out={}
def b(w,h,d,x,y,z,c=W_,r=.003,m=PW,R=None,seg=1):
    o=rbox(w,h,d,r,c,m,seg)
    if R is not None:o.tr(R)
    return o.tr(None,(x,y,z))
def fin(n,l,dims,occ_=None,aod=.25,wear=.10):
    o=join([a if getattr(a,'hard',0) else weld(a) for a in l]);T=o.tri();N=vnorm(o.X,T);k=ao(o.X,N,bvh(o.X,T.tolist()),40,aod);o.C=np.clip(o.C*(1+wear*noise(o.X,30,2)+wear*.6*noise(o.X,120,4))[:,None]*(.35+.65*k)[:,None],0,1);cap=dict(win=2600,shut=1500,door=2600,crate=3200,chim=5200,gut=260,pipe=260).get(n)
    if cap and len(T)>cap:
        from soldier_n import dec1
        q=dec1(o,N,cap/len(T));o=M(q['X'],q['T'].tolist(),q['C'],q['m']);T=q['T'];N=q['N']
    X=o.X/np.array(dims);N=N*np.array(dims);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);out[n]=dict(X=X,N=N,C=o.C,m=o.m,T=T);print(n,len(T),flush=True)
# every piece is scaled to a unit box; the instance matrix gives it its real size
def win():
    w,h=1.05,1.5;l=[b(.055,h,.09,s*(w/2-.0275),0,0) for s in(1,-1)]+[b(w,.055,.09,0,s*(h/2-.0275),0) for s in(1,-1)]
    for s in(1,-1):
        cx=s*(w/4-.012);lw=w/2-.062;l+=[b(.046,h-.12,.042,cx+q*(lw/2-.023),0,.012) for q in(1,-1)]+[b(lw,.05,.042,cx,q*(h/2-.085),.012) for q in(1,-1)]+[b(lw-.08,.022,.030,cx,y,.012,r=.004) for y in(-h/6+.0,h/6)]
        l+=[cyl(.007,-.035,.035,.002,8,'#555555',BM,'y').tr(None,(s*(w/2-.058),y,.040)) for y in(-.45,.45)]
    l+=[b(.034,h-.10,.030,0,0,.038,r=.008),cyl(.006,-h/2+.1,h/2-.1,.002,8,'#777777',BM,'y').tr(None,(0,0,.060)),b(.020,.075,.014,0,.02,.066,'#777777',.004,BM)]
    fin('win',l,(w,h,.14))
def shut():
    w,h=.53,1.5;l=[b(.062,h,.034,s*(w/2-.031),0,0) for s in(1,-1)]+[b(w-.10,.085,.034,0,y,0) for y in(h/2-.0425,-h/2+.0425,.0)]
    for a,e in((-h/2+.095,-.05),(.05,h/2-.095)):
        for y in np.arange(a,e,.043):l.append(b(w-.115,.050,.0085,0,y+.012,0,r=.002,R=Rx(-.70)))
    l+=[b(w*.62,.034,.006,-w*.18,y,.021,'#444444',.002,BM) for y in(h/2-.16,-h/2+.16)]
    fin('shut',l,(w,h,.05),aod=.08)
def door():
    w,h=.62,2.2;l=[b(w,h,.030,0,0,0)]+[b(.085,h,.044,s*(w/2-.0425),0,0) for s in(1,-1)]+[b(w-.15,.10,.044,0,y,0) for y in(h/2-.05,-h/2+.09,-.10,.42)]
    for y0,y1 in((-h/2+.16,-.17),(-.03,.35)):
        l.append(b(w-.26,(y1-y0)-.07,.050,0,(y0+y1)/2,0,r=.012,seg=2));l+=[b(w-.18,.016,.052,0,y,0,r=.005) for y in(y0+.012,y1-.012)]
    l+=[lathe([(1e-6,.075),(.018,.072),(.027,.055),(.022,.038),(.010,.030),(.010,.015),(.022,.013),(.022,.0)],16,'#8a7440',BM).tr(None,(w/2-.055,-.03,.015)),b(.05,.20,.006,w/2-.055,-.05,.023,'#8a7440',.003,BM)]
    fin('door',l,(w,h,.12))
def stone(n,dims,amp,seg,f):
    o=weld(rbox(*dims,.016,'#e8dcc0',PW,1));T=o.tri();N=vnorm(o.X,T);X=o.X;d=amp*noise(X,f,3)+amp*.5*noise(X,f*3.1,5);o.X=X+N*np.clip(d,-amp*1.6,amp*1.6)[:,None];o.C=o.C*(1+.09*noise(X,f*1.3,9)+.07*noise(X,f*6,2))[:,None];fin(n,[o],dims,aod=.03,wear=.05)
def gut():# one metre of zinc gutter with a bracket
    a=np.linspace(0,math.pi,11);P=[];r=.062
    for x in(-.5,.5):P.append([[x,-math.sin(t)*r,math.cos(t)*r] for t in a]+[[x,-math.sin(t)*(r-.004),math.cos(t)*(r-.004)] for t in a[::-1]])
    X,F=grid(np.array(P),cv=True);o=M(X,F,'#9aa0a2',PW);o2=M(X.copy(),[f[::-1] for f in F],'#9aa0a2',PW)
    l=[o if (vnorm(X,o.tri())*(X*[0,1,1])).sum()>0 else o2,tube([(-.5,.002,r+.004),(.5,.002,r+.004)],.008,8,3,'#9aa0a2',PW),tube([(0,.012,r+.01)]+[(0,-math.sin(t)*(r+.004),math.cos(t)*(r+.004)) for t in a]+[(0,.05,-r-.004)],.005,6,24,'#6d7072',BM)];fin('gut',l,(1,.13,.14),aod=.1)
def pipe_():
    l=[cyl(.042,-.5,.5,.004,16,'#9aa0a2',PW,'y')]+[cyl(.048,y-.018,y+.018,.004,16,'#8b9092',PW,'y') for y in(-.42,.1)]+[b(.03,.02,.06,0,.1,-.045,'#6d7072',.004,BM)];fin('pipe',l,(.1,1,.1),aod=.1)
def chim():
    w,h,d=.62,1.9,.92;l=[];r=np.random.default_rng(3)
    for k in range(25):
        y=-h/2+.0375+k*.076
        if y>h/2-.22:break
        ox=(k%2)*.11
        for s in(1,-1):
            for i in range(-2,3):
                x=i*.225+ox-.05
                if abs(x)<w/2-.02:l.append(b(min(.215,.215),.066,.11,np.clip(x,-w/2+.1,w/2-.1),y,s*(d/2-.055)+r.normal()*.0015,'#a0644c' if r.random()<.8 else '#7c4a3a',.006,PW))
            for i in range(-2,3):
                z=i*.225-ox+.05
                if abs(z)<d/2-.14:l.append(b(.11,.066,.215,s*(w/2-.055)+r.normal()*.0015,y,z,'#a5694f' if r.random()<.8 else '#7c4a3a',.006,PW))
    l+=[b(w-.02,h-.2,d-.02,0,-.1,0,'#a89c86',.004,PW),b(w+.07,.09,d+.07,0,h/2-.20,0,'#b5aa92',.016,PW,seg=2),b(w+.02,.07,d+.02,0,h/2-.13,0,'#b0a58d',.012,PW,seg=2)]
    for z in(-.22,.22):l.append(lathe([(.085,-.1),(.105,-.1),(.090,.10),(.100,.12),(.100,.15),(.080,.15),(.070,.10),(.075,-.1),(.085,-.1)],18,'#a55f42',PW,'y').tr(None,(0,h/2-.0,z)))
    fin('chim',l,(w,h,d),aod=.15,wear=.14)
def flat(w,h,d,c):
    X=[];F=[]
    for ax,s in((1,1),(0,1),(0,-1),(2,1),(2,-1)):
        u,v=(ax+1)%3,(ax+2)%3;H=np.array([w,h,d])/2;k=len(X)
        for a,e in((-1,-1),(1,-1),(1,1),(-1,1)):p=np.zeros(3);p[ax]=s*H[ax];p[u]=a*H[u];p[v]=e*H[v];X.append(p)
        F.append((k,k+1,k+2,k+3) if s>0 else (k+3,k+2,k+1,k))
    o=M(X,F,c,PW);o.hard=True;return o
def slates():# 1.5 m square of roof, slope lies in x (up is +x), thickness y
    r=np.random.default_rng(6);l=[b(1.5,.03,1.5,0,-.03,0,'#2c2b2a',.002,PW)];nx,nz=9,7
    for i in range(nx):
        for j in range(-1,nz+1):
            z=(j+.5*(i%2))*1.5/nz-.75+1.5/nz/2;w=1.5/nz-.006;x=-.75+(i+.5)*1.5/nx;z0,z1=max(-.75,z-w/2),min(.75,z+w/2)
            if z1-z0<.02 or r.random()<.006:continue
            t=r.normal();c=np.clip(np.array([.060,.068,.080])*(1+.20*t)+np.array([.010,.004,-.004])*max(0,r.normal()),.02,.2);o=flat(1.5/nx+.05,.012,z1-z0,c);o.tr(Rz(.075+r.normal()*.010)@Ry(r.normal()*.006)).tr(None,(x-.01+r.normal()*.003,.006+r.normal()*.0012,(z0+z1)/2));l.append(o)
    fin('slates',l,(1.5,.06,1.5),aod=.05,wear=.10)
def bag():
    n,m_=26,20;P=np.zeros((n+1,m_,3))
    for i in range(n+1):
        u=i/n*2-1
        for j in range(m_):
            t=j/m_*2*math.pi;e=lambda v,k:math.copysign(abs(v)**k,v);w=(1-abs(u)**5.5)**.42;x=.30*u;y=.105*e(math.sin(t),.72)*w*(1-.12*u*u);z=.180*e(math.cos(t),.72)*(w*.75+.25*(1-abs(u)**14));P[i,j]=[x,y,z]
    X,F=grid(P,cv=True);o=M(X,F,'#a3906a',WB);N=vnorm(X,o.tri());
    if (N*X).sum()<0:o.F=[f[::-1] for f in o.F];N=-N
    pu=np.exp(-((abs(X[:,0])-.26)/.03)**2);o.X=X+N*(.006*noise(X,14,3)+.0035*noise(X,40,5)-.010*pu*np.abs(np.sin(np.arctan2(X[:,1],X[:,2])*7)))[:,None];l=[o,tube([(.262,.055*math.sin(t),.09*math.cos(t)) for t in np.linspace(0,6.28,16)],.004,6,30,'#6d5c3e',WB)]
    fin('bag',l,(1,1,1),aod=.15,wear=.08)
def crate():
    l=[];r=np.random.default_rng(2)
    for ax in range(3):
        for s in(1,-1):
            for i in range(5):
                q=-.5+.1+i*.2;d=[0,0,0];p=[0,0,0];u=(ax+1)%3;v=(ax+2)%3;d[ax]=.024;d[u]=.190;d[v]=.95;p[ax]=s*.472;p[u]=q;l.append(b(*d,*p,W_ if r.random()<.7 else '#d9d2c4',.004,WD))
            for q in(-.42,.42):
                d=[0,0,0];p=[0,0,0];u=(ax+1)%3;v=(ax+2)%3;d[ax]=.026;d[u]=1. if ax!=2 else .95;d[v]=.105;p[ax]=s*.492;p[v]=q;l.append(b(*d,*p,'#e6e0d2',.005,WD))
                for k in(-.4,-.2,0,.2,.4):
                    e=[0,0,0];e[ax]=s*.506;e[v]=q;e[u]=k;o=cyl(.007,-.002,.002,.001,8,'#4a4540',BM,'xyz'[ax]);l.append(o.tr(None,e))
    fin('crate',l,(1,1,1),aod=.12)
def tree(name,seed,H_,spread,nb,leaf,first,cap=5200):
    r=np.random.default_rng(seed);l=[];tips=[]
    def grow(p,d,L,rad,lv):
        n=6;P=[p];q=p.copy();e=d.copy()
        for i in range(n):e=e+r.normal(size=3)*(.10+.07*lv)+np.array([0,.05 if lv else .06,0]);e/=np.linalg.norm(e);q=q+e*L/n;P.append(q.copy())
        if rad>.012:l.append(tube(P,np.linspace(rad,rad*.52,7),max(5,14-3*lv),n*3 if lv<2 else n+1,'#6a5a48',WD))
        if lv>=3:
            for t in np.linspace(.15,1,5):tips.append((np.array(P)[int(t*n)],e.copy()))
            return
        k=nb[lv]
        for i in range(k):
            t=(first if lv==0 else .30)+(1-(first if lv==0 else .30))*(i+r.random()*.7)/k;pp=np.array(P)[min(n,int(t*n))]*(1-(t*n%1))+np.array(P)[min(n,int(t*n)+1)]*(t*n%1);a=i*2.4+r.random()*.8;s=np.cross(e,[0,1,.13]);s/=np.linalg.norm(s);u=np.cross(e,s);o=s*math.cos(a)+u*math.sin(a);dd=e*(.45+.25*(lv>0))+o*spread*(1.15-.35*t);dd/=np.linalg.norm(dd);grow(pp,dd,L*(.62 if lv else .60)*(1.15-.45*t),rad*(1-.42*t)*.52,lv+1)
        tips.append((np.array(P)[-1],e.copy()))
    grow(np.array([0,-.3,0]),np.array([.03,1,.02]),H_*.62,H_*.024,0)
    o=join([weld(a) for a in l]);b_=o.X[:,1]<.5;an=np.arctan2(o.X[:,2],o.X[:,0]);o.X[:,[0,2]]*=(1+.45*np.exp(-((o.X[:,1]+.25)/.35).clip(0)**1.0)*(np.hypot(o.X[:,0],o.X[:,2])<.6)*(1+.25*np.sin(an*5)))[:,None];T=o.tri();N=vnorm(o.X,T);o.C=np.clip(o.C*(1+.22*noise(o.X,9,2)+.16*noise(o.X*[1,.25,1],60,4))[:,None],0,1);
    from soldier_n import dec1
    if len(T)>cap:out[name+'B']=dec1(o,N,cap/len(T))
    else:out[name+'B']=dict(X=o.X,N=N,C=o.C,m=o.m,T=T)
    out[name+'FB']=dec1(o,N,max(.02,420/len(T)))
    tp=np.array([t[0] for t in tips]);c=tp.mean(0);c[1]-=H_*.06
    for far in(0,1):
     X=[];Nn=[];UV=[];C=[];F=[]
     for (p,d) in (tips[::max(1,len(tips)//330)] if far else tips):
        for q in range(1 if far else leaf[1]):
            s=leaf[0]*r.uniform(.75,1.25)*(1.75 if far else 1);a=r.normal(size=3);a/=np.linalg.norm(a);dr=d*.5+a*.9+np.array([0,-.25,0]);dr/=np.linalg.norm(dr);w=np.cross(dr,r.normal(size=3));w/=np.linalg.norm(w);n0=np.cross(w,dr);k=len(X);o_=p+a*leaf[0]*.18
            for i,(x,y) in enumerate(((-.5,0),(.5,0),(-.5,.5),(.5,.5),(-.5,1),(.5,1))):
                v=o_+w*x*s+dr*y*s-n0*.16*s*y*y;X.append(v);nn=(v-c)/np.linalg.norm(v-c)*.8+n0*np.sign(n0@(v-c)+1e-6)*.35+np.array([0,.25,0]);Nn.append(nn/np.linalg.norm(nn));UV.append((x+.5+(q%2),y));dep=np.linalg.norm((v-c)/np.array([H_*.36,H_*.36,H_*.36]));C.append(np.full(3,np.clip(.22+.62*dep,.2,1.)**1.0*r.uniform(.9,1.1)))
            F+=[(k,k+1,k+3),(k,k+3,k+2),(k+2,k+3,k+5),(k+2,k+5,k+4)]
     UV=np.array(UV);UV[:,0]*=.5;out[name+('FL' if far else 'L')]=dict(X=np.array(X),N=np.array(Nn),C=np.array(C),m=np.zeros(len(X),int),T=np.array(F),uv=UV);print(name,len(T),len(F))
def leaves():
    from PIL import Image,ImageDraw,ImageFilter
    S=2048
    for nm,shape,cols in(('oak','oak',((62,84,34),(88,108,46),(48,68,28))),('hed','hed',((66,92,36),(98,120,50),(50,74,30)))):
        im=Image.new('RGBA',(S,S//1),(70,90,38,0));r=np.random.default_rng(5 if nm=='oak' else 9)
        for half in(0,1):
            cx=S//4+half*S//2;d=ImageDraw.Draw(im);st=[]
            def twig(x,y,a,L,w,lv):
                n=9;pts=[(x,y)]
                for i in range(n):a+=r.normal()*.07;x+=math.sin(a)*L/n;y-=math.cos(a)*L/n;pts.append((x,y))
                d.line(pts,fill=(84,70,48,255),width=int(w),joint='curve')
                for i,(px,py) in enumerate(pts[1:],1):
                    for s in(1,-1):
                        if lv==0 and i in(2,4,6) and r.random()<.9:twig(px,py,a+s*r.uniform(.6,1.0),L*r.uniform(.34,.52),w*.6,1)
                        st.append((px,py,a+s*r.uniform(.5,1.15),r.uniform(.75,1.15)))
                st.append((x,y,a,1.1))
            twig(cx,S-20,0,S*.80,13,0)
            for (px,py,a,k) in sorted(st,key=lambda q:q[1]*0+r.random()):
                L=(150 if shape=='oak' else 112)*k;W=L*(.27 if shape=='oak' else .25);n=40;up=[];lo=[]
                for i in range(n+1):
                    t=i/n;wd=W*math.sin(math.pi*t**(.85))**.8*((1+.20*math.sin(t*22)) if shape=='oak' else (1+.05*math.sin(t*60)));up.append((t,wd));lo.append((t,-wd))
                bend=r.normal()*.25;P=lambda t,o:(px+math.sin(a+bend*t)*L*(t+.06)+math.cos(a+bend*t)*o,py-math.cos(a+bend*t)*L*(t+.06)+math.sin(a+bend*t)*o)
                c=np.array(cols[r.integers(3)])*r.uniform(.72,1.22);yl=r.random();c=c+np.array([26,16,-2])*(yl>.86);c1=tuple(int(np.clip(v,0,255)) for v in c)+(255,);c2=tuple(int(np.clip(v*.80,0,255)) for v in c)+(255,);c3=tuple(int(np.clip(v*1.32+8,0,255)) for v in c)+(255,)
                d.line([P(-.06,0),P(.05,0)],fill=(96,88,50,255),width=4);d.polygon([P(t,o) for t,o in up]+[P(t,o) for t,o in lo[::-1]],fill=c1);d.polygon([P(t,o) for t,o in up]+[P(t,0) for t,o in lo[::-1]],fill=c2);d.line([P(t/10,0) for t in range(11)],fill=c3,width=4)
                for t in(.2,.35,.5,.65,.8):
                    for s in(1,-1):d.line([P(t,0),P(min(1,t+.13),s*W*.72*math.sin(math.pi*t**.85))],fill=c3,width=2)
        a=np.array(im).astype(float);al=a[...,3:]/255;bg=np.array([64,84,36.]);rgb=a[...,:3]*al+bg*(1-al);Image.fromarray(np.dstack([rgb,a[...,3]]).astype('u1')).resize((1024,1024),Image.LANCZOS).save(f'/home/claude/hq/out/tex/leaf_{nm}.png')
    # a tuft of meadow grass
    S=1024;im=Image.new('RGBA',(S*2,S),(96,108,52,0));d=ImageDraw.Draw(im);r=np.random.default_rng(3)
    for q in range(330):
        e=np.clip(r.normal()*.42,-1,1);x=S+e*S*.80;h=S*r.uniform(.30,.97)*(1-.55*abs(e));lean=e*170+r.normal()*70;w=r.uniform(7,15);k=r.uniform(.60,1.25);dry=r.random()<.24;c=np.array([150,136,78] if dry else [92,112,46])*k;L_=[];R_=[]
        for i in range(15):
            t=i/14;px=x+lean*t*t;py=S-h*t*(1-.08*t*abs(lean)/100);ww=w*(1-t)**.75;L_.append((px-ww,py));R_.append((px+ww,py))
        c1=tuple(int(v) for v in np.clip(c,0,255))+(255,);c2=tuple(int(v) for v in np.clip(c*.76,0,255))+(255,);d.polygon(L_+R_[::-1],fill=c1);d.polygon(L_+[((a_[0]+b_[0])/2,a_[1]) for a_,b_ in zip(L_,R_)][::-1],fill=c2)
        if r.random()<.10:
            for i in range(14):d.ellipse([L_[-1][0]-8+abs(r.normal())*4,L_[-1][1]+i*7-8,L_[-1][0]+8,L_[-1][1]+i*7+6],fill=(158,144,96,255))
    a=np.array(im).astype(float);al=a[...,3:]/255;rgb=a[...,:3]*al+np.array([92,104,50.])*(1-al);Image.fromarray(np.dstack([rgb,a[...,3]]).astype('u1')).resize((1024,512),Image.LANCZOS).save('/home/claude/hq/out/tex/tuft.png')
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    win();shut();door();gut();pipe_();chim();slates();bag();crate();stone('quoin',(.52,.40,.34),.0045,.05,9);stone('sill',(1.3,.12,.26),.003,.06,10);stone('kerb',(1.0,.24,.20),.005,.06,8);stone('ash',(.9,.32,.30),.003,.06,8)
    tree('oak',4,10.5,.95,(7,5,4),(.78,3),.26);tree('elm',8,12.,.72,(8,5,4),(.80,3),.22);tree('apple',6,4.6,1.25,(6,5,4),(.42,3),.30);tree('bush',12,2.9,1.5,(6,4,2),(.66,2),.04,cap=700)
    leaves();pack.write('/home/claude/hq/out/town.bin',out)
    np.savez('/home/claude/hq/out/town_view.npz',**{f'{a}_{q}':v for a,c in out.items() for q,v in c.items()})
