import bpy,sys,time,math
from PIL import Image,ImageDraw,ImageFont
import glob,os
RES=int(sys.argv[1]);SP=int(sys.argv[2])
ft=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Sans-Bold' in f or 'SansNarrow-Bold' in f][0]
def txt(name,w,h,lines,box=False,circ=False):
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
    for t,y,s in lines:
        f=ImageFont.truetype(ft,s);b=d.textlength(t,font=f);d.text(((w-b)/2,y),t,font=f,fill=255)
    if box:d.rectangle((14,14,w-14,h-14),outline=255,width=16)
    if circ:d.ellipse((14,14,w-14,h-14),outline=255,width=9)
    im.save(name)
txt('m_heel.png',1024,1024,[('U.S. RIFLE',60,112),('CAL. .30 M1',215,112),('SPRINGFIELD',370,112),('ARMORY',525,112),('1944506',740,120)])
txt('m_cart.png',1024,640,[('S.A.',60,230),('G.A.W.',330,230)],box=True);txt('m_p.png',512,512,[('P',70,330)],circ=True)
bpy.ops.wm.open_mainfile(filepath='garand.blend');o=bpy.data.objects['garand'];bpy.context.view_layer.objects.active=o;o.select_set(True);me=o.data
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
        q=s.n('TexImage',extension=ext,**a);q.image=bpy.data.images.load(os.path.abspath(f),check_existing=True);s.l(v,q.inputs[0])
        if nonc:q.image.colorspace_settings.name='Non-Color'
        return q.outputs[0]
    def edge(s,r):
        """1 on outside corners, from how far a rounded normal departs from the true one, kept out of the crevices"""
        b=s.n('Bevel',samples=6);b.inputs[0].default_value=r;d=s.n('VectorMath',operation='DOT_PRODUCT');s.l(b.outputs[0],d.inputs[0]);s.l(s.N,d.inputs[1]);return s.M('SUBTRACT',1,d.outputs['Value'])
    def ao(s,dist):
        q=s.n('AmbientOcclusion',samples=12);q.inputs['Distance'].default_value=dist;return q.outputs['AO']
    def scratches(s,sc,rot,wd,off):
        """thin lines of random length: stretched cells seen through a noise mask"""
        m=s.n('Mapping');s.l(s.oc,m.inputs[0]);m.inputs['Rotation'].default_value=rot;m.inputs['Location'].default_value=(off,)*3
        w=s.n('TexVoronoi',feature='DISTANCE_TO_EDGE');m.inputs['Scale'].default_value=(sc,sc*.06,sc);s.l(m.outputs[0],w.inputs['Vector']);w.inputs['Scale'].default_value=1
        return s.M('MULTIPLY',s.R(w.outputs[0],0,wd,1,0),s.R(s.noise(m.outputs[0],.55,2),.56,.66))
    def end(s,c,r,mt,h,hs,bev=.0005):
        b=s.n('Bevel',samples=8);b.inputs[0].default_value=bev;u=s.n('Bump');u.inputs['Distance'].default_value=hs;u.inputs['Strength'].default_value=1;s.l(h,u.inputs['Height']);s.l(b.outputs[0],u.inputs['Normal'])
        s.l(c,s.bs.inputs['Base Color']);s.l(r,s.bs.inputs['Roughness']);s.l(mt,s.bs.inputs['Metallic']);s.l(u.outputs[0],s.bs.inputs['Normal']);CH[s.m.name]=(s,c,r,mt)
