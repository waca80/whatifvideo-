import sys, os, json, math, subprocess, numpy as np, soundfile as sf, cv2
os.chdir('/home/claude/hood'); sys.path.insert(0,'/home/claude/hood'); sys.path.append('/home/claude/dt')
import cairocffi as cairo
_a=open('anim.py').read(); exec(_a[_a.index('#HDR'):_a.index('#ENDHDR')])
W,H=1080,1920; FPS=30
def C(r,g,b,a=1): return (r/255,g/255,b/255,a)
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def font(c,size,bold=True,f='Montserrat'):
    c.select_font_face(f,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def tx(c,s,x,y,size,col=(1,1,1,1),bold=True,anchor='l',stroke=None,sw=0,f='Montserrat'):
    font(c,size,bold,f); e=c.text_extents(s)
    xx={'l':x-e[0],'c':x-e[2]/2-e[0],'r':x-e[2]-e[0]}[anchor]
    c.move_to(xx,y); c.text_path(s)
    if stroke: c.set_source_rgba(*stroke); c.set_line_width(sw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col); c.fill(); return e[2]
BG=C(10,13,24)
def statusbar(c,col=(1,1,1,1)):
    tx(c,'6:45',70,80,40,col); rr(c,930,52,70,34,8); c.set_source_rgba(*col); c.set_line_width(4); c.stroke(); rr(c,936,58,46,22,5); c.fill()
    for k in range(4): c.rectangle(820+k*18,82-k*9,12,k*9+8); c.fill()
def avatar(c,x,y,r,letter,col):
    c.arc(x,y,r,0,2*math.pi); c.set_source_rgba(*col); c.fill(); tx(c,letter,x,y+r*0.38,r*1.05,anchor='c')
def chat_header(c,name,sub=None,group=False):
    c.rectangle(0,0,W,300); c.set_source_rgba(*C(18,20,32)); c.fill()
    statusbar(c); tx(c,'<',50,215,70,C(10,132,255))
    if group:
        for k,(l,co) in enumerate((('M',C(230,150,40)),('J',C(90,170,90)),('Y',C(80,120,220)))): avatar(c,480+k*60,180,44,l,co)
    else: avatar(c,540,175,50,name[0],C(230,150,40))
    tx(c,name,540,270,36,C(230,230,240),anchor='c')
    c.move_to(0,300); c.line_to(W,300); c.set_source_rgba(1,1,1,0.08); c.set_line_width(2); c.stroke()
def inputbar(c):
    rr(c,40,1760,1000,90,45); c.set_source_rgba(1,1,1,0.12); c.set_line_width(3); c.stroke(); tx(c,'Message',90,1818,38,C(120,125,140),bold=False)
def wrap(c,s,size,maxw):
    font(c,size,False); words=s.split(); lines=[]; cur=''
    for w in words:
        tst=(cur+' '+w).strip()
        if c.text_extents(tst)[2]>maxw and cur: lines.append(cur); cur=w
        else: cur=tst
    lines.append(cur); return lines
def bubble(c,s,y,me,pop=1.0,size=54):
    lines=wrap(c,s,size,620); font(c,size,False)
    w=max(c.text_extents(l)[2] for l in lines)+70; h=len(lines)*70+44
    x=W-50-w if me else 50
    c.save(); cx=x+(w if me else 0); c.translate(cx,y+h); sc=0.6+0.4*pop; c.scale(sc,sc); c.translate(-cx,-(y+h))
    rr(c,x,y,w,h,40); c.set_source_rgba(*(C(10,132,255) if me else C(44,44,50))); c.fill()
    for i,l in enumerate(lines): tx(c,l,x+35,y+70+i*70,size,bold=False)
    c.restore(); return h
def typing(c,y,t):
    rr(c,50,y,170,96,48); c.set_source_rgba(*C(44,44,50)); c.fill()
    for k in range(3):
        a=0.4+0.6*max(0,math.sin(t*8-k*0.8)); c.arc(95+k*40,y+48,11,0,2*math.pi); c.set_source_rgba(1,1,1,a); c.fill()
def note(c,s,y):
    tx(c,s,540,y,38,C(150,155,170),bold=True,anchor='c')
def chat(c,msgs,t,since,name='Marcus',group=False):
    c.set_source_rgba(*BG); c.paint(); chat_header(c,name,group=group); inputbar(c)
    y=360
    for i,m in enumerate(msgs):
        kind,txt,ap=m
        if t<ap: continue
        if kind=='note': note(c,txt,y+40); y+=90; continue
        if kind=='typing':
            typing(c,y,t); y+=120; continue
        if kind=='read': tx(c,txt,W-60,y+8,32,C(140,145,160),bold=False,anchor='r'); y+=50; continue
        pop=min(1,(t-ap)/0.15) if t-ap<0.3 else 1
        if kind=='who': tx(c,txt,70,y+24,32,C(160,160,175),bold=False); y+=42; continue
        h=bubble(c,txt,y,kind=='me',pop); y+=h+22
def payapp(c,t,state,lt):
    c.set_source_rgba(*C(245,247,250)); c.paint()
    c.rectangle(0,0,W,520); c.set_source_rgba(*C(20,190,110)); c.fill(); statusbar(c)
    tx(c,'PayUp',540,200,64,anchor='c')
    avatar(c,540,400,90,'M',C(230,150,40)); tx(c,'Marcus W.',540,600,52,C(30,30,40),anchor='c'); tx(c,'@marcus-w-23',540,650,32,C(120,120,130),bold=False,anchor='c')
    if state=='gas':
        tx(c,'Marcus requested',540,800,48,C(60,60,70),anchor='c',bold=False)
        tx(c,'$5.00',540,940,170,C(30,30,40),anchor='c'); tx(c,'for: gas',540,1020,48,C(90,90,100),anchor='c',bold=False)
        for k,(lab,col) in enumerate((('Decline',C(220,60,60)),('Pay',C(20,190,110)))):
            rr(c,120+k*440,1400,400,130,65); c.set_source_rgba(*col); c.fill(); tx(c,lab,320+k*440,1485,52,anchor='c')
        u=min(1,lt/0.3); c.save(); c.translate(0,-200*(1-u))
        rr(c,40,40,1000,190,40); c.set_source_rgba(1,1,1,0.97); c.fill_preserve(); c.set_source_rgba(0,0,0,0.08); c.set_line_width(3); c.stroke()
        rr(c,80,80,90,90,22); c.set_source_rgba(*C(20,190,110)); c.fill(); tx(c,'$',125,145,60,anchor='c')
        tx(c,'PayUp  ·  now',200,110,30,C(110,110,120),bold=False); tx(c,'Marcus requested $5.00 from you',200,160,38,C(20,20,30)); tx(c,'"gas"',200,205,34,C(80,80,90),bold=False)
        c.restore(); return
    tx(c,'$32.00',540,850,190,C(30,30,40),anchor='c'); tx(c,'note: food (you said "on my mom")',540,930,34,C(120,120,130),bold=False,anchor='c')
    if state=='req':
        pressed=lt>0.9
        rr(c,140,990,800,140,70); c.set_source_rgba(*(C(20,160,95) if pressed else C(20,190,110))); c.fill(); tx(c,'Request sent' if pressed else 'Request',540,1080,56,anchor='c')
    if state=='declined':
        c.move_to(230,790); c.line_to(850,790); c.set_source_rgba(*C(220,60,60)); c.set_line_width(14); c.stroke()
        u=min(1,lt/0.2); c.save(); c.translate(540,1060); c.rotate(-0.12); c.scale(1.6-0.6*u,1.6-0.6*u)
        rr(c,-360,-90,720,180,30); c.set_source_rgba(*C(220,60,60)); c.set_line_width(14); c.stroke(); tx(c,'DECLINED',0,40,110,C(220,60,60),anchor='c'); c.restore()
        tx(c,'Marcus declined your request.',540,1480,40,C(200,50,50),anchor='c')
STORY=None
def story(c,t,lt,loading=False):
    global STORY
    c.set_source_rgba(0,0,0,1); c.paint()
    if loading:
        statusbar(c); a=lt*6
        for k in range(24):
            ang=a+k*2*math.pi/24; c.arc(540,860,190,ang,ang+0.2); c.set_source_rgba(1,0.3+0.5*(k/24),0.5,1); c.set_line_width(16); c.stroke()
        avatar(c,540,860,160,'M',C(230,150,40)); tx(c,'marcus.w',540,1150,48,anchor='c'); tx(c,'1 new story',540,1210,34,C(170,170,180),anchor='c',bold=False); return
    if STORY is None:
        im=cv2.imread('story.png'); im=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA); STORY=cairo.ImageSurface.create_for_data(bytearray(im.tobytes()),cairo.FORMAT_ARGB32,W,H,W*4)
    c.save(); z=1.0+0.03*lt; c.translate(540,960); c.scale(z,z); c.translate(-540,-960); c.set_source_surface(STORY,0,0); c.paint(); c.restore()
    g=cairo.LinearGradient(0,0,0,300); g.add_color_stop_rgba(0,0,0,0,0.55); g.add_color_stop_rgba(1,0,0,0,0); c.set_source(g); c.rectangle(0,0,W,300); c.fill()
    rr(c,30,40,1020,8,4); c.set_source_rgba(1,1,1,0.35); c.fill(); rr(c,30,40,1020*min(1,lt/5.5),8,4); c.set_source_rgba(1,1,1,1); c.fill()
    avatar(c,85,115,38,'M',C(230,150,40)); tx(c,'marcus.w',140,128,36); tx(c,'2h',330,128,32,C(220,220,220),bold=False)
    c.save(); c.translate(540,1520); c.rotate(-0.08); rr(c,-330,-80,660,140,20); c.set_source_rgba(0,0,0,0.85); c.fill(); tx(c,'NEW DRIP',0,30,100,anchor='c'); c.restore()
    c.save(); c.translate(540,1680); c.rotate(0.05); rr(c,-300,-50,600,90,16); c.set_source_rgba(1,1,1,0.92); c.fill(); tx(c,'treat urself king',0,15,48,C(20,20,20),anchor='c'); c.restore()
    c.save(); c.translate(860,1060); c.rotate(0.15); rr(c,-130,-60,260,110,20); c.set_source_rgba(*C(255,210,50)); c.fill(); tx(c,'$240',0,25,70,C(20,20,20),anchor='c'); c.restore()
