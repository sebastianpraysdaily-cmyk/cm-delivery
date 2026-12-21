import json,os,hashlib,numpy as np,soundfile as sf
L=json.load(open('lines.json')); os.makedirs('vo',exist_ok=True)
R={'narr':('../../../assets/voice_refs/stick_ref.wav',0.4,0.5),'maya':('../../../assets/voice_refs/ref_af_bella.wav',0.6,0.45)}
m=None
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/x/kokoro-v1.0.int8.onnx','/home/claude/x/voices-v1.0.bin')
for i,(r,t) in enumerate(L):
    f=f'vo/{i:02d}_{r}.wav'
    if os.path.exists(f): continue
    if r=='disp':
        a,sr=k.create(t,voice='am_michael',speed=1.0); sf.write(f,a,sr)
    else:
        if m is None:
            import torch; torch.set_num_threads(2)
            from chatterbox.tts import ChatterboxTTS; m=ChatterboxTTS.from_pretrained(device='cpu')
        ref,ex,cfg=R[r]; w=m.generate(t,audio_prompt_path=ref,exaggeration=ex,cfg_weight=cfg).squeeze().numpy(); sf.write(f,w,m.sr)
    print('ok',f,flush=True)
