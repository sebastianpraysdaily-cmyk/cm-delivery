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
for x in range(0,W,60): cv2.line(bg,(x,0),(x,H),(9,20,28),1)
for y in range(0,H,60): cv2.line(bg,(0,y),(W,y),(9,20,28),1)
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
    for k in range(40): od.line([(0,sy-k*3),(W,sy-k*3)],fill=CY+(int(22*(1-k/40)),),width=3)
    im.alpha_composite(ov); d=ImageDraw.Draw(im)
    # header
    d.text((60,70),'MANIPULATION X-RAY',font=anton(92),fill=(240,244,248))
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
    # radial voice orb
    col=RED if ls['role']=='scam' else ((255,214,90) if ls['role']=='narr' else CY)
    ocx,ocy=540,600; lay=Image.new('RGBA',(460,460),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    base=amp(t)*6; nb=96
    for k in range(nb):
        ang=k/nb*2*math.pi; a2=amp(t-(k%24)*0.01)*6
        L=18+min(120,a2*120*(0.5+0.5*math.sin(k*0.9+t*7)**2)); r0=95+8*math.sin(t*3)
        x1,y1=230+r0*math.cos(ang),230+r0*math.sin(ang); x2,y2=230+(r0+L)*math.cos(ang),230+(r0+L)*math.sin(ang)
        ld.line([(x1,y1),(x2,y2)],fill=col+(210,),width=3)
    rr=88+min(10,base*20); ld.ellipse([230-rr,230-rr,230+rr,230+rr],outline=col+(255,),width=4)
    glow=lay.filter(ImageFilter.GaussianBlur(10)); glow.putalpha(glow.split()[3].point(lambda v:int(v*0.45))); im.alpha_composite(glow,(ocx-230,ocy-230)); im.alpha_composite(lay,(ocx-230,ocy-230))
    d=ImageDraw.Draw(im); who={'scam':'SCAMMER','dep':'DEPUTY','narr':'NARRATOR'}[ls['role']]
    f=anton(46); w=d.textlength(who,font=f); d.text((ocx-w/2,ocy-30),who,font=f,fill=col)
    # final verdict screen
    if ls['i']==S[-1]['i']:
        p=prog(S[-1],t); d.text((60,720),'X-RAY RESULT',font=anton(110),fill=(240,240,245))
        keys=[('trust','A NAME YOU TRUST'),('screen','CONTROL OF YOUR SCREEN'),('understand','WORDS YOU DON\'T GET')]
        for k,(w,lab) in enumerate(keys):
            if t>=wtime(S[-1],w)-0.2:
                y=900+k*120; d.line([(60,y+104),(1020,y+104)],fill=(40,60,72),width=2)
                d.ellipse([66,y+38,90,y+62],fill=RED); d.text((120,y+20),lab,font=anton(62),fill=(240,240,245))
        if p>0.62:
            e=min(1,(p-0.62)/0.08); f=anton(150); d.text((60,1290),'VERDICT:',font=mont(44),fill=(150,170,185,int(255*e))); d.text((60,1340),'SCAM',font=f,fill=(255,70,80,int(255*e)))
        d=ImageDraw.Draw(im); caption(d,S[-1]['text'],p,y=1640,size=52)
        src='Call audio: Eaton County Sheriff\'s Office official release. Phone numbers and addresses removed.'
        for k,l in enumerate(textwrap.wrap(src,56)): d.text((60,1800+k*34),l,font=mono(26),fill=(110,140,160))
        return im
    # transcript (current or last call line)
    show=cur if (cur and cur['role']!='narr') else (ls if ls['role']!='narr' else None)
    prev=[s for s in S if s['role']!='narr' and s['end']<=(show['start'] if show else t)]
    y=850
    if prev and show:
        pv=prev[-1]; f=mono(38); d.text((60,y),('DEPUTY' if pv['role']=='dep' else 'SCAMMER')+':',font=mono(30),fill=(70,90,105)); y+=44
        for ln in wrap(d,pv['text'],f,960)[:1]: d.text((60,y),ln+' ...',font=f,fill=(80,100,115)); y+=48
        y+=30
    if show:
        lab='DEPUTY' if show['role']=='dep' else 'SCAMMER'; lc=CY if show['role']=='dep' else RED
        d.text((60,y),lab+':',font=mono(40),fill=lc); y+=58
        f=mono(66); p=prog(show,t) if show is cur else 1.0
        words=show['text'].split(); nw=len(words); cw=int(nw*p)
        lines=wrap(d,show['text'],f,960); y0=y; idx=0
        for ln in lines[:8]:
            x=60
            for wd in ln.split():
                c=(255,214,90) if idx==cw and p<1 else ((245,245,245) if idx<cw or p>=1 else (95,110,120))
                d.text((x,y),wd,font=f,fill=c); x+=d.textlength(wd+' ',font=f); idx+=1
            y+=82
        if show.get('tag') and t>=show['start']:
            e=min(1,(t-show['start'])/0.25)
            d.line([(44,y0-6),(44,y+2)],fill=RED,width=6)
            ch=Image.new('RGBA',(980,150),(0,0,0,0)); cd=ImageDraw.Draw(ch); cd.rounded_rectangle([0,0,980,150],radius=18,fill=(16,10,14,int(235*e)),outline=(255,70,80,int(255*e)),width=2)
            cd.text((34,14),show['tag'],font=anton(64),fill=(255,90,100,int(255*e))); cd.text((36,96),TAGS[show['tag']],font=mont(36),fill=(235,235,240,int(255*e)))
            im.alpha_composite(ch,(50,int(y+34)))
    if cur and cur['role']=='narr': caption(ImageDraw.Draw(im),cur['text'],prog(cur,t),y=1700)
    if t<3.4:
        d=ImageDraw.Draw(im); f=anton(124); e=min(1,t/0.25)
        for k,(tx,c) in enumerate((('A SCAMMER CALLED',(255,255,255)),('THE SHERIFF.',(255,214,90)))):
            w=d.textlength(tx,font=f); x=(W-w)/2; y=1380+k*165
            d.rectangle([x-24,y-6,x+w+24,y+160],fill=(0,0,0,int(220*e))); d.text((x,y),tx,font=f,fill=c)
    return im
def post(t,im):
    a=np.array(im.convert('RGB'))
    return np.clip(a.astype(np.int16)+grain[int(t*FPS)%6],0,255).astype(np.uint8)
Y_,X_=np.mgrid[0:H,0:W]; VIG=np.clip((((X_-W/2)/(W*0.55))**2+((Y_-H/2)/(H*0.55))**2)-0.35,0,1)[...,None].astype(np.float32)
if len(sys.argv)>1 and sys.argv[1]=='stills':
    ts=[float(x) for x in sys.argv[2:]]; o=Image.new('RGB',(len(ts)*218,384))
    for i,t in enumerate(ts): o.paste(Image.fromarray(post(t,frame(t))).resize((216,384)),(i*218,0))
    o.save('/tmp/xr.jpg'); sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','medium','-crf','23','-maxrate','7M','-bufsize','14M','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5','-c:a','aac','-b:a','192k','-shortest','xray1_microsoft.mp4'],stdin=subprocess.PIPE)
for i in range(int(T*FPS)): t=i/FPS; p.stdin.write(post(t,frame(t)).tobytes())
p.stdin.close(); p.wait(); print('done')