IMG={}
def img(name):
    if name not in IMG:
        im=cv2.imread(name+'.png'); im=cv2.cvtColor(im,cv2.COLOR_BGR2BGRA); IMG[name]=cairo.ImageSurface.create_for_data(bytearray(im.tobytes()),cairo.FORMAT_ARGB32,im.shape[1],im.shape[0],im.shape[1]*4)
    return IMG[name]
def photo(c,name,x,y,w,h,zoom=1.0,cx=0.5,cy=0.5,r=0):
    s=img(name); sw,sh=s.get_width(),s.get_height(); sc=max(w/sw,h/sh)*zoom
    c.save(); rr(c,x,y,w,h,r) if r else c.rectangle(x,y,w,h); c.clip(); c.translate(x+w/2,y+h/2); c.scale(sc,sc); c.translate(-sw*cx,-sh*cy); c.set_source_surface(s,0,0); c.paint(); c.restore()
def tagdraw(c,lt,zoom=1.0):
    c.set_source_rgba(*C(150,150,158)); c.paint()
    rng=np.random.RandomState(2)
    for k in range(400):
        x,y=rng.randint(0,W),rng.randint(0,H); c.rectangle(x,y,3,3); c.set_source_rgba(0,0,0,0.06); c.fill()
    c.save(); c.translate(540,880); c.scale(zoom,zoom); c.rotate(-0.04)
    rr(c,-300,-380,600,760,20); c.set_source_rgba(*C(250,248,240)); c.fill()
    for y in (-350,350):
        c.move_to(-280,y); c.line_to(280,y); c.set_dash([16,10]); c.set_source_rgba(*C(180,180,180)); c.set_line_width(4); c.stroke(); c.set_dash([])
    tx(c,'MADE WITH LOVE',0,-230,46,C(60,60,70),anchor='c'); tx(c,'for my grandson',0,-160,40,C(90,90,100),bold=False,anchor='c')
    tx(c,'JAY',0,60,190,C(200,40,60),anchor='c',f='Comic Sans MS')
    c.move_to(-190,110); c.curve_to(-80,140,80,140,190,105); c.set_source_rgba(*C(200,40,60)); c.set_line_width(8); c.stroke()
    tx(c,'- grandma',120,240,44,C(200,40,60),bold=False,anchor='c',f='Comic Sans MS')
    c.restore()
