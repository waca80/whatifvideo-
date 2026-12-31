from eng import *; import teke
def behind(c,t,u,l): alley(c,t,off=t*.8); approach(c,540,1330+330*eo(u),.32+1.0*eo(u)**1.5,t); 
def chase(sp=1.3,s=1.25):
    def f(c,t,u,l):
        o=(l*1000)%1200; c.save(); c.translate(-o,0); night(c,t,1450); c.translate(1200,0); night(c,t,1450,moon=None); c.restore(); c.rectangle(-600,1450,W+1200,900); lin(c,0,1450,0,2100,(0,C(46,50,96)),(1,C(14,16,38))); c.fill()
        for k in range(10): r=random.Random(k); y=r.uniform(1000,1800); x=(r.uniform(0,W)-l*3400)%1500-250; c.rectangle(x,y,280,6); fill(c,(1,1,1,.22))
        crawler(c,330+130*u,1640,s,t,sp); boy(c,850,1620,.95,t,run=1,face_='right')
    return f
def crawl(z=1.6): return lambda c,t,u,l:(alleyside(c,t),crawler(c,380+260*u,1620,z,t,.9))
def alleyside(c,t):
    night(c,t,1300); c.rectangle(-600,1300,W+1200,1200); lin(c,0,1300,0,2100,(0,C(48,52,100)),(1,C(14,16,38))); c.fill(); streetlamp(c,120,1480,800,.7+.3*(int(t*9)%4>0),t); fog(c,t,1500)
def elbow(c,t,u,l):
    alleyside(c,t); crawler(c,300,1330,3.1,t,1.1); p=abs(sin(t*11*1.1))
    if p<.45:
        for k in range(9): a=pi+k*pi/8; c.move_to(640+80*cos(a),1370); c.line_to(640+300*cos(a),1370+230*sin(a)*.6)
        stroke(c,(1,1,1,.7),10)
def fb(ex,look=0,bg=None,s=1.35): 
    def f(c,t,u,l):
        if bg: voidbg(c,t,bg)
        else: alley(c,t,0)
        if ex=='scared' and not bg: approach(c,860,1130,.34,t)
        face(c,540,690,s,t,SK,ex,look)
    return f
def gh(m0=0,m1=0,s=1.7,bg=(.08,.12,.45)): 
    def f(c,t,u,l): voidbg(c,t,bg); hairghost(c,540,720,s,t,m0+(m1-m0)*eo(u*2))
    return f
def girl(c,t,u,l):
    tracks(c,t); c.save(); c.translate(540,1560); c.scale(1.15,1.15)
    for sg in(-1,1): rrect(c,sg*34-16,-190,32,190,12); fill(c,C(200,208,228)); rrect(c,sg*34-24,-22,48,26,10); fill(c,C(20,20,30))
    poly(c,[(-66,-300),(66,-300),(108,-150),(-108,-150)]); fill(c,C(24,30,70)); rrect(c,-70,-450,140,170,36); fill(c,C(226,230,245)); poly(c,[(-60,-448),(60,-448),(0,-360)]); fill(c,C(34,42,96)); ell(c,0,-368,16,12); fill(c,C(200,30,46))
    for sg in(-1,1): c.move_to(sg*66,-420); c.line_to(sg*86,-280); stroke(c,C(226,230,245),34)
    c.move_to(-110,-540); c.curve_to(-120,-700,120,-700,110,-540); c.line_to(118,-380); c.line_to(-118,-380); c.close_path(); fill(c,C(12,12,24)); ell(c,0,-530,84,92); fill(c,C(224,206,196)); c.move_to(-90,-530); c.curve_to(-80,-650,80,-650,90,-530); c.line_to(40,-570); c.line_to(-10,-560); c.close_path(); fill(c,C(12,12,24))
    for sg in(-1,1): ell(c,sg*32,-515,11,13); fill(c,C(14,12,26))
    c.restore()
def train(c,t,u,l):
    tracks(c,t,.15+.85*u**1.3)
    if u>.82: c.set_source_rgba(1,1,1,(u-.82)/.18); c.paint()
def black(c,t,u,l): voidbg(c,t,(.02,.03,.1)); crawler(c,540,1200,1.5*eo(l*5+.4),t,.6)
def legs(c,t,u,l):
    voidbg(c,t,(.6,.03,.06)); c.save(); c.translate(540,1500); c.scale(2.2,2.2)
    for sg in(-1,1): c.save(); c.translate(sg*44,-440); c.rotate(sg*.05*sin(t*30)); rrect(c,-34,0,68,300,28); fill(c,C(30,34,66)); rrect(c,-28,280,56,130,14); fill(c,C(24,28,56)); rrect(c,-36,395,90,40,16); fill(c,C(235,235,240)); c.restore()
    c.restore(); a=eo(l*4)
    for r_ in(1,): 
        ell(c,540,960,520-160*a,520-160*a); stroke(c,C(255,60,70),16)
        for q in range(4): b=q*pi/2; R=520-160*a; c.move_to(540+(R-60)*cos(b),960+(R-60)*sin(b)); c.line_to(540+(R+70)*cos(b),960+(R+70)*sin(b))
        stroke(c,C(255,60,70),16)
