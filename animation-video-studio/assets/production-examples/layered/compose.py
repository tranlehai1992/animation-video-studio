import json,math,random,os,sys,subprocess,functools
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from character import draw_character
import numpy as np
W,H=720,1280
T=json.load(open('timeline.json'));BOLD=str(Path(__file__).resolve().parents[2]/'webgl/assets/inter.ttf');REG=str(Path(__file__).resolve().parents[2]/'webgl/assets/inter.ttf')
INK='#17383C';IVORY='#FFF5DC';WHITE='#FFFDF8';AMBER='#F7C86C';TEAL='#70DED5';BLUE='#92C9F4';DIM='#6F9EA4';DARK='#0A242F';PINK='#FAA6BB'
@functools.lru_cache(64)
def font(size,reg=False):return ImageFont.truetype(REG if reg else BOLD,size)
def text(d,x,y,t,size=30,col=WHITE,anchor='mm',reg=False,stroke=0):
 d.text((round(x),round(y)),t,font=font(size,reg),fill=col,anchor=anchor,stroke_width=stroke,stroke_fill=DARK)
def wrap(t,size,maxw):
 ls=[];a=''
 for w in t.split():
  q=(a+' '+w).strip()
  if a and font(size).getlength(q)>maxw:ls.append(a);a=w
  else:a=q
 if a:ls.append(a)
 return ls
def card(d,x,y,t,size=29,bg=INK,fg=WHITE,maxw=600,padx=18,pady=10,r=17,underline=False):
 lines=wrap(t,size,maxw);tw=max(font(size).getlength(l) for l in lines)
 h=math.ceil(size*1.24*len(lines))+2*pady;w=math.ceil(tw)+2*padx
 a,b,c,e=round(x-w/2),round(y-h/2),round(x+w/2),round(y+h/2)
 assert 9<=a and c<=711,(t,a,c)
 d.rounded_rectangle((a,b+4,c,e+4),radius=r,fill=(4,19,28,170))
 d.rounded_rectangle((a,b,c,e),radius=r,fill=bg)
 if underline:d.rounded_rectangle((x-24,e-5,x+24,e-1),radius=2,fill=AMBER)
 for i,l in enumerate(lines):text(d,x,y+(i-(len(lines)-1)/2)*size*1.24,l,size,fg)
 return (a,b,c,e)
def arrow(d,u,v,col=TEAL,w=5,head=12):
 x,y=u;a,b=v;dx=a-x;dy=b-y;L=max(1,math.hypot(dx,dy));ux=dx/L;uy=dy/L
 d.line((x,y,a,b),fill=col,width=w)
 d.polygon([(a,b),(a-ux*head-uy*head*.54,b-uy*head+ux*head*.54),(a-ux*head+uy*head*.54,b-uy*head-ux*head*.54)],fill=col)
def circle(d,x,y,r,fill=None,outline=None,w=3):
 d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=w)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