def market(c,t,lt):
    c.set_source_rgba(*C(24,25,28)); c.paint(); statusbar(c)
    tx(c,'<',50,200,70,(1,1,1,1)); tx(c,'Marketplace',540,200,46,anchor='c')
    photo(c,'listing_still',0,260,W,720,zoom=1.0+0.04*lt,cy=0.47)
    for k in range(4): c.arc(470+k*45,955,9,0,2*math.pi); c.set_source_rgba(1,1,1,1 if k==0 else 0.4); c.fill()
    tx(c,'Vintage Gray Hoodie',60,1060,58); tx(c,'$60',60,1150,72,C(255,255,255)); tx(c,'Used - Barely worn',60,1210,38,C(170,170,180),bold=False)
    tx(c,'Listed 2 hours ago in your area',60,1420,32,C(140,140,150),bold=False)
    rr(c,60,1480,960,110,24); c.set_source_rgba(*C(10,110,240)); c.fill(); tx(c,'Message seller',540,1552,44,anchor='c')
    avatar(c,110,1720,50,'M',C(230,150,40)); tx(c,'Marcus W.',180,1715,40); tx(c,'Seller  |  5.0 stars',180,1760,30,C(160,160,170),bold=False)
def screen(c,name,t,lt):
    if name=='chat_1':
        msgs=[('note','Today 3:17 PM',LT['b4']),('me','yo can i get my hoodie back',LT['b4']+0.5),('read','Read',LT['b4']+1.2),('typing','',FR('b4',0.75))]
        chat(c,msgs,t,0)
    elif name=='chat_pfp':
        msgs=[('note','Today 3:17 PM',0),('me','yo can i get my hoodie back',0),('mk','what hoodie?',0)]
        chat(c,msgs,t,0)
        u=sm(lt/0.9); r=50+u*330; y=175+u*620
        c.save(); c.arc(540,y,r+8,0,2*math.pi); c.set_source_rgba(1,0.85,0.2,u); c.fill(); c.arc(540,y,r,0,2*math.pi); c.clip()
        photo(c,'pfp_still',540-r,y-r,2*r,2*r,zoom=1.0,cx=0.5,cy=0.55); c.restore()
        if u>0.95: c.save(); c.translate(540,y+r+90); tx(c,'(the hoodie)',0,0,46,C(255,214,64),anchor='c'); c.restore()
    elif name=='story':
        c.set_source_rgba(0,0,0,1); c.paint(); photo(c,'story_still',0,0,W,H,zoom=1.0+0.02*lt)
        g=cairo.LinearGradient(0,0,0,300); g.add_color_stop_rgba(0,0,0,0,0.55); g.add_color_stop_rgba(1,0,0,0,0); c.set_source(g); c.rectangle(0,0,W,300); c.fill()
        rr(c,30,40,1020,8,4); c.set_source_rgba(1,1,1,0.35); c.fill(); rr(c,30,40,1020*min(1,lt/7),8,4); c.set_source_rgba(1,1,1,1); c.fill()
        avatar(c,85,115,38,'M',C(230,150,40)); tx(c,'marcus.w',140,128,36); tx(c,'1h',330,128,32,C(220,220,220),bold=False)
        c.save(); c.translate(540,1520); c.rotate(-0.06); rr(c,-320,-75,640,130,20); c.set_source_rgba(0,0,0,0.85); c.fill(); tx(c,'date night',0,25,90,anchor='c'); c.restore()
        if t>=LT['c2']-0.1:
            c.save(); c.translate(560,1690); c.rotate(0.05); rr(c,-310,-50,620,90,16); c.set_source_rgba(*C(90,200,110)); c.fill(); tx(c,'lucky hoodie never misses',0,15,42,C(255,255,255),anchor='c'); c.restore()
    elif name=='tag': tagdraw(c,lt,1.0+0.04*lt)
    elif name=='listing': market(c,t,lt)
    elif name=='tagzoom':
        u=sm(lt/1.0)
        if u<1: market(c,t,lt)
        c.save(); c.set_source_rgba(0,0,0,u); c.paint(); c.restore()
        if u>0.3:
            c.save(); c.translate(540,960); s=0.3+0.7*u; c.scale(s,s); c.translate(-540,-960); tagdraw(c,lt,1.15); c.restore()
    elif name=='chat_mkt':
        msgs=[('note','Marketplace  |  Vintage Gray Hoodie - $60',LT['d4']),('me','bro.',LT['d4']+0.4),('me','that is MY hoodie',FR('d4',0.45)),('read','Seen',FR('d4',0.7)),('typing','',FR('d4',0.85)),('mk','price is firm',LT['d5'])]
        if t>=LT['d5']: msgs=[m for m in msgs if m[0]!='typing']
        chat(c,msgs,t,0)
