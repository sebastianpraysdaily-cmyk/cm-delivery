import json,os,subprocess,numpy as np,soundfile as sf,math
from scipy.signal import butter,sosfilt,resample_poly
from PIL import Image,ImageDraw,ImageFont
SR=48000; W,H,FPS=1080,1920,30
F='/home/claude/x/a2/font/'
anton=lambda s:ImageFont.truetype(F+'Anton.ttf',s)
mont=lambda s:ImageFont.truetype(F+'MontserratXB.ttf',s)
inter=lambda s,w='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
mono=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',s)
def build_audio(gaps,ticks=(),tempo=1.1,bed_gain=0.035):
    L=json.load(open('lines.json')); os.makedirs('vo_fast',exist_ok=True)
    t=0.25; parts=[]; segs=[]
    for i,(r,txt) in enumerate(L):
        src=f'vo/{i:02d}_{r}.wav'; dst=f'vo_fast/{i:02d}.wav'
        if not os.path.exists(dst): subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',f'atempo={tempo}',dst])
        a,sr=sf.read(dst); a=a if a.ndim==1 else a.mean(1); a=resample_poly(a,SR,sr)
        idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-600):idx[-1]+1800]; a=a/np.abs(a).max()*0.8
        segs.append({'i':i,'text':txt,'start':round(t,3),'end':round(t+len(a)/SR,3)}); parts.append((t,a)); t+=len(a)/SR+gaps.get(i,0.3)
    T=t+0.5; N=int(T*SR); vo=np.zeros(N)
    for s,a in parts: vo[int(s*SR):int(s*SR)+len(a)]+=a
    tt=np.arange(N)/SR
    # soft warm pad: two detuned chords, slow swell
    bed=np.zeros(N)
    for f in (110,138.6,164.8,220): bed+=np.sin(2*np.pi*f*tt+np.sin(2*np.pi*0.13*tt))*0.25+np.sin(2*np.pi*f*1.003*tt)*0.2
    bed=sosfilt(butter(2,900,'low',fs=SR,output='sos'),bed)*bed_gain*(0.8+0.2*np.sin(2*np.pi*0.05*tt))
    for at in ticks:
        k=int(at*SR); n=int(0.12*SR); x=np.arange(n)/SR
        if 0<=k<N-n: bed[k:k+n]+=0.18*np.sin(2*np.pi*880*x)*np.exp(-x*40)+0.1*np.sin(2*np.pi*1320*x)*np.exp(-x*50)
    mix=vo+bed; mix=mix/np.abs(mix).max()*0.9
    sf.write('mix.wav',mix,SR)
    json.dump({'T':T,'segs':segs},open('timeline.json','w'),indent=1); return T,segs
def prog(s,t): return min(1,max(0,(t-s['start'])/(s['end']-s['start'])))
def caption(d,text,p,y=1640,size=56,col=(255,255,255),hi=(255,214,90),stroke=(0,0,0)):
    words=text.split(); cur=min(len(words)-1,int(len(words)*p)); a=max(0,cur-cur%5); chunk=words[a:a+5]
    f=mont(size); line=' '.join(chunk).upper()
    while d.textlength(line,font=f)>980: size-=4; f=mont(size)
    x=(W-d.textlength(line,font=f))/2
    for k,wd in enumerate(chunk):
        d.text((x,y),wd.upper(),font=f,fill=hi if a+k==cur else col,stroke_width=6,stroke_fill=stroke); x+=d.textlength(wd.upper()+' ',font=f)
def encode(frame_fn,T,out):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','22','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5','-c:a','aac','-b:a','192k','-shortest',out],stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): p.stdin.write(np.array(frame_fn(i/FPS).convert('RGB')).tobytes())
    p.stdin.close(); p.wait()
def stills(frame_fn,ts,path):
    o=Image.new('RGB',(len(ts)*218,384))
    for i,t in enumerate(ts): o.paste(frame_fn(t).convert('RGB').resize((216,384)),(i*218,0))
    o.save(path)
