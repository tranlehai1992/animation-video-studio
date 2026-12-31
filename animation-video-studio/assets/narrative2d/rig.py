import math,random,functools,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
W,H=720,1280;SS=2
SKIN='#f6caa3';SKIN_D='#e7ab84';INK='#27333a';PALE='#fff7df';BLUE='#27669d';YELLOW='#eeb642';GREEN='#438567';WHITE='#fffbec'
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','webgl','assets','inter.ttf')
@functools.lru_cache(80)
def font(n):return ImageFont.truetype(F,n)
def sb(b,s=SS):return tuple(int(x*s) for x in b)
def background():
 im=Image.new('RGB',(W*SS,H*SS));a=np.zeros((H*SS,W*SS,3),np.uint8)
 for j in range(H*SS):
  t=j/(H*SS)
  a[j,:,:]=tuple(round(x*(1-t)+y*t) for x,y in zip((246,228,188),(192,157,112)))
 im=Image.fromarray(a);d=ImageDraw.Draw(im)
 def rect(b,c,o=None,w=1):d.rectangle(sb(b),fill=c,outline=o,width=w*SS)
 def rr(b,r,c,o=None,w=1):d.rounded_rectangle(sb(b),r*SS,fill=c,outline=o,width=w*SS)
 def ell(b,c,o=None,w=1):d.ellipse(sb(b),fill=c,outline=o,width=w*SS)
 def poly(pts,c,o=None,w=2):
  d.polygon([sb(p) for p in pts],fill=c)
  if o:d.line([sb(p) for p in pts+[pts[0]]],fill=o,width=w*SS,joint='curve')
 def line(pts,c,w=1):d.line([sb(p) for p in pts],fill=c,width=w*SS,joint='curve')
 # interior architectural corners, window and floor
 poly([(0,0),(95,91),(95,760),(0,833)],'#d3b78a');line([(95,91),(95,760)],'#b6a37e',3)
 rect((95,710,720,785),'#937559');rect((95,710,720,725),'#cba97a');rect((95,740,720,754),'#a17e5f')
 poly([(0,800),(95,760),(720,760),(720,1280),(0,1280)],'#dbb283')
 for i in range(13):
  x=-670+i*180;line([(360+(x-360)*.22,760),(x,1280)],'#aa8059',2)
 for yy in [803,839,888,957,1049,1176,1270]:line([(0,yy),(720,yy)],'#ba946d',2)
 # woodgrain irregular fine marks
 r=random.Random(18)
 for i in range(240):
  x=r.randrange(720);y=r.randrange(780,1280);l=r.randrange(8,37);line([(x,y),(x+l,y+1)],r.choice(['#c6a17b','#d1a979','#dfbf92']),1)
 # Left door, warm timber recessed panels
 rr((26,139,205,736),9,'#7a5947','#594b3a',3)
 rr((37,151,192,726),7,'#b2845d','#6c5041',3)
 for yy in (182,462):
  rr((51,yy,177,yy+227),7,'#9f6f50','#6a4d3a',3);rr((58,yy+8,170,yy+217),4,'#bb8a63','#c49b75',2)
 ell((164,416,180,432),'#d9b45b','#5c4735',2);line([(171,427),(171,435)],'#9c7a3f',3)
 # Large window, scenery and trim
 rr((391,111,701,520),8,'#98734f','#6d5137',3)
 rect((403,123,689,508),'#a5dce6')
 poly([(403,389),(470,283),(518,350),(581,254),(689,405),(689,508),(403,508)],'#a0c594')
 poly([(403,428),(500,350),(580,428),(642,348),(689,430),(689,508),(403,508)],'#7fa76b')
 for x,y,rx in [(450,170,26),(600,190,36),(520,246,21)]:
  ell((x-rx,y-10,x+rx,y+14),'#f9f5d8');ell((x-rx/2,y-22,x+rx/2,y+14),'#f9f5d8')
 # tree canopy silhouettes and layered leaf clusters outdoors
 line([(639,500),(655,292),(679,195)],'#6e6f43',12)
 rr((655,120,690,321),13,'#5b8f60')
 for i in range(45):
  x=r.randrange(604,690);y=r.randrange(129,296);dx=r.randrange(6,18)
  ell((x-dx,y-dx*.7,min(x+dx,689),y+dx*.7),r.choice(['#638b46','#79a457','#8db96f','#adcb80']))
 rect((535,123,547,508),'#917451');rect((403,308,689,319),'#917451')
 rect((386,514,705,533),'#c39b70');rect((386,514,705,520),'#ebc495')
 # sheer drapes and folds
 poly([(374,105),(423,105),(414,197),(408,287),(424,487),(398,520),(375,487),(389,294),(376,203)],'#f4d6a2','#a88468',2)
 poly([(670,105),(713,105),(707,216),(696,308),(714,500),(696,520),(676,488),(686,305)],'#f0d39e','#a88468',2)
 for pts in [[(389,115),(390,215),(397,290),(391,490)],[(407,117),(401,290),(414,480)],[(694,115),(693,298),(702,496)]]:line(pts,'#d6af82',2)
 rr((367,90,717,104),7,'#5c684d')
 # wall shelf/painting
 rr((235,198,358,332),5,'#8c694c','#6b4c39',3);rect((245,208,348,322),'#f9e8b8');poly([(252,307),(280,260),(300,285),(320,240),(341,308)],'#80a58e');ell((271,222,291,242),'#f2bb69')
 rr((235,375,363,392),5,'#8a6249');rr((243,365,354,376),5,'#cba178')
 for i,(c,h) in enumerate([('#587d86',44),('#c8815f',31),('#a79d70',39),('#d8bc76',50)]):
  rr((246+i*18,365-h,262+i*18,365),3,c,'#6c6556',1);line([(249+i*18,365-h+6),(259+i*18,365-h+6)],'#f4dfb3',1)
 # Sofa
 for x in [236,604]:rr((x,743,x+18,789),4,'#795b46')
 rr((197,509,650,736),29,'#466e68','#3e5450',3)
 rr((216,510,631,665),30,'#649787','#44665f',3)
 for i,x in enumerate([222,425]):
  rr((x,522,x+191,647),25,'#79a99a','#537c71',3)
  line([(x+15,624),(x+176,624)],'#8eb9a7',2)
 rr((208,647,640,733),20,'#5e8f82','#375f57',3)
 rr((186,604,235,735),19,'#65968a','#44665f',3);rr((620,605,665,736),18,'#65968a','#44665f',3)
 rr((248,543,342,631),13,'#dda45d','#b47845',3)
 rr((491,538,586,630),12,'#e6ce96','#ba9c66',3)
 for xx in range(260,334,20):line([(xx,555),(xx-5,620)],'#e9bc76',2)
 # Plant at left; layered leaves, pot
 ell((30,771,165,795),'#a78e66');poly([(56,665),(145,665),(133,775),(71,775)],'#b57555','#8a583e',3);rr((48,655,151,679),9,'#df9c72','#9b6245',3)
 for j in range(11):
  ax=100+r.randint(-10,10);ay=675;ex=100+r.randint(-63,63);ey=535+r.randint(-35,65);line([(ax,ay),(ex,ey)],'#557f4d',4)
  dx=r.randint(17,40);dy=r.randint(13,24);ell((ex-dx,ey-dy,ex+dx,ey+dy),r.choice(['#678f52','#7eaa65','#95b477']),'#547349',2);line([(ex-dx*.6,ey),(ex+dx*.6,ey)],'#b1c589',1)
 # rug, soft floor light and shadow
 poly([(164,820),(562,820),(690,1132),(22,1132)],'#c78d6b','#ae775c',3)
 poly([(179,840),(550,840),(659,1110),(54,1110)],'#e2b388','#bc8868',3)
 for yy in (867,1084):line([(130 if yy==867 else 71,yy),(600 if yy==867 else 645,yy)],'#f0d0a1',4)
 for x in range(67,660,21):line([(x,1113),(x-5,1131)],'#ae785a',2)
 # fine texture, subtle not noisy
 arr=np.asarray(im).astype(np.int16);rng=np.random.default_rng(8);noise=rng.normal(0,.9,(arr.shape[0],arr.shape[1],1))
 return Image.fromarray(np.clip(arr+noise,0,255).astype('uint8')).convert('RGBA')
