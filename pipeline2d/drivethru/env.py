from art import *
def glow(ctx,x,y,r,col,a=0.35):
    g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,col[0],col[1],col[2],a); g.add_color_stop_rgba(1,col[0],col[1],col[2],0)
    ctx.set_source(g); ctx.rectangle(x-r,y-r,2*r,2*r); ctx.fill()
def neon_text(ctx,s,x,y,size,col,on=1.0):
    if on>0.5:
        for k,a in ((26,0.18),(14,0.3)): text(ctx,s,x,y,size,col=(col[0],col[1],col[2],0),stroke=(col[0],col[1],col[2],a),sw=k)
        text(ctx,s,x,y,size,col=lt(col,0.55),stroke=col,sw=4)
    else: text(ctx,s,x,y,size,col=C(70,60,80),stroke=OL,sw=4)
def ground(ctx,y0,col=C(70,62,95)):
    ctx.rectangle(0,y0,W,H-y0); ctx.set_source_rgba(*col); ctx.fill()
    ctx.set_source_rgba(*dk(col,0.85)); ctx.rectangle(0,y0,W,14); ctx.fill()
# ---------- car interior (camera on dashboard facing both) ----------
def car_interior(ctx,t,boy_kw,you_kw,boy_body=None,you_body=None):
    # rear window view
    ctx.set_source_rgba(*C(30,24,60)); ctx.paint()
    rrect(ctx,120,330,840,560,120); ctx.save(); ctx.clip(); sky(ctx,t)
    for i,x in enumerate((200,520,860)):
        ctx.rectangle(x-6,560,12,330); ctx.set_source_rgba(*C(40,35,60)); ctx.fill(); glow(ctx,x,560,140,(1,0.85,0.5),0.45); ell(ctx,x,560,26,14); ctx.set_source_rgba(1,0.95,0.7,1); ctx.fill()
    ctx.rectangle(0,820,W,200); ctx.set_source_rgba(*C(55,48,80)); ctx.fill(); ctx.restore()
    rrect(ctx,120,330,840,560,120); ctx.set_source_rgba(*OL); ctx.set_line_width(14); ctx.stroke()
    # roof liner
    ctx.rectangle(0,0,W,250); ctx.set_source_rgba(*C(70,62,92)); ctx.fill()
    # seats
    for x in (290,790):
        rrect(ctx,x-210,700,420,900,110); fill_ol(ctx,C(60,55,75),shade=shade_right(ctx,x+80,C(60,55,75)))
        rrect(ctx,x-120,560,240,190,60); fill_ol(ctx,C(70,64,86))
    you_body=you_body or {}; boy_body=boy_body or {}
    body(ctx,290,1150,1.0,YOU,**you_body); head(ctx,290,1000,1.0,YOU,**you_kw)
    body(ctx,790,1150,1.0,BOY,**boy_body); head(ctx,790,1000,1.0,BOY,**boy_kw)
    # steering wheel (driver = boy on right)
    ctx.new_path(); ctx.arc(790,1720,300,math.pi*1.08,math.pi*1.92); ctx.set_source_rgba(*OL); ctx.set_line_width(70); ctx.stroke_preserve(); ctx.set_source_rgba(*C(45,40,55)); ctx.set_line_width(52); ctx.stroke()
    # dashboard
    ctx.new_path(); ctx.move_to(0,1640); ctx.curve_to(300,1600,780,1600,W,1640); ctx.line_to(W,H); ctx.line_to(0,H); ctx.close_path(); fill_ol(ctx,C(50,45,65))
    rrect(ctx,420,1690,240,110,20); fill_ol(ctx,C(20,30,40)); text(ctx,'3:07',540,1775,70,col=C(90,240,200),stroke=None)
