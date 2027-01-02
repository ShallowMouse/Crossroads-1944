"""skin.py name res samples : builds weapons/<name>.py, paints it with worked-in materials, bakes one skin, writes the game files"""
import bpy,sys,time,math,os,glob,importlib,numpy as np
from PIL import Image,ImageDraw,ImageFont
H='/home/claude/hq/arms44/';sys.path[:0]=[H,H+'weapons','/home/claude/hq'];NAME=sys.argv[1];RES=int(sys.argv[2]);SP=int(sys.argv[3]);W=H+'work/'+NAME+'/';os.makedirs(W,exist_ok=True)
import shapes;Q=importlib.import_module(NAME);bpy.ops.wm.read_factory_settings(use_empty=True);shapes.OBJ.clear();shapes.PART[0]=0;Q.build();o=shapes.finish();me=o.data;me.calc_loop_triangles();V=np.array([v.co for v in me.vertices]);print('tris',len(me.loop_triangles),V.min(0).round(4),V.max(0).round(4),'length',np.ptp(V[:,1]).round(4),[m.name for m in me.materials],flush=True);os.chdir(W)
bpy.ops.wm.save_as_mainfile(filepath=W+'model.blend')
if RES==0:sys.exit()
T=getattr(Q,'SKIN',{})
ft=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Sans-Bold' in f][0]
def text_png(name,lines,w,h,box=False,circ=False):
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);n=len(lines)
    for i,l in enumerate(lines):
        s=int(h/n*.82)
        while s>8 and d.textlength(l,font=ImageFont.truetype(ft,s))>w*.94:s-=2
        f=ImageFont.truetype(ft,s);d.text(((w-d.textlength(l,font=f))/2,h*i/n+(h/n-s*1.15)/2),l,font=f,fill=255)
    if box:d.rectangle((6,6,w-6,h-6),outline=255,width=8)
    if circ:d.ellipse((6,6,w-6,h-6),outline=255,width=9)
    im.save(name)
def stamps(g,n):
    """markings cut into the surface. Each: material, side ('R','L','T'), middle (f, z or x), width, height in metres, lines, then box/circ"""
    t=None
    for k,s in enumerate(T.get('stamps',[])):
        if s[0]!=n:continue
        _,side,f,z,w,h,lines=s[:7];ex=s[7] if len(s)>7 else {};p=f'm_{k}.png';text_png(p,lines,1024,max(32,int(1024*h/w)),**{a:b for a,b in ex.items() if a!='across'})
        if side=='T':u=g.M('MULTIPLY_ADD',g.x,1/w,.5-z/w) if ex.get('across') else g.M('MULTIPLY_ADD',g.y,1/w,.5-f/w);v=g.M('MULTIPLY_ADD',g.x,-1/h,.5+z/h);face=g.R(g.nz,.6,.85)
        else:
            sg=1 if side=='R' else -1;u=g.M('MULTIPLY_ADD',g.y,sg/w,.5-sg*f/w);v=g.M('MULTIPLY_ADD',g.z,1/h,.5-z/h);face=g.R(g.nx,sg*.6,sg*.85)
        q=g.M('MULTIPLY',g.img(p,g.V(u,v,0),'CLIP',True),face);t=q if t is None else g.M('MAXIMUM',t,q)
    return t
