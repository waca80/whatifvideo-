import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR=44100; BPM=100; BEAT=60/BPM; BAR=4*BEAT
def tt(d): return np.arange(int(d*SR))/SR
def lp(x,fc,o=2): return sosfilt(butter(o,fc,'low',fs=SR,output='sos'),x)
def hp(x,fc,o=2): return sosfilt(butter(o,fc,'high',fs=SR,output='sos'),x)
def nf(n): return 440*2**((n-69)/12)
def saw(f,d,det=(0.0,)):
    t=tt(d); out=np.zeros(len(t))
    for dd in det:
        ff=f*(1+dd); 
        for h in range(1,int(min(14,8000/ff))+1): out+=np.sin(2*np.pi*ff*h*t+dd*40*h)/h
    return out/len(det)
R=np.random.RandomState(3)
IR=None
def reverb(x,mix=0.25,dec=1.8):
    global IR
    if IR is None:
        t=tt(dec); IR=R.randn(len(t))*np.exp(-t*4.5/dec); IR=lp(IR,5000); IR/=np.sqrt((IR**2).sum())
    return x*(1-mix)+fftconvolve(x,IR)[:len(x)]*mix*1.6
def kick():
    t=tt(0.35); f=45+120*np.exp(-t*30); return np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9))
def snare():
    t=tt(0.25); n=hp(R.randn(len(t)),1500)*np.exp(-t*20)*0.7; b=np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.6; return n+b
def hat(o=False):
    t=tt(0.2 if o else 0.05); return hp(R.randn(len(t)),7000)*np.exp(-t*(15 if o else 80))*0.35
def pluck(f,d=0.5):
    t=tt(d); s=saw(f,d,(0.0,0.004)); return lp(s,2400)*np.exp(-t*8)
def place(buf,sig,t0,g=1.0):
    i=int(t0*SR)
    if i<0 or i>=len(buf): return
    n=min(len(sig),len(buf)-i); buf[i:i+n]+=sig[:n]*g
MIN=[(57,[57,60,64]),(53,[53,57,60]),(48,[48,52,55]),(55,[55,59,62])]   # Am F C G
MAJ=[(48,[48,52,55]),(55,[55,59,62]),(57,[57,60,64]),(53,[53,57,60])]   # C G Am F
def groove(buf_d,buf_m,t0,t1,prog,drums=True,energy=1.0):
    nb=int(np.ceil((t1-t0)/BAR)); sc=np.ones(int((t1-t0+BAR)*SR))
    pad=np.zeros(len(sc)); arp=np.zeros(len(sc)); bas=np.zeros(len(sc))
    for b in range(nb):
        root,ch=prog[b%4]; tb=b*BAR
        p=sum(saw(nf(n),BAR+0.2,(-0.006,0.006)) for n in ch); env=np.minimum(tt(BAR+0.2)/0.25,1)*np.minimum((BAR+0.2-tt(BAR+0.2))/0.3,1)
        place(pad,lp(p,1400)*env*0.10,tb)
        for s in range(8):
            n=ch[(s*2+b)%3]+12+(12 if s%4==3 else 0); place(arp,pluck(nf(n),0.45)*0.10*energy,tb+s*BEAT/2)
        for bt,l in ((0,0.55),(1.5,0.3),(2,0.55),(3.5,0.3)):
            t_=tt(l*BEAT*2); place(bas,np.tanh(2*np.sin(2*np.pi*nf(root-24)*t_))*np.exp(-t_*3)*0.28,tb+bt*BEAT)
        if drums:
            for k in range(4):
                place(buf_d,kick()*0.55,t0+tb+k*BEAT)
                i=int((tb+k*BEAT)*SR); dk=1-0.6*np.exp(-tt(0.3)/0.08); n_=min(len(dk),len(sc)-i)
                if n_>0: sc[i:i+n_]=np.minimum(sc[i:i+n_],dk[:n_])
            for k in (1,3): place(buf_d,snare()*0.35*energy,t0+tb+k*BEAT)
            for k in range(8): place(buf_d,hat(k%4==2)*0.5*energy,t0+tb+k*BEAT/2)
    # delay on arp
    d=int(BEAT*0.75*SR); arp2=arp.copy(); arp2[d:]+=arp[:-d]*0.35; arp2[2*d:]+=arp[:-2*d]*0.15
    m=(pad+arp2)*sc+bas*sc
    L=int((t1-t0)*SR); m=m[:L]; fo=min(int(0.4*SR),L); m[-fo:]*=np.linspace(1,0,fo); fi=min(int(0.15*SR),L); m[:fi]*=np.linspace(0,1,fi)
    place(buf_m,m,t0)
def tension(buf,t0,t1,hb_start=1.1,hb_end=0.55):
    d=t1-t0; t=tt(d)
    dr=(np.sin(2*np.pi*nf(33)*t)*0.5+np.sin(2*np.pi*nf(40)*t+np.sin(t*0.7))*0.3)*0.22
    hi=np.sin(2*np.pi*nf(88)*t)*(0.5+0.5*np.sin(2*np.pi*5*t))*0.025
    nz=lp(R.randn(len(t)),300)*0.6
    env=np.minimum(t/1.0,1)*np.minimum((d-t)/0.2,1)
    place(buf,(dr+hi+nz)*env,t0)
    tc=t0+0.6; 
    while tc<t1-0.3:
        k=(tc-t0)/d; per=hb_start+(hb_end-hb_start)*k
        place(buf,lp(kick(),200)*0.7,tc); place(buf,lp(kick(),200)*0.45,tc+0.18); tc+=per
def master(L):
    return L
