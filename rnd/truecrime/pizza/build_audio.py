import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000
L=json.load(open('lines.json'))
def load(i,r):
    a,sr=sf.read(f'vo_fast/{i:02d}_{r}.wav'); a=a if a.ndim==1 else a.mean(1)
    if sr!=SR: a=resample_poly(a,SR,sr)
    # trim silence
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-800):idx[-1]+2400]
    return a/ (np.abs(a).max()+1e-9)*0.8
def phone(a):
    a=sosfilt(butter(4,[320,3300],'bandpass',fs=SR,output='sos'),a)
    a=np.tanh(a*2.2)/np.tanh(2.2); return a*0.9
gaps={0:0.12,1:0.15,2:0.6,3:0.25,4:0.12,5:0.12,6:0.3,7:0.35,8:0.12,9:0.5,10:0.25,11:0.3,12:0.6}
t=0.3; segs=[]; parts=[]
for i,(r,txt) in enumerate(L):
    a=load(i,r)
    if r in('disp','maya'): a=phone(a)
    segs.append({'i':i,'role':r,'text':txt,'start':round(t,3),'end':round(t+len(a)/SR,3)})
    parts.append((t,a)); t+=len(a)/SR+gaps[i]
T=t+0.6; N=int(T*SR); vo=np.zeros(N)
for s,a in parts: k=int(s*SR); vo[k:k+len(a)]+=a
# reverb-ish on narrator only via simple comb
nar=np.zeros(N)
for s,a in parts: pass
# music bed: drone + pulse
tt=np.arange(N)/SR
drone=0.05*np.sin(2*np.pi*55*tt)*(0.7+0.3*np.sin(2*np.pi*0.1*tt))+0.03*np.sin(2*np.pi*82.4*tt+np.sin(2*np.pi*0.07*tt))
noise=sosfilt(butter(2,180,'low',fs=SR,output='sos'),np.random.randn(N))*0.05
pulse=np.zeros(N)
for b in np.arange(0.6,T,1.1):
    k=int(b*SR); n=int(0.25*SR); e=np.exp(-np.arange(n)/SR*18)
    if k+n<N: pulse[k:k+n]+=0.12*np.sin(2*np.pi*48*np.arange(n)/SR)*e
bed=drone+noise+pulse
def hit(at,amp=0.55):
    k=int(at*SR); n=int(1.6*SR); x=np.arange(n)/SR
    h=amp*(np.sin(2*np.pi*42*x)*np.exp(-x*2.2)+0.5*np.sin(2*np.pi*63*x)*np.exp(-x*3))+0.25*sosfilt(butter(2,900,'low',fs=SR,output='sos'),np.random.randn(n))*np.exp(-x*9)
    if k+n<N: bed[k:k+n]+=h
st=[]
for i in (2,7):
    s=segs[i]; at=s['end']+0.08; hit(at); hit(at+0.42,0.65); st.append(at)
# duck bed under voice
env=np.convolve((np.abs(vo)>0.02).astype(float),np.ones(int(0.15*SR))/int(0.15*SR),'same')
bed*=1-0.45*np.clip(env,0,1)
# typewriter clicks during line 2 (cold open)
s=segs[3]; txt='NOV 13, 2019  ·  OREGON, OHIO'
for j in range(len(txt)):
    k=int((s['start']-0.5+j*0.06)*SR); n=int(0.012*SR)
    if k>0: bed[k:k+n]+=0.25*np.random.randn(n)*np.exp(-np.arange(n)/n*5)
mix=vo+bed; mix=mix/np.abs(mix).max()*0.9
sf.write('mix.wav',mix,SR); sf.write('vo_only.wav',vo/np.abs(vo).max(),SR)
json.dump({'T':T,'segs':segs,'stingers':st},open('timeline.json','w'),indent=1)
print(T); [print(s['i'],s['start'],s['end']) for s in segs]