# ---------- boy close-up at driver window (side window behind) ----------
def window_bg(ctx,t,outside='road'):
    ctx.set_source_rgba(*C(55,48,78)); ctx.paint()
    rrect(ctx,-80,250,1000,900,140); ctx.save(); ctx.clip(); sky(ctx,t)
    if outside=='drive':
        rrect(ctx,560,620,600,700,20); fill_ol(ctx,C(150,80,70))
        neon_text(ctx,'CLUCK',800,760,110,C(255,200,60))
        ground(ctx,1000)
    else:
        moon(ctx,700,450,80); ground(ctx,950)
    ctx.restore()
    rrect(ctx,-80,250,1000,900,140); ctx.set_source_rgba(*OL); ctx.set_line_width(16); ctx.stroke()
    ctx.rectangle(0,1350,W,600); ctx.set_source_rgba(*C(60,55,75)); ctx.fill()
def boy_cu(ctx,t,kw,bkw=None,outside='road',x=540,y=980,s=1.55):
    window_bg(ctx,t,outside)
    body(ctx,x,y+200*s/1.0*0.75,s,BOY,**(bkw or {})); head(ctx,x,y,s,BOY,**kw)
def you_cu(ctx,t,kw,bkw=None,x=540,y=980,s=1.55):
    window_bg(ctx,t,'drive')
    body(ctx,x,y+150*s,s,YOU,**(bkw or {})); head(ctx,x,y,s,YOU,**kw)
# ---------- exterior street sign ----------
def street(ctx,t,lights_on=1.0):
    sky(ctx,t); moon(ctx,860,260,70)
    # closed shops
    for i,(x,w,h,c,nm) in enumerate(((-40,330,520,C(90,80,120),'TACO'),(300,280,600,C(80,95,120),'PIZZA'),(590,520,700,C(150,80,70),None))):
        rrect(ctx,x,1300-h,w,h,10); fill_ol(ctx,c,shade=shade_right(ctx,x+w*0.7,c))
        if nm:
            rrect(ctx,x+30,1300-h+40,w-60,110,14); fill_ol(ctx,C(60,55,70)); text(ctx,nm,x+w/2,1300-h+125,70,col=C(100,95,110))
            rrect(ctx,x+60,1300-h+220,w-120,90,12); fill_ol(ctx,C(40,36,50)); text(ctx,'CLOSED',x+w/2,1300-h+285,48,col=C(220,70,70))
            rrect(ctx,x+50,1300-260,w-100,240,8); fill_ol(ctx,C(35,32,48))
        else:
            glow(ctx,x+w/2,1300-h+150,420,(1,0.7,0.3),0.35*lights_on)
            neon_text(ctx,'CLUCK HUT',x+w/2,1300-h+160,96,C(255,200,60),lights_on)
            neon_text(ctx,'OPEN 24/7',x+w/2,1300-h+300,64,C(255,90,120),lights_on)
            rrect(ctx,x+60,1300-300,w-120,280,8); fill_ol(ctx,C(255,220,140) if lights_on>0.5 else C(50,45,60))
    ground(ctx,1300)
    for k in range(6): rrect(ctx,k*220-((t*0)%220),1560,120,26,8); ctx.set_source_rgba(1,0.9,0.4,0.8); ctx.fill()
# ---------- drive-thru lane wide (side view) ----------
def trash_can(ctx,x,y,s,label=True,lid=0.0):
    ctx.save(); ctx.translate(x,y); ctx.scale(s,s)
    ctx.new_path(); ctx.move_to(-130,-340); ctx.line_to(130,-340); ctx.line_to(110,0); ctx.line_to(-110,0); ctx.close_path(); fill_ol(ctx,C(70,120,95),shade=shade_right(ctx,50,C(70,120,95)))
    for k in (-60,0,60): ctx.move_to(k,-300); ctx.line_to(k*0.85,-30)
    ctx.set_source_rgba(*dk(C(70,120,95),0.75)); ctx.set_line_width(8); ctx.stroke()
    ctx.new_path(); ctx.move_to(-150,-340); ctx.curve_to(-150,-480,150,-480,150,-340); ctx.close_path(); fill_ol(ctx,C(80,135,105))
    rrect(ctx,-75,-430,150,60,20); fill_ol(ctx,C(30,30,40))
    ctx.save(); ctx.translate(0,-430); ctx.rotate(-lid*0.6); rrect(ctx,-72,0,144,56,18); fill_ol(ctx,C(60,105,85)); ctx.restore()
    if label: rrect(ctx,-90,-230,180,80,12); fill_ol(ctx,C(240,240,230)); text(ctx,'TRASH',0,-172,46,col=C(40,40,50))
    ctx.restore()
