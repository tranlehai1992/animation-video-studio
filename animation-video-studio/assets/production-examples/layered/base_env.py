import bpy, math, random, os, json, time, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import defaultdict
R=random.Random(4312)
BASE=os.path.dirname(os.path.abspath(__file__))
os.makedirs(BASE+'/bg',exist_ok=True)
W,H=720,1280
S=bpy.context.scene
MODE=os.environ.get("VAC_BG_ENGINE","CYCLES")
COL={
'ground':(.46,.24,.105),'road':(.68,.39,.17),'wetsoil':(.20,.115,.055),'darksoil':(.30,.17,.075),
'raised':(.38,.195,.085),'grass':(.25,.38,.09),'green':(.105,.30,.045),'leaf':(.22,.48,.07),'lightleaf':(.42,.64,.12),
'banana':(.23,.40,.08),'bark':(.25,.13,.055),'wood':(.51,.31,.13),'oldwood':(.31,.17,.07),'bamboo':(.72,.54,.22),
'roof':(.53,.23,.08),'stone':(.49,.45,.37),'iron':(.34,.39,.42),'blue':(.055,.28,.37),'water':(.04,.23,.28),
'water2':(.13,.30,.14),'ripple':(.36,.58,.58),'dull':(.37,.35,.14),'mud':(.25,.16,.10),'white':(.85,.79,.61),
'chicken':(.73,.36,.09),'birdlight':(.92,.81,.55),'red':(.58,.09,.025),'hill1':(.23,.40,.19),'hill2':(.17,.31,.18),
'hill3':(.20,.36,.35),'hill4':(.25,.39,.45),'cloud':(.95,.94,.88),'basket':(.61,.35,.12),'yellow':(.81,.57,.06),'fish':(.73,.41,.09)}
M={}
def mat(name):
 if name in M:return M[name]
 c=COL[name];m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 n=m.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Roughness'].default_value=.82
 if name in ('ground','road','wetsoil','darksoil','raised','mud','wood','oldwood','roof','grass','hill1','hill2','leaf','green','lightleaf','banana','bark','bamboo'):
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3.4 if name in ('ground','road','raised','wetsoil') else (7 if name in ('wood','oldwood','bamboo','bark') else 4)
  tex.inputs['Detail'].default_value=3
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.15;ramp.color_ramp.elements[1].position=.84
  ramp.color_ramp.elements[0].color=tuple(v*.66 for v in c)+(1,);ramp.color_ramp.elements[1].color=tuple(min(1,v*1.23) for v in c)+(1,)
  coord=n.new('ShaderNodeTexCoord');m.node_tree.links.new(coord.outputs['Object'],tex.inputs['Vector']);m.node_tree.links.new(tex.outputs['Fac'],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
  fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=18;fine.inputs['Detail'].default_value=2;m.node_tree.links.new(coord.outputs['Object'],fine.inputs['Vector'])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.065
  m.node_tree.links.new(fine.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 if name in ('water','water2'):
  p.inputs['Roughness'].default_value=.20;p.inputs['Metallic'].default_value=.15
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=12;tex.inputs['Detail'].default_value=2
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.12
  m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
  p.inputs['Coat Weight'].default_value=.3
 if name=='iron':p.inputs['Metallic'].default_value=.55;p.inputs['Roughness'].default_value=.34
 M[name]=m;return m
B=defaultdict(lambda:[[],[]])
def mesh(m,vs,fs):
 a,b=B[m];off=len(a);a.extend(vs);b.extend([tuple(off+x for x in f) for f in fs])
def box(m,c,dim,a=0):
 x,y,z=c;dx,dy,dz=[v/2 for v in dim];ca,sa=math.cos(a),math.sin(a)
 vs=[(x+i*ca-j*sa,y+i*sa+j*ca,z+k) for k in [-dz,dz] for i,j in [(-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy)]]
 mesh(m,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def ell(m,c,r,segments=11,rings=7):
 x,y,z=c;rx,ry,rz=r;vs=[(x,y,z-rz)];fs=[]
 for j in range(1,rings):
  t=-math.pi/2+math.pi*j/rings
  for i in range(segments):
   a=i*math.tau/segments
   vs.append((x+rx*math.cos(t)*math.cos(a),y+ry*math.cos(t)*math.sin(a),z+rz*math.sin(t)))
 vs.append((x,y,z+rz));top=len(vs)-1
 for i in range(segments):
  j=(i+1)%segments;fs.append((0,1+j,1+i));fs.append((top,1+(rings-2)*segments+i,1+(rings-2)*segments+j))
 for k in range(rings-2):
  for i in range(segments):
   j=(i+1)%segments;off=1+k*segments
   fs.append((off+i,off+j,off+j+segments,off+i+segments))
 mesh(m,vs,fs)
def beam(m,a,b,r=.035,r2=None,n=7):
 r2=r if r2 is None else r2;a,b=Vector(a),Vector(b);v=(b-a).normalized()
 right=v.cross(Vector((0,0,1))) if abs(v.z)<.95 else v.cross(Vector((0,1,0)))
 right.normalize();up=v.cross(right);vs=[]
 for c,rr in [(a,r),(b,r2)]:
  for i in range(n):
   a0=math.tau*i/n;vs.append(tuple(c+rr*(math.cos(a0)*right+math.sin(a0)*up)))
 fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
 fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n));mesh(m,vs,fs)
def leaf(m,c,a,l=.3,w=.12,z=.12):
 x,y,h=c;u=Vector((math.cos(a),math.sin(a),0));v=Vector((-math.sin(a),math.cos(a),0));o=Vector((x,y,h));mid=o+u*l*.54+Vector((0,0,z*.72));end=o+u*l+Vector((0,0,z));vs=[tuple(o),tuple(mid+v*w),tuple(mid+Vector((0,0,.025))),tuple(mid-v*w),tuple(end)]
 mesh(m,vs,[(0,1,2),(0,2,3),(1,4,2),(2,4,3)])
def crop(x,y,z=.18,s=1):
 for j in range(7):leaf(['leaf','green','lightleaf'][j%3],(x,y,z),j*math.tau/7+R.random()*.36,.35*s+R.random()*.12*s,.09*s,.15*s+R.random()*.1)
 ell('lightleaf',(x,y,z+.12*s),(.095*s,.1*s,.11*s),7,4)
def tuft(x,y,z=.02,s=1):
 for i in range(4):
  a=R.random()*math.tau;leaf('grass' if i%2 else 'lightleaf',(x,y,z),a,R.uniform(.13,.32)*s,.025*s,R.uniform(.12,.30)*s)
def tree(x,y,s=1,z=0):
 beam('bark',(x,y,z),(x+.08*s,y,z+2.0*s),.15*s,.09*s)
 for j in range(5):
  a=j*math.tau/5;ex=x+.62*s*math.cos(a);ey=y+.62*s*math.sin(a);ez=z+2.2*s+R.random()*.4*s
  beam('bark',(x,y,z+1.35*s),(ex,ey,ez),.065*s,.025*s)
  for k in range(3):
   rr=R.uniform(.48,.76)*s
   ell(['green','leaf','banana'][k%3],(ex+R.uniform(-.35,.35)*s,ey+R.uniform(-.35,.35)*s,ez+R.uniform(.1,.65)*s),(rr,rr,rr*.8),8,5)
 ell('leaf',(x,y,z+2.85*s),(.8*s,.75*s,.65*s),9,5)
def banana(x,y,s=1):
 beam('banana',(x,y,0),(x,y,2.3*s),.11*s,.07*s)
 for j in range(6):
  leaf('leaf' if j%2 else 'banana',(x,y,2.1*s),j*math.tau/6,1.15*s,.26*s,.35*s)
def terrain():
 # far rolling hills form real depth
 box('ground',(0,6,-.48),(46,64,.90))
 for k,(y,scale,base,m) in enumerate([(25,1.0,.3,'hill1'),(38,1.4,.8,'hill2'),(53,2.2,1.7,'hill3'),(74,3,3,'hill4')]):
  nx=44;ny=11;vs=[]
  for j in range(ny):
   yy=y+(j-ny/2)*2.4
   for i in range(nx):
    x=(i-nx/2)*2.9;h=base+scale*(1.1+math.sin(x*.12+k*1.9)+.52*math.cos(x*.22+yy*.09)+.38*math.sin(yy*.18+x*.1))
    z=h*math.sin(math.pi*j/(ny-1))**.55-.08
    vs.append((x,yy,z))
  mesh(m,vs,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)])
 # boundary vegetation rows and distant trees
 for x,y,s in [(-7.4,8,1.1),(-7.5,1,1.0),(8.1,7.5,1.2),(8,12,1.15),(-6.8,14,1.15),(-10,18,.9),(1,19,.8),(12,15,1.2),(-12,10,1.25),(6,19,.82),(-3,21,.85),(16,22,1.1)] :tree(x,y,s)
 for x,y in [(-7,4),(-6.8,5.7),(-6.5,7.4),(7.6,4),(8.4,5.5),(-5.6,12),(6.2,13)]:banana(x,y,.85+R.random()*.3)
 for j in range(450):
  x=R.uniform(-12,12);y=R.uniform(-6.8,16)
  if (-5.5<x<-.4 and -.8<y<9) or (.7<x<6.5 and -1.5<y<6.5):continue
  tuft(x,y,.03,R.uniform(.45,1.4))
 # distant orchard, tiny field rows and natural stony details
 for x in range(-13,14,2):
  for y in [15.8,17.2,18.6]:
   if R.random()>.22:
    ell('green',(x,y,.18),(.56,.55,.23),8,4)
 for j in range(100):
  x=R.uniform(-7,7);y=R.uniform(-5.5,-1.1)
  ell('stone',(x,y,.018),(R.uniform(.018,.09),R.uniform(.025,.075),.028),6,3)
 # country path
 box('road',(.1,4,.012),(1.15,22,.018))
 for j in range(50):
  x=R.uniform(-.46,.55);y=R.uniform(-6,13);ell('stone',(x,y,.025),(R.uniform(.03,.13),.07,.025),6,3)
