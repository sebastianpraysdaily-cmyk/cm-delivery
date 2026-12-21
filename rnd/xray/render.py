import json,numpy as np,cv2,subprocess,textwrap,soundfile as sf,math,random,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30
TL=json.load(open('timeline.json')); S=TL['segs']; T=TL['T']
F='/home/claude/x/a2/font/'
anton=lambda s:ImageFont.truetype(F+'Anton.ttf',s)
mont=lambda s:ImageFont.truetype(F+'MontserratXB.ttf',s)
mono=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',s)
vo,sr=sf.read('vo_only.wav')
CY=(70,230,255); RED=(255,70,80); DIM=(90,120,140)
TAGS={'AUTHORITY':'Uses a name you trust','CONTROL':'Gets you to open your computer','CONFUSION':'Jargon so you stop asking'}
ORDER=['AUTHORITY','CONTROL','CONFUSION']
def amp(t,w=0.06):
    a=int(max(0,t-w)*sr); b=int((t+w)*sr); x=vo[a:b]; return float(np.sqrt((x**2).mean())) if len(x) else 0.0
def seg_at(t):
    for s in S:
        if s['start']<=t<s['end']: return s
def last_seg(t):
    c=[s for s in S if s['start']<=t]; return c[-1] if c else S[0]
def prog(s,t): return min(1,max(0,(t-s['start'])/(s['end']-s['start'])))
def wtime(s,w): i=s['text'].find(w); return s['start']+(s['end']-s['start'])*max(0,i)/len(s['text'])
tagtime={s['tag']:s['start'] for s in S if s.get('tag')}
# background
bg=np.zeros((H,W,3),np.uint8); g=np.linspace(0,1,H)[:,None]
bg[:]=(np.array([6,16,24])*(1-g)[...,None]+np.array([2,6,10])*g[...,None]).astype(np.uint8)
for x in range(0,W,60): cv2.line(bg,(x,0),(x,H),(10,28,38),1)
for y in range(0,H,60): cv2.line(bg,(0,y),(W,y),(10,28,38),1)
BG=Image.fromarray(bg)
rng=np.random.default_rng(4); grain=[np.clip(rng.normal(0,6,(H,W,1)),-20,20).astype(np.int16) for _ in range(6)]
def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        t2=(cur+' '+w).strip()
        if d.textlength(t2,font=f)<=maxw: cur=t2
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def caption(d,text,p,y=1700,size=58):
    words=text.split(); cur=min(len(words)-1,int(len(words)*p)); a=max(0,cur-cur%5); chunk=words[a:a+5]
    f=mont(size); line=' '.join(chunk).upper()
    while d.textlength(line,font=f)>980: size-=4; f=mont(size)
    x=(W-d.textlength(line,font=f))/2
    for k,wd in enumerate(chunk):
        d.text((x,y),wd.upper(),font=f,fill=(255,214,90) if a+k==cur else (255,255,255),stroke_width=6,stroke_fill=(0,0,0)); x+=d.textlength(wd.upper()+' ',font=f)
