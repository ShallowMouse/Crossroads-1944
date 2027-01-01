"""Bakes what the cloth really does into four flat pictures of a man: front, back, his left, his right.
red, green: slope across and up; blue: light and dark; alpha: how worn or wet the surface is (rough)"""
import numpy as np,ctypes,sys,os
from scipy.ndimage import gaussian_filter as GF,distance_transform_edt as EDT,binary_dilation
from PIL import Image,ImageDraw,ImageFont
L=ctypes.CDLL('/home/claude/hq/rast.so');W,H=1024,4096;U0,UW,Y0,YH=-.40,.80,-.09,1.70;du,dv=UW/W,YH/H
fp=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t))
def rast(u,y,z,T,ID=None,A=None):
    P=np.ascontiguousarray(np.stack([(u-U0)/du-.5,(Y0+YH-y)/dv-.5,z],1).astype('f4'));T=np.ascontiguousarray(T.astype('i4'));A=np.zeros((len(u),1),'f4') if A is None else np.ascontiguousarray(A.astype('f4'));ID=np.zeros(len(T),'i4') if ID is None else np.ascontiguousarray(ID.astype('i4'))
    Z=np.full((H,W),-9,'f4');O=np.zeros((H,W,A.shape[1]),'f4');I=np.full((H,W),-1,'i4');L.rast(len(P),fp(P,ctypes.c_float),A.shape[1],fp(A,ctypes.c_float),len(T),fp(T,ctypes.c_int),fp(ID,ctypes.c_int),W,H,fp(Z,ctypes.c_float),fp(O,ctypes.c_float),fp(I,ctypes.c_int));return Z,O,I
VIEW=[lambda X:(X[:,0],X[:,2]),lambda X:(-X[:,0],-X[:,2]),lambda X:(-X[:,2],X[:,0]),lambda X:(X[:,2],-X[:,0])]
sig=lambda m:(m/dv,m/du)
def mblur(a,m,s):w=GF(m.astype('f4'),s);return GF(np.where(m,a,0),s)/np.maximum(w,1e-4)
def nz(seed,s):
    r=np.random.default_rng(seed).normal(size=(H,W)).astype('f4');a=GF(r,sig(s),mode='wrap');return a/a.std()
