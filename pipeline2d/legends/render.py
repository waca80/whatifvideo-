import json, sys, subprocess, math, random, numpy as np
from kart import *
FPS=30
M=json.load(open('meta.json'))
from script import LINES
ORDER=[l[0] for l in LINES]
GAP={'h1':0.45,'b1':0.35,'b2':0.55,'b4':0.3,'b5':0.7,'b6':0.6,'c1':0.4,'c3':0.35,'d4':0.3,'e2':0.4}
T0={}; t=0.3
for k in ORDER: T0[k]=t; t+=M[k]['dur']+GAP.get(k,0.18)
END=t+1.2
def seg(tt):
    cur=ORDER[0]
    for k in ORDER:
        if tt>=T0[k]-0.05: cur=k
    return cur
KEY={'pretty','no','yes','scissors','ear','mask','over','smile','police','arrested','knife','rules','average','run','candy','pomade','three','six','seconds','answer','legends','kuchisake','onna','never','streetlight','one','question','himeji','cram','1979','seventy','nine','now'}
def chunks(k):
    ws=M[k]['words']; out=[]; cur=[]
    for w in ws:
        cur.append(w)
        if len(cur)>=3 or w['w'][-1] in ',.?!': out.append(cur); cur=[]
    if cur: out.append(cur)
    return out
CH={k:chunks(k) for k in ORDER}
def caption(c,tt):
    k=seg(tt); lt=tt-T0[k]
    for ch in CH[k]:
        if ch[0]['t0']-0.02<=lt<=ch[-1]['t1']+0.12:
            words=[w['w'] for w in ch]
            font(c,92,'Fira Sans'); sp=c.text_extents(' ')[4]
            ws=[c.text_extents(w)[4] for w in words]; tot=sum(ws)+sp*(len(ws)-1)
            if tot>1000:
                s=1000/tot
            else: s=1
            pop=min(1,(lt-ch[0]['t0']+0.02)/0.08); sc=s*(0.85+0.15*pop)
            c.save(); c.translate(W/2,1330); c.scale(sc,sc); x=-tot/2
            for w,wd in zip(words,ws):
                red=w.lower().strip(',.?!"\'') in KEY
                tx(c,w,x,0,92,C(235,40,50) if red else (1,1,1,1),'l',stroke=(0,0,0,1),sw=16)
                x+=wd+sp
            c.restore(); return
