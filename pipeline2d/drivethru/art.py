import cairocffi as cairo, math, random
W,H=1080,1920
OL=(0.14,0.11,0.19)
def C(r,g,b,a=1): return (r/255,g/255,b/255,a)
def dk(c,f=0.78): return (c[0]*f,c[1]*f,c[2]*f,c[3] if len(c)>3 else 1)
def lt(c,f=0.25): return (c[0]+(1-c[0])*f,c[1]+(1-c[1])*f,c[2]+(1-c[2])*f,c[3] if len(c)>3 else 1)
def fill_ol(ctx,col,lw=9,shade=None):
    ctx.set_source_rgba(*col); ctx.fill_preserve()
    if shade:
        ctx.save(); ctx.clip_preserve(); shade(); ctx.restore()
    ctx.set_source_rgba(*OL); ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
def rrect(ctx,x,y,w,h,r):
    r=min(r,w/2,h/2); ctx.new_sub_path(); ctx.arc(x+w-r,y+r,r,-math.pi/2,0); ctx.arc(x+w-r,y+h-r,r,0,math.pi/2); ctx.arc(x+r,y+h-r,r,math.pi/2,math.pi); ctx.arc(x+r,y+r,r,math.pi,1.5*math.pi); ctx.close_path()
def ell(ctx,x,y,rx,ry,rot=0):
    ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(rx,ry); ctx.new_sub_path(); ctx.arc(0,0,1,0,2*math.pi); ctx.restore()
def shade_right(ctx,x0,col,ang=0.0):
    def f():
        ctx.save(); ctx.rotate(ang); ctx.rectangle(x0,-5000,5000,10000); ctx.set_source_rgba(*dk(col,0.82)); ctx.fill(); ctx.restore()
    return f
def text(ctx,s,x,y,size,col=(1,1,1,1),stroke=None,sw=8,font='Montserrat',bold=True,center=True):
    ctx.select_font_face(font,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)
    e=ctx.text_extents(s); xx=x-e[2]/2-e[0] if center else x; yy=y
    ctx.move_to(xx,yy); ctx.text_path(s)
    if stroke: ctx.set_source_rgba(*stroke); ctx.set_line_width(sw); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*col); ctx.fill()