# ---- oiled black walnut
g=G(bpy.data.materials['wood']);wob=g.noise(g.S(6,2.2,6),1,2);side=g.M('ADD',g.z,g.M('MULTIPLY',g.M('ABSOLUTE',g.x),.9));v=g.M('MULTIPLY_ADD',side,2.9,g.M('MULTIPLY',wob,.05));v=g.M('ADD',v,g.M('MULTIPLY',g.R(g.y,.4184,.4186),.37));v=g.M('ADD',v,g.M('MULTIPLY',g.R(g.x,-.001,.001),.21))
sc=g.img('walnut_c.jpg',g.V(g.M('MULTIPLY',g.y,2.1),v,0));bw=g.n('RGBToBW');g.l(sc,bw.inputs[0]);gr=g.M('MULTIPLY_ADD',bw.outputs[0],1,0)
fig=g.noise(g.V(g.M('MULTIPLY',g.x,55),g.M('MULTIPLY_ADD',g.y,3.0,g.M('MULTIPLY',wob,.8)),g.M('MULTIPLY_ADD',g.z,55,g.M('MULTIPLY',wob,3))),1,5,.6);pore=g.noise(g.S(900,26,900),1,2,.6);pores=g.R(pore,.60,.70)
tone=g.M('ADD',g.M('MULTIPLY',g.R(gr,.030,.085),.55),g.M('MULTIPLY',g.R(fig,.30,.72),.50));c=g.ramp(tone,[(.05,(.030,.0100,.0038)),(.40,(.078,.026,.0100)),(.72,(.140,.050,.0185)),(1,(.205,.083,.031))]);c=g.mix(g.M('MULTIPLY',pores,.55),c,(.022,.008,.004))
ao=g.ao(.012);ed=g.M('MULTIPLY',g.R(g.edge(.0022),.010,.09),g.R(ao,.55,.9));ed=g.M('MULTIPLY',ed,g.R(g.noise(g.S(60,40,60),1,4),.42,.62))
hand=g.M('MAXIMUM',g.M('MULTIPLY',g.R(g.y,-.15,-.09),g.R(g.y,-.01,-.06)),g.M('MULTIPLY',g.R(g.y,.20,.27),g.R(g.y,.42,.34)));dirt=g.noise(g.S(16,9,16),1,5)
c=g.mix(g.M('MULTIPLY',hand,g.M('MULTIPLY',g.R(dirt,.3,.7),.55)),c,(.030,.012,.006));c=g.mix(g.M('MULTIPLY',ed,.50),c,(.300,.135,.055));crev=g.R(ao,.80,.35);c=g.mix(g.M('MULTIPLY',crev,.8),c,(.012,.007,.004))
s1=g.scratches(75,(.2,.9,.5),.018,3.1);s2=g.scratches(58,(.5,.2,1.25),.022,7.7);scr=g.M('MAXIMUM',s1,s2);c=g.mix(g.M('MULTIPLY',scr,.42),c,(.045,.018,.008))
dv=g.n('TexVoronoi');g.l(g.S(46,30,46,2.2),dv.inputs['Vector']);dv.inputs['Scale'].default_value=1;dent=g.M('MULTIPLY',g.R(dv.outputs[0],.16,0),g.R(dirt,.50,.60))
cart=g.M('MULTIPLY',g.img('m_cart.png',g.V(g.M('MULTIPLY',g.M('SUBTRACT',.030,g.y),36),g.M('MULTIPLY',g.M('ADD',g.z,.0420),57),0),'CLIP',True),g.R(g.nx,-.5,-.8));pp=g.M('MULTIPLY',g.img('m_p.png',g.V(g.M('MULTIPLY',g.M('SUBTRACT',-.083,g.y),90),g.M('MULTIPLY',g.M('ADD',g.z,.073),90),0),'CLIP',True),g.R(g.nx,-.4,-.7));st=g.M('MAXIMUM',cart,pp);c=g.mix(g.M('MULTIPLY',st,.72),c,(.016,.007,.004))
h=g.M('ADD',g.M('MULTIPLY',pores,-.28),g.M('MULTIPLY',scr,-.55));h=g.M('ADD',h,g.M('MULTIPLY',dent,-1.1));h=g.M('ADD',h,g.M('MULTIPLY',st,-.8));h=g.M('ADD',h,g.M('MULTIPLY',fig,.18))
r=g.M('ADD',g.M('MULTIPLY_ADD',dirt,.22,.30),g.M('MULTIPLY',pores,.14));r=g.M('ADD',r,g.M('MULTIPLY',crev,.25),cl=True);r=g.M('SUBTRACT',r,g.M('MULTIPLY',hand,.07));g.end(c,r,0,h,.00022,.0005)
# ---- metals
def metal(n,base,worn,rb,rw,amt,mt,grain,heel=False):
    g=G(bpy.data.materials[n]);ao=g.ao(.006);big=g.noise(g.S(38,26,38,1.3),1,5);fine=g.noise(g.S(5200,5200,5200),1,1);mid=g.noise(g.S(420,420,420),1,3)
    e=g.M('MULTIPLY',g.R(g.edge(.0011),.006,.10),g.R(ao,.45,.85));e=g.M('MULTIPLY',e,g.R(g.M('ADD',big,g.M('MULTIPLY',mid,.25)),.72-amt*.36,.90-amt*.30))
    scr=g.M('MAXIMUM',g.scratches(190,(.3,.7,.2),.020,1.9),g.scratches(150,(.9,.1,1.0),.024,5.5));e=g.M('MAXIMUM',e,g.M('MULTIPLY',scr,.35+amt*.25))
    # the operating rod polishes the cam track, bands rub pale where hands carry it
    c=g.mix(g.R(big,.3,.7),tuple(x*.78 for x in base),tuple(x*1.22 for x in base));c=g.mix(g.M('MULTIPLY',g.R(fine,.35,.7),.25),c,tuple(x*1.55 for x in base));c=g.mix(e,c,worn)
    crev=g.R(ao,.75,.30);rust=g.M('MULTIPLY',crev,g.R(big,.45,.62));c=g.mix(g.M('MULTIPLY',crev,.65),c,(.016,.013,.010));c=g.mix(g.M('MULTIPLY',rust,.45),c,(.070,.030,.013))
    h=g.M('ADD',g.M('MULTIPLY',fine,grain),g.M('MULTIPLY',scr,-.35));r=g.M('MULTIPLY_ADD',big,.16,rb-.08);q=g.n('Mix',data_type='FLOAT');g.l(e,q.inputs[0]);g.l(r,q.inputs[2]);g.l(rw,q.inputs[3]);r=g.M('ADD',q.outputs[0],g.M('MULTIPLY',crev,.25),cl=True)
    if heel:
        t=g.M('MULTIPLY',g.M('MULTIPLY',g.img('m_heel.png',g.V(g.M('MULTIPLY_ADD',g.x,31,.5),g.M('MULTIPLY',g.M('ADD',g.y,.0315),25.5),0),'CLIP',True),g.R(g.nz,.5,.8)),g.M('MULTIPLY',g.R(g.y,.0118,.0112),g.R(g.z,-.012,-.008)));h=g.M('ADD',h,g.M('MULTIPLY',t,-1.5));c=g.mix(g.M('MULTIPLY',t,.75),c,(.012,.012,.011))
        # chequered butt plate
        k=g.M('MULTIPLY',g.M('SINE',g.M('MULTIPLY',g.M('ADD',g.x,g.z),2300)),g.M('SINE',g.M('MULTIPLY',g.M('SUBTRACT',g.x,g.z),2300)));h=g.M('ADD',h,g.M('MULTIPLY',k,g.M('MULTIPLY',g.R(g.y,-.3345,-.3350),2.6)))
    m=g.M('SUBTRACT',g.M('ADD',mt,g.M('MULTIPLY',e,1-mt)),g.M('MULTIPLY',crev,.5),cl=True);g.end(c,r,m,h,.00009,.0005)
