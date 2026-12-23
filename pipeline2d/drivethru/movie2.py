import sys, json, math, os, subprocess, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/dt'); os.chdir('/home/claude/dt')
from env2 import *
import cv2
from script import LINES
FPS=30
META=json.load(open('meta.json')); ORDER=[k for k,_,_ in LINES]; VOICE={k:v for k,_,v in LINES}
GAP={k:0.42 for k in ORDER}; GAP.update({'h1':0.15,'c1':1.7,'d2':0.6,'d3':0.9,'e4':0.9,'f1':1.2,'f3':2.0})
LT={}; cur=0
for k in ORDER: cur+=GAP[k]; LT[k]=cur; cur+=META[k]['dur']
END=cur+2.8
def D(k): return META[k]['dur']
def FR(k,f): return LT[k]+D(k)*f
def clamp(x,a=0,b=1): return min(max(x,a),b)
def sm(x): x=clamp(x); return x*x*(3-2*x)
# talk envelopes
ENV={}
for k in ORDER:
    y,sr=sf.read(k+'.wav'); n=int(len(y)/sr*FPS)+1; e=np.array([np.sqrt(np.mean(y[int(i*sr/FPS):int((i+1)*sr/FPS)]**2)+1e-9) for i in range(n)]); ENV[k]=np.clip(e/ (e.max()+1e-9)*1.6,0,1)
def talk(t,voice):
    for k in ORDER:
        if VOICE[k]==voice and LT[k]<=t<LT[k]+D(k):
            i=int((t-LT[k])*FPS); return float(ENV[k][min(i,len(ENV[k])-1)])
    return 0.0
def bt(t): return talk(t,'am_puck')
def blink(t,seed=0):
    p=(t+seed*1.7)%3.3; return 1.0 if p<0.1 else 0.0
SHOTS=[]
def shot(t0,zoom=(1.0,1.05),center=(540,960),blur=2.2):
    def d(f): SHOTS.append((t0,f,zoom,center,blur)); return f
    return d
def bob(t,amp=6): return amp*math.sin(t*2.3)
def char(c,P,x,y,s,kw,bkw=None,t=0):
    yy=y+bob(t)+4*kw.get('talk',0)
    body(c,x,yy+0.85*150*s,s,P,**(bkw or {})); head(c,x,yy,s,P,**kw)
def boyc(c,t,kw,bkw=None,x=540,y=760,s=1.9): char(c,BOY,x,y,s,kw,bkw,t)
def youc(c,t,kw,bkw=None,x=540,y=760,s=1.9): char(c,YOU,x,y,s,kw,bkw,t)
def two(bg,fg,t,bk,yk,bb=None,yb=None):
    bg_interior(bg,t); char(fg,YOU,280,800,1.3,yk,yb,t+1); char(fg,BOY,800,800,1.3,bk,bb,t); fg_dash(fg,t)
def lane_fg(c,t,bk,lean=1.0,labels=True,can_lid=0.0,rac=None,honk=0.0,arm=None):
    speaker(c,940,1500,0.7)
    car_side(c,330,1600,0.72)
    hx=440+70*lean; hy=1290+bob(t,4)
    c.save(); c.rectangle(280,0,290,1376); c.clip()
    c.save(); c.translate(hx,hy); c.rotate(0.45*lean); body(c,0,0.85*150*0.42,0.42,BOY,arms=arm or ((0.06,0.06),(1.3+0.6*lean,0.3))); c.restore(); c.restore()
    head(c,hx,hy,0.42,BOY,**bk)
    trash_can(c,650,1730,0.6,label=labels,lid=can_lid)
    if rac is not None: raccoon(c,650,1730-0.6*470+rac[0],0.42,talk=rac[1])
    if honk>0: glow(c,0,1500,300,(1,0.95,0.6),0.5*honk)
@shot(0,(1.12,1.04),(540,1050))
def _(bg,fg,t,lt): two(bg,fg,t,dict(mouth='sad',lid=0.55,blink=blink(t,1),look=(-0.3,0.3)),dict(mouth='sad',lid=0.5,blink=blink(t),look=(0.3,0.3)))
@shot(FR('h1',0.55),(1.0,1.08),(540,900))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='sad',lid=0.55,blink=blink(t),look=(0,0.4),brow=0.6),dict(belt=True))
@shot(LT['a1'])
def _(bg,fg,t,lt):
    hold_ang[0]=t*14; bg_door(bg,t); boyc(fg,t,dict(mouth='smirk',lid=0.4,blink=blink(t),look=(0.4,-0.3)),dict(arms=((0.06,0.06),(2.6,0.5)),hold='keys',belt=True))
