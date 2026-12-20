"""Render every line of a story spec with Chatterbox (MIT license), one cloned reference per role.
usage: python3 engine/voice_lines.py draft.json final.json  (draft roles: narr/alex/maya -> refs in spec["refs"])"""
import sys, json, os, hashlib, numpy as np, soundfile as sf, torch
torch.set_num_threads(2)
from chatterbox.tts import ChatterboxTTS
d = json.load(open(sys.argv[1])); out = d['voice_dir']; os.makedirs(out, exist_ok=True)
m = ChatterboxTTS.from_pretrained(device='cpu')
for i, sg in enumerate(d['segs']):
    new = []
    for j, (role, txt) in enumerate(sg['lines']):
        r = d['refs'][role]; h = hashlib.md5(f"{role}|{r['ref']}|{r.get('ex')}|{r.get('cfg')}|{txt}".encode()).hexdigest()[:10]; f = f'{out}/{role}_{h}.wav'
        if not os.path.exists(f):
            w = m.generate(txt, audio_prompt_path=r['ref'], exaggeration=r.get('ex', 0.5), cfg_weight=r.get('cfg', 0.45)).squeeze().numpy()
            sf.write(f, w, m.sr); print('ok', f, flush=True)
        new.append(['file:' + f, txt])
    sg['lines'] = new
json.dump(d, open(sys.argv[2], 'w'), indent=1)
