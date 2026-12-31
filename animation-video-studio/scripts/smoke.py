"""One command per visual mode. Does not install dependencies or fetch assets."""
import argparse, shutil, subprocess, sys, time
from pathlib import Path
here=Path(__file__).resolve().parent; root=here.parent
p=argparse.ArgumentParser();p.add_argument('--mode',choices=('01','02','03','04','05','06','07'),required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--frames',type=int,default=30);a=p.parse_args()
if not 2<=a.frames<=120:p.error('Choose 2–120 smoke frames')
out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
if any(out.iterdir()):p.error('Choose an empty output directory to avoid stale frames')
for tool in ('ffmpeg','ffprobe',*(['blender'] if a.mode in ('02','03') else ['node'] if a.mode=='04' else [])):
    if not shutil.which(tool):p.error(f'Missing {tool}; install in authorized environment or select another computer.')
def py(script,*args):subprocess.run([sys.executable,str(here/script),*map(str,args)],check=True)
def blender(*args):subprocess.run(['blender','-b','-t','4','--python-exit-code','1','-P',str(here/'render_blender.py'),'--',*map(str,args)],check=True)
start=time.monotonic()
if a.mode=='01':
    py('render_2d.py','--out',out/'frames','--frames',a.frames,'--width',360,'--height',640)
elif a.mode=='02':
    blender('--mode','background','--out',out/'background','--width',720,'--height',1280,'--samples',12)
    py('render_2d.py','--bg',out/'background/000000.png','--out',out/'frames','--frames',a.frames,'--width',360,'--height',640)
elif a.mode=='03':
    py('make_sprite.py',out/'actor.png')
    blender('--mode','integrated','--sprite',out/'actor.png','--out',out/'frames','--frames',a.frames,'--width',360,'--height',640,'--samples',10)
elif a.mode=='04':
    if not (root/'assets/webgl/node_modules/three').exists():p.error('In assets/webgl run npm ci first (if authorized).')
    subprocess.run(['node',str(root/'assets/webgl/render.cjs'),f'--limit={a.frames}',f'--out={out/"frames"}'],check=True)
else:
    files={'05':'05-sitcom.json','06':'06-pov-emotional.json','07':'07-pov-drama.json'}
    py('render_narrative.py','--mode',a.mode,'--storyboard',root/'assets/narrative2d/storyboards'/files[a.mode],'--out',out,'--silent-preview','--limit',a.frames,'--width',360,'--height',640)
    (out/'video.mp4').replace(out/'smoke.mp4')
    print('Render seconds:',round(time.monotonic()-start,2),flush=True)
    sys.exit(0)
assert len(list((out/'frames').glob('*.png')))==a.frames
print('Render seconds:',round(time.monotonic()-start,2),flush=True)
py('mux.py',out/'frames',out/'smoke.mp4','--silent-preview')
