import sys; sys.path.insert(0,'..'); from common import *
T,S=build_audio({0:0.3,8:0.6},ticks=[])
LINES=[('DESTINATION CHARGE',1395,'FAIR'),('DOC FEE',699,'NEGOTIATE'),('DEALER PREP',495,'SKIP'),('VIN ETCHING',299,'SKIP'),('NITROGEN TIRES',400,'SKIP'),('ADVERTISING FEE',350,'SKIP'),('FABRIC PROTECTION',599,'SKIP')]
COL={'FAIR':(34,140,80),'NEGOTIATE':(212,140,20),'SKIP':(200,40,45)}
LAB={'FAIR':'FAIR','NEGOTIATE':'NEGOTIATE','SKIP':'SKIP IT'}
import json
def stamp_t(k): return S[k+1]['start']+0.5
BG=Image.new('RGB',(W,H),(24,26,30)); bd=ImageDraw.Draw(BG)
for y in range(H): bd.line([(0,y),(W,y)],fill=(int(30-8*y/H),int(32-8*y/H),int(38-8*y/H)))
def frame(t):
    im=BG.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    # paper
    px0,py0,px1,py1=70,150,1010,1470; d.rounded_rectangle([px0+8,py0+12,px1+8,py1+12],radius=18,fill=(10,10,12))
    d.rounded_rectangle([px0,py0,px1,py1],radius=18,fill=(250,248,242))
    d.text((px0+50,py0+45),'BUYER\'S ORDER',font=anton(64),fill=(30,32,36)); d.text((px0+52,py0+130),'EXAMPLE DEALER QUOTE  ·  NEW VEHICLE',font=inter(26,'Medium'),fill=(120,120,125))
    d.line([(px0+50,py0+185),(px1-50,py0+185)],fill=(210,205,195),width=2)
    kept=0
    for k,(name,amt,g) in enumerate(LINES):
        ts=S[k+1]['start']-0.1
        if t<ts: break
        y=py0+225+k*140; e=min(1,(t-ts)/0.3)
        d.text((px0+50,y),name,font=inter(40,'SemiBold'),fill=(40,42,46,int(255*e)))
        f=mono(44); s=f'${amt:,}'; w=d.textlength(s,font=f); d.text((px1-50-w,y-2),s,font=f,fill=(40,42,46,int(255*e)))
        if t>=stamp_t(k):
            c=COL[g]; lab=LAB[g]; f2=anton(34); tw=d.textlength(lab,font=f2)
            d.rounded_rectangle([px0+50,y+56,px0+50+tw+36,y+104],radius=10,outline=c,width=3); d.text((px0+68,y+58),lab,font=f2,fill=c)
            if g=='SKIP':
                d.line([(px1-58-w,y+24),(px1-42,y+24)],fill=c,width=5); kept+=amt
        d.line([(px0+50,y+124),(px1-50,y+124)],fill=(232,228,220),width=2)
    # kept counter
    f=anton(58); lab='YOU KEEP'; d.text((px0+10,1520),lab,font=inter(34,'Bold'),fill=(170,175,182))
    d.text((px0+10,1565),f'${kept:,}',font=anton(110),fill=(90,220,140))
    cur=[s for s in S if s['start']<=t<s['end']]
    if cur: caption(d,cur[0]['text'],prog(cur[0],t),y=1745,size=50)
    if t<2.6:
        f=anton(110); 
        for k,(tx,c) in enumerate((('READ YOUR QUOTE',(255,255,255)),('LINE BY LINE.',(255,214,90)))):
            w=d.textlength(tx,font=f); x=(W-w)/2; y=640+k*150
            d.rectangle([x-24,y-6,x+w+24,y+145],fill=(0,0,0,215)); d.text((x,y),tx,font=f,fill=c)
    d.text((70,1880),'Source: Consumer Reports. Example prices; yours will vary.',font=inter(22,'Medium'),fill=(110,115,122))
    return im
if len(sys.argv)>1: stills(frame,[float(x) for x in sys.argv[1:]],'/tmp/car.jpg')
else: encode(frame,T,'cars_linebyline.mp4'); print('done',T)