def garden(mode='grown',flood=False):
 # four dirt raised rows at left
 for k in range(4):
  x=-5.25+k*1.24;z=.19 if mode not in ('old','dry') else .025
  box('raised' if mode not in ('old','dry') else ('wetsoil' if flood else 'darksoil'),(x,3.6,z),(1.02,8.5,.38 if z>.1 else .07))
  for r in range(12):
   y=-.25+r*.67
   if mode=='dry': 
    if r%4==0:leaf('dull',(x,y,.07),.3,.28,.07,-.035)
   elif mode=='old':
    if r%2==0:crop(x,y,.04,.68)
   else:crop(x-.17,y,.4,.64+R.random()*.20);crop(x+.17,y+.22,.4,.63+R.random()*.20)
 if flood:
  box('water',(-3.5,3.6,.13),(5.5,9.2,.08))
  for j in range(44):
   x=R.uniform(-6,-1);y=R.uniform(-.7,7.9);box('ripple',(x,y,.179),(R.uniform(.14,.53),.025,.009),R.uniform(-.25,.25))
 if mode=='dry':
  # black cracks shallow intersecting angular surfaces
  for i in range(105):
   x=R.uniform(-6.0,.0);y=R.uniform(-2.1,8.3);j=R.uniform(.13,.46);a=R.random()*math.tau
   pts=[(x,y,.084),(x+math.cos(a)*j,y+math.sin(a)*j,.084),(x+math.cos(a+.65)*j*1.7,y+math.sin(a+.65)*j*1.7,.084)]
   beam('wetsoil',pts[0],pts[1],.018,.009,4);beam('wetsoil',pts[1],pts[2],.009,.003,4)