def speaker(ctx,x,y,s,talk=0.0,lit=1.0):
    ctx.save(); ctx.translate(x,y); ctx.scale(s,s)
    rrect(ctx,-20,-500,40,500,8); fill_ol(ctx,C(60,60,70))
    rrect(ctx,-150,-820,300,360,30); fill_ol(ctx,C(200,50,60),shade=shade_right(ctx,80,C(200,50,60)))
    rrect(ctx,-110,-780,220,160,20); fill_ol(ctx,C(40,40,50))
    for k in range(5): ctx.move_to(-90,-760+k*30); ctx.line_to(90,-760+k*30)
    ctx.set_source_rgba(0.3,0.3,0.36,1); ctx.set_line_width(10); ctx.stroke()
    text(ctx,'ORDER',0,-560,54,col=(1,1,0.9,1)); text(ctx,'HERE',0,-500,54,col=(1,1,0.9,1))
    if talk>0:
        for k in range(3):
            r=60+k*45+talk*20; ctx.new_path(); ctx.arc(150,-700,r,-0.6,0.6); ctx.set_source_rgba(1,1,1,0.7-k*0.2); ctx.set_line_width(10); ctx.stroke()
    ctx.restore()
def car_side(ctx,x,y,s,boy_kw=None,lean=0.0,window=1.0,wopen=False):
    ctx.save(); ctx.translate(x,y); ctx.scale(s,s)
    # body facing right
    ctx.new_path(); ctx.move_to(-520,-60); ctx.line_to(-520,-260); ctx.curve_to(-500,-300,-430,-300,-380,-300); ctx.line_to(-250,-480); ctx.line_to(180,-480); ctx.line_to(330,-300)
    ctx.line_to(500,-280); ctx.curve_to(540,-270,540,-200,530,-60); ctx.close_path(); fill_ol(ctx,C(90,130,210),shade=shade_right(ctx,300,C(90,130,210)))
    # windows
    ctx.new_path(); ctx.move_to(-350,-305); ctx.line_to(-235,-450); ctx.line_to(-40,-450); ctx.line_to(-40,-305); ctx.close_path(); fill_ol(ctx,C(60,70,110))
    ctx.new_path(); ctx.move_to(-10,-305); ctx.line_to(-10,-450); ctx.line_to(165,-450); ctx.line_to(290,-305); ctx.close_path(); fill_ol(ctx,C(25,22,40) if wopen else C(60,70,110))
    if boy_kw is not None:
        ctx.save(); ctx.new_path(); ctx.move_to(-10,-305); ctx.line_to(-10,-460); ctx.line_to(175,-460); ctx.line_to(300,-305); ctx.close_path(); ctx.clip()
        ctx.restore()
    for wx in (-330,330):
        ell(ctx,wx,-60,105,105); fill_ol(ctx,C(35,32,45)); ell(ctx,wx,-60,50,50); fill_ol(ctx,C(170,170,185))
    ell(ctx,505,-230,22,30); ctx.set_source_rgba(1,0.95,0.7,1); ctx.fill()
    ctx.restore()
def boy_leaning(ctx,x,y,s,kw,lean=0.0,arm=None):
    ctx.save(); ctx.translate(x,y); ctx.rotate(-0.25*lean)
    body(ctx,0,140*s,s,BOY,arms=arm or ((0.4,0.4),(0.4,0.4))); head(ctx,0,0,s,BOY,**kw); ctx.restore()
