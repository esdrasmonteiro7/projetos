import json,sys
from faster_whisper import WhisperModel
A='../an/'
import soundfile as sf
au,_=sf.read('fala16.wav',dtype='float32')
m=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=3)
seg,info=m.transcribe(au,language='pt',word_timestamps=True,beam_size=5,vad_filter=False,condition_on_previous_text=True)
out=[]
for s in seg:
    print(f'[{s.start:.2f}-{s.end:.2f}] {s.text}',flush=True)
    out+= [dict(w=w.word,s=round(w.start,3),e=round(w.end,3),p=round(w.probability,2)) for w in s.words]
json.dump(out,open(f'words_{sys.argv[2]}.json','w'),ensure_ascii=False)