def stamp(im,txt,cx,cy,e,w=700,h=240,fs=180,ang=-8,col=(255,60,70)):
    st=Image.new('RGBA',(w,h),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([8,8,w-8,h-8],radius=22,outline=col+(240,),width=14)
    f=anton(fs); tw=sd.textlength(txt,font=f); sd.text(((w-tw)/2,(h-fs*1.25)/2),txt,font=f,fill=col+(240,))
    st=st.resize((int(w*(1.6-0.6*e)),int(h*(1.6-0.6*e)))).rotate(ang,expand=True,resample=Image.BICUBIC); im.alpha_composite(st,(int(cx-st.width/2),int(cy-st.height/2)))
def frame(t):
    im=BG.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    # sweep line
    sy=int((t%3.2)/3.2*H); ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for k in range(40): od.line([(0,sy-k*3),(W,sy-k*3)],fill=CY+(int(60*(1-k/40)),),width=3)
    im.alpha_composite(ov); d=ImageDraw.Draw(im)
    # header
    d.text((60,70),'MANIPULATION X-RAY',font=anton(92),fill=CY)
    d.text((62,200),'SCANNING: REAL SCAM CALL  ·  EATON CO. SHERIFF',font=mono(30),fill=DIM)
    if int(t*2)%2==0: d.ellipse([W-110,92,W-76,126],fill=RED)
    # tactic slots
    for k,tg in enumerate(ORDER):
        x0=60+k*330; hit=tg in tagtime and t>=tagtime[tg]
        d.rounded_rectangle([x0,270,x0+300,350],radius=14,outline=RED if hit else (40,70,90),width=4,fill=(60,10,16) if hit else (8,20,28))
        f=anton(44); w=d.textlength(tg,font=f); d.text((x0+(300-w)/2,282),tg,font=f,fill=RED if hit else (60,95,115))
    # threat meter
    n=sum(1 for tg in ORDER if tg in tagtime and t>=tagtime[tg]); d.text((60,380),'THREAT',font=mono(30),fill=DIM)
    d.rounded_rectangle([200,388,1020,412],radius=10,fill=(14,30,40)); 
    if n: d.rounded_rectangle([200,388,200+int(820*n/3),412],radius=10,fill=(255,int(200-60*n),60))
    cur=seg_at(t); ls=last_seg(t)
    # waveform
    cy=560; nb=60
    col=RED if ls['role']=='scam' else ((255,214,90) if ls['role']=='narr' else CY)
    for k in range(nb):
        a=amp(t-(nb-k)*0.015)*7; h=max(4,min(110,a*110*(0.55+0.45*math.sin(k*1.3+t*11)**2)))
        x=60+k*(960/nb); d.rounded_rectangle([x,cy-h,x+9,cy+h],radius=4,fill=col)
    # final verdict screen
    if ls['i']==S[-1]['i']:
        p=prog(S[-1],t); d.text((60,720),'X-RAY RESULT',font=anton(110),fill=(240,240,245))
        keys=[('trust','A NAME YOU TRUST'),('screen','CONTROL OF YOUR SCREEN'),('understand','WORDS YOU DON\'T GET')]
        for k,(w,lab) in enumerate(keys):
            if t>=wtime(S[-1],w)-0.2:
                y=900+k*130; d.rounded_rectangle([60,y,1020,y+105],radius=16,fill=(50,10,14),outline=RED,width=4)
                d.text((90,y+16),'✓' if False else 'X',font=anton(70),fill=RED); d.text((170,y+20),lab,font=anton(62),fill=(255,235,235))
        if p>0.62: stamp(im,'SCAM',540,1400,min(1,(p-0.62)/0.06))
        d=ImageDraw.Draw(im); caption(d,S[-1]['text'],p,y=1640,size=52)
        src='Call audio: Eaton County Sheriff\'s Office official release. Phone numbers and addresses removed.'
        for k,l in enumerate(textwrap.wrap(src,56)): d.text((60,1800+k*34),l,font=mono(26),fill=(110,140,160))
        return im
    # transcript (current or last call line)
    show=cur if (cur and cur['role']!='narr') else (ls if ls['role']!='narr' else None)
    prev=[s for s in S if s['role']!='narr' and s['end']<=(show['start'] if show else t)]
    y=720
    if prev and show:
        pv=prev[-1]; f=mono(38); d.text((60,y),('DEPUTY' if pv['role']=='dep' else 'SCAMMER')+':',font=mono(30),fill=(70,90,105)); y+=44
        for ln in wrap(d,pv['text'],f,960)[:2]: d.text((60,y),ln,font=f,fill=(80,100,115)); y+=48
        y+=30
    if show:
        lab='DEPUTY' if show['role']=='dep' else 'SCAMMER'; lc=CY if show['role']=='dep' else RED
        d.text((60,y),lab+':',font=mono(40),fill=lc); y+=58
        f=mono(68); p=prog(show,t); txt=show['text']; shown=txt if (p>=1 or show is not cur) else txt[:max(1,int(len(txt)*min(1,p*1.12)))]
        lines=wrap(d,shown,f,960); y0=y
        for ln in lines[:8]: d.text((60,y),ln,font=f,fill=(245,245,245)); y+=84
        if show.get('tag') and t>=show['start']:
            e=min(1,(t-show['start'])/0.25)
            d.rectangle([44,y0-10,W-44,y+6],outline=RED,width=5)
            ch=Image.new('RGBA',(980,170),(0,0,0,0)); cd=ImageDraw.Draw(ch); cd.rounded_rectangle([0,0,980,170],radius=22,fill=(200,30,45,235))
            cd.text((30,10),'⚠ '+show['tag'] if False else '! '+show['tag'],font=anton(80),fill=(255,255,255)); cd.text((32,112),TAGS[show['tag']],font=mont(40),fill=(255,230,230))
            ch=ch.resize((int(980*(0.8+0.2*e)),int(170*(0.8+0.2*e)))); im.alpha_composite(ch,(int(540-ch.width/2),int(y+30)))
    if cur and cur['role']=='narr': caption(ImageDraw.Draw(im),cur['text'],prog(cur,t),y=1700)
    if t<3.4:
        d=ImageDraw.Draw(im); f=anton(124); e=min(1,t/0.25)
        for k,(tx,c) in enumerate((('A SCAMMER CALLED',(255,255,255)),('THE SHERIFF.',(255,214,90)))):
            w=d.textlength(tx,font=f); x=(W-w)/2; y=1380+k*165
            d.rectangle([x-24,y-6,x+w+24,y+160],fill=(0,0,0,int(220*e))); d.text((x,y),tx,font=f,fill=c)
    return im
def post(t,im):
    a=np.array(im.convert('RGB'))
    for st in [s['start'] for s in S if s.get('tag')]+[S[8]['start']]:
        dt=t-st
        if 0<=dt<0.3:
            k=int(14*(1-dt/0.3)); a=cv2.warpAffine(a,np.float32([[1,0,random.randint(-k,k)],[0,1,random.randint(-k,k)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
            if dt<0.07: a=cv2.addWeighted(a,0.65,np.full_like(a,(255,60,70)),0.35,0)
    return np.clip(a.astype(np.int16)+grain[int(t*FPS)%6],0,255).astype(np.uint8)
if len(sys.argv)>1 and sys.argv[1]=='stills':
    ts=[float(x) for x in sys.argv[2:]]; o=Image.new('RGB',(len(ts)*218,384))
    for i,t in enumerate(ts): o.paste(Image.fromarray(post(t,frame(t))).resize((216,384)),(i*218,0))
    o.save('/tmp/xr.jpg'); sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','23','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5','-c:a','aac','-b:a','192k','-shortest','xray1_microsoft.mp4'],stdin=subprocess.PIPE)
for i in range(int(T*FPS)): t=i/FPS; p.stdin.write(post(t,frame(t)).tobytes())
p.stdin.close(); p.wait(); print('done')
