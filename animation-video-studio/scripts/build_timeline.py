"""Measured WAV master clock. Supports dialogue and explicit silent action holds."""
import argparse,array,json,wave,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('beats',type=Path);p.add_argument('voice_dir',type=Path);p.add_argument('out',type=Path);p.add_argument('--fps',type=int,default=30);a=p.parse_args()
R=48000
if not a.fps>0 or R%a.fps:p.error('FPS must divide 48000 exactly')
a.out.mkdir(parents=True,exist_ok=True);pos=0;shots=[];tracks=[];ids=set();F=R//a.fps
for b in json.loads(a.beats.read_text()):
    ident=b['id']
    if not ident or any(not(c.isascii() and (c.isalnum() or c in '-_')) for c in ident) or ident in ids:raise ValueError('Unsafe or duplicate scene ID')
    ids.add(ident)
    if not str(b.get('text','')).strip():
        hold=float(b.get('hold',0))
        if hold<=0:raise ValueError('Silent action requires a positive hold: '+ident)
        frames=math.ceil(hold*a.fps);audio=b'';n=0;lead=0;tail=0
    else:
        with wave.open(str(a.voice_dir/(ident+'.wav'))) as f:
            assert (f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getcomptype())==(1,2,R,'NONE'), 'Normalize WAV to mono PCM16 48k'
            n=f.getnframes();audio=f.readframes(n)
        if n<100:raise ValueError('Empty voice')
        lead=round(float(b.get('lead',.09))*R);tail=round(float(b.get('tail',.28))*R)
        if min(lead,tail)<0:raise ValueError('Negative lead/tail')
        frames=math.ceil((lead+n+tail)/F)
    total=frames*F
    pcm=b'\0'*(lead*2)+audio+b'\0'*((total-lead-n)*2);tracks.append(pcm)
    samples=array.array('h');samples.frombytes(pcm)
    import sys
    if sys.byteorder!='little':samples.byteswap()
    env=[]
    for i in range(frames):
        rms=math.sqrt(sum(x*x for x in samples[i*F:(i+1)*F])/F)/32768
        env.append(round(min(1,rms/.19),3))
    shots.append(dict(b,a=pos,z=pos+frames,length=frames,duration=frames/a.fps,voice_seconds=n/R,voice_start=lead/R,env=env));pos+=frames
with wave.open(str(a.out/'voice.wav'),'wb') as f:
    f.setnchannels(1);f.setsampwidth(2);f.setframerate(R);f.writeframes(b''.join(tracks))
(a.out/'timeline.json').write_text(json.dumps({'fps':a.fps,'frames':pos,'duration':pos/a.fps,'shots':shots},ensure_ascii=False,indent=2))
print(pos,'frames;',pos/a.fps,'seconds')
