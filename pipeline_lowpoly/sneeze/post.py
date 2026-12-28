import sys, os, json, math, subprocess, numpy as np, soundfile as sf, cv2
os.chdir('/home/claude/sneeze'); sys.path.insert(0,'/home/claude/sneeze'); sys.path.append('/home/claude/dt')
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
def sm(x): x=min(max(x,0),1); return x*x*(3-2*x)
NAVY=C(12,20,44)
def grid(c):
    c.set_source_rgba(*NAVY); c.paint()
    for x in range(0,W,60): c.move_to(x,0); c.line_to(x,H)
    for y in range(0,H,60): c.move_to(0,y); c.line_to(W,y)
    c.set_source_rgba(0.3,0.6,1,0.08); c.set_line_width(2); c.stroke()
def body_outline(c):
    c.new_path(); c.move_to(640,300); c.curve_to(860,300,900,520,850,640); c.line_to(880,700); c.line_to(840,720); c.line_to(850,780); c.curve_to(840,840,780,860,700,850)
    c.line_to(700,1000); c.curve_to(900,1040,1000,1100,1020,1250); c.line_to(1020,1900)
    c.move_to(460,1900); c.line_to(460,1250); c.curve_to(470,1100,520,1040,560,1000); c.line_to(560,860); c.curve_to(440,820,400,600,460,420); c.curve_to(500,320,560,300,640,300)
    c.set_source_rgba(0.5,0.8,1,0.9); c.set_line_width(8); c.stroke()
AIR=[(640,1500),(640,1180),(640,960),(650,800),(700,720),(820,660),(860,620)]
MOUTH=(850,760); NOSE=(880,690)
def airway(c,col=(1,0.6,0.6,0.9)):
    for x,s in ((560,-1),(720,1)):
        c.save(); c.translate(x,1480); c.scale(1,1.6); c.arc(0,0,110,0,2*math.pi); c.restore(); c.set_source_rgba(1,0.45,0.5,0.35); c.fill_preserve(); c.set_source_rgba(1,0.5,0.55,0.9); c.set_line_width(6); c.stroke()
    c.move_to(640,1330); c.line_to(640,960); c.curve_to(640,860,660,800,700,760); c.line_to(840,700); c.move_to(700,760); c.line_to(840,760)
    c.set_source_rgba(*col); c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def arrows(c,t,n=6,speed=1.0,stop_at=None):
    path=[(640,1350),(640,960),(690,780),(760,740)]
    for k in range(n):
        u=((t*speed+k/n)%1.0)
        if stop_at is not None: u=min(u,stop_at)
        seg=u*(len(path)-1); i=int(min(seg,len(path)-2)); f=seg-i
        x=path[i][0]+(path[i+1][0]-path[i][0])*f; y=path[i][1]+(path[i+1][1]-path[i][1])*f
        c.save(); c.translate(x,y); dx=path[i+1][0]-path[i][0]; dy=path[i+1][1]-path[i][1]; c.rotate(math.atan2(dy,dx))
        c.move_to(24,0); c.line_to(-14,-16); c.line_to(-14,16); c.close_path(); c.set_source_rgba(1,1,1,0.95); c.fill(); c.restore()
def gauge(c,x,y,v,label):
    c.save(); c.translate(x,y)
    c.arc(0,0,130,math.pi,2*math.pi); c.set_source_rgba(1,1,1,0.15); c.set_line_width(26); c.stroke()
    c.arc(0,0,130,math.pi,math.pi+math.pi*v); c.set_source_rgba(1-0.0*v,1-0.8*v,0.3-0.3*v,1); c.set_line_width(26); c.stroke()
    a=math.pi+math.pi*v; c.move_to(0,0); c.line_to(110*math.cos(a),110*math.sin(a)); c.set_source_rgba(1,1,1,1); c.set_line_width(8); c.stroke()
    tx(c,label,0,60,34,anchor='c'); c.restore()
def xmark(c,x,y,s=40):
    c.move_to(x-s,y-s); c.line_to(x+s,y+s); c.move_to(x+s,y-s); c.line_to(x-s,y+s); c.set_source_rgba(1,0.2,0.25,1); c.set_line_width(14); c.stroke()