def pond(mode='full',where=(3.8,2.9)):
 x,y=where
 box('mud',(x,y,.04),(5.6,6.7,.15))
 # ring earth bank (ground underneath and lowered wet central plane)
 for cx,cy,dx,dy in [(x-2.76,y,.5,6.8),(x+2.76,y,.5,6.8),(x,y-3.22,5.2,.48),(x,y+3.22,5.2,.48)]:
  box('raised',(cx,cy,.24),(dx,dy,.48))
  for j in range(int(max(dx,dy)*5)):
   a=R.uniform(-dx*.48,dx*.48);b=R.uniform(-dy*.48,dy*.48);ell('stone',(cx+a,cy+b,.43),(.13,.12,.10),6,4)
 if mode=='dig':return
 z=.15 if mode=='low' else .35
 box('water2' if mode=='bad' else 'water',(x,y,z),(4.97,5.90,.11))
 for j in range(48):
  rx=R.uniform(x-2.3,x+2.3);ry=R.uniform(y-2.8,y+2.8)
  box('ripple',(rx,ry,z+.06),(R.uniform(.12,.55),R.uniform(.009,.026),.012),R.uniform(-.35,.35))
 # algae margins lily leaves
 for j in range(18):
  a=R.random()*math.tau;px=x+math.cos(a)*2.22;py=y+math.sin(a)*2.65
  ell('banana',(px,py,z+.064),(.12,.095,.012),9,3)
 # fish small shapes swimming near surface
 if mode in ('fish','full','low','bad'):
  for j in range(9):
   fx=R.uniform(x-1.9,x+1.9);fy=R.uniform(y-2.6,y+2.6);angle=R.random()*math.tau
   ell('fish',(fx,fy,z+.055),(.14,.085,.028),8,4)
   leaf('fish',(fx,fy,z+.063),angle,.14,.075,.018)
