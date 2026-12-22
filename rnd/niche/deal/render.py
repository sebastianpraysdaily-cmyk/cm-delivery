import sys; sys.path.insert(0,'..'); from common import *
from PIL import ImageFilter
T,S=build_audio({0:0.4,5:0.6})
CATCH=['You stub your toe once a week. Forever.','Every song is slightly out of tune.','Your phone is always at 2%.','Every chair is already warm.','Your socks are always a little wet.']
BG=Image.new('RGB',(W,H)); bd=ImageDraw.Draw(BG)
for y in range(H): bd.line([(0,y),(W,y)],fill=(int(14+10*y/H),int(16+8*y/H),int(34+10*y/H)))
def button(scale,glow):
    s=int(420*scale); im=Image.new('RGBA',(600,600),(0,0,0,0)); d=ImageDraw.Draw(im); c=300
    d.ellipse([c-260,c-150,c+260,c+190],fill=(40,40,48)); d.ellipse([c-250,c-160,c+250,c+170],fill=(70,72,82))
    h=int(60*scale)
    d.ellipse([c-s//2,c-s//2+50-h,c+s//2,c+s//2-40-h],fill=(150,20,30))
    d.ellipse([c-s//2,c-s//2+20-h,c+s//2,c+s//2-70-h],fill=(225,40,50))
    d.ellipse([c-s//2+60,c-s//2+40-h,c+s//2-150,c-s//4-h],fill=(255,120,125))
    if glow: g=im.filter(ImageFilter.GaussianBlur(30)); g.alpha_composite(im); return g
    return im
B=[button(1,False),button(0.9,True)]
def frame(t):
    im=BG.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    n=sum(1 for k in range(1,6) if t>=S[k]['start'])
    pressed=any(0<=t-S[k]['start']<0.25 for k in range(1,6))
    d.text((70,110),'THE DEAL',font=anton(80),fill=(240,240,245)); d.text((72,210),'ONE BUTTON. EVERY PRESS PAYS. EVERY PRESS COSTS.',font=inter(28,'SemiBold'),fill=(140,150,175))
    m=f'${n*10000:,}'; f=anton(150); w=d.textlength(m,font=f); d.text(((W-w)/2,290),m,font=f,fill=(110,230,150))
    pr=f'PRESSES: {n}'; f2=inter(34,'Bold'); w2=d.textlength(pr,font=f2); d.text(((W-w2)/2,455),pr,font=f2,fill=(170,180,200))
    bi=B[1] if pressed else B[0]; im.alpha_composite(bi,(240,500))
    y=1060
    for k in range(n):
        e=min(1,(t-S[k+1]['start'])/0.3); cur=(k==n-1)
        d.rounded_rectangle([70,y,1010,y+104],radius=18,fill=(36,38,62,int(255*e)) if not cur else (60,30,40,int(255*e)),outline=(230,70,80) if cur else (70,74,110),width=3)
        d.text((100,y+14),f'#{k+1}',font=anton(56),fill=(230,70,80) if cur else (120,125,160)); d.text((190,y+30),CATCH[k],font=inter(38,'SemiBold'),fill=(240,240,245))
        y+=120
    if t>=S[6]['start']:
        f=anton(120); tx='HOW MANY TIMES?'; w=d.textlength(tx,font=f); d.rectangle([(W-w)/2-20,1700,(W+w)/2+20,1850],fill=(0,0,0,200)); d.text(((W-w)/2,1705),tx,font=f,fill=(255,214,90))
    else:
        cur=[s for s in S if s['start']<=t<s['end']]
        if cur: caption(d,cur[0]['text'],prog(cur[0],t),y=1700)
    return im
if len(sys.argv)>1: stills(frame,[float(x) for x in sys.argv[1:]],'/tmp/deal.jpg')
else: encode(frame,T,'the_deal.mp4'); print('done',T)
