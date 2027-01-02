"""pics.py : the weapons side on, for the menu -> gdp/tx/gun_<name>.png"""
import sys,bpy,math,os;from view import *;from PIL import Image
n,W=sys.argv[1],int(1100);D=f'/home/claude/hq/arms44/work/{n}' if n!='garand' else '/home/claude/hq/garand'
bpy.ops.wm.open_mainfile(filepath=D+'/baked.blend')
ob=[o for o in bpy.data.objects if o.type=='MESH'];o=max(ob,key=lambda o:len(o.data.polygons))
for q in list(bpy.data.objects):
    if q is not o:bpy.data.objects.remove(q)
o.hide_render=False;me=o.data
if n=='smle':
    import bmesh;b=bmesh.new();b.from_mesh(me);l=b.faces.layers.int['part'];bmesh.ops.delete(b,geom=[f for f in b.faces if f[l]==4],context='FACES');b.to_mesh(me);b.free()
m=bpy.data.materials.new('pic');m.use_nodes=True;t=m.node_tree;B=t.nodes['Principled BSDF']
def im(f,nc):
    i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(D+'/'+f);i.image.colorspace_settings.name='Non-Color' if nc else 'sRGB';return i.outputs[0]
t.links.new(im('g_color.png',0),B.inputs['Base Color']);t.links.new(im('g_rough.png',1),B.inputs['Roughness']);t.links.new(im('g_metal.png',1),B.inputs['Metallic']);N=t.nodes.new('ShaderNodeNormalMap');t.links.new(im('g_normal.png',1),N.inputs['Color']);t.links.new(N.outputs[0],B.inputs['Normal'])
me.materials.clear();me.materials.append(m)
V=[v.co for v in me.vertices if v.link_faces] if hasattr(me.vertices[0],'link_faces') else [me.vertices[i].co for p in me.polygons for i in p.vertices]
f0,f1=min(v.y for v in V),max(v.y for v in V);z0,z1=min(v.z for v in V),max(v.z for v in V);L=f1-f0;H=z1-z0
s=scene(W,int(W*H/L*1.02)+4,48,.55);s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';fm,zm=(f0+f1)/2,(z0+z1)/2
area((1.1,fm-.3,1.3),(0,fm,0),1.0,26);area((1.4,fm+.8,.1),(0,fm,0),.5,7,(1,.9,.78));area((-.6,fm,1.0),(0,fm,0),.8,12)
cam((3,fm,zm),(0,fm,zm),ortho=L*1.004);shot(f'/home/claude/gdp/tx/gun_{n}.png')
