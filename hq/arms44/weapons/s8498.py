"""German S 84/98 bayonet, 385 mm, traced from the one in the Vrijheidsmuseum Groesbeek (2.4.217a). No muzzle ring: the whole load is taken by the long bar under the barrel. Set as fixed on the Karabiner 98k; the game slides it forward for the Gewehr 98"""
from shapes import *
KEY='s84';RES=2048;S=.3850/846;A=-.1480;CO=1/math.sqrt(1+A*A);SI=A*CO;GF=.7180;GZ=-.0215
def uv(x,y):dx,dy=x-341,y-460;return dx*CO+dy*SI,dx*SI-dy*CO
U0=uv(872,372)[0];V0=uv(893,338)[1]
def P(x,y):
    u,v=uv(x,y);return GF-(u-U0)*S,GZ+(v-V0)*S
def L(*q):return[P(*a) for a in q]
def build():
    b=prof(L((341,460),(365,447),(395,435),(430,423),(465,416),(500,411),(600,395),(740,373),(882,351),(892,403),(857,407),(800,412),(700,427),(600,441),(520,455),(470,462),(420,466),(380,465),(355,463)),-.0024,.0024,'blade',.0019,3,name='blade')
    for s in(-1,1):cut(b,L((478,424),(500,417),(600,401.5),(740,380),(850,362.5),(856,370),(856,380),(740,396),(600,417),(505,431),(480,431)),*sorted((s*.0012,s*.01)))
    g=prof(L((871,331),(887,333),(902,416),(887,420)),-.0068,.0068,'park',.0016,3,name='guard')
    top=curve(L((893,338),(960,328.5),(1060,314)));bot=curve(L((902,404),(960,391.5),(1010,385.5),(1066,372)));f1=P(893,360)[0];f0=P(1062,345)[0]
    for s in(-1,1):   # two scales of brown plastic, scored across
        o=prof([(f,float(top(f))) for f in np.linspace(f1-.0003,f0,12)]+[(f,float(bot(f))) for f in np.linspace(f0,f1-.0003,14)],*sorted((s*.0028,s*.0105)),'plastic',.0036,4,name='scale')
        for k in range(8):x=945+k*9.6;q=L((x,338-k*1.3),(x+2.4,338-k*1.3),(x+24,384-k*1.6),(x+21.6,384-k*1.6));cut(o,q,*sorted((s*.0096,s*.02)))
        for x,y in((928,359),(1028,344)):f,z=P(x,y);screw(s*.0104,f,z,.0030,s,.6,'park')
    prof([(f1,float(top(f1))-.0008)]+[(f,float(top(f))-.0008) for f in(.67,.64)]+[(f0-.004,float(top(f0)))]+[(f0-.004,float(bot(f0)))]+[(f,float(bot(f))+.0008) for f in(.64,.67)]+[(f1,float(bot(f1))+.0008)],-.0030,.0030,'park',.0004,2,name='tang')
    pm=prof(L((1060,314),(1157,299),(1168,307),(1175,327),(1173,354),(1163,369),(1130,361),(1095,366),(1064,372.5)),-.0098,.0098,'park',.0030,4,name='pommel');a=P(1180,315)[0];k=prof([(a,GZ-.0085),(P(1070,330)[0],GZ-.0085),(P(1070,330)[0],GZ+.02),(a,GZ+.02)],-.0036,.0036,'park',0);OBJ.remove(k);boolean(pm,k);disc(.0098,.0122,*P(1118,338),.0042,'park')
def paint(wood,metal,plain):plain('plastic',(.030,.017,.011),.42,.3,(.10,.06,.04),0,grain=.2);plain('blade',(.075,.078,.084),.34,.26,(.45,.45,.43),1,grain=.3)
