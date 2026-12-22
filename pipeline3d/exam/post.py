import cairocffi as cairo, numpy as np, json, math, sys, subprocess, os, cv2, wave
import soundfile as sf, alib, music as MU
import bpy, re
from mathutils import Vector
sys.path.insert(0,'.')
_a=open('anim.py').read(); exec(_a[_a.index('#HDR'):_a.index('#ENDHDR')])
SHOT_TIMES=[eval(x) for x in re.findall(r'@shot\((.*)\)\n',_a)]
W,H,FPS=1080,1920,30
WORDS=[]
for k in ORDER:
    for w in META[k]['words']: WORDS.append(dict(w=w['w'],t0=LT[k]+w['t0'],t1=LT[k]+w['t1'],bleep=w['bleep'],line=k))
INK=(0.05,0.05,0.07)
def rr(ctx,x,y,w,h,r):
    ctx.new_path(); ctx.arc(x+w-r,y+r,r,-math.pi/2,0); ctx.arc(x+w-r,y+h-r,r,0,math.pi/2); ctx.arc(x+r,y+h-r,r,math.pi/2,math.pi); ctx.arc(x+r,y+r,r,math.pi,1.5*math.pi); ctx.close_path()
def eo(x): x=clamp(x); return 1-(1-x)**3
def font(ctx,size): ctx.select_font_face('Montserrat',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
def bigtext(ctx,s,x,y,size,col=(1,1,1),a=1.0):
    font(ctx,size); te=ctx.text_extents(s); ctx.new_path(); ctx.move_to(x-te[4]/2,y); ctx.text_path(s)
    ctx.set_source_rgba(*INK,a); ctx.set_line_width(size*0.2); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve(); ctx.set_source_rgba(*col,a); ctx.fill()
def hud(ctx,label,value,y,a,col=(1,0.84,0.16)):
    if a<=0.01: return
    font(ctx,32); lw=ctx.text_extents(label)[4]; font(ctx,80); vw=ctx.text_extents(value)[4]; bw=max(lw,vw)+80; bh=165; sc=0.8+0.2*a
    ctx.save(); ctx.translate(540,y); ctx.scale(sc,sc)
    rr(ctx,-bw/2,0,bw,bh,8); ctx.set_source_rgba(0.05,0.08,0.25,0.93*a); ctx.fill_preserve(); ctx.set_source_rgba(0.35,0.75,1,a); ctx.set_line_width(5); ctx.stroke()
    font(ctx,32); ctx.set_source_rgba(0.7,0.9,1,a); ctx.move_to(-lw/2,48); ctx.show_text(label)
    font(ctx,80); ctx.set_source_rgba(*col,a); ctx.move_to(-vw/2,138); ctx.show_text(value); ctx.restore()
HUDS=[(0.4,LT['a1'],"MISSION:","PASS THE FINAL",(1,0.84,0.16)),(LT['a1'],LT['a2'],"PHONE:","BUZZING",(1,0.4,0.35)),
 (LT['a2'],LT['a3'],"THREAT:","MISS GRIMM",(1,0.4,0.35)),(T_HIDE,LT['b1'],"STEALTH:","87%",(0.5,1,0.6)),(LT['b1'],LT['b2'],"STEALTH:","0%",(1,0.35,0.3)),
 (LT['b2'],LT['b3'],"EYES ON YOU:","28",(1,0.84,0.16)),(LT['b3'],LT['b4'],"COVER STORY:","BEATBOX",(1,0.84,0.16)),(LT['b4'],LT['c1'],"VIBE CHECK:","PASSED",(0.5,1,0.6)),
 (LT['c1'],T_KICK,"DANGER:","MAXIMUM",(1,0.35,0.3)),(T_KICK,T_SPLASH,"SHOE SPEED:",None,(0.5,1,0.6)),(T_SPLASH,LT['d1'],"ACCURACY:","100%",(0.5,1,0.6)),
 (LT['d2'],LT['d3'],"PLOT TWIST:","LOADING...",(1,0.84,0.16)),(LT['d3'],LT['e1'],"GUILTY:","MISS GRIMM",(1,0.35,0.3)),(LT['e1']+0.3,LT['e2'],"STATUS:","LEGEND",(1,0.84,0.16)),(FR('e2',0.3),END,"TEST SCORE:","0%",(1,0.35,0.3))]
def overlay(t):
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(surf)
    for t0,t1,l,v,c in HUDS:
        if t0<=t<t1:
            if v is None: v=f"{int(min(1,(t-T_KICK)/0.8)*97)} MPH"
            hud(ctx,l,v,170,eo((t-t0)/0.18),c)
    if T_KICK+0.3<=t<T_SPLASH:
        a=0.6+0.4*math.sin(t*6); font(ctx,40); ctx.set_source_rgba(1,1,1,a); ctx.move_to(70,1700); ctx.show_text("SLOW-MO"); ctx.arc(50,1688,12,0,2*math.pi); ctx.set_source_rgba(1,0.2,0.2,a); ctx.fill()
    for i,w in enumerate(WORDS):
        nxt=WORDS[i+1]['t0'] if i+1<len(WORDS) and WORDS[i+1]['line']==w['line'] else w['t1']+0.1
        if w['t0']<=t<nxt:
            s=w['w'].strip('.,?!').upper()
            if w['bleep']: s='D*MN'
            age=t-w['t0']; sc=1+0.18*max(0,1-age/0.1); sz=100 if len(s)<10 else int(100*10/len(s))
            ctx.save(); ctx.translate(540,1330); ctx.scale(sc,sc); bigtext(ctx,s,0,0,sz,(1,0.35,0.3) if w['bleep'] else (1,1,1)); ctx.restore(); break
    ctx.set_source_rgba(0.6,0.85,1,0.85); ctx.set_line_width(5)
    for x,y,dx,dy in ((40,60,1,1),(W-40,60,-1,1),(40,H-60,1,-1),(W-40,H-60,-1,-1)):
        ctx.new_path(); ctx.move_to(x,y+dy*80); ctx.line_to(x,y); ctx.line_to(x+dx*80,y); ctx.stroke()
    font(ctx,24); s='@actuallyhappened'; te=ctx.text_extents(s); ctx.set_source_rgba(1,1,1,0.5); ctx.move_to(540-te[4]/2,1840); ctx.show_text(s)
    a=np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4).astype(np.float32)
    return a[:,:,:3], a[:,:,3:4]/255.0
