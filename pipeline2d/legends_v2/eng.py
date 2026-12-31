import json,sys,subprocess,cv2,wave
from art3 import *
from scipy.signal import butter,sosfilt
FPS=30; SR=44100
class Video:
    def __init__(s,name,mod,shots,gaps,lead=0.0,tail=0.05,special=()):
        s.name=name; s.mod=mod; s.M=json.load(open(name+'.json')); s.lines=mod.LINES; s.special=special
        s.T={}; t=lead
        for k,*_ in s.lines: s.T[k]=t; t+=s.M[k]['dur']+gaps.get(k,.07)
        s.END=t+tail; s.shots=[]
        for k,wi,fn,cam,sfx in shots:     # cut lands on word index wi (float = seconds offset)
            t0=s.T[k]+(wi if isinstance(wi,float) else (s.M[k]['words'][wi][1] if wi else -.03)); s.shots.append([max(0,t0),fn,cam,sfx])
        s.shots.sort(key=lambda q:q[0]); s.shots[0][0]=0
        s.n=int(s.END*FPS)
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=((xx-W/2)/(W*.72))**2+((yy-H*.46)/(H*.66))**2; s.vig=np.clip(1.08-.62*d,.12,1.05)[...,None].astype(np.float32)
        rg=np.random.RandomState(1); s.gr=[cv2.resize(rg.normal(0,5,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(6)]
    def idx(s,t):
        i=0
        for j,q in enumerate(s.shots):
            if t>=q[0]-1e-6: i=j
        return i
    def caption(s,c,t):
        for k,txt,v,_ in s.lines:
            lt=t-s.T[k]; m=s.M[k]
            if -.02<=lt<=m['dur']+.05:
                ws=m['words']; ch=[];cur=[]
                for w in ws:
                    cur.append(w)
                    if len(cur)>=2 and len(''.join(x[0] for x in cur))>9 or len(cur)>=3 or w[0][-1] in ',.?!': ch.append(cur);cur=[]
                if cur: ch.append(cur)
                for g in ch:
                    if g[0][1]-.02<=lt<g[-1][2]+(.05 if g is ch[-1] else -.02):
                        ghost=v!=s.mod.N; size=112 if not ghost else 124; font(c,size,'Anton',False); sp=26; W_=[c.text_extents(w[0].upper())[4] for w in g]; tot=sum(W_)+sp*(len(g)-1); sc=min(1,960/tot)*(.8+.2*eo((lt-g[0][1]+.03)/.09))
                        c.save(); c.translate(W/2+(3*sin(t*50) if ghost else 0),1455); c.scale(sc,sc); x=-tot/2
                        for w,wd in zip(g,W_):
                            b=w[0].lower().strip(',.?!'); col=(1,1,1,1)
                            if ghost or b in s.mod.KEY: col=C(255,46,58)
                            if b=='blue': col=C(70,150,255)
                            if b=='yellow': col=C(255,214,50)
                            tx(c,w[0].upper().strip(',.'),x,0,size,col,'l',stroke=(0,0,0,1),sw=20,f='Anton',bold=False); x+=wd+sp
                        c.restore(); return
    def frame(s,t,post=True,fi=0):
        i=s.idx(t); t0,fn,cam,sfx=s.shots[i]; t1=s.shots[i+1][0] if i+1<len(s.shots) else s.END; lt=t-t0; u=lt/max(t1-t0,.01)
        sf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(sf); c.save()
        z0,z1,cx,cy=cam[:4]; sh=cam[4] if len(cam)>4 else 0; z=z0+(z1-z0)*eo(u*.9)+.09*math.exp(-lt*16); k=sh+1.6*math.exp(-lt*11)*(1 if 'hit' in sfx else .25)
        c.translate(W/2+k*9*sin(t*61)+4*sin(t*1.9),H/2+k*9*cos(t*53)+4*cos(t*1.6)); c.rotate(.004*sin(t*1.3)+k*.004*sin(t*47)); c.scale(z,z); c.translate(-cx,-cy); fn(c,t,u,lt); c.restore()
        sf.flush(); a=np.ndarray((H,W,4),np.uint8,sf.get_data())[:,:,:3].copy()
        if not post: return a
        f=a.astype(np.float32); b=cv2.GaussianBlur(cv2.resize(a,(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),9).astype(np.float32); b=cv2.resize(np.clip(b-60,0,255),(W,H))
        f=(f+.5*b)*s.vig+s.gr[fi%6]
        if lt<.12 and 'hit' in sfx:
            d=int(14*(1-lt/.12)); f[:,:,2]=np.roll(f[:,:,2],d,1); f[:,:,0]=np.roll(f[:,:,0],-d,1); f+=40*(1-lt/.12)
        o=np.clip(f,0,255).astype(np.uint8); cs=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); cc=cairo.Context(cs); s.caption(cc,t); cs.flush(); q=np.ndarray((H,W,4),np.uint8,cs.get_data())[1280:1500]
        al=q[:,:,3:].astype(np.uint16); o[1280:1500]=(q[:,:,:3]+o[1280:1500].astype(np.uint16)*(255-al)//255).astype(np.uint8)
        return o
    def sheet(s,out,at=.6,cols=9):
        im=[]
        for i,q in enumerate(s.shots):
            t1=s.shots[i+1][0] if i+1<len(s.shots) else s.END; f=cv2.resize(s.frame(q[0]+(t1-q[0])*at),(210,373),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{i} {t1-q[0]:.1f}s',(4,14),0,.45,(0,255,255),1); im.append(f)
        while len(im)%cols: im.append(np.zeros((373,210,3),np.uint8))
        cv2.imwrite(out,np.vstack([np.hstack(im[j:j+cols]) for j in range(0,len(im),cols)]))
    def render(s,a=0,b=None,part=0):
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p',f'{s.name}_{part}.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b or s.n): p.stdin.write(s.frame(i/FPS,fi=i).tobytes())
        p.stdin.close(); p.wait()
    def audio(s,music='drone'):
        N=int(s.END*SR); R=np.random.RandomState(4); V=np.zeros(N);X=np.zeros(N);Mu=np.zeros(N)
        tt=lambda d:np.arange(int(d*SR))/SR
        lp=lambda x,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),x); hp=lambda x,f:sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
        def put(b,q,t,g=1):
            i=max(0,int(t*SR)); n=min(len(q),N-i)
            if n>0: b[i:i+n]+=q[:n]*g
        def hit(): d=tt(1.1); return np.sin(2*pi*np.cumsum(75*np.exp(-d*4)+36)/SR)*np.exp(-d*4)+lp(R.randn(len(d)),1400)*np.exp(-d*14)*.8
        def wh(): d=tt(.26); return lp(R.randn(len(d)),3500)*np.sin(pi*d/.26)**2
        def tek(p=1): d=tt(.09); return (np.sin(2*pi*620*p*d)*np.exp(-d*70)+hp(R.randn(len(d)),1800)*np.exp(-d*110)*.9+np.sin(2*pi*150*d)*np.exp(-d*40))
        def scr(): d=tt(.9); return sum(np.sin(2*pi*np.cumsum(f*(1+.02*np.sin(d*40)))/SR) for f in(932,988,1319,1397))*np.exp(-d*3.2)*.22
        def bang(): d=tt(.35); return lp(R.randn(len(d)),500)*np.exp(-d*14)*1.6+np.sin(2*pi*90*d)*np.exp(-d*14)
        def splash(): d=tt(.8); return hp(lp(R.randn(len(d)),4500),400)*np.exp(-d*4)*(1+.5*np.sin(d*60))*.7
        def ding(): d=tt(.7); return (np.sin(2*pi*1318*d)+.5*np.sin(2*pi*1975*d))*np.exp(-d*7)*.5
        def horn(): d=tt(1.4); return sum(np.sign(np.sin(2*pi*f*d))*.12 for f in(277,349,415))*np.minimum(d/.05,1)*np.minimum((1.4-d)/.3,1)+lp(R.randn(len(d)),300)*1.2*(d/1.4)
        def drip(): d=tt(.16); return np.sin(2*pi*np.cumsum(900+2600*d)/SR)*np.exp(-d*28)*.5
        bank=dict(hit=hit,tek=tek,scr=scr,bang=bang,splash=splash,ding=ding,horn=horn,drip=drip)
        for i,(t0,fn,cam,sfx) in enumerate(s.shots):
            put(X,wh(),t0-.1,.35)
            for q in sfx.split():
                if q=='run' or q=='teks':
                    t1=s.shots[i+1][0] if i+1<len(s.shots) else s.END; tc=t0; j=0
                    while tc<t1: put(X,tek(.8+.2*(j%2)) if q=='teks' else lp(tek(),700)*1.5,tc,.75 if q=='teks' else .5); tc+=.115 if q=='teks' else .16; j+=1
                else: put(X,bank[q](),t0,dict(hit=.8,scr=.6,ding=.5,horn=.8).get(q,.8))
        for tq,q,g in s.special: put(X,bank[q](),tq,g)
        for k,_,v,_ in s.lines:
            w=wave.open(f'{s.name}_v/{k}.wav'); y=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768; y=np.interp(np.arange(int(len(y)*SR/24000))*24000/SR,np.arange(len(y)),y); y/=abs(y).max()
            if v!=s.mod.N:
                z=np.zeros(len(y)+int(.5*SR)); z[:len(y)]+=y; lo=np.interp(np.arange(len(y))*.8,np.arange(len(y)),y); z[:len(y)]+=lo*.35
                for d,g in((.05,.4),(.11,.3),(.19,.2),(.3,.12)): i=int(d*SR); z[i:i+len(y)]+=y*g
                y=z*.8
            put(V,y,s.T[k])
        t=np.arange(N)/SR; Mu+=np.sin(2*pi*49*t)*.35+np.sin(2*pi*51.9*t)*.3+lp(R.randn(N),200)*.8+np.sin(2*pi*1244*t)*.012*(1+np.sin(2*pi*.3*t))
        bt=.5; j=0     # driving pulse so there is never dead air
        while j*bt<s.END:
            d=tt(.3); k=np.sin(2*pi*np.cumsum(44+80*np.exp(-d*30))/SR)*np.exp(-d*11); put(Mu,k,j*bt,.9)
            if j%2: d=tt(.05); put(Mu,hp(R.randn(len(d)),7000)*np.exp(-d*90),j*bt,.25)
            n=[57,60,64,63][j%4]; d=tt(.45); f=440*2**((n-69)/12); put(Mu,(np.sin(2*pi*f*d)+.4*np.sin(4*pi*f*d))*np.exp(-d*8),j*bt+.25,.16); j+=1
        e=np.convolve(abs(V),np.ones(3000)/3000,'same'); du=1-.55*np.clip(e*12,0,1); o=V+X*.42*(1-.3*np.clip(e*12,0,1))+Mu*.26*du; o=o/abs(o).max()*.92
        with wave.open(s.name+'.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
def main(v,out):
    cmd=sys.argv[1]
    if cmd=='sheet': v.sheet(v.name+'_sheet.jpg',float(sys.argv[2]) if len(sys.argv)>2 else .6); print(v.END,len(v.shots))
    elif cmd=='part': i,n=int(sys.argv[2]),int(sys.argv[3]); v.render(v.n*i//n,v.n*(i+1)//n,i)
    elif cmd=='all':
        n=4; ps=[subprocess.Popen([sys.executable,sys.argv[0],'part',str(i),str(n)]) for i in range(n)]; [p.wait() for p in ps]; v.audio()
        open(v.name+'.txt','w').write(''.join(f"file '{v.name}_{i}.mp4'\n" for i in range(n)))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',v.name+'.txt','-i',v.name+'.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True); print('DONE',out)