bpy.context.view_layer.objects.active=o;o.select_set(True)
if not me.uv_layers:me.uv_layers.new(name='uv')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0012,area_weight=.3);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.0012,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
CH={}
class G:
    def __init__(s,m):
        s.m=m;m.use_nodes=True;s.t=m.node_tree;s.t.nodes.clear();s.out=s.n('OutputMaterial');s.bs=s.n('BsdfPrincipled');s.t.links.new(s.bs.outputs[0],s.out.inputs[0]);s.oc=s.n('TexCoord').outputs['Object'];x=s.n('SeparateXYZ');s.l(s.oc,x.inputs[0]);s.x,s.y,s.z=x.outputs;s.N=s.n('NewGeometry').outputs['Normal'];x=s.n('SeparateXYZ');s.l(s.N,x.inputs[0]);s.nx,s.ny,s.nz=x.outputs
    def n(s,k,**a):
        q=s.t.nodes.new('ShaderNode'+k)
        for i,v in a.items():setattr(q,i,v)
        return q
    def l(s,a,b):
        if isinstance(a,(int,float,tuple)):b.default_value=(*a,1) if isinstance(a,tuple) and len(a)==3 and len(b.default_value)==4 else a
        else:s.t.links.new(a,b)
    def M(s,op,a,b=0,c=0,cl=False):
        q=s.n('Math',operation=op,use_clamp=cl);s.l(a,q.inputs[0]);s.l(b,q.inputs[1]);s.l(c,q.inputs[2]);return q.outputs[0]
    def R(s,v,a,b,c=0,d=1):
        q=s.n('MapRange',interpolation_type='SMOOTHSTEP');[s.l(k,q.inputs[i]) for i,k in enumerate((v,a,b,c,d))];return q.outputs[0]
    def V(s,x,y,z):
        q=s.n('CombineXYZ');[s.l(k,q.inputs[i]) for i,k in enumerate((x,y,z))];return q.outputs[0]
    def S(s,sx,sy,sz,off=0):return s.V(s.M('MULTIPLY_ADD',s.x,sx,off),s.M('MULTIPLY_ADD',s.y,sy,off),s.M('MULTIPLY_ADD',s.z,sz,off))
    def noise(s,v,sc=1,det=5,ro=.55):
        q=s.n('TexNoise');s.l(v,q.inputs['Vector']);q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=det;q.inputs['Roughness'].default_value=ro;return q.outputs[0]
    def mix(s,f,a,b):
        q=s.n('Mix',data_type='RGBA');s.l(f,q.inputs[0]);s.l(a,q.inputs[6]);s.l(b,q.inputs[7]);return q.outputs[2]
    def ramp(s,v,st):
        q=s.n('ValToRGB');e=q.color_ramp.elements
        while len(e)<len(st):e.new(.5)
        for i,(p,c) in enumerate(st):e[i].position=p;e[i].color=(*c,1)
        s.l(v,q.inputs[0]);return q.outputs[0]
    def img(s,f,v,ext='REPEAT',nonc=False,**a):
        q=s.n('TexImage',extension=ext,**a);q.image=bpy.data.images.load(os.path.abspath(f if os.path.exists(f) else H+f),check_existing=True);s.l(v,q.inputs[0])
        if nonc:q.image.colorspace_settings.name='Non-Color'
        return q.outputs[0]
    def edge(s,r):
        """1 on outside corners, from how far a rounded normal departs from the true one, kept out of the crevices"""
        b=s.n('Bevel',samples=6);b.inputs[0].default_value=r;d=s.n('VectorMath',operation='DOT_PRODUCT');s.l(b.outputs[0],d.inputs[0]);s.l(s.N,d.inputs[1]);return s.M('SUBTRACT',1,d.outputs['Value'])
    def ao(s,dist):
        q=s.n('AmbientOcclusion',samples=12);q.inputs['Distance'].default_value=dist;return q.outputs['AO']
    def scratches(s,sc,rot,wd,off):
        """thin lines of random length: stretched cells seen through a noise mask"""
        # noise drawn out sixty times along one direction: where it peaks there is a short straight line
        o=None
        for k,(a,b) in enumerate(((0,0),(.5,-.35))):
            m=s.n('Mapping');s.l(s.oc,m.inputs[0]);m.inputs['Rotation'].default_value=(rot[0]+a,rot[1],rot[2]+b);m.inputs['Location'].default_value=(off+k*3.1,)*3;q=sc*(9 if k else 12);m.inputs['Scale'].default_value=(q,q*.016,q)
            n=s.n('Mapping');s.l(s.oc,n.inputs[0]);n.inputs['Location'].default_value=(off*2+k,)*3;n.inputs['Scale'].default_value=(70,)*3
            l=s.M('MULTIPLY',s.R(s.noise(m.outputs[0],1,1),.715,.755),s.R(s.noise(n.outputs[0],1,2),.50,.62));o=l if o is None else s.M('MAXIMUM',o,l)
        return o
    def end(s,c,r,mt,h,hs,bev=.0005):
        b=s.n('Bevel',samples=8);b.inputs[0].default_value=bev;u=s.n('Bump');u.inputs['Distance'].default_value=hs;u.inputs['Strength'].default_value=1;s.l(h,u.inputs['Height']);s.l(b.outputs[0],u.inputs['Normal'])
        s.l(c,s.bs.inputs['Base Color']);s.l(r,s.bs.inputs['Roughness']);s.l(mt,s.bs.inputs['Metallic']);s.l(u.outputs[0],s.bs.inputs['Normal']);CH[s.m.name]=(s,c,r,mt)
