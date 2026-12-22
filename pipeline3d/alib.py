import numpy as np, wave
SR=44100
class Mix:
    def __init__(s,end,seed=1):
        s.end=end; s.N=int(end*SR); s.L=np.zeros(s.N,np.float32); s.R=np.zeros(s.N,np.float32); s.rng=np.random.RandomState(seed)
    def put(s,sig,t0,g=1.0,pan=0.5):
        i=int(t0*SR); n=min(len(sig),s.N-i)
        if n<=0 or i<0: return
        s.L[i:i+n]+=sig[:n]*g*(1-pan)*1.4; s.R[i:i+n]+=sig[:n]*g*pan*1.4
    def bed(s,sig,g=1):
        s.L+=sig[:s.N]*g; s.R+=sig[:s.N]*g
    def save(s,path,fade=0.9):
        m=max(abs(s.L).max(),abs(s.R).max()); L=s.L/m*0.85; R=s.R/m*0.85
        f=np.ones(s.N); fo=int(fade*SR); f[-fo:]=np.linspace(1,0,fo); L=L*f; R=R*f
        pcm=(np.stack([L,R],1)*32767).astype('<i2')
        with wave.open(path,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
def tt(d): return np.arange(int(d*SR))/SR
rng=np.random.RandomState(7)
def kick():
    t=tt(0.28); f=48+110*np.exp(-t*32); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*11)
def hat(d=0.06):
    t=tt(d); n=np.diff(rng.randn(len(t)),prepend=0); return n*np.exp(-t*70)*0.5
def clap():
    t=tt(0.18); n=rng.randn(len(t)); n=np.convolve(n,np.ones(6)/6,'same'); return n*np.exp(-t*28)*1.6
def pluck(f,dec=9,d=0.45):
    t=tt(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)+0.15*np.sin(6*np.pi*f*t))*np.exp(-t*dec)
def bass(f,d=0.3):
    t=tt(d); return np.tanh(2.2*np.sin(2*np.pi*f*t))*np.exp(-t*7)*0.7
def beep(f,d=0.12,g=1):
    t=tt(d); return np.sin(2*np.pi*f*t)*np.exp(-t*18)*g
def tick(f=1800):
    t=tt(0.05); return np.sin(2*np.pi*f*t)*np.exp(-t*90)
def whoosh(d=0.5):
    t=tt(d); n=np.convolve(rng.randn(len(t)),np.ones(40)/40,'same')*6
    return n*np.sin(np.pi*t/d)**2*0.6+np.sin(2*np.pi*np.cumsum(200+1800*(t/d)**2)/SR)*np.sin(np.pi*t/d)*0.25
def riser(d=3.0):
    t=tt(d); n=np.convolve(rng.randn(len(t)),np.ones(12)/12,'same')*3
    return (n*0.35+np.sin(2*np.pi*np.cumsum(150+1700*(t/d)**2)/SR)*0.4)*(t/d)**1.5
def impact():
    t=tt(1.2); return (np.sin(2*np.pi*np.cumsum(70*np.exp(-t*3)+35)/SR)*np.exp(-t*3.5)+rng.randn(len(t))*np.exp(-t*14)*0.3)
def chime(notes=(523.25,659.25,783.99,1046.5)):
    out=np.zeros(int(1.6*SR))
    for j,f in enumerate(notes):
        t=tt(1.2); s=(np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*np.exp(-t*3.2)*0.5; i=int(j*0.07*SR); out[i:i+len(s)]+=s[:len(out)-i]
    return out
def glitchburst(d=0.35):
    n=int(d*SR); x=np.zeros(n); i=0
    while i<n:
        l=rng.randint(15,90); x[i:i+l]=rng.uniform(-1,1); i+=l
    t=np.arange(n)/SR; return x*(np.sin(2*np.pi*22*t)>-0.2)*np.exp(-t*5)*0.5
def pop():
    t=tt(0.12); return np.sin(2*np.pi*np.cumsum(900-5000*t)/SR)*np.exp(-t*30)
