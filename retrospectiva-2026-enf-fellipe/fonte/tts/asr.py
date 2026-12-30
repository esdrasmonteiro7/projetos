# asr.py model files...
import sys,numpy as np,soundfile as sf,scipy.signal as ss
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=4)
for f in sys.argv[2:]:
    x,sr=sf.read(f); x=x.mean(1) if x.ndim>1 else x; x=ss.resample_poly(x,1,sr//16000).astype(np.float32) if sr%16000==0 else ss.resample(x,int(len(x)*16000/sr)).astype(np.float32); x/=abs(x).max()+1e-9
    s,_=m.transcribe(x,language='pt',beam_size=1,condition_on_previous_text=False,word_timestamps=True); w=[q for g in s for q in g.words]; print(f,' '.join(q.word.strip()+(f'({q.probability:.1f})' if q.probability<.6 else '') for q in w),flush=True)
