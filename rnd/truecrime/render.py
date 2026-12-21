import json,numpy as np,cv2,subprocess,textwrap,soundfile as sf,math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30
TL=json.load(open('timeline.json')); S=TL['segs']; T=TL['T']
F='/home/claude/x/a2/font/'
anton=lambda s:ImageFont.truetype(F+'Anton.ttf',s)
mont=lambda s:ImageFont.truetype(F+'MontserratXB.ttf',s)
mono=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',s)
AI='../ai_test/'
vo,sr=sf.read('vo_only.wav'); 
def amp(t,w=0.06):
    a=int(max(0,t-w)*sr); b=int((t+w)*sr); x=vo[a:b]; return float(np.sqrt((x**2).mean())) if len(x) else 0.0
def seg_at(t):
    for s in S:
        if s['start']<=t<s['end']: return s
    return None
def crop(img,box,size):
    w,h=img.size; c=img.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h))); return c.resize(size,Image.LANCZOS)
s1=Image.open(AI+'s1.jpg').convert('RGB'); s3=Image.open(AI+'s3.jpg').convert('RGB'); s4=Image.open(AI+'s4.jpg').convert('RGB')
# --- static layers
def grad(c1,c2):
    g=np.linspace(0,1,H)[:,None,None]; a=np.array(c1)[None,None]*(1-g)+np.array(c2)[None,None]*g; return np.repeat(a,W,1).astype(np.uint8)
call_bg=Image.fromarray(grad((14,20,38),(4,6,12)))
blur=s3.resize((W,H)).filter(ImageFilter.GaussianBlur(28)); call_bg=Image.blend(call_bg,blur,0.16)
night=s1.resize((W,H)).filter(ImageFilter.GaussianBlur(6)); night=Image.fromarray((np.array(night)*np.array([0.25,0.3,0.5])).astype(np.uint8))
rng=np.random.default_rng(3)
cork=np.full((H,W,3),(139,104,64),np.float32)
for _ in range(5000):
    x,y=rng.integers(0,W),rng.integers(0,H); r=int(rng.integers(2,7)); c=float(rng.uniform(-35,25)); cv2.circle(cork,(int(x),int(y)),r,(c+139,c*0.8+104,c*0.6+64),-1)
cork=cv2.GaussianBlur(cork,(0,0),1.2).clip(0,255).astype(np.uint8); cork=Image.fromarray(cork)
def polaroid(img,box,label,size=(520,560)):
    p=Image.new('RGB',(size[0]+50,size[1]+170),(244,241,232)); p.paste(crop(img,box,size),(25,25))
    d=ImageDraw.Draw(p); f=anton(64); w=d.textlength(label,font=f); d.text(((p.width-w)/2,size[1]+50),label,font=f,fill=(30,30,30)); return p.convert('RGBA')
susp=polaroid(s1,(0.5,0.22,1.0,0.66),'SUSPECT')
vict=polaroid(s4,(0.03,0.08,0.53,0.55),'THE CALLER',(420,450))
def card(txt,col=(250,246,228)):
    c=Image.new('RGBA',(420,250),col+(255,)); d=ImageDraw.Draw(c); d.line([(20,70),(400,70)],fill=(210,90,90),width=3)
    for y in range(110,240,40): d.line([(20,y),(400,y)],fill=(170,190,215),width=2)
    f=anton(88); w=d.textlength(txt,font=f); d.text(((420-w)/2,90),txt,font=f,fill=(25,25,25)); return c