def xray(c,name,t,lt):
    grid(c); tx(c,'X-RAY VIEW',60,140,46,C(120,200,255))
    body_outline(c); airway(c)
    if name=='xray':
        if t<LT['b2']:
            u=sm(lt/0.4); c.save(); c.translate(300,650); c.scale(u,u)
            c.arc(0,0,120,0,2*math.pi); c.set_source_rgba(*C(220,40,50)); c.fill(); c.arc(0,-12,105,0,2*math.pi); c.set_source_rgba(*C(255,80,90)); c.fill()
            tx(c,'EJECT',0,10,52,anchor='c'); c.restore()
        else:
            arrows(c,t,8,1.3)
            sq=0.06*abs(math.sin(t*6)); 
        if t>=LT['b3']:
            xmark(c,*NOSE); xmark(c,*MOUTH); tx(c,'NOSE: BLOCKED',60,1780,40,C(255,90,90)); tx(c,'MOUTH: BLOCKED',60,1840,40,C(255,90,90))
            v=sm((t-LT['b3'])/D('b3')); gauge(c,250,560,0.3+0.7*v,'PRESSURE')
            for k in range(3): c.arc(700,760,40+k*30+20*math.sin(t*12),0,2*math.pi); c.set_source_rgba(1,0.3,0.3,0.5-k*0.15); c.set_line_width(6); c.stroke()
    elif name=='xray_pop':
        c.save(); c.set_source_rgba(1,1,1,max(0,1-lt*3)); c.paint(); c.restore()
        c.move_to(690,740); c.line_to(670,780); c.line_to(700,800); c.line_to(675,840); c.set_source_rgba(1,0.9,0.2,1); c.set_line_width(10); c.stroke()
        tx(c,'POP',300,700,150,C(255,214,64),anchor='c',stroke=(0,0,0,1),sw=14)
    elif name=='xray_leak':
        c.move_to(690,740); c.line_to(670,780); c.line_to(700,800); c.line_to(675,840); c.set_source_rgba(1,0.9,0.2,1); c.set_line_width(10); c.stroke()
        rng=np.random.RandomState(4)
        for k in range(40):
            d0=rng.uniform(0,1); ang=rng.uniform(-2.5,2.5); sp=rng.uniform(80,420)
            q=min(1,max(0,(lt-d0*1.5)/2.0)); 
            if q<=0: continue
            x=690+math.sin(ang)*sp*q; y=790+abs(math.cos(ang))*sp*q*1.4
            c.arc(x,y,8+10*rng.rand(),0,2*math.pi); c.set_source_rgba(0.7,0.9,1,0.85); c.fill_preserve(); c.set_source_rgba(1,1,1,0.9); c.set_line_width(3); c.stroke()
        tx(c,'AIR LEAKING INTO NECK',540,1780,52,C(255,214,64),anchor='c')
def speedo(c,t,lt):
    c.set_source_rgba(*C(18,18,24)); c.paint()
    v=100 if lt<2.0 else 100-90*sm((lt-2.0)/1.2)
    c.save(); c.translate(540,820)
    c.arc(0,0,360,math.pi*0.75,math.pi*2.25); c.set_source_rgba(1,1,1,0.15); c.set_line_width(40); c.stroke()
    for k in range(0,11):
        a=math.pi*0.75+math.pi*1.5*k/10; c.move_to(300*math.cos(a),300*math.sin(a)); c.line_to(340*math.cos(a),340*math.sin(a)); c.set_source_rgba(1,1,1,0.8); c.set_line_width(6); c.stroke()
        tx(c,str(k*12),250*math.cos(a),250*math.sin(a)+12,34,anchor='c')
    a=math.pi*0.75+math.pi*1.5*min(v,120)/120; c.move_to(0,0); c.line_to(290*math.cos(a),290*math.sin(a)); c.set_source_rgba(1,0.3,0.3,1); c.set_line_width(14); c.stroke()
    c.arc(0,0,30,0,2*math.pi); c.set_source_rgba(1,1,1,1); c.fill()
    tx(c,'%d MPH'%round(v),0,170,110,anchor='c'); tx(c,'SNEEZE SPEED',0,300,44,C(170,170,180),anchor='c')
    c.restore()
    if 1.0<lt<2.6:
        c.save(); c.translate(540,500); c.rotate(-0.15); u=min(1,(lt-1.0)/0.2); s=1.6-0.6*u; c.scale(s,s); rr(c,-230,-80,460,150,20); c.set_source_rgba(*C(230,50,50)); c.set_line_width(14); c.stroke(); tx(c,'MYTH',0,45,120,C(230,50,50),anchor='c'); c.restore()
    if lt>=3.2: tx(c,'REAL: ~10 MPH',540,1500,72,C(90,230,140),anchor='c')
def screen(c,name,t,lt):
    if name.startswith('xray'): xray(c,name,t,lt)
    elif name=='speedo': speedo(c,t,lt)
