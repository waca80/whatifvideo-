import soundfile as sf, numpy as np, json, re
from kokoro_onnx import Kokoro
import sys; sys.path.insert(0,'.'); from script import LINES
k=Kokoro('kokoro.onnx','voices.bin'); meta={}; BEEP=0.36
for key,txt,v in LINES:
    parts=re.split(r'\[b:([^\]]+)\]',txt); out=[]; words=[]; t=0.0; sr=24000
    sp={'am_puck':1.05,'af_sarah':0.95}.get(v,1.12)
    for j,p in enumerate(parts):
        if j%2==1: out.append(np.zeros(int(BEEP*sr))); words.append(dict(w=p,t0=t,t1=t+BEEP,bleep=True)); t+=BEEP; continue
        p=p.strip()
        if not p: continue
        s,sr=k.create(p,voice=v,speed=sp,lang="en-us"); a=np.abs(s); idx=np.where(a>0.008)[0]; s=s[max(idx[0]-200,0):idx[-1]+int(0.04*sr)]
        d=len(s)/sr; ws=p.split(); wt=np.array([max(len(re.sub(r'[^A-Za-z0-9]','',w)),1)+1.6+(2.5 if w[-1] in '.,?!' else 0) for w in ws],float); cum=np.concatenate([[0],np.cumsum(wt)])/wt.sum()*d
        for i,w in enumerate(ws): words.append(dict(w=w,t0=t+cum[i],t1=t+cum[i+1],bleep=False))
        out.append(s); t+=d
    y=np.concatenate(out); sf.write(f'{key}.wav',y,sr); meta[key]=dict(dur=len(y)/sr,voice=v,words=words); print(key,round(len(y)/sr,2),flush=True)
json.dump(meta,open('meta.json','w')); print('total',round(sum(v['dur'] for v in meta.values()),1))
