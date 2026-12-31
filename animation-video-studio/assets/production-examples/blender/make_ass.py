from pathlib import Path
import json,re,math
from PIL import ImageFont
T=json.load(open('timeline.json'))
HOST={'hook','discover','toy','payoff'}
FONT=str(Path(__file__).resolve().parents[2]/'webgl/assets/inter.ttf')
REGULAR=str(Path(__file__).resolve().parents[2]/'webgl/assets/inter.ttf')
PALETTE={'deep':'17383C','shade':'0B252C','ivory':'FFF5DC','white':'FFFDF8','amber':'F7C86C','ink':'17383C','border':'B0CFCC'}
def ts(x):
 x=max(0,int(x*100+1e-7));return f'{x//360000}:{(x//6000)%60:02d}:{(x//100)%60:02d}.{x%100:02d}'
head='''[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: UI,Inter,36,&H00FFFFFF,&H00000000,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
def ev(a,z,s,l):return f'Dialogue: {l},{ts(a)},{ts(z)},UI,,0,0,0,,{s}\n'
def bgr(hex):return '&H'+hex[4:6]+hex[2:4]+hex[:2]+'&'
def rounded(w,h,r):
 # Cubic quarter arcs, no bitmap assets needed. Coordinates local to card.
 r=min(w//2,h//2,r); k=round(r*.55228475)
 return f'm {r} 0 l {w-r} 0 b {w-r+k} 0 {w} {r-k} {w} {r} l {w} {h-r} b {w} {h-r+k} {w-r+k} {h} {w-r} {h} l {r} {h} b {r-k} {h} 0 {h-r+k} 0 {h-r} l 0 {r} b 0 {r-k} {r-k} 0 {r} 0'
def rect(a,z,x,y,w,h,r,color,alpha,l):
 return ev(a,z,r'{\an7\pos(%d,%d)\p1\bord0\shad0\1c%s\1a&H%02X&}'%(x,y,bgr(color),alpha)+rounded(w,h,r)+r'{\p0}',l)
def layout(txt,size,maxw,font):
 f=ImageFont.truetype(font,size);lines=[];cur=''
 for word in txt.split():
  q=(cur+' '+word).strip()
  if cur and f.getlength(q)>maxw:lines.append(cur);cur=word
  else:cur=q
 if cur:lines.append(cur)
 assert max(f.getlength(s) for s in lines)<=maxw,(txt,lines,maxw)
 return lines,max(f.getlength(s) for s in lines)
def card(a,z,txt,cx,cy,kind,host=False):
 # Distinct hierarchy: compact title, warm note, strong readable narration.
 if kind=='title':size,maxw,padx,pady,r,fg,bg,alph,layer=32,585,22,11,20,'white','deep',12,5
 elif kind=='note':size,maxw,padx,pady,r,fg,bg,alph,layer=24,(330 if host else 500),14,9,15,'ink','ivory',8,8
 elif kind=='label':size,maxw,padx,pady,r,fg,bg,alph,layer=22,155,12,7,14,'ink','amber',4,8
 else:size,maxw,padx,pady,r,fg,bg,alph,layer=(40 if host else 43),(330 if host else 600),16,10,20,'white','deep',10,1
 font=FONT
 lines,tw=layout(txt,size,maxw,font)
 # ASS's line spacing is close to 1.12 x size; reserve breathing room.
 w=math.ceil(tw)+2*padx;h=math.ceil(size*1.18*len(lines))+2*pady
 x=round(cx-w/2);y=round(cy-h/2)
 if host:assert x>=274,(txt,x,w)
 assert x>=20 and x+w<=700 and y>=0 and y+h<=1280,(txt,x,y,w,h)
 # Soft small drop-shadow plus solid rounded body, no heavy stroke.
 out=rect(a,z,x,y+3,w,h,r,PALETTE['shade'],170,layer)
 out+=rect(a,z,x,y,w,h,r,PALETTE[bg],alph,layer+1)
 # Tiny golden accent only on titles; placement in top center at bottom edge of box.
 if kind=='title':out+=rect(a,z,round(cx-23),y+h-4,46,4,2,PALETTE['amber'],0,layer+2)
 out+=ev(a,z,r'{\an5\pos(%d,%d)\fnInter\fs%d\b1\bord0\shad0\1c%s\1a&H00&}'%(cx,cy,size,bgr(PALETTE[fg]))+r'\N'.join(lines),layer+3)
 return out
out=head
for s in T['shots']:
 a,z=s['a']/30,s['z']/30;sid=s['id'];host=sid in HOST
 title=s['title'];out+=card(a,z,title,360,150,'title')
 # Use annotations only where they help understanding, away from moving physical objects.
 note={'inside':'Mô hình đơn giản hóa','gears':'Các bánh liền kề quay ngược chiều','runaway':'Mô phỏng nếu không có cơ chế giữ nhịp','escape':'Mô hình giữ và nhả theo từng nhịp','pendulum':'Con lắc điều tiết nhịp','toy':'Cùng dùng năng lượng từ lò xo'}
 if sid in note:out+=card(a,z,note[sid],360,221,'note',False)
 if sid=='spring':
  out+=card(a,min(a+2.70,z),'Cuộn chặt • Tích trữ năng lượng',360,221,'note',False)
  out+=card(min(a+2.70,z),z,'Bung dần • Giải phóng năng lượng',360,221,'note',False)
 words=s['text'].split();chunks=[];q=[]
 size=40 if host else 43;maxw=325 if host else 590;f=ImageFont.truetype(FONT,size)
 for w in words:
  if q and (len(q)>=4 or f.getlength(' '.join(q+[w]))>maxw):chunks.append(q);q=[]
  q.append(w)
  if w[-1:] in ',.!?;:' and len(q)>=2:chunks.append(q);q=[]
 if q:chunks.append(q)
 weights=[sum(max(2,len(re.sub(r'[^\w]','',w))) for w in q) for q in chunks];acc=0;D=s.get('caption_seconds',s['voice_seconds']);a0=a+s['voice_start']
 for c,w in zip(chunks,weights):
  x=a0+D*acc/sum(weights);acc+=w;y=a0+D*acc/sum(weights)
  out+=card(x,y,' '.join(c),480 if host else 360,1095,'sub',host)
open('captions.ass','w').write(out)
