import subprocess,json,sys,math,os
from pathlib import Path
T=json.load(open('timeline.json'))
S=Path('segments');S.mkdir(exist_ok=True)
def nframes(p):
 try:return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(p)]))
 except:return 0
for s in T['shots']:
 sid=s['id'];N=s['length']
 if len(sys.argv)>1 and sid not in sys.argv[1:]:continue
 out=S/(sid+'.mp4');p=Path('raw')/sid
 if out.exists() and nframes(out)==N:continue
 for i in range(s['native']):
  q=p/f'{i:04d}.png'
  assert q.exists() and q.stat().st_size>10000,(sid,i)
 tmp=out.with_suffix('.part.mp4')
 # On-twos 15fps native, interpolate only within each shot so cuts never smear.
 # Escapement is a step mechanism: preserve true held positions rather than
 # optical-flow morphing across abrupt tooth releases.
 filt=('format=yuv420p,tpad=stop_mode=clone:stop_duration=0.25,fps=30,scale=720:1280:flags=lanczos,setsar=1,format=yuv420p' if sid=='escape' else 'format=yuv420p,tpad=stop_mode=clone:stop_duration=0.25,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff,scale=720:1280:flags=lanczos,setsar=1,format=yuv420p')
 subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-threads','3','-framerate','15','-start_number','0','-i',str(p/'%04d.png'),'-filter_threads','3','-vf',filt,'-frames:v',str(N),'-an','-r','30','-c:v','libx264','-threads','6','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-video_track_timescale','30000',str(tmp)],check=True)
 assert nframes(tmp)==N,(sid,nframes(tmp),N);os.replace(tmp,out);print('ENCODE',sid,N,flush=True)
