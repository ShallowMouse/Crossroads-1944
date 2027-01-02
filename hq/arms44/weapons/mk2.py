"""Mk II fragmentation grenade with the M10 fuze: olive drab with the yellow band of 1943 on. Stands on end, centre at the origin of the game's old one"""
from shapes import *
KEY='nade';RES=2048;O_=-.0170
def build():
    def m(a,t):
        g=max(0,math.cos(t*8))**14*.085;return 1-g if -.036<a<.030 else 1
    pr=[(-.0400,.0060),(-.0398,.0130),(-.0375,.0190)]
    for i in range(5):
        a=-.0365+i*.0132;c=lambda z:.0288*math.sqrt(max(.02,1-((z+.003)/.0440)**2))
        for u,d in((.0006,-.0022),(.0018,-.0002),(.0036,.0008),(.0066,.0012),(.0096,.0008),(.0114,-.0002),(.0126,-.0022)):pr.append((a+u,c(a+u)+d))
    pr+=[(.0300,.0172),(.0320,.0142),(.0360,.0132),(.0372,.0125)];upright(lathe([(z+O_,r) for z,r in pr],'paint',n=128,mod=lambda a,t:m(a-O_,t),name='body'));upright(lathe([(.0322+O_,.0144),(.0326+O_,.0147),(.0350+O_,.0140),(.0354+O_,.0134)],'yellow',n=60,caps=False))
    upright(lathe([(.0360+O_,.0118),(.0365+O_,.0126),(.0400+O_,.0126),(.0405+O_,.0098),(.0480+O_,.0094),(.0485+O_,.0086),(.0560+O_,.0084),(.0568+O_,.0070)],'grey',n=40,name='fuze'));z=O_
    prof([(.0110,.0440+z),(.0110,.0560+z),(.0060,.0590+z),(-.0100,.0590+z),(-.0110,.0480+z),(-.0095,.0470+z),(-.0085,.0560+z),(.0060,.0565+z),(.0085,.0540+z),(.0085,.0440+z)],-.0070,.0070,'grey',.0006);sweep([(0,-.0060,.0585+z),(0,-.0150,.0560+z),(0,-.0230,.0440+z),(0,-.0290,.0250+z),(0,-.0320,.0060+z),(0,-.0315,-.0120+z),(0,-.0290,-.0180+z)],[.0062,.0064,.0062,.0060,.0058,.0056,.0048],[.0008]*7,'grey',n=44,m=14,e=.4,name='lever')
    lathe([(-.0095,.0014),(.0095,.0014)],'bare',(.0070,.0520+z),'x',10);sweep([(.0100+.0125*(1-math.cos(t)),.0070+.0125*math.sin(t),.0490+z-.0035*(1-math.cos(t))) for t in np.linspace(0,2*math.pi,13)],.0009,.0009,'bare',n=46,m=8,e=1,closed=True,flat=(0,0,1),name='ring')
def paint(wood,metal,plain):plain('paint',(.050,.055,.026),.62,.2,(.16,.155,.14),1,grain=1.2);plain('yellow',(.42,.27,.035),.6,.2,(.12,.11,.08),0,grain=.6)