# Use the approved original brand. Keep only crisp logo band.
brand=Image.open('brand.png').convert('RGBA')
@functools.lru_cache(8)
def bg(name):return Image.open('raw/'+name+'/0000.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
@functools.lru_cache(8)
def anchors(name):return json.load(open('raw/'+name+'/anchors.json'))
STAR=[(random.Random(11+i).randint(25,690),random.Random(91+i).randint(200,580),random.Random(201+i).uniform(.6,1.7)) for i in range(35)]
# Original decorative fireworks display, purely an animated light pattern; no construction detail.
r=random.Random(94)
SPARKS=[(i*math.tau/135+r.uniform(-.045,.045),r.uniform(.50,1.13),r.random(),r.uniform(.72,1.25)) for i in range(135)]
@functools.lru_cache(160)
def bloom_frame(k,palette='gold',radius=175):
 t=k/30;out=Image.new('RGBA',(420,420));d=ImageDraw.Draw(out)
 colors={'gold':[(255,223,141),(255,178,66),(255,248,204)],'rose':[(254,154,206),(224,124,196),(255,232,245)],'blue':[(136,229,249),(108,189,255),(222,249,255)]}[palette]
 # At initial frame already a radiant blossom: loop matches exactly.
 age=max(0,.22+t);expansion=min(1.15,.24+age*2.56) if age<.22 else min(1.15,.65+age*.70);fade=max(0,1-max(0,age-.62)/1.28)
 if fade<=0:return out
 for i,(angle,rate,jit,fall) in enumerate(SPARKS):
  rr=radius*expansion*rate;px=210+math.cos(angle)*rr;py=210+math.sin(angle)*rr+age*age*13*fall
  tl=18+28*fade;qx=px-math.cos(angle)*tl;qy=py-math.sin(angle)*tl-4
  rgb=colors[i%3];alpha=int(240*fade*(.65+jit*.35))
  d.line((qx,qy,px,py),fill=(*rgb,alpha//2),width=2);circle(d,px,py,2.0+jit*1.5,(*rgb,alpha));circle(d,px,py,1.15,(*colors[2],int(250*fade)))
  if i%4==0:circle(d,qx-4,qy+2,1.7,(*rgb,alpha//3))
 core=max(0,1-age/.75)
 if core>0:
  for rad in [36,22,12,5]:circle(d,210,210,rad,(*colors[2],int(235*core*(1-rad/45))))
 glow=out.filter(ImageFilter.GaussianBlur(5));g=Image.alpha_composite(glow,out);return g
def burst(im,x,y,t,palette='gold',radius=175):
 if t<-.22 or t>1.85:return
 sprite=bloom_frame(round(t*30),palette,radius);im.alpha_composite(sprite,(round(x-210),round(y-210)))
def reflection(d,t,x=430):
 if t<-.22 or t>1.75:return
 fade=max(0,1-max(0,t)/1.75)
 for j in range(25):
  y=826+j*4.2;xx=x+42*math.sin(j*2.3+t*.9);w=(20+27*math.sin(j*.93)**2)*(1+j*.025)
  d.line((xx-w,y,xx+w,y),fill=(255,203,100,int((23+j%5*8)*fade)),width=2)
def starfield(d,t):
 for i,(x,y,r) in enumerate(STAR):
  al=95+int(45*(1+math.sin(t*.6+i))/2);circle(d,x,y,r,(220,234,250,al))
def eye(d,x,y,s=1):
 d.ellipse((x-26*s,y-14*s,x+26*s,y+14*s),fill=IVORY,outline=DARK,width=max(2,round(3*s)))
 circle(d,x,y,10*s,TEAL,DARK,max(1,round(2*s)));circle(d,x,y,4*s,DARK)
def ear(d,x,y,s=1):
 d.arc((x-18*s,y-26*s,x+18*s,y+26*s),170,104,fill=AMBER,width=max(3,round(6*s)))
 d.arc((x-8*s,y-15*s,x+10*s,y+11*s),185,95,fill=AMBER,width=max(2,round(4*s)))
 d.line((x+9*s,y+13*s,x+1*s,y+22*s),fill=AMBER,width=max(3,round(5*s)))
def signal(d,u,v,q,color,active=True):
 if not active:color=DIM
 arrow(d,u,v,color,4,12)
 x=u[0]+(v[0]-u[0])*q;y=u[1]+(v[1]-u[1])*q
 if active:
  circle(d,x,y,10,(*((255,220,138) if color==AMBER else (91,233,222)),100));circle(d,x,y,5,WHITE)
def check(d,x,y,col=TEAL):
 circle(d,x,y,16,col,DARK,2);d.line((x-7,y,x-1,y+6,x+10,y-7),fill=DARK,width=4,joint='curve')
def person(d,x,y,color,lookright=True,s=1):
 # Small original pictograms only used in the comparison; grounded on the model.
 circle(d,x,y-44*s,19*s,'#F8CEA4',DARK,2)
 d.arc((x-19*s,y-65*s,x+19*s,y-38*s),185,360,fill='#573A32',width=max(2,round(7*s)))
 xx=x+(7 if lookright else -7)*s;circle(d,xx,y-45*s,2.5*s,DARK)
 d.rounded_rectangle((x-19*s,y-25*s,x+19*s,y+16*s),radius=max(3,round(8*s)),fill=color,outline=DARK,width=2)
 d.line((x-10*s,y+15*s,x-11*s,y+40*s),fill=DARK,width=max(3,round(7*s)))
 d.line((x+10*s,y+15*s,x+11*s,y+40*s),fill=DARK,width=max(3,round(7*s)))
def source(d,x,y,active=True,sc=1):
 # Symbol for the common origin of waves, not a diagram of the firework.
 for i in range(12):
  a=math.tau*i/12;u=20*sc;v=(35+5*(i%2))*sc;d.line((x+math.cos(a)*u,y+math.sin(a)*u,x+math.cos(a)*v,y+math.sin(a)*v),fill=AMBER if active else DIM,width=max(2,int(3*sc)))
 circle(d,x,y,15*sc,IVORY if active else DIM,AMBER,3)
def overlay_captions(s,t,d,host=False):
 # Timed groups approximate speech using each actual rendered line duration.
 words=s['text'].split();chunks=[];cur=[]
 mx=296 if host else 580;sz=35 if host else 39
 for w in words:
  trial=' '.join(cur+[w])
  if cur and (font(sz).getlength(trial)>mx or len(cur)>=5):
   chunks.append(' '.join(cur));cur=[w]
  else:cur.append(w)
  if cur[-1][-1:] in '.!?,;:' and len(cur)>=2:chunks.append(' '.join(cur));cur=[]
 if cur:chunks.append(' '.join(cur))
 weights=[sum(max(2,len(w.strip('.,!?;:'))) for w in c.split()) for c in chunks];tau=t-s['voice_start']
 if tau<0 or tau>=s['voice_seconds']:return
 threshold=tau/s['voice_seconds']*sum(weights);n=0
 for c,w in zip(chunks,weights):
  n+=w
  if threshold<n:
   card(d,474 if host else 360,1085,c,sz,bg=(19,48,54,248),fg=WHITE,maxw=mx,padx=15,pady=11,r=18)
   return
def frame(s,i,subtitle=True):
 sid=s['id'];t=i/30;N=s['length'];q=i/max(1,N-1);host=sid in ('hook','question','payoff','clap')
 base=bg(s['bg']);im=base.convert('RGBA')
 d=ImageDraw.Draw(im,'RGBA')
 if s['bg']=='waterfront':
  starfield(d,t if sid!='payoff' else 0)
  # Stable loop pose and framing at first and final frame.
  if sid=='hook':
   burst(im,430,410,t,'gold',174);d=ImageDraw.Draw(im,'RGBA');reflection(d,t)
   if t>=1.47 and t<2.1:
    d=ImageDraw.Draw(im,'RGBA');card(d,497,790,'BÙM!',34,IVORY,INK,240,padx=16,underline=False)
   phase=0 if i==0 else t*.55;emotion='happy' if t<1.47 else 'curious';pose=3 if t<1.47 else 1
  elif sid=='question':
   burst(im,430,410,.28,'gold',174);d=ImageDraw.Draw(im,'RGBA');reflection(d,.28)
   # Replayed event, two small icons indicate the origin, no second explosion.
   if t>1.1:
    card(d,170,693,'Ánh sáng',27,IVORY,INK,220)
    card(d,512,693,'Sóng âm',27,INK,TEAL,220)
    circle(d,360,620,20,AMBER,DARK,2)
    arrow(d,(340,632),(173,663),AMBER,4);arrow(d,(380,632),(509,663),TEAL,4)
   phase=t*.35;emotion='think';pose=1
  else:
   # Last frame exactly matches opening: same burst, stars and host before dialogue restarts.
   phase=t*.36;emotion='happy';pose=3
   if i>=N-12:
    u=(i-(N-1))/30
    burst(im,430,410,u,'gold',174);d=ImageDraw.Draw(im,'RGBA');reflection(d,u)
    if i==N-1:phase=0
   else:burst(im,430,410,1.02,'rose',154)
  d=ImageDraw.Draw(im,'RGBA')
  draw_character(im,177,1189,305,pose,phase=phase,emotion=emotion,face=1)
 elif sid=='light':
  starfield(d,t)
  bx,by=anchors('citylight')['burst'];bx=max(180,min(515,bx));by=max(270,min(540,by))
  burst(im,bx,by,.2+(t*.55)%1.15,'gold',150);d=ImageDraw.Draw(im,'RGBA')
  ex,ey=350,846
  # Light path as schematic superimposed on the actual city view.
  arrow(d,(bx,by+35),(ex,ey-60),AMBER,6,17)
  for k in range(3):
   p=(t*3.9+k/3)%1;xx=bx+(ex-bx)*p;yy=by+35+(ey-60-by-35)*p
   circle(d,xx,yy,9,IVORY,AMBER,2)
  circle(d,ex,ey,50,DARK,AMBER,3);eye(d,ex,ey,1.35)
  card(d,360,947,'≈ 300.000 km/s',43,IVORY,INK,500,22,12)
 elif sid in ('race','weather'):
  # Layered diagram on real, shaded Blender miniature tabletop.
  if sid!='weather':
   sx,sy=360,361
   source(d,sx,sy,True,1.15)
   card(d,360,291,'CÙNG THỜI ĐIỂM',22,IVORY,INK,300,padx=12,pady=7)
   u=(sx,405);a=(185,755);b=(535,755)
   # Two tracks are deliberately diagrammatic, not representational of speed ratio.
   phase=(t*.64)%1;signal(d,u,a,min(1,phase*8),AMBER);signal(d,u,b,phase,TEAL)
   # Concentric slow sound wave arcs around common origin, fast gold rays.
   for j in range(2):
    rr=53+((t*65+j*68)%153);d.arc((sx-rr,sy-rr,sx+rr,sy+rr),25,155,fill=(112,222,213,145),width=4)
   circle(d,185,755,48,DARK,AMBER,3);eye(d,185,755,1.15)
   circle(d,535,755,48,DARK,TEAL,3);ear(d,535,755,1.0)
   card(d,185,830,'Ánh sáng',27,IVORY,INK,220,padx=12,pady=8)
   card(d,535,830,'Âm thanh',27,INK,TEAL,220,padx=12,pady=8)
   if sid=='light':
    card(d,360,914,'≈ 300.000 km/s',42,IVORY,INK,450,padx=20,pady=12)
   else:card(d,360,925,'Mô hình không theo tỷ lệ',24,INK,WHITE,500,padx=14)
  else:
   # Motion of air, as a conceptual visual, no exact speed claims.
   card(d,360,316,'NHIỆT ĐỘ & GIÓ',31,IVORY,INK,440)
   for x,temp,col in [(220,'ẤM HƠN','#F2B467'),(500,'MÁT HƠN','#7AC4EE')]:
    d.rounded_rectangle((x-14,397,x+14,589),radius=14,fill=WHITE,outline=DARK,width=4)
    d.rounded_rectangle((x-7,430 if x==220 else 482,x+7,601),radius=7,fill=col)
    circle(d,x,592,24,col,WHITE,3)
    card(d,x,650,temp,25,INK,WHITE,210,padx=12,pady=7)
   for j in range(3):
    xx=100+((t*72+j*180)%450);yy=770+j*48
    arrow(d,(xx,yy),(xx+100,yy),TEAL,7,15)
   card(d,360,951,'Điều kiện không khí có ảnh hưởng',24,IVORY,INK,570)
 elif sid=='sound':
  card(d,360,307,'DAO ĐỘNG CỦA KHÔNG KHÍ',24,IVORY,INK,500)
  # Oscillating molecules depict compression and rarefaction, not particles travelling with wave.
  for row in range(5):
   for k in range(13):
    x=116+k*40;yy=428+row*68
    xx=x+13*math.sin(x*.042-t*5.0+row*.06)
    circle(d,xx+3,yy+4,10,'#0B3541');circle(d,xx,yy,10,BLUE,'#316A7C',2);circle(d,xx-3,yy-3,3,'#D5F4F8')
  arrow(d,(142,805),(580,805),TEAL,5,15)
  card(d,360,855,'SÓNG ÂM LAN TRUYỀN',25,INK,WHITE,500)
  card(d,360,948,'≈ 343 m/s ở 20°C',36,IVORY,INK,500)
 elif sid=='proof':
  card(d,360,315,'CÙNG MỘT TỐC ĐỘ ÂM THANH',24,IVORY,INK,560)
  # Same demo magnified into equal length units, each equals about 170 m and 0.5 s.
  for y,n,dist,delay,co in [(475,1,'170 m','0,5 s',TEAL),(745,4,'680 m','2,0 s',AMBER)]:
   person(d,118,y-6,co,True,.88)
   x0=185;unit=97
   for k in range(4):
    d.rounded_rectangle((x0+k*unit,y-25,x0+(k+1)*unit-8,y+25),radius=10,fill='#123E4A',outline=DIM,width=2)
    if k<n:
     progress=max(0,min(1,t*.95-k));x1=x0+k*unit+int((unit-8)*progress)
     if x1>x0+k*unit+4:d.rounded_rectangle((x0+k*unit,y-25,x1,y+25),radius=9,fill=co)
   card(d,239,y-74,dist,30,IVORY,INK,200,14,8)
   card(d,505,y+78,delay,31,INK,co,180,16,8)
  card(d,360,930,'GẤP 4 QUÃNG ĐƯỜNG • GẤP 4 THỜI GIAN',24,IVORY,INK,550,14,8)
 elif sid in ('compare','test'):
  # Diagram represents 170m and 680m with 1:4 vertical distances.
  sx,sy=293,330;near=450;far=810
  source(d,sx,sy,sid!='test' or t>=s.get('event',9999),.9)
  d.line((sx,sy+17,sx,far),fill=DIM,width=5)
  for j in range(1,5):
   y=sy+j*120
   d.line((sx-10,y,sx+10,y),fill=IVORY,width=3)
  person(d,155,near-7,TEAL,True,.94);person(d,155,far-7,AMBER,True,.94)
  for y,label in [(near,'170 m'),(far,'680 m')]:
   d.line((184,y,sx,y),fill=DIM,width=3)
   circle(d,sx,y,8,IVORY,DARK,2)
   card(d,409,y-42,label,27,IVORY,INK,183,padx=11,pady=7)
  # Status icons read across each row, separated from distance measurement.
  for y in [near,far]:
   eye(d,485,y+36,.70);ear(d,567,y+36,.73)
  event=s.get('event',9999)
  if sid=='test' and t>=event:
   dt=t-event;rad=min(480,dt*240)
   # Both see light at start; sound reaches 120 and 480 screen units at .5 and 2s.
   d.line((sx,sy+17,sx,far),fill=AMBER,width=3)
   yend=min(far,sy+rad)
   if yend>sy:arrow(d,(sx,sy),(sx,yend),TEAL,9,14)
   for y,delay in [(near,.5),(far,2)]:
    check(d,485,y+73,AMBER)
    if dt>=delay:
     check(d,567,y+73,TEAL)
     card(d,410,y+73,('0,5 s' if delay==.5 else '2,0 s'),24,INK,TEAL,145,padx=10,pady=6)
   # unobtrusive clock in clear footer; audio effects mirror these arrivals.
   card(d,360,943,f'{min(dt,2.0):.2f}'.replace('.',',')+' s',44,IVORY,INK,250,20,9)
  elif sid=='proof':
   for y,delay in [(near,.5),(far,2)]:
    check(d,485,y+73,AMBER);check(d,567,y+73,TEAL)
    card(d,410,y+73,('0,5 s' if delay==.5 else '2,0 s'),25,INK,TEAL,140,padx=10,pady=6)
   card(d,360,943,'GẤP 4 KHOẢNG CÁCH = GẤP 4 THỜI GIAN',25,IVORY,INK,550,padx=12,pady=8)
  else:
   card(d,360,942,'MÔ HÌNH MINH HỌA',24,INK,WHITE,460)
  if sid!='test' or t<event:
   card(d,485,sy+24,'Mắt',19,INK,AMBER,70,padx=9,pady=6)
   card(d,567,sy+24,'Tai',19,INK,TEAL,70,padx=9,pady=6)
 elif sid=='clap':
  # Distant person and observer: one visible clapping action, followed by travelling sound.
  nx,ny=anchors('park')['near'];fx,fy=anchors('park')['far']
  # Character simplified hands on shoulders driven by actual visual clap event.
  event=s['event'];dt=t-event
  person(d,fx,fy-27,AMBER,True,.97)
  gap=15 if dt<-.12 else 2 if dt<.12 else 15
  if dt<-0.45:gap=14+8*math.sin(t*2)
  cy=fy-39
  d.line((fx-18,cy-7,fx-gap,cy),fill='#F8CEA4',width=8)
  d.line((fx+18,cy-7,fx+gap,cy),fill='#F8CEA4',width=8)
  circle(d,fx-gap,cy,5,'#F8CEA4');circle(d,fx+gap,cy,5,'#F8CEA4')
  if -.03<=dt<.20:source(d,fx,cy,True,.62)
  if 0<=dt<=.48:signal(d,(fx,cy),(205,930),min(1,dt/.48),TEAL)
  if dt>=.48:card(d,487,870,'BỐP!',31,IVORY,INK,170)
  if dt>=-.05:card(d,360,280,'Độ trễ minh họa',25,INK,WHITE,350)
  draw_character(im,177,1189,305,1 if dt<.48 else 3,phase=t*.42,emotion='curious',face=1)
 else:raise ValueError(sid)
 if sid in ('question','clap'):
  zoom=1+.018*smooth(q);left=W*(1-1/zoom)*.5;top=H*(1-1/zoom)*.5
  im=im.transform((W,H),Image.Transform.AFFINE,(1/zoom,0,left,0,1/zoom,top),resample=Image.Resampling.BICUBIC)
 # The consistent series brand and rounded subtitle style; entirely separate text lane.
 im.alpha_composite(brand);d=ImageDraw.Draw(im,'RGBA')
 card(d,360,152,s['title'],30,INK,WHITE,600,22,10,20,True)
 if subtitle:overlay_captions(s,t,d,host)
 return im.convert('RGB')
def encode(s):
 p=Path('segments');p.mkdir(exist_ok=True);name=p/(s['id']+'.mp4')
 def frames(f):
  try:return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(f)]))
  except:return -1
 if name.exists() and frames(name)==s['length']:return
 dest=name.with_suffix('.part.mp4')
 proc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-framerate','30','-i','-','-frames:v',str(s['length']),'-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-video_track_timescale','30000',str(dest)],stdin=subprocess.PIPE)
 for i in range(s['length']):
  im=frame(s,i);proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0
 assert frames(dest)==s['length'];os.replace(dest,name);print('ENCODE',s['id'],s['length'],flush=True)
if __name__=='__main__':
 if '--preview' in sys.argv:
  out=Path('preview');out.mkdir(exist_ok=True)
  for s in T['shots']:
   for i in ([0,45,s['length']-1] if s['id']=='hook' else [round(s['event']*30),round((s['event']+.5)*30),round((s['event']+2)*30)] if s['id']=='test' else [s['length']//2,s['length']-1] if s['id']=='payoff' else [s['length']//2]):
    frame(s,i).save(out/f'{s["id"]}-{i:04d}.jpg',quality=95)
 else:
  for s in T['shots']:
   if len(sys.argv)==1 or s['id'] in sys.argv[1:]:encode(s)
