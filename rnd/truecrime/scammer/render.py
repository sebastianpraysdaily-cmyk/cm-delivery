import sys as _s; _s.path.insert(0,'..'); import nightfx
import json,numpy as np,cv2,subprocess,textwrap,soundfile as sf,math,random,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30
TL=json.load(open('timeline.json')); S=TL['segs']; T=TL['T']
F='/home/claude/x/a2/font/'
anton=lambda s:ImageFont.truetype(F+'Anton.ttf',s)
mont=lambda s:ImageFont.truetype(F+'MontserratXB.ttf',s)
mono=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',s)
vo,sr=sf.read('vo_only.wav')
def amp(t,w=0.06):
    a=int(max(0,t-w)*sr); b=int((t+w)*sr); x=vo[a:b]; return float(np.sqrt((x**2).mean())) if len(x) else 0.0
def seg_at(t):
    for s in S:
        if s['start']<=t<s['end']: return s
def prog_of(s,t): return min(1,max(0,(t-s['start'])/(s['end']-s['start'])))
def word_time(s,w): i=s['text'].find(w); return s['start']+(s['end']-s['start'])*max(0,i)/len(s['text'])
rng=np.random.default_rng(5)
def grad(c1,c2):
    g=np.linspace(0,1,H)[:,None,None]; a=np.array(c1)[None,None]*(1-g)+np.array(c2)[None,None]*g; return np.repeat(a,W,1).astype(np.uint8)
call_bg=Image.fromarray(grad((14,20,38),(4,6,12)))
# night street: dark sky, building silhouettes with lit windows
night=Image.fromarray(grad((8,12,28),(2,3,8))).convert('RGBA'); nd=ImageDraw.Draw(night)
x=0
while x<W:
    bw=int(rng.integers(160,300)); bh=int(rng.integers(600,1100)); nd.rectangle([x,H-bh,x+bw,H],fill=(10,12,20))
    for wy in range(H-bh+60,H-80,110):
        for wx in range(x+30,x+bw-50,80):
            if rng.random()<0.35: nd.rectangle([wx,wy,wx+42,wy+62],fill=(255,196,110) if rng.random()<0.8 else (140,170,255))
    x+=bw+int(rng.integers(6,30))
night=night.filter(ImageFilter.GaussianBlur(3))
cork=np.full((H,W,3),(139,104,64),np.float32)
for _ in range(5000):
    x_,y_=rng.integers(0,W),rng.integers(0,H); r=int(rng.integers(2,7)); c=float(rng.uniform(-35,25)); cv2.circle(cork,(int(x_),int(y_)),r,(c+139,c*0.8+104,c*0.6+64),-1)
cork=Image.fromarray(cv2.GaussianBlur(cork,(0,0),1.2).clip(0,255).astype(np.uint8))
def pizza_img(sz=520):
    k=2; im=Image.new('RGB',(sz*k,sz*k),(40,36,34)); d=ImageDraw.Draw(im); c=sz*k//2; R=int(sz*k*0.42)
    d.ellipse([c-R,c-R,c+R,c+R],fill=(214,150,70)); r2=int(R*0.86); d.ellipse([c-r2,c-r2,c+r2,c+r2],fill=(222,70,40))
    r3=int(R*0.8); d.ellipse([c-r3,c-r3,c+r3,c+r3],fill=(250,215,120))
    for a in range(0,360,45): d.line([c,c,c+R*math.cos(math.radians(a)),c+R*math.sin(math.radians(a))],fill=(205,140,60),width=6)
    pr=np.random.default_rng(1)
    for _ in range(11):
        ang=pr.uniform(0,6.28); rr=pr.uniform(0.15,0.68)*R; px,py=c+rr*math.cos(ang),c+rr*math.sin(ang); q=R*0.11
        d.ellipse([px-q,py-q,px+q,py+q],fill=(176,40,30))
    return im.resize((sz,sz),Image.LANCZOS)