def sm(x): x=min(max(x,0),1); return x*x*(3-2*x)
WORDS=[]
for k in ORDER:
    for w in META[k]['words']: WORDS.append((LT[k]+w['t0'],LT[k]+w['t1'],w['w'],w['bleep']))
def caption(c,t):
    for a,b,w,bl in WORDS:
        if a<=t<b+0.05:
            s='D*MN' if bl else ''.join(ch for ch in w.upper() if ch.isalnum() or ch in "'?!$.")
            s=s.strip('.')
            if not s: return
            u=min(1,(t-a)/0.07); c.save(); c.translate(540,1290); sc=0.88+0.12*u; c.scale(sc,sc)
            tx(c,s,0,0,92,col=(1,1,1,1) if not bl else C(255,80,80),anchor='c',stroke=(0,0,0,1),sw=16,f='Montserrat'); c.restore(); return
LUT=None
VIG=None
def frame(t):
    global LUT
    (t0,kind,name),t1=seg_at(t); lt=t-t0
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    if kind=='3d':
        fi=int(round(t*30)); fn='frames/%05d.png'%fi
        im=cv2.imread(fn) if os.path.exists(fn) else None
        if im is None:
            for d in range(1,4):
                for f2 in (fi-d,fi+d):
                    if os.path.exists('frames/%05d.png'%f2): im=cv2.imread('frames/%05d.png'%f2); break
                if im is not None: break
        if im is None: im=np.zeros((H,W,3),np.uint8)
        if LUT is None:
            x=np.arange(256)/255.0; LUT=np.clip(255*(x**0.92)*1.04,0,255).astype(np.uint8)
        im=cv2.LUT(im,LUT)
        global VIG,LB,LR
        if 'VIG' not in globals() or VIG is None:
            yy,xx=np.mgrid[0:H,0:W]; d=((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.8))**2; VIG=np.clip(1.08-0.38*d,0.5,1.08).astype(np.float32)
            xb=np.arange(256); LB=np.clip(xb*0.9,0,255).astype(np.uint8); LR=np.clip(xb*1.05+4,0,255).astype(np.uint8)
        b,g,r=cv2.split(im); im=cv2.merge([cv2.LUT(b,LB),g,cv2.LUT(r,LR)])
        sm_=cv2.resize(im,(W//4,H//4)); bl=cv2.GaussianBlur(sm_,(0,0),12); bl=cv2.resize(bl,(W,H)); im=cv2.addWeighted(im,0.88,bl,0.22,0)
        im=(im.astype(np.float32)*VIG[:,:,None]).clip(0,255).astype(np.uint8)
        arr=np.ndarray((H,W,4),np.uint8,s.get_data()); arr[:,:,:3]=im; arr[:,:,3]=255; s.mark_dirty()
        if name in ('hall_walk','hall_lean','couch_hood','mall_hood'):
            lab={'hall_walk':'DAY 1','hall_lean':'DAY 2','couch_hood':'DAY 5','mall_hood':'DAY 7'}[name]
            c.save(); c.translate(150,330); c.rotate(-0.05); rr(c,-110,-55,220,90,16); c.set_source_rgba(0,0,0,0.75); c.fill(); tx(c,lab,0,18,52,C(255,214,64),anchor='c'); c.restore()
    else:
        screen(c,name,t,lt)
    caption(c,t)
    tx(c,'@actuallyhappened',540,1880,30,(1,1,1,0.45),anchor='c')
    return s
def build_audio():
    import alib, music as MU
    SR=alib.SR; N=int(END*SR); sp=np.zeros(N); fx=np.zeros(N); mus=np.zeros(N); P=MU.place; tt=MU.tt; R=np.random.RandomState(3)
    def noise(d): return R.randn(int(d*SR))
    for k in ORDER:
        y,sr=sf.read(k+'.wav')
        if sr!=SR:
            import scipy.signal as ss; y=ss.resample_poly(y,SR,sr)
        P(sp,y,LT[k],1.0)
        for w in META[k]['words']:
            if w['bleep']: q=tt(w['t1']-w['t0']); P(sp,np.sin(2*np.pi*1000*q)*0.3,LT[k]+w['t0'])
    def send(t): q=tt(0.18); P(fx,np.sin(2*np.pi*np.cumsum(600+1400*q/0.18)/SR)*np.exp(-q*14)*0.25,t)
    def recv(t):
        for k,f0 in enumerate((1318,1760)): q=tt(0.25); P(fx,np.sin(2*np.pi*f0*q)*np.exp(-q*9)*0.2,t+k*0.11)
    def buzz(t,d=0.6): q=tt(d); P(fx,MU.lp(np.sign(np.sin(2*np.pi*160*q))*(np.sin(2*np.pi*4*q)>-0.2)*0.22,700),t)
    for t_ in (LT['b4']+0.5,LT['d4']+0.4,FR('d4',0.45)): send(t_)
    for t_ in (LT['b5'],LT['d5']): recv(t_)
    for k in range(int(D('a1')/0.25)): q=tt(0.05); P(fx,MU.lp(noise(0.05),2000)*np.exp(-q*40)*0.08,LT['a1']+k*0.25)
    for t_ in np.arange(LT['b3'],FR('b3',0.5),0.37): q=tt(0.08); P(fx,np.sign(np.sin(2*np.pi*(500+300*(int(t_*7)%3))*q))*np.exp(-q*30)*0.05,t_)
    q=tt(0.6); P(fx,np.sin(2*np.pi*np.cumsum(300+500*q/0.6)/SR)*0.12*np.exp(-q*2),FR('b6',0.1))
    q=tt(0.35); P(fx,np.sin(2*np.pi*np.cumsum(1200-900*q/0.35)/SR)*0.15*np.exp(-q*4),LT['d3']+0.2)
    q=tt(0.25); P(fx,MU.hp(noise(0.25),1500)*np.exp(-q*12)*0.2,LT['e2']+0.9)
    for k in range(3): q=tt(0.12); P(fx,np.sin(2*np.pi*2600*q)*np.exp(-q*20)*0.12,LT['e2']+1.0+k*0.12)
    rest=[]
    for a,b in rest:
        dd=b-a; q=tt(dd); P(fx,MU.lp(noise(dd),500)*0.05*np.minimum(q*2,1),a)
    prog=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]; b=60/88; tb=0.0; k=0
    while tb<END-1:
        if not (LT['d3']<=tb<LT['d3']+1.2 or LT['e1']<=tb<LT['e2']):
            if k%2==0: P(mus,alib.kick(),tb,0.3)
            if k%4==2: P(mus,alib.clap(),tb,0.15)
            P(mus,alib.hat(),tb+b/2,0.06)
            ch=prog[(k//4)%4]
            if k%4==0:
                for n in ch: q=tt(b*4); P(mus,np.sin(2*np.pi*MU.nf(n)*q)*np.exp(-q*0.6)*0.05+np.sin(2*np.pi*MU.nf(n)*2.003*q)*np.exp(-q*1.5)*0.02,tb)
                P(mus,alib.bass(MU.nf(ch[0]-12),b*3.5),tb,0.22)
        tb+=b; k+=1
    sm_=np.convolve(np.abs(sp),np.ones(int(0.15*SR))/int(0.15*SR),'same'); env=1-0.6*np.clip(sm_*8,0,1)
    mix=sp+fx*0.8+mus*0.6*env; mix=mix/(np.abs(mix).max()+1e-9)*0.9
    sf.write('audio_raw.wav',mix,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i','audio_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','audio.wav'],check=True)
if __name__=='__main__':
    if sys.argv[1]=='prev':
        ims=[]
        for x in sys.argv[2:]:
            s=frame(float(x)); a=np.ndarray((H,W,4),np.uint8,s.get_data()); ims.append(cv2.resize(a[:,:,:3].copy(),(216,384)))
        cv2.imwrite('prev.jpg',np.hstack(ims)); print('ok')
    else:
        build_audio()
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-','-i','audio.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(int(END*FPS)):
            s=frame(i/FPS); p.stdin.write(bytes(s.get_data()))
        p.stdin.close(); p.wait(); os.rename('tmp.mp4','Friend_Borrowed_My_Hoodie.mp4'); print('rendered',END)
