"""November 1918: the New Zealand Rifle Brigade in service dress and 1908 webbing, and the German infantry in field grey."""
from soldier import *
import soldier as S
KH,KD='#6f6546','#7a6f4c'
def puttees(col):
    """ankle boots with cloth wound up the shin"""
    R=boots(.345,'#4a3020',False,150)
    for o in(R[0],R[3]):
        X=o.X;y=X[:,1];k=y>.105;N=vnorm(X,o.tri());a=np.arctan2(X[:,0]-X[k,0].mean(),X[:,2]-X[k,2].mean());ph=(y/.036+a/(2*math.pi))%1
        X[k]+=(N*(.0048*(1-ph)*np.clip(ph/.06,0,1)+.0012+.0008*noise(X,30,9))[:,None])[k];c=np.tile(lin(col),(len(X),1))*(1+.12*noise(X,60,3)-.35*np.exp(-(ph/.10)**2)-.10*np.exp(-((1-ph)/.08)**2))[:,None];md=(.55*ss(.26,.10,y+.05*noise(X,18,4)))[:,None];c=c*(1-md)+lin('#5d4e39')*md;o.C[k]=np.clip(c[k],0,1);o.m=np.array(o.m);o.m[k]=CL;o.lod=(.7,.10,.03)
    return R
def onhead(R):
    for k in R:k.X=k.X+HM[:3,3]+[0,.018,0]*np.where((k.X[:,1:2]>.02),1,.0+np.clip((k.X[:,1:2]+.10)/.12,0,1));k.W=np.tile(one(('head',1)),(len(k.X),1))
    return R
def brodie():
    pr=[(.0,.176),(.20,.1745),(.42,.168),(.62,.156),(.79,.138),(.90,.116),(.955,.092),(.985,.074),(1.03,.064),(1.12,.0595),(1.24,.0560),(1.36,.0530),(1.385,.0515),(1.38,.0498),(1.24,.0530),(1.05,.0600),(.955,.072),(.92,.092),(.86,.116),(.75,.136),(.58,.153),(.30,.166),(.0,.170)];p=np.array(pr);q=spline(p,60);a=np.arange(56)/56*2*math.pi;P_=np.zeros((60,56,3))
    for i,(r_,y) in enumerate(q):
        r_=max(r_,1e-4);w=.104*r_;l=.122*r_ if r_<1 else .122+(r_-1)*.104;P_[i]=np.c_[np.sin(a)*w,y-.012*(r_>1)*(r_-1)*np.abs(np.sin(a))*2.,np.cos(a)*l-.004]
    X,f=grid(P_,cv=True);o=M(X,f,'#59583c',PM);N=vnorm(X,o.tri())
    if (N[:56*20]*(X[:56*20]-[0,.05,0])).sum()<0:o.F=[g[::-1] for g in o.F]
    inn=np.arange(len(X))>=56*36;o.C[inn]=lin('#2c2820');o.C=np.clip(o.C*(1+.16*noise(X,30,3)+.12*noise(X,190,4))[:,None],0,1);o.lod=(1,.5,.2);R=[o]
    hx=lambda s:[(s*.094,.062,.004),(s*.088,.0,.016),(s*.078,-.045,.032),(s*.058,-.086,.058),(s*.028,-.110,.084),(0,-.116,.090)]
    for s in(1,-1):
        P2=spline(hx(s),16);N2=np.array([[s*.9,-.1-.6*i/15,.5*i/15] for i in range(16)]);N2/=np.linalg.norm(N2,axis=1,keepdims=True);k=ribbon(P2,N2,.015,.0018,'#4a3626',LE)
        if (vnorm(k.X,k.tri())*np.repeat(N2,7,0)).sum()<0:k.F=[g[::-1] for g in k.F]
        k.lod=(1,.5,0);k.ds=True;R.append(k)
    return onhead(R)