@shot(LT['a2'],(1.0,1.12),(540,880))
def _(bg,fg,t,lt):
    hold_ang[0]=t*14; bg_door(bg,t); boyc(fg,t,dict(mouth='smirk',lid=0.35,talk=bt(t)),dict(arms=((0.06,0.06),(2.6,0.5)),hold='keys',belt=True))
@shot(LT['a3'],(1.0,1.04),(540,960),0)
def _(bg,fg,t,lt): bg_street(bg,t)
@shot(FR('a3',0.55),(1.45,1.6),(900,900),0)
def _(bg,fg,t,lt): bg_street(bg,t)
@shot(LT['b1'],(1.25,1.15),(540,1150),0)
def _(bg,fg,t,lt): bg_lane(bg,t); lane_fg(fg,t,dict(mouth='smirk',lid=0.4,look=(1,0)),lean=sm(lt/1.2),labels=False)
@shot(LT['b2'],(1.0,1.08),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='flat',lid=0.45,talk=bt(t),look=(1,0.1),turn=0.25,brow=0.3),dict(arms=((0.06,0.06),(1.9,1.0)),belt=True))
@shot(LT['b3'],(1.0,1.05),(540,960),0)
def _(bg,fg,t,lt): bg_menu(bg,t)
@shot(FR('b3',0.4),(1.08,1.0),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='flat',lid=0.45,talk=bt(t),look=(1,-0.2),turn=0.3),dict(arms=((0.06,0.06),(2.3,0.4)),belt=True))
@shot(LT['b4'],(2.3,2.45),(540,860),0)
def _(bg,fg,t,lt): bg_wall(bg,t); trash_can(fg,540,1850,2.3,label=False)
@shot(LT['c1'],(1.0,1.1),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='o' if bt(t)>0.1 else 'flat',lid=0.4,talk=bt(t),look=(1,0),turn=0.35,brow=0.5),dict(arms=((0.06,0.06),(1.6,0.2)),belt=True))
@shot(LT['c2'],(2.1,2.1),(540,860),0)
def _(bg,fg,t,lt):
    kn=1.0 if (0.3<lt<0.5 or 0.75<lt<0.95) else 0.0
    bg_wall(bg,t); trash_can(fg,540+6*kn*math.sin(t*90),1850,2.3,label=False)
    ell(fg,690-50*kn,930,42,38); fill_ol(fg,BOY['skin'],lw=7)
@shot(LT['c3'],(1.0,1.05),(540,1000))
def _(bg,fg,t,lt): two(bg,fg,t,dict(mouth='flat',lid=0.45,talk=bt(t),look=(-1,0),turn=-0.3,brow=-0.8),dict(mouth='flat',lid=0.6,blink=blink(t),look=(0.6,0)),bb=dict(arms=((0.06,0.06),(1.3,1.2))))
@shot(LT['c4'],(1.1,1.2),(540,880))
def _(bg,fg,t,lt):
    bg_door(bg,t); fg.save(); fg.translate(9*math.sin(t*60),7*math.cos(t*47)); boyc(fg,t,dict(mouth='yell',lid=0.12,talk=bt(t),look=(1,0),turn=0.35,brow=-1.4),dict(arms=((0.06,0.06),(2.8,0.3)),belt=True)); fg.restore()
