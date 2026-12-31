"""Render timed 2D storyboards in modes 05/06/07. Shot checkpoints and strict final audio."""
import argparse,hashlib,json,math,subprocess,sys,time,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'assets/narrative2d';sys.path.insert(0,str(ART))
from art import frame
def hash_bytes(*b):
 h=hashlib.sha256()
 for x in b:h.update(x)
 return h.hexdigest()
def nframes(p):
 try:return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(p)],text=True).strip())
 except:return -1
def render(args):
 s,out,w,h,preview,asset_hash=args
 fn=out/(s['id']+'.mp4');tmp=out/(s['id']+'.tmp.mp4');tag=out/(s['id']+'.sha256')
 sig=hash_bytes(json.dumps(s,ensure_ascii=False,sort_keys=True).encode(),f'{w}x{h};{preview}'.encode(),asset_hash)
 if tag.exists() and tag.read_text()==sig and fn.exists() and nframes(fn)==s['length']:return s['id'],s['length'],'cached'
 t=time.monotonic()
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-video_track_timescale','30000',str(tmp)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for k in range(s['length']):
   im=frame(s,k,preview)
   if im.size!=(w,h):im=im.resize((w,h),Image.Resampling.LANCZOS)
   p.stdin.write(im.tobytes())
  p.stdin.close();code=p.wait()
 except BaseException:
  p.kill();p.wait();raise
 if code or nframes(tmp)!=s['length']:raise RuntimeError(f'Incomplete shot {s["id"]}')
 tmp.replace(fn);tag.write_text(sig);return s['id'],s['length'],round(time.monotonic()-t,2)
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=['05','06','07'],required=True);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--storyboard',type=Path,help='Silent sample only: raw storyboard beats');g.add_argument('--timeline',type=Path,help='Voice-measured timeline');p.add_argument('--out',type=Path,required=True);p.add_argument('--audio',type=Path);p.add_argument('--silent-preview',action='store_true');p.add_argument('--limit',type=int);p.add_argument('--width',type=int,default=720);p.add_argument('--height',type=int,default=1280);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
 if (a.storyboard or a.limit) and not a.silent_preview:p.error('Raw storyboard and --limit are for silent previews only; build a measured timeline for final.')
 if not a.audio and not a.silent_preview:p.error('Final requires authorized mixed audio.')
 if a.audio and a.silent_preview:p.error('Choose audio or silent preview.')
 if a.width%2 or a.height%2 or a.width*16!=a.height*9:p.error('Choose even vertical 9:16 dimensions.')
 if not 1<=a.workers<=16:p.error('workers must be 1–16')
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=True);seg=out/'segments';seg.mkdir(exist_ok=True)
 if a.storyboard:
  beats=json.loads(a.storyboard.read_text());shots=[];pos=0
  for b in beats:
   n=math.ceil(float(b.get('preview_seconds',2))*30)
   if n<1:raise ValueError('Empty preview beat')
   shots.append(dict(b,a=pos,z=pos+n,length=n,duration=n/30));pos+=n
 else:
  t=json.loads(a.timeline.read_text());assert t['fps']==30,'Narrative renderer requires native 30 fps';shots=t['shots']
 ids=set();pos=0
 for s in shots:
  i=s['id']
  if not i or i in ids or any(not(c.isascii() and (c.isalnum() or c in '-_')) for c in i):raise ValueError('Unsafe or duplicate shot ID')
  ids.add(i)
  if s['a']!=pos or s['z']!=pos+s['length'] or s['length']<=0:raise ValueError('Gap in timeline')
  pos=s['z']
 if a.limit:
  if a.limit<1:p.error('positive preview frame limit')
  cut=[];remain=a.limit
  for s in shots:
   if remain<=0:break
   n=min(remain,s['length']);cut.append(dict(s,length=n,z=s['a']+n,duration=n/30));remain-=n
  shots=cut
 N=sum(s['length'] for s in shots)
 if not N:raise ValueError('No shots')
 if a.audio:
  d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(a.audio)],text=True))
  if abs(d-N/30)>.050:raise ValueError(f'Mixed audio must match timeline {N/30:.3f}s; got {d:.3f}s')
 asset_hash=hash_bytes((ART/'art.py').read_bytes(),(ART/'rig.py').read_bytes(),(ROOT/'assets/webgl/assets/inter.ttf').read_bytes(),Path(__file__).read_bytes()).encode()
 start=time.monotonic()
 with ProcessPoolExecutor(max_workers=a.workers) as ex:
  for r in ex.map(render,[(s,seg,a.width,a.height,a.silent_preview,asset_hash) for s in shots]):print(*r,flush=True)
 listing=out/'concat.txt';listing.write_text(''.join(f"file 'segments/{s['id']}.mp4'\nduration {s['length']/30:.9f}\n" for s in shots))
 tmp=out/'concat.mp4';target=out/'video.mp4';cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing)]
 if a.audio:cmd+=['-i',str(a.audio),'-map','0:v','-map','1:a','-af','apad','-t',str(N/30),'-c:a','aac','-ar','48000','-ac','2','-b:a','192k']
 else:cmd+=['-map','0:v','-an']
 subprocess.run(cmd+['-c:v','copy',str(tmp)],check=True)
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(tmp),'-map','0','-c','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000','-video_track_timescale','30000','-movflags','+faststart',str(target)],check=True)
 assert nframes(target)==N
 subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],check=True)
 res={'mode':a.mode,'frames':N,'fps':30,'duration':N/30,'seconds':round(time.monotonic()-start,2),'silent_preview':a.silent_preview}
 (out/'render-result.json').write_text(json.dumps(res,indent=2));print(res,flush=True)
if __name__=='__main__':main()
