from art import *
import random
def glow(c,x,y,r,col,a=0.35):
    g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,col[0],col[1],col[2],a); g.add_color_stop_rgba(1,col[0],col[1],col[2],0)
    c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill()
def neon_text(c,s,x,y,size,col,on=1.0):
    if on>0.5:
        for k,a in ((30,0.16),(16,0.3)): text(c,s,x,y,size,col=(col[0],col[1],col[2],0),stroke=(col[0],col[1],col[2],a),sw=k)
        text(c,s,x,y,size,col=lt(col,0.6),stroke=col,sw=4)
    else: text(c,s,x,y,size,col=C(80,70,90),stroke=OL,sw=5)
def lingrad(c,x0,y0,x1,y1,stops):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for o,col in stops: g.add_color_stop_rgba(o,*col)
    c.set_source(g)
def bricks(c,x,y,w,h,col,bw=110,bh=48,seed=1,line=None):
    c.save(); c.rectangle(x,y,w,h); c.clip()
    c.set_source_rgba(*dk(col,0.72)); c.paint()
    r=random.Random(seed)
    for j in range(int(h/bh)+2):
        off=(bw/2)*(j%2)
        for i in range(-1,int(w/bw)+2):
            f=r.uniform(0.9,1.08); rrect(c,x+i*bw+off+4,y+j*bh+4,bw-8,bh-8,6); c.set_source_rgba(*[min(1,v*f) for v in col[:3]],1); c.fill()
    c.restore()
def planks(c,x,y,w,h,col,ph=60):
    c.save(); c.rectangle(x,y,w,h); c.clip(); c.set_source_rgba(*col); c.paint()
    for j in range(int(h/ph)+1):
        c.move_to(x,y+j*ph); c.line_to(x+w,y+j*ph); c.set_source_rgba(*dk(col,0.8)); c.set_line_width(4); c.stroke()
    c.restore()
def nightsky(c,x,y,w,h,t,moonp=None,seed=3):
    c.save(); c.rectangle(x,y,w,h); c.clip()
    lingrad(c,0,y,0,y+h,[(0,C(22,20,58)),(0.7,C(60,45,110)),(1,C(120,70,130))]); c.paint()
    r=random.Random(seed)
    for i in range(int(w*h/9000)):
        sx=r.uniform(x,x+w); sy=r.uniform(y,y+h*0.75); rr=r.uniform(1.5,3.6); a=0.5+0.5*math.sin(t*2+i)
        ell(c,sx,sy,rr,rr); c.set_source_rgba(1,1,0.9,0.35+0.55*a); c.fill()
    if moonp: moon(c,*moonp)
    c.restore()
def city(c,x,y,w,h,seed=5):
    r=random.Random(seed); xx=x
    while xx<x+w:
        bw=r.uniform(60,140); bh=r.uniform(0.3,0.9)*h
        c.rectangle(xx,y+h-bh,bw,bh); c.set_source_rgba(*C(38,32,70)); c.fill()
        for wy in range(int(y+h-bh+15),int(y+h-10),30):
            for wx in range(int(xx+10),int(xx+bw-15),26):
                if r.random()<0.35: c.rectangle(wx,wy,12,16); c.set_source_rgba(1,0.85,0.45,0.9); c.fill()
        xx+=bw+r.uniform(4,20)
def lamp(c,x,y,h,on=1.0):
    rrect(c,x-9,y-h,18,h,6); fill_ol(c,C(55,50,70),lw=6)
    c.move_to(x,y-h); c.curve_to(x,y-h-60,x+90,y-h-60,x+110,y-h-20); c.set_source_rgba(*OL); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgba(*C(55,50,70)); c.set_line_width(12); c.stroke()
    if on:
        c.save(); c.move_to(x+90,y-h-10); c.line_to(x-90,y); c.line_to(x+330,y); c.close_path()
        g=cairo.LinearGradient(0,y-h,0,y); g.add_color_stop_rgba(0,1,0.9,0.6,0.28); g.add_color_stop_rgba(1,1,0.9,0.6,0.04); c.set_source(g); c.fill(); c.restore()
        glow(c,x+110,y-h-10,90,(1,0.9,0.6),0.6)
    ell(c,x+110,y-h-14,30,14); fill_ol(c,C(255,240,190) if on else C(90,90,100),lw=6)
