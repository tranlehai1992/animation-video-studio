import bpy,math,json,random,sys,os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import defaultdict
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base_env as E
P=Path(__file__).parent
S=bpy.context.scene
E.COL.update({'navy':(.013,.028,.067),'river':(.023,.075,.13),'slate':(.10,.15,.20),'farblue':(.037,.068,.12),'building':(.085,.112,.17),'cream':(.45,.38,.26),'plaster':(.24,.22,.18),'glass':(.055,.13,.19),'rail':(.073,.10,.14),'tile':(.18,.20,.24),'darkteal':(.035,.12,.15),'board':(.10,.24,.26),'border':(.22,.40,.42),'warmwindow':(.95,.54,.19),'coolwindow':(.28,.68,.95),'goldlight':(.95,.65,.28),'cyanlight':(.25,.9,.9),'parkgrass':(.14,.25,.19),'roadline':(.56,.61,.55),'concrete':(.34,.37,.38),'copper':(.5,.31,.12)})
def mat(name,emit=None,rough=None):
 m=E.mat(name);n=m.node_tree.nodes.get('Principled BSDF')
 if emit is not None:
  n.inputs['Emission Color'].default_value=(*E.COL[name],1);n.inputs['Emission Strength'].default_value=emit
 if rough is not None:n.inputs['Roughness'].default_value=rough
 return m