# ---- oiled wood. hand = stretches along the gun darkened by hands; cuts = where one piece of wood ends and another starts; tone = stain
def wood(n='wood',hand=(),cuts=(),ramp=None,rough=.30,chk=None):
    if n not in bpy.data.materials:return
    g=G(bpy.data.materials[n]);wob=g.noise(g.S(6,2.2,6),1,2);side=g.M('ADD',g.z,g.M('MULTIPLY',g.M('ABSOLUTE',g.x),.9));v=g.M('MULTIPLY_ADD',side,2.9,g.M('MULTIPLY',wob,.05))
    for i,c0 in enumerate(cuts):v=g.M('ADD',v,g.M('MULTIPLY',g.R(g.y,c0,c0+.0002),.37+.11*i))
    v=g.M('ADD',v,g.M('MULTIPLY',g.R(g.x,-.001,.001),.21))
    sc=g.img('walnut_c.jpg',g.V(g.M('MULTIPLY',g.y,2.1),v,0));bw=g.n('RGBToBW');g.l(sc,bw.inputs[0]);gr=bw.outputs[0]
    fig=g.noise(g.V(g.M('MULTIPLY',g.x,55),g.M('MULTIPLY_ADD',g.y,3.0,g.M('MULTIPLY',wob,.8)),g.M('MULTIPLY_ADD',g.z,55,g.M('MULTIPLY',wob,3))),1,5,.6);pore=g.noise(g.S(900,26,900),1,2,.6);pores=g.R(pore,.60,.70)
    tone=g.M('ADD',g.M('MULTIPLY',g.R(gr,.030,.085),.55),g.M('MULTIPLY',g.R(fig,.30,.72),.50));c=g.ramp(tone,ramp or [(.05,(.030,.0100,.0038)),(.40,(.078,.026,.0100)),(.72,(.140,.050,.0185)),(1,(.205,.083,.031))]);c=g.mix(g.M('MULTIPLY',pores,.55),c,(.022,.008,.004))
    ao=g.ao(.012);ed=g.M('MULTIPLY',g.R(g.edge(.0022),.010,.09),g.R(ao,.55,.9));ed=g.M('MULTIPLY',ed,g.R(g.noise(g.S(60,40,60),1,4),.42,.62));hd=0
    for a,b in hand:hd=g.M('MAXIMUM',hd,g.M('MULTIPLY',g.R(g.y,a-.03,a+.03),g.R(g.y,b+.03,b-.03)))
    dirt=g.noise(g.S(16,9,16),1,5);c=g.mix(g.M('MULTIPLY',hd,g.M('MULTIPLY',g.R(dirt,.3,.7),.55)),c,(.030,.012,.006));c=g.mix(g.M('MULTIPLY',ed,.50),c,(.300,.135,.055));crev=g.R(ao,.80,.35);c=g.mix(g.M('MULTIPLY',crev,.8),c,(.012,.007,.004))
    s1=g.scratches(75,(.2,.9,.5),.018,3.1);s2=g.scratches(58,(.5,.2,1.25),.022,7.7);scr=g.M('MAXIMUM',s1,s2);c=g.mix(g.M('MULTIPLY',scr,.42),c,(.045,.018,.008))
    dv=g.n('TexVoronoi');g.l(g.S(46,30,46,2.2),dv.inputs['Vector']);dv.inputs['Scale'].default_value=1;dent=g.M('MULTIPLY',g.R(dv.outputs[0],.16,0),g.R(dirt,.50,.60))
    h=g.M('ADD',g.M('MULTIPLY',pores,-.28),g.M('MULTIPLY',scr,-.55));h=g.M('ADD',h,g.M('MULTIPLY',dent,-1.1));h=g.M('ADD',h,g.M('MULTIPLY',fig,.18));st=stamps(g,n)
    if st:c=g.mix(g.M('MULTIPLY',st,.72),c,(.016,.007,.004));h=g.M('ADD',h,g.M('MULTIPLY',st,-.8))
    if chk:# cut chequering: k = lines per metre, tilt of the two sets
        k,a,b=chk;p=g.M('SINE',g.M('MULTIPLY',g.M('MULTIPLY_ADD',g.y,a,g.M('MULTIPLY',g.z,b)),k));q=g.M('SINE',g.M('MULTIPLY',g.M('MULTIPLY_ADD',g.y,-a,g.M('MULTIPLY',g.z,b)),k));w_=g.M('MULTIPLY',g.R(g.M('MINIMUM',g.M('ABSOLUTE',p),g.M('ABSOLUTE',q)),0,.45),g.R(g.M('ABSOLUTE',g.nx),.5,.8));h=g.M('ADD',h,g.M('MULTIPLY',w_,2.6));c=g.mix(g.M('MULTIPLY',g.M('SUBTRACT',1,w_),g.M('MULTIPLY',g.R(g.M('ABSOLUTE',g.nx),.5,.8),.55)),c,(.020,.008,.004))
    r=g.M('ADD',g.M('MULTIPLY_ADD',dirt,.22,rough),g.M('MULTIPLY',pores,.14));r=g.M('ADD',r,g.M('MULTIPLY',crev,.25),cl=True);r=g.M('SUBTRACT',r,g.M('MULTIPLY',hd,.07));g.end(c,r,0,h,.00022,.0005)