def hud(c,name,t,lt):
    def box_(y,lab,val,col=(1,1,1,1)):
        rr(c,40,y,560,80,18); c.set_source_rgba(0,0,0,0.6); c.fill(); tx(c,lab,70,y+54,34,C(200,200,210)); tx(c,val,590,y+54,38,col,anchor='r')
    if name=='cu_pinch':
        v=min(1,0.4+lt*0.25); rr(c,40,120,560,60,20); c.set_source_rgba(0,0,0,0.6); c.fill(); rr(c,50,130,540*v,40,14); c.set_source_rgba(1,0.3+0.5*(1-v),0.2,1); c.fill(); tx(c,'PRESSURE',70,165,30)
        box_(200,'SNEEZE:','TRAPPED',C(255,90,90))
        if t>=LT['a3']: box_(300,'NOSE:','BLOCKED',C(255,90,90)); box_(400,'MOUTH:','BLOCKED',C(255,90,90))
    elif name=='hosp_bed' and t<LT['a1']: box_(140,'TIME:','1 WEEK LATER',C(255,214,64))
    elif name=='mall_walk': box_(140,'YEAR:','2018'); box_(240,'AGE:','34'); box_(340,'HEALTH:','100%',C(90,230,140))
    elif name=='cu_ah': v=min(1,lt/1.8); box_(140,'SNEEZE INCOMING:','%d%%'%int(v*100),C(255,214,64))
    elif name=='mall_wide': box_(140,'LOCATION:','PUBLIC'); box_(240,'EMBARRASSMENT:','MAX',C(255,90,90))
    elif name=='cu_swell': box_(140,'NECK:','SWELLING',C(255,90,90)); box_(240,'SOUND:','CRACKLING',C(255,214,64))
    elif name=='hosp_doc': box_(140,'CRACKLING:','NECK TO RIBS',C(255,90,90))
    elif name in ('hosp_bed','hosp_cu'):
        day=1+int(min(6,(t-LT['d1'])/D('d1')*7)); box_(140,'HOSPITAL:','DAY %d'%day,C(255,214,64)); box_(240,'FOOD:','VIA TUBE'); box_(340,'VOICE:','BARELY',C(255,90,90))
    elif name=='doc_cu': box_(140,"DOCTOR'S ORDERS:",'',C(255,214,64))
    elif name in ('sneeze_free','sneeze_free2'): box_(140,'STATUS:','LET IT OUT',C(90,230,140))
        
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
        hud(c,name,t,lt)
    else:
        screen(c,name,t,lt)
    caption(c,t)
    tx(c,'@whatifmachine',540,1880,30,(1,1,1,0.45),anchor='c')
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
    def whoosh(t,d=0.4): q=tt(d); P(fx,MU.hp(noise(d),1200)*np.sin(np.pi*q/d)*0.18,t)
    for t0,k,n in TL[1:]: whoosh(t0-0.08,0.25)
    q=tt(1.6); P(fx,np.sin(2*np.pi*np.cumsum(120+200*q/1.6)/SR)*0.08*q/1.6,LT['a3'])
    q=tt(0.25); P(fx,(MU.lp(noise(0.25),3000)*np.exp(-q*12)*0.7),T_POP)
    for k in range(30): q=tt(0.03); P(fx,MU.hp(noise(0.03),3000)*np.exp(-q*60)*0.15,LT['c3']+k*0.13+0.05*np.sin(k))
    for t_ in (LT['d3']+0.45,LT['e2']+0.95):
        q=tt(0.7); P(fx,MU.lp(noise(0.7),2500)*np.exp(-q*5)*0.6,t_)
    for k in range(10): q=tt(0.08); P(fx,np.sin(2*np.pi*880*q)*np.exp(-q*30)*0.08,LT['d1']+k*0.9)
    q=tt(1.2); P(fx,np.sin(2*np.pi*np.cumsum(900-700*q/1.2)/SR)*0.12,LT['e1']+2.0)
    rest=[]
    for a,b in rest:
        dd=b-a; q=tt(dd); P(fx,MU.lp(noise(dd),500)*0.05*np.minimum(q*2,1),a)
    prog=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]; b=60/88; tb=0.0; k=0
    while tb<END-1:
        if not (T_POP-0.3<=tb<T_POP+1.0 or LT['d3']<=tb<LT['d3']+1.0):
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
        p.stdin.close(); p.wait(); os.rename('tmp.mp4','WhatIf_Hold_In_A_Sneeze.mp4'); print('rendered',END)
