"""Frame-anchored Foley mixer. Local authorized assets only; never fetches audio.
Cue schema: list of {frame, file OR kind, seconds, gain_db, pan, fade_in, fade_out, role}.
Roles: ambience, continuous, foley, punctuation; events may span any number of shots.
"""
import argparse,json,math,wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
R=48000
def read(p):
 with wave.open(str(p),'rb') as f:
  if f.getframerate()!=R or f.getsampwidth()!=2 or f.getnchannels() not in (1,2):raise ValueError(f'Normalize {p} to PCM16 48k mono/stereo first')
  return np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).astype('f4')/32768
def write(p,a):
 with wave.open(str(p),'wb') as f:f.setnchannels(a.shape[1]);f.setsampwidth(2);f.setframerate(R);f.writeframes((a.clip(-1,1)*32767).astype('<i2').tobytes())
def smooth(x):u=np.clip(x,0,1);return u*u*(3-2*u)
def synth(kind,n,rng):
 t=np.arange(n)/R
 def noise(lo,hi):
  x=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=R,output='sos'),rng.normal(size=n));return x/max(.001,np.sqrt(np.mean(x*x)))
 if kind=='ambience':y=.65*noise(70,390)+.35*noise(500,1900)
 elif kind=='cloth':y=noise(250,5000)*np.sin(np.pi*t/max(.001,n/R))**1.4
 elif kind=='impact':y=(.6*np.sin(2*np.pi*120*t)+.4*noise(80,2300))*np.exp(-t*13)
 elif kind=='motor':
  speed=smooth(t/.3)*smooth((n/R-t)/.40);f=90+105*speed
  y=(.53*noise(110,1800)+.3*np.sin(2*np.pi*np.cumsum(f)/R)+.14*np.sin(2*np.pi*np.cumsum(f*2.04)/R))*speed
 elif kind=='alarm':
  # original, non-musical pulse / vibration, not a phone-brand melody.
  ph=t%0.83;e=sum(smooth((ph-a)/.012)*smooth((b-ph)/.027) for a,b in [(0,.15),(.20,.35),(.40,.60)])
  y=(.58*np.sin(2*np.pi*1000*t)+.27*np.sin(2*np.pi*1035*t)+.10*noise(600,3000))*e+.13*noise(95,450)*(.25+.75*e)
 elif kind=='rim':y=(.5*np.sin(2*np.pi*185*t)+.32*noise(600,6200))*np.exp(-t*11)
 else:raise ValueError('Unknown kind '+kind)
 return y[:,None].astype('f4')
def main():
 p=argparse.ArgumentParser();p.add_argument('timeline',type=Path);p.add_argument('voice',type=Path);p.add_argument('cues',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 tl=json.loads(a.timeline.read_text());fps=int(tl['fps']);assert R%fps==0;F=R//fps;N=int(tl['frames'])*F;voice=read(a.voice)
 if len(voice)!=N:raise ValueError('Voice length must match timeline')
 if voice.shape[1]==1:voice=np.repeat(voice,2,axis=1)
 roles=('ambience','continuous','foley','punctuation');tracks={k:np.zeros((N,2),'f4') for k in roles};rng=np.random.default_rng(91)
 for c in json.loads(a.cues.read_text()):
  role=c.get('role','foley')
  if role not in roles:raise ValueError('Unknown role '+role)
  frame=int(c['frame']);pos=frame*F
  if pos<0 or pos>=N:raise ValueError('Cue out of timeline')
  if ('file' in c)==('kind' in c):raise ValueError('Specify exactly one file or original kind')
  if 'file' in c:
   fn=(a.cues.parent/c['file']).resolve();y=read(fn)
   n=min(len(y),round(float(c.get('seconds',len(y)/R))*R))
  else:
   n=round(float(c['seconds'])*R)
   if n<1 or n>N-pos:raise ValueError('Invalid cue duration')
   y=synth(c['kind'],n,rng)
  n=min(n,N-pos)
  if n<1:raise ValueError('Empty cue')
  y=y[:n];t=np.arange(n)/R
  fade_in=max(.002,float(c.get('fade_in',.03)));fade_out=max(.002,float(c.get('fade_out',.15)))
  g=smooth(t/fade_in)*smooth((n/R-t)/fade_out)
  pan=float(c.get('pan',0))
  if abs(pan)>1:raise ValueError('pan -1..1')
  peak=float(c.get('gain_db',-18));assert -100<=peak<=0
  yn=y/max(.0001,np.max(abs(y)))*10**(peak/20)
  if yn.shape[1]==1:yn=np.repeat(yn,2,axis=1)
  yn*=np.sqrt([1-pan,1+pan])
  tracks[role][pos:pos+n]+=yn*g[:,None]
 # Phrase envelope instead of hard gain flips at each consonant.
 b=480;v=voice[:N//b*b].reshape(-1,b,2);rms=np.sqrt(np.mean(v*v,axis=(1,2)))
 duck=1-.55*np.clip((gaussian_filter1d(maximum_filter1d(rms,41),8)-.014)/.12,0,1)
 duck=np.interp(np.arange(N),np.arange(len(duck))*b+240,duck)
 for role in ('continuous','foley','punctuation'):tracks[role]*=duck[:,None]
 fx=sum(tracks.values());mix=voice+fx;mix*=min(1,.94/max(.001,np.max(abs(mix))))
 a.out.mkdir(parents=True,exist_ok=True)
 for role,x in tracks.items():write(a.out/(role+'.wav'),x)
 write(a.out/'sfx.wav',fx);write(a.out/'mix.wav',mix)
 print(f'{len(mix)/R:.3f}s, {len(json.loads(a.cues.read_text()))} purposeful events; master with loudnorm if needed')
if __name__=='__main__':main()