def calendar(c,t,u,l):
    voidbg(c,t,(.1,.12,.4)); c.save(); c.translate(540,760); c.rotate(-.03); rrect(c,-380,-440,760,880,24); fill(c,C(240,238,230)); rrect(c,-380,-440,760,170,24); fill(c,C(200,30,44)); tx(c,'30 DAYS',0,-312,120,(1,1,1,1),f='Anton',bold=False); n=int(30*eo(u*1.1))
    for k in range(30):
        x=-300+(k%6)*120; y=-190+(k//6)*120; tx(c,str(k+1),x,y+18,54,C(40,40,60),f='Anton',bold=False)
        if k<n: c.move_to(x-38,y-38); c.line_to(x+38,y+38); c.move_to(x+38,y-38); c.line_to(x-38,y+38)
    stroke(c,C(210,24,40),11); c.restore()
def you(c,t,u,l):
    voidbg(c,t,(.6,.02,.05)); approach(c,540,1230,1.0+.35*u,t)
def rules(n):
    def f(c,t,u,l):
        voidbg(c,t,(.06,.09,.3)); a=['Meishin Expressway','Kashima Reiko','Mask. Death. Demon.']; q=['Where are my legs?','Who told you that?','Do you know my name?']
        tx(c,'SAVE THIS',540,330,120,C(255,214,50),stroke=(0,0,0,1),sw=16,f='Anton',bold=False)
        for k in range(3):
            y=420+k*290; rrect(c,90,y,900,250,34); fill(c,C(16,20,48) if k<n else C(12,13,28)); rrect(c,90,y,900,250,34); stroke(c,C(255,60,70) if k==n-1 else C(50,60,110),7); tx(c,str(k+1),170,y+165,130,C(255,60,70),f='Anton',bold=False); tx(c,q[k],260,y+90,52,(.75,.8,1,1),'l')
            tx(c,a[k] if k<n else '???',260,y+185,70,(1,1,1,1),'l',f='Anton',bold=False)
    return f
def sign(c,t,u,l):
    night(c,t,1500); c.rectangle(-300,1400,W+600,900); fill(c,C(30,32,64)); poly(c,[(380,1400),(700,1400),(1300,2300),(-220,2300)]); fill(c,C(48,50,84)); c.rectangle(170,900,30,560); c.rectangle(880,900,30,560); fill(c,C(90,96,130))
    rrect(c,90,520,900,420,30); fill(c,C(16,120,72)); rrect(c,108,538,864,384,22); stroke(c,(1,1,1,1),9); c.select_font_face('IPAGothic'); 
    tx(c,'名神高速道路',540,680,118,(1,1,1,1),f='IPAGothic'); tx(c,'MEISHIN EXPRESSWAY',540,820,82,(1,1,1,1),f='Anton',bold=False)
    glow(c,540+900*sin(t*3),1500,300,(1,.9,.6),.5)
def nametag(txt,col,x=False):
    def f(c,t,u,l):
        voidbg(c,t,(.06,.09,.35)); a=eo(l*8); c.save(); c.translate(540,760); c.scale(1.4-.4*a,1.4-.4*a); c.rotate(-.04); rrect(c,-450,-210,900,420,30); fill(c,C(238,234,222)); tx(c,txt,0,60,150,col,f='Anton',bold=False)
        if x: c.move_to(-430,-190); c.line_to(430,190); c.move_to(430,-190); c.line_to(-430,190); stroke(c,C(230,20,36),36)
        c.restore()
    return f
def trap(c,t,u,l): 
    gh(0,.9,1.9,(.6,.02,.05))(c,t,u,l); c.save(); c.translate(540,300); c.rotate(-.06); tx(c,"IT'S A TRAP",0,0,170,C(255,214,50),stroke=(0,0,0,1),sw=22,f='Anton',bold=False); c.restore()
def mdd(n):
    def f(c,t,u,l):
        voidbg(c,t,(.5,.02,.05))
        for k,(kj,en) in enumerate((('仮','MASK'),('死','DEATH'),('魔','DEMON'))):
            if k<=n: a=eo(l*8) if k==n else 1; y=420+k*330; tx(c,kj,330,y+60,240*(1.3-.3*a),C(255,60,70,a),f='IPAGothic'); tx(c,en,500,y+30,170,(1,1,1,a),'l',f='Anton',bold=False)
    return f
def leave(c,t,u,l): alleyside(c,t); crawler(c,600+700*u,1560,1.1*(1-.3*u),t,.8); 
def relief(c,t,u,l): alley(c,t,0); face(c,540,690,1.35,t,SK,'deadpan')
def send(c,t,u,l): voidbg(c,t,(.1,.15,.5)); phone(c,540,800,1.2,t,[('watch this rn',True),('why',False),('no reason',True),('bro',False),('BRO.',False)],u*1.5+.25)
def friend(c,t,u,l): bedroom(c,t); boy(c,500,1500,1.0,t,scared=1); approach(c,860,1640,.42+.12*u,t)
def bed(c,t,u,l):
    bedroom(c,t); ell(c,250,1040,105,95); fill(c,SK); c.move_to(150,1060); c.curve_to(120,900,330,890,350,1010); c.curve_to(300,985,220,985,150,1060); fill(c,C(26,20,30))
    for x in(255,310): c.move_to(x-18,1050); c.line_to(x+14,1050+3*sin(t)); 
    stroke(c,C(24,16,20),7)
def under(c,t,u,l):
    bed(c,t,u,l); a=ease(u*2)
    for sg in(-1,1): glow(c,560+sg*36,1478,70,(1,1,1),.9*a); ell(c,560+sg*36,1478,11,9); fill(c,(1,1,1,a))
    if u>.35:
        for q in range(4): c.move_to(700,1500); c.line_to(770+10*q,1560+18*q-30); 
        stroke(c,C(170,182,214),16)
S=[
('h1',0,behind,(1,1.05,540,1000,.5),'teks scr hit'),('h1',5,fb('scared',look=.9),(1,1.15,540,760),'teks'),('h1',8,gh(.2,1),(1,1.25,540,760,.6),'hit scr'),
('h2',0,elbow,(1,1.12,600,1000,.3),'teks hit'),('h2',3,crawl(1.5),(1,1.1,540,1200),'teks'),
('a1',0,gh(0,.15),(1,1.2,540,740),'hit'),('a1',5,girl,(1,1.2,540,1100),''),('a1',9,train,(1,1.05,540,960,.5),'horn'),('a1',14,black,(1,1.12,540,960),'hit'),
('a2',0,crawl(1.35),(1,1.12,540,1200),'teks'),('a2',6,legs,(1,1.1,540,900),'ding'),('a2',10,chase(1.6),(1,1.08,560,1150,.4),'teks hit'),
('a3',0,gh(0,.3,1.9),(1,1.15,540,760),''),('a3',5,legs,(1.1,1.4,540,960,.6),'hit scr'),
('b1',0,relief,(1,1.12,540,760),''),('b1',5,gh(0,.5,1.4),(1,1.2,540,760),'hit'),('b1',12,calendar,(1,1.1,540,780),'ding'),('b1',15,you,(1,1.1,540,860,.4),'hit teks'),
('b2',0,you,(1.1,1.35,540,860,.8),'hit scr'),
('b3',0,relief,(1.1,1.2,540,740),''),('b3',3,rules(0),(1,1.06,540,960),'ding'),('b3',5,gh(.5,1,1.8,(.6,.02,.05)),(1,1.2,540,760,.5),'hit'),
('c1',0,gh(.3,.6,1.9),(1,1.2,540,760),'hit'),
('c2',0,sign,(1,1.12,540,800),'ding'),('c2',4,rules(1),(1.05,1.08,540,960),'ding'),
('c3',0,gh(.3,.7,2.1,(.3,.02,.3)),(1,1.2,540,760),'hit'),
('c4',0,nametag('KASHIMA REIKO',C(20,24,50)),(1,1.1,540,780),'ding'),('c4',2,rules(2),(1.05,1.08,540,960),'ding'),
('c5',0,gh(.4,.8,2.4,(.6,.02,.05)),(1,1.25,540,760),'hit'),
('c6',0,trap,(1,1.12,540,760,.5),'hit scr'),('c6',4,nametag('KASHIMA',C(20,24,50),True),(1,1.12,540,780,.4),'bang'),('c6',10,mdd(0),(1,1.03,540,860),'hit'),('c6',11,mdd(1),(1,1.03,540,860),'hit'),('c6',12,mdd(2),(1,1.03,540,860),'hit'),
('d1',0,rules(3),(1,1.06,540,960),'ding'),('d1',5,leave,(1,1.08,540,1150),'teks'),
('d2',0,relief,(1.1,1.2,540,740),''),('d2',6,send,(1,1.1,540,800),'ding'),
('d3',0,send,(1.15,1.2,540,760),'ding'),('d3',4,friend,(1,1.15,600,1150),'teks'),('d3',8,gh(.6,1,1.8),(1,1.25,540,760,.5),'hit scr'),
('e1',0,bed,(1,1.2,480,1050),''),('e1',5,under,(1.1,1.35,560,1300),'drip'),('e1',8,under,(1.7,2.1,580,1440),'teks'),
]
v=Video('teke',teke,S,{'h1':.35,'h2':.1,'c1':.12,'c3':.12,'c5':.12,'e1':.35},lead=.12,tail=0)
if __name__=='__main__': main(v,"Legend_Dont_Turn_Around.mp4")