cards=[card('DENY'),card('ATTACK'),card('PLAY VICTIM') ]
cards[2]=card('VICTIM')
def paste_rot(base,im,cx,cy,ang,scale=1.0):
    im2=im.resize((int(im.width*scale),int(im.height*scale))) if scale!=1 else im
    r=im2.rotate(ang,expand=True,resample=Image.BICUBIC)
    sh=Image.new('RGBA',r.size,(0,0,0,0)); sh.paste((0,0,0,110),mask=r.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(sh,(int(cx-r.width/2+12),int(cy-r.height/2+16))); base.alpha_composite(r,(int(cx-r.width/2),int(cy-r.height/2)))
grain=[np.clip(rng.normal(0,9,(H,W,1)),-30,30).astype(np.int16) for _ in range(6)]
def caption(d,text,prog,y=1620,size=62):
    words=text.split(); n=max(1,int(len(words)*prog+0.999)); 
    # show a 4-6 word window around current word
    cur=min(len(words)-1,int(len(words)*prog)); a=max(0,cur-cur%5); chunk=words[a:a+5]
    f=mont(size); line=' '.join(chunk).upper(); w=d.textlength(line,font=f)
    while w>980: size-=4; f=mont(size); w=d.textlength(line,font=f)
    x=(W-w)/2
    for k,wd in enumerate(chunk):
        col=(255,214,90) if a+k==cur else (255,255,255)
        d.text((x,y),wd.upper(),font=f,fill=col,stroke_width=6,stroke_fill=(0,0,0)); x+=d.textlength(wd.upper()+' ',font=f)
def prog_of(s,t): return min(1,max(0,(t-s['start'])/(s['end']-s['start'])))
# ---- scenes
def scene_call(t,upto):
    im=call_bg.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    # header
    if int(t*2)%2==0: d.ellipse([70,120,104,154],fill=(230,40,40))
    d.text((120,112),'REC',font=mono(44),fill=(230,60,60))
    d.text((70,190),'911 EMERGENCY CALL',font=anton(96),fill=(240,240,245))
    d.text((70,310),'CASE FILE #1214  ·  AUDIO EXHIBIT',font=mono(36),fill=(140,160,200))
    ct=max(0,t-0.6); d.text((W-330,120),f'{int(ct//60):02d}:{int(ct%60):02d}:{int((ct*100)%100):02d}',font=mono(44),fill=(200,210,230))
    # waveform
    cy=560; n=48
    for k in range(n):
        tt=t-(n-k)*0.018; a=amp(tt)*7; h=max(6,min(170,a*170*(0.6+0.4*math.sin(k*1.7+t*9)**2)))
        x=70+k*(940/n); col=(90,220,255) if k>n-6 else (60,140,200)
        d.rounded_rectangle([x,cy-h,x+11,cy+h],radius=5,fill=col)
    # transcript
    y=820; entries=[s for s in S if s['role'] in('disp','maya') and s['i']<=upto and s['start']<=t]
    rows=[]
    for s in entries:
        lab='DISPATCH' if s['role']=='disp' else 'CALLER'
        txt=s['text']; p=prog_of(s,t); shown=txt[:max(1,int(len(txt)*min(1,p*1.15)))] if p<1 else txt
        rows.append((lab,textwrap.wrap(shown,22)))
    # keep last rows that fit
    total=lambda rs:sum(70+len(l)*78+30 for _,l in rs)
    while rows and total(rows)>960: rows.pop(0)
    for lab,lines in rows:
        col=(150,175,215) if lab=='DISPATCH' else (255,190,80)
        d.text((70,y),lab+':',font=mono(40),fill=col); y+=60
        for ln in lines: d.text((70,y),ln,font=mono(66),fill=(245,245,245) if lab=='CALLER' else (215,222,235)); y+=78
        y+=30
    return im
def scene_open(t,s):
    im=night.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    # police light pulse
    ph=math.sin(t*7); ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    col=(220,30,40,int(70*max(0,ph))) ; od.rectangle([0,0,W,H],fill=col); col2=(30,60,230,int(70*max(0,-ph))); od.rectangle([0,0,W,H],fill=col2)
    im.alpha_composite(ov)
    txt='DEC 14  ·  11:52 PM'; k=int(max(0,(t-(s['start']-0.5))/0.06)); show=txt[:k]
    f=mono(76); w=d.textlength(txt,font=f); d.text(((W-w)/2,760),show,font=f,fill=(240,240,240))
    if k>=len(txt): 
        f2=mono(40); l2='WARRENTON? NO. EVERYWHERE.'; l2='LOCATION: YOUR KITCHEN'; w2=d.textlength(l2,font=f2); d.text(((W-w2)/2,880),l2,font=f2,fill=(200,200,210))
    caption(d,s['text'],prog_of(s,t))
    return im
def scene_board(t):
    im=cork.copy().convert('RGBA')
    s7,s8,s9=S[7],S[8],S[9]
    paste_rot(im,susp,540,600,-3)
    # cards appear on words
    p8=prog_of(s8,t); txt=s8['text']
    times=[s8['start']+(s8['end']-s8['start'])*txt.find(w)/len(txt) for w in ('denied','attacked','victim')]
    pos=[(250,1230,6),(820,1170,-5),(540,1560,2)]
    d=ImageDraw.Draw(im)
    for k,(tm,(x,y,a)) in enumerate(zip(times,pos)):
        if t>=tm-0.1:
            e=min(1,(t-tm+0.1)/0.25); sc=1.25-0.25*e
            # string from pin to card
            ex,ey=540+(x-540)*min(1,e*1.5),330+(y-330)*min(1,e*1.5)
            d.line([(540,330),(ex,ey)],fill=(200,20,30),width=7)
            paste_rot(im,cards[k],x,y,a,sc)
            d=ImageDraw.Draw(im)
    for k,(tm,(x,y,a)) in enumerate(zip(times,pos)):
        if t>=tm-0.1: d.ellipse([x-16,y-140,x+16,y-108],fill=(200,25,35))
    d.ellipse([524,316,556,348],fill=(200,25,35))
    # DARVO stamp
    if t>=s9['end']-0.62:
        e=min(1,(t-(s9['end']-0.62))/0.18); sc=1.6-0.6*e
        st=Image.new('RGBA',(820,300),(0,0,0,0)); sd=ImageDraw.Draw(st)
        sd.rounded_rectangle([8,8,812,292],radius=24,outline=(215,25,35,235),width=18)
        f=anton(220); w=sd.textlength('DARVO',font=f); sd.text(((820-w)/2,10),'DARVO',font=f,fill=(215,25,35,235))
        paste_rot(im,st,540,1000,-9,sc)
    cur=seg_at(t)
    if cur and cur['role']=='narr': caption(ImageDraw.Draw(im),cur['text'],prog_of(cur,t),y=1760)
    return im
folder=Image.new('RGB',(W,H),(196,160,98))
def scene_close(t,s):
    im=Image.new('RGBA',(W,H),(30,26,22,255)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([40,260,W-40,H-140],radius=30,fill=(214,178,112)); d.rounded_rectangle([60,200,420,300],radius=20,fill=(214,178,112))
    d.text((90,215),'CASE #1214',font=mono(48),fill=(60,45,25))
    paste_rot(im,vict,330,760,-4,0.9); paste_rot(im,susp,760,800,5,0.75)
    d=ImageDraw.Draw(im); f=mono(46)
    for k,l in enumerate(['OFFENSE: FORGOT BIRTHDAY','METHOD: DENY. ATTACK.','        PLAY VICTIM.','CHARGES: NONE','STATUS:']):
        d.text((110,1240+k*66),l,font=f,fill=(40,32,20))
    p=prog_of(s,t)
    if p>0.25:
        e=min(1,(p-0.25)/0.06); sc=1.5-0.5*e
        st=Image.new('RGBA',(560,220),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([6,6,554,214],radius=18,outline=(200,20,30,230),width=14)
        f2=anton(160); w=sd.textlength('OPEN',font=f2); sd.text(((560-w)/2,8),'OPEN',font=f2,fill=(200,20,30,230)); paste_rot(im,st,620,1660,-7,sc)
    caption(ImageDraw.Draw(im),s['text'],p,y=1790,size=52)
    return im
def frame(t):
    if t<S[2]['start']-0.6: im=scene_call(t,1); z0=t
    elif t<S[3]['start']-0.2: im=scene_open(t,S[2])
    elif t<S[7]['start']-0.3: im=scene_call(t,6)
    elif t<S[10]['start']-0.4: im=scene_board(t)
    else: im=scene_close(t,S[10])
    a=np.array(im.convert('RGB'))
    # camera push per scene
    z=1.0+0.03*math.sin(t*0.35)+0.015
    M=cv2.getRotationMatrix2D((W/2,H*0.45),0.2*math.sin(t*0.5),z); a=cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    # shake near stingers
    for st in TL['stingers']:
        for o in (0,0.42):
            dt=t-(st+o)
            if 0<=dt<0.35:
                k=int(18*(1-dt/0.35)); M2=np.float32([[1,0,random.randint(-k,k)],[0,1,random.randint(-k,k)]]); a=cv2.warpAffine(a,M2,(W,H),borderMode=cv2.BORDER_REFLECT)
                if dt<0.08: a=cv2.addWeighted(a,0.6,np.full_like(a,255),0.4,0)
    g=grain[int(t*FPS)%6]; a=np.clip(a.astype(np.int16)+g,0,255).astype(np.uint8)
    # vignette
    return a
vig=None
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','truecrime_test.mp4'],stdin=subprocess.PIPE)
Y,X=np.mgrid[0:H,0:W]; vig=(1-0.55*(((X-W/2)/(W*0.75))**2+((Y-H/2)/(H*0.7))**2)).clip(0.35,1)[...,None].astype(np.float32)
import sys
N=int(T*FPS) if len(sys.argv)<2 else int(float(sys.argv[1])*FPS)
for i in range(N):
    a=frame(i/FPS); a=(a*vig).astype(np.uint8); p.stdin.write(a.tobytes())
p.stdin.close(); p.wait(); print('done',N)