def smooth01(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bake(view,name,hj,ht,seed,stamps=(),jname=0,tname=1):
    d=np.load(view);X,T,P,M,G,C=(d[name+'0_'+k] for k in'XTPmGC');out=np.zeros((H,W*4,4),'u1');hi=[np.load(f'/home/claude/hq/out/{n}H.npz') for n in(hj,ht)]
    yy=(Y0+YH-(np.arange(H)+.5)*dv)[:,None];
    for v in range(4):
        u,z=VIEW[v](X);pid=P[T[:,0]];uu=(U0+(np.arange(W)+.5)*du)[None]
        # the sleeves hang in front of the flanks when seen from the side; that is what we want there
        Z,_,I=rast(u,X[:,1],z,T,pid);hit=I>=0;h=np.zeros((H,W),'f4');alb=np.ones((H,W),'f4');ro=np.zeros((H,W),'f4')
        mt=np.zeros(P.max()+2,int);mt[P]=M;mat=np.where(hit,mt[np.clip(I,0,None)],-1);cloth=(mat==0)|(mat==3)
        for k,(q,p_) in enumerate(zip(hi,(jname,tname))):
            x=q['X'];f=q['F'];t=np.r_[f[:,[0,1,2]],f[:,[0,2,3]]];a,b=VIEW[v](x);Zh,_,Ih=rast(a,x[:,1],b,t);m=Ih>=0
            if k==0:edge=Zh
            # deep folds and the small ones between them
            jump=binary_dilation(np.abs(Zh-mblur(Zh,m,sig(.006)))>.016,iterations=3);ok=m&~jump
            big=mblur(Zh,ok,sig(.0022))-mblur(Zh,ok,sig(.020));fine=mblur(Zh,ok,sig(.0011))-mblur(Zh,ok,sig(.005));reg=smooth01(-.2,1.3,nz(seed+v+33,.045));amp=(.20+.80*reg) if k==0 else (.45+.55*reg);fd=np.where(ok,amp*(np.clip(big,-.007,.007)*1.05+np.clip(fine,-.002,.002)*.6),0)
            here=(I==p_)|((mat==0)&(I!=p_)&((np.array(yy)>.72)==(k==0))&False);h+=np.where(here,fd,0)
            other=(mat==0)&(I!=p_)&(I!=(tname if k==0 else jname))&((yy>.70)==(k==0));h+=np.where(other,fd*.45,0)
        n1,n2,n3=nz(seed+v,.004),nz(seed+v+10,.0016),nz(seed+v+20,.030)
        # creases that run across: in the crook of the arm, over the belt, behind the knee, where the leg is stuffed into the boot
        r_=np.random.default_rng(seed+v+70).normal(size=(H,W)).astype('f4');cr=GF(r_,(.0026/dv,.020/du));cr/=cr.std();sl=GF(np.random.default_rng(seed+v+71).normal(size=(H,W)).astype('f4'),(.010/dv,.040/du));sl/=sl.std()
        sh_=np.clip(np.round(sl*9+(uu/du)*.0),-40,40).astype(int);yy_i=np.clip(np.arange(H)[:,None]+sh_*2+((np.abs(uu)/du)*.35*np.sign(np.sin(uu*0+1))).astype(int),0,H-1);cr=cr[yy_i,np.arange(W)[None]]
        rid=1-np.clip(np.abs(cr)/.9,0,1);rid=rid*rid*(3-2*rid);gz=lambda c,w:np.exp(-((yy-c)/w)**2);onarm=(np.abs(uu)>.20) if v<2 else np.ones((1,W),bool)
        zone=np.where(yy>.95,np.where(onarm,.9*gz(1.17,.075)+.45*gz(1.32,.07)+.6*gz(.955,.05),.55*gz(1.055,.035)+.25*gz(1.40,.05)),.75*gz(.50,.085)+.85*gz(.33,.055)+.50*gz(.83,.05)*(np.abs(uu)<.14))
        h+=np.where((mat==0)&((I==jname)|(I==tname)),.0030*(GF(rid,(1.5,1.))-.35)*zone*(.35+.65*smooth01(-1,1,n3)),0)
        # finer crumpling that no simulation at this size catches
        h+=np.where(mat==0,(.00022*n1+.00008*n2)*(1+.5*n3),0)+np.where(mat==3,.00010*n1+.00006*n2,0)
        # every piece has an edge: it casts a line, it is hemmed, and it is sewn down
        Zf=np.where(hit,Z,-9);own=np.zeros((H,W),bool);
        for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
            In=np.roll(I,s,ax);Zn=np.roll(Zf,s,ax);own|=(In!=I)&(Zf>Zn)&hit&((In>=0)|~np.isin(I,(jname,tname)))
        D,(iy,ix)=EDT(~own,sampling=(dv,du),return_indices=True);same=I[iy,ix]==I;D=np.where(same&hit,D,1)
        gy=GF(np.where(D<.02,D,.02),1.5);ty,tx=np.gradient(gy);tx/=du;ty/=-dv;l=np.hypot(tx,ty)+1e-6;tx/=l;ty/=l;s_=uu*-ty+yy*tx
        sew=cloth&(D<.02);small=np.zeros(P.max()+2,bool)
        for off,wd,dep in((.0028,.00055,.00030),(.0085,.00055,.00026)):
            ok=sew&((mat==0)|(off<.005));st=ok&(np.abs(D-off)<wd);gap=(s_/.0031)%1;th=st&(gap<.72);h-=np.where(ok,dep*np.exp(-((D-off)/.0011)**2),0);h+=np.where(th,.00030,0);alb=np.where(th,alb*1.22,alb);alb*=1-.18*np.where(st&~th,1,0)
        # the cloth draws up along the thread
        pk=np.sin(s_/.0042*2*np.pi*(1+.0*n1)+1.6*n1);h+=np.where(sew&(mat==0),.00028*pk*np.exp(-((D-.005)/.006)**2),0)
        # a turned hem stands a little proud, and its edge goes pale with wear
        h+=np.where(sew,.00045*smooth01(.0095,.0075,D)*(mat==0),0);wear=np.where(sew,smooth01(.0035,.0005,D)*(.55+.45*smooth01(-.3,.9,n1)),0);alb*=1+.30*wear
        lea=(mat==2)|(mat==8)|(mat==4);ew=np.where(lea&(D<.02),smooth01(.0042,.0003,D)*smooth01(-.6,.8,n1),0);alb*=1+.55*ew*(mat!=4)+.35*ew*(mat==4);ro-=.15*ew
        # contact shadow thrown on whatever lies under an edge
        far=np.zeros((H,W),bool)
        for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
            In=np.roll(I,s,ax);Zn=np.roll(Zf,s,ax);far|=(In!=I)&(Zf<Zn)&hit
        D2=EDT(~far,sampling=(dv,du));alb*=1-.42*np.exp(-D2/.0035)*hit
        # seams that belong to the garment, drawn as a tailor would
        def seam(pts,ids,db=True):
            nonlocal h,alb
            im=Image.new('L',(W,H));dr=ImageDraw.Draw(im);q=[((a-U0)/du,(Y0+YH-b)/dv) for a,b in pts];dr.line(q,fill=255,width=1);m=np.array(im)>0
            if not m.any():return
            d_,(jy,jx)=EDT(~m,sampling=(dv,du),return_indices=True);ok=np.isin(I,ids)&(d_<.016);t=np.hypot(0*yy+(jy*dv),0*uu+0*jx);arc=jy*dv+jx*du*.35
            h+=np.where(ok,-.00050*np.exp(-(d_/.0011)**2)+.00032*np.exp(-((d_-.0042)/.0026)**2)+.00034*np.sin(arc/.0048*2*np.pi+1.5*n1)*np.exp(-((d_-.006)/.006)**2),0);alb*=1-np.where(ok,.34*np.exp(-(d_/.0009)**2),0)
            side=(jx*du<(np.arange(W)*du)[None])
            for o_ in((.0026,.0072) if db else(.0026,)):
                st=ok&(np.abs(d_-o_)<.00055)&side;th=st&((arc/.0031)%1<.72);h+=np.where(th,.0003,0);alb=np.where(th,alb*1.22,alb)
        J,T_=[jname],[tname];sg=1
        if v in(0,1):
            for s in(1,-1):
                seam([(s*.172,1.475),(s*.160,1.40),(s*.150,1.33),(s*.158,1.27)],J)                     # where the sleeve is set in
                seam([(s*.100,.93),(s*.104,.60),(s*.110,.30)],T_,False) if v==0 else seam([(s*.098,.93),(s*.108,.30)],T_,False)
            if v==1:seam([(-.18,1.415),(-.09,1.400),(0,1.395),(.09,1.400),(.18,1.415)],J);seam([(0,1.39),(0,1.02)],J);seam([(0,.99),(0,.70)],T_)
            else:seam([(0,.90),(.006,.72)],T_)
        else:
            seam([(.0,.96),(.004,.60),(.0,.28)],T_);seam([(.020,1.40),(.030,1.16),(.012,.93)],J);seam([(-.06,.935),(.06,.935)],J,False)
        # hollows hold the dark, ridges lose their colour
        mid=GF(h,sig(.004));alb*=np.clip(1+np.where(cloth,np.clip(mid/.0026,-1,1)*.20,0),.6,1.3)
        # weave and grime on a scale the eye believes: blotches, drips, rubbed knees and seat
        st=smooth01(.55,1.7,n3+.35*n1);alb*=1-np.where(cloth,.22*st,0);ro+=np.where(cloth,.10*st,0)
        kn=smooth01(.60,.50,yy)*smooth01(.36,.46,yy)*(v in(0,))+smooth01(1.24,1.16,yy)*smooth01(1.02,1.10,yy)*(v==1)*.8;alb*=1-np.where(mat==0,.20*kn*smooth01(-.8,.9,n3+.5*n1),0)
        # stencils
        for vv,(a,b),hgt,txt,ang,ink in stamps:
            if vv!=v:continue
            f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',120);im=Image.new('L',(900,200));ImageDraw.Draw(im).text((20,20),txt,255,f);bb=im.getbbox();im=im.crop(bb);hh=hgt;ww=hgt*im.width/im.height;im=im.resize((max(1,int(ww/du)),max(1,int(hh/dv))),Image.LANCZOS);k=np.zeros((H,W),'f4');y_=int((Y0+YH-b-hh/2)/dv);x_=int((a-ww/2-U0)/du);k[y_:y_+im.height,x_:x_+im.width]=np.array(im)/255;k*=smooth01(-1.6,-.1,n1)*(D>0);alb*=1-ink*k
        h=np.where(hit,h,0);gy,gx=np.gradient(GF(h,(.9,.45)));sx=gx/du;sy=-gy/dv
        # let the edges run out into nothing so that no seam shows where two views meet
        o=np.stack([np.clip(sx*.5+.5,0,1),np.clip(sy*.5+.5,0,1),np.clip(alb*.5,0,1),np.clip(.5+ro,0,1)],2);o[~hit]=(.5,.5,.5,.5)
        out[:,v*W:(v+1)*W]=np.round(o*255)
        print(name,v,'h mm',round(float(np.abs(h[hit]).mean()*1000),2),'slope',round(float(np.hypot(sx,sy)[hit].mean()),3),flush=True)
    Image.fromarray(out,'RGBA').save(f'/home/claude/hq/out/det_{os.path.basename(view).split('_')[0]}.png');return out
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k=='us':bake('out/us_view.npz','us','usj','ust',1,stamps=[(1,(0,1.285),.030,'U.S.',0,.55),(1,(-.165,.925),.022,'U.S.',0,.5)])
        if k=='de':bake('out/de_view.npz','de','dej','det',40)
        if k=='us18':bake('out/us18_view.npz','us','usj','ust',80,stamps=[(1,(0,1.215),.018,'N.Z.R.B.',0,.35)])
        if k=='de18':bake('out/de18_view.npz','de','dej','ust',120)
