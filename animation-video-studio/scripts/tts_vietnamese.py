"""Optional local VietNeu TTS adapter. Run only when voice and usage rights are approved."""
import argparse,json,os,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('beats',type=Path);p.add_argument('output',type=Path);p.add_argument('--voice',help='Authorized built-in preset');p.add_argument('--voice-map',type=Path,help='Private JSON mapping from speaker name to authorized preset');a=p.parse_args()
if not a.voice and not a.voice_map:p.error('Provide --voice or --voice-map')
voice_map=json.loads(a.voice_map.read_text()) if a.voice_map else {}
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY','1');os.environ.setdefault('DO_NOT_TRACK','1');os.environ.setdefault('HF_HUB_DISABLE_XET','1')
import onnxruntime as ort
ort.disable_telemetry_events()
import numpy as np,soundfile as sf
from vieneu import Vieneu
a.output.mkdir(parents=True,exist_ok=True)
engine=Vieneu(backend='onnx',device='cpu',precision='int8',threads=4)
for b in json.loads(a.beats.read_text()):
    if not str(b.get('text','')).strip():continue
    voice=voice_map.get(b.get('speaker'),a.voice)
    if not voice:raise ValueError('No approved preset for speaker '+str(b.get('speaker')))
    ident=b['id'];assert ident and all(c.isascii() and (c.isalnum() or c in '-_') for c in ident)
    dst=a.output/f'{ident}.wav'
    stamp=dst.with_suffix('.sha256');sig=hashlib.sha256(json.dumps([voice,b.get('speech_text',b['text'])],ensure_ascii=False).encode()).hexdigest()
    if dst.exists() and stamp.exists() and stamp.read_text()==sig:
        info=sf.info(dst)
        if info.frames>16000 and info.samplerate==48000:continue
    raw=np.asarray(engine.infer(b.get('speech_text',b['text']),voice=voice),np.float32).reshape(-1)
    k=np.flatnonzero(np.abs(raw)>.006)
    if len(k)<100 or not np.isfinite(raw).all():raise RuntimeError(f'Invalid audio: {ident}')
    raw=raw[max(0,k[0]-1200):min(len(raw),k[-1]+5400)]
    tmp=dst.with_suffix('.tmp.wav');sf.write(tmp,raw,48000,subtype='PCM_16');tmp.replace(dst);stamp.write_text(sig)
    print(ident,len(raw)/48000)