def stahl():
    R=S.helmet(False);n_=72;a=np.arange(n_)/n_*2*math.pi;rows=[];hw,hl=.1165,.1365
    # M1916: a high dome, a peak over the brow, a step at the temple, and a deep skirt over ears and neck
    th=np.abs((a+math.pi)%(2*math.pi)-math.pi);st=ss(.86,1.22,th);rim=.052*(1-st)+st*(.006-.020*ss(1.5,3.0,th));fl=.030*ss(.95,.55,th)+.007+.022*ss(1.7,2.9,th);fl=(np.roll(fl,1)+2*fl+np.roll(fl,-1))/4
    for e in np.linspace(0,1,15):ph=e*math.pi/2;q=math.sin(ph)**.86;rows.append(np.c_[np.sin(a)*hw*q,np.full(n_,.066+math.cos(ph)*.122),np.cos(a)*hl*q-.004])
    for e in(.2,.45,.7,.88,1.):y=.066+(rim-.066)*e;k_=fl*e**2.0;rows.append(np.c_[np.sin(a)*(hw+k_),y,np.cos(a)*(hl+k_)-.004])
    top=np.array(rows);lip=top[-1:]+[0,-.0028,0];inn=top[::-1]*[.972,1,.972]-[0,.0035,0];X,f=grid(np.concatenate([top,lip,inn]),cv=True);o=M(X,f,'#565c48',PM);N=vnorm(X,o.tri())
    if (N[:n_*10]*(X[:n_*10]-[0,.05,0])).sum()<0:o.F=[g[::-1] for g in o.F]
    o.C[np.arange(len(X))>=n_*21]=lin('#2a261f');o.C=np.clip(o.C*(1+.15*noise(X,30,3)+.12*noise(X,150,4))[:,None],0,1);o.lod=(1,.5,.2);onhead([o]);R[0]=o;L=[]
    for s in(1,-1):L.append(cyl(.0105,s*.117 if s>0 else -.134,s*.134 if s>0 else -.117,.002,16,'#4d5340',PM,'x').tr(None,(0,.088,.020)))
    for k in onhead(L):k.lod=(1,.5,0);R.append(k)
    return R
