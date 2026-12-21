# 2.5D parallax: dolly-in + lateral orbit, foreground moves more than background
import sys,numpy as np,cv2,subprocess
name,out,mode=sys.argv[1],sys.argv[2],sys.argv[3]
im=cv2.imread(f'../ai_test/{name}.jpg'); d=np.load(f'{name}_d.npy')
d=cv2.GaussianBlur(d,(0,0),6)
H,W=im.shape[:2]; oh,ow=1920,1080
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
cx,cy=W/2,H*0.45
N=150
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{ow}x{oh}','-r','30','-i','-','-c:v','libx264','-crf','20','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for i in range(N):
    t=i/(N-1); e=t*t*(3-2*t)
    if mode=='dolly':   z=1.0+0.10*e; sx=0; zd=0.10*e
    else:               z=1.06; sx=(e-0.5)*2; zd=0.0
    # per-pixel scale: near (d=1) zooms more -> push-in feeling
    s=z+zd*(d-0.5)*1.2
    mx=cx+(xx-cx)/s - sx*40*(d-0.3)
    my=cy+(yy-cy)/s
    f=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    f=cv2.resize(f[ :, :],(ow,int(H*ow/W)))
    y0=(f.shape[0]-oh)//2; p.stdin.write(f[y0:y0+oh].tobytes())
p.stdin.close(); p.wait()
