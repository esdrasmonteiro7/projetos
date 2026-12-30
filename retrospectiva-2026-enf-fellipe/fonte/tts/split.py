import json,re,subprocess,os,numpy as np,soundfile as sf
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
T=json.load(open('tts/lines.json')); x,sr=sf.read('nv/in.wav')
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4); seg,_=m.transcribe(sf.read('nv/in16.wav')[0].astype(np.float32),language='pt',word_timestamps=True,beam_size=1,vad_filter=False)
W=[(re.sub(r'[^\wÀ-ÿ]','',w.word).lower(),w.start,w.end) for s in seg for w in s.words]; json.dump(W,open('nv/w.json','w'),ensure_ascii=False)