def cam(c,z,cx,cy,shake=0,tt=0):
    sx=shake*(math.sin(tt*37)+math.sin(tt*23))*6; sy=shake*(math.cos(tt*31)+math.sin(tt*19))*6
    c.translate(W/2+sx,H/2+sy); c.scale(z,z); c.translate(-cx,-cy)
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def frame(c,tt):
    k=seg(tt); lt=tt-T0[k]; d=M[k]['dur']+GAP.get(k,0.18); u=lt/d
    c.save()
    fl=1.0
    if k=='h1':
        cam(c,1.25+0.35*u,620,1080-80*u,0.2,tt); street(c,tt,lampx=420); woman(c,560,1500,1.0,tt)
    elif k=='a1':
        cam(c,1.0,540,960,0,tt); street(c,tt,lampx=480); woman(c,600,1420,0.8,tt)
        c.restore(); c.save(); c.rectangle(0,0,W,H); c.set_source_rgba(0,0,0,0.35); c.fill()
        a=ease(lt/0.4); tx(c,'KUCHISAKE-ONNA',W/2,520,110,(0.92,0.16,0.2,a),stroke=(0,0,0,a),sw=14); tx(c,'the slit-mouthed woman',W/2,610,52,(1,1,1,a*0.9),stroke=(0,0,0,a),sw=8,bold=False)
    elif k=='a2':
        off=lt*140; cam(c,1.0,540+off*0.25,960,0,tt); street(c,tt,lampx=900); kid(c,300+off,1580,0.95,tt,face='right',walk=1,mouth='-')
        c.restore(); c.save(); rrect(c,60,200,330,90,20); fill(c,(0,0,0,0.55)); tx(c,'JAPAN · 1979',225,262,50,C(255,214,64))
    elif k=='a3':
        cam(c,1.0+0.12*u,560,1000,0,tt); street(c,tt,lampx=480); woman(c,620,1400,0.72,tt); kid(c,120+u*120,1600,0.9,tt,face='right',walk=1,mouth='-')
    elif k=='b1':
        st=ease(u*1.6); cam(c,1.15,540,1050,0.15,tt); street(c,tt,lampx=420); woman(c,820-200*st,1460,0.95,tt); kid(c,250,1620,1.0,tt,face='right',scared=0.4+0.5*st)
    elif k=='b2':
        cam(c,1.0+0.25*u,540,700,0.1,tt); street(c,tt,lampx=300); woman(c,540,2050,1.7,tt,eyeglow=1)
    elif k=='b3':
        cam(c,1.05,540,1000,0.3*(u>0.4),tt); street(c,tt,lampx=420); woman(c,640,1480,0.95,tt,arm='scissors' if u>0.3 else 'down'); kid(c,220,1620,1.0,tt,face='right',scared=1.0)
    elif k=='b4':
        m=1-0.75*ease(u*1.2); cam(c,1.0+0.15*u,540,700,0.05,tt); street(c,tt,lampx=300); woman(c,540,2050,1.7,tt,mask=m,arm='mask')
    elif k=='b5':
        sh=max(0,1-lt*1.5); cam(c,1.35+0.1*u,540,560,1.6*sh,tt); street(c,tt,lampx=300); woman(c,540,2050,1.7,tt,mask=0.0,arm='down')
    elif k=='b6':
        cam(c,1.45+0.25*u,540+40*u,560,0.15,tt); c.save(); street(c,tt,lampx=300); c.restore(); woman(c,540,2050,1.7,tt,mask=0,smile=ease(u*1.5),lean=-0.1*ease(u))
    elif k=='c1':
        on=1 if lt<0.6 else (0 if (lt<1.2 and int(lt*14)%2) or lt>1.6 else 1)
        if lt<1.6:
            cam(c,1.0,540,980,0,tt); street(c,tt,lamp=on,lampx=420); woman(c,620,1460,0.95,tt,mask=0,smile=1); kid(c,220,1620,1.0,tt,face='right',scared=1)
        else:
            o=(lt-1.6)*500; cam(c,1.0,540+o*0.6,960,0.3,tt); street(c,tt,lamp=0.6,lampx=1500); kid(c,300+o,1600,0.95,tt,face='right',run=1,scared=1,mouth='o')
    elif k=='c2':
        cam(c,1.0,540,980,0,tt); street(c,tt,lampx=760)
        for i in range(4): kid(c,180+i*150+lt*60,1640-i*10,0.62,tt+i*0.3,face='right',walk=1,mouth='-')
        # teacher
        c.save(); c.translate(lt*60,0); rrect(c,780,1180,110,330,40); fill(c,C(70,90,80)); ell(c,835,1120,62,66); fill(c,SK); c.move_to(770,1120); c.curve_to(775,1030,895,1030,900,1120); fill(c,HAIR); c.restore()
        b=0.5+0.5*math.sin(tt*12)
        glow(c,-40,1050,420,(1,0.1,0.15),0.45*b); glow(c,W+40,1050,420,(0.15,0.3,1),0.45*(1-b))
    elif k=='c3':
        cam(c,1.0+0.08*u,540,960,0,tt); sky(c,tt,moon=None)
        c.restore(); c.save(); c.translate(W/2,900); c.rotate(-0.04); rrect(c,-430,-520,860,1000,10); fill(c,C(236,230,214))
        tx(c,'THE EVENING NEWS',0,-430,64,C(30,30,30),f='DejaVu Serif'); c.rectangle(-390,-405,780,6); fill(c,C(30,30,30))
        tx(c,'MAN ARRESTED',0,-300,88,C(20,20,20),f='DejaVu Serif'); tx(c,'"slit-mouthed woman" costume',0,-225,46,C(40,40,40),f='DejaVu Serif',bold=False)
        tx(c,'Himeji, 1979',0,-165,42,C(60,60,60),f='DejaVu Serif',bold=False)
        c.rectangle(-390,-130,780,420); fill(c,C(40,44,70)); woman(c,0,520,0.36,tt)
        for j in range(4): c.rectangle(-390,320+j*36,780-(j==3)*300,14); fill(c,(0,0,0,0.25))
        if u>0.35:
            a=ease((u-0.35)*5); c.save(); c.translate(180,-40); c.rotate(0.25); c.scale(1.6-0.6*a,1.6-0.6*a); rrect(c,-190,-60,380,120,12); c.set_source_rgba(0.85,0.1,0.15,a); c.set_line_width(12); c.stroke(); tx(c,'ARRESTED',0,28,78,(0.85,0.1,0.15,a)); c.restore()
        c.restore(); c.save()
    elif k=='d1':
        cam(c,1.0,540,960,0,tt); sky(c,tt,moon=(860,260,70))
        c.restore(); c.save(); c.translate(W/2,900); c.rotate(0.03); rrect(c,-400,-480,800,900,14); fill(c,C(250,246,232))
        for j in range(14): c.rectangle(-400,-380+j*60,800,3); fill(c,(0.4,0.6,0.9,0.4))
        tx(c,'HOW TO SURVIVE',0,-410,70,C(200,30,40),f='Comic Relief')
        rules=['1. say "average"','2. throw candy','3. say "pomade" x3','4. never run']
        n=min(4,int(lt/0.55)+1)
        for j in range(n): tx(c,rules[j],-340,-280+j*150,62,C(30,30,60),'l',f='Comic Relief')
        c.restore(); c.save()
    elif k=='d2':
        cam(c,1.1,540,1050,0,tt); street(c,tt,lampx=420)
        if u<0.55: woman(c,640,1480,0.95,tt,confused=1 if u>0.25 else 0); kid(c,250,1620,1.0,tt,face='right',scared=0.3,mouth='o')
        else:
            o=(u-0.55)*d*700; woman(c,640,1480,0.95,tt,confused=1); kid(c,250-o,1620,1.0,tt,face='left',run=1,scared=0.6)
    elif k=='d3':
        cam(c,1.1,540,1080,0,tt); street(c,tt,lampx=420)
        p=ease(u*2.2); bend=0.5*ease((u-0.4)*3)
        woman(c,660,1480,0.95,tt,arm='pick' if bend>0.05 else 'down',lean=-0.5*bend)
        for j in range(5):
            r=random.Random(j); x=250+(440+r.uniform(-60,60)-250)*p; y=1400-500*math.sin(math.pi*p)+(80+r.uniform(-20,20))*p
            candy(c,x,y,0.9,tt*6+j)
        if u<0.45: kid(c,240,1620,1.0,tt,face='right',arm=(0.2,-2.0+2*p),mouth='-')
        else: kid(c,240-(u-0.45)*d*650,1620,1.0,tt,face='left',run=1,scared=0.5)
    elif k=='d4':
        cam(c,1.1,540,1050,0.25,tt); street(c,tt,lampx=420); woman(c,700,1480,0.95,tt,lean=0.12*ease(u*2)); kid(c,250,1620,1.0,tt,face='right',mouth='o',scared=0.2,arm=(-2.6,2.6))
        for j in range(3):
            if u>0.3+0.2*j:
                c.save(); c.translate(320+j*40,640+j*170); c.rotate(-0.08+0.08*j); tx(c,'POMADE!',0,0,90,C(255,214,64),stroke=(0,0,0,1),sw=12); c.restore()
    elif k=='e1':
        o=lt*900; cam(c,1.0,540,960,0.5,tt)
        c.save(); c.translate(-(o%1200),0); street(c,tt,lampx=600); c.translate(1200,0); street(c,tt,lampx=600); c.restore()
        for j in range(14):
            r=random.Random(j); y=r.uniform(900,1700); x=(r.uniform(0,W)-lt*2400)%W; c.rectangle(x,y,180,5); fill(c,(1,1,1,0.25))
        kid(c,820,1620,0.95,tt,face='right',run=1,scared=1); woman(c,330+40*math.sin(tt*2),1520,0.9,tt,mask=0,smile=1,lean=0.35,run=1)
        c.restore(); c.save(); rrect(c,640,180,380,150,22); fill(c,(0,0,0,0.6)); tx(c,'100 m',830,245,54,(1,1,1,1)); tx(c,'6.0 sec',830,310,64,C(235,40,50))
    elif k=='e2':
        cam(c,1.0+0.3*u,560,1100,0,tt); street(c,tt,lampx=480); woman(c,620,1420,0.75,tt)
    else:
        cam(c,1.2+0.6*ease(u),560,760,0.05,tt); street(c,tt,lampx=300); woman(c,540,2050,1.7,tt,eyeglow=1)
    c.restore()
    # global grade: vignette + flashes
    g=cairo.RadialGradient(W/2,H*0.48,H*0.25,W/2,H/2,H*0.75); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0.04,0.75); c.set_source(g); c.paint()
    if k=='b5' and lt<0.25: c.set_source_rgba(0.9,0.05,0.1,0.55*(1-lt/0.25)); c.paint()
    if k=='c1' and 0.6<lt<1.6 and int(lt*14)%2: c.set_source_rgba(0,0,0,0.6); c.paint()
    if tt<0.3: c.set_source_rgba(0,0,0,1-tt/0.3); c.paint()
    if tt>END-0.8: c.set_source_rgba(0,0,0,min(1,(tt-(END-0.8))/0.8)); c.paint()
    if k=='e3' and lt>M['e3']['dur']*0.3:
        tx(c,'FOLLOW',W/2,300,80,(1,1,1,1),stroke=(0,0,0,1),sw=12); tx(c,'for more legends',W/2,380,52,C(235,40,50),stroke=(0,0,0,1),sw=8)
    caption(c,tt)
    tx(c,'@whatifmachine',W-40,H-60,34,(1,1,1,0.35),'r')
if __name__=='__main__':
    if len(sys.argv)>1:
        for ts in sys.argv[1:]:
            s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s)
            tt=T0[ts]+M[ts]['dur']*0.6 if ts in T0 else float(ts); frame(c,tt); s.write_to_png(f'f_{ts}.png')
        sys.exit()
    n=int(END*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','video.tmp.mp4'],stdin=subprocess.PIPE)
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H)
    for i in range(n):
        c=cairo.Context(s); frame(c,i/FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
        if i%300==0: print(i,n,flush=True)
    p.stdin.close(); p.wait(); json.dump({'T0':T0,'END':END},open('timing.json','w')); print('DONE')
