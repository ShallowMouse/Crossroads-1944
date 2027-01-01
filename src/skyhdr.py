"""Clear dawn sky in real light values, measured from Poly Haven's Spruit Sunrise (CC0). Trees, pylons and wires are left out of the
measurement; what remains is fitted as a smooth function of height above the horizon and angle from the sun, so there is no banding."""
import numpy as np,bpy
import sys
h=np.load(sys.argv[1]).astype('f8');H,W=h.shape[:2];h=np.clip(np.nan_to_num(h,posinf=6e4),1e-4,6e4)
st=6;y,x=np.mgrid[0:1000:st,0:W:st];el=90-(y+.5)/H*180;az=(x-2455)/W*360;az=(az+180)%360-180;se=8.09
g_=lambda e,a:np.degrees(np.arccos(np.clip(np.sin(np.radians(e))*np.sin(np.radians(se))+np.cos(np.radians(e))*np.cos(np.radians(se))*np.cos(np.radians(a)),-1,1)))
L=h[y,x]@[.25,.6,.15];px=x
# what stands against the sky, column by column, in degrees (read off the picture)
K=np.array([[0,3.5],[500,3.5],[540,7.5],[760,7.5],[800,5],[1120,5],[1180,9],[1300,11],[1480,11],[1500,8],[1840,8],[1870,15],[1990,15],[2030,8],[2130,13],[2220,13],[2400,9],[2600,7],[2660,90],[4096,90]])
m=el>np.interp(px,K[:,0],K[:,1]);m|=(px>3800)&(el>5);m|=(px>2660)&(el>27)
gam=g_(el,az);m&=gam>2.2
def feat(e,a):
    g=g_(e,a);s=np.maximum(e,0);c=np.cos(np.radians(g));F=[np.ones_like(e),s/90,(s/90)**2,np.exp(-s/9),np.exp(-s/22),np.exp(-g/3),np.exp(-g/8),np.exp(-g/20),np.exp(-g/50),c,c*c]
    return np.stack(F+[F[i]*F[j] for i in(3,4) for j in(6,7,8)],-1)
A=feat(el[m],az[m]);w=np.cos(np.radians(el[m]))**.5;C=[]
for k in range(3):
    b=np.log(h[y,x,k][m]);R=.03*np.eye(A.shape[1])*len(b)**.5;C.append(np.linalg.lstsq(np.r_[A*w[:,None],R],np.r_[b*w,np.zeros(len(R))],rcond=None)[0]);print('fit error',np.abs(A@C[k]-b).mean().round(3))
HH,WW=384,1024;v,u=np.mgrid[0:HH,0:WW];e=(v+.5)/HH*90;a=(u+.5)/WW*360-180;S=np.minimum(np.exp(feat(e,a)@np.stack(C,1)),40.)
out='/home/claude/gdp/tx/sky_hdr.exr';i=bpy.data.images.new('s',WW,HH,alpha=False,float_buffer=True);old=None
wt=np.cos(np.radians(e))*np.sin(np.radians(e));m_=(S@[.25,.6,.15]*wt).sum()/wt.sum();print('mean light',m_,'max',S.max())
from PIL import Image
o=np.asarray(Image.open('/home/claude/gdp/tx/sky.jpg')).astype('f8')/255;o=o*o*3;oe=(np.arange(o.shape[0])+.5)/o.shape[0]*1.0391*90;ow=np.cos(np.radians(np.minimum(oe,90)))*np.sin(np.radians(oe));om=((o@[.25,.6,.15]).mean(1)*ow).sum()/ow.sum();print('old',om);S*=om/m_
i.colorspace_settings.name='Non-Color';i.use_half_precision=True;i.pixels[:]=np.dstack([S,np.ones((HH,WW))]).astype('f4').ravel()          # bottom row of the picture is the horizon
i.file_format='OPEN_EXR';i.filepath_raw=out;i.save()
Image.fromarray((np.clip(S/(S+.35)*1.25,0,1)**.45*255).astype('u1')[::-1]).save('/tmp/a.jpg')
j=bpy.data.images.load(out);j.colorspace_settings.name='Non-Color';q=np.array(j.pixels[:]).reshape(HH,WW,-1)[...,:3];print('kept',np.abs(q/S-1).mean(),q.max())