def coop():
 x,y=4.0,9.3
 box('wood',(x,y,.17),(4.4,3.5,.34))
 for dx in [-1.88,1.88]:
  for dy in [-1.45,1.45]:beam('oldwood',(x+dx,y+dy,.25),(x+dx,y+dy,2.4),.10)
 # upright timber walls
 for j in range(21):
  xx=x-1.95+j*.195;box('wood' if j%3 else 'oldwood',(xx,y+1.52,1.20),(.18,.12,1.9))
 for j in range(14):
  yy=y-1.45+j*.215;box('wood' if j%4 else 'oldwood',(x-1.95,yy,1.25),(.14,.20,1.95))
 # right side wire screen; front open doorway
 for i in range(12):
  xx=x-1.9+i*.35
  if abs(xx-x)<.53:continue
  beam('bamboo',(xx,y-1.55,.30),(xx,y-1.55,1.92),.042)
 for j in range(5):
  beam('bamboo',(x-1.95,y-1.55,.40+j*.34),(x+1.95,y-1.55,.40+j*.34),.028)
 for dx in [-1,1]:
  vs=[(x-2.24,y-1.9,2.18),(x+2.24,y-1.9,2.18),(x+2.24,y,3.30),(x-2.24,y,3.30)] if dx<0 else [(x-2.24,y+1.9,2.18),(x+2.24,y+1.9,2.18),(x+2.24,y,3.30),(x-2.24,y,3.30)]
  mesh('roof',vs,[(0,1,2,3)])
 for j in range(22):
  xx=x-2.22+j*.201
  beam('wood',(xx,y-1.90,2.21),(xx,y,3.32),.044)
  beam('wood',(xx,y,3.32),(xx,y+1.90,2.21),.044)
 # side ramp
 box('wood',(x,y-1.95,.11),(.95,.74,.13))
 for j in range(5):box('oldwood',(x,y-1.67-j*.13,.20-j*.02),(.95,.04,.04))
 for j in range(6): chicken(R.uniform(2.1,5.8),R.uniform(7.0,8.6),.92+R.random()*.16)