# ---- moulded plastic, painted tin, cloth and leather
def plain(n,base,rough,var=.25,worn=None,metal_=0,sheen=0,weave=0,grain=.3,ribs=0,veins=None):
    if n not in bpy.data.materials:return
    g=G(bpy.data.materials[n]);ao=g.ao(.008);big=g.noise(g.S(30,20,30,2.7),1,5);fine=g.noise(g.S(1400,1400,1400),1,2);c=g.mix(g.R(big,.3,.7),tuple(x*(1-var) for x in base),tuple(x*(1+var) for x in base));scr=g.M('MAXIMUM',g.scratches(160,(.3,.7,.2),.020,1.9),g.scratches(120,(.9,.1,1.0),.024,5.5));e=0
    if worn:e=g.M('MULTIPLY',g.R(g.edge(.0011),.006,.10),g.R(ao,.45,.85));e=g.M('MULTIPLY',e,g.R(g.noise(g.S(90,70,90),1,4),.44,.60));e=g.M('MAXIMUM',e,g.M('MULTIPLY',scr,.45));c=g.mix(e,c,worn)
    crev=g.R(ao,.75,.30);c=g.mix(g.M('MULTIPLY',crev,.65),c,(.016,.013,.010));c=g.mix(g.M('MULTIPLY',g.R(big,.52,.75),.30),c,(.075,.055,.035));h=g.M('ADD',g.M('MULTIPLY',fine,grain),g.M('MULTIPLY',scr,-.35))
    if weave:wv=g.M('MULTIPLY',g.M('SINE',g.M('MULTIPLY',g.y,weave)),g.M('SINE',g.M('MULTIPLY',g.M('ADD',g.x,g.z),weave)));c=g.mix(g.R(wv,-.8,.8),c,tuple(x*1.7 for x in base));h=g.M('ADD',h,g.M('MULTIPLY',wv,2.0))
    if veins:c=g.mix(g.R(g.noise(g.S(95,70,95,4.1),1,6,.7),.50,.62),c,veins)
    if ribs:k_=g.M('MULTIPLY',g.R(g.M('SINE',g.M('MULTIPLY',g.z,ribs)),-.5,.6),g.R(g.M('ABSOLUTE',g.nx),.5,.8));h=g.M('ADD',h,g.M('MULTIPLY',k_,7.0));c=g.mix(g.M('MULTIPLY',g.M('SUBTRACT',1,k_),g.M('MULTIPLY',g.R(g.M('ABSOLUTE',g.nx),.5,.8),.6)),c,(.006,.006,.006))
    t=stamps(g,n)
    if t:h=g.M('ADD',h,g.M('MULTIPLY',t,-1.5));c=g.mix(g.M('MULTIPLY',t,.6),c,(.012,.012,.011))
    g.end(c,g.M('ADD',g.M('MULTIPLY_ADD',big,.16,rough-.08),g.M('MULTIPLY',crev,.2),cl=True),g.M('MULTIPLY',e,metal_) if worn and metal_ else 0,h,.00010,.0005)
