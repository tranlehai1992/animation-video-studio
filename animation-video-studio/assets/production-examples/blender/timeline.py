import json,math,wave
import numpy as np
from scipy.signal import butter,sosfilt
B=json.load(open('beats.json'));TL=[];a=0;dry=[];mix=[];rng=np.random.default_rng(8492)
RATE=48000
def tick(y,t,amp=.036):
 st=int(t*RATE);n=min(len(y)-st,1800)
 if n<5:return
 x=np.arange(n)/RATE;v=rng.normal(0,1,n)
 v=sosfilt(butter(2,[500,5700],btype='bandpass',fs=RATE,output='sos'),v);v/=max(.01,v.std())
 s=amp*v*np.exp(-x*155)*np.minimum(1,x/.0009)
 y[st:st+n]+=s.astype(np.float32)
def wind(y,t,amp=.055):
 for k in range(17):tick(y,t+k*.095,amp)
for s in B:
 with wave.open('voice/'+s['id']+'.wav','rb') as w:
  assert w.getframerate()==RATE and w.getnchannels()==1
  x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
 lead=.10;tail=.32
 if s['id']=='wind':tail=.8
 if s['id']=='toy':tail=.65
 length=2*math.ceil((lead+len(x)/RATE+tail)*15) # 15 true Blender frames per second; 30 fps final.
 y=np.zeros(length*1600,np.float32);y[int(lead*RATE):int(lead*RATE)+len(x)]=x
 z=y.copy();D=length/30;sid=s['id']
 if sid=='hook':
  for j in np.arange(.35,min(D-.10,2.45),.70):tick(z,j,.045)
 if sid=='wind':
  wind(z,.6)
  for j in np.arange(2.9,D-.06,.70):tick(z,j,.050)
 if sid in ('escape','pendulum'):
  for j in np.arange(.35,D-.06,.70):tick(z,j,.035)
 if sid=='toy':
  wind(z,1.3,.035)
  for j in np.arange(4.0,min(D-.05,5.8),.17):tick(z,j,.019)
 if sid=='payoff':
  for j in np.arange(.3,min(D-1.0,2.7),.70):tick(z,j,.029)
 dry.append(y);mix.append(z);TL.append(dict(s,a=a,z=a+length,length=length,duration=D,voice_seconds=len(x)/RATE,voice_start=lead,native=length//2));a+=length
def save(name,ls):
 y=np.concatenate(ls)
 with wave.open(name,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes((np.clip(y,-.98,.98)*32767).astype('<i2').tobytes())
save('voice.wav',dry);save('mix.wav',mix)
json.dump({'frames':a,'duration':a/30,'shots':TL},open('timeline.json','w'),ensure_ascii=False,indent=2)
for s in TL:print(s['id'],s['duration'],s['native'])
print('total',a,a/30,sum(s['native'] for s in TL))