metal('park',(.108,.108,.093),(.46,.45,.43),.50,.30,.45,.72,.55,True);metal('black',(.044,.043,.041),(.50,.49,.47),.40,.26,.62,.80,.30);metal('bare',(.40,.395,.38),(.62,.61,.59),.30,.20,.5,1,.18);metal('dark',(.014,.013,.012),(.10,.10,.10),.7,.5,.1,.3,.3)
# ---- cotton web sling
g=G(bpy.data.materials['web']);w1=g.M('SINE',g.M('MULTIPLY',g.y,5200));w2=g.M('SINE',g.M('MULTIPLY',g.x,5200));wv=g.M('MULTIPLY',w1,w2);d=g.noise(g.S(30,14,30),1,5);rib=g.M('MULTIPLY',g.M('SINE',g.M('MULTIPLY',g.x,1300)),.5);c=g.mix(g.R(wv,-.8,.8),(.085,.078,.045),(.175,.160,.098));c=g.mix(g.M('MULTIPLY',g.R(d,.45,.7),.6),c,(.050,.038,.022));c=g.mix(g.M('MULTIPLY',g.R(g.M('ABSOLUTE',g.x),.0125,.0154),.35),c,(.24,.22,.15));g.end(c,.93,0,g.M('ADD',wv,rib),.00022,.0003)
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
me.materials.clear();m=bpy.data.materials.new('garand_baked');m.use_nodes=True;me.materials.append(m)
for p in me.polygons:p.material_index=0
t=m.node_tree;b=t.nodes['Principled BSDF']
def im_(k):
    q=t.nodes.new('ShaderNodeTexImage');q.image=im[k];return q.outputs[0]
t.links.new(im_('color'),b.inputs['Base Color']);import numpy as np
R=np.array(Image.open('g_rough.png').convert('L'));Mt=np.array(Image.open('g_metal.png').convert('L'));Image.fromarray(np.dstack([np.full_like(R,255),R,Mt])).save('g_orm.png')
q=t.nodes.new('ShaderNodeTexImage');q.image=bpy.data.images.load(os.path.abspath('g_orm.png'));q.image.colorspace_settings.name='Non-Color';x=t.nodes.new('ShaderNodeSeparateColor');t.links.new(q.outputs[0],x.inputs[0]);t.links.new(x.outputs[1],b.inputs['Roughness']);t.links.new(x.outputs[2],b.inputs['Metallic'])
n=t.nodes.new('ShaderNodeNormalMap');t.links.new(im_('normal'),n.inputs['Color']);t.links.new(n.outputs[0],b.inputs['Normal'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('baked.blend'))
