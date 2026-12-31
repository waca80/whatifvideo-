from eng import *; import aka
RP,BP,YP=C(225,24,40),C(40,100,240),C(250,205,40); RS,BS,YS=C(236,120,110),C(120,150,235),C(236,214,110)
B=lambda **k:(lambda c,t,u,l:bathroom(c,t,**k))
def offer(c,t,u,l):
    voidbg(c,t); cloak(c,540,1960,1.3,t,arms=0); e=eo(l*8+.5)
    for sg,col in((-1,RP),(1,BP)):
        x,y=540+sg*(200+130*e),1130-60*e; c.save(); c.translate(x,y); c.rotate(sg*.18); 
        rrect(c,-34,120,68,190,30); fill(c,C(232,226,220)); c.restore(); paper(c,x,y,1.15,col,sg*.18,t)
def twop(only=None):
    def f(c,t,u,l):
        voidbg(c,t,(.5,.02,.05) if only!='b' else (.02,.08,.5))
        if only!='b': paper(c,540 if only else 300,800,1.9 if only else 1.45,RP,-.1,t)
        if only!='r': paper(c,540 if only else 780,800,1.9 if only else 1.45,BP,.1,t)
    return f
def fc(ex,skin=SK,bg=None,col=None,look=0,s=1.35,y=690):
    def f(c,t,u,l):
        if bg: voidbg(c,t,bg)
        else: stall(c,t,lit=.75)
        face(c,540,y,s,t,skin if not callable(skin) else skin(u),ex,look)
        if col: glow(c,540,1500,900,col,.45)
    return f
def sil(c,t,u,l): stall(c,t,red=.6+.4*sin(t*9)**2,shadow=1,latch=1)
def openn(c,t,u,l): bathroom(c,t,red=1,open_=eo(u*2.5),lit=.6+.4*(int(t*11)%3>0)); 
def lurk(c,t,u,l): bathroom(c,t,red=1,open_=1,lit=.45); c.save(); c.rectangle(450,440,364,960); c.clip(); cloak(c,640,1440,.82,t); c.restore()
def msk(sm=0,s=1.9):
    def f(c,t,u,l): voidbg(c,t); mask(c,540,700,s,t,.12*sin(t*1.5),1,sm)
    return f
def toilet(c,t,u,l):
    lin(c,0,0,0,H,(0,C(40,72,72)),(1,C(14,26,30))); c.paint()
    for j in range(20): c.move_to(-200,j*110); c.line_to(1300,j*110); c.move_to(j*110-300,0); c.line_to(j*110-300,H)
    stroke(c,(0,0,0,.25),5); rrect(c,300,330,480,420,30); fill(c,C(150,172,172)); rrect(c,330,300,420,60,20); fill(c,C(200,206,204))
    d=eo(l*6); 
    c.save(); c.translate(540,760+170*d); c.rotate(pi); boy(c,0,0,.001,t); c.restore()
    c.save(); c.translate(540,150+110*d+12*sin(t*28)); c.scale(1.25,1.25)
    for sg in (-1,1): c.save(); c.translate(sg*34,190); c.rotate(pi+sg*(.25+.35*sin(t*24+sg))); rrect(c,-26,0,52,170,20); fill(c,C(30,34,66)); rrect(c,-24,160,64,34,12); fill(c,C(235,235,240)); c.restore()
    rrect(c,-90,180,180,330,50); fill(c,C(236,238,246)); rrect(c,20,180,70,330,40); fill(c,(0,0,.1,.18)); c.restore()
    ell(c,540,900,300,120); fill(c,C(240,243,240)); ell(c,540,890,250,88); fill(c,C(90,170,190)); 
    ell(c,540,850,120,80); fill(c,C(26,20,30))
    c.move_to(240,905); c.curve_to(260,1230,400,1260,420,1420); c.line_to(660,1420); c.curve_to(680,1260,820,1230,840,905); c.curve_to(760,1050,320,1050,240,905); fill(c,C(228,232,230))
    r=random.Random(int(t*20))
    for k in range(26): a=r.uniform(pi,2*pi); q=r.uniform(100,420); ell(c,540+q*cos(a),880+q*sin(a),r.uniform(5,16),r.uniform(5,16)); fill(c,(.7,.92,1,.9))
