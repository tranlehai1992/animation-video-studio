import json,wave,math
import numpy as np
from scipy.signal import butter,sosfilt
B=json.load(open('beats.json'));TL=[];a=0;dry=[];mix=[];rng=np.random.default_rng(430)
RATE=48000
def boom(y,t0,amp=.17):
 # Original non-musical distant sound effect: noise burst and soft low thump.
 st=int(t0*RATE);n=min(len(y)-st,int(.75*RATE))
 if n<=0:return
 t=np.arange(n)/RATE;noise=rng.standard_normal(n)
 low=sosfilt(butter(2,180,fs=RATE,output='sos'),noise);low/=max(.001,np.std(low))
 high=sosfilt(butter(2,[160,1900],btype='bandpass',fs=RATE,output='sos'),noise);high/=max(.001,np.std(high))
 env=np.exp(-t*7)*np.minimum(1,t/.013);sig=amp*.43*env*(low+.25*high+.35*np.sin(2*np.pi*52*t))
 y[st:st+n]+=sig.astype(np.float32)
def clap(y,t0):
 st=int(t0*RATE);n=min(len(y)-st,int(.20*RATE));t=np.arange(n)/RATE
 noise=sosfilt(butter(2,[500,6000],btype='bandpass',fs=RATE,output='sos'),rng.standard_normal(n))
 noise/=max(.001,np.std(noise));y[st:st+n]+=(.14*noise*np.exp(-t*32)*np.minimum(1,t/.003)).astype(np.float32)
for s in B:
 with wave.open('voice/'+s['id']+'.wav','rb') as w:
  assert w.getframerate()==RATE and w.getnchannels()==1 and w.getsampwidth()==2
  x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
 lead=.07 if s['id']=='hook' else .07
 tail=3.1 if s['id']=='test' else 1.45 if s['id']=='clap' else .34
 length=math.ceil((lead+len(x)/RATE+tail)*30)
 y=np.zeros(length*1600,np.float32);y[int(lead*RATE):int(lead*RATE)+len(x)]=x
 z=y.copy()
 if s['id']=='hook':boom(z,1.47,.23)
 if s['id']=='test':
  event=math.ceil((lead+len(x)/RATE+.25)*30)/30
  boom(z,event+.50,.15);boom(z,event+2,.072)
  s['event']=event
 if s['id']=='clap':
  event=math.ceil((lead+len(x)/RATE+.25)*30)/30
  clap(z,event+.48);s['event']=event
 dry.append(y);mix.append(z);TL.append(dict(s,a=a,z=a+length,length=length,duration=length/30,voice_seconds=len(x)/RATE,voice_start=lead));a+=length
def save(name,ls):
 y=np.concatenate(ls);assert np.max(np.abs(y))>0
 with wave.open(name,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes((np.clip(y,-.98,.98)*32767).astype('<i2').tobytes())
save('voice.wav',dry);save('mix.wav',mix)
json.dump({'frames':a,'duration':a/30,'shots':TL},open('timeline.json','w'),ensure_ascii=False,indent=2)
for x in TL:print(x['id'],x['length'],round(x['duration'],2),x.get('event',''))
print('Total',a,a/30)
