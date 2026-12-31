import cairocffi as cairo, math, random
W,H=1080,1920
def C(r,g,b,a=1): return (r/255,g/255,b/255,a)
def mix(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(4))
def ell(c,x,y,rx,ry,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(max(rx,0.01),max(ry,0.01)); c.new_sub_path(); c.arc(0,0,1,0,2*math.pi); c.restore()
def rrect(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def fill(c,col): c.set_source_rgba(*col); c.fill()
def glow(c,x,y,r,col,a=0.4):
    g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,col[0],col[1],col[2],a); g.add_color_stop_rgba(1,col[0],col[1],col[2],0); c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill()
def font(c,size,f='Fira Sans',bold=True):
    c.select_font_face(f,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
def tx(c,s,x,y,size,col=(1,1,1,1),anchor='c',stroke=None,sw=0,f='Fira Sans',bold=True):
    font(c,size,f,bold); e=c.text_extents(s); xx={'l':x-e[0],'c':x-e[2]/2-e[0],'r':x-e[2]-e[0]}[anchor]
    c.move_to(xx,y); c.text_path(s)
    if stroke: c.set_source_rgba(*stroke); c.set_line_width(sw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col); c.fill(); return e[2]
SKY0=C(14,18,52); SKY1=C(38,46,110); NAVY=C(22,28,70); DEEP=C(10,12,34)
def sky(c,t,moon=(820,300,85),seed=2):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgba(0,*SKY0); g.add_color_stop_rgba(0.6,*SKY1); g.add_color_stop_rgba(1,*C(60,60,130)); c.set_source(g); c.paint()
    r=random.Random(seed)
    for i in range(90):
        x=r.uniform(-200,W+200); y=r.uniform(0,H*0.55); rr=r.uniform(1.2,3.2); a=0.35+0.4*(0.5+0.5*math.sin(t*1.5+i))
        ell(c,x,y,rr,rr); fill(c,(1,1,0.95,a))
    if moon:
        x,y,R=moon; glow(c,x,y,R*3,(0.6,0.7,1),0.35); ell(c,x,y,R,R); fill(c,C(170,185,235))
        for dx,dy,rr in ((-0.3,-0.2,0.2),(0.25,0.25,0.14),(0.1,-0.45,0.1),(-0.35,0.35,0.09)): ell(c,x+dx*R,y+dy*R,rr*R,rr*R); fill(c,C(145,160,215))
    for k in range(3):
        x0=r.uniform(-300,W); y0=r.uniform(150,700); ww=r.uniform(400,800)
        c.save(); c.translate((t*8+k*400)%(W+800)-400,0); ell(c,x0,y0,ww/2,40); fill(c,(0.75,0.8,1,0.08)); c.restore()
def jp_house(c,x,y,w,h,col,lit=True,seed=0):
    r=random.Random(seed)
    c.rectangle(x,y-h,w,h); fill(c,col)
    c.move_to(x-30,y-h); c.line_to(x+w/2,y-h-h*0.45); c.line_to(x+w+30,y-h); c.close_path(); fill(c,tuple(v*0.75 for v in col[:3])+(1,))
    c.move_to(x-40,y-h+6); c.curve_to(x+w*0.3,y-h-10,x+w*0.7,y-h-10,x+w+40,y-h+6); c.set_source_rgba(*[v*0.6 for v in col[:3]],1); c.set_line_width(14); c.stroke()
    for k in range(2):
        wx=x+20+k*(w/2); wy=y-h+40
        if wx+60<x+w:
            c.rectangle(wx,wy,60,70); fill(c,C(255,214,140) if (lit and r.random()<0.6) else C(30,36,80))
            c.move_to(wx+30,wy); c.line_to(wx+30,wy+70); c.move_to(wx,wy+35); c.line_to(wx+60,wy+35); c.set_source_rgba(0,0,0,0.35); c.set_line_width(4); c.stroke()
def power_pole(c,x,y,h):
    c.rectangle(x-9,y-h,18,h); fill(c,C(20,22,48)); c.rectangle(x-70,y-h+40,140,12); fill(c,C(20,22,48)); c.rectangle(x-55,y-h+90,110,10); fill(c,C(20,22,48))
def wires(c,x0,x1,y,sag=60):
    for k,dy in enumerate((40,46,95)):
        c.move_to(x0,y+dy); c.curve_to(x0+(x1-x0)*0.3,y+dy+sag,x0+(x1-x0)*0.7,y+dy+sag,x1,y+dy); c.set_source_rgba(0.05,0.05,0.15,0.9); c.set_line_width(4); c.stroke()
def streetlamp(c,x,y,h,on=1.0,t=0):
    c.rectangle(x-10,y-h,20,h); fill(c,C(25,28,60))
    c.move_to(x,y-h); c.curve_to(x,y-h-70,x+100,y-h-70,x+120,y-h-30); c.set_source_rgba(*C(25,28,60)); c.set_line_width(18); c.stroke()
    lx,ly=x+120,y-h-20
    if on>0:
        c.save(); c.move_to(lx-30,ly); c.line_to(lx+30,ly); c.line_to(lx+260,y+10); c.line_to(lx-260,y+10); c.close_path()
        g=cairo.LinearGradient(0,ly,0,y); g.add_color_stop_rgba(0,1,0.92,0.65,0.35*on); g.add_color_stop_rgba(1,1,0.92,0.65,0.05*on); c.set_source(g); c.fill(); c.restore()
        glow(c,lx,ly,120,(1,0.9,0.6),0.7*on); ell(c,lx,y+5,260,40); fill(c,(1,0.9,0.6,0.18*on))
    ell(c,lx,ly,34,14); fill(c,C(255,240,190) if on>0.5 else C(60,60,80))
def street(c,t,lamp=1.0,lampx=620,houses=True,seed=3,ground_y=1500):
    sky(c,t)
    if houses:
        r=random.Random(seed); x=-80
        while x<W+100:
            w=r.uniform(220,320); h=r.uniform(260,380); jp_house(c,x,ground_y-140,w,h,C(30,38,88),seed=int(x)); x+=w+r.uniform(30,80)
        c.rectangle(-100,ground_y-170,W+200,40); fill(c,C(26,32,76))
    power_pole(c,120,ground_y-60,900); power_pole(c,980,ground_y-60,900); wires(c,-100,120,ground_y-960,50); wires(c,120,980,ground_y-960,80); wires(c,980,W+100,ground_y-960,50)
    c.rectangle(-100,ground_y-140,W+200,H); fill(c,C(34,38,80))
    c.rectangle(-100,ground_y-140,W+200,30); fill(c,C(60,64,110))
    for k in range(-1,8): c.rectangle(k*190+((0)%190),ground_y+120,110,16); fill(c,(1,1,1,0.25))
    streetlamp(c,lampx,ground_y-120,760,lamp,t)
# ---------------- characters ----------------
SK=C(242,196,160); HAIR=C(20,18,26)
def kid(c,x,y,s,t=0,face='front',walk=0.0,run=0.0,mouth='o',look=0.0,scared=0.0,arm=None):
    c.save(); c.translate(x,y); c.scale(s,s)
    ph=t*(14 if run else 7)
    amp=(0.6 if run else 0.35)*(1 if (walk or run) else 0)
    for k,sgn in ((0,1),(1,-1)):
        a=sgn*amp*math.sin(ph); c.save(); c.translate(-18+36*k,-150); c.rotate(a); c.rectangle(-12,0,24,140); fill(c,C(230,230,235)); rrect(c,-18,130,40,24,10); fill(c,C(40,40,50)); c.restore()
    rrect(c,-62,-300,124,170,40); fill(c,C(30,45,110))
    if face!='front':
        rrect(c,-58*(1 if face=='right' else -1)-40,-300,80,120,18); fill(c,C(200,40,50))
    c.rectangle(-20,-300,40,120); fill(c,C(25,38,95))
    for k,sgn in ((0,1),(1,-1)):
        a=(arm[k] if arm else sgn*amp*math.sin(ph+math.pi)); c.save(); c.translate(-66+132*k,-290); c.rotate(a); rrect(c,-14,0,28,120,14); fill(c,C(30,45,110)); ell(c,0,125,17,17); fill(c,SK); c.restore()
    c.save(); c.translate(0,-370+4*math.sin(t*3));
    ell(c,0,0,92,88); fill(c,SK)
    g=cairo.RadialGradient(-30,-30,10,0,0,95); g.add_color_stop_rgba(0,1,1,1,0.12); g.add_color_stop_rgba(1,0,0,0,0.15); ell(c,0,0,92,88); c.set_source(g); c.fill()
    if face=='back':
        ell(c,0,-10,94,84); fill(c,HAIR)
    else:
        fx=18 if face=='right' else (-18 if face=='left' else 0)
        c.move_to(-94,0); c.curve_to(-96,-95,96,-95,94,0); c.curve_to(60,-40,-40,-50,-94,0); fill(c,HAIR)
        ex=30
        for sgn in (-1,1):
            ell(c,fx+sgn*ex+look*8,10,10+6*scared,14+8*scared); fill(c,C(20,18,26))
            ell(c,fx+sgn*ex+look*8+3,5,3,3); fill(c,(1,1,1,1))
        if scared>0.3:
            for sgn in (-1,1): c.move_to(fx+sgn*ex-14,-26-sgn*4); c.line_to(fx+sgn*ex+14,-26+sgn*4); c.set_source_rgba(*HAIR); c.set_line_width(6); c.stroke()
        if mouth=='o': ell(c,fx,52,8+6*scared,10+10*scared); fill(c,C(90,30,40))
        else: c.move_to(fx-14,52); c.line_to(fx+14,52); c.set_source_rgba(*C(90,30,40)); c.set_line_width(5); c.stroke()
        ell(c,fx-48,40,14,8); fill(c,(1,0.5,0.55,0.4)); ell(c,fx+48,40,14,8); fill(c,(1,0.5,0.55,0.4))
    # yellow school hat
    ell(c,0,-62,100,30); fill(c,C(250,206,40)); c.move_to(-82,-62); c.curve_to(-82,-150,82,-150,82,-62); fill(c,C(255,216,60))
    c.restore(); c.restore()
COAT=C(165,30,40); COATD=C(120,20,32); PALE=C(232,220,215)
def woman(c,x,y,s,t=0,mask=1.0,face='front',arm='down',scissors=0.0,lean=0.0,eyeglow=1.0,smile=0.0,confused=0.0,bend=0.0,run=0.0):
    c.save(); c.translate(x,y); c.rotate(lean); c.scale(s,s)
    ph=t*16
    for k,sgn in ((0,1),(1,-1)):
        a=sgn*0.6*math.sin(ph)*run; c.save(); c.translate(-28+56*k,-260); c.rotate(a); c.rectangle(-12,0,24,250); fill(c,C(30,26,34)); rrect(c,-16,240,40,20,8); fill(c,C(15,12,18)); c.restore()
    c.save(); c.translate(0,-860); c.move_to(-110,-40); c.curve_to(-160,120,-170,330,-150,440); c.curve_to(-60,470,60,470,150,440); c.curve_to(170,330,160,120,110,-40); c.close_path(); fill(c,HAIR); c.restore()
    c.save(); c.translate(0,-260); c.rotate(bend)
    c.move_to(-70,-560); c.curve_to(-110,-300,-130,-60,-140,40); c.line_to(140,40); c.curve_to(130,-60,110,-300,70,-560); c.close_path()
    g=cairo.LinearGradient(-140,0,140,0); g.add_color_stop_rgba(0,*COAT); g.add_color_stop_rgba(1,*COATD); c.set_source(g); c.fill()
    c.move_to(0,-540); c.line_to(0,30); c.set_source_rgba(0,0,0,0.25); c.set_line_width(5); c.stroke()
    c.move_to(-60,-250); c.line_to(60,-250); c.set_source_rgba(*COATD); c.set_line_width(26); c.stroke()
    # arms
    def armdraw(side,ang,ang2=0.0,hold=None):
        c.save(); c.translate(side*80,-520); c.rotate(ang); rrect(c,-24,0,48,230,22); fill(c,COAT); c.translate(0,225); c.rotate(ang2); rrect(c,-20,0,40,170,20); fill(c,COAT); ell(c,0,182,22,26); fill(c,PALE)
        if hold=='scissors':
            c.save(); c.translate(0,200); c.rotate(math.pi)
            for sg in (-1,1):
                c.save(); c.rotate(sg*0.18*(0.5+0.5*math.sin(t*10))); c.move_to(0,0); c.line_to(sg*10,140); c.line_to(0,150); c.close_path(); fill(c,C(210,215,230))
                ell(c,sg*18,-30,22,30); c.set_source_rgba(*C(40,40,50)); c.set_line_width(9); c.stroke(); c.restore()
            c.restore()
        if hold=='candy': pass
        c.restore()
    if arm=='down': armdraw(-1,0.08); armdraw(1,-0.08)
    elif arm=='scissors': armdraw(-1,0.08); armdraw(1,-2.2+0.1*math.sin(t*3),1.2,'scissors')
    elif arm=='mask': armdraw(-1,0.08); armdraw(1,-2.6,-2.2+0.6*(1-mask))
    elif arm=='reach': armdraw(-1,-1.0,-0.2); armdraw(1,-1.2,-0.1)
    elif arm=='pick': armdraw(-1,-0.6); armdraw(1,-0.4)
    c.restore()
    # head
    c.save(); c.translate(0,-860); c.rotate(bend*0.7 if bend else 0); c.translate(math.sin(bend)*-260 if bend else 0,0)
    c.move_to(-112,-20); c.curve_to(-118,60,-112,110,-96,140); c.line_to(96,140); c.curve_to(112,110,118,60,112,-20); c.close_path(); fill(c,HAIR)
    ell(c,0,10,88,108); fill(c,PALE)
    c.move_to(-112,-20); c.curve_to(-110,-150,110,-150,112,-20); c.curve_to(70,-70,20,-60,10,-20); c.curve_to(-10,-60,-70,-70,-112,-20); fill(c,HAIR)
    for sgn in (-1,1):
        ell(c,sgn*34,0,24,14 if confused<0.5 else 20); fill(c,C(12,10,16))
        ell(c,sgn*34+4*sgn*0,0,6,6); fill(c,(1,0.25,0.25,eyeglow))
        c.move_to(sgn*14,-32-(10 if confused>0.5 and sgn>0 else 0)); c.line_to(sgn*58,-22+(0 if confused<0.5 else 6)); c.set_source_rgba(*HAIR); c.set_line_width(7); c.stroke()
    if mask<1.0 or smile>0:
        # slit mouth: long thin dark curve ear to ear (stylized, no gore)
        w=80*min(1,(1-mask)+smile)
        c.move_to(-82,40); c.curve_to(-40,70+30*smile,40,70+30*smile,82,40)
        c.set_source_rgba(*C(70,10,20)); c.set_line_width(10); c.stroke()
        for sgn in (-1,1): c.move_to(sgn*40,62); c.line_to(sgn*40,52); c.move_to(sgn*62,52); c.line_to(sgn*62,44)
        c.set_source_rgba(*C(70,10,20)); c.set_line_width(4); c.stroke()
    if mask>0:
        my=60*(1-mask)
        c.save(); c.translate(0,my); rrect(c,-82,10,164,98,30); fill(c,C(246,246,248)); c.move_to(-76,40); c.line_to(76,40); c.move_to(-78,70); c.line_to(78,70); c.set_source_rgba(0,0,0,0.08); c.set_line_width(4); c.stroke()
        for sgn in (-1,1): c.move_to(sgn*82,30); c.line_to(sgn*100,10); c.set_source_rgba(0.95,0.95,0.97,1); c.set_line_width(5); c.stroke()
        c.restore()
    if confused>0.5: tx(c,'?',150,-90,120,C(255,214,64))
    c.restore(); c.restore()
def candy(c,x,y,s=1.0,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s,s); ell(c,0,0,26,20); fill(c,C(230,150,40)); ell(c,-8,-6,8,5); fill(c,(1,1,1,0.5)); c.rectangle(-2,18,4,40); fill(c,C(240,230,210)); c.restore()