def drag(c,t,u,l):
    bathroom(c,t,lit=.5,open_=0); ell(c,540,1690,60+430*eo(u*2.5),20+130*eo(u*2.5)); fill(c,C(4,0,6)); glow(c,540,1700,520,(1,.05,.1),.7)
    c.save(); c.rectangle(-300,-300,1700,1995); c.clip(); boy(c,540,1700+520*ease((u-.25)*1.5),1.15,t,scared=1,arms=(2.7+.3*sin(t*30),-2.7+.3*sin(t*33))); c.restore()
    for k in range(5): 
        x=300+k*120; c.move_to(x,1760); c.curve_to(x+20*sin(t*9+k),1650,x-20,1600,x+(540-x)*.35,1560+30*sin(t*12+k)); stroke(c,C(190,14,30),30)
def pit(c,t,u,l): voidbg(c,t,(.7,.03,.05)); boy(c,540,1000+300*u,1.5*(1-.75*u),t,scared=1,arms=(2.4+.5*sin(t*25),-2.4-.5*sin(t*25)))
def reveal(c,t,u,l): bathroom(c,t,red=.6,lit=.55,open_=1); cloak(c,540,1760,1.18,t,arms=.1)
def walk(c,t,u,l): bathroom(c,t,lit=.8); boy(c,220+260*u,1700,1.1,t,run=.35,face_='right',scared=.2)
def date(c,t,u,l):
    lin(c,0,0,0,H,(0,C(60,44,30)),(1,C(18,12,10))); c.paint(); c.save(); c.translate(540,820); c.rotate(-.05+.02*u); rrect(c,-400,-560,800,1010,8); fill(c,C(222,204,168)); c.rectangle(-350,-510,700,640); fill(c,C(96,84,66)); c.save(); c.rectangle(-350,-510,700,640); c.clip(); lin(c,0,-500,0,130,(0,C(150,134,108)),(1,C(60,50,38))); c.paint()
    for k in range(5): boy(c,-270+k*135,130+(k%2)*16,.72,t*.2+k,scared=.7,skin=C(200,180,146),shirt=C(210,196,168))
    cloak(c,190,150,.52,t); c.rectangle(-350,-510,700,640); fill(c,(.5,.38,.2,.35)); c.restore(); tx(c,'JAPAN, 1930s',0,300,110,C(60,36,24),f='Anton',bold=False); c.restore()
def cards(only=None):
    def f(c,t,u,l):
        lin(c,0,0,W,H,(0,C(20,70,74)),(1,C(8,20,30))); c.paint(); glow(c,540,700,900,(.6,1,.9),.25)
        for x,col,rt,o in((330,RP,-.12,'r'),(750,BP,.12,'b')):
            p=eo(l*5-(0 if o=='r' else .4)); c.save(); c.translate(x,820+700*(1-p)); c.rotate(rt+.03*sin(t*4)); c.scale(1.25 if only==o else 1,1.25 if only==o else 1); rrect(c,-180,-180,360,360,20); fill(c,mix(col,(0,0,0,1),.45)); rrect(c,-180,-196,360,360,20); lin(c,-180,-196,180,170,(0,mix(col,(1,1,1,1),.25)),(1,col)); c.fill()
            poly(c,[(-180,-196),(180,164),(-180,164)]); fill(c,(0,0,0,.13)); c.restore()
    return f
