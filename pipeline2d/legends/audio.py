import json,numpy as np,wave,subprocess
from scipy.signal import butter,sosfilt
SR=44100; R=np.random.RandomState(3)
exec(open('render.py').read().split("def seg")[0].split("from kart")[0])
import json; M=json.load(open('meta.json'))
from script import LINES
ORDER=[l[0] for l in LINES]
GAP={'h1':0.45,'b1':0.35,'b2':0.55,'b4':0.3,'b5':0.7,'b6':0.6,'c1':0.4,'c3':0.35,'d4':0.3,'e2':0.4}
T0={};t=0.3
for k in ORDER: T0[k]=t; t+=M[k]['dur']+GAP.get(k,0.18)
END=t+1.2; N=int(END*SR)
def tt(d): return np.arange(int(d*SR))/SR
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
    if w.getnchannels()==2: a=a[::2]
    if w.getframerate()!=SR: a=np.interp(np.arange(int(len(a)*SR/w.getframerate()))*w.getframerate()/SR,np.arange(len(a)),a)
    return a
V=np.zeros(N); FX=np.zeros(N); MU=np.zeros(N)
def put(b,s,t0,g=1):
    i=int(t0*SR); n=min(len(s),N-i); 
    if n>0: b[i:i+n]+=s[:n]*g
for k in ORDER:
    v=rd(f'{k}.wav'); v=v/ (abs(v).max()+1e-6)
    if k in('b2','b6'):  # creepy whisper doubling + reverb-ish
        d=np.zeros(len(v)+int(0.35*SR)); d[:len(v)]+=v
        for j,(dl,g) in enumerate(((0.06,0.4),(0.13,0.25),(0.21,0.15))): i=int(dl*SR); d[i:i+len(v)]+=v*g
        v=d*0.8
    put(V,v,T0[k])
# drone bed
t=tt(END); dr=np.sin(2*np.pi*55*t)*0.3+np.sin(2*np.pi*58.3*t)*0.2+lp(R.randn(N),220)*0.8
wind=lp(hp(R.randn(N),300),1200)*(0.5+0.5*np.sin(t*0.4))*0.25
MU+=(dr+wind)*0.5
# music box (A minor)
notes=[69,72,76,75,74,72,71,69, 64,69,72,71,69,68,69,0]
bt=0.42; tc=0.3; i=0
while tc<END-1.5:
    n=notes[i%len(notes)]
    if n:
        f=440*2**((n-69+12)/12); d=tt(1.3); s=(np.sin(2*np.pi*f*d)+0.35*np.sin(2*np.pi*2.01*f*d)+0.15*np.sin(2*np.pi*3.98*f*d))*np.exp(-d*3.5)
        put(MU,s,tc,0.22)
    tc+=bt; i+=1
def kick():
    d=tt(0.3); f=45+90*np.exp(-d*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-d*10)
def impact():
    d=tt(2.0); return np.sin(2*np.pi*np.cumsum(60*np.exp(-d*2)+30)/SR)*np.exp(-d*2.2)+lp(R.randn(len(d)),900)*np.exp(-d*5)*0.6
def whoosh(dd=0.6):
    d=tt(dd); return lp(R.randn(len(d)),2500)*np.sin(np.pi*d/dd)**2*0.6
def snip():
    d=tt(0.12); return hp(R.randn(len(d)),3000)*np.exp(-d*60)+np.sin(2*np.pi*3200*d)*np.exp(-d*50)*0.4
def screech(dd=1.2):
    d=tt(dd); f=900+500*np.sin(d*30); return (np.sin(2*np.pi*np.cumsum(f)/SR)+0.5*np.sin(2*np.pi*np.cumsum(f*1.5)/SR))*np.exp(-d*2)*np.minimum(d/0.05,1)*0.35+hp(R.randn(len(d)),2000)*np.exp(-d*3)*0.3
def clink():
    d=tt(0.15); return np.sin(2*np.pi*2400*d)*np.exp(-d*40)
def step():
    d=tt(0.1); return lp(R.randn(len(d)),600)*np.exp(-d*40)
put(FX,impact(),0.3,0.9); put(FX,screech(),0.3,0.4)
put(FX,impact(),T0['a1'],0.6)
for k in ('a2','a3','b1','c3','d1','e1','e2'): put(FX,whoosh(),T0[k]-0.25,0.5)
tc=T0['b1']+0.3
while tc<T0['c1']:
    put(FX,lp(kick(),180),tc,0.8); put(FX,lp(kick(),180),tc+0.2,0.5); tc+=0.75
for j in range(4): put(FX,snip(),T0['b3']+M['b3']['dur']*0.45+j*0.18,0.7)
put(FX,impact(),T0['b5'],1.0); put(FX,screech(1.6),T0['b5'],0.7)
tc=T0['a2']
while tc<T0['a3']+M['a3']['dur']: put(FX,step(),tc,0.25); tc+=0.42
for j in range(6): put(FX,clink(),T0['c1']+0.6+j*0.15,0.2)
tc=T0['c1']+1.6
while tc<T0['c2']: put(FX,step(),tc,0.4); tc+=0.2
for j in range(5): put(FX,clink(),T0['d3']+M['d3']['dur']*0.45+j*0.07,0.4)
for j in range(3): put(FX,impact()[:int(0.4*SR)],T0['d4']+(0.3+0.2*j)*(M['d4']['dur']+0.3),0.4)
tc=T0['e1']
while tc<T0['e2']: put(FX,step(),tc,0.45); tc+=0.14
put(FX,impact(),T0['e3']+0.2,0.5)
# siren-ish in c2
d=tt(M['c2']['dur']); put(FX,np.sin(2*np.pi*np.cumsum(700+250*np.sign(np.sin(2*np.pi*1.2*d)))/SR)*0.12*np.minimum(d/0.5,1),T0['c2'])
# duck
env=np.abs(V); env=np.convolve(env,np.ones(4410)/4410,'same'); duck=1-0.6*np.clip(env*12,0,1)
out=V*1.0+FX*0.45+MU*0.35*duck
out=out/abs(out).max()*0.9
f=np.ones(N); fo=int(0.8*SR); f[-fo:]=np.linspace(1,0,fo); out*=f
pcm=(np.stack([out,out],1)*32767).astype('<i2')
with wave.open('mix.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(END)