def metal(n,base,worn,rb,rw,amt,mt,grain):
    if n not in bpy.data.materials:return
    g=G(bpy.data.materials[n]);ao=g.ao(.006);big=g.noise(g.S(38,26,38,1.3),1,5);fine=g.noise(g.S(5200,5200,5200),1,1);mid=g.noise(g.S(420,420,420),1,3)
    e=g.M('MULTIPLY',g.R(g.edge(.0011),.006,.10),g.R(ao,.45,.85));e=g.M('MULTIPLY',e,g.R(g.M('ADD',big,g.M('MULTIPLY',mid,.25)),.72-amt*.36,.90-amt*.30))
    scr=g.M('MAXIMUM',g.scratches(190,(.3,.7,.2),.020,1.9),g.scratches(150,(.9,.1,1.0),.024,5.5));e=g.M('MAXIMUM',e,g.M('MULTIPLY',scr,.35+amt*.25))
    # the operating rod polishes the cam track, bands rub pale where hands carry it
    c=g.mix(g.R(big,.3,.7),tuple(x*.78 for x in base),tuple(x*1.22 for x in base));c=g.mix(g.M('MULTIPLY',g.R(fine,.35,.7),.25),c,tuple(x*1.55 for x in base));c=g.mix(e,c,worn)
    crev=g.R(ao,.75,.30);rust=g.M('MULTIPLY',crev,g.R(big,.45,.62));c=g.mix(g.M('MULTIPLY',crev,.65),c,(.016,.013,.010));c=g.mix(g.M('MULTIPLY',rust,.45),c,(.070,.030,.013))
    h=g.M('ADD',g.M('MULTIPLY',fine,grain),g.M('MULTIPLY',scr,-.35));r=g.M('MULTIPLY_ADD',big,.16,rb-.08);q=g.n('Mix',data_type='FLOAT');g.l(e,q.inputs[0]);g.l(r,q.inputs[2]);g.l(rw,q.inputs[3]);r=g.M('ADD',q.outputs[0],g.M('MULTIPLY',crev,.25),cl=True)
    t=stamps(g,n)
    if t:h=g.M('ADD',h,g.M('MULTIPLY',t,-1.5));c=g.mix(g.M('MULTIPLY',t,.75),c,(.012,.012,.011))
    m=g.M('SUBTRACT',g.M('ADD',mt,g.M('MULTIPLY',e,1-mt)),g.M('MULTIPLY',crev,.5),cl=True);g.end(c,r,m,h,.00009,.0005)