def bush(c,x,y,s):
    for dx,dy,r in ((-60,0,60),(0,-30,75),(65,0,60)): ell(c,x+dx*s,y+dy*s,r*s,r*s*0.85); fill_ol(c,C(45,95,80),lw=8)
    for dx,dy,r in ((-20,-50,22),(40,-35,18)): ell(c,x+dx*s,y+dy*s,r*s,r*s*0.7); c.set_source_rgba(*C(70,130,100)); c.fill()
# ---------------- building (drive thru) ----------------
def building(c,x,y,w,h,t,sign_on=1.0,clerk=True):
    bricks(c,x,y,w,h,C(150,78,70),seed=7)
    rrect(c,x,y,w,h,4); c.set_source_rgba(*OL); c.set_line_width(12); c.stroke()
    # roof band
    rrect(c,x-30,y-60,w+60,90,12); fill_ol(c,C(230,190,70));
    for k in range(int((w+60)/60)): c.rectangle(x-30+k*60,y-60,30,90); c.set_source_rgba(0.9,0.25,0.25,1); c.fill()
    rrect(c,x-30,y-60,w+60,90,12); c.set_source_rgba(*OL); c.set_line_width(10); c.stroke()
    # sign
    if sign_on>0.5: glow(c,x+w/2,y+150,w*0.6,(1,0.75,0.3),0.35)
    rrect(c,x+w/2-280,y+70,560,170,24); fill_ol(c,C(45,30,40))
    neon_text(c,'CLUCK HUT',x+w/2,y+190,100,C(255,205,70),sign_on)
    # window
    wx,wy,ww,wh=x+70,y+330,w*0.45,330
    rrect(c,wx,wy,ww,wh,10); fill_ol(c,C(255,214,140) if sign_on>0.5 else C(45,40,55),lw=12)
    if sign_on>0.5:
        lingrad(c,0,wy,0,wy+wh,[(0,C(255,235,180)),(1,C(240,170,90))]); rrect(c,wx+8,wy+8,ww-16,wh-16,6); c.fill()
        if clerk:
            ell(c,wx+ww*0.6,wy+wh*0.55,55,60); c.set_source_rgba(0.55,0.35,0.3,0.6); c.fill(); rrect(c,wx+ww*0.6-80,wy+wh*0.72,160,140,40); c.fill()
        for k in range(3): rrect(c,wx+20+k*70,wy+30,50,26,6); c.set_source_rgba(0.9,0.4,0.3,0.6); c.fill()
    c.move_to(wx+ww/2,wy); c.line_to(wx+ww/2,wy+wh); c.set_source_rgba(*OL); c.set_line_width(10); c.stroke()
    rrect(c,wx-20,wy+wh-10,ww+40,34,8); fill_ol(c,C(200,200,210))
    # awning
    c.new_path(); c.move_to(wx-40,wy-20); c.line_to(wx+ww+40,wy-20); c.line_to(wx+ww+20,wy-90); c.line_to(wx-20,wy-90); c.close_path(); fill_ol(c,C(220,60,60))
    for k in range(6): c.rectangle(wx-30+k*(ww+60)/6,wy-88,(ww+60)/12,66); c.set_source_rgba(1,1,1,0.85); c.fill()