# ---------------- characters ----------------
BOY=dict(skin=C(150,96,62),hood=C(70,175,115),beanie=C(240,125,45),hair=None,eyes_red=True,brows=C(40,25,20))
YOU=dict(skin=C(246,206,172),hood=C(200,62,78),beanie=None,hair=C(35,28,40),eyes_red=True,brows=C(35,28,40))
def head(ctx,x,y,s,P,mouth='flat',look=(0,0),lid=0.45,brow=0.0,blink=0.0,talk=0.0,turn=0.0):
    ctx.save(); ctx.translate(x,y); ctx.scale(s,s)
    sk=P['skin']; R=150
    # ears
    for sx in (-1,1):
        ell(ctx,sx*R*0.98+turn*20,10,28,36); fill_ol(ctx,sk)
    # back hair
    if P['hair']:
        ctx.new_path(); ctx.arc(0,-10,R*1.04,math.pi*0.92,math.pi*2.08); ctx.close_path(); fill_ol(ctx,P['hair'])
    ell(ctx,0,0,R,R*1.02); g=cairo.RadialGradient(-R*0.35+turn*30,-R*0.45,R*0.1,0,0,R*1.12); g.add_color_stop_rgba(0,*lt(sk,0.16)); g.add_color_stop_rgba(0.55,*sk); g.add_color_stop_rgba(1,*dk(sk,0.84))
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OL); ctx.set_line_width(11); ctx.stroke()
    fx=turn*45
    if P['hair']:
        ctx.new_path(); ctx.move_to(-R*1.02,-15); ctx.curve_to(-R*1.05,-R*1.25,R*1.05,-R*1.3,R*1.02,-20)
        ctx.curve_to(R*0.7,-R*0.55,R*0.3,-R*0.75,R*0.1+fx,-R*0.45); ctx.curve_to(-R*0.1,-R*0.8,-R*0.6,-R*0.6,-R*1.02,-15); ctx.close_path(); fill_ol(ctx,P['hair'],lw=11)
        ctx.new_path(); ctx.arc(-R*0.1,-R*0.55,R*0.75,1.25*math.pi,1.6*math.pi); ctx.set_source_rgba(1,1,1,0.14); ctx.set_line_width(16); ctx.stroke()
    if P['beanie']:
        bc=P['beanie']; ctx.new_path(); ctx.move_to(-R*1.06,-R*0.5); ctx.curve_to(-R*1.1,-R*1.7,R*1.1,-R*1.7,R*1.06,-R*0.5); ctx.close_path(); g=cairo.LinearGradient(-R,-R*1.5,R,-R*0.4); g.add_color_stop_rgba(0,*lt(bc,0.15)); g.add_color_stop_rgba(1,*dk(bc,0.82)); ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OL); ctx.set_line_width(11); ctx.stroke()
        for k in range(-5,6): ctx.move_to(k*R*0.18,-R*1.35+abs(k)*6); ctx.curve_to(k*R*0.2,-R*1.0,k*R*0.2,-R*0.9,k*R*0.19,-R*0.8)
        ctx.set_source_rgba(*dk(bc,0.8)); ctx.set_line_width(3); ctx.stroke()
        rrect(ctx,-R*1.12,-R*0.78,R*2.24,R*0.32,30); fill_ol(ctx,dk(bc,0.88))
        for k in range(-6,7): ctx.move_to(k*R*0.16,-R*0.73); ctx.line_to(k*R*0.16,-R*0.5)
        ctx.set_source_rgba(*dk(bc,0.7)); ctx.set_line_width(4); ctx.stroke()
        ell(ctx,0,-R*1.55,30,28); fill_ol(ctx,dk(bc,0.9))
    # eyes
    ex=R*0.4; ey=-R*0.02; er=R*0.3
    for sx in (-1,1):
        cx=sx*ex+fx
        ell(ctx,cx,ey,er,er*1.05); fill_ol(ctx,(1,0.93,0.93,1) if P['eyes_red'] else (1,1,1,1),lw=8)
        if P['eyes_red']:
            ctx.save(); ell(ctx,cx,ey,er,er*1.05); ctx.clip()
            ctx.set_source_rgba(0.9,0.35,0.4,0.55); ctx.set_line_width(3)
            for a in (0.3,0.9,2.4,2.9): ctx.move_to(cx+er*math.cos(a),ey+er*math.sin(a)); ctx.line_to(cx+er*0.55*math.cos(a+0.2),ey+er*0.55*math.sin(a+0.2)); ctx.stroke()
            ctx.restore()
        px=cx+look[0]*er*0.45; py=ey+er*0.2+look[1]*er*0.35
        ctx.save(); ell(ctx,cx,ey,er,er*1.05); ctx.clip()
        ell(ctx,px,py,er*0.42,er*0.45); ctx.set_source_rgba(*OL); ctx.fill(); ell(ctx,px+er*0.12,py-er*0.14,er*0.1,er*0.1); ctx.set_source_rgba(1,1,1,1); ctx.fill()
        # lid
        L=max(lid,blink)
        if L>0:
            ctx.rectangle(cx-er*1.2,ey-er*1.2,er*2.4,er*1.2+(2*L-1)*er*1.0); ctx.set_source_rgba(*dk(sk,0.9)); ctx.fill()
        ctx.restore()
        if L>0:
            yl=ey+(2*L-1)*er*1.0; hw=math.sqrt(max(0,er*er-(yl-ey)**2*0.9))
            ctx.move_to(cx-hw,yl); ctx.line_to(cx+hw,yl); ctx.set_source_rgba(*OL); ctx.set_line_width(9); ctx.stroke()
        ell(ctx,cx,ey,er,er*1.05); ctx.set_source_rgba(*OL); ctx.set_line_width(8); ctx.stroke()
        # eye bags
        ctx.new_path(); ctx.arc(cx,ey+er*0.95,er*0.55,0.25*math.pi,0.75*math.pi); ctx.set_source_rgba(*dk(sk,0.7)); ctx.set_line_width(5); ctx.stroke()
        # brows
        by=ey-er*1.22-brow*15; ctx.move_to(cx-er*0.8,by+sx*brow*-12*(-1)); ctx.line_to(cx+er*0.8,by-sx*brow*12*(-1))
        ctx.set_source_rgba(*P['brows']); ctx.set_line_width(14); ctx.stroke()
        # blush
        ell(ctx,cx+sx*er*0.35,ey+er*1.55,er*0.62,er*0.36); ctx.set_source_rgba(1,0.42,0.55,0.5); ctx.fill()
    # nose
    ctx.new_path(); ctx.move_to(fx-6,R*0.25); ctx.curve_to(fx-22,R*0.32,fx-14,R*0.42,fx+6,R*0.4); ctx.set_source_rgba(*dk(sk,0.65)); ctx.set_line_width(6); ctx.stroke()
    # mouth
    my=R*0.6; mx=fx
    o=talk
    if mouth=='smirk' and o<0.15:
        ctx.new_path(); ctx.move_to(mx-40,my); ctx.curve_to(mx-10,my+12,mx+25,my+5,mx+45,my-18); ctx.set_source_rgba(*OL); ctx.set_line_width(9); ctx.stroke()
    elif mouth=='flat' and o<0.15:
        ctx.move_to(mx-28,my+4); ctx.line_to(mx+28,my+2); ctx.set_source_rgba(*OL); ctx.set_line_width(9); ctx.stroke()
    elif mouth=='sad' and o<0.15:
        ctx.new_path(); ctx.arc(mx,my+30,32,1.15*math.pi,1.85*math.pi); ctx.set_source_rgba(*OL); ctx.set_line_width(9); ctx.stroke()
    else:
        big={'yell':1.0,'o':0.7}.get(mouth,0.0); h=max(o,big)
        ww=42+30*big; hh=10+70*h
        ell(ctx,mx,my+hh*0.3,ww,hh*0.6+6); fill_ol(ctx,C(90,25,40))
        ctx.save(); ell(ctx,mx,my+hh*0.3,ww,hh*0.6+6); ctx.clip(); ell(ctx,mx,my+hh*0.85,ww*0.6,hh*0.35); ctx.set_source_rgba(0.95,0.45,0.5,1); ctx.fill()
        ctx.rectangle(mx-ww,my+hh*0.3-hh*0.6-6,ww*2,12); ctx.set_source_rgba(1,1,1,1); ctx.fill(); ctx.restore()
    ctx.restore()
