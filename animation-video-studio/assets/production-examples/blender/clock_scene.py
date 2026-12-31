import bpy,math,os,sys,json,random,time
from pathlib import Path
from collections import defaultdict
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base_env as E
BASE=Path(__file__).parent;T=json.load(open(BASE/'timeline.json'));S=bpy.context.scene;R=random.Random(917)
FPS=15;W,H=480,854
E.COL.update({'wall':(.35,.28,.20),'plaster':(.55,.40,.24),'warmwood':(.36,.16,.065),'darkwood':(.135,.060,.027),'oak':(.53,.32,.13),'oaker':(.42,.225,.09),'desk':(.31,.14,.045),'brass':(.74,.44,.14),'brightbrass':(.87,.65,.25),'copper':(.57,.24,.095),'blackmetal':(.055,.073,.073),'cream':(.88,.78,.53),'ink':(.06,.045,.028),'blueglass':(.12,.34,.48),'tealcloth':(.13,.35,.34),'lampcloth':(.91,.72,.42),'paper':(.83,.75,.57),'bookred':(.43,.13,.085),'bookgreen':(.12,.24,.165),'bookblue':(.09,.22,.31),'graysteel':(.29,.35,.37),'darkplate':(.09,.125,.13),'greenplate':(.055,.19,.18),'mainspring':(.48,.58,.62),'rubber':(.045,.053,.051),'toyred':(.65,.19,.085),'warm':(.56,.37,.18),'orange':(.95,.45,.13)})
# Animation references and object building helpers
def mat(m,metal=None,rough=None,emission=None):
 a=E.mat(m);p=a.node_tree.nodes.get('Principled BSDF')
 if metal is not None:p.inputs['Metallic'].default_value=metal
 if rough is not None:p.inputs['Roughness'].default_value=rough
 if emission is not None:
  p.inputs['Emission Color'].default_value=(*E.COL[m],1);p.inputs['Emission Strength'].default_value=emission
 return a
def woodgrain(m):
 a=mat(m,0,.53);n=a.node_tree.nodes;p=n.get('Principled BSDF');L=a.node_tree.links
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5.8;tex.inputs['Detail'].default_value=3.4;tex.inputs['Roughness'].default_value=.67
 vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(2,12,.55)
 coord=n.new('ShaderNodeTexCoord');L.new(coord.outputs['Object'],vec.inputs[0]);L.new(vec.outputs['Vector'],tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');c=E.COL[m];ramp.color_ramp.elements[0].position=.20;ramp.color_ramp.elements[1].position=.80;ramp.color_ramp.elements[0].color=tuple(v*.55 for v in c)+(1,);ramp.color_ramp.elements[1].color=tuple(min(1,v*1.28) for v in c)+(1,)
 L.new(tex.outputs['Fac'],ramp.inputs[0]);L.new(ramp.outputs['Color'],p.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.025;L.new(tex.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],p.inputs['Normal'])
def linkmesh(name,m,vs,fs,parent=None,loc=None,bevel=0):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);S.collection.objects.link(o)
 if m:o.data.materials.append(mat(m))
 if parent:o.parent=parent
 if loc:o.location=loc
 if bevel:
  mod=o.modifiers.new('Soft manufactured edges','BEVEL');mod.width=bevel;mod.segments=2;mod.affect='EDGES'
  no=o.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL')
 return o