def phone_img(sz=520):
    k=2; im=Image.new('RGB',(sz*k,sz*k),(40,36,34)); d=ImageDraw.Draw(im); c=sz*k//2
    d.rounded_rectangle([c-230,c-440,c+230,c+440],radius=70,fill=(20,20,24)); d.rounded_rectangle([c-205,c-390,c+205,c+390],radius=40,fill=(30,40,70))
    d.rounded_rectangle([c-180,c-150,c+180,c+40],radius=30,fill=(235,235,240)); f=anton(70); d.text((c-150,c-130),'VOICEMAIL',font=f,fill=(30,30,30))
    f2=mono(44); d.text((c-150,c-40),'"FINAL NOTICE"',font=f2,fill=(200,30,30)); d.ellipse([c+130,c-200,c+230,c-100],fill=(230,40,40)); d.text((c+166,c-190),'1',font=anton(70),fill=(255,255,255))
    return im.resize((sz,sz),Image.LANCZOS)
def polaroid(img,label):
    p=Image.new('RGB',(img.width+50,img.height+170),(244,241,232)); p.paste(img,(25,25)); d=ImageDraw.Draw(p); f=anton(64)
    w=d.textlength(label,font=f); d.text(((p.width-w)/2,img.height+50),label,font=f,fill=(30,30,30)); return p.convert('RGBA')
exA=polaroid(phone_img(),'EXHIBIT A')
def card(txt,sz=78):
    c=Image.new('RGBA',(460,250),(250,246,228,255)); d=ImageDraw.Draw(c); d.line([(20,70),(440,70)],fill=(210,90,90),width=3)
    for y in range(110,240,40): d.line([(20,y),(440,y)],fill=(170,190,215),width=2)
    f=anton(sz); w=d.textlength(txt,font=f)
    while w>420: sz-=6; f=anton(sz); w=d.textlength(txt,font=f)
    d.text(((460-w)/2,95),txt,font=f,fill=(25,25,25)); return c
