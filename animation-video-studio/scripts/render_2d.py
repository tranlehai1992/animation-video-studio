"""Original generic 2D / layered 2.5D illustration starter. Render deterministic PNGs."""
import argparse, math, sys, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'assets'))
from character import draw_character
P=argparse.ArgumentParser();P.add_argument('--out',type=Path,required=True);P.add_argument('--bg',type=Path);P.add_argument('--frames',type=int,default=60);P.add_argument('--width',type=int,default=720);P.add_argument('--height',type=int,default=1280);a=P.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
W,H=720,1280
def font(sz):
    for f in [os.getenv('VIDEO_FONT'),'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','C:/Windows/Fonts/arialbd.ttf']:
        if f and Path(f).exists(): return ImageFont.truetype(f,sz)
    raise RuntimeError('Set VIDEO_FONT to a Unicode font file.')
for i in range(a.frames):
    p=i/(a.frames-1) if a.frames>1 else 0
    t=math.sin(math.pi*p)**2
    name=a.out/f'{i:06d}.png'
    if name.exists():
        try:
            with Image.open(name) as check:
                assert check.size==(a.width,a.height);check.verify()
            continue
        except Exception: pass
    if a.bg:
        im=Image.open(a.bg).convert('RGBA').resize((W,H))
    else:
        im=Image.new('RGBA',(W,H),'#F2E6CB');d=ImageDraw.Draw(im)
        d.rectangle((0,845,W,H),fill='#B5D6CC')
        d.rounded_rectangle((62,200,658,620),32,fill='#E0EAE3',outline='#93B4AB',width=5)
        d.line((65,810,655,810),fill='#6C8A83',width=5)
    d=ImageDraw.Draw(im)
    # Common comparison: object moves and visibly returns; actor reacts.
    x=450; y=760-260*t
    d.ellipse((x-55,807,x+55,823),fill='#667A72')
    d.ellipse((x-46,y-46,x+46,y+46),fill='#ECA84D',outline='#5A392B',width=5)
    d.ellipse((x-23,y-25,x-3,y-5),fill='#FFF3C8')
    draw_character(im,175,845,280,'pointing' if t>.3 else 'thinking',p,emotion='curious')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((45,70,675,162),24,fill='#17383C')
    d.text((360,116),'CHUYỂN ĐỘNG',font=font(36),fill='#FFF5DC',anchor='mm')
    d.rounded_rectangle((55,1000,665,1100),24,fill='#17383C')
    d.text((360,1050),'Ví dụ: quả bóng bật lên',font=font(30),fill='white',anchor='mm')
    im=im.convert('RGB').resize((a.width,a.height),Image.Resampling.LANCZOS)
    tmp=name.with_suffix('.tmp');im.save(tmp,format='PNG');tmp.replace(name)