def body(ctx,x,y,s,P,arms=((0.06,0.06),(0.06,0.06)),hold=None,belt=False):
    # small torso, origin at neck
    ctx.save(); ctx.translate(x,y); ctx.scale(s,s)
    hc=P['hood']
    def torso():
        ctx.new_path(); ctx.move_to(-70,0); ctx.curve_to(-125,5,-140,40,-140,120); ctx.line_to(-128,380); ctx.line_to(128,380); ctx.line_to(140,120); ctx.curve_to(140,40,125,5,70,0); ctx.close_path()
    torso(); g=cairo.LinearGradient(-140,0,140,0); g.add_color_stop_rgba(0,*lt(hc,0.12)); g.add_color_stop_rgba(0.6,*hc); g.add_color_stop_rgba(1,*dk(hc,0.8)); ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip(); ell(ctx,0,10,120,55); ctx.set_source_rgba(0,0,0,0.25); ctx.fill()
    ctx.move_to(-60,250); ctx.curve_to(-20,270,20,270,60,250); ctx.set_source_rgba(*dk(hc,0.8)); ctx.set_line_width(5); ctx.stroke()
    ctx.restore(); torso(); ctx.set_source_rgba(*OL); ctx.set_line_width(11); ctx.stroke()
    ctx.new_path(); ctx.move_to(-80,8); ctx.curve_to(-50,55,50,55,80,8); ctx.set_source_rgba(*OL); ctx.set_line_width(9); ctx.stroke()
    for sx in (-1,1):
        ctx.move_to(sx*22,40); ctx.curve_to(sx*24,80,sx*18,110,sx*26,140); ctx.set_source_rgba(0.95,0.95,0.95,1); ctx.set_line_width(7); ctx.stroke()
        ell(ctx,sx*26,146,7,10); ctx.set_source_rgba(0.75,0.75,0.78,1); ctx.fill()
    rrect(ctx,-80,240,160,80,26); ctx.set_source_rgba(*dk(hc,0.88)); ctx.fill_preserve(); ctx.set_source_rgba(*OL); ctx.set_line_width(7); ctx.stroke()
    if belt:
        ctx.move_to(-130,20); ctx.line_to(110,370); ctx.set_source_rgba(*OL); ctx.set_line_width(40); ctx.stroke(); ctx.move_to(-130,20); ctx.line_to(110,370); ctx.set_source_rgba(0.25,0.25,0.3,1); ctx.set_line_width(28); ctx.stroke()
    for sx,(a_,b_) in zip((-1,1),arms):
        sxp=sx*118; syp=50
        ex_=sxp+sx*math.sin(a_)*140; ey_=syp+math.cos(a_)*140
        hx=ex_+sx*math.sin(a_+b_)*125; hy=ey_+math.cos(a_+b_)*125
        ctx.new_path(); ctx.move_to(sxp,syp); ctx.line_to(ex_,ey_); ctx.line_to(hx,hy)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*OL); ctx.set_line_width(82); ctx.stroke_preserve(); ctx.set_source_rgba(*(lt(hc,0.06) if sx<0 else dk(hc,0.9))); ctx.set_line_width(62); ctx.stroke()
        ell(ctx,hx,hy,34,32); g=cairo.RadialGradient(hx-10,hy-10,4,hx,hy,36); g.add_color_stop_rgba(0,*lt(P['skin'],0.12)); g.add_color_stop_rgba(1,*dk(P['skin'],0.88)); ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgba(*OL); ctx.set_line_width(9); ctx.stroke()
        ctx.new_path(); ctx.arc(hx,hy+4,16,0.15*math.pi,0.85*math.pi); ctx.set_source_rgba(*dk(P['skin'],0.6)); ctx.set_line_width(4); ctx.stroke()
        if hold=='keys' and sx==1:
            ctx.save(); ctx.translate(hx,hy-38); ctx.rotate(hold_ang[0])
            ell(ctx,0,-30,24,24); ctx.set_source_rgba(0.8,0.8,0.85,1); ctx.set_line_width(8); ctx.stroke()
            for k in range(3): rrect(ctx,-14+k*14,-14,12,58,4); fill_ol(ctx,C(225,200,90),lw=5)
            ctx.restore()
        if hold=='phone' and sx==1:
            rrect(ctx,hx-40,hy-150,80,150,16); fill_ol(ctx,C(30,30,40))
    ctx.restore()