cards=[card('FINAL NOTICE'),card('IMMEDIATELY'),card('LEGAL ACTION')]
def paste_rot(base,im,cx,cy,ang,scale=1.0):
    im2=im.resize((int(im.width*scale),int(im.height*scale))) if scale!=1 else im
    r=im2.rotate(ang,expand=True,resample=Image.BICUBIC)
    sh=Image.new('RGBA',r.size,(0,0,0,0)); sh.paste((0,0,0,110),mask=r.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(sh,(int(cx-r.width/2+12),int(cy-r.height/2+16))); base.alpha_composite(r,(int(cx-r.width/2),int(cy-r.height/2)))
grain=[np.clip(rng.normal(0,9,(H,W,1)),-30,30).astype(np.int16) for _ in range(6)]
def caption(d,text,prog,y=1620,size=62):
    words=text.split(); cur=min(len(words)-1,int(len(words)*prog)); a=max(0,cur-cur%5); chunk=words[a:a+5]
    f=mont(size); line=' '.join(chunk).upper(); w=d.textlength(line,font=f)
    while w>980: size-=4; f=mont(size); w=d.textlength(line,font=f)
    x=(W-w)/2
    for k,wd in enumerate(chunk):
        d.text((x,y),wd.upper(),font=f,fill=(255,214,90) if a+k==cur else (255,255,255),stroke_width=6,stroke_fill=(0,0,0)); x+=d.textlength(wd.upper()+' ',font=f)
def stamp(im,txt,cx,cy,e,w=760,h=280,fs=200,ang=-8):
    st=Image.new('RGBA',(w,h),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([8,8,w-8,h-8],radius=24,outline=(215,25,35,235),width=16)
    f=anton(fs); tw=sd.textlength(txt,font=f); sd.text(((w-tw)/2,(h-fs*1.25)/2),txt,font=f,fill=(215,25,35,235)); paste_rot(im,st,cx,cy,ang,1.6-0.6*e)
def scene_call(t,upto):
    im=call_bg.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    if int(t*2)%2==0: d.ellipse([70,120,104,154],fill=(230,40,40))
    d.text((120,112),'REC',font=mono(44),fill=(230,60,60))
    d.text((70,190),'VICTORIA PD',font=anton(110),fill=(240,240,245))
    d.text((70,330),'CASE #3  ·  REAL CALL AUDIO',font=mono(38),fill=(140,160,200))
    ct=max(0,t-0.6); d.text((W-330,120),f'{int(ct//60):02d}:{int(ct%60):02d}:{int((ct*100)%100):02d}',font=mono(44),fill=(200,210,230))
    cy=580; n=48
    for k in range(n):
        tt=t-(n-k)*0.018; a=amp(tt)*7; h=max(6,min(160,a*160*(0.6+0.4*math.sin(k*1.7+t*9)**2)))
        x=70+k*(940/n); d.rounded_rectangle([x,cy-h,x+11,cy+h],radius=5,fill=(90,220,255) if k>n-6 else (60,140,200))
    y=820; rows=[]
    for s in S:
        if s['role'] in('disp','maya') and s['i']<=upto and s['start']<=t:
            p=prog_of(s,t); txt=s['text']; shown=txt[:max(1,int(len(txt)*min(1,p*1.15)))] if p<1 else txt
            rows.append(('SERGEANT' if s['role']=='disp' else 'SCAMMER',textwrap.wrap(shown,22)))
    total=lambda rs:sum(70+len(l)*78+30 for _,l in rs)
    while rows and total(rows)>900: rows.pop(0)
    for lab,lines in rows:
        col=(150,175,215) if lab=='SERGEANT' else (255,110,90)
        d.text((70,y),lab+':',font=mono(40),fill=col); y+=60
        for ln in lines: d.text((70,y),ln,font=mono(66),fill=(245,245,245) if lab=='SCAMMER' else (215,222,235)); y+=78
        y+=30
    if t<3.6:
        a1,a2=('A COP CALLED','THE SCAMMER BACK.'); f=anton(130); e=min(1,t/0.25)
        for k,(tx,col) in enumerate(((a1,(255,255,255)),(a2,(255,214,90)))):
            w=d.textlength(tx,font=f); x=(W-w)/2; y=1380+k*170
            d.rectangle([x-24,y-6,x+w+24,y+165],fill=(0,0,0,int(215*e))); d.text((x,y),tx,font=f,fill=col)
    cur=seg_at(t)
    if cur and cur['role']=='narr': caption(d,cur['text'],prog_of(cur,t),y=1760)
    return im
NB=nightfx.make_bg('city',seed=11)
def scene_open(t,s):
    im=Image.fromarray(nightfx.fx(NB,t)).convert('RGBA'); d=ImageDraw.Draw(im)
    txt='1 NEW VOICEMAIL'; k=int(max(0,(t-s['start'])/0.05)); f=mono(58); w=d.textlength(txt,font=f); d.text(((W-w)/2,640),txt[:k],font=f,fill=(240,240,240))
    if k>=len(txt): f2=mono(40); l2='"FINAL NOTICE FROM THE IRS"'; w2=d.textlength(l2,font=f2); d.text(((W-w2)/2,740),l2,font=f2,fill=(255,190,80))
    caption(d,s['text'],prog_of(s,t),y=1500); return im
def scene_track(t,s):
    im=Image.new('RGBA',(W,H),(6,22,14,255)); d=ImageDraw.Draw(im)
    for x in range(0,W,90): d.line([(x,0),(x,H)],fill=(14,48,30),width=2)
    for y in range(0,H,90): d.line([(0,y),(W,y)],fill=(14,48,30),width=2)
    rr=np.random.default_rng(9)
    for _ in range(60):
        x,y=rr.integers(0,W),rr.integers(200,1500); d.rectangle([x,y,x+int(rr.integers(60,200)),y+int(rr.integers(30,90))],outline=(30,90,55),width=2)
    cx,cy=560,820; p=prog_of(s,t)
    for k in range(3):
        r=((t*220+k*180)%540); d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(60,255,140,int(255*(1-r/540))),width=4)
    d.ellipse([cx-18,cy-18,cx+18,cy+18],fill=(255,60,60))
    d.text((70,140),'LOCATING CALLER...',font=mono(52),fill=(90,255,150))
    d.text((70,220),'NO ADDRESS GIVEN',font=mono(38),fill=(200,90,90))
    if p>0.55: d.text((70,1340),'SIGNAL FOUND',font=anton(120),fill=(90,255,150))
    caption(d,s['text'],p,y=1620); return im
def scene_board(t):
    im=cork.copy().convert('RGBA'); paste_rot(im,exA,540,560,-3)
    times=[word_time(S[9],'Final'),word_time(S[9],'Immediately'),word_time(S[9],'Legal')]
    pos=[(270,1200,6),(810,1150,-5),(540,1520,2)]; d=ImageDraw.Draw(im)
    for k,(tm,(x,y,a)) in enumerate(zip(times,pos)):
        if t>=tm-0.1:
            e=min(1,(t-tm+0.1)/0.25); ex,ey=540+(x-540)*min(1,e*1.5),300+(y-300)*min(1,e*1.5)
            d.line([(540,300),(ex,ey)],fill=(200,20,30),width=7); paste_rot(im,cards[k],x,y,a,1.25-0.25*e); d=ImageDraw.Draw(im)
            d.ellipse([x-16,y-140,x+16,y-108],fill=(200,25,35))
    d.ellipse([524,284,556,316],fill=(200,25,35))
    cur=seg_at(t)
    if cur and cur['role']=='narr': caption(ImageDraw.Draw(im),cur['text'],prog_of(cur,t),y=1760)
    return im
def scene_close(t,s):
    im=Image.new('RGBA',(W,H),(30,26,22,255)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([40,260,W-40,H-140],radius=30,fill=(214,178,112)); d.rounded_rectangle([60,200,460,300],radius=20,fill=(214,178,112))
    d.text((90,215),'CASE #3',font=mono(48),fill=(60,45,25))
    paste_rot(im,exA,540,700,-3,0.62); d=ImageDraw.Draw(im); f=mono(44)
    rows=['CASE: THE CALLBACK','SCAM: FAKE IRS CALL','TACTIC: FEAR + DEADLINE','TARGET: A POLICE SGT.','RESULT: SCAMMER','  EXPLAINED THE SCAM.','THE TELL: THE RUSH.']
    p=prog_of(s,t)
    for k,l in enumerate(rows):
        if p>k*0.07: d.text((100,1190+k*64),l,font=f,fill=(40,32,20))
    if p>0.55: stamp(im,'BUSTED',540,1010,min(1,(p-0.55)/0.05),w=560,h=200,fs=150)
    d=ImageDraw.Draw(im); src='Call audio: Victoria Police Department official YouTube release. Profanity removed.'
    for k,l in enumerate(textwrap.wrap(src,52)): d.text((70,1800+k*34),l,font=mono(26),fill=(180,170,150))
    caption(d,s['text'],p,y=1700,size=50); return im
def frame(t):
    if t<S[1]['start']-0.1: im=scene_call(t,0)
    elif t<S[2]['start']-0.1: im=scene_open(t,S[1])
    elif t<S[9]['start']-0.1: im=scene_call(t,8)
    elif t<S[10]['start']-0.2: im=scene_board(t)
    else: im=scene_close(t,S[10])
    a=np.array(im.convert('RGB'))
    M=cv2.getRotationMatrix2D((W/2,H*0.45),0.2*math.sin(t*0.5),1.015+0.03*math.sin(t*0.35)); a=cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    for st in TL['stingers']:
        for o in (0,0.42):
            dt=t-(st+o)
            if 0<=dt<0.35:
                k=int(16*(1-dt/0.35)); a=cv2.warpAffine(a,np.float32([[1,0,random.randint(-k,k)],[0,1,random.randint(-k,k)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
                if dt<0.08: a=cv2.addWeighted(a,0.6,np.full_like(a,255),0.4,0)
    return np.clip(a.astype(np.int16)+grain[int(t*FPS)%6],0,255).astype(np.uint8)
Y,X=np.mgrid[0:H,0:W]; vig=(1-0.55*(((X-W/2)/(W*0.75))**2+((Y-H/2)/(H*0.7))**2)).clip(0.35,1)[...,None].astype(np.float32)
if len(sys.argv)>1 and sys.argv[1]=='stills':
    ts=[float(x) for x in sys.argv[2:]]; o=Image.new('RGB',(len(ts)*218,384))
    for i,t in enumerate(ts): o.paste(Image.fromarray((frame(t)*vig).astype(np.uint8)).resize((216,384)),(i*218,0))
    o.save('/tmp/pz.jpg'); sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','23','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5','-c:a','aac','-b:a','192k','-shortest','case3_callback.mp4'],stdin=subprocess.PIPE)
for i in range(int(T*FPS)): p.stdin.write((frame(i/FPS)*vig).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('done')
