"""Blender CLI original scene: static environment for layered mode or animated true 2.5D."""
import bpy, sys, math, argparse
from pathlib import Path
from mathutils import Vector
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--mode',choices=['background','integrated'],required=True);p.add_argument('--sprite');p.add_argument('--frames',type=int,default=30);p.add_argument('--width',type=int,default=360);p.add_argument('--height',type=int,default=640);p.add_argument('--samples',type=int,default=8);p.add_argument('--denoise',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def mat(n,c):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1);return m
def cube(name,loc,sz,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);b=o.modifiers.new('round','BEVEL');b.width=.045;b.segments=3;o.modifiers.new('normals','WEIGHTED_NORMAL');return o
floor=mat('floor',(.30,.48,.43));wall=mat('wall',(.76,.68,.49));dark=mat('frame',(.10,.23,.24));gold=mat('ball',(.88,.42,.08))
cube('floor',(0,0,-.15),(12,12,.3),floor);cube('back wall',(0,3,2.5),(12,.3,5),wall)
cube('window',(.6,2.8,2.9),(2.4,.15,1.8),dark);cube('window glass',(.6,2.71,2.9),(2.18,.08,1.58),mat('glass',(.29,.57,.66)))
cube('window rail',(.6,2.65,2.9),(.07,.10,1.64),dark);cube('window rail x',(.6,2.65,2.9),(2.18,.10,.07),dark)
def aim(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(4,-8,4.2));cam=bpy.context.object;aim(cam,(0,0,1.62));s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=5.8
bpy.ops.object.light_add(type='AREA',location=(-3,-4,6));light=bpy.context.object;light.data.energy=660;light.data.shape='DISK';light.data.size=4;aim(light,(0,0,0))
s.world=bpy.data.worlds.new('Soft ambient');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.46,.55,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.45
if a.mode=='integrated':
    if not a.sprite:raise ValueError('--sprite required')
    # XY texture on plane facing camera: physically in scene with alpha and shadows.
    bpy.ops.mesh.primitive_plane_add(size=1,location=(-.9,-.15,1.0));o=bpy.context.object;o.name='2D character card';o.scale=(2.0,2.0,1)
    o.rotation_euler=(math.pi/2,0,math.atan2(4,8))
    m=bpy.data.materials.new('character');m.use_nodes=True;n=m.node_tree.nodes;links=m.node_tree.links;n.clear()
    tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(Path(a.sprite).resolve()));o.scale.x=2.0*tex.image.size[0]/tex.image.size[1]
    pr=n.new('ShaderNodeBsdfPrincipled');tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');outn=n.new('ShaderNodeOutputMaterial')
    links.new(tex.outputs['Color'],pr.inputs['Base Color']);links.new(tex.outputs['Alpha'],mix.inputs[0]);links.new(tr.outputs[0],mix.inputs[1]);links.new(pr.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],outn.inputs[0]);o.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.31,location=(.9,0,.31));ball=bpy.context.object;ball.data.materials.append(gold)
    for poly in ball.data.polygons:poly.use_smooth=True
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=a.samples;s.cycles.use_denoising=a.denoise;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=a.width;s.render.resolution_y=a.height;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for i in range(1 if a.mode=='background' else a.frames):
    fp=out/f'{i:06d}.png';tmp=out/f'.{i:06d}.tmp.png'
    if fp.exists() and fp.stat().st_size>100:continue
    q=i/max(1,a.frames-1);t=math.sin(math.pi*q)**2
    if a.mode=='integrated':ball.location.z=.31+1.5*t;cam.location.x=4-.8*t;aim(cam,(0,0,1.62))
    s.render.filepath=str(tmp);bpy.ops.render.render(write_still=True);tmp.replace(fp)
