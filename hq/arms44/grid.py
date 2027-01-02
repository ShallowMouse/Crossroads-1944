"""grid.py photo ax ay af bx by bf bz0 flip out f0 f1 z0 z1 : two points of known distance along the gun (af,bf metres forward of the trigger, both at height az/bz) -> straightened, scaled, with a 10 mm grid"""
import sys,numpy as np
from PIL import Image,ImageDraw
def go(src,a,b,out,f0,f1,z0,z1,S=2200,step=.01,grid=True):
    """a,b = (px,py,f,z) two reference points; S = pixels per metre"""
    im=Image.open(src).convert('RGB');(ax,ay,af,az),(bx,by,bf,bz)=a,b
    P=complex(bx-ax,by-ay);flip=(bx-ax)*(bf-af)<0
    if flip:im=im.transpose(Image.FLIP_LEFT_RIGHT);W=im.width-1;ax,bx=W-ax,W-bx;P=complex(bx-ax,by-ay)
    Q=complex((bf-af)*S,-(bz-az)*S);k=P/Q    # output px -> photo px
    w,h=int((f1-f0)*S),int((z1-z0)*S);oa=complex((af-f0)*S,(z1-az)*S);c=complex(ax,ay)-k*oa
    o=im.transform((w,h),Image.AFFINE,(k.real,-k.imag,c.real,k.imag,k.real,c.imag),Image.BICUBIC)
    if grid:
        d=ImageDraw.Draw(o,'RGBA')
        for i in range(int(np.ceil(f0/step)),int(f1/step)+1):
            x=(i*step-f0)*S;d.line((x,0,x,h),fill=(255,0,0,190 if i%5==0 else 70))
            if i%5==0:d.text((x+2,1),f'{i*step*1000:.0f}',fill=(200,0,0,255))
        for i in range(int(np.ceil(z0/step)),int(z1/step)+1):
            y=(z1-i*step)*S;d.line((0,y,w,y),fill=(0,0,255,190 if i%5==0 else 70))
            if i%2==0:d.text((1,y-11),f'{i*step*1000:.0f}',fill=(0,0,200,255))
    o.save(out,quality=92);return o
