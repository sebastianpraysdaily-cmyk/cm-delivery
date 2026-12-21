import numpy as np,cv2,math
W,H=1080,1920
def _sky():
    g=np.linspace(0,1,H)[:,None]; top=np.array([18,26,52]); bot=np.array([6,8,16])
    return (top*(1-g[...,None])+bot*g[...,None]).repeat(W,1).astype(np.float32)
def make_bg(kind,seed=3):
    r=np.random.default_rng(seed); a=_sky()
    for _ in range(140):
        x,y=r.integers(0,W),r.integers(0,700); a[y,x]=r.uniform(120,220)
    glow=np.zeros_like(a)
    if kind=='city':
        x=-40
        while x<W:
            bw=int(r.integers(140,260)); top=int(r.integers(520,980)); a[top:1450,max(0,x):x+bw]=(10,12,22)
            for wy in range(top+50,1400,95):
                for wx in range(x+28,x+bw-40,70):
                    if r.random()<0.28:
                        c=(255,190,110) if r.random()<0.8 else (150,180,255)
                        cv2.rectangle(a,(wx,wy),(wx+34,wy+50),c,-1); cv2.rectangle(glow,(wx,wy),(wx+34,wy+50),c,-1)
            x+=bw+int(r.integers(4,20))
        a[1450:]=(14,16,24)  # wet street
        refl=cv2.flip(a[1450-470:1450],0)*0.35; a[1450:]=np.maximum(a[1450:],cv2.GaussianBlur(refl,(0,0),9)[:H-1450])
    else:  # field
        a[1250:]=(10,18,12)
        for x in range(0,W,6):
            h=1150+int(60*math.sin(x*0.013)+40*math.sin(x*0.051)+r.integers(0,30)); a[h:1260,x:x+6]=(8,14,10)
        for _ in range(1400):
            x=int(r.integers(0,W)); y=int(r.integers(1260,H)); l=int(r.integers(20,60)); cv2.line(a,(x,y),(x+int(r.integers(-8,8)),y-l),(16,40,24),2)
        # shade-house frames (ferneries)
        for k in range(4):
            x0=60+k*260; cv2.rectangle(a,(x0,1180),(x0+220,1300),(26,40,30),2)
    a=a+cv2.GaussianBlur(glow,(0,0),18)*0.6
    # fog band
    f=np.zeros((H,W),np.float32); f[1100:1500]=1; f=cv2.GaussianBlur(f,(0,0),90)[...,None]
    a=a*(1-0.25*f)+np.array([60,70,90])*0.25*f
    return np.clip(a,0,255).astype(np.uint8)
_rain=np.random.default_rng(7).integers(0,[W,H],size=(260,2))
def fx(base,t):
    a=base.astype(np.float32)
    # police lights: alternating red/blue glow from bottom corners
    ph=math.sin(t*9); L=np.zeros_like(a)
    if ph>0: cv2.circle(L,(80,1500),520,(255,40,50),-1)
    else: cv2.circle(L,(1000,1500),520,(40,80,255),-1)
    L=cv2.resize(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4)),(0,0),40),(W,H))
    a=a+L*0.35*abs(ph)
    o=np.clip(a,0,255).astype(np.uint8)
    for x,y in _rain:
        yy=int((y+t*2300)%H); xx=int((x-t*300)%W); cv2.line(o,(xx,yy),(xx-6,yy+38),(150,160,185),1,cv2.LINE_AA)
    return o