def bx(m,c,d,a=0):E.box(m,c,d,a)
def el(m,c,r,n=16,k=9):E.ell(m,c,r,n,k)
def beam(m,a,b,r):E.beam(m,a,b,r)
def area(name,loc,look,energy,size,color):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.rotation_euler=(Vector(look)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color
def point(name,loc,energy,color,r=.6):
 bpy.ops.object.light_add(type='POINT',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.color=color;o.data.shadow_soft_size=r
def cam(loc,look,scale=None,lens=30):
 c=S.camera;c.location=loc;c.rotation_euler=(Vector(look)-c.location).to_track_quat('-Z','Y').to_euler();c.data.clip_end=250
 if scale:c.data.type='ORTHO';c.data.ortho_scale=scale
 else:c.data.type='PERSP';c.data.lens=lens
 bpy.context.view_layer.update()
def project(p):
 q=world_to_camera_view(S,S.camera,Vector(p));return [round(q.x*720),round((1-q.y)*1280)]
def setup():
 global S
 E.B=defaultdict(lambda:[[],[]]); E.M={};E.R.seed(110)
 sun=E.base_setup();S=E.S;sun.data.energy=.12;sun.data.color=(.58,.70,1)
 for o in list(bpy.data.objects):
  if o.type=='LIGHT' and o!=sun:bpy.data.objects.remove(o,do_unlink=True)
 world=S.world.node_tree.nodes.get('Background');world.inputs['Color'].default_value=(.018,.039,.11,1);world.inputs['Strength'].default_value=.36
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.threads_mode='FIXED';S.render.threads=8
 S.render.resolution_x=540;S.render.resolution_y=960;S.render.resolution_percentage=100
 S.cycles.samples=48;S.cycles.use_denoising=False;S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
 S.view_settings.look='AgX - Medium High Contrast'
 mat('warmwindow',3.5);mat('coolwindow',1.7);mat('goldlight',3.2);mat('cyanlight',2.7);mat('river',rough=.22)
 # Texture water through procedural bump and specular highlights.
 m=E.mat('river');n=m.node_tree.nodes;bs=n.get('Principled BSDF');bs.inputs['Metallic'].default_value=.22
 coord=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(1.5,8,1)
 m.node_tree.links.new(coord.outputs['Generated'],mapping.inputs[0]);tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=23;tex.inputs['Detail'].default_value=2
 m.node_tree.links.new(mapping.outputs['Vector'],tex.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.14;m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs[0],bs.inputs['Normal'])
def city(kind='waterfront'):
 R=random.Random(2527)
 bx('river',(0,17,-.36),(90,50,.6))
 bx('slate',(0,26,.18),(76,4.2,.6))
 bx('darkteal',(0,30,.28),(85,15,.55))
 # Two layers of modern city, warm/cool windows, terraces and distant silhouettes.
 for row in (1,0):
  for i in range(-10,11):
   x=i*(3.9 if row==0 else 4.6)+R.uniform(-.8,.8);y=29+row*8+R.uniform(-.9,.9)
   w=R.uniform(2.0,3.5);d=R.uniform(2.1,3.9);h=R.uniform(3.0,11.3)+(0 if row==0 else 2)
   col=R.choice(['building','slate','farblue','plaster'])
   bx(col,(x,y,h/2+.31),(w,d,h))
   bx('rail',(x,y,h+.36),(w+.18,d+.15,.14))
   if R.random()<.42:bx(col,(x,y,h+.75),(w*.58,d*.55,.7))
   for j in range(int(h/.76)):
    for k in range(max(2,int(w/.66))):
     xx=x-w*.39+(k+.5)*w*.78/max(2,int(w/.66));zz=.75+j*.76
     if zz>h-.2:continue
     if R.random()<(.56 if row==0 else .37):
      bx(R.choice(['warmwindow','warmwindow','coolwindow']),(xx,y-d/2-.017,zz),(.37,.032,.35))
   if row==0:
    bx('concrete',(x,y-d/2-.08,.43),(w,.19,.18))
 for i in range(-14,15):
  x=i*2.5
  beam('rail',(x,24.25,.48),(x,24.25,2.42),.055)
  el('goldlight',(x,24.25,2.44),(.13,.13,.13),10,5)
  if abs(i)<5:point('Promenade light',(x,23.8,2.2),24,(1,.58,.23),.5)
 # foreground terrace with inset paving, handrail, planter and night lighting
 bx('tile',(0,-4,-.2),(30,8.2,.5))
 for i in range(-10,11):
  bx('rail',(i*1.4,-4,.063),(.025,7.8,.013))
 for j in range(-5,1):bx('rail',(0,j*1.4,.068),(29,.025,.013))
 bx('cream',(0,-.13,.37),(30,.52,.62))
 beam('rail',(-15,-.24,1.46),(15,-.24,1.46),.075)
 for i in range(-15,16):beam('rail',(i,-.24,.66),(i,-.24,1.46),.041)
 for xx in [-5,5]:
  bx('copper',(xx,-1.3,.36),(1.4,1.0,.67))
  for j in range(6):el('parkgrass',(xx+R.uniform(-.45,.45),-1.3+R.uniform(-.3,.3),.94+R.uniform(0,.35)),(.37,.34,.46),9,5)
 area('Warm terrace',(1,-4,5),(0,-2,0),540,6,(1,.63,.34))
 area('Blue sky fill',(-4,2,9),(0,2,0),230,9,(.30,.57,1))
 cam((0,-13,4.5),(0,20,7.2),None,26) if kind=='waterfront' else cam((5.5,-14.5,4.8),(1,20,10),None,31)
 return {'burst':project((3,26,16.0)),'hostfeet':project((-1.7,-1.3,.07))}
def stage(kind):
 # Textured miniature experiment table in a blue studio; strong edge and soft shadows.
 bx('navy',(0,0,-.85),(80,80,1.2))
 bx('slate',(0,0,-.08),(10.5,15.5,1.0))
 bx('border',(0,0,.46),(10.2,15.2,.20))
 bx('board',(0,0,.59),(9.85,14.85,.09))
 # board rails and understated inlays
 for x in [-4.75,4.75]:bx('rail',(x,0,.655),(.04,14.6,.05))
 for y in [-7.25,7.25]:bx('rail',(0,y,.655),(9.6,.04,.05))
 for x in range(-4,5):
  for y in range(-7,8):
   if abs(x)>3 or abs(y)>6:el('border',(x,y,.65),(.044,.044,.01),8,4)
 area('Key',(-5,-8,15),(0,0,0),1120,10,(1,.78,.55));area('Cool rim',(5,7,10),(0,0,0),1000,8,(.3,.75,1))
 cam((0,-10,18),(0,0,.2),18.8)
 if kind=='demo':
  # The physical base is just a model. Exact distances represented graphically using proportional intervals.
  bx('darkteal',(0,0,.656),(7.8,13.5,.04))
  for x in [-3.6,3.6]:
   for y in [-5.5,-2.4,.9,4.3]:
    el('parkgrass',(x,y,.78),(.37,.34,.13),11,6)
 elif kind=='particles':
  bx('darkteal',(0,0,.657),(8.2,10.0,.06));bx('copper',(0,5.5,.78),(2.5,1,.3))
 elif kind=='model':
  bx('darkteal',(0,0,.656),(8.2,13.3,.06))
  for x in [-3.8,3.8]:
   for y in [-5.5,-3.5,0,3.5,5.5]:
    bx('border',(x,y,.70),(.23,.55,.12))
 return {}
def park():
 R=random.Random(373)
 bx('parkgrass',(0,4,-.18),(35,40,.36))
 bx('concrete',(0,2,.034),(5.3,38,.07))
 for x in [-2.7,2.7]:bx('roadline',(x,2,.08),(.10,38,.018))
 for x,y in [(-5,2),(5,4),(-5,13),(5,17),(-5,22),(5,27)]:
  E.tree(x,y,1.2)
  beam('rail',(x*.8,y,.06),(x*.8,y,3.6),.08)
  el('goldlight',(x*.8,y,3.62),(.22,.22,.19),12,6)
  point('lamp',(x*.8,y,3.4),52,(1,.66,.32),.6)
 bx('cream',(-3.4,1.7,.55),(1.8,.65,.12))
 for x in [-4.05,-2.75]:bx('rail',(x,1.7,.28),(.12,.4,.5))
 area('Warm front',(-2,-4,8),(0,0,0),650,6,(1,.78,.54));area('cool park',(3,7,9),(0,5,0),500,9,(.44,.64,1))
 cam((0,-7.8,4.6),(0,8,2.4),None,31)
 return {'near':project((-1.25,-.2,.10)),'far':project((.8,16,.10))}
def main():
 ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['waterfront','model','particles','demo','park']
 for k in ids:
  path=P/'raw'/k;path.mkdir(parents=True,exist_ok=True)
  if (path/'0000.png').exists() and (path/'anchors.json').exists():continue
  setup()
  a=city(k) if k in ('waterfront','citylight') else park() if k=='park' else stage(k)
  E.bake()
  json.dump(a,open(path/'anchors.json','w'),indent=2);print('ANCHORS',k,a,flush=True)
  S.render.filepath=str(path/'0000.png');bpy.ops.render.render(write_still=True)
  print('DONE',k,flush=True)
if __name__=='__main__':main()
