from kart import *
import numpy as np
sin,cos,pi=math.sin,math.cos,math.pi
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def eo(u): u=max(0,min(1,u)); return 1-(1-u)**3
def lin(c,x0,y0,x1,y1,*st):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for o,col in st: g.add_color_stop_rgba(o,*col)
    c.set_source(g)
def poly(c,pts):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
def stroke(c,col,w): c.set_source_rgba(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def fog(c,t,y,col=(0.6,0.7,1),a=0.10,n=6):
    for k in range(n):
        x=((k*260+t*(30+12*k))%(W+900))-450
        c.save(); c.translate(x,y+30*sin(t*.5+k)); c.scale(1,0.28); glow(c,0,0,420,col,a); c.restore()
def dark(c,a,col=(0,0,0)): c.set_source_rgba(*col,a); c.paint()
# ---------- sets ----------
def bathroom(c,t,red=0.0,open_=0.0,lit=1.0,seed=1):
    """corridor of stalls, last one centre; floor y=1450"""
    lin(c,0,0,0,1450,(0,C(16,38,44)),(1,C(58,104,102))); c.rectangle(-600,-400,W+1200,1850); c.fill()
    for i in range(-6,20):
        c.move_to(i*90,-400); c.line_to(i*90,1450)
    for j in range(-4,17):
        c.move_to(-600,j*90); c.line_to(W+600,j*90)
    stroke(c,(0,0.05,0.06,0.35),4)
    r=random.Random(seed)
    for k in range(16):   # grime / chipped tiles
        x=r.randrange(-3,14)*90; y=r.randrange(0,15)*90; c.rectangle(x+3,y+3,84,84); fill(c,(0,0.06,0.06,r.uniform(.1,.4)))
    lin(c,0,1450,0,2300,(0,C(38,62,64)),(1,C(10,18,22))); c.rectangle(-600,1450,W+1200,1000); c.fill()
    for i in range(-14,30): c.move_to(540+(i-7)*70,1450); c.line_to(540+(i-7)*230,2300)
    for j,y in enumerate((1480,1525,1590,1680,1800,1960)): c.move_to(-600,y); c.line_to(W+600,y)
    stroke(c,(0,0,0,0.3),4)
    # stalls
    for k,x in enumerate((-330,60,450,840)):
        last=(k==2)
        c.rectangle(x-14,420,392,1000); fill(c,C(20,34,38))
        if last:
            c.rectangle(x,440,364,960); fill(c,C(4,6,10))
            if red>0: glow(c,x+182,950,420,(1,0.05,0.08),0.7*red)
        w=364*(1-0.72*open_ if last else 1)
        lin(c,x,0,x+w,0,(0,C(96,40,44) if last else C(48,92,88)),(1,C(64,24,30) if last else C(32,66,66))); c.rectangle(x,440,w,900); c.fill()
        c.rectangle(x+20,470,max(w-40,2),840); stroke(c,(0,0,0,0.25),8)
        ell(c,x+w-36,900,16,16); fill(c,C(190,190,180)); ell(c,x+w-40,896,6,6); fill(c,(1,1,1,.7))
        if last and open_<.2: tx(c,'4',x+182,640,130,(0,0,0,0.4),f='Anton',bold=False)
    # lamp
    c.rectangle(330,60,620,46); fill(c,C(210,235,225) if lit>.5 else C(50,60,60))
    if lit>0:
        glow(c,640,90,700,(0.7,1,0.9),0.38*lit)
        c.save(); c.move_to(330,106); c.line_to(950,106); c.line_to(1250,1700); c.line_to(30,1700); c.close_path(); lin(c,0,106,0,1700,(0,(.75,1,.9,.20*lit)),(1,(.75,1,.9,0))); c.fill(); c.restore()
    if lit<1:
        c.rectangle(-600,-400,W+1200,2900); fill(c,(0,.01,.03,.6*(1-lit)))
def stall(c,t,red=0.0,shadow=0.0,lit=1.0,blue=0.0,latch=0.0):
    """inside the stall, looking at the closed door"""
    lin(c,0,0,W,0,(0,C(26,52,54)),(.5,C(70,112,106)),(1,C(26,52,54))); c.rectangle(-400,-400,W+800,2900); c.fill()
    poly(c,[(-400,-400),(170,120),(170,1560),(-400,2400)]); fill(c,C(30,58,58)); poly(c,[(W+400,-400),(910,120),(910,1560),(W+400,2400)]); fill(c,C(24,48,50))
    lin(c,170,0,910,0,(0,C(116,46,50)),(1,C(80,28,36))); c.rectangle(170,120,740,1280); c.fill()
    c.rectangle(215,170,650,1180); stroke(c,(0,0,0,.25),10)
    r=random.Random(5)
    for k in range(26):  # scratches
        x=r.uniform(240,820); y=r.uniform(240,1300); c.move_to(x,y); c.line_to(x+r.uniform(-30,30),y+r.uniform(30,120));
    stroke(c,(0,0,0,.22),4)
    c.rectangle(-400,1400,W+800,1000); lin(c,0,1400,0,1900,(0,C(6,8,12)),(.25,C(30,48,50)),(1,C(12,20,24))); c.fill()
    if red>0: glow(c,540,1420,520,(1,.05,.08),.75*red)
    if blue>0: glow(c,540,1420,520,(.1,.3,1),.8*blue)
    if shadow>0:  # feet under the door
        for sg in (-1,1): rrect(c,540+sg*70-42,1395,84,54,18); fill(c,(0.02,0,0.01,shadow))
        c.save(); c.translate(540,1450); c.scale(1,.2); ell(c,0,0,260,170); fill(c,(0,0,0,.6*shadow)); c.restore()
    rrect(c,770+6*sin(t*70)*latch,760,120,60,10); fill(c,C(200,200,190)); ell(c,850+6*sin(t*70)*latch,790,16,16); fill(c,C(60,60,60))
    if lit<1: dark(c,.65*(1-lit))
def holder(c,t,empty=True,drop=0):
    """close-up of an empty roll"""
    lin(c,0,0,W,H,(0,C(52,92,90)),(1,C(18,36,40))); c.rectangle(-400,-400,W+800,2900); c.fill()
    for j in range(-3,22): c.move_to(-400,j*130); c.line_to(W+400,j*130); c.move_to(j*130,-400); c.line_to(j*130,H+400)
    stroke(c,(0,0,0,.25),6)
    glow(c,540,760,700,(.8,1,.9),.25)
    rrect(c,190,560,700,70,30); fill(c,C(190,195,195)); c.rectangle(200,600,40,220); c.rectangle(840,600,40,220); fill(c,C(160,165,168))
    c.save(); c.translate(540,800); c.rotate(.05*sin(t*9))
    if not empty: rrect(c,-240,-170,480,340,150); fill(c,(1,1,1,1-drop));
    rrect(c,-250,-62,500,124,50); lin(c,0,-62,0,62,(0,C(205,170,120)),(1,C(130,96,60))); c.fill()
    for k in range(-5,6): c.move_to(k*48-20,-60); c.line_to(k*48+20,60)
    stroke(c,(0,0,0,.18),5)
    poly(c,[(150,50),(215,50),(205,130),(178,112),(160,140)]); fill(c,(1,1,1,.95)); c.restore()
def paper(c,x,y,s,col,rot=0,t=0):
    c.save(); c.translate(x,y); c.rotate(rot+.04*sin(t*5)); c.scale(s,s)
    glow(c,0,0,330,col[:3],.5)
    c.move_to(-110,-170); c.curve_to(-60,-190,60,-150,110,-172); c.line_to(112,150); c.curve_to(60,185,-50,135,-108,172); c.close_path(); lin(c,-110,-170,110,170,(0,mix(col,(1,1,1,1),.2)),(1,mix(col,(0,0,0,1),.35))); c.fill()
    for k in (-60,20,95): c.move_to(-100,k); c.curve_to(-40,k-10,40,k+10,104,k)
    stroke(c,(0,0,0,.2),4); c.restore()
def voidbg(c,t,col=(.5,.02,.05)):
    lin(c,0,0,0,H,(0,(.02,.01,.03,1)),(1,(col[0]*.35,col[1]*.35,col[2]*.35,1))); c.rectangle(-500,-500,W+1000,H+1000); c.fill(); glow(c,540,860,900,col,.6)
    for k in range(16):
        a=k*pi/8+t*.12; poly(c,[(540,860),(540+2200*cos(a),860+2200*sin(a)),(540+2200*cos(a+.12),860+2200*sin(a+.12))]); fill(c,(0,0,0,.18))
def night(c,t,ground=1450,moon=(800,330,110),town=True):
    sky(c,t,moon)
    if town:
        r=random.Random(9); x=-300
        while x<W+300: w=r.uniform(200,320); jp_house(c,x,ground+10,w,r.uniform(200,330),C(20,26,66),seed=int(x*7)%99); x+=w+r.uniform(10,60)
def tracks(c,t,train=0.0):
    night(c,t,1120)
    lin(c,0,1100,0,2300,(0,C(30,32,60)),(1,C(8,9,22))); c.rectangle(-600,1100,W+1200,1300); c.fill()
    r=random.Random(4)
    for k in range(260):
        d=r.random()**2; y=1110+d*900; ell(c,r.uniform(-400,W+400),y,3+12*d,2+7*d); fill(c,C(60,62,95) if k%2 else C(18,20,42))
    for j in range(18):
        d=(j/18)**2.2; y=1105+d*900; w=70+d*760; h=5+34*d; c.rectangle(540-w,y,2*w,h); fill(c,C(48,34,40))
    for sg in (-1,1): poly(c,[(540+sg*38,1100),(540+sg*46,1100),(540+sg*640,2050),(540+sg*560,2050)]); lin(c,0,1100,0,2000,(0,C(120,130,180)),(1,C(200,210,240))); c.fill()
    if train>0:
        s=.2+2.3*train**2.2; c.save(); c.translate(540,1100+120*train); c.scale(s,s)
        rrect(c,-190,-420,380,430,40); fill(c,C(26,30,40)); rrect(c,-150,-380,300,150,20); fill(c,C(60,70,90)); c.rectangle(-190,-170,380,40); fill(c,C(170,30,40)); c.restore()
        for sg in (-1,1): glow(c,540+sg*125*s,1100+120*train-70*s,560*s*.6+60,(1,.95,.75),.95); ell(c,540+sg*125*s,1100+120*train-70*s,34*s,34*s); fill(c,(1,1,.95,1))
def alley(c,t,off=0,lit=1.0):
    night(c,t,1330,moon=(560,300,95),town=False)
    for sg in (-1,1):
        def X(x): return 540+sg*x
        poly(c,[(X(1000),-300),(X(130),620),(X(130),1330),(X(1000),2300)]); lin(c,X(1000),0,X(130),0,(0,C(22,24,54)),(1,C(40,46,96))); c.fill()
        for j in range(9):
            c.move_to(X(1000),-300+j*320); c.line_to(X(130),620+j*88)
        stroke(c,(0,0,0,.25),5)
        for k,(a,b) in enumerate(((.18,.36),(.5,.72))):
            def P(u,v): x=130+870*u; return (X(x),(620-1.057*(x-130))*(1-v)+(1330+1.115*(x-130))*v)
            poly(c,[P(a,.22),P(b,.22),P(b,.5),P(a,.5)]); fill(c,C(250,200,110) if (k+sg)%3==0 else C(14,16,40))
    poly(c,[(410,1330),(670,1330),(1700,2400),(-620,2400)]); lin(c,0,1330,0,2100,(0,C(50,54,100)),(1,C(16,18,42))); c.fill()
    for k in range(7):
        d=((k/7+off)%1)**2; y=1330+d*900; w=4+22*d; c.rectangle(540-w/2,y,w,16+90*d); fill(c,(1,1,1,.35))
    for sg in (-1,1): wires(c,540-400*sg,540+420*sg,300,120)
    if lit>0: streetlamp(c,300,1420,700,lit,t)
def bedroom(c,t):
    lin(c,0,0,0,H,(0,C(12,14,40)),(1,C(28,30,70))); c.rectangle(-500,-500,W+1000,H+1000); c.fill()
    rrect(c,560,220,400,520,8); fill(c,C(8,10,26)); c.save(); rrect(c,575,235,370,490,4); c.clip(); sky(c,t,(800,380,60)); c.restore(); c.move_to(760,235); c.line_to(760,725); c.move_to(575,480); c.line_to(945,480); stroke(c,C(8,10,26),14)
    poly(c,[(575,725),(945,725),(760,1500),(120,1500)]); fill(c,(.6,.7,1,.10))
    c.rectangle(-500,1500,W+1000,900); fill(c,C(14,14,36))
    rrect(c,60,1130,900,120,30); fill(c,C(50,36,50)); rrect(c,80,1010,330,170,70); fill(c,C(205,212,240));
    c.move_to(330,1180); c.curve_to(420,1000,760,1040,980,1110); c.line_to(1000,1420); c.line_to(300,1420); c.close_path(); lin(c,0,1040,0,1420,(0,C(70,90,170)),(1,C(30,36,90))); c.fill()
    c.rectangle(50,1240,930,170); fill(c,C(36,26,40)); c.rectangle(50,1410,930,120); fill(c,C(3,3,8))
# ---------- people ----------
def face(c,x,y,s,t,skin=SK,ex='scared',look=0,wet=0,hair=C(26,20,30)):
    """big boy face; ex: scared, deadpan, smug, choke, scream"""
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(.02*sin(t*3))
    rrect(c,-60,120,120,190,40); fill(c,mix(skin,(0,0,0,1),.22))
    c.move_to(-420,620); c.curve_to(-400,300,-180,250,0,250); c.curve_to(180,250,400,300,420,620); c.close_path(); lin(c,0,250,0,620,(0,C(238,240,248)),(1,C(150,160,190))); c.fill()
    poly(c,[(-90,250),(0,360),(90,250),(60,235),(-60,235)]); fill(c,C(200,206,225)); poly(c,[(-22,350),(22,350),(34,560),(0,600),(-34,560)]); fill(c,C(28,34,70))
    for sg in (-1,1): ell(c,sg*196,20,36,50); fill(c,mix(skin,(0,0,0,1),.12))
    c.move_to(-200,-40); c.curve_to(-210,150,-110,236,0,236); c.curve_to(110,236,210,150,200,-40); c.curve_to(190,-230,-190,-230,-200,-40); c.close_path()
    p=c.copy_path(); fill(c,skin); c.append_path(p); lin(c,-200,0,200,0,(0,(1,1,1,.14)),(.5,(1,1,1,0)),(1,(0,0,.1,.38))); c.fill()
    # hair
    c.move_to(-222,20); c.curve_to(-260,-300,260,-300,222,20); c.curve_to(200,-50,180,-80,150,-110); c.line_to(110,-50); c.line_to(60,-120); c.line_to(10,-46); c.line_to(-50,-122); c.line_to(-110,-50); c.line_to(-150,-112); c.curve_to(-190,-70,-205,-30,-222,20); c.close_path(); fill(c,hair)
    c.move_to(-130,-150); c.curve_to(-60,-190,40,-190,90,-172); stroke(c,(1,1,1,.13),14)
    wide=ex in('scared','scream','choke')
    for sg in (-1,1):
        ex_=sg*84; ry=46 if wide else (12 if ex=='smug' else 24)
        ell(c,ex_,14,42,ry); fill(c,(1,1,1,1)); pr=14 if wide else 20
        ell(c,ex_+look*20,14+(0 if ex!='choke' else -18),pr,min(pr,ry)); fill(c,C(24,16,20)); ell(c,ex_+look*20+5,8,5,5); fill(c,(1,1,1,1))
        ell(c,ex_,14,42,ry); stroke(c,C(24,16,20),7)
        by=-66 if wide else -34
        c.move_to(ex_-44,by+(sg*(-14 if wide else 0))); c.line_to(ex_+44,by+(sg*(14 if wide else 0))+(-26 if ex=='smug' and sg>0 else 0)); stroke(c,hair,18)
    c.move_to(0,50); c.curve_to(20,80,16,96,-8,96); stroke(c,mix(skin,(0,0,0,1),.3),7)
    if ex=='scream': ell(c,0,164,44,56+5*sin(t*40)); fill(c,C(70,14,26)); ell(c,0,196,28,18); fill(c,C(210,80,90))
    elif ex=='choke': ell(c,0,160,24,28); fill(c,C(60,20,60))
    elif ex=='scared': c.move_to(-46,166); [c.line_to(-46+k*13,166+(7 if k%2 else -7)) for k in range(1,8)]; stroke(c,C(90,30,40),9)
    elif ex=='smug': c.move_to(-40,160); c.curve_to(0,180,40,166,62,140); stroke(c,C(90,30,40),9)
    else: c.move_to(-38,162); c.line_to(38,162); stroke(c,C(90,30,40),9)
    if ex in('scared','scream') or wet:
        for k,(dx,dy) in enumerate(((-150,-60),(158,10),(-168,90),(140,110),(60,-90))[:5 if wet else 3]):
            yy=dy+((t*90+k*50)%70); c.move_to(dx,yy-22); c.curve_to(dx+16,yy,dx+12,yy+16,dx,yy+16); c.curve_to(dx-12,yy+16,dx-16,yy,dx,yy-22); fill(c,(.7,.9,1,.85))
    c.restore()
def boy(c,x,y,s,t,run=0,face_='front',skin=SK,shirt=C(236,238,246),scared=1,arms=None):
    """full body student, feet at y"""
    c.save(); c.translate(x,y); c.scale(s,s); ph=t*15; am=.85*run
    if run: c.rotate(.14*(1 if face_=='right' else -1 if face_=='left' else 0)); c.translate(0,-18*abs(sin(ph)))
    for k,sg in ((0,1),(1,-1)):
        c.save(); c.translate(-26+52*k,-230); c.rotate(sg*am*sin(ph)); rrect(c,-22,0,44,130,18); fill(c,C(30,34,66)); c.translate(0,120); c.rotate(max(0,-sg*am*sin(ph))*1.1*(1 if face_!='left' else -1)); rrect(c,-19,0,38,104,14); fill(c,C(24,28,56)); rrect(c,-24,92,62,28,12); fill(c,C(235,235,240)); c.restore()
    rrect(c,-74,-440,148,230,44); fill(c,shirt); rrect(c,14,-440,60,230,40); fill(c,(0,0,.1,.18)); poly(c,[(-10,-425),(10,-425),(15,-310),(0,-292),(-15,-310)]); fill(c,C(28,34,70))
    for k,sg in ((0,1),(1,-1)):
        a=arms[k] if arms else -sg*am*1.2*sin(ph)+(.1 if k==0 else -.1)
        c.save(); c.translate(-76+152*k,-415); c.rotate(a); rrect(c,-20,0,40,100,18); fill(c,shirt); c.translate(0,92); c.rotate(-1.2*run); rrect(c,-14,0,28,90,13); fill(c,skin); ell(c,0,96,20,20); fill(c,skin); c.restore()
    c.translate(0,-545); fx=26 if face_=='right' else -26 if face_=='left' else 0
    ell(c,0,0,112,112); fill(c,skin); ell(c,0,0,112,112); lin(c,-110,0,110,0,(0,(1,1,1,.1)),(1,(0,0,.1,.35))); c.fill()
    c.move_to(-120,16); c.curve_to(-140,-170,140,-170,120,16);
    if face_=='back': c.curve_to(110,120,-110,120,-120,16)
    else: c.line_to(82,-50); c.line_to(44,-20); c.line_to(6,-56); c.line_to(-34,-18); c.line_to(-78,-54)
    c.close_path(); fill(c,C(26,20,30))
    if face_!='back':
        for sg in (-1,1):
            ell(c,fx+sg*40,22,21,14+12*scared); fill(c,(1,1,1,1)); ell(c,fx+sg*40+fx*.2,24,10,11); fill(c,C(24,16,20))
        if scared>.5: ell(c,fx,76,16,20); fill(c,C(80,20,30))
        else: c.move_to(fx-16,72); c.line_to(fx+16,72); stroke(c,C(80,20,30),6)
    c.restore()
REDC=C(196,18,34); REDD=C(84,4,16)
def mask(c,x,y,s,t,tilt=0,glowe=1.0,smile=0):
    c.save(); c.translate(x,y); c.rotate(tilt); c.scale(s,s)
    c.move_to(-150,-60); c.curve_to(-160,120,-70,230,0,250); c.curve_to(70,230,160,120,150,-60); c.curve_to(130,-210,-130,-210,-150,-60); c.close_path(); p=c.copy_path(); fill(c,C(240,236,228)); c.append_path(p); lin(c,-150,0,150,0,(0,(1,1,1,.2)),(.55,(0,0,0,0)),(1,(.1,0,.1,.55))); c.fill()
    for sg in (-1,1):
        c.move_to(sg*28,6); c.curve_to(sg*50,-34,sg*100,-40,sg*122,-22); c.curve_to(sg*104,18,sg*56,28,sg*28,6); fill(c,C(10,4,8))
        if glowe>0: glow(c,sg*74,-6,46,(1,.1,.1),.9*glowe); ell(c,sg*74,-6,8,8); fill(c,(1,.55,.45,glowe))
        c.move_to(sg*84,34); c.line_to(sg*78,140); stroke(c,(.75,.05,.1,.85),9)
        c.move_to(sg*24,-66); c.curve_to(sg*60,-98,sg*104,-92,sg*126,-70); stroke(c,C(30,20,26),9)
    c.move_to(0,20); c.line_to(-12,86); c.line_to(8,92); stroke(c,(0,0,0,.28),6)
    c.move_to(-46-20*smile,146-16*smile); c.curve_to(-20,166+14*smile,20,166+14*smile,46+20*smile,146-16*smile); stroke(c,C(120,10,24),12)
    c.move_to(60,-180); c.line_to(40,-120); c.line_to(62,-90); stroke(c,(0,0,0,.45),4); c.restore()
def cloak(c,x,y,s,t,arms=0.0,tilt=0,smile=0,hands=None,sway=1):
    """tall masked man, hem at y, ~1100 tall at s=1"""
    c.save(); c.translate(x,y); c.scale(s,s); w=sin(t*2.2)*14*sway
    glow(c,0,-600,620,(1,.05,.08),.25)
    c.move_to(-120,-860); c.curve_to(-250,-600,-260-w,-250,-330-w,0)
    for k in range(9): c.line_to(-330-w+(660+2*w)*(k+.5)/9,(-34 if k%2 else 14)+8*sin(t*4+k));
    c.line_to(330+w,0); c.curve_to(260+w,-250,250,-600,120,-860); c.close_path(); lin(c,-330,0,330,0,(0,REDC),(.45,C(150,10,26)),(1,REDD)); c.fill()
    for k in (-190,-90,30,140): c.move_to(k*.45,-800); c.curve_to(k*.8,-500,k+w,-250,k*1.25+w,-10);
    stroke(c,(0.12,0,.02,.45),12)
    # collar + hood
    c.move_to(-170,-800); c.curve_to(-230,-1010,-170,-1180,0,-1190); c.curve_to(170,-1180,230,-1010,170,-800); c.curve_to(80,-740,-80,-740,-170,-800); c.close_path(); lin(c,-200,0,200,0,(0,REDC),(1,REDD)); c.fill()
    ell(c,0,-960,132,168); fill(c,C(12,2,6))
    for sg in (-1,1):
        if arms>0:
            c.save(); c.translate(sg*150,-760); c.rotate(-sg*(.5+1.0*arms)); c.move_to(-60,-30); c.line_to(60,-30); c.line_to(84,300); c.line_to(-84,300); c.close_path(); fill(c,REDC if sg<0 else C(130,8,24)); rrect(c,-26,280,52,110,20); fill(c,C(232,226,220))
            for q in range(4): c.save(); c.translate(-24+16*q,376); c.rotate((q-1.5)*-.16); rrect(c,-7,0,14,84,7); fill(c,C(232,226,220)); c.restore()
            if hands: paper(c,0,500,1.0,hands[0 if sg<0 else 1],sg*(.5+1.0*arms),t)
            c.restore()
    mask(c,0,-970,.78,t,tilt,1,smile); c.restore()
def hairghost(c,x,y,s,t,mouth=0.0,look=0,name=False):
    """front close face of Teke Teke"""
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(.12*sin(t*1.7))
    c.move_to(-230,-60); c.curve_to(-260,-330,260,-330,230,-60); c.curve_to(290,240,250,520,300,700); c.line_to(-300,700); c.curve_to(-250,520,-290,240,-230,-60); c.close_path(); fill(c,C(8,8,18))
    c.move_to(-150,-60); c.curve_to(-160,130,-70,240,0,246); c.curve_to(70,240,160,130,150,-60); c.curve_to(120,-200,-120,-200,-150,-60); c.close_path(); p=c.copy_path(); lin(c,-150,0,150,0,(0,C(205,214,232)),(1,C(110,120,160))); c.fill()
    for sg in (-1,1):
        ell(c,sg*70,4,48,42); fill(c,C(14,12,26)); glow(c,sg*70+look*12,6,60,(1,1,1),.6); ell(c,sg*70+look*12,6,9+2*sin(t*20),9); fill(c,(1,1,1,1))
        c.move_to(sg*70,50); c.curve_to(sg*76,100,sg*62,130,sg*72,190); stroke(c,C(14,12,26),7)
    mh=12+70*mouth; ell(c,0,160,46+16*mouth,mh); fill(c,C(16,6,16))
    if mouth>.3:
        for k in range(-3,4): poly(c,[(k*16-7,160-mh*.8),(k*16+7,160-mh*.8),(k*16,160-mh*.8+22)]); fill(c,C(215,215,205))
    r=random.Random(3)
    for k in range(15):   # strands over face
        x0=r.uniform(-170,170); c.move_to(x0,-210); c.curve_to(x0*1.1+10*sin(t*2+k),-60,x0*1.25,100,x0*1.35+14*sin(t*3+k),420)
    stroke(c,C(8,8,18),13); c.restore()
def crawler(c,x,y,s,t,speed=1,flip=1):
    """side view crawling torso; lower half dissolves into black mist"""
    c.save(); c.translate(x,y); c.scale(s*flip,s); ph=t*11*speed; c.translate(0,-14*abs(sin(ph)))
    for k in range(9):
        r=60-3*k; ell(c,-210-46*k,-90+14*sin(t*6+k),r,r*.62); fill(c,(.02,.02,.06,.8-.08*k))
    def arm(p,col):
        a=.75*sin(p); ex,ey=90+120*a,-10-60*max(0,cos(p)); hx,hy=ex+110+40*a,0-40*max(0,cos(p))
        c.move_to(30,-190); c.line_to(ex,ey); stroke(c,col,52); c.move_to(ex,ey); c.line_to(hx,hy); stroke(c,C(170,182,214),30)
        for q in range(4): c.move_to(hx,hy); c.line_to(hx+44,hy-14+12*q)
        stroke(c,C(170,182,214),9)
    arm(ph+pi,C(18,22,52))
    c.move_to(-260,-60); c.curve_to(-200,-210,-60,-270,70,-240); c.curve_to(120,-200,80,-130,0,-90); c.curve_to(-90,-60,-190,-50,-260,-60); c.close_path(); lin(c,0,-260,0,-50,(0,C(46,56,116)),(1,C(16,18,44))); c.fill()
    poly(c,[(-30,-255),(70,-245),(90,-170),(10,-160)]); fill(c,C(225,230,245)); c.move_to(20,-168); c.line_to(82,-178); stroke(c,C(190,30,46),10)
    arm(ph,C(34,40,90))
    c.save(); c.translate(130,-270); c.rotate(.15*sin(ph))
    c.move_to(-70,-90); c.curve_to(40,-150,130,-70,110,10); c.curve_to(120,90,60,150,40,230+14*sin(ph)); c.line_to(-30,200); c.line_to(-60,240); c.curve_to(-170,160,-150,-40,-70,-90); c.close_path(); fill(c,C(8,8,18))
    ell(c,52,20,56,68); fill(c,C(196,206,228)); ell(c,74,10,19,17); fill(c,C(10,8,20)); glow(c,76,10,60,(1,1,1),.9); ell(c,76,10,7,7); fill(c,(1,1,1,1)); ell(c,78,62,17,20); fill(c,C(16,6,16))
    for k in range(4): c.move_to(-20+34*k,-80); c.curve_to(0+34*k,-20,-10+34*k,40,0+26*k,120)
    stroke(c,C(8,8,18),10); c.restore(); c.restore()
def approach(c,x,y,s,t,speed=1):
    """front view: ghost crawling at camera"""
    c.save(); c.translate(x,y); c.scale(s,s); ph=t*11*speed; c.save(); c.translate(0,-60); c.scale(1,.3); glow(c,0,100,520,(0,0,.02),.9); c.restore()
    for sg in (-1,1):
        q=max(0,sin(ph+(0 if sg>0 else pi))); hx,hy=sg*(300-40*q),30-130*q
        c.move_to(sg*110,-170); c.line_to(sg*330,-190-60*q); stroke(c,C(30,36,84),64); c.move_to(sg*330,-190-60*q); c.line_to(hx,hy); stroke(c,C(170,182,214),40)
        for f in range(4): c.move_to(hx,hy); c.line_to(hx+(f-1.5)*26,hy+56)
        stroke(c,C(170,182,214),13)
    ell(c,0,-150,170,110); fill(c,C(28,34,80)); c.save(); c.translate(0,-250); hairghost(c,0,0,.72,t,mouth=.55+.3*sin(t*9)); c.restore(); c.restore()
def phone(c,x,y,s,t,lines,sent=1.0):
    c.save(); c.translate(x,y); c.scale(s,s); c.rotate(-.05); glow(c,0,0,700,(.4,.6,1),.4); rrect(c,-300,-560,600,1120,80); fill(c,C(8,8,12)); rrect(c,-272,-530,544,1060,58); fill(c,C(20,22,34))
    tx(c,'group chat',0,-440,46,(1,1,1,1)); y0=-340
    for k,(m,me) in enumerate(lines):
        a=eo((sent*len(lines)-k)*1.5)
        if a<=0: break
        font(c,42); w=c.text_extents(m)[2]+70; xx=250-w if me else -250; rrect(c,xx,y0+(1-a)*40,w,92,40); fill(c,(.15,.45,1,a) if me else (.25,.27,.36,a)); tx(c,m,xx+35,y0+60+(1-a)*40,42,(1,1,1,a),'l'); y0+=124
    c.restore()
