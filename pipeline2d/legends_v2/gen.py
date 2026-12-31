import sys,json,re,importlib,numpy as np,soundfile as sf,os
from kokoro_onnx import Kokoro
name=sys.argv[1]; S=importlib.import_module(name); os.makedirs(name+'_v',exist_ok=True)
k=Kokoro('kokoro.onnx','voices.bin'); M={}
for key,txt,v,sp in S.LINES:
    s,sr=k.create(txt,voice=v,speed=sp,lang='en-us'); a=abs(s); i=np.where(a>0.008)[0]; s=s[max(i[0]-150,0):i[-1]+int(.03*sr)]
    # squeeze inner pauses longer than .16s
    hop=240; e=[abs(s[j:j+hop]).max() for j in range(0,len(s),hop)]; out=[];run=0
    for j,x in enumerate(e):
        run=run+1 if x<0.012 else 0
        if run<=(16 if v==S.N else 28): out.append(s[j*hop:(j+1)*hop])
    s=np.concatenate(out); d=len(s)/sr; ws=txt.split()
    wt=np.array([max(len(re.sub(r'\W','',w)),1)+1.6+(2 if w[-1] in '.,?!' else 0) for w in ws]); cu=np.r_[0,np.cumsum(wt)]/wt.sum()*d
    M[key]=dict(dur=d,words=[(w,cu[i],cu[i+1]) for i,w in enumerate(ws)]); sf.write(f'{name}_v/{key}.wav',s,sr)
json.dump(M,open(name+'.json','w')); print(name,round(sum(m['dur'] for m in M.values()),1))
