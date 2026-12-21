import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000
src,sr0=sf.read('a.wav'); src=resample_poly(src,SR,sr0)
def cut(a,b): x=src[int(a*SR):int(b*SR)].copy(); f=int(0.04*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); return x/(np.abs(x).max()+1e-9)*0.85
def narr(i):
    a,sr=sf.read(f'vo/{i:02d}_narr.wav'); a=resample_poly(a,SR,sr); idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-800):idx[-1]+2400]
    import subprocess; return a/np.abs(a).max()*0.8
# sequence: ('clip',a,b,[(role,text,t0,t1)...]) or ('narr',i)
L=json.load(open('lines.json'))
SEQ=[('clip',0.0,5.0,[('disp','911, what is the address of your emergency?',0.0,2.8),('maya','Yeah, I would like to order a pizza.',2.8,5.0)]),
 ('clip',7.8,10.5,[('disp',"Are you aware you're calling 911?",7.8,10.5)]),
 ('narr',0),
 ('clip',56.9,64.5,[('disp','How many people are there?',56.9,58.9),('maya','Just me and him.',59.6,61.6),('disp','Do you have any weapons?',61.6,63.6),('maya','No.',63.6,64.5)]),
 ('narr',1),
 ('clip',87.3,90.3,[('maya','I would like to order extra cheese pizza.',87.3,90.3)]),
 ('clip',91.3,95.2,[('disp','Are you hurt?',91.3,93.3),('maya','Yeah.',93.3,95.2)]),
 ('clip',96.7,99.25,[('disp',"I'm going to get help out there to you.",96.7,99.25)]),
 ('narr',2),('narr',3)]
t=0.3; parts=[]; segs=[]; k=0
for it in SEQ:
    if it[0]=='clip':
        _,a,b,subs=it; x=cut(a,b); parts.append((t,x))
        for r,txt,t0,t1 in subs: segs.append({'i':k,'role':r,'text':txt,'start':round(t+t0-a,3),'end':round(t+t1-a,3)}); k+=1
        t+=len(x)/SR+0.25
    else:
        x=narr(it[1]); parts.append((t,x)); segs.append({'i':k,'role':'narr','text':L[it[1]][1],'start':round(t,3),'end':round(t+len(x)/SR,3)}); k+=1; t+=len(x)/SR+0.35
T=t+0.6; N=int(T*SR); vo=np.zeros(N)
for s,x in parts: vo[int(s*SR):int(s*SR)+len(x)]+=x
tt=np.arange(N)/SR
bed=0.05*np.sin(2*np.pi*55*tt)*(0.7+0.3*np.sin(2*np.pi*0.1*tt))+sosfilt(butter(2,180,'low',fs=SR,output='sos'),np.random.randn(N))*0.05
for b in np.arange(0.6,T,1.1):
    k0=int(b*SR); n=int(0.25*SR)
    if k0+n<N: bed[k0:k0+n]+=0.1*np.sin(2*np.pi*48*np.arange(n)/SR)*np.exp(-np.arange(n)/SR*18)
st=[]
def hit(at,amp=0.55):
    k0=int(at*SR); n=int(1.6*SR); x=np.arange(n)/SR
    if k0+n<N: bed[k0:k0+n]+=amp*(np.sin(2*np.pi*42*x)*np.exp(-x*2.2)+0.5*np.sin(2*np.pi*63*x)*np.exp(-x*3))
for idx in (2,):
    at=segs[idx]['end']+0.05; hit(at); hit(at+0.42,0.65); st.append(at)
env=np.convolve((np.abs(vo)>0.02).astype(float),np.ones(int(0.15*SR))/int(0.15*SR),'same'); bed*=1-0.5*np.clip(env,0,1)
mix=vo+bed; mix/=np.abs(mix).max()/0.9
sf.write('mix.wav',mix,SR); sf.write('vo_only.wav',vo/np.abs(vo).max(),SR)
json.dump({'T':T,'segs':segs,'stingers':st},open('timeline.json','w'),indent=1); print(T)
for s in segs: print(s['i'],s['role'],s['start'],s['end'],s['text'][:40])