def chicken(x,y,s=1):
 ell('chicken',(x,y,.3*s),(.20*s,.28*s,.19*s),8,5);ell('birdlight',(x,y-.18*s,.45*s),(.105*s,.11*s,.10*s),8,5)
 ell('red',(x,y-.184*s,.55*s),(.04*s,.044*s,.065*s),7,4)
 leaf('red',(x,y-.27*s,.44*s),-math.pi/2,.09*s,.04*s,.005)
 leaf('birdlight',(x,y+.17*s,.38*s),math.pi/2,.21*s,.10*s,.17*s)
 for dx in (-.07,.07):beam('yellow',(x+dx*s,y,.20*s),(x+dx*s,y,.035),.012)
def basket(x,y,z=.04,r=.45,greens=False):
 beam('basket',(x,y,z),(x,y,z+.45),r*.75,r,18)
 for j in range(7):
  zz=z+.04+j*.058;rr=r*(.75+.25*j/7)
  for i in range(18):
   a=i*math.tau/18;b=(i+1)*math.tau/18
   beam('bamboo',(x+rr*math.cos(a),y+rr*math.sin(a),zz),(x+rr*math.cos(b),y+rr*math.sin(b),zz),.022,.021,5)
 for i in range(16):
  a=i*math.tau/16;beam('oldwood',(x+r*.75*math.cos(a),y+r*.75*math.sin(a),z),(x+r*math.cos(a),y+r*math.sin(a),z+.46),.016)
 if greens:
  for i in range(12):
   a=R.random()*math.tau;l=R.uniform(.1,r*.85)
   crop(x+l*math.cos(a),y+l*math.sin(a),z+.42,R.uniform(.7,1))
def barrel(x,y,z=.03):
 beam('blue',(x,y,z),(x,y,z+.65),.34,.37,16)
 for zz in [z+.05,z+.3,z+.59]:beam('iron',(x,y,zz),(x,y,zz+.036),.38,.38,16)
def fence():
 for yy in [-.7,1,3,5,7.4,9.3]:
  beam('bamboo',(-.5,yy,.03),(-.5,yy,1.1),.06,.04)
 for i in range(2):
  beam('bamboo',(-.5,-.8,.40+i*.40),(-.5,10.2,.40+i*.40),.045)
 for j in range(20):
  y=-.8+j*.56
  beam('bamboo',(-.5,y,.05),(-.5,y,1.04),.023)
 # vine trellis rear left
 for x in (-5.85,-1.2):
  for y in (6.5,8.8):beam('bamboo',(x,y,.15),(x,y,2.5),.07,.05)
 for y in (6.5,8.8):
  beam('bamboo',(-5.85,y,2.5),(-1.2,y,2.5),.045)
 for j in range(9):
  x=-5.85+j*.58;beam('bamboo',(x,6.5,2.5),(x,8.8,2.5),.03)
  for i in range(5):
   yy=6.5+i*.55;leaf('leaf',(x,yy,2.52),j+i*.8,.32,.14,.10);ell('green',(x+.1,yy,2.25),(.07,.06,.20),8,4)
def wheelbarrow(x,y):
 box('iron',(x,y,.44),(.73,1.10,.32));beam('wood',(x-.3,y+.5,.34),(x-.3,y+1.1,.44),.04);beam('wood',(x+.3,y+.5,.34),(x+.3,y+1.1,.44),.04)
 beam('oldwood',(x-.08,y-.60,.20),(x+.08,y-.60,.20),.22,.22,16)
 for i in range(6):ell('raised',(x+R.uniform(-.28,.28),y+R.uniform(-.4,.4),.64),(.18,.20,.10),7,4)
def mound(x,y):
 for j in range(28):
  a=R.random()*math.tau;r=R.uniform(0,1.1)
  ell('raised',(x+math.cos(a)*r,y+math.sin(a)*r,.14+(1-r/1.25)*.25),(.27,.25,.22),7,4)
def rain():
 pass
def bake():
 for name,(vs,fs) in B.items():
  me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
  ob=bpy.data.objects.new(name,me);S.collection.objects.link(ob);ob.data.materials.append(mat(name))
  if name in ('hill1','hill2','hill3','hill4','cloud','green','leaf','lightleaf','banana','chicken','birdlight','fish','stone'):
   for p in me.polygons:p.use_smooth=True
