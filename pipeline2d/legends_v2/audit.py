"""1AM-teen retention audit: python3 audit.py video.mp4 -> flags hook, dead air, long-held visuals"""
import cv2,sys,subprocess,numpy as np
f=sys.argv[1]
a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,'<i2')/32768
c=cv2.VideoCapture(f); fps=c.get(5); prev=None; d=[]; cuts=[0]; i=0
while True:
    ok,x=c.read()
    if not ok: break
    if i%3==0:
        g=cv2.cvtColor(cv2.resize(x,(90,160)),cv2.COLOR_BGR2GRAY).astype(float)
        g[104:120]=0  # ignore captions
        if prev is not None:
            m=abs(g-prev).mean(); d.append(m)
            if m>9 and i/fps-cuts[-1]>0.35: cuts.append(i/fps)
        prev=g
    i+=1
dur=i/fps; cuts.append(dur); L=np.diff(cuts); d=np.array(d)
print(f'dur {dur:.1f}s  shots {len(L)}  avg shot {L.mean():.2f}s  longest {L.max():.2f}s  first cut {cuts[1]:.2f}s')
print('LONG HOLDS >2.5s:',[f'{cuts[j]:.1f}-{cuts[j+1]:.1f}' for j in range(len(L)) if L[j]>2.5])
k=int(fps/3); r=np.convolve(d,np.ones(k)/k,'same'); low=[round(j*3/fps,1) for j in range(len(r)) if r[j]<0.6]
print('STATIC seconds (little motion):',sorted(set(int(v) for v in low)))
w=800; e=np.sqrt((a[:len(a)//w*w].reshape(-1,w)**2).mean(1)); th=e.max()*0.12; run=0; q=[]
for j,v in enumerate(e):
    if v<th: run+=1
    else:
        if run*0.05>0.35: q.append(f'{(j-run)*.05:.1f}({run*.05:.2f}s)')
        run=0
print('QUIET gaps >0.35s:',q)
