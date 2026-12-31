# The briefing map: the game's own ground, roads, houses and trees, drawn like an army sheet of the time.
import json,numpy as np,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection,LineCollection
from matplotlib.font_manager import FontProperties as F
from scipy.ndimage import gaussian_filter,zoom
d=json.load(open('/home/claude/gdp_map.json'));X0,X1,Z0,Z1=-118,104,-132,84;S=10
W,Hh=(X1-X0)*S,(Z1-Z0)*S;fig=plt.figure(figsize=(W/100,Hh/100),dpi=100);ax=fig.add_axes([0,0,1,1]);ax.set_xlim(X0,X1);ax.set_ylim(Z1,Z0);ax.axis('off')
rg=np.random.default_rng(4);paper=np.array([229,220,196])/255
n=sum(gaussian_filter(rg.standard_normal((Hh//4,W//4)),s)*s*k for s,k in((1,.010),(6,.030),(30,.05)));im=np.clip(paper+zoom(n,4,order=1)[...,None]*np.array([.9,1,1.15]),0,1);ax.imshow(im,extent=(X0,X1,Z1,Z0),zorder=0,interpolation='bilinear')
INK='#2c2a26';BR='#a5713f';GR='#6f8455';RD='#c9b78f'
hx=np.arange(-140,121,2);hz=np.arange(-150,151,2);h=gaussian_filter(np.array(d['hg']).reshape(len(hz),len(hx)),2.2)
c=ax.contour(hx,hz,h,levels=np.arange(-3,9,.5),colors=BR,linewidths=.9,alpha=.62,zorder=2);ax.contour(hx,hz,h,levels=np.arange(-2,9,2),colors=BR,linewidths=1.9,alpha=.62,zorder=2)
# trees: orchards and hedges as the sheets show them
for x,z,r in d['t']:
    if X0<x<X1 and Z0<z<Z1:ax.add_patch(plt.Circle((x,z),max(.7,min(r,2.6))*.62,fc=GR,ec='#4d5f3a',lw=.8,alpha=.62,zorder=3))
rs=d['rs'];seg=[[(a[0],a[1]),(a[2],a[3])] for a in rs];w=[a[7]*2*S*.72 for a in rs]
ax.add_collection(LineCollection(seg,colors=INK,linewidths=[q*1.16+3 for q in w],capstyle='round',zorder=4));ax.add_collection(LineCollection(seg,colors='#efe6cc',linewidths=[q*1.0 for q in w],capstyle='round',zorder=5))
ps=[];rp=[]
for x,z,a,ww,dd,ru in d['hs']:
    c_,s_=np.cos(a),np.sin(a);q=[(x+u*ww/2*c_+v*dd/2*s_,z-u*ww/2*s_+v*dd/2*c_) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];(rp if ru else ps).append(Polygon(q))
ax.add_collection(PatchCollection(ps,fc='#3a342d',ec=INK,lw=1.4,zorder=6));ax.add_collection(PatchCollection(rp,fc='none',ec=INK,lw=2,hatch='////',zorder=6))
for x,z,c_,s_,a,b,m in d['bx']:
    if m in('stone2','stone','flag')and max(a,b)>1.2:
        u=(a*c_,-a*s_) if a>b else (b*s_,b*c_);ax.plot([x-u[0],x+u[0]],[z-u[1],z+u[1]],color=INK,lw=2,zorder=6)
# grid, 50 m
for x in range(-100,101,50):ax.axvline(x,color='#5c5a72',lw=1,alpha=.45,zorder=7)
for z in range(-100,81,50):ax.axhline(z,color='#5c5a72',lw=1,alpha=.45,zorder=7)
it=F(fname='/tmp/fnt/g500-italic.ttf');rm=F(fname='/tmp/fnt/g600-normal.ttf')
def lab(x,z,t,s,rot=0,f=it,**k):
    import matplotlib.patheffects as pe;ax.text(x,z,t,fontproperties=f,fontsize=s,rotation=rot,ha='center',va='center',color=INK,zorder=8,path_effects=[pe.withStroke(linewidth=6,foreground='#e5dcc4')],**k)
ang=lambda a:-np.degrees(np.arctan2(a[3]-a[1],a[2]-a[0]))
lab(-66,6.5,"Route d’Auvers",25,ang(rs[2]));lab(-41,53,"Route de Périers",25,ang([-27.4,55.1,-58.6,115.7])+180);lab(47,-59,"Rue de l’Octroi",25,ang([33.6,-61.3,45,-80])+0)
lab(28,-121,"C A R E N T A N",34,0,rm);
# scale and north
x,z=60,72;ax.plot([x,x+30],[z,z],color=INK,lw=3,zorder=9)
for k in(0,10,20,30):ax.plot([x+k,x+k],[z-1.1,z+1.1],color=INK,lw=2.4,zorder=9)
lab(x+15,z-4,"30 metres",19);ax.annotate('',(-107,-122),(-107,-104),arrowprops=dict(arrowstyle='-|>',lw=2.6,color=INK),zorder=9);lab(-107,-100,"N",24,0,rm)
# folds
fig.canvas.draw();a=np.asarray(fig.canvas.buffer_rgba())[...,:3].astype(float);H_,W_=a.shape[:2];yy,xx=np.mgrid[0:H_,0:W_];
for f in(.34,.67):
    q=(xx-W_*f);a*=(1-.13*np.exp(-(q/5)**2)+.05*np.exp(-((q-9)/7)**2))[...,None]
q=(yy-H_*.5);a*=(1-.13*np.exp(-(q/5)**2)+.05*np.exp(-((q-9)/7)**2))[...,None]
from PIL import Image;Image.fromarray(np.clip(a,0,255).astype('u1')).save('/home/claude/gdp/tx/map.jpg',quality=90);print(W_,H_)
