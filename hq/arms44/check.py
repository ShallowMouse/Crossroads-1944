"""check.py name photo ax ay af az bx by bf bz f0 f1 z0 z1 zoff [side] : the model over the photograph, and a look from two sides -> /tmp/shk/<name>.jpg"""
import sys,bpy,math;from view import *;from PIL import Image;from grid import go
n=sys.argv[1];p=sys.argv[2];v=[float(x) for x in sys.argv[3:16]];side=sys.argv[16] if len(sys.argv)>16 else 'R'
f0,f1,z0,z1,zo=v[8:13];ph=go(p,(v[0],v[1],v[2],v[3]),(v[4],v[5],v[6],v[7]),'/tmp/ref/_c.jpg',f0,f1,z0,z1,1500/(f1-f0),grid=False)
bpy.ops.wm.open_mainfile(filepath=f'/home/claude/hq/arms44/work/{n}/model.blend')
col=dict(wood=(.35,.14,.05),grey=(.16,.17,.175),park=(.16,.17,.165),black=(.05,.05,.052),blue=(.05,.055,.07),bare=(.5,.5,.5),dark=(.01,.01,.01),brass=(.5,.3,.1),bake=(.15,.04,.03),paint=(.12,.13,.06),web=(.3,.27,.18))
for m in bpy.data.materials:
    m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col.get(m.name,(.3,.3,.3)),1);b.inputs['Roughness'].default_value=.45
w=ph.width;h=ph.height;s=scene(w,h,12);fm,zm=(f0+f1)/2,(z0+z1)/2+zo;area((1,fm-.5,1.2),(0,fm,0),.8,22);area((-1,fm+.4,1.2),(0,fm,0),.8,22)
sg=1 if side=='R' else -1;cam((3*sg,fm,zm),(0,fm,zm),ortho=f1-f0);shot('/tmp/shk/_r.png');r=Image.open('/tmp/shk/_r.png').convert('RGB')
if side=='L':r=r.transpose(Image.FLIP_LEFT_RIGHT)
L=f1-f0;s.render.resolution_x=750;s.render.resolution_y=560;im=[]
for a in((.75,-.55,.40),(-.75,-.40,.35)):cam((a[0]*L*1.0,fm+a[1]*L,zm+a[2]*L),(0,fm,zm),lens=46);shot('/tmp/shk/_a.png');im.append(Image.open('/tmp/shk/_a.png').convert('RGB'))
o=Image.new('RGB',(1500,h*3+560));o.paste(ph.resize((1500,h)),(0,0));o.paste(r.resize((1500,h)),(0,h));o.paste(Image.blend(ph.resize((1500,h)),r.resize((1500,h)),.5),(0,2*h));o.paste(im[0],(0,3*h));o.paste(im[1],(750,3*h));o.save(f'/tmp/shk/{n}.jpg',quality=88)