def build18(us):
    R=[];JC=KH if us else '#6c7061';TC='#6a6143' if us else '#5f6468'
    ja=cloth('usj' if us else 'dej',JC);tr_=cloth('ust',TC,cut=.84,shrink=.006,lod=(.34,.07,.018));skirtw(ja,.45);skirtw(tr_,0)
    # breeches drawn in below the knee to go under the puttees
    if 1:
        X=tr_.X
        for q in'01':
            a,b=J['ft'+q],J['kn'+q];s=1 if q=='0' else -1;k=(X[:,0]*s>0)&(X[:,1]<.43);t=((X[:,1]-a[1])/(b[1]-a[1]))[:,None];ax=a+(b-a)*t;ax[:,2]-=.010;d_=(X-ax)*[1,0,1];rr=np.linalg.norm(d_,axis=1);want=.052+.075*ss(.335,.45,X[:,1]);m=k&(rr>want);X[m]=(ax+d_/np.maximum(rr,1e-6)[:,None]*want[:,None])[m]*[1,0,1]+X[m]*[0,1,0]
    tuck(ja,tr_);R+=[ja,tr_];ar_=ja.W[:,[P(a+q) for a in('uarm','farm','hand') for q in'01']].sum(1);jb=bvh(ja.X,[f for f in ja.F if max(ar_[i] for i in f)<.35]);jall=bvh(ja.X,ja.F);tb=bvh(tr_.X,tr_.F);kd=KDTree(len(ja.X));[kd.insert(Vector(x),i) for i,x in enumerate(ja.X)];kd.balance()
    jarm=bvh(ja.X,[f for f in ja.F if max(ar_[i] for i in f)>.3])
    u,f=pick((W[:,P('head')]>.1)&(V[:,1]>1.50));nb=bvh(V[u],f);R+=head('#3a2a1e' if us else '#5a452e')+hands();R.append(collar('#695f42' if us else '#666a5a',.034 if us else .040,.040,.22 if us else .26,nb))
    pj=lambda *a,**k:R.extend(patch(jb,kd,ja,*a,**k))
    def btn(p,n,c,r=.0085):
        q,m=surf(jb,p,n);k=place(lathe([(1e-6,.0050),(r*.6,.0044),(r,.0015),(r,-.002)],14,c,BM),q,m,.0030);k.W=near(kd,ja,k.X);k.lod=(1,0,0);R.append(k)
    if us:
        for s in(1,-1):
            pj((s*.088,1.295,.1),(s*.25,0,1),(1,0,0),.118,.130,.0022,KH,flap=.050,rot=s*.10,bul=.006);btn((s*.088,1.325,.1),(s*.25,0,1),'#7a6236',.007)
        for y in(1.42,1.33,1.24,1.15):btn((0,y,.12),(0,0,1),'#7a6236')
        # the brigade's black patch and blackened buttons, worn on the back below the collar
        for _ in(0,):R.extend(patch(jb,kd,ja,(0,1.455,-.1),(0,.25,-1),(1,0,0),.052,.052,.0020,'#141310',CL,bul=0,nu=7,nv=7,round_=.05))
        # wound stripes would be on the cuff; shoulder straps
        for s in(1,-1):
            pt_=[(s*.060,1.525,-.004),(s*.10,1.510,-.006),(s*.145,1.485,-.010)]
            try:R.append(strap(jall,pt_,.036,.0024,KH,CL))
            except Exception as e:print('strap',e)
    else:
        for y in(1.42,):pass
        for s in(1,-1):pj((s*.105,.90,.1),(s*.45,0,1),(1,0,0),.120,.018,.0026,'#666a5a',CL,bul=.001,nu=9,nv=5,rot=s*.25)
    pj((0,1.20,.12),(0,0,1),(1,0,0),.030,.50,.0022,JC,CL,bul=.001,nu=5,nv=22)
    ob=join([M(ja.X,ja.F).w(ja.W),M(tr_.X,tr_.F).w(tr_.W)]);arm_=ob.W[:,[P(a+q) for a in('uarm','farm','hand') for q in'01']].sum(1);bb=bvh(ob.X,[f for f in ob.F if max(arm_[i] for i in f)<.25])
    WC,WK='#8a8158','#7f764f'
    belt,at=ring(bb,1.000,.072 if us else .045,.0034,WC if us else '#2a1d14',WB if us else LE,off=.004);belt.W=np.tile(HIP,(len(belt.X),1));belt.lod=(1,.4,.12);R.append(belt)
    def on(o,ang,lift,dy=0,spin=0,w=HIP,lod=(1,.35,.10)):
        p,n=at(ang);place(o,p+[0,dy,0],n*[1,0,1],lift,spin=spin);o.W=np.tile(w,(len(o.X),1));o.lod=lod;R.append(o);return p,n
    if us:
        on(rbox(.050,.066,.006,.002,'#8a7434',BM),0,.006)
        # five pockets a side in two rows: three below, two above
        for s in(1,-1):
            for row,xs,dy in((0,(.40,.72,1.04),.004),(1,(.52,.86),.070)):
                for a_ in xs:
                    on(rbox(.066,.066,.030,.009,WC,WB,2,.004),s*a_,.017,dy);on(rbox(.068,.034,.006,.003,WK,WB,2),s*a_,.034,dy+.016)
                    k=lathe([(1e-6,.004),(.004,.0034),(.006,.0012),(.006,-.002)],10,'#7a6636',BM);on(k,s*a_,.0385,dy+.004,lod=(1,0,0))
        cn=rbox(.125,.165,.060,.030,'#5b5a40',CL,3,.004);on(cn,-1.95,.036,-.080);on(rbox(.020,.17,.066,.004,WC,WB,2),-1.95,.036,-.078);on(cyl(.013,-.012,.014,.003,14,'#3a2c1c',WD,'y'),-1.95,.034,.012)      # water bottle
        on(rbox(.110,.180,.022,.010,WK,WB,2,.004),2.95,.016,-.120);on(cyl(.014,-.15,.15,.003,12,'#7d5a38',WD,'y'),1.72,.030,-.10)                  # entrenching tool and its helve
        on(rbox(.038,.300,.020,.007,'#2d2018',LE,2),1.90,.014,-.170);on(rbox(.024,.110,.022,.006,'#5b3a22',WD,2),1.90,.016,.035)                      # 1907 bayonet
        for s in(1,-1):R.append(strap(jall,[(s*.090,1.03,.15),(s*.092,1.20,.15),(s*.094,1.36,.14),(s*.092,1.46,.08),(s*.088,1.515,.0),(s*.080,1.46,-.08),(s*.060,1.34,-.13),(s*.044,1.15,-.13),(s*.036,1.02,-.13)],.050,.0026,WC))
        # small pack high on the back, with the rolled groundsheet under the flap
        for w_,h_,d_,y_,z_,c_ in((.270,.250,.090,1.265,-.188,WK),(.276,.120,.098,1.350,-.189,WC)):
            o=rbox(w_,h_,d_,.022,c_,WB,3,.010);X=o.X;X[:,2]+=.03*np.clip((X[:,0]/.14)**2,0,1);o.C=np.clip(o.C*(1+.14*noise(X,24,3))[:,None],0,1);o.tr(None,(0,y_,z_)).w(TOR);o.lod=(1,.35,.12);R.append(o)
        for s in(1,-1):k=rbox(.022,.15,.004,.0015,WC,WB);k.tr(None,(s*.075,1.255,-.246)).w(TOR);k.lod=(1,.4,0);R.append(k)
        # box respirator in its satchel, worn ready on the chest
        p,n=surf(jb,(0,1.265,.12),(0,.05,1))
        for w_,h_,d_,dy,l_,c_ in((.215,.190,.066,-.012,.036,'#7b7250'),(.220,.070,.070,.052,.037,'#847b57')):k=place(rbox(w_,h_,d_,.016,c_,WB,3,.007),p+[0,dy,0],n*[1,0,1],l_);k.W=np.tile(TOR,(len(k.X),1));k.lod=(1,.4,.12);R.append(k)
        for x_ in(-.055,.055):
            k=place(lathe([(1e-6,.004),(.005,.0034),(.008,.0012),(.008,-.002)],12,'#6d6040',BM),p+[x_,.030,0],n*[1,0,1],.074);k.W=np.tile(TOR,(len(k.X),1));k.lod=(1,0,0);R.append(k)
        R.append(strap(jall,[(.10,1.33,.14),(.085,1.44,.10),(.062,1.525,.02),(0,1.545,-.07),(-.062,1.525,.02),(-.085,1.44,.10),(-.10,1.33,.14)],.026,.0024,'#847b57'))
        R+=puttees('#75694a')
    else:
        on(rbox(.062,.046,.007,.002,'#8c7a48',BM),0,.005)
        for a_ in(.62,-.62):
            for d in(-.145,.0,.145):on(rbox(.047,.080,.042,.009,'#3b2718',LE,2,.003),a_+d*1.55,.022,-.012);on(rbox(.049,.040,.045,.009,'#45301f',LE,2),a_+d*1.55,.023,.012)
        # gas mask tin of 1917, short and fat, slung at the back
        k=cyl(.062,-.080,.080,.005,28,'#5b604e',PM,'y');on(k,2.55,.064,-.085)
        for y_ in(-.045,.0,.045):on(cyl(.0632,y_-.003,y_+.003,.001,28,'#525746',PM,'y'),2.55,.064,-.085,lod=(1,.4,0))
        on(cyl(.0645,.055,.084,.003,28,'#525746',PM,'y'),2.55,.064,-.085,lod=(1,.4,.1))
        o=rbox(.215,.205,.050,.022,'#77705a',WB,3,.010);on(o,-2.45,.030,-.115);o=rbox(.220,.115,.055,.022,'#6e6853',WB,3,.006);on(o,-2.45,.030,-.065)
        k=lathe([(1e-6,-.085),(.030,-.083),(.046,-.066),(.052,-.03),(.052,.02),(.043,.055),(.022,.075),(.014,.082),(.014,.098),(1e-6,.099)],24,'#5f6055',WB,'y');k.X[:,2]*=.68;on(k,-2.35,.085,-.10)
        on(rbox(.030,.300,.016,.006,'#23201c',BM,2),1.80,.012,-.165);on(rbox(.024,.110,.022,.006,'#5b3a22',WD,2),1.80,.014,.035);on(rbox(.150,.170,.012,.005,'#3f3324',LE,2),2.02,.018,-.110)
        p,n=at(.98);g=join([cyl(.0115,-.145,.10,.003,12,'#8a6a42',WD,'y'),cyl(.035,.10,.185,.003,20,'#565c4a',PM,'y')]);place(g,p,n*[1,0,1],.054,spin=-.30);g.W=np.tile(HIP,(len(g.X),1));g.lod=(1,.4,.1);R.append(g)
        R+=boots(.345,'#33241a',False)
    return R,(brodie() if us else stahl())
if __name__=='__main__':
    out={}
    for k in sys.argv[1:]:
        R,hel=build18(k=='us');bpy.ops.wm.read_factory_settings(use_empty=True);occ=join([M(a.X,a.F) for a in R]);b=bvh(occ.X,occ.F)
        for lv in(0,1,2):out[f'{k}{lv}']=finish(R,lv,b);q=join([M(a.X,a.F) for a in hel]);out[f'{k}h{lv}']=finish(hel,lv,bvh(q.X,q.F))
        L={a:c for a,c in out.items() if a.startswith(k)};pack.write(f'/home/claude/hq/out/{k}18.bin',L);np.savez(f'/home/claude/hq/out/{k}18_view.npz',**{f'{a}_{q}':v for a,c in L.items() for q,v in c.items()})
