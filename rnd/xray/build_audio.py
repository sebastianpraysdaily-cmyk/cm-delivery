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
SEQ=[('clip',481.6,484.6,[('dep',"...your name ain't Peter, and I know you're not calling from Microsoft.",481.6,484.6)]),
 ('narr',0),
 ('clip',112.2,126.7,[('dep',"You're telling me you're from Windows, but I don't understand. I thought Windows... it's an operating system.",112.2,119.0),('scam','Microsoft. Microsoft.',120.9,122.0,'AUTHORITY'),('dep',"Okay, well that makes a little more sense, if you're from Microsoft.",122.0,126.7)]),
 ('clip',196.0,202.0,[('scam','...the flag key and hold it down, and then you need to press letter R. R as in robot.',196.0,202.0,'CONTROL')]),
 ('clip',209.0,211.8,[('scam','Yeah, you can see the run window, run box.',209.0,211.8)]),
 ('clip',368.2,380.7,[('scam','It is your computer internal external application security services... the administrative part of your computer, which is called your computer backbone.',368.2,380.7,'CONFUSION')]),
 ('clip',484.7,491.3,[('dep','So this recording is actually going to go up on our website, genius, because you actually called the sheriff\'s department.',484.7,491.3)]),
 ('clip',70.4,80.5,[('dep','...they\'re not just going to call you out of the blue, or email you out of the blue, saying you have a virus.',70.4,80.5)]),
 ('narr',1)]
t=0.3; parts=[]; segs=[]; k=0
for it in SEQ:
    if it[0]=='clip':
        _,a,b,subs=it; x=cut(a,b); parts.append((t,x))
        for sub in subs:
            r,txt,t0,t1=sub[:4]; segs.append({'i':k,'role':r,'text':txt,'tag':(sub[4] if len(sub)>4 else None),'start':round(t+t0-a,3),'end':round(t+t1-a,3)}); k+=1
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
for idx in ():
    at=segs[idx]['end']+0.05; hit(at); hit(at+0.42,0.65); st.append(at)
env=np.convolve((np.abs(vo)>0.02).astype(float),np.ones(int(0.15*SR))/int(0.15*SR),'same'); bed*=1-0.8*np.clip(env,0,1)
mix=vo+bed; mix/=np.abs(mix).max()/0.9
sf.write('mix.wav',mix,SR); sf.write('vo_only.wav',vo/np.abs(vo).max(),SR)
json.dump({'T':T,'segs':segs,'stingers':st},open('timeline.json','w'),indent=1); print(T)
for s in segs: print(s['i'],s['role'],s['start'],s['end'],s['text'][:40])