@shot(LT['d1'],(1.0,1.15),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); youc(fg,t,dict(mouth='flat',lid=0.55*(1-sm(lt/1.0)),look=(1,0.3*sm(lt)),turn=0.3,brow=0.8*sm(lt)),dict(belt=True))
@shot(LT['d2'],(2.4,1.0),(620,1480),0)
def _(bg,fg,t,lt): bg_lane(bg,t); lane_fg(fg,t,dict(mouth='yell',lid=0.2,talk=0.5+0.3*math.sin(t*12),look=(1,0.3)),lean=1.0,labels=True)
@shot(LT['d3'],(1.0,1.06),(540,960),0)
def _(bg,fg,t,lt): bg_wall(bg,t); speaker(fg,520,1880,1.7)
@shot(LT['d4'],(1.6,1.75),(540,760),0)
def _(bg,fg,t,lt): mirror_scene(bg,t,honk=1.0 if (lt%0.7)<0.35 else 0.0)
E1=[LT['e1']+D('e1')*f for f in (0,0.18,0.33,0.52,0.67)]
@shot(E1[0],(1.0,1.04),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='flat',lid=0.45,look=(1,0.3),turn=0.4),dict(belt=True))
@shot(E1[1],(1.0,1.0),(540,960),0)
def _(bg,fg,t,lt): bg_wall(bg,t); trash_can(fg,540,1850,2.3,label=True)
@shot(E1[2],(1.0,1.04),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='flat',lid=0.45,look=(-1,-0.1),turn=-0.4),dict(belt=True))
@shot(E1[3],(1.0,1.0),(540,960),0)
def _(bg,fg,t,lt): bg_wall(bg,t); speaker(fg,520,1880,1.7)
@shot(E1[4],(1.0,1.1),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='flat',lid=0.62,look=(1,0.3),turn=0.4,brow=0.4),dict(belt=True))
@shot(LT['e2'],(1.0,1.08),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t); boyc(fg,t,dict(mouth='smirk',lid=0.5,talk=bt(t),look=(1,0.2),turn=0.4,brow=0.7),dict(arms=((0.06,0.06),(0.5,2.3)),belt=True))
@shot(LT['e3'],(1.0,1.06),(540,960),0)
def _(bg,fg,t,lt): bg_wall(bg,t); speaker(fg,520,1880,1.7)
@shot(LT['e4'],(1.08,1.0),(540,960),0)
def _(bg,fg,t,lt): bg_wall(bg,t); speaker(fg,520,1880,1.7,talk=talk(t,'af_sarah'))
@shot(LT['e4']+D('e4')+0.15,(1.0,1.04),(540,960),0)
def _(bg,fg,t,lt): bg_street(bg,t,lights_on=0.0 if (lt>0.35 or 0.12<lt<0.2) else 1.0)
@shot(LT['f1'],(1.0,1.12),(540,880))
def _(bg,fg,t,lt): bg_door(bg,t,sign_on=0.0); boyc(fg,t,dict(mouth='sad',lid=0.55,look=(1.0*sm(lt/1.2),0.4),turn=0.4*sm(lt/1.2),brow=0.9),dict(belt=True))
@shot(LT['f2'],(1.15,1.25),(540,860))
def _(bg,fg,t,lt): bg_door(bg,t,sign_on=0.0); boyc(fg,t,dict(mouth='flat',lid=0.5,talk=bt(t),look=(1,0.3),turn=0.4,brow=0.9),dict(arms=((0.06,0.06),(1.6,0.3)),belt=True))
@shot(LT['f2']+D('f2')+0.1,(1.0,1.05),(540,960),0)
def _(bg,fg,t,lt):
    up=sm((lt-0.5)/0.5); bg_wall(bg,t,sign_on=0.0); trash_can(fg,540,1850,2.3,label=True,lid=up); raccoon(fg,540,1850-2.3*470+350*(1-up),1.25,talk=0.0)
@shot(LT['f3'],(1.7,1.6),(560,1320),0)
def _(bg,fg,t,lt): bg_lane(bg,t,sign_on=0.0); lane_fg(fg,t,dict(mouth='o',lid=0.1,look=(1,0.3),brow=0.8),labels=True,can_lid=1.0,rac=(0,0.4*abs(math.sin(t*6))))
STICK=[(LT['h1']+0.6,LT['a1'],'q',900,330,0.9,0.2),(LT['a1']+0.3,LT['a2'],'key',860,330,0.9,-0.3),(FR('b2',0.6),LT['b3'],'nugget',880,330,1.0,0.4),(FR('b3',0.5),LT['b4'],'heart',880,330,0.9,0.2),
 (LT['b4']+0.3,LT['c1'],'zzz',880,330,0.9,0),(LT['c1'],LT['c2'],'q',880,330,0.9,0.2),(LT['c2']+0.3,LT['c3'],'knock',740,420,1.0,-0.15),(LT['c3'],LT['c4'],'fire',540,330,0.9,0.1),(LT['c4'],LT['d1'],'!',880,330,1.0,0.1),
 (LT['d1']+0.3,LT['d2'],'sweat',880,560,0.9,0),(LT['d4'],LT['e1'],'honk',540,420,1.2,-0.1),(LT['e2']+0.4,LT['e3'],'heart',880,330,1.0,-0.2),(LT['f2'],LT['f2']+D('f2')+0.1,'q',880,330,0.9,0.2),(LT['f3'],END,'nugget',820,420,1.1,0.3)]
