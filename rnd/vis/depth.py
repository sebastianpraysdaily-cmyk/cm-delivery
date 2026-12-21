import sys,numpy as np,cv2,torch
from transformers import pipeline
from PIL import Image
pipe=pipeline('depth-estimation',model='depth-anything/Depth-Anything-V2-Small-hf',device='cpu')
for name in sys.argv[1:]:
    im=Image.open(f'../ai_test/{name}.jpg').convert('RGB')
    d=np.array(pipe(im)['depth'].resize(im.size),dtype=np.float32)
    d=(d-d.min())/(d.max()-d.min()+1e-6)
    np.save(f'{name}_d.npy',d); cv2.imwrite(f'{name}_d.png',(d*255).astype(np.uint8)); print(name,d.shape)