def suit(c,t,u,l):
    lin(c,0,0,0,H,(0,C(30,60,70)),(1,C(10,18,28))); c.paint()
    for k in range(6): c.rectangle(k*220-60,0,30,1500); fill(c,(0,0,0,.25))
    c.rectangle(-200,1400,1600,700); fill(c,C(20,26,34)); 
    rrect(c,300,650,480,1000,120); fill(c,C(58,62,72)); poly(c,[(470,650),(610,650),(540,960)]); fill(c,C(240,240,245)); poly(c,[(522,690),(558,690),(572,900),(540,950),(508,900)]); fill(c,C(150,20,30)); ell(c,540,470,150,180); fill(c,C(16,18,24)); ell(c,540,470,150,180); lin(c,390,0,690,0,(0,(1,1,1,.12)),(1,(0,0,0,.4))); c.fill(); tx(c,'?',540,540,210,(1,1,1,.85),f='Anton',bold=False)
    for sg,col in((-1,RP),(1,BP)): c.save(); c.translate(540+sg*300,1000-20*sin(t*5)); c.rotate(sg*.2); rrect(c,-105,-105,210,210,14); fill(c,col); c.restore()
def confirmed(c,t,u,l):
    cards()(c,t,1,5); a=eo(l*6); c.save(); c.translate(540,780); c.rotate(-.14); c.scale(2-a,2-a); rrect(c,-430,-120,860,240,20); fill(c,(0,0,0,.6)); rrect(c,-430,-120,860,240,20); stroke(c,C(255,214,50),16); tx(c,'CONFIRMED',0,64,170,C(255,214,50),f='Anton',bold=False); c.restore()
def vanish(c,t,u,l): holder(c,t,empty=False,drop=ease(u*1.6))
def crossed(c,t,u,l):
    twop()(c,t,u,l); 
    for j,x in enumerate((300,780)):
        a=eo(l*7-j*.8)
        if a>0:
            c.move_to(x-170,630); c.line_to(x-170+340*a,630+340*a); c.move_to(x+170,630); c.line_to(x+170-340*a,630+340*a); stroke(c,(1,1,1,1),38)
def sayno(c,t,u,l):
    stall(c,t,shadow=1-ease(u*1.4),red=.8*(1-u)); face(c,540,1080,1.0,t,SK,'deadpan')
def runr(c,t,u,l):
    c.save(); o=(l*1100)%392; c.translate(-o+100,0); bathroom(c,t,lit=.8); c.restore(); boy(c,480+80*u,1700,1.2,t,run=1,face_='right'); 
    for k in range(9): r=random.Random(k); y=r.uniform(700,1700); x=(r.uniform(0,W)-l*3200)%1500-200; c.rectangle(x,y,260,6); fill(c,(1,1,1,.25))
def sink(c,t,u,l):
    lin(c,0,0,0,H,(0,C(50,90,90)),(1,C(16,30,34))); c.paint(); rrect(c,190,180,700,620,20); fill(c,C(130,160,165)); c.save(); rrect(c,205,195,670,590,14); c.clip(); lin(c,205,195,875,785,(0,C(90,130,134)),(1,C(30,54,60))); c.paint(); face(c,430,640,.62,t,SK,'deadpan',look=.6); mask(c,730,420,.52+.12*u,t); c.restore()
    c.rectangle(520,850,40,110); fill(c,C(180,186,188)); rrect(c,470,840,180,40,18); fill(c,C(196,202,204)); c.move_to(640,870); c.line_to(640,1130); stroke(c,(.7,.92,1,.7),22); ell(c,540,1130,400,110); fill(c,C(232,236,234)); ell(c,540,1120,330,72); fill(c,C(120,180,195)); c.rectangle(500,1230,80,700); fill(c,C(200,206,204))
def runaway(c,t,u,l): bathroom(c,t,lit=.7,red=.8,open_=1); cloak(c,632,1440,.72,t,arms=.6); boy(c,330-160*u,1760+80*u,1.15+.3*u,t,run=1,face_='left')
def stalls(c,t,u,l):
    bathroom(c,t,lit=.9,open_=eo(u*1.5))
    for x in(60,-330,840): tx(c,'X',x+182,760,170,C(220,40,50),f='Anton',bold=False)