hold_ang=[0.0]
def raccoon(ctx,x,y,s,talk=0.0,nug=True):
    ctx.save(); ctx.translate(x,y); ctx.scale(s,s)
    g=C(140,140,150)
    for sx in (-1,1): ctx.new_path(); ctx.move_to(sx*60,-70); ctx.line_to(sx*110,-150); ctx.line_to(sx*125,-50); ctx.close_path(); fill_ol(ctx,g)
    ell(ctx,0,0,135,110); fill_ol(ctx,g,shade=shade_right(ctx,60,g))
    ctx.new_path(); ctx.move_to(-130,-10); ctx.curve_to(-60,-60,60,-60,130,-10); ctx.curve_to(80,40,30,10,0,20); ctx.curve_to(-30,10,-80,40,-130,-10); ctx.close_path(); fill_ol(ctx,C(50,45,60))
    for sx in (-1,1):
        ell(ctx,sx*45,-10,24,26); fill_ol(ctx,(1,1,1,1),lw=6); ell(ctx,sx*42,-5,12,14); ctx.set_source_rgba(*OL); ctx.fill()
    ell(ctx,0,40,70,45); fill_ol(ctx,C(235,235,235))
    ell(ctx,0,25,18,12); ctx.set_source_rgba(*OL); ctx.fill()
    ell(ctx,0,62,22,6+20*talk); fill_ol(ctx,C(90,25,40),lw=5)
    if nug:
        ctx.save(); ctx.translate(95,95); ctx.rotate(0.3); rrect(ctx,-45,-30,90,60,28); fill_ol(ctx,C(225,165,70)); ctx.restore()
        ell(ctx,65,90,26,22); fill_ol(ctx,g); ell(ctx,125,100,26,22); fill_ol(ctx,g)
    ctx.restore()
# ---------------- environment ----------------
NIGHT_TOP=C(40,30,80); NIGHT_BOT=C(120,70,140)
def sky(ctx,t,cam_y=0):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgba(0,*NIGHT_TOP); g.add_color_stop_rgba(1,*NIGHT_BOT); ctx.set_source(g); ctx.paint()
    random.seed(3)
    for i in range(70):
        x=random.uniform(0,W); y=random.uniform(0,H*0.6); r=random.uniform(1.5,4); a=0.5+0.5*math.sin(t*2+i)
        ell(ctx,x,y,r,r); ctx.set_source_rgba(1,1,0.9,0.4+0.5*a); ctx.fill()
def moon(ctx,x,y,r):
    ell(ctx,x,y,r*1.8,r*1.8); ctx.set_source_rgba(1,1,0.85,0.12); ctx.fill()
    ell(ctx,x,y,r,r); ctx.set_source_rgba(0.98,0.97,0.88,1); ctx.fill()
    for dx,dy,rr in ((-0.3,-0.2,0.18),(0.25,0.2,0.12),(0.1,-0.4,0.09)): ell(ctx,x+dx*r,y+dy*r,rr*r,rr*r); ctx.set_source_rgba(0.88,0.86,0.78,1); ctx.fill()