def empty(name,c=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);S.collection.objects.link(o);o.parent=parent;o.location=c;return o
def cube(name,m,c,d,parent=None,bevel=.025,rot=None):
 x,y,z=[v/2 for v in d];v=[(a*x,b*y,k*z) for a,b,k in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
 f=[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]
 o=linkmesh(name,m,v,f,parent,c,bevel)
 if rot:o.rotation_euler=rot
 return o
def cyl(name,m,c,r,depth,parent=None,axis='y',n=48,bevel=.012,r2=None):
 a1=r if r2 is None else r2
 vs=[(rr*math.cos(i*math.tau/n),(-depth/2 if k==0 else depth/2),rr*math.sin(i*math.tau/n)) for k,rr in [(0,r),(1,a1)] for i in range(n)]
 fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 o=linkmesh(name,m,vs,fs,parent,c,bevel)
 if axis=='z':o.rotation_euler.x=math.pi/2
 elif axis=='x':o.rotation_euler.z=math.pi/2
 # curvature only; keep face flats
 for p in o.data.polygons:
  if p.index>=2:p.use_smooth=True
 return o
def beam(name,m,a,b,r,parent=None,n=14):
 a,b=Vector(a),Vector(b);v=b-a;o=cyl(name,m,tuple((a+b)/2),r,v.length,parent,'y',n,.006)
 o.rotation_euler=v.to_track_quat('Y','Z').to_euler();return o
def extrude(name,m,pts,y0,y1,parent=None,loc=None,bevel=.015):
 n=len(pts);vs=[(x,y,z) for y in [y0,y1] for x,z in pts]
 fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return linkmesh(name,m,vs,fs,parent,loc,bevel)
def text3(name,body,c,size,m='ink',parent=None,align='CENTER'):
 cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.align_x=align;cu.align_y='CENTER';cu.size=size;cu.extrude=.0007
 o=bpy.data.objects.new(name,cu);S.collection.objects.link(o);o.data.materials.append(mat(m));o.parent=parent;o.location=c;o.rotation_euler.x=math.pi/2;return o
def line_box(name,m,a,b,depth,width,parent=None):
 a,b=Vector(a),Vector(b);v=b-a
 o=cube(name,m,tuple((a+b)/2),(width,depth,v.length),parent,.009)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def area(name,loc,look,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(look)-o.location).to_track_quat('-Z','Y').to_euler()
def point(name,loc,power,color,r):
 d=bpy.data.lights.new(name,'POINT');d.energy=power;d.color=color;d.shadow_soft_size=r;o=bpy.data.objects.new(name,d);S.collection.objects.link(o);o.location=loc
def camera(loc,look,lens=43):
 c=S.camera;c.location=loc;c.rotation_euler=(Vector(look)-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='PERSP';c.data.lens=lens;c.data.clip_end=80
def project(p):
 q=world_to_camera_view(S,S.camera,Vector(p));return [round(q.x*720),round((1-q.y)*1280)]
def setup():
 global S
 E.B=defaultdict(lambda:[[],[]]);E.M={};E.R.seed(4312);R.seed(917)
 sun=E.base_setup();S=E.S;sun.data.energy=.0
 for o in list(bpy.data.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 S.render.engine='CYCLES';S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=100;S.render.threads_mode='FIXED';S.render.threads=8
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=12
 S.render.use_persistent_data=True;S.cycles.device='CPU';S.cycles.samples=int(os.getenv('CLOCK_SAMPLES','5'));S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';S.cycles.denoising_prefilter='FAST';S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=8
 bg=S.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.32,.40,.52,1);bg.inputs['Strength'].default_value=.29
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
 for m in ['warmwood','darkwood','oak','oaker','desk']:woodgrain(m)
 for m,c in [('brass',.76),('brightbrass',.83),('copper',.69),('graysteel',.73),('mainspring',.83),('blackmetal',.40)]:mat(m,c,.3)
 mat('lampcloth',0,.64,.22);mat('blueglass',0,.84,.14)
def room():
 # Cozy miniature room, warm practical light and blue window fill. Real meshes cast shadows.
 E.box('oak',(0,0,-.22),(11,10,.43))
 for j in range(-12,13):
  for i in range(-2,3):
   x=i*2.1+(j%2)*1.05;y=j*.43
   E.box('oak' if (i+j)%3 else 'oaker',(x,y,.012),(2.06,.414,.026))
 E.box('wall',(-4.6,1.2,2.3),(.22,5.8,4.6))
 E.box('wall',(0,3.82,3.0),(13,.28,6.2))
 # Continuous wall and recessed blue window; eliminate uncovered background gaps.
 E.box('wall',(0,3.16,2.8),(12,.24,5.6))
 E.box('darkwood',(2.0,2.99,2.62),(2.53,.10,2.59));E.box('blueglass',(2.0,2.91,2.62),(2.30,.05,2.33))
 for x in [.80,2.0,3.2]:E.box('warmwood',(x,2.85,2.62),(.105,.11,2.48))
 for z in [1.40,2.62,3.83]:E.box('warmwood',(2.0,2.85,z),(2.50,.11,.105))
 # Back wall molding and narrow wall shelf with books.
 E.box('darkwood',(0,3.0,.15),(9,.13,.25))
 for z in [1.25,2.2,3.15]:
  E.box('darkwood',(-2.92,2.60,z),(2.20,.64,.13))
  for j in range(10):
   x=-3.91+j*.203;hh=R.uniform(.36,.72);col=R.choice(['bookred','bookgreen','bookblue','paper'])
   E.box(col,(x,2.56,z+.12+hh/2),(.17,.42,hh))
   for zz in [z+.15,z+.10+hh]:E.box('paper',(x,2.334,zz),(.14,.016,.025))
 for x in [-4.04,-1.80]:E.box('warmwood',(x,2.64,2.25),(.12,.60,2.2))
 # Decorative frame and lamp on wall.
 E.box('darkwood',(-.25,2.98,2.96),(1.15,.14,.93));E.box('paper',(-.25,2.886,2.96),(1.01,.065,.78));E.box('bookgreen',(-.22,2.842,2.94),(.72,.025,.52))
 for i in range(4):E.box('paper',(-.42+i*.16,2.824,2.78+i*.10),(.10,.015,.20+i*.07))
 # Workbench centered, a lamp and familiar props.
 E.box('desk',(.25,.45,.90),(3.15,1.6,.16))
 E.box('warmwood',(.25,.45,.73),(3.05,1.48,.21))
 for x in [-1.10,1.60]:
  for y in [-.19,1.05]:E.box('darkwood',(x,y,.405),(.22,.22,.80))
 E.box('oak',(.25,-.31,.77),(1.12,.055,.17));E.box('brass',(.25,-.355,.77),(.18,.05,.035))
 # desktop books left, right table lamp; room foreground contains real occluders.
 for j,(col,a,ww) in enumerate([('bookgreen',-.12,.66),('paper',.13,.62),('bookred',-.07,.70)]):
  E.box(col,(-.88,.84,1.01+j*.095),(ww,.46,.085),a)
 E.box('paper',(-.63,-.04,1.002),(.58,.46,.016),-.12)
 E.box('copper',(1.50,.89,1.02),(.34,.33,.055))
 E.beam('brass',(1.50,.89,1.04),(1.50,.89,1.82),.045,n=16)
 E.bake()
 # True shade (truncated brass cone), illuminate clock from right and casting crisp soft-edged shadows.
 cyl('lamp shade','lampcloth',(1.5,.89,1.91),.25,.25,None,'z',32,.014,r2=.43)
 point('Desk practical',(1.5,.89,1.77),55,(1.0,.70,.38),.1)
 area('Warm key',(-2.3,-2.9,3.6),(.2,.1,1.5),390,1.7,(1,.72,.42))
 area('Cool window',(1.9,2.65,3.2),(.0,.3,1.8),265,2.1,(.44,.72,1))
 area('Front soft fill',(3.6,-4.2,3.2),(0,0,1.6),110,4.3,(.78,.84,1))
def sprite_plane(name,file,c,width,height,parent=None):
 image=bpy.data.images.load(str(BASE/'sprites'/file),check_existing=True)
 m=bpy.data.materials.new(name+' | RGBA light-reactive cutout');m.use_nodes=True;N=m.node_tree.nodes;N.clear();L=m.node_tree.links
 tex=N.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Linear';tex.extension='CLIP'
 pri=N.new('ShaderNodeBsdfPrincipled');pri.inputs['Roughness'].default_value=.78;pri.inputs['Emission Strength'].default_value=.16;L.new(tex.outputs['Color'],pri.inputs['Base Color']);L.new(tex.outputs['Color'],pri.inputs['Emission Color'])
 tr=N.new('ShaderNodeBsdfTransparent');mix=N.new('ShaderNodeMixShader');L.new(tex.outputs['Alpha'],mix.inputs[0]);L.new(tr.outputs[0],mix.inputs[1]);L.new(pri.outputs[0],mix.inputs[2]);out=N.new('ShaderNodeOutputMaterial');L.new(mix.outputs[0],out.inputs[0])
 # Alpha transparency physically participates in Cycles shadow rays; no overlay compositing.
 vs=[(-width/2,0,0),(width/2,0,0),(width/2,0,height),(-width/2,0,height)]
 o=linkmesh(name,None,vs,[(0,1,2,3)],parent,c);o.data.materials.append(m);uv=o.data.uv_layers.new()
 for v,coord in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):v.uv=coord
 return o,tex
def actor(pose,c=(-1.13,-.66,.018),h=1.78):
 return sprite_plane('Mình • 2D actor in 3D',pose+'-00.png',c,h*490/505,h)
def actor_anim(o,tex,pose,t,faceto=True,phase0=False):
 q=0 if phase0 else int((t*32)%72)//6*6;tex.image=bpy.data.images.load(str(BASE/'sprites'/f'{pose}-{q:02}.png'),check_existing=True)
 if faceto:
  v=S.camera.location-o.location;o.rotation_euler.z=math.atan2(v.x,-v.y)
def clock_case(front=True,at=(.38,.30,.98),key=False):
 root=empty('Antique mantel clock',at)
 if not front:root.rotation_euler.z=math.pi
 # ebonized wood case, hand-carved look and gold dial frame.
 cube('Base plinth','darkwood',(0,0,.11),(1.62,.82,.22),root,.075)
 cube('Base molding','warmwood',(0,0,.25),(1.45,.72,.10),root,.036)
 # Rear arched wood panel. Face rear exposed in discovery.
 pts=[(-.69,.29),(.69,.29),(.69,1.30)]+[(.69*math.cos(i*math.pi/24),1.30+.69*math.sin(i*math.pi/24)) for i in range(1,25)]
 extrude('Solid arched rear case','darkwood',pts,.22,.35,root,None,.026)
 extrude('Arched upper dial support','warmwood',[(-.69,1.13),(.69,1.13)]+[(.69*math.cos(i*math.pi/32),1.29+.69*math.sin(i*math.pi/32)) for i in range(0,33)],-.29,.23,root,None,.030)
 for x in [-.62,.62]:
  cube('Carved pillar','darkwood',(x,0,.77),(.24,.68,1.02),root,.05)
  for z in [.35,1.12]:cube('Pillar cap','warmwood',(x,-.015,z),(.30,.72,.10),root,.02)
 # dangling pendulum behind dial in open lower viewing window.
 pend=empty('Pendulum pivot',(0,-.10,1.18),root)
 beam('Rod','brass',(0,0,0),(0,0,-.71),.025,pend)
 cyl('Pendulum bob','brightbrass',(0,0,-.68),.145,.08,pend,'y',48,.014)
 cyl('Bob center','brass',(0,-.048,-.68),.08,.02,pend)
 # Front dial y negative, multiple 3D rings and physically raised indices.
 dial_y=-.355;z=1.43
 cyl('Brass dial rim','brass',(0,dial_y,z),.605,.14,root,'y',80,.018)
 cyl('Ivory clock dial','cream',(0,dial_y-.078,z),.552,.035,root,'y',80,.01)
 for j in range(60):
  ang=math.tau*j/60;x=.498*math.sin(ang);zz=z+.498*math.cos(ang)
  ln=.06 if j%5==0 else .027
  cube('Dial index','ink',(x,dial_y-.105,zz),(.021 if j%5==0 else .010,.012,ln),root,.001,(0,ang,0))
 for i,n in [(0,'XII'),(1,'I'),(2,'II'),(3,'III'),(4,'IV'),(5,'V'),(6,'VI'),(7,'VII'),(8,'VIII'),(9,'IX'),(10,'X'),(11,'XI')]:
  ang=math.tau*i/12;text3('Roman hour '+n,n,(.385*math.sin(ang),dial_y-.111,z+.385*math.cos(ang)),.084,'ink',root)
 hour=empty('Hour hand',(0,dial_y-.138,z),root);minute=empty('Minute hand',(0,dial_y-.17,z),root);second=empty('Seconds hand',(0,dial_y-.20,z),root)
 for o,ln,w,m in [(hour,.25,.055,'blackmetal'),(minute,.405,.035,'blackmetal'),(second,.45,.015,'copper')]:
  cube('Hand',m,(0,0,ln*.42),(w,.018,ln),o,.01)
 cyl('Hand pivot','brass',(0,dial_y-.23,z),.044,.025,root)
 # Rear winding socket, exposed only when clock turned around.
 cyl('Rear keyhole bezel','brass',(.15,.36,1.40),.10,.045,root)
 cyl('Winding socket','blackmetal',(.15,.39,1.40),.047,.018,root)
 keyroot=empty('Winding key',(.15,.405,1.40),root)
 if key:
  cyl('Key shaft','graysteel',(0,.145,0),.035,.29,keyroot)
  cube('Key bridge','brightbrass',(0,.30,0),(.36,.06,.085),keyroot,.023)
  for x in [-.16,.16]:cyl('Key wing','brass',(x,.30,0),.075,.045,keyroot,'y',32,.016)
 return dict(root=root,pend=pend,hour=hour,minute=minute,second=second,key=keyroot)
def clock_anim(c,t,run=True,decay=1,exact=False):
 phase=math.tau*t/1.4
 c['pend'].rotation_euler.y=.13*math.sin(phase)*decay if run else 0
 # Illustrative 10:10 dial; the seconds hand steps once each 0.7-second visual beat.
 ticks=int(t) if run else 0
 if exact:ticks=0
 c['hour'].rotation_euler.y=math.tau*(10+10/60)/12
 c['minute'].rotation_euler.y=math.tau*10/60+(math.tau*ticks/3600 if run else 0)
 c['second'].rotation_euler.y=(math.tau*ticks/60 if run else 0)
def gear(name,c,r,teeth,m='brass',depth=.14,parent=None,spokes=5,escape=False):
 o=empty(name,c,parent);n=teeth*4;RR=[]
 # Tooth outline, radial root/tip pairs, independent original simplified visual model.
 for j in range(teeth):
  for k,f in enumerate([0,.24,.55,.84]):
   angle=math.tau*(j+f)/teeth;rr=r*(.94 if k in [0,3] else 1.055)
   if escape and k==2:rr=r*1.11
   RR.append((rr*math.cos(angle),rr*math.sin(angle)))
 inner=r*.57;vs=[]
 for y in [-depth/2,depth/2]:
  vs.extend([(x,y,z) for x,z in RR]);vs.extend([(inner*math.cos(math.tau*(j+(k/4))/teeth),y,inner*math.sin(math.tau*(j+(k/4))/teeth)) for j in range(teeth) for k in range(4)])
 # inner vertices evenly spaced; outer positions uneven but edges create real tooth profiles.
 fs=[]
 for i in range(n):
  j=(i+1)%n;fs.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
 linkmesh(name+' teeth',m,vs,fs,o,None,.008)
 for i in range(spokes):
  a=math.tau*i/spokes;dx=math.sin(a);dz=math.cos(a)
  cube('Spoke',m,(dx*r*.33,0,dz*r*.33),(.108*r/.5,depth*.92,r*.66),o,.012,(0,a,0))
 cyl('Gear hub','brightbrass',(0,0,0),r*.20,depth*1.35,o,'y',40,.012)
 cyl('Axle','graysteel',(0,-depth*.80,0),r*.065,depth*.45,o,'y',24,.006)
 return o
def spring_mesh(name,c,r,parent=None):
 # Flat spiral strip, animated by continuously varying winding in a fixed outer barrel.
 N=250;vs=[(0,0,0)]*((N+1)*4);fs=[]
 for j in range(N):
  a=j*4;b=(j+1)*4
  for k in range(4):fs.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
 fs.extend([(0,1,2,3),(N*4,N*4+3,N*4+2,N*4+1)])
 o=linkmesh(name,'mainspring',vs,fs,parent,c,.0);o['outer_radius']=r;return o
def spring_anim(o,u):
 r=float(o['outer_radius']);turns=4.6-.55*u
 for j in range(251):
  f=j/250;th=math.tau*turns*(f-1)+.18;rad=.16+(r-.16)*f**(1.68-.82*u)
  for k,(dy,dr) in enumerate([(-.10,-.025),(-.10,.025),(.10,.025),(.10,-.025)]):
   rr=rad+dr;o.data.vertices[j*4+k].co=(rr*math.cos(th),dy,rr*math.sin(th))
 o.data.update()
def mechanism_set():
 # Opened clock back, dimensional wood-and-brass plates and mounting posts.
 cube('Workshop depth backdrop','wall',(0,1.15,2.5),(12,.20,8.5),None,.0)
 cube('Back wall of case','darkwood',(0,.67,2.5),(3.75,.32,4.25),None,.08)
 cube('Movement mounting plate','darkplate',(0,.42,2.52),(3.25,.12,3.82),None,.06)
 for x in [-1.7,1.7]:cube('Case side','warmwood',(x,.10,2.52),(.22,1.16,4.17),None,.045)
 for z in [.47,4.57]:cube('Case frame','darkwood',(0,.10,z),(3.75,1.14,.21),None,.04)
 for x in [-1.43,1.43]:
  for z in [.81,4.25]:cyl('Mounting screw','brightbrass',(x,.31,z),.075,.075,None,'y',24,.009)
 area('Amber desk key',(-3,-4,5),(0,0,2.7),650,3.1,(1,.76,.42))
 area('Cool rim',(3,-1.7,4.6),(0,0,2.9),350,2.6,(.48,.75,1))
 area('Front fill',(0,-4.8,2.0),(0,0,2.8),180,3.2,(.90,.89,.78))
def train(runaway=False):
 mechanism_set()
 # Adjacent pitch circle centers share common tooth module. Three wheel train, simplified for illustration.
 A=gear('Barrel wheel',(-.70,.07,3.25),.72,36,'brass',.16)
 B=gear('Intermediate wheel',(.38,.07,3.25),.36,18,'brightbrass',.15)
 C=gear('Output wheel',(.38,.07,2.57),.32,16,'copper',.15)
 cyl('Mainspring drum','darkplate',(-.70,-.115,3.25),.60,.22,None,'y',64,.02)
 cyl('Barrel axle','brass',(-.70,-.249,3.25),.115,.12,None,'y',36,.012)
 sp=spring_mesh('Visible spiral mainspring',(-.70,-.28,3.25),.54)
 for x,z,r in [(.38,3.25,.07),(.38,2.57,.05)]:
  beam('Shaft','graysteel',(x,.35,z),(x,-.24,z),r)
 # reduced output dial below: used for free spin thought experiment.
 root=empty('Small output clock dial',(.0,-.10,1.55))
 cyl('Dial trim','brass',(0,0,0),.49,.13,root,'y',54,.014)
 cyl('Dial plate','cream',(0,-.08,0),.44,.032,root,'y',54,.009)
 for k in range(12):
  ang=math.tau*k/12;cube('Dial mark','ink',(.395*math.sin(ang),-.106,.395*math.cos(ang)),(.025,.012,.042),root,.002,(0,ang,0))
 h=empty('Fast output hand',(0,-.13,0),root);cube('Pointer','blackmetal',(0,0,.18),(.036,.023,.35),h,.008)
 return dict(A=A,B=B,C=C,spring=sp,hand=h)
def escape_set():
 mechanism_set()
 # Enlarged anchor escapement teaching model. Anchor rocks with pendulum; wheel releases in small steps.
 x=0;z=2.89;wheel=gear('Escape wheel',(x,-.04,z),.84,24,'brass',.16,escape=True)
 pivotz=3.94
 fork=empty('Anchor rocking pivot',(0,-.19,pivotz))
 cyl('Anchor pivot','graysteel',(0,0,0),.105,.14,fork)
 line_box('Left anchor arm','graysteel',(0,0,0),(-.69,0,-.63),.15,.15,fork)
 line_box('Right anchor arm','graysteel',(0,0,0),(.69,0,-.63),.15,.15,fork)
 cube('Left pallet','copper',(-.69,-.035,-.64),(.15,.20,.28),fork,.014,(0,.3,0))
 cube('Right pallet','copper',(.69,-.035,-.64),(.15,.20,.28),fork,.014,(0,-.3,0))
 # The pendulum is shown slightly behind the wheel to avoid obstructing the contact points.
 pend=empty('Pendulum',(.0,.12,pivotz))
 beam('Pendulum rod','graysteel',(0,0,0),(0,0,-2.12),.036,pend)
 cyl('Pendulum weight','brightbrass',(0,-.045,-2.12),.30,.10,pend,'y',56,.019)
 cyl('Pendulum bob detail','brass',(0,-.103,-2.12),.215,.035,pend,'y',48,.012)
 return dict(wheel=wheel,fork=fork,pend=pend)
def toycar(at=(-.93,-.02,.995)):
 root=empty('Spring driven toy car',at);cube('Toy wooden chassis','toyred',(0,0,.14),(.72,.41,.20),root,.05)
 cube('Toy cabin','oak',(-.10,0,.29),(.35,.31,.21),root,.045)
 cube('Toy cabin window','blueglass',(-.10,-.164,.29),(.23,.016,.12),root,.012)
 wheels=[]
 for x in [-.23,.23]:
  for y in [-.23,.23]:
   w=empty('Wheel axle',(x,y,.115),root);cyl('Wheel','rubber',(0,0,0),.115,.08,w,'y',28,.01);cyl('Wheel hub','brass',(0,-.048,0),.056,.026,w,'y',28,.008);wheels.append(w)
 key=empty('Toy wind-up key',(-.05,-.27,.235),root);cyl('Key stem','graysteel',(0,-.065,0),.019,.14,key,'y',24,.004)
 cube('Toy key grip','brightbrass',(0,-.145,0),(.16,.035,.043),key,.012)
 return dict(root=root,wheels=wheels,key=key)
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def interp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def build(s):
 setup();sid=s['id'];kind=s['kind'];D=s['duration'];A={}
 if sid in ('hook','discover','wind','toy','payoff','pendulum'):
  room();front=sid not in ('discover','wind');c=clock_case(front=front,key=sid=='wind',at=(.38,.62,.98) if sid=='toy' else (.38,.30,.98));A['clock']=c
  if sid in ('hook','discover','payoff','toy'):
   o,tex=actor(s.get('pose','curious'));A['actor']=o;A['tex']=tex
  if sid=='wind':
   # Hand touches the grip, in the very same 3D scene. Since clock is turned, key is x=.23, y=-.405.
   h,ht=sprite_plane('Closeup 2D hand','hand.png',(-.14,-.43,2.27),.68,.34);A['hand']=h
  if sid=='toy':A['car']=toycar()
 elif sid in ('inside','spring','gears','runaway'):
  A['train']=train(runaway=sid=='runaway')
 else:A['escape']=escape_set()
 def update(i):
  t=i/FPS;q=i/max(1,s['native']-1);e=sm(q)
  if sid in ('hook','payoff'):
   # Same camera and actor pose at seam; visible 3D foreground occlusion and shadows.
   k=.16*math.sin(math.pi*q) if sid=='hook' else .04*math.sin(math.pi*q)
   camera((1.6+k,-6.8+.15*k,3.0),(-.37,.0,1.55),39)
   actor_anim(A['actor'],A['tex'],'curious',t,True,phase0=(i==0 and sid=='hook' or i==s['native']-1 and sid=='payoff'))
   if sid=='hook':clock_anim(A['clock'],t,True,decay=max(0,1-sm((t-2.4)/1.3)),exact=(i==0))
   else:
    factor=max(0,1-q*1.65)
    clock_anim(A['clock'],t,run=q<.62,decay=factor,exact=q>=.62)
  elif sid=='discover':
   camera(interp((1.28,-6.8,3.15),(1.05,-6.43,3.11),e),(-.42,.10,1.62),39)
   actor_anim(A['actor'],A['tex'],'think',t)
   clock_anim(A['clock'],0,False)
  elif sid=='wind':
   camera(interp((.55,-3.6,2.69),(.45,-3.25,2.65),e),(.28,-.15,2.38),58)
   key=A['clock']['key'];turn=sm((t-.52)/1.94)*math.tau*.80;key.rotation_euler.y=-turn
   # Arm follows a small turn at key grip; physical shadow in room.
   A['hand'].location=(-.11+.040*math.sin(turn),-.46,2.20+.022*math.sin(turn));A['hand'].rotation_euler.y=-.12*math.sin(turn)
   clock_anim(A['clock'],max(0,t-2.7),t>=2.7)
  elif sid=='inside':
   tr=A['train'];camera(interp((2.5,-7.45,4.01),(1.36,-6.75,3.61),e),(.0,.04,2.56),45)
   spring_anim(tr['spring'],.22+.15*q);ang=-t*.16
   tr['A'].rotation_euler.y=ang;tr['B'].rotation_euler.y=-ang*2+math.pi/18;tr['C'].rotation_euler.y=ang*36/16+math.pi/16;tr['hand'].rotation_euler.y=t*.015
  elif sid=='spring':
   tr=A['train'];camera(interp((.45,-4.28,3.72),(.15,-3.90,3.59),e),(-.67,-.12,3.2),52)
   # Move first toward tightened coil, then relax; source stays fixed in drum.
   u=.78*(1-sm((t-.20)/2.2)) if t<2.70 else .10+.75*sm((t-2.70)/(D-2.70));spring_anim(tr['spring'],u)
   tr['A'].rotation_euler.y=-max(0,t-2.7)*.20;tr['B'].rotation_euler.y=-tr['A'].rotation_euler.y*2+math.pi/18;tr['C'].rotation_euler.y=tr['A'].rotation_euler.y*36/16+math.pi/16
  elif sid in ('gears','runaway'):
   tr=A['train'];camera(interp((1.55,-6.0,3.75),(0.78,-5.55,3.49),e),(.02,0,2.80 if sid=='gears' else 2.53),44)
   if sid=='gears':ang=t*.31;handang=t*.02
   else:ang=t*.90+sm(t/1.8)*1.9;handang=t*2.5
   spring_anim(tr['spring'],.25 if sid=='gears' else min(.98,.22+q*.77));tr['A'].rotation_euler.y=ang;tr['B'].rotation_euler.y=-ang*36/18+math.pi/18;tr['C'].rotation_euler.y=ang*36/16+math.pi/16;tr['hand'].rotation_euler.y=handang
  elif sid=='escape':
   m=A['escape'];camera(interp((1.35,-6.4,4.16),(.72,-5.9,3.9),e),(.0,-.08,2.9),47)
   ph=math.tau*t/1.4;rot=.13*math.sin(ph);m['fork'].rotation_euler.y=rot;m['pend'].rotation_euler.y=rot
   # Each half swing releases one discrete step, motion eased over .12s for an educational approximation.
   k=math.floor(t/.70);f=(t-k*.70)/.70;m['wheel'].rotation_euler.y=-(k+sm(f/.21))*math.tau/24
  elif sid=='pendulum':
   camera(interp((1.2,-4.3,2.95),(.8,-3.9,2.85),e),(.39,.1,2.02),51)
   clock_anim(A['clock'],t,True)
  elif sid=='toy':
   car=A['car'];move=sm((t-3.8)/2.4)*1.03
   car['root'].location=(-.93+move,-.14,.985);car['key'].rotation_euler.y=sm((t-1.1)/1.6)*math.tau*.80
   for w in car['wheels']:w.rotation_euler.y=-move/.115
   camera(interp((1.1,-6.55,3.02),(1.36,-5.95,2.89),e),(-.43,-.02,1.51),39)
   actor_anim(A['actor'],A['tex'],'toy',t);clock_anim(A['clock'],t,True)
  bpy.context.view_layer.update()
  # Return projected positions of physical actor silhouette corners and clock for caption QA.
  hmeta={}
  if 'actor' in A:
   o=A['actor'];co=[o.matrix_world@Vector(v) for v in [(-.47,0,.04),(.56,0,.04),(-.47,0,1.70),(.56,0,1.70)]]
   p=[project(x) for x in co];hmeta['actor']=[min(x[0] for x in p),min(x[1] for x in p),max(x[0] for x in p),max(x[1] for x in p)]
  return hmeta
 return update
def main():
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 test='--preview' in args;ids=[a for a in args if not a.startswith('--')]
 for s in T['shots']:
  sid=s['id']
  if ids and sid not in ids:continue
  out=BASE/('preview' if test else 'raw')/sid;out.mkdir(parents=True,exist_ok=True)
  frames=[0,s['native']//2,s['native']-1] if test else list(range(s['native']))
  if not test and all((out/f'{i:04d}.png').exists() and (out/f'{i:04d}.png').stat().st_size>10000 for i in frames):
   print('SKIP',sid,flush=True);continue
  upd=build(s);data={};p=out/'anchors.json'
  if p.exists():
   try:data=json.load(open(p))
   except:pass
  start=time.time()
  for i in frames:
   f=out/f'{i:04d}.png'
   if f.exists() and f.stat().st_size>10000:continue
   a=upd(i);data[str(i)]=a
   S.render.filepath=str(out/f'{i:04d}.part.png')
   bpy.ops.render.render(write_still=True)
   tmp=out/f'{i:04d}.part.png';assert tmp.exists() and tmp.stat().st_size>10000
   os.replace(tmp,f)
   p.write_text(json.dumps(data));print('FRAME',sid,i,'/',s['native'],'elapsed',round(time.time()-start,2),a,flush=True)
  print('SHOT DONE',sid,round(time.time()-start,2),flush=True)
if __name__=='__main__':main()