def darkmask(c,t,u,l): c.set_source_rgb(0,0,0); c.paint(); mask(c,540,740,1.0+1.0*u,t,0,1.0,u)
S=[
('h1',0,offer,(1.0,1.1,540,860),'hit scr'),('h1',2,twop('b'),(1,1.1,540,860),'hit'),('h1',3.01e-9+.0,offer,(1,1,540,860),'') ,
('h2',0,openn,(1.1,1.4,640,950),'bang'),('h2',4,msk(1),(1,1.35,540,860,.4),'hit scr'),
('a1',0,walk,(1.0,1.1,540,960),''),('a1',4,B(lit=.8),(1.25,1.9,632,900),'drip'),('a1',6,holder,(1.0,1.25,540,820),'ding'),
('a2',0,fc('deadpan',look=0),(1,1.1,540,800),''),('a2',4,sil,(1.0,1.3,540,1150),'bang'),('a2',6,fc('scared',look=0),(1.1,1.25,540,800),'hit'),
('a3',0,lurk,(1.2,1.7,640,760),'hit'),
('b1',0,twop('r'),(1,1.2,540,840),'ding'),('b1',3,fc('scream',skin=lambda u:mix(SK,RS,ease(u*2)),bg=(.9,.02,.05),col=(1,0,.05)),(1.05,1.3,540,840,.7),'hit scr'),('b1',6,msk(1,1.7),(1.1,1.3,540,800),'hit'),
('b2',0,twop('b'),(1,1.2,540,840),'ding'),('b2',4,fc('choke',skin=lambda u:mix(SK,BS,ease(u*1.4)),bg=(.03,.12,.8)),(1.0,1.35,540,820,.5),'hit'),('b2',7,msk(1,1.7),(1,1.25,540,800),'hit'),
('b3',0,fc('smug',skin=SK),(1,1.15,540,800),''),('b3',4,fc('smug',skin=YS,bg=(.7,.5,.03)),(1.15,1.3,540,800),'ding'),
('b4',0,toilet,(1.0,1.15,540,800,.6),'hit splash'),('b4',7,msk(0,1.7),(1.0,1.2,540,800),''),('b4',9,toilet,(1.3,1.5,540,820,.5),'splash'),
('b5',0,fc('scared'),(1,1.15,540,800),''),('b5',3,drag,(1.0,1.1,540,1250,.6),'hit bang'),('b5',7,pit,(1,1.2,540,960,.4),'hit scr'),
('c1',0,reveal,(1.0,1.12,540,960),'hit'),('c1',5,msk(0,1.5),(1.0,1.3,540,820),''),('c1',8,date,(1.0,1.12,540,840),'ding'),('c1',15,lurk,(1.0,1.35,640,850),'hit'),
('c2',0,fc('deadpan',look=1),(1,1.1,540,800),''),('c2',6,suit,(1,1.15,540,800),'hit'),('c2',8,cards('r'),(1,1.1,540,820),'ding'),('c2',11,cards('b'),(1,1.1,540,820),'ding'),('c2',13,confirmed,(1,1.12,540,800),'hit'),
('d1',0,sil,(1.1,1.3,540,1000),'bang'),('d1',7,vanish,(1.0,1.2,540,800),''),('d1',11,holder,(1.2,1.4,540,800),'hit'),
('d2',0,crossed,(1,1.12,540,820),'hit'),
('d3',0,fc('deadpan'),(1.1,1.25,540,800),''),('d3',5,sayno,(1,1.12,540,960),'ding'),
('d4',0,runr,(1,1.05,540,1050,.3),'run hit'),('d4',3,sink,(1.0,1.15,540,760),'drip'),('d4',7,runaway,(1,1.1,540,1050,.5),'run hit'),
('e1',0,walk,(1.2,1.3,540,1050),''),('e1',5,stalls,(1.0,1.25,600,900),'bang'),('e1',11,fc('scared'),(1.2,1.3,540,800),''),('e1',14,darkmask,(1,1,540,860),''),
]
S=[q for q in S if not (q[0]=='h1' and q[1]==.0+3.01e-9)]
v=Video('aka',aka,S,{'h1':.12,'a3':.12},tail=0.0)
if __name__=='__main__': main(v,'Legend_Red_Or_Blue_Paper.mp4')
