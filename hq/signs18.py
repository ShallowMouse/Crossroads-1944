"""The painted boards of Le Quesnoy: shop fronts, and what the garrison put up."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random,re,glob,sys
O='/home/claude/gdp/tx/';F=[f for f in glob.glob('/home/claude/gdp/**/*.ttf',recursive=True) if 'emi' in f or 'old' in f]
FT=sys.argv[1] if len(sys.argv)>1 else F[0]
S=[('LE QUESNOY\n0,4 km',1.5,.62,'#e4dcc6','#20201e'),('Verbandplatz',1.1,.32,'#d9d2bd','#1f1f1c'),('Rauchen\nverboten',.62,.42,'#d9d2bd','#7a1d14'),('ESTAMINET',3,.46,'#4a2320','#e2d3a8'),('BOULANGERIE',3,.46,'#d9caa0','#3a2a1c'),('ÉPICERIE  MERCERIE',3,.46,'#27403a','#e4d9b8'),('CORDONNIER',3,.46,'#c9bb95','#2a2018'),('CAFÉ DU REMPART',3,.46,'#6b2a22','#ead9ad'),('TABAC',3,.46,'#2f3950','#e6dcc0'),('MARÉCHAL FERRANT',3,.46,'#d0c19a','#33291e'),('ORTSKOMMANDANTUR',3,.5,'#dcd6c4','#191917'),('Nach\nLANDRECIES',1.25,.62,'#e4dcc6','#1b1b1a'),('Zum Bahnhof',1.2,.34,'#e4dcc6','#1b1b1a')]
R=random.Random(4)
for t,w,h,bg,fg in S:
    W,H=1024,round(1024*h/w);im=Image.new('RGBA',(W,H),bg);d=ImageDraw.Draw(im);b=max(6,H//40);d.rectangle((b*2,b*2,W-b*2,H-b*2),outline=fg,width=b);L=t.split('\n');lh=H*.84/len(L)
    for i,q in enumerate(L):
        z=int(lh*.80)
        while True:
            f=ImageFont.truetype(FT,z);x0,y0,x1,y1=d.textbbox((0,0),q,font=f)
            if x1-x0<W*.86:break
            z-=4
        d.text(((W-x1-x0)/2,H*.08+lh*(i+.5)-(y0+y1)/2),q,font=f,fill=fg)
    # weather: streaks, chips down to the wood, rust round the nails
    o=Image.new('RGBA',(W,H));e=ImageDraw.Draw(o)
    for _ in range(90):x=R.random()*W;y=R.random()*H*.7;e.line((x,y,x+R.uniform(-3,3),y+R.uniform(.1,.4)*H),fill=(52,42,30,R.randint(8,38)),width=R.randint(2,9))
    for _ in range(120):x=R.random()*W;y=R.choice((R.random()**3,1-R.random()**3))*H;r=R.uniform(1,7);e.ellipse((x-r*1.6,y-r,x+r*1.6,y+r),fill=(98,80,58,R.randint(90,220)))
    for x,y in((40,30),(W-40,30),(40,H-30),(W-40,H-30)):e.ellipse((x-7,y-7,x+7,y+7),fill=(40,26,18,255));e.line((x,y,x,y+60),fill=(96,50,26,110),width=8)
    im=Image.alpha_composite(im,o.filter(ImageFilter.GaussianBlur(1.1)));n='sg_'+re.sub(r'[^A-Za-z]+','_',t).lower();im.resize((512,max(64,round(512*h/w)//4*4))).transpose(Image.FLIP_TOP_BOTTOM).save(O+n+'.png');print(n)