def actor(name,emotion='neutral',mouth=0,phase=0,pose='rest',look=0,blink=False):
 im=Image.new('RGBA',(420,690));d=ImageDraw.Draw(im)
 colors={'An':('#367d90','#235b6d','#263640'),'Bình':('#e5a644','#bd7c35','#526477'),'Lan':('#4b8e83','#346b65','#58433a')}
 shirt,dark,hair=colors[name]
 def line(pts,c,w=6):
  d.line(pts,fill=c,width=w,joint='curve')
  for x,y in [pts[0],pts[-1]]:d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=c)
 def roundr(b,r,c,o=INK,w=5):d.rounded_rectangle(b,r,fill=c,outline=o,width=w)
 def ell(b,c,o=INK,w=5):d.ellipse(b,fill=c,outline=o,width=w)
 def poly(pts,c,o=INK,w=5):
  d.polygon(pts,fill=c)
  if o:d.line(pts+[pts[0]],fill=o,width=w,joint='curve')
 # legs and shoes, slight weight shift
 shift=math.sin(phase*math.tau)*(18 if pose=='walk' else 3) if pose in ('sweep','walk') else 0
 for side,x in [(-1,170),(1,245)]:
  xx=x+side*shift;dy=round(12*max(0,side*math.cos(phase*math.tau))) if pose=='walk' else 0
  if pose=='sleep':
   # The legs relax at different angles instead of rotating a straight standing pose.
   knee=(x+side*20,530 if side>0 else 548);ankle=(x+side*4,606 if side>0 else 625)
   line([(x,452),knee,ankle],INK,59);line([(x,452),knee,ankle],'#40536d',50)
   line([(x-8,465),(knee[0]-8,knee[1]),(ankle[0]-8,ankle[1]-12)],'#536d88',5)
   ax,ay=ankle;roundr((ax-31,ay-9,ax+33,ay+30),14,'#354752',INK,4)
   roundr((ax-31,ay+21,ax+33,ay+33),6,'#e1d4ac',INK,3)
  else:
   roundr((xx-26,443,xx+26,622-dy),22,'#40536d',INK,5)
   line([(xx-7,462),(xx-7,584-dy)],'#536d88',5)
   roundr((xx-35,606-dy,xx+36,652-dy),16,'#354752',INK,5)
   roundr((xx-35,639-dy,xx+35,653-dy),7,'#e1d4ac',INK,3)
 # torso and shirt edge
 roundr((135,290,280,466),28,shirt,INK,5)
 roundr((141,438,274,462),10,dark,INK,3)
 if name=='An':
  poly([(155,300),(207,335),(259,300),(244,289),(174,289)],dark)
  line([(207,337),(207,429)],'#d4e6de',4)
  roundr((163,390,251,429),13,dark,INK,3)
 elif name=='Bình':
  poly([(155,299),(206,331),(258,299),(245,289),(171,289)],'#ffe098',INK,4)
  roundr((225,348,263,387),6,'#ffeaa5',INK,3)
 else:
  poly([(154,299),(208,353),(262,299),(243,290),(173,290)],'#f8e5c1',INK,4)
  line([(207,352),(207,440)],dark,4)
  for yy in [366,392,418]:ell((203,yy-4,211,yy+4),'#f4dba5',INK,2)
 # arm poses as joint chains, hands
 poses={
 'rest':[((140,320),(112,407),(117,455)),((276,320),(301,405),(295,455))],
 'carry':[((140,321),(114,386),(164,420)),((276,321),(301,386),(252,420))],
 'walk':[((140,321),(114,386),(164,420)),((276,321),(301,386),(252,420))],
 'sleep':[((140,321),(114,378),(151,406)),((276,321),(295,361),(235,370))],
 'give':[((140,321),(110,385),(151,420)),((276,321),(313,360),(354,359))],
 'pat':[((140,321),(112,385),(149,420)),((276,321),(328,342),(390,329))],
 'phone':[((140,321),(119,385),(151,420)),((276,321),(306,356),(286,265))],
 'point':[((140,321),(114,390),(145,425)),((276,321),(320,351),(355,317))],
 'floor':[((140,321),(104,358),(80,412)),((276,321),(306,389),(296,433))],
 'question':[((140,321),(102,361),(71,331)),((276,321),(310,361),(344,332))],
 'hip':[((140,321),(103,383),(146,414)),((276,321),(314,384),(270,413))],
 'laugh':[((140,321),(105,365),(151,298)),((276,321),(307,382),(268,422))],
 'sweep':[((140,321),(110,396),(191,405)),((276,321),(289,375),(241,373))],
 'wave':[((140,321),(109,357),(72,300)),((276,321),(303,400),(295,448))]}
 arms=poses[pose]
 for j,(a,b,c) in enumerate(arms):
  wob=round(3*math.sin(phase*math.tau+j*.8))
  b=(b[0],b[1]+wob);c=(c[0],c[1]+wob)
  # sleeve, lower arms, hand over end
  line([a,b],INK,36);line([a,b],shirt,28)
  line([b,c],INK,24);line([b,c],SKIN,17)
  ell((c[0]-15,c[1]-15,c[0]+15,c[1]+15),SKIN,INK,3)
  if pose in ('point','floor','question','wave') and (j==1 or pose in ('floor','question','wave')):
   end=(c[0]+(24 if j else -24),c[1]-8 if pose!='floor' else c[1]+20);line([c,end],INK,11);line([c,end],SKIN,6)
 # neck
 roundr((183,258,232,311),12,SKIN_D,INK,4)
 # back hair silhouette, face
 if name=='Lan':ell((97,75,322,298),hair,INK,6);roundr((89,171,329,312),51,hair,INK,5)
 ell((97,90,319,293),SKIN,INK,6)
 # Jaw shading removed: no detached lobe outside face silhouette.
 # ears
 ell((83,174,116,215),SKIN,INK,4);ell((302,174,335,215),SKIN,INK,4)
 if name=='An':
  poly([(103,155),(106,88),(135,64),(185,74),(225,56),(268,66),(311,100),(319,151),(289,133),(260,104),(217,128),(177,103),(139,137)],hair,INK,5)
 elif name=='Bình':
  ell((97,67,318,164),'#e9b438',INK,6)
  roundr((103,129,324,160),13,'#f5d364',INK,5);poly([(202,143),(326,138),(352,154),(329,170),(205,165)],'#b27936',INK,5)
  rr=(171,82,230,121);roundr(rr,9,'#fff0be',INK,4);d.text((201,101),'↗',font=font(25),fill='#8c632e',anchor='mm')
 else:
  poly([(98,169),(104,106),(151,73),(215,69),(269,87),(309,130),(319,176),(285,149),(249,117),(203,107),(161,139),(119,156)],hair,INK,5)
  line([(143,100),(165,84)],'#88766b',4)
 # blush
 ell((119,226,151,244),'#e9a17f',None);ell((266,226,298,244),'#e9a17f',None)
 # eyebrows, eyes (blink, pupil shift)
 surprise=emotion in ('surprise','confused');happy=emotion in ('happy','laugh','proud')
 for i,x in enumerate([164,251]):
  sign=-1 if i==0 else 1
  by=151- (12 if surprise else 0)
  if emotion=='worry':line([(x-24,by-sign*7),(x+23,by+sign*4)],hair,7)
  else:line([(x-22,by+3),(x+21,by-(3 if happy else 0))],hair,6)
  if blink or emotion=='laugh':
   d.arc((x-26,181,x+26,207),180,350,fill=INK,width=6)
  else:
   ell((x-32,166,x+32,220),WHITE,INK,5);px=x+look*8
   ell((px-14,177,px+14,212),'#39454a',INK,3);ell((px-6,185,px+6,207),INK,None);ell((px-8,180,px-1,188),'white',None)
  if name=='An':roundr((x-38,157,x+38,226),15,None,'#384957',5)
 if name=='An':line([(202,186),(213,186)],'#384957',4)
 d.arc((198,201,218,225),30,150,fill='#b87957',width=4)
 if name=='Lan':
  d.arc((119,214,155,244),20,95,fill='#b98769',width=2);d.arc((265,214,297,244),90,160,fill='#b98769',width=2)
 # lip opening from real voice amplitude
 if emotion=='laugh':
  ell((180,234,239,267),'#623b3a',INK,4);d.rounded_rectangle((186,236,234,248),6,fill=WHITE);ell((193,252,229,264),'#d98483',None)
 elif mouth>.08:
  hh=9+round(16*mouth);ww=22+round(7*mouth)
  ell((209-ww,250-hh,209+ww,250+hh),'#603a36',INK,4)
  if hh>14:d.rounded_rectangle((209-ww+6,250-hh+3,209+ww-6,250-hh+11),4,fill=WHITE)
  if hh>12:ell((196,252,223,250+hh-2),'#d98885',None)
 elif surprise:ell((198,239,220,259),'#603a36',INK,4)
 elif emotion=='worry':d.arc((184,244,235,274),190,350,fill=INK,width=5)
 elif happy:d.arc((179,229,241,263),10,170,fill=INK,width=5)
 else:line([(189,250),(230,250)],INK,5)
 return im