# ---------------- props ----------------
def trash_can(c,x,y,s,label=True,lid=0.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    ell(c,0,0,150,26); c.set_source_rgba(0,0,0,0.35); c.fill()
    c.new_path(); c.move_to(-130,-340); c.line_to(130,-340); c.line_to(110,0); c.line_to(-110,0); c.close_path()
    lingrad(c,-130,0,130,0,[(0,C(95,155,120)),(0.45,C(75,130,100)),(1,C(45,85,70))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(10); c.stroke()
    for k in (-70,-25,25,70): c.move_to(k,-310); c.line_to(k*0.85,-25)
    c.set_source_rgba(*C(40,80,65)); c.set_line_width(9); c.stroke()
    c.move_to(-100,-150); c.curve_to(-80,-160,-70,-140,-50,-150); c.set_source_rgba(0,0,0,0.25); c.set_line_width(5); c.stroke()
    c.move_to(-118,-320); c.line_to(-100,-30); c.set_source_rgba(1,1,1,0.2); c.set_line_width(10); c.stroke()
    rrect(c,-140,-360,280,40,16); fill_ol(c,C(60,110,90),lw=9)
    c.new_path(); c.move_to(-150,-345); c.curve_to(-150,-480,150,-480,150,-345); c.close_path()
    lingrad(c,0,-480,0,-345,[(0,C(110,170,135)),(1,C(70,125,100))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(10); c.stroke()
    rrect(c,-80,-440,160,62,22); fill_ol(c,C(25,25,35))
    c.save(); c.translate(0,-440); c.rotate(-lid*0.9); rrect(c,-76,0,152,58,20); fill_ol(c,C(60,110,90)); c.restore()
    if label:
        c.save(); c.rotate(-0.04); rrect(c,-95,-235,190,86,12); fill_ol(c,C(245,240,225)); text(c,'TRASH',0,-175,48,col=C(40,40,50)); c.restore()
    c.restore()
def speaker(c,x,y,s,talk=0.0):
    c.save(); c.translate(x,y); c.scale(s,s)
    ell(c,0,0,90,18); c.set_source_rgba(0,0,0,0.35); c.fill()
    rrect(c,-22,-520,44,520,8); lingrad(c,-22,0,22,0,[(0,C(110,110,125)),(1,C(55,55,70))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(9); c.stroke()
    rrect(c,-160,-860,320,380,36); lingrad(c,-160,0,160,0,[(0,C(235,80,85)),(1,C(160,35,50))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(11); c.stroke()
    rrect(c,-118,-815,236,180,24); fill_ol(c,C(35,35,45))
    for k in range(6): rrect(c,-95,-795+k*27,190,12,6); c.set_source_rgba(*C(70,70,85)); c.fill()
    ell(c,105,-600,18,18); fill_ol(c,C(90,240,140) if talk>0 else C(60,90,70),lw=5)
    text(c,'ORDER',0,-555,56,col=(1,1,0.92,1),stroke=OL,sw=6); text(c,'HERE',0,-498,56,col=(1,1,0.92,1),stroke=OL,sw=6)
    if talk>0:
        for k in range(3):
            r=70+k*50+talk*25; c.new_path(); c.arc(160,-720,r,-0.6,0.6); c.set_source_rgba(1,1,1,0.75-k*0.2); c.set_line_width(12); c.stroke()
    c.restore()
def car_side(c,x,y,s,wopen=True):
    c.save(); c.translate(x,y); c.scale(s,s)
    ell(c,0,-20,600,40); c.set_source_rgba(0,0,0,0.4); c.fill()
    c.new_path(); c.move_to(-540,-70); c.line_to(-540,-250); c.curve_to(-520,-300,-440,-305,-390,-305); c.line_to(-260,-480); c.curve_to(-240,-495,170,-495,195,-480); c.line_to(340,-305)
    c.line_to(500,-285); c.curve_to(550,-275,555,-200,545,-70); c.close_path()
    lingrad(c,0,-495,0,-60,[(0,C(120,160,235)),(0.55,C(85,125,210)),(1,C(55,85,160))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(12); c.stroke()
    c.move_to(-520,-200); c.line_to(530,-190); c.set_source_rgba(1,1,1,0.25); c.set_line_width(10); c.stroke()
    c.new_path(); c.move_to(-360,-310); c.line_to(-245,-455); c.line_to(-40,-455); c.line_to(-40,-310); c.close_path(); lingrad(c,-360,-455,-40,-310,[(0,C(150,170,220)),(1,C(70,80,120))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(10); c.stroke()
    c.new_path(); c.move_to(-10,-310); c.line_to(-10,-455); c.line_to(170,-455); c.line_to(300,-310); c.close_path(); c.set_source_rgba(*(C(25,22,40) if wopen else C(90,100,150))); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(10); c.stroke()
    c.move_to(-25,-300); c.line_to(-25,-90); c.set_source_rgba(*OL); c.set_line_width(7); c.stroke()
    for hx in (-200,120): rrect(c,hx,-250,70,18,8); fill_ol(c,C(200,205,220),lw=5)
    for wx in (-340,340):
        ell(c,wx,-70,112,112); fill_ol(c,C(30,28,40)); ell(c,wx,-70,58,58); fill_ol(c,C(185,185,200),lw=8)
        for k in range(5): a=k*1.256; c.move_to(wx,-70); c.line_to(wx+50*math.cos(a),-70+50*math.sin(a))
        c.set_source_rgba(*C(120,120,135)); c.set_line_width(6); c.stroke()
    ell(c,520,-235,24,32); c.set_source_rgba(1,0.95,0.7,1); c.fill(); glow(c,600,-230,160,(1,0.95,0.7),0.4)
    ell(c,-530,-230,14,26); c.set_source_rgba(1,0.25,0.25,1); c.fill()
    c.restore()
def raccoon(c,x,y,s,talk=0.0,nug=True):
    from art import raccoon as R0; R0(c,x,y,s,talk,nug)
def nugget(c,x,y,s,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    c.new_path(); c.move_to(-50,-10); c.curve_to(-55,-45,-5,-50,10,-35); c.curve_to(40,-48,62,-15,50,10); c.curve_to(55,40,10,45,-10,35); c.curve_to(-50,42,-62,15,-50,-10); c.close_path()
    lingrad(c,0,-50,0,45,[(0,C(245,190,90)),(1,C(200,120,45))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(7); c.stroke()
    for dx,dy in ((-20,-10),(15,5),(-5,20),(25,-20)): ell(c,dx,dy,5,4); c.set_source_rgba(*C(180,100,40)); c.fill()
    c.restore()
# ---------------- scenes: backgrounds ----------------
def bg_door(c,t,outside=True,sign_on=1.0):
    # inside car, looking at driver door window behind character
    lingrad(c,0,0,0,H,[(0,C(62,52,88)),(1,C(40,34,60))]); c.paint()
    # roof liner + dome light
    c.rectangle(0,0,W,210); c.set_source_rgba(*C(78,68,100)); c.fill(); rrect(c,420,120,240,60,20); fill_ol(c,C(255,240,200),lw=8); glow(c,540,150,260,(1,0.9,0.7),0.25)
    # window
    rrect(c,-60,250,1020,820,150); c.save(); c.clip()
    nightsky(c,-60,250,1020,820,t,(820,420,70))
    if outside:
        building(c,330,520,820,900,t,sign_on=sign_on)
        lamp(c,140,1080,620,1)
        bush(c,150,1060,0.9)
    else:
        city(c,-60,620,1020,420); c.rectangle(-60,1000,1100,200); c.set_source_rgba(*C(55,48,80)); c.fill()
    c.rectangle(-60,250,1020,820); c.set_source_rgba(0.25,0.2,0.45,0.18); c.fill()
    c.move_to(80,300); c.line_to(-20,520); c.move_to(160,300); c.line_to(40,560); c.set_source_rgba(1,1,1,0.12); c.set_line_width(22); c.stroke()
    c.restore()
    rrect(c,-60,250,1020,820,150); c.set_source_rgba(*OL); c.set_line_width(18); c.stroke()
    # B pillar + door panel
    rrect(c,950,180,200,1100,30); fill_ol(c,C(70,62,92))
    c.rectangle(0,1070,W,H-1070); lingrad(c,0,1070,0,H,[(0,C(84,74,108)),(1,C(50,44,70))]); c.fill()
    c.move_to(0,1070); c.line_to(W,1070); c.set_source_rgba(*OL); c.set_line_width(14); c.stroke()
    rrect(c,60,1160,380,70,30); fill_ol(c,C(60,54,80),lw=8)
    # headrest
    rrect(c,330,520,420,330,120); lingrad(c,330,0,750,0,[(0,C(90,82,108)),(1,C(58,52,75))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(11); c.stroke()
    for x in (450,630): rrect(c,x-12,840,24,90,8); fill_ol(c,C(180,180,195),lw=6)
    rrect(c,190,900,700,1100,170); lingrad(c,190,0,890,0,[(0,C(85,78,105)),(1,C(52,46,70))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(11); c.stroke()
def bg_interior(c,t):
    lingrad(c,0,0,0,H,[(0,C(60,52,86)),(1,C(36,30,56))]); c.paint()
    rrect(c,110,300,860,600,130); c.save(); c.clip(); nightsky(c,110,300,860,600,t,(780,420,55)); city(c,110,640,860,260)
    for x in (230,560,880): lamp(c,x,900,300,1)
    c.restore(); rrect(c,110,300,860,600,130); c.set_source_rgba(*OL); c.set_line_width(16); c.stroke()
    c.rectangle(0,0,W,230); c.set_source_rgba(*C(78,68,100)); c.fill(); rrect(c,430,90,220,60,20); fill_ol(c,C(255,240,200),lw=8); glow(c,540,120,300,(1,0.9,0.7),0.22)
    for x in (290,790):
        rrect(c,x-140,640,280,220,80); lingrad(c,x-140,0,x+140,0,[(0,C(92,84,110)),(1,C(58,52,76))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(11); c.stroke()
        for dx in (-60,60): rrect(c,x+dx-10,850,20,70,6); fill_ol(c,C(180,180,195),lw=5)
        rrect(c,x-230,900,460,1100,140); lingrad(c,x-230,0,x+230,0,[(0,C(88,80,106)),(1,C(55,50,72))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(11); c.stroke()
def fg_dash(c,t):
    c.new_path(); c.arc(790,1760,290,math.pi*1.06,math.pi*1.94); c.set_source_rgba(*OL); c.set_line_width(76); c.stroke_preserve(); c.set_source_rgba(*C(48,42,60)); c.set_line_width(56); c.stroke()
    c.new_path(); c.move_to(0,1650); c.curve_to(300,1605,780,1605,W,1650); c.line_to(W,H); c.line_to(0,H); c.close_path(); lingrad(c,0,1620,0,H,[(0,C(70,62,88)),(1,C(35,30,50))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(12); c.stroke()
    rrect(c,420,1700,240,110,22); fill_ol(c,C(15,25,35)); text(c,'3:07',540,1785,72,col=C(90,245,205)); glow(c,540,1755,160,(0.35,0.95,0.8),0.25)
    # mirror + air freshener
    c.move_to(540,0); c.line_to(540,70); c.set_source_rgba(*OL); c.set_line_width(16); c.stroke()
    rrect(c,380,60,320,90,40); fill_ol(c,C(60,55,75)); rrect(c,395,72,290,66,32); c.set_source_rgba(*C(110,110,150)); c.fill()
    sw=math.sin(t*2.2)*0.15; c.save(); c.translate(540,150); c.rotate(sw); c.move_to(0,0); c.line_to(0,90); c.set_source_rgba(0.9,0.9,0.9,1); c.set_line_width(3); c.stroke()
    c.new_path(); c.move_to(0,90); c.line_to(-45,170); c.line_to(-20,170); c.line_to(-50,230); c.line_to(50,230); c.line_to(20,170); c.line_to(45,170); c.close_path(); fill_ol(c,C(90,200,110),lw=7); c.restore()
def bg_lane(c,t,sign_on=1.0):
    nightsky(c,-500,0,W+1000,H,t,(170,230,60)); city(c,-500,700,W+1000,400,seed=9)
    building(c,300,520,900,900,t,sign_on=sign_on)
    lamp(c,120,1330,820,1)
    c.rectangle(-500,1300,W+1000,H-1300); lingrad(c,0,1300,0,H,[(0,C(78,70,104)),(1,C(56,50,80))]); c.fill()
    c.rectangle(-500,1300,W+1000,22); c.set_source_rgba(*C(150,150,165)); c.fill()
    for k in range(6): rrect(c,k*230-40,1820,140,22,8); c.set_source_rgba(1,0.9,0.4,0.8); c.fill()
    bush(c,1000,1310,0.8)
def bg_street(c,t,lights_on=1.0):
    nightsky(c,-500,0,W+1000,H,t,(880,250,70)); city(c,-500,600,W+1000,500,seed=2)
    shops=((-40,360,560,C(95,85,130),'TACO',C(70,130,200)),(330,300,640,C(85,100,125),'PIZZA',C(80,160,90)))
    for x,w,h,col,nm,aw in shops:
        bricks(c,x,1320-h,w,h,col,seed=int(x)+50); rrect(c,x,1320-h,w,h,4); c.set_source_rgba(*OL); c.set_line_width(11); c.stroke()
        rrect(c,x+25,1320-h+40,w-50,110,14); fill_ol(c,C(55,50,68)); text(c,nm,x+w/2,1320-h+125,72,col=C(110,100,120))
        rrect(c,x+40,1320-300,w-80,270,8); fill_ol(c,C(30,28,44))
        rrect(c,x+70,1320-270,w-140,70,10); fill_ol(c,C(40,36,50)); text(c,'CLOSED',x+w/2,1320-218,44,col=C(235,80,80))
        c.new_path(); c.move_to(x+10,1320-h+190); c.line_to(x+w-10,1320-h+190); c.line_to(x+w-30,1320-h+260); c.line_to(x+30,1320-h+260); c.close_path(); fill_ol(c,aw,lw=8)
    building(c,640,640,620,680,t,sign_on=lights_on,clerk=False)
    lamp(c,40,1330,760,1)
    c.rectangle(-500,1320,W+1000,H-1320); lingrad(c,0,1320,0,H,[(0,C(74,66,100)),(1,C(48,42,70))]); c.fill()
    c.rectangle(-500,1320,W+1000,24); c.set_source_rgba(*C(150,150,165)); c.fill()
    for k in range(6): rrect(c,k*230-20,1620,130,24,8); c.set_source_rgba(1,0.9,0.4,0.8); c.fill()
    if lights_on>0.5: glow(c,900,1500,300,(1,0.7,0.3),0.2)
def bg_wall(c,t,sign_on=1.0):
    nightsky(c,0,0,W,700,t,(860,260,60))
    bricks(c,0,420,W,1200,C(150,78,70),seed=11)
    c.rectangle(0,380,W,60); c.set_source_rgba(*C(230,190,70)); c.fill()
    for k in range(20): c.rectangle(k*60,380,30,60); c.set_source_rgba(0.9,0.25,0.25,1); c.fill()
    c.move_to(0,440); c.line_to(W,440); c.set_source_rgba(*OL); c.set_line_width(10); c.stroke()
    lamp(c,980,1560,1000,1)
    c.rectangle(0,1550,W,H-1550); lingrad(c,0,1550,0,H,[(0,C(78,70,104)),(1,C(52,46,74))]); c.fill(); c.rectangle(0,1550,W,20); c.set_source_rgba(*C(150,150,165)); c.fill()
    for (x,y,r) in ((180,1720,0.4),(880,1800,1.2)): nugget(c,x,y,0.6,r)
    c.save(); c.translate(320,1820); c.rotate(-0.3); rrect(c,-60,-30,120,60,10); fill_ol(c,C(230,230,225),lw=6); c.restore()
def bg_menu(c,t):
    bg_wall(c,t)
    rrect(c,90,420,900,1150,34); lingrad(c,0,420,0,1570,[(0,C(40,36,56)),(1,C(26,24,38))]); c.fill_preserve(); c.set_source_rgba(*OL); c.set_line_width(16); c.stroke()
    glow(c,540,1000,700,(1,0.8,0.4),0.12)
    neon_text(c,'MENU',540,560,110,C(255,205,70))
    items=[('NUGGETS x10','$5.99'),('LARGE FRY','$3.49'),('MILKSHAKE','$4.29'),('CLUCK BOX','$8.99'),('SPICY WRAP','$6.49')]
    for i,(a,b) in enumerate(items):
        y=720+i*160; rrect(c,140,y-80,800,130,20); c.set_source_rgba(1,1,1,0.05); c.fill()
        if i==0:
            for k in range(3): nugget(c,215+k*25,y-18,0.45,k)
        elif i==1:
            for k in range(5): rrect(c,190+k*16,y-70,12,60,4); fill_ol(c,C(250,210,90),lw=4)
            rrect(c,180,y-30,90,50,10); fill_ol(c,C(220,50,50),lw=6)
        elif i==2:
            rrect(c,195,y-70,60,90,12); fill_ol(c,C(250,200,220),lw=6); ell(c,225,y-72,34,16); fill_ol(c,C(255,255,255),lw=5)
        else:
            rrect(c,185,y-65,80,70,14); fill_ol(c,C(255,170,60) if i==3 else C(240,220,170),lw=6)
        text(c,a,300,y,56,col=(1,1,1,1),center=False); text(c,b,860,y,56,col=C(255,205,70))
# ---------------- stickers ----------------
def sticker(c,kind,x,y,s,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s)
    if kind=='nugget': nugget(c,0,0,1.0)
    elif kind=='q': text(c,'?',0,40,150,col=C(255,214,64),stroke=OL,sw=12)
    elif kind=='!': text(c,'!!',0,40,140,col=C(255,80,80),stroke=OL,sw=12)
    elif kind=='heart':
        c.new_path(); c.move_to(0,40); c.curve_to(-90,-20,-40,-90,0,-40); c.curve_to(40,-90,90,-20,0,40); c.close_path(); fill_ol(c,C(255,90,120),lw=8)
    elif kind=='fire':
        c.new_path(); c.move_to(0,-80); c.curve_to(60,-20,60,60,0,60); c.curve_to(-60,60,-60,-10,-20,-40); c.curve_to(-15,-10,0,-20,0,-80); c.close_path(); fill_ol(c,C(255,140,40),lw=8)
        c.new_path(); c.move_to(0,-20); c.curve_to(30,10,25,55,0,55); c.curve_to(-25,55,-25,20,0,-20); c.close_path(); c.set_source_rgba(*C(255,220,90)); c.fill()
    elif kind=='sweat':
        c.new_path(); c.move_to(0,-50); c.curve_to(35,0,35,40,0,40); c.curve_to(-35,40,-35,0,0,-50); c.close_path(); fill_ol(c,C(120,200,255),lw=7)
    elif kind=='zzz': text(c,'Z',0,0,110,col=(1,1,1,1),stroke=OL,sw=10); text(c,'z',60,-70,80,col=(1,1,1,1),stroke=OL,sw=8)
    elif kind=='key':
        ell(c,-40,0,34,34); c.set_source_rgba(*OL); c.set_line_width(26); c.stroke_preserve(); c.set_source_rgba(*C(240,210,90)); c.set_line_width(14); c.stroke()
        rrect(c,-8,-12,110,24,8); fill_ol(c,C(240,210,90),lw=7)
    elif kind=='honk': text(c,'HONK',0,30,90,col=C(255,214,64),stroke=OL,sw=12)
    elif kind=='knock': text(c,'KNOCK',0,30,80,col=(1,1,1,1),stroke=OL,sw=12)
    c.restore()
def mirror_scene(c,t,honk=0.0):
    bg_interior(c,t)
    c.rectangle(0,0,W,H); c.set_source_rgba(0,0,0,0.35); c.fill()
    c.move_to(540,0); c.line_to(540,520); c.set_source_rgba(*OL); c.set_line_width(40); c.stroke()
    rrect(c,70,520,940,460,200); fill_ol(c,C(60,55,75),lw=16)
    rrect(c,100,550,880,400,180); c.save(); c.clip(); nightsky(c,100,550,880,400,t); city(c,100,640,880,260,seed=4)
    rrect(c,150,720,780,520,140); fill_ol(c,C(220,190,70))
    rrect(c,280,690,520,160,60); c.set_source_rgba(*C(80,90,130)); c.fill()
    for x in (270,810): glow(c,x,900,220,(1,1,0.8),0.55+0.35*honk); ell(c,x,900,70,42); c.set_source_rgba(1,1,0.92,1); c.fill()
    P=dict(skin=C(232,182,152),hood=C(90,90,110),beanie=None,hair=C(130,80,45),eyes_red=False,brows=C(90,50,25))
    head(c,540,790,0.58,P,mouth='yell',lid=0.0,brow=-1.4,talk=0.5+0.5*honk)
    c.restore(); rrect(c,100,550,880,400,180); c.set_source_rgba(1,1,1,0.08); c.fill()
