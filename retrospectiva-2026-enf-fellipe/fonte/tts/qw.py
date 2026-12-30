# qw.py jobs.json : [{out,text,inst,seed,temp}]
import sys,json,time,os,warnings; warnings.filterwarnings('ignore')
import torch,numpy as np,soundfile as sf
if not hasattr(torch.jit,'script'): torch.jit.script=lambda f=None,*a,**k:f
torch.set_num_threads(int(os.environ.get('TH','4')))
from qwen_tts import Qwen3TTSModel
t=time.time(); m=Qwen3TTSModel.from_pretrained(os.environ.get('MD','/tmp/claude-0/s/022344465490/scratchpad/v3/tts/qvd'),device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa'); print('load %.0fs'%(time.time()-t),flush=True)
for j in json.load(open(sys.argv[1])):
    if os.path.exists(j['out']): continue
    torch.manual_seed(j.get('seed',1)); t=time.time()
    w,sr=m.generate_voice_design(text=j['text'],language='Portuguese',instruct=j['inst'],temperature=j.get('temp',.9)); w=w[0]; sf.write(j['out'],w,sr); print(j['out'],'%.1fs de audio em %.0fs'%(len(w)/sr,time.time()-t),flush=True)
print('FIM',flush=True)