def stickers(c,t):
    for a,b,k,x,y,s,r in STICK:
        if a<=t<b:
            u=(t-a); sc=s*(min(1,u/0.12)*(1+0.25*math.exp(-u*8)*math.sin(u*30)))
            sticker(c,k,x,y+6*math.sin(t*3),sc,r+0.05*math.sin(t*2.5))
def shot_at(t):
    cur=SHOTS[0]
    for s in SHOTS:
        if t>=s[0]: cur=s
    nxt=[s[0] for s in SHOTS if s[0]>cur[0]]; t1=nxt[0] if nxt else END
    return cur,t1
KEY={'starving','keys','closed','drive','professional','nuggets','fries','smoothie','silence','hello','knocks','disrespectful','know','notice','trash','can','speaker','honking','listener','talks','sorry','open','tag'}
WORDS=[]
for k in ORDER:
    for w in META[k]['words']: WORDS.append((LT[k]+w['t0'],LT[k]+w['t1'],w['w'],w['bleep']))
def caption(ctx,t):
    for a,b,w,bl in WORDS:
        if a<=t<b+0.05:
            s='D*MN' if bl else ''.join(ch for ch in w.upper() if ch.isalnum() or ch in "'?!")
            if not s: return
            u=clamp((t-a)/0.08); sc=0.85+0.15*u
            plain=s.lower().strip("?!'")
            col=C(255,214,64) if (plain in KEY or bl) else (1,1,1,1)
            if bl: col=C(255,80,80)
            ctx.save(); ctx.translate(540,1420); ctx.scale(sc,sc); text(ctx,s,0,0,100,col=col,stroke=OL,sw=20); ctx.restore(); return
VIG=None; GR=np.random.RandomState(1).randint(-9,9,(H,W,1)).astype(np.int16)
def frame(t):
    global VIG
    (t0,f,zoom,center,blur),t1=shot_at(t); u=clamp((t-t0)/max(0.01,t1-t0)); z=zoom[0]+(zoom[1]-zoom[0])*sm(u)
    sb=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); sf_=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); b=cairo.Context(sb); fg=cairo.Context(sf_)
    for c in (b,fg): c.translate(540,960); c.scale(z,z); c.translate(-center[0],-center[1])
    f(b,fg,t,t-t0); sf_.flush(); sb.flush()
    A=np.ndarray((H,W,4),np.uint8,sb.get_data()).copy(); F=np.ndarray((H,W,4),np.uint8,sf_.get_data())
    if blur>0: A=cv2.GaussianBlur(A,(0,0),blur)
    al=F[:,:,3:4].astype(np.float32)/255; img=A[:,:,:3].astype(np.float32)*(1-al)+F[:,:,:3].astype(np.float32)
    if VIG is None:
        yy,xx=np.mgrid[0:H,0:W]; d=((xx-W/2)/(W*0.7))**2+((yy-H/2)/(H*0.75))**2; VIG=np.clip(1.06-0.32*d,0.55,1.06).astype(np.float32)[:,:,None]
    img=img*VIG; img[:,:,0]*=1.04
    out=np.clip(img.astype(np.int16)+GR,0,255).astype(np.uint8)
    o=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); arr=np.ndarray((H,W,4),np.uint8,o.get_data()); arr[:,:,:3]=out; arr[:,:,3]=255; o.mark_dirty()
    ctx=cairo.Context(o); stickers(ctx,t); caption(ctx,t)
    text(ctx,'@actuallyhappened',540,1850,30,col=(1,1,1,0.45))
    return o
