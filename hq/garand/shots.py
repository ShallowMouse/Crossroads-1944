import bpy,sys,struct,json,numpy as np,os
from view import *
which=sys.argv[1];spp=int(sys.argv[2]);want=sys.argv[3:]
if which=='new':
    bpy.ops.wm.open_mainfile(filepath='baked.blend')
    for o in list(bpy.data.objects):
        if o.type!='MESH':bpy.data.objects.remove(o)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True);d=open('/home/claude/fps/a/guns.bin','rb').read();n=struct.unpack('<I',d[:4])[0];h=json.loads(d[4:4+n])[0];o0=4+n
    g=lambda k,t:np.frombuffer(d,t,h[k][1],o0+h[k][0])
    p=g('p','<u2').reshape(-1,4)[:,:3]/65535*np.array(h['s'])+np.array(h['lo']);N=g('N','|i1').reshape(-1,4)[:,:3]/127.;C=g('c','|u1').reshape(-1,4);I=g('i','<u2').reshape(-1,3)
    X=np.c_[p[:,0],-p[:,2],p[:,1]-.017];N=np.c_[N[:,0],-N[:,2],N[:,1]];me=bpy.data.meshes.new('old');me.from_pydata(X.tolist(),[],I.tolist());me.update()
    for q in me.polygons:q.use_smooth=True
    nn=np.linalg.norm(N,axis=1);N[nn<.1]=(0,0,1);me.normals_split_custom_set_from_vertices(N.tolist())
    a=me.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[(C[:,:3]/255.)**2,np.round(C[:,3]/20)/10].ravel());o=bpy.data.objects.new('old',me);bpy.context.collection.objects.link(o)
    # the game's own rules for wood (9), steel (5) and the rest
    m=bpy.data.materials.new('o');m.use_nodes=True;t=m.node_tree;B=t.nodes['Principled BSDF'];k=t.nodes.new('ShaderNodeVertexColor');k.layer_name='c'
    def M(op,a,b=0,cl=False):
        q=t.nodes.new('ShaderNodeMath');q.operation=op;q.use_clamp=cl
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:t.links.new(v,q.inputs[i])
        return q.outputs[0]
    wood=M('GREATER_THAN',k.outputs[1],.85);st=M('MULTIPLY',M('GREATER_THAN',k.outputs[1],.45),M('LESS_THAN',k.outputs[1],.55))
    tc=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Object'],s.inputs[0]);c=t.nodes.new('ShaderNodeCombineXYZ');t.links.new(M('DIVIDE',s.outputs[1],.42),c.inputs[0]);t.links.new(M('DIVIDE',M('ADD',s.outputs[2],s.outputs[0]),.42),c.inputs[1]);i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath('walnut_c.jpg'));t.links.new(c.outputs[0],i.inputs[0])
    dv=t.nodes.new('ShaderNodeMix');dv.data_type='RGBA';dv.blend_type='DIVIDE';dv.inputs[0].default_value=1;t.links.new(i.outputs[0],dv.inputs[6]);dv.inputs[7].default_value=(.12,.055,.026,1)
    mu=t.nodes.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';t.links.new(M('MULTIPLY',wood,.9),mu.inputs[0]);t.links.new(k.outputs[0],mu.inputs[6]);t.links.new(dv.outputs[2],mu.inputs[7]);t.links.new(mu.outputs[2],B.inputs['Base Color'])
    bw=t.nodes.new('ShaderNodeRGBToBW');t.links.new(k.outputs[0],bw.inputs[0]);r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.06;r.inputs[2].default_value=.22;r.interpolation_type='SMOOTHSTEP';t.links.new(bw.outputs[0],r.inputs[0])
    t.links.new(M('MULTIPLY',st,M('ADD',.3,M('MULTIPLY',r.outputs[0],.58))),B.inputs['Metallic']);t.links.new(M('ADD',M('MULTIPLY',st,M('SUBTRACT',.58,M('MULTIPLY',r.outputs[0],.28))),M('MULTIPLY',M('SUBTRACT',1,st),.6)),B.inputs['Roughness']);me.materials.append(m)
s=scene(1600,520,spp,.55)
# daylight: a warm sun high on one side, open sky, and strips that give the steel something to reflect
W=s.world.node_tree;gr=W.nodes.new('ShaderNodeTexGradient');tc=W.nodes.new('ShaderNodeTexCoord');mp=W.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,math.pi/2,0);mp.inputs['Location'].default_value=(.5,0,0);W.links.new(tc.outputs['Generated'],mp.inputs[0]);W.links.new(mp.outputs[0],gr.inputs[0]);cr=W.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.40;e[0].color=(.62,.74,.95,1);e[1].position=.62;e[1].color=(.085,.075,.062,1);W.links.new(gr.outputs[0],cr.inputs[0]);W.links.new(cr.outputs[0],W.nodes['Background'].inputs[0])
area((1.2,-.3,1.5),(0,.2,0),.5,34,(1,.93,.82));area((-1.6,.8,1.0),(0,.2,0),1.2,16,(.82,.9,1));area((.9,.3,.10),(0,.2,-.03),1.3,3.2,(1,1,1),.12);area((-.9,.3,.10),(0,.2,-.03),1.3,3.2,(1,1,1),.12)
s.render.film_transparent=True
V=dict(side=((3.2,.2131,.10),(0,.2131,-.062),None,1.16,(1900,560)),recv=((.36,-.20,.20),(0,.085,-.018),55,None,(1400,900)),left=((-.36,-.10,.15),(0,.060,-.018),60,None,(1400,900)),muz=((.30,.99,.13),(0,.68,-.006),75,None,(1400,900)),heel=((.03,-.14,.10),(0,-.010,.006),70,None,(1400,900)),butt=((.52,-.60,.16),(0,-.14,-.085),62,None,(1400,900)))
for n in want or V:
    if n=='ads':
        s.render.resolution_x,s.render.resolution_y=1200,900;z=.0292 if which=='new' else .0351;c=cam((0,-.275,z),(0,1,z));c.data.sensor_fit='VERTICAL';c.data.sensor_height=24;c.data.lens=12/math.tan(math.radians(46/2))
    elif n=='fp':
        # eye point of the game's hip position: gun origin at (.105,-.128,-.31) from the eye, game z = -forward, bore .017 up
        s.render.resolution_x,s.render.resolution_y=1600,900;f=(-.105,-.31,.128-.017);c=cam(f,(f[0],f[1]+1,f[2]));c.data.sensor_fit='VERTICAL';c.data.sensor_height=24;c.data.lens=12/math.tan(math.radians(46/2))
    else:
        l,a,le,ort,(w,h)=V[n];s.render.resolution_x,s.render.resolution_y=w,h;cam(l,a,le,ort)
    shot(f's_{which}_{n}.png')
