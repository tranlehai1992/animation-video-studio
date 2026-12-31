"""Original portable 2D illustration starter for sitcom, emotional POV and mystery POV."""
import math,random,functools
from PIL import Image,ImageDraw
from rig import actor,background,font
W,H=720,1280
INK='#283a42';CREAM='#fff3d8';GOLD='#f5c779';PALETTE={'An':'#8ac6df','Bình':'#f7d26b','Lan':'#a4e4b6','narrator':'#dbd3b8'}
def rr(d,b,r,c,o=None,w=2):d.rounded_rectangle(tuple(round(x) for x in b),radius=r,fill=c,outline=o,width=w)
def ell(d,b,c,o=None,w=2):d.ellipse(tuple(round(x) for x in b),fill=c,outline=o,width=w)
def line(d,pts,c,w=3):d.line([tuple(round(x) for x in p) for p in pts],fill=c,width=w,joint='curve')
def text(d,x,y,s,n,c=INK,anchor='mm'):d.text((round(x),round(y)),str(s),font=font(n),fill=c,anchor=anchor)
def ease(u):u=max(0,min(1,u));return u*u*(3-2*u)
@functools.lru_cache(8)
def backdrop(bg):
 if bg=='home':
  return background().resize((W,H),Image.Resampling.LANCZOS).convert('RGBA')
 dark=bg.endswith('-dark');desk=bg.startswith('desk')
 wall='#62727f' if dark else '#d2d8c9';floor='#927a70' if dark else '#c4b49a';im=Image.new('RGBA',(W,H),wall);d=ImageDraw.Draw(im)
 d.rectangle((0,760,720,1280),fill=floor)
 for i in range(9):line(d,[(360+(i-4)*60,760),(360+(i-4)*240,1280)],'#887f75',2)
 for y in (810,880,977,1115,1270):line(d,[(0,y),(720,y)],'#887f75',2)
 rr(d,(44,166,216,778),12,'#7b8b89',INK,4);rr(d,(59,183,197,763),8,'#a0b0a4' if not dark else '#768b8b',INK,3)
 ell(d,(165,466,182,483),GOLD,INK,2)
 rr(d,(384,134,682,483),15,'#826f5c',INK,4);rr(d,(399,150,666,468),10,'#9dc9d3' if not dark else '#34475e')
 line(d,[(532,150),(532,468)],'#826f5c',8);line(d,[(399,305),(666,305)],'#826f5c',8)
 for x,y in ((430,185),(607,233),(580,188)):
  ell(d,(x-16,y-9,x+16,y+9),'#e8e6cc' if not dark else '#d1c6aa')
 rr(d,(253,223,352,379),8,'#617776',INK,3);rr(d,(266,238,339,364),4,'#eee0b5')
 if desk:
  rr(d,(46,340,676,1009),25,'#b58a63',INK,4);rr(d,(63,357,660,992),19,'#d7b08a','#e3c4a2',3)
  for y in (420,550,680,810,940):line(d,[(75,y),(643,y)],'#c09b77',2)
 else:
  rr(d,(235,760,642,822),13,'#bd9974',INK,4)
  for x in (254,607):rr(d,(x,811,x+21,947),7,'#896d55',INK,3)
  rr(d,(276,657,365,746),8,'#536975',INK,3);rr(d,(287,668,354,731),5,'#c6dfcd')
 if dark:
  overlay=Image.new('RGBA',(W,H),(30,37,58,58));im=Image.alpha_composite(im,overlay)
 return im
@functools.lru_cache(320)
def sprite(name,h,pose,emo,look,blink,mouth,phase):
 a=actor(name,emo,mouth,phase,pose,look,blink);return a.resize((round(a.width*h/655),round(a.height*h/655)),Image.Resampling.LANCZOS)
def draw_cast(im,c,k,s,u):
 name=c['name'];pose=c.get('pose','rest');h=int(c.get('h',580));x=float(c.get('x',360));y=float(c.get('y',925));t=k/30
 if 'to' in c:
  u0,u1=c.get('move',[0,1]);f=ease((u-u0)/max(.001,u1-u0));x+=(c['to'][0]-x)*f;y+=(c['to'][1]-y)*f
 e=s.get('env',[]);mouth=round(min(1,max(0,e[k] if k<len(e) and s.get('speaker')==name else 0))*3)/3
 blink=((t+{'An':.2,'Bình':.7,'Lan':1.1}[name])%2.5)<.1 and t>.12
 ph=round((t%1)*8)/8
 a=sprite(name,h,pose,c.get('emotion','neutral'),int(c.get('look',0)),blink,mouth,ph)
 if c.get('orientation')=='lying':
  # Entire rig rotates as one connected body, never a detached face.
  a=a.crop(a.getbbox()).rotate(90,Image.Resampling.BICUBIC,expand=True)
  w=int(c.get('lying_width',400));a=a.resize((w,round(w*a.height/a.width)),Image.Resampling.LANCZOS)
  im.alpha_composite(a,(round(x-a.width/2),round(y-a.height/2)))
 else:
  ell(ImageDraw.Draw(im),(x-h*.14,y-7,x+h*.14,y+8),'#716a5d')
  im.alpha_composite(a,(round(x-a.width*207/420),round(y-h)))