def base_setup():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 world=bpy.data.worlds.new('sky') if not S.world else S.world;S.world=world
 world.use_nodes=True;n=world.node_tree.nodes;n.clear();out=n.new('ShaderNodeOutputWorld');bg=n.new('ShaderNodeBackground');bg.inputs['Color'].default_value=(.38,.66,.92,1);bg.inputs['Strength'].default_value=.54;world.node_tree.links.new(bg.outputs[0],out.inputs[0])
 S.render.engine=MODE;S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=int(os.environ.get('VAC_BG_SCALE','100'))
 if MODE=='CYCLES':
  S.cycles.samples=int(os.environ.get('VAC_BG_SAMPLES','8'));S.cycles.use_denoising=False;S.cycles.max_bounces=3
 elif MODE=='BLENDER_EEVEE_NEXT': S.eevee.taa_render_samples=12
 S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=92
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
 # warm directional sunlight with soft shadows 
 bpy.ops.object.light_add(type='SUN',location=(-5,-8,15));sun=bpy.context.object;sun.rotation_euler=(math.radians(32),math.radians(-25),math.radians(-28));sun.data.energy=2.7;sun.data.color=(1,.82,.63);sun.data.angle=.13
 bpy.ops.object.light_add(type='AREA',location=(4,-6,11));area=bpy.context.object;area.rotation_euler=(Vector((0,4,0))-area.location).to_track_quat('-Z','Y').to_euler();area.data.energy=600;area.data.shape='DISK';area.data.size=8;area.data.color=(.65,.81,1)
 bpy.ops.object.camera_add();S.camera=bpy.context.object
 return sun
# Cameras: actor feet are placed in the natural foreground, other important props behind.
# loc, lookAt, focal length, actor, actor h
C=[
((-1.8,-6.6,2.8),(-3.1,1.4,.8),34,(-2.0,-1.10,.03),1.85),
((-1.7,-6.7,2.55),(-3.0,.6,.78),36,(-2.0,-1.7,.03),1.75),
((4.9,-7.6,4.1),(1.1,.8,.45),31,(1.1,-.75,.03),1.80),
((8.1,-13,7.4),(0,3.9,1.0),35,(.12,-2.4,.03),2),
((7.0,-7.4,3.8),(2.5,2.8,.55),33,(.1,-.8,.03),1.75),
((5.1,-6.8,3.0),(3.4,1.1,.6),39,(3.4,-1.1,.03),1.7),
((1.5,-.8,3.0),(4.3,8.5,1.0),34,(2.2,5.5,.03),1.8),
((5.6,-6.0,2.65),(3.9,3.2,.60),35,(3.0,-.85,.03),1.7),
((8.0,-4.8,3.6),(3.5,2.6,.35),39,(5.2,-.6,.03),1.6),
((7.8,-10,7.0),(1.1,3.5,.35),35,(5.0,-1.0,.03),1.6),
((-1.0,-7.0,2.75),(-3.5,.6,.8),34,(-2.0,-1.5,.03),1.85),
((.8,1.5,3.05),(3.9,8.8,.88),35,(2.5,5.7,.03),1.7),
((7.4,-7.0,3.8),(3.4,2.3,.3),33,(5.0,-.85,.06),1.7),
((-1.0,-7.5,3.7),(-3.3,1.9,.65),34,(-2,-.85,.03),1.7),
((-1.8,-6.9,3.3),(-3.6,2.1,.68),37,(-2,-1.0,.03),1.7),
((5.8,-10.1,5.1),(-1.1,3.4,1.15),35,(.25,-.85,.03),1.8),
((10.7,-16.6,10.1),(0,4.4,1.0),36,(.10,-2.5,.03),2.25),
((-1.8,-6.6,2.8),(-3.1,1.4,.8),34,(-2.0,-1.10,.03),1.85)
]
def project(p):
 x=world_to_camera_view(S,S.camera,Vector(p));return [round(x.x*W),round((1-x.y)*H)]