def lane(ctx,t,boy_kw,lean=1.0,labels=True,honk=0.0,arm=None,can_lid=0.0,rac=None,spk_talk=0.0,sign_on=1.0):
    sky(ctx,t); moon(ctx,180,230,60)
    rrect(ctx,380,420,800,900,10); fill_ol(ctx,C(150,80,70),shade=shade_right(ctx,950,C(150,80,70)))
    glow(ctx,760,560,360,(1,0.7,0.3),0.3*sign_on); neon_text(ctx,'CLUCK HUT',760,580,80,C(255,200,60),sign_on)
    rrect(ctx,470,700,260,300,10); fill_ol(ctx,C(255,220,140) if sign_on>0.5 else C(50,45,60))
    ground(ctx,1300)
    # menu board + speaker ahead (right)
    speaker(ctx,930,1520,0.75,talk=spk_talk)
    # car
    car_side(ctx,330,1600,0.72,wopen=True)
    hx=430+90*lean; hy=1330-30*lean
    ctx.save(); ctx.rectangle(0,0,W,1380); ctx.clip()
    ctx.save(); ctx.translate(hx,hy); ctx.rotate(0.5*lean); body(ctx,0,0.38*140,0.38,BOY,arms=arm or ((0.4,0.4),(1.2+0.6*lean,0.3))); ctx.restore()
    ctx.restore()
    head(ctx,hx,hy,0.38,BOY,**boy_kw)
    if honk>0:
        ell(ctx,-40,1520,140,90); ctx.set_source_rgba(1,0.95,0.6,0.5*honk); ctx.fill()
    trash_can(ctx,640,1720,0.62,label=labels,lid=can_lid)
    if rac is not None: raccoon(ctx,640,1720-0.62*470+rac[0],0.42,talk=rac[1])
def can_cu(ctx,t,lid=0.0,label=False,rac=None,knock=0.0):
    ctx.set_source_rgba(*C(55,48,78)); ctx.paint(); sky(ctx,t); ground(ctx,1450)
    trash_can(ctx,540+knock*8*math.sin(t*80),1850,2.3,label=label,lid=lid)
    if rac is not None: raccoon(ctx,540,1850-2.3*470+rac[0],1.25,talk=rac[1])
def speaker_cu(ctx,t,talk=0.0,sign_on=1.0):
    sky(ctx,t); rrect(ctx,600,200,700,1000,10); fill_ol(ctx,C(150,80,70)); neon_text(ctx,'CLUCK',900,420,110,C(255,200,60),sign_on)
    ground(ctx,1400); speaker(ctx,520,1900,1.7,talk=talk)
def menu_cu(ctx,t):
    sky(ctx,t); ground(ctx,1500)
    rrect(ctx,120,380,840,1100,30); fill_ol(ctx,C(40,36,50))
    neon_text(ctx,'MENU',540,520,100,C(255,200,60))
    items=[('NUGGETS x10','$5.99'),('LARGE FRY','$3.49'),('MILKSHAKE','$4.29'),('CLUCK BOX','$8.99'),('SPICY WRAP','$6.49')]
    for i,(a,b) in enumerate(items):
        text(ctx,a,200,680+i*150,58,col=(1,1,1,1),center=False); text(ctx,b,820,680+i*150,58,col=C(255,200,60))
def mirror(ctx,t,honk=0.0):
    ctx.set_source_rgba(*C(60,55,75)); ctx.paint()
    rrect(ctx,90,560,900,420,180); ctx.save(); ctx.clip(); sky(ctx,t)
    rrect(ctx,180,700,720,500,120); fill_ol(ctx,C(200,180,60))
    for x in (300,780): glow(ctx,x,900,200,(1,1,0.8),0.6+0.3*honk); ell(ctx,x,900,60,40); ctx.set_source_rgba(1,1,0.9,1); ctx.fill()
    P=dict(skin=C(230,180,150),hood=C(90,90,110),beanie=None,hair=C(120,70,40),eyes_red=False,brows=C(80,40,20))
    head(ctx,540,760,0.6,P,mouth='yell',lid=0.0,brow=-1.2,talk=0.6+0.4*honk)
    ctx.restore(); rrect(ctx,90,560,900,420,180); ctx.set_source_rgba(*OL); ctx.set_line_width(26); ctx.stroke()
    rrect(ctx,500,300,80,270,20); fill_ol(ctx,C(50,45,60))
