# Precompute depth maps for a2/img/*.jpg (Depth Anything V2 small) -> a2/depth/<name>.png (8-bit, image size)
import os,sys,numpy as np,cv2
from transformers import pipeline
from PIL import Image
A2=os.environ.get('A2','/home/claude/x/a2'); out=os.path.join(A2,'depth')
pipe=pipeline('depth-estimation',model='depth-anything/Depth-Anything-V2-Small-hf',device='cpu')
names=sorted(f[:-4] for f in os.listdir(os.path.join(A2,'img')) if f.endswith('.jpg'))
done=0
for n in names:
    p=os.path.join(out,n+'.png')
    if os.path.exists(p): continue
    im=Image.open(os.path.join(A2,'img',n+'.jpg')).convert('RGB')
    small=im.copy(); small.thumbnail((640,640))
    d=np.array(pipe(small)['depth'],dtype=np.float32); d=(d-d.min())/(d.max()-d.min()+1e-6)
    d=cv2.resize(d,im.size,interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(p,(d*255).astype(np.uint8)); done+=1; print(n,flush=True)
print('new',done,'total',len(os.listdir(out)))