def build_audio():
    import alib, music as MU
    SR=alib.SR; N=int(END*SR); sp=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); P=MU.place; tt=MU.tt; R=np.random.RandomState(4)
    def noise(d): return R.randn(int(d*SR))
    for k in ORDER:
        y,sr=sf.read(k+'.wav')
        if sr!=SR:
            import scipy.signal as ss; y=ss.resample_poly(y,SR,sr)
        P(sp,y,LT[k],1.0)
        for w in META[k]['words']:
            if w['bleep']: q=tt(w['t1']-w['t0']); P(sp,np.sin(2*np.pi*1000*q)*0.3,LT[k]+w['t0'])
    for s in SHOTS[1:]: P(fx,alib.whoosh(0.18),s[0]-0.05,0.07)
    # stomach growl
    q=tt(1.2); P(fx,MU.lp(np.sin(2*np.pi*np.cumsum(70+30*np.sin(q*9))/SR)*np.sin(q*np.pi/1.2)*0.5+noise(1.2)*0.05,400),0.4,0.8)
    for k in range(10): P(fx,MU.hp(noise(0.04),4000)*np.exp(-tt(0.04)*50)*0.25,LT['a1']+0.15+k*0.17)
    q=tt(D('b1')); P(fx,MU.lp(np.sign(np.sin(2*np.pi*90*q))*0.08,700),LT['b1'])
    for k in range(int(GAP['c1']/0.45)+3):
        q=tt(0.12); P(fx,np.sin(2*np.pi*4300*q)*(np.sin(2*np.pi*28*q)>0)*np.exp(-q*12)*0.08,LT['b4']+D('b4')+k*0.4)
    for off in (0.35,0.8):
        q=tt(0.12); P(fx,MU.lp(noise(0.12),900)*np.exp(-q*35)*0.9,LT['c2']+off)
    q=tt(0.5); P(fx,MU.hp(noise(0.5),800)*np.exp(-q*6)*0.3*np.sin(2*np.pi*12*q),LT['d2']-0.05)  # record scratch
    for k in range(6):
        if (k*0.7)<D('d4')+0.3:
            q=tt(0.35); h=sum(np.sign(np.sin(2*np.pi*f*q)) for f in (350,440))*0.12*np.minimum(q*30,1); P(fx,MU.lp(h,2500),LT['d4']+k*0.7)
    q=tt(0.4); P(fx,MU.lp(noise(0.4),300)*0.3*np.exp(-q*4),LT['e4']+D('e4')+0.5)
    q=tt(0.25); P(fx,np.sin(2*np.pi*np.cumsum(900+900*q/0.25)/SR)*0.25*np.exp(-q*5),LT['f2']+D('f2')+0.6)
    # lofi music bed
    prog=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]; b=60/82; tb=0.0; k=0
    stop=[(LT['b4'],LT['c1']),(LT['d2']-0.05,LT['d2']+0.8),(LT['e4'],LT['f1'])]
    while tb<END-1:
        if not any(a<=tb<c for a,c in stop):
            if k%2==0: P(mus,alib.kick(),tb,0.35)
            if k%4==2: P(mus,alib.clap(),tb,0.18)
            P(mus,alib.hat(),tb+b/2,0.07)
            ch=prog[(k//4)%4]
            if k%4==0:
                for n in ch: q=tt(b*4); P(mus,np.sin(2*np.pi*MU.nf(n)*q)*np.exp(-q*0.6)*0.06+np.sin(2*np.pi*MU.nf(n)*2.003*q)*np.exp(-q*1.5)*0.02,tb)
                P(mus,alib.bass(MU.nf(ch[0]-12),b*3.5),tb,0.25)
        tb+=b; k+=1
    env=np.ones(N); vs=np.abs(sp);
    sm_=np.convolve(vs,np.ones(int(0.15*SR))/int(0.15*SR),'same'); env=1-0.6*np.clip(sm_*8,0,1)
    mix=sp*1.0+fx*0.8+mus*0.7*env
    mix=mix/ (np.abs(mix).max()+1e-9)*0.9
    sf.write('audio_raw.wav',mix,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i','audio_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','audio.wav'],check=True)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='prev':
        import cv2
        ts=[float(x) for x in sys.argv[2:]]; ims=[]
        for t in ts:
            s=frame(t); a=np.ndarray((H,W,4),np.uint8,s.get_data()); ims.append(cv2.resize(a[:,:,:3].copy(),(270,480)))
        cv2.imwrite('prev.jpg',np.hstack(ims)); print('ok')
    else:
        build_audio()
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-','-i','audio.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(int(END*FPS)):
            s=frame(i/FPS); p.stdin.write(bytes(s.get_data()))
        p.stdin.close(); p.wait(); os.rename('tmp.mp4','Drive_Thru_Trash_Can_v2.mp4'); print('rendered',END)
