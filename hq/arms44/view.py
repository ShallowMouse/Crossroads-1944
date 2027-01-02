import bpy,math,sys,numpy as np
from mathutils import Vector
def scene(w,h,spp=24,bg=.6):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_denoising=True;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.86,1);W.node_tree.nodes['Background'].inputs[1].default_value=bg;return s
def area(loc,at,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=col
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o)
def cam(loc,at,lens=None,ortho=None):
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;c.clip_start=.002
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    else:c.lens=lens or 60
    return o
def shot(p):bpy.context.scene.render.filepath=p;bpy.ops.render.render(write_still=True)
