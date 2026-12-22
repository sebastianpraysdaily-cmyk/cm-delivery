import sys; sys.path.insert(0,'..'); from common import *
T,S=build_audio({0:0.4,2:0.5,3:0.2,4:0.3,5:0.6})
BG=Image.new('RGB',(W,H),(244,242,238))
def wrap(d,text,f,mw):
    out=[];cur=''
    for w in text.split():
        t2=(cur+' '+w).strip()
        if d.textlength(t2,font=f)<=mw: cur=t2
        else: out.append(cur); cur=w
    out.append(cur); return out
def bubble(d,y,label,text,col,e):
    f=inter(50,'Medium'); lines=wrap(d,text,f,800); h=100+len(lines)*66
    d.rounded_rectangle([80,y,1000,y+h],radius=26,fill=(255,255,255,int(255*e)),outline=col+(int(255*e),),width=3)
    d.text((115,y+22),label,font=inter(28,'Bold'),fill=col+(int(255*e),))
    for k,l in enumerate(lines): d.text((115,y+76+k*66),l,font=f,fill=(30,32,36,int(255*e)))
    return y+h
def grade(d,cx,cy,g,col,e):
    r=int(80*(0.7+0.3*e)); d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=col); f=anton(int(110*(0.7+0.3*e))); w=d.textlength(g,font=f); d.text((cx-w/2,cy-r*0.78),g,font=f,fill=(255,255,255))
def frame(t):
    im=BG.copy().convert('RGBA'); d=ImageDraw.Draw(im)
    d.text((80,110),'INTERVIEW QUESTION',font=inter(32,'Bold'),fill=(120,120,130))
    d.text((80,170),'"Tell me about',font=anton(130),fill=(25,27,32)); d.text((80,320),'yourself."',font=anton(130),fill=(25,27,32))
    y=520
    if t>=S[1]['start']:
        e=min(1,(t-S[1]['start'])/0.3); yb=bubble(d,y,'ANSWER 1','"Well, I was born in Ohio, I have two dogs, and I like hiking."',(200,60,60),e)
        if t>=S[2]['start']+1.2: grade(d,930,y+20,'D',(200,60,60),min(1,(t-S[2]['start']-1.2)/0.2))
        y=yb+40
    if t>=S[3]['start']:
        e=min(1,(t-S[3]['start'])/0.3)
        f=inter(30,'Bold'); 
        for k,(lab,c) in enumerate((('NOW',(40,120,200)),('BEFORE',(120,80,200)),('NEXT',(30,150,100)))):
            x=80+k*310; d.rounded_rectangle([x,y,x+290,y+70],radius=35,fill=c+(int(255*e),)); w=d.textlength(lab,font=f); d.text((x+145-w/2,y+16),lab,font=f,fill=(255,255,255))
        y+=100
    if t>=S[4]['start']:
        e=min(1,(t-S[4]['start'])/0.3); yb=bubble(d,y,'ANSWER 2','"Right now I run the front desk at a busy hotel. Before that, I trained four new hires in my first year. I\'m here because I want to grow into management."',(30,150,100),e)
        if t>=S[5]['start']+2.5: grade(d,930,y+20,'A',(30,150,100),min(1,(t-S[5]['start']-2.5)/0.2))
    cur=[s for s in S if s['start']<=t<s['end']]
    if cur and cur[0]['i'] in (0,2,3,5): caption(d,cur[0]['text'],prog(cur[0],t),y=1720,size=52,col=(30,32,36),hi=(200,60,60),stroke=(244,242,238))
    return im
if len(sys.argv)>1: stills(frame,[float(x) for x in sys.argv[1:]],'/tmp/int.jpg')
else: encode(frame,T,'interview_grade.mp4'); print('done',T)