def prop(d,p,u):
 x,y,w=float(p.get('x',360)),float(p.get('y',720)),float(p.get('w',180))
 if u<float(p.get('visible_from',0)) or u>float(p.get('visible_until',1)):return
 if 'to' in p:
  a,b=p.get('move',[0,1]);f=ease((u-a)/max(.001,b-a));x+=(p['to'][0]-x)*f;y+=(p['to'][1]-y)*f
 kind=p['kind'];value=p.get('value','')
 if kind=='cookie':
  ell(d,(x-w/2,y-w/2,x+w/2,y+w/2),'#e7b776','#8f5f40',3)
  for dx,dy in ((-.17,-.1),(.13,.13),(.11,-.22)):ell(d,(x+(dx-.05)*w,y+(dy-.05)*w,x+(dx+.05)*w,y+(dy+.05)*w),'#70503b')
 elif kind=='cookiejar':
  rr(d,(x-w*.5,y-w*.7,x+w*.5,y+w*.43),14,'#b8dbd5',INK,3)
  if value!='empty':
   for k in range(3):prop(d,{'kind':'cookie','x':x-w*.24+k*w*.23,'y':y+w*.16,'w':w*.32},u)
  rr(d,(x-w*.55,y-w*.8,x+w*.55,y-w*.56),8,'#b98b64',INK,3)
 elif kind=='letter':
  rr(d,(x-w/2,y-w*.30,x+w/2,y+w*.30),12,'#f8edcf',INK,3)
  for k in range(2):line(d,[(x-w*.37,y-w*.10+k*w*.18),(x+w*.37,y-w*.10+k*w*.18)],'#d6c39d',2)
  n=max(14,int(w*.10));s=str(p.get('label',''))
  while font(n).getlength(s)>w*.82 and n>10:n-=1
  text(d,x,y,s,n,INK)
 elif kind=='umbrella':
  line(d,[(x,y-w*.8),(x,y+w*.6)],INK,7)
  d.polygon([(x,y-w*.78),(x-w*.21,y-w*.45),(x-w*.09,y+w*.39),(x+w*.10,y+w*.39),(x+w*.21,y-w*.45)],fill='#5b9d99',outline=INK,width=3)
  d.arc((x-w*.14,y+w*.41,x+w*.14,y+w*.69),0,180,fill=INK,width=6)
 elif kind=='box':
  rr(d,(x-w/2,y-w*.25,x+w/2,y+w*.35),13,'#bc8270' if 'đỏ' in str(p.get('label','')) else '#b88d60',INK,4)
  if value=='open':
   rr(d,(x-w*.46,y-w*.25,x+w*.46,y-w*.02),9,'#765c4f',INK,3)
  else:rr(d,(x-w*.54,y-w*.30,x+w*.54,y-w*.08),8,'#d7b088',INK,3)
  text(d,x,y+w*.16,p.get('label',''),max(14,round(w*.08)),CREAM)
 elif kind=='key':
  line(d,[(x-w*.2,y-w*.05),(x+w*.30,y+w*.20)],'#be6f65',max(3,round(w*.08)))
  if value!='hidden':
   ell(d,(x-w*.40,y-w*.28,x-w*.06,y+w*.06),GOLD,INK,4)
   ell(d,(x-w*.32,y-w*.20,x-w*.14,y-w*.02),'#ad8a62',INK,3)
   rr(d,(x-w*.08,y-w*.13,x+w*.37,y+w*.01),5,GOLD,INK,3)
   for k in (0,1):rr(d,(x+w*(.13+k*.13),y-w*.01,x+w*(.21+k*.13),y+w*.14),3,GOLD,INK,2)
 else:raise ValueError(f'Unknown prop {kind}; create original artwork rather than silently omit.')
def caption(im,s,k,preview):
 d=ImageDraw.Draw(im);t=k/30
 if preview:
  rr(d,(24,28,220,76),20,'#273943');text(d,122,52,'MẪU CÂM',19,GOLD)
 msg=s.get('text','')
 if not msg:return im
 if not preview:
  if not s.get('voice_seconds',0) or not s.get('voice_start',0)<=t<s['voice_start']+s['voice_seconds']:return im
  f=(t-s['voice_start'])/max(.001,s['voice_seconds'])
 else:f=k/max(1,s['length']-1)
 chunks=[];w=[]
 for word in msg.split():
  if w and (len(w)>=6 or font(35).getlength(' '.join(w+[word]))>555):chunks.append(' '.join(w));w=[]
  w.append(word)
 if w:chunks.append(' '.join(w))
 weights=[max(1,len(a)) for a in chunks];z=f*sum(weights);cum=0;idx=len(chunks)-1
 for j,a in enumerate(weights):
  cum+=a
  if z<cum:idx=j;break
 ss=chunks[idx];n=35
 while font(n).getlength(ss)>580:n-=1
 rr(d,(48,1080,672,1178),22,'#202e31',GOLD,2)
 who=s.get('speaker','');lab='KỂ CHUYỆN' if who=='narrator' else who.upper()
 if lab:rr(d,(62,1089,194,1120),10,PALETTE.get(who,'#d4ddd1'));text(d,128,1105,lab,17,INK)
 text(d,360,1145,ss,n,CREAM)
 return im
def frame(s,k,preview=False):
 u=k/max(1,s['length']-1);im=backdrop(s.get('bg','home')).copy()
 for c in s.get('cast',[]):draw_cast(im,c,k,s,u)
 d=ImageDraw.Draw(im)
 for p in s.get('props',[]):prop(d,p,u)
 cam=s.get('camera',{});z=1+float(cam.get('push',0))*ease(u);cx,cy=cam.get('center',[360,640])
 if z!=1:
  # Fractional inverse affine, no round-to-integer crop stair-step.
  inv=1/z;im=im.transform((W,H),Image.Transform.AFFINE,(inv,0,cx*(1-inv),0,inv,cy*(1-inv)),resample=Image.Resampling.BICUBIC)
 return caption(im,s,k,preview).convert('RGB')
