import json,soundfile as sf,numpy as np,sys
from faster_whisper import WhisperModel
y,sr=sf.read('fala16.wav',dtype='float32'); E=json.load(open('../stage/a/edl.json')); z=np.concatenate([y[int(s['a']*sr):int(s['b']*sr)] for s in E['segs']]); sf.write('cut16.wav',z,sr)
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=2)
for n,a in (('orig',y),('corte',z)):
    seg,_=m.transcribe(a,language='pt',beam_size=3,condition_on_previous_text=False); s=list(seg); print(n,round(float(np.mean([q.avg_logprob for q in s])),2),' '.join(q.text.strip() for q in s))
