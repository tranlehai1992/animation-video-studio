from PIL import Image,ImageDraw
from pathlib import Path
from character import _sprite
P=Path('sprites');P.mkdir(exist_ok=True)
poses={'curious':(1,'curious'),'think':(8,'think'),'wind':(3,'focus'),'toy':(3,'happy'),'proud':(16,'happy')}
# Crop union of all relevant alpha silhouettes, ground origin remains aligned.
ims={}
for name,(pose,emotion) in poses.items():
 for q in [0,6,12,18,24,30,36,42,48,54,60,66]:
  im=_sprite(pose,q,emotion);ims[(name,q)]=im
boxes=[i.getbbox() for i in ims.values()]
print('bbox union',min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes))
crop=(75,30,565,535)
for (name,q),im in ims.items():
 im.crop(crop).save(P/f'{name}-{q:02}.png')
# Decorative 2D close-up hand, drawn to match the original cast, no props from upstream.
im=Image.new('RGBA',(460,230));d=ImageDraw.Draw(im)
# teal shirt cuff and forearm, hand curved around key grip.
d.rounded_rectangle((0,94,233,182),radius=35,fill='#318D87',outline='#263638',width=9)
d.rounded_rectangle((171,88,225,188),radius=16,fill='#59B0A2',outline='#263638',width=8)
d.rounded_rectangle((205,83,330,178),radius=37,fill='#F8CEA4',outline='#263638',width=8)
d.rounded_rectangle((255,43,404,111),radius=29,fill='#FFE2BE',outline='#263638',width=8)
d.rounded_rectangle((306,92,438,143),radius=23,fill='#F8CEA4',outline='#263638',width=7)
d.arc((300,104,407,168),0,120,fill='#EFAE88',width=5)
im.save(P/'hand.png')
