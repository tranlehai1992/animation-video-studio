"""Encode a numbered PNG sequence with optional authorized narration/mix. No silent final by default."""
import argparse,subprocess,json, pathlib, math,sys
p=argparse.ArgumentParser();p.add_argument('frames',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--fps',type=int,default=30);p.add_argument('--audio',type=pathlib.Path);p.add_argument('--silent-preview',action='store_true');a=p.parse_args()
if not a.audio and not a.silent_preview: p.error('Provide --audio for final; --silent-preview only for explicitly silent technical test.')
files=sorted(a.frames.glob('[0-9][0-9][0-9][0-9][0-9][0-9].png'))
if not files or any(f.stem!=f'{i:06d}' for i,f in enumerate(files)):p.error('Frame sequence missing or non-contiguous')
duration=len(files)/a.fps
def probe(path):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(a.fps),'-i',str(a.frames/'%06d.png')]
if a.audio:
    audio=probe(a.audio);d=float(audio['format']['duration'])
    if d>duration+.10: p.error(f'Audio {d:.3f}s exceeds video {duration:.3f}s; extend frames, not voice.')
    cmd+=['-i',str(a.audio),'-af','apad','-c:a','aac','-b:a','160k','-ar','48000','-ac','2']
else:cmd+=['-an']
cmd+=['-t',str(duration),'-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','20','-movflags','+faststart',str(a.output)]
subprocess.run(cmd,check=True);data=probe(a.output);print(json.dumps({'duration':data['format']['duration'],'streams':[{k:s.get(k) for k in ['codec_type','codec_name','width','height','avg_frame_rate','nb_frames']} for s in data['streams']]},indent=2))
subprocess.run(['ffmpeg','-v','error','-i',str(a.output),'-f','null','-'],check=True)