def build(i):
 global B
 B=defaultdict(lambda:[[],[]]);R.seed(4312)
 sun=base_setup();terrain()
 # always add horizon cloud puffs at y=33+
 for x,y,z,s in [(-19,32,12,3),(8,42,14,3.4),(25,47,10,3.2),(-3,48,15,2.8),(-30,57,15,4)]:
  for j in range(5):ell('cloud',(x+j*s*.57,y+R.uniform(-.3,.3),z+R.uniform(-.8,.8)),(s*.9,s*.48,s*.32),10,6)
 if i==0:
  garden('old',True);sun.data.energy=1.3;sun.data.color=(.82,.88,1); S.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.33,.48,.63,1)
  basket(-3.1,-1.12,.01,.53,True)
 elif i==1:
  garden('dry');basket(-3.4,-1.2,.01,.43,False)
 elif i==2:
  garden('grown');pond('dig');mound(.75,1.65);wheelbarrow(1.8,-.3)
 elif i in [3,4,5,7,8,9,12,16]:
  garden('grown');pond('low' if i==4 else 'bad' if i==9 else 'fish')
  if i>=7:coop()
  if i>=15:fence()
  if i==4:
   # pipe from pond to garden, hand watering pump
   beam('iron',(1.4,1.3,.38),(1.4,1.3,.92),.06)
   beam('iron',(1.4,1.3,.92),(.55,1.3,.92),.055)
   beam('iron',(.55,1.3,.92),(.55,1.3,.66),.045)
   beam('wood',(1.4,1.3,.8),(1.9,1.3,1.35),.04)
   barrel(.65,-.2)
  if i==5:
   basket(2.0,-.4,.01,.42,False);ell('bamboo',(4.1,-.3,.31),(.34,.25,.32))
  if i==7:
   barrel(2.1,-.1);basket(2.6,0,.02,.40,False)
  if i==12:
   mound(5.0,-.5);wheelbarrow(3.1,-.9)
 elif i in [6,10,11,13,14,15,17]:
  garden('grown');pond('fish');coop()
  if i==10:basket(-3.1,-.6,.02,.60,True)
  if i==11:basket(2.0,7.0,.02,.46,True)
  if i==13:
   mound(-4.2,-.75);wheelbarrow(-3.1,-1.45)
  if i==14:
   for k in range(9):chicken(R.uniform(-5.9,-1),R.uniform(-.25,3.4),1.0)
  if i>=15:fence()
  if i==17:basket(-3.1,-1.12,.01,.53,True)
 bake()
 loc,look,lens,actor,h=C[i];cam=S.camera;cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=150
 bpy.context.view_layer.update()
 feet=project(actor);head=project((actor[0],actor[1],actor[2]+h))
 a={'scene':i,'x':max(125,min(600,feet[0])),'y':max(650,min(1140,feet[1])),'h':max(160,min(420,abs(feet[1]-head[1]))),'water':project((3.8,2.9,.4)),'pond':project((3.8,2.9,.4)),'garden':project((-3.4,2.4,.42)),'coop':project((4,8,1.7)),'target':project((1,1,.3))}
 # Ground contact adjusted against rendered keyframes.
 if i in (4,7):a['x']=150
 if i==6:a.update(x=565,y=745,h=240)
 if i==11:a.update(x=345,y=875,h=300)
 S.render.filepath=BASE+'/bg/bg-%02d.jpg'%i
 return a
def main():
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 inds=[int(x) for x in args] if args else range(18)
 anchors={}
 p=BASE+'/anchors.json'
 if os.path.exists(p):
  try:anchors={a['scene']:a for a in json.load(open(p))}
  except:pass
 for i in inds:
  st=time.time();a=build(i);anchors[i]=a;json.dump([anchors[k] for k in sorted(anchors)],open(p,'w'),indent=2)
  print('ANCHOR',i,a,flush=True)
  bpy.ops.render.render(write_still=True)
  print('DONE',i,'SECONDS',round(time.time()-st,2),flush=True)
if __name__=='__main__':main()
