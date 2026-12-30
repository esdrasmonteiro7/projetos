# gen.py jobs.json : [{out,text,seed,cfg,steps,ref,ptext}]
import sys,json,time,os,warnings; warnings.filterwarnings('ignore')
import torch,numpy as np,soundfile as sf
if not hasattr(torch.jit,'script'): torch.jit.script=lambda f,*a,**k:f
torch.set_num_threads(int(os.environ.get('TH','4')))
from voxcpm import VoxCPM
t=time.time(); m=VoxCPM.from_pretrained('/tmp/claude-0/s/022344465490/scratchpad/v3/tts/VoxCPM2',load_denoiser=False,optimize=False,device='cpu'); print('load %.0fs'%(time.time()-t),flush=True)
for j in json.load(open(sys.argv[1])):
    if os.path.exists(j['out']): continue
    torch.manual_seed(j.get('seed',1)); np.random.seed(j.get('seed',1)); t=time.time(); kw={}
    if j.get('ref'): kw['reference_wav_path']=j['ref']
    if j.get('ptext'): kw['prompt_wav_path']=j.get('pwav',j['ref']); kw['prompt_text']=j['ptext']
    w=m.generate(text=j['text'],cfg_value=j.get('cfg',2.0),inference_timesteps=j.get('steps',10),**kw); sr=m.tts_model.sample_rate; sf.write(j['out'],w,sr); print(j['out'],'%.1fs de audio em %.0fs'%(len(w)/sr,time.time()-t),flush=True)
print('FIM',flush=True)