Q.paint(wood,metal,plain) if hasattr(Q,'paint') else None
KIND=dict(park=((.108,.108,.093),(.46,.45,.43),.50,.30,.45,.72,.55),grey=((.085,.088,.090),(.46,.45,.43),.46,.28,.5,.75,.45),black=((.044,.043,.041),(.50,.49,.47),.40,.26,.62,.80,.30),blue=((.026,.029,.036),(.47,.46,.45),.30,.24,.62,.85,.16),bare=((.235,.232,.225),(.42,.415,.40),.34,.20,.5,1,.18),dark=((.014,.013,.012),(.10,.10,.10),.7,.5,.1,.3,.3),copper=((.30,.135,.060),(.50,.30,.17),.36,.26,.3,1,.12),brass=((.42,.26,.085),(.62,.45,.20),.34,.24,.4,1,.15))
for k in KIND:
    if k not in T.get('own',()):metal(k,*KIND[k])
# ---- bake
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=False;s.render.bake.margin=8;im={}
def bake(k,ty,spp,nc):
    t0=time.time();i=bpy.data.images.new(k,RES,RES,alpha=False,float_buffer=False);i.colorspace_settings.name='Non-Color' if nc else 'sRGB'
    for m in me.materials:
        q=m.node_tree.nodes.new('ShaderNodeTexImage');q.image=i;q.name='BK';m.node_tree.nodes.active=q
    s.cycles.samples=spp;bpy.ops.object.bake(type=ty);i.filepath_raw=os.path.abspath(f'g_{k}.png');i.file_format='PNG';i.save();im[k]=i
    for m in me.materials:m.node_tree.nodes.remove(m.node_tree.nodes['BK'])
    print(k,round(time.time()-t0),'s',flush=True)
bake('normal','NORMAL',SP,True)
for k,ix in(('color',1),('rough',2),('metal',3)):
    for n,q in CH.items():
        g=q[0];e=g.n('Emission');g.l(q[ix] if k=='color' or not isinstance(q[ix],(int,float)) else (float(q[ix]),)*3,e.inputs[0]);g.t.links.new(e.outputs[0],g.out.inputs[0])
    bake(k,'EMIT',SP if k=='color' else max(1,SP//2),k!='color')
# ---- the game-ready version: one material, baked maps
me.materials.clear();m=bpy.data.materials.new('baked');m.use_nodes=True;me.materials.append(m)
for p in me.polygons:p.material_index=0
t=m.node_tree;b=t.nodes['Principled BSDF']
def im_(k):
    q=t.nodes.new('ShaderNodeTexImage');q.image=im[k];return q.outputs[0]
t.links.new(im_('color'),b.inputs['Base Color']);R=np.array(Image.open('g_rough.png').convert('L'));Mt=np.array(Image.open('g_metal.png').convert('L'));Image.fromarray(np.dstack([np.full_like(R,255),R,Mt])).save('g_orm.png')
q=t.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(os.path.abspath('g_orm.png'));q.image.colorspace_settings.name='Non-Color';x=t.nodes.new('ShaderNodeSeparateColor');t.links.new(q.outputs[0],x.inputs[0]);t.links.new(x.outputs[1],b.inputs['Roughness']);t.links.new(x.outputs[2],b.inputs['Metallic'])
n=t.nodes.new('ShaderNodeNormalMap');t.links.new(im_('normal'),n.inputs['Color']);t.links.new(n.outputs[0],b.inputs['Normal'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('baked.blend'))
import togame;togame.go(me,Q,NAME,W)