def ink(img):
    # extra cartoon outline from color edges
    sm=cv2.resize(img,(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float32)
    lab=cv2.cvtColor(sm.astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
    gx=cv2.Sobel(lab,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(lab,cv2.CV_32F,0,1,ksize=3); g=np.sqrt((gx**2+gy**2).sum(2))
    e=np.clip((g-60)/60,0,1); e=cv2.resize(e,(W,H)); e=cv2.GaussianBlur(e,(0,0),0.8)
    return (img*(1-0.85*e[:,:,None])).astype(np.uint8)
VIG=None
def frame(fi):
    global VIG
    t=fi/FPS; img=cv2.imread('frames/%05d.png'%min(fi,int(END*30)-1))
    img=ink(img)
    # saturation pop
    hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV).astype(np.float32); hsv[:,:,1]=np.clip(hsv[:,:,1]*1.2,0,255); img=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
    if VIG is None:
        yy,xx=np.mgrid[0:H,0:W]; d=((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.8))**2; VIG=np.clip((1-0.15*d)*1.08,0.7,1.08).astype(np.float32)[:,:,None]
    img=(img*VIG)
    if T_SPLASH<=t<T_SPLASH+0.08 or T_RED<=t<T_RED+0.06: img=img*0.5+127
    rgb=img[:,:,::-1]; o,a=overlay(t); o=o[:,:,[2,1,0]]
    out=rgb*(1-a)+o*a
    return np.clip(out,0,255).astype(np.uint8)
SR=alib.SR
def build_audio():
    N=int(END*SR); sp=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); P=MU.place; tt=MU.tt; R_=np.random.RandomState(5)
    def noise(d): return R_.randn(int(d*SR))
    for k in ORDER:
        w,sr=sf.read(f'{k}.wav'); w=w.astype(np.float64); n=int(len(w)/sr*SR); x=np.interp(np.arange(n)/SR,np.arange(len(w))/sr,w); x=MU.hp(x,80); x=x/max(abs(x).max(),1e-6)*0.95; i=int(LT[k]*SR); sp[i:i+n]+=x[:max(0,min(n,N-i))]
    for w in WORDS:
        if w['bleep']: q=tt(w['t1']-w['t0']); P(sp,np.sin(2*np.pi*1000*q)*0.45,w['t0'])
    for t0 in SHOT_TIMES[1:]: P(fx,alib.whoosh(0.2),t0-0.06,0.1)
    for k in range(int(LT['a1'])): P(fx,alib.tick(2200),0.5+k,0.25)
    def buzz(d):
        q=tt(d); return np.sign(np.sin(2*np.pi*150*q))*(np.sin(2*np.pi*3*q)>-0.3)*0.25
    P(fx,MU.lp(buzz(T_HIDE+0.9-LT['a1']),900),LT['a1'],0.5)
    def ring(d):
        q=tt(d); g=((q%0.5)<0.32).astype(float)*np.exp(-(q%0.5)*3); f=np.where((q%2)<1,233,277)
        x=sum(np.sign(np.sin(2*np.pi*np.cumsum(f*m)/SR)) for m in (1,1.005,1.5,2.0))/4
        return x*g*0.35
    P(fx,ring(T_KICK-T_RING),T_RING,0.9)
    P(fx,MU.lp(ring(T_SPLASH-T_KICK),2500),T_KICK,0.7)
    P(fx,MU.lp(ring(LT['d2']-T_SPLASH),500),T_SPLASH,0.6)
    P(fx,MU.lp(ring(LT['e1']-LT['d2']),3500),LT['d2'],0.8)
    # beatbox (mouth drums)
    b=60/100; tb=LT['b3']
    while tb<LT['c1']:
        for j,(kind,off) in enumerate((('k',0),('h',0.5),('s',1),('h',1.5),('k',1.75))):
            tt0=tb+off*b/2
            if kind=='k': q=tt(0.15); P(fx,np.sin(2*np.pi*np.cumsum(140-80*q/0.15)/SR)*np.exp(-q*25)*0.7,tt0)
            elif kind=='s': P(fx,MU.hp(noise(0.12),1500)*np.exp(-tt(0.12)*30)*0.5,tt0)
            else: P(fx,MU.hp(noise(0.05),5000)*np.exp(-tt(0.05)*60)*0.35,tt0)
        tb+=b
    t=LT['c1']
    while t<FR('c2',0.3): P(fx,alib.impact(),t,0.25); t+=0.55
    P(fx,alib.whoosh(0.6),T_KICK,0.7)
    dd=T_SPLASH-T_KICK; q=tt(dd)
    for f0 in (110,138.6,164.8): P(mus,np.sin(2*np.pi*f0*q)*0.05*np.minimum(q,1),T_KICK)
    qs=tt(0.8); P(fx,MU.lp(noise(0.8),2500)*np.exp(-qs*5)*0.9,T_SPLASH); P(fx,alib.impact(),T_SPLASH,0.5)
    for k in range(10): qb=tt(0.08); P(fx,np.sin(2*np.pi*np.cumsum(500+900*qb/0.08)/SR)*np.exp(-qb*30)*0.2,T_SPLASH+0.6+k*0.27)
    for k in range(5): qd=tt(0.1); P(fx,np.sin(2*np.pi*np.cumsum(1200-500*qd/0.1)/SR)*np.exp(-qd*40)*0.25,LT['d1']+0.4+k*0.45)
    q=tt(0.5); P(fx,np.sin(2*np.pi*np.cumsum(1300-1100*q/0.5)/SR)*0.25*np.exp(-q*3),T_RED)
    da=LT['e2']-LT['e1']; q=tt(da); P(fx,MU.hp(noise(da),1200)*0.4*np.minimum(q*3,1)*(0.7+0.3*np.sin(q*31))*np.minimum((da-q)/0.6,1),LT['e1'])
    P(fx,alib.impact(),LT['e1'],0.6)
    prog=[45,45,48,43]
    def groove(t0,t1):
        b=60/124; tb=t0; k=0
        while tb<t1:
            if k%2==0: P(mus,alib.kick(),tb,0.5)
            if k%4==2: P(mus,alib.clap(),tb,0.25)
            P(mus,alib.hat(),tb+b/2,0.12)
            root=prog[(k//8)%4]; P(mus,alib.bass(MU.nf(root),b*0.85),tb,0.4)
            if k%2==1: P(mus,alib.pluck(MU.nf(root+24+[0,7,10,12][(k//2)%4]),10,0.25),tb,0.2)
            tb+=b; k+=1
    groove(0.3,LT['a2']); groove(LT['b4'],LT['c1']+0.5); groove(LT['e1'],LT['e2'])
    for k,f0 in enumerate((392,370,349,330)):
        q=tt(0.45 if k<3 else 1.0); P(fx,np.sign(np.sin(2*np.pi*f0*q*(1+0.01*np.sin(q*30))))*0.12*np.exp(-q*1.5),FR('e2',0.35)+k*0.45)
    for k in range(8): qq=tt(0.12); P(fx,np.sin(2*np.pi*4300*qq)*(np.sin(2*np.pi*28*qq)>0)*np.exp(-qq*12)*0.06,FR('e2',0.6)+k*0.33)
    env=np.convolve(np.abs(sp),np.ones(2205)/2205,'same'); duck=1-0.55*np.clip(env/0.05,0,1); duck=np.convolve(duck,np.ones(2000)/2000,'same')
    L=sp+mus*0.5*duck+fx*0.85
    f=np.ones(N); fo=int(0.5*SR); f[-fo:]=np.linspace(1,0,fo); L*=f
    pk=max(abs(L).max(),1e-6); L=np.tanh(L/pk*1.3)/np.tanh(1.3)*0.95
    pcm=(np.stack([L,L],1)*32767).astype('<i2')
    with wave.open('audio_raw.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','audio_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','44100','audio.wav'],check=True)
if __name__=="__main__":
    if sys.argv[1]=='prev':
        ts=[float(x) for x in sys.argv[2:]]; ims=[cv2.resize(frame(int(x*FPS)),(270,480),interpolation=cv2.INTER_AREA) for x in ts]
        cv2.imwrite('pprev.jpg',np.hstack(ims)[:,:,::-1]); print('ok')
    else:
        build_audio()
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','audio.wav','-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out.tmp.mp4'],stdin=subprocess.PIPE)
        for fi in range(int(END*FPS)): p.stdin.write(np.ascontiguousarray(frame(fi)).tobytes())
        p.stdin.close(); rc=p.wait()
        if rc==0: os.rename('out.tmp.mp4','Phone_In_Final_Exam.mp4'); print('rendered')
