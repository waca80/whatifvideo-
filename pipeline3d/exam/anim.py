import bpy, math, sys, json, os
from mathutils import Vector, Matrix
sys.path.insert(0,'/home/claude/exam')
from scene import *
#HDR
META=json.load(open('/home/claude/exam/meta.json'))
from script import LINES
ORDER=[k for k,_,_ in LINES]
GAP={k:0.12 for k in ORDER}; GAP.update({'a1':0.3,'b1':0.9,'b2':0.6,'b3':0.9,'c1':1.8,'c3':0.2,'c4':1.0,'c5':0.7,'d1':0.5,'d2':0.5,'d3':0.5,'e1':1.0,'e2':2.6})
LT={}; cur=0.1
for k in ORDER: cur+=GAP[k] if k!='h1' else 0; LT[k]=cur; cur+=META[k]['dur']
END=cur+1.5
def D(k): return META[k]['dur']
def FR(k,f): return LT[k]+D(k)*f
def clamp(x,a=0,b=1): return min(max(x,a),b)
def lerp(a,b,u): return a+(b-a)*u
def sm(x): x=clamp(x); return x*x*(3-2*x)
T_HIDE=FR('a3',0.5); T_RING=LT['b1']; T_TURN=LT['b2']+0.15; T_KICK=FR('c2',0.6); T_SPLASH=FR('c4',0.5); T_RED=FR('d3',0.1)
HX,HY=-1.6,7.4
TANK=Vector((6.1,1.4,1.75))
KD=Vector((TANK.x-HX,TANK.y-HY,0)).normalized(); KP=Vector((-KD.y,KD.x,0)); KTH=math.atan2(KD.x,-KD.y)
#ENDHDR
def fwd(th): return Vector((math.sin(th),-math.cos(th),0))
def teach_state(t):
    # returns (x,y,theta,walking)
    if t<LT['c1']:
        x=1.2*math.sin(t*0.4); return (x,13.6,0.25*math.cos(t*0.4),True)
    x0=1.2*math.sin(LT['c1']*0.4); t1=FR('c2',0.3)
    if t<t1:
        u=sm((t-LT['c1'])/(t1-LT['c1'])); return (lerp(x0,0,min(1,u*2)),lerp(13.6,8.8,u),0,True)
    if t<LT['d1']:
        th=math.atan2(-1,0.2) if t<T_KICK else KTH
        return (0,8.8,th,False)
    if t<LT['e1']: return (5.15,1.4,-math.pi/2,False)
    return (-3.2,0.75,math.pi,False)
def apply(S,t):
    h=S['hero']; r=h['root']; hips=h['hips']; arms=h['arms']; legs=h['legs']; head=h['head']
    r.location=(HX,HY,0); r.rotation_euler=(0,0,0); hips.location=(0,0,0.62); hips.rotation_euler=(0,0,0); head.rotation_euler=(0,0,0)
    legs['L'].rotation_euler=(-1.45,0,0); legs['R'].rotation_euler=(-1.45,0,0)
    arms['L'].rotation_euler=(-1.1,0,0.25); arms['R'].rotation_euler=(-1.15+0.08*math.sin(t*14),0,-0.2)
    mouth=0.0; brow=0.0
    h['shoeR'].hide_render=False
    # buzz panic
    if LT['a1']<=t<T_RING: mouth=0.25; brow=1; head.rotation_euler=(0.25,0,0.0) if LT['a1']<=t<LT['a2'] else (0,0,0)
    if T_HIDE-0.3<=t<T_HIDE+1.2:
        u=sm((t-T_HIDE+0.3)/0.4)*(1-sm((t-T_HIDE-0.8)/0.4)); hips.rotation_euler=(-0.6*u,0,0); arms['R'].rotation_euler=(lerp(-1.15,-0.2,u),0,-0.2)
    if T_RING<=t<T_KICK-0.6:
        mouth=0.9; brow=1.5
        legs['R'].rotation_euler=(-1.45+0.06*math.sin(t*60),0,0.05*math.sin(t*47))
    if LT['b3']<=t<LT['c1']+0.5:
        b=abs(math.sin(t*math.pi*2.07))
        arms['L'].rotation_euler=(-2.3,0,0.55); arms['R'].rotation_euler=(-2.3,0,-0.55); head.rotation_euler=(0.18*b,0,0); mouth=0.3+0.8*b; brow=-0.5
    if LT['c1']+0.5<=t<LT['c2']: mouth=1.0; brow=1.6; head.rotation_euler=(0,0,-0.35)
    # stand + kick
    if t>=LT['c2'] and t<LT['e1']:
        u=sm((t-LT['c2'])/0.5); hips.location=(0,0,lerp(0.62,0.92,u)); r.rotation_euler=(0,0,KTH*sm((t-LT['c2']-0.2)/0.5))
        legs['L'].rotation_euler=(lerp(-1.45,0,u),0,0); legs['R'].rotation_euler=(lerp(-1.45,0,u),0,0)
        k=(t-(T_KICK-0.35))/0.6
        if 0<=k<1: legs['R'].rotation_euler=(0.9*math.sin(k*math.pi) if k<0.4 else lerp(0.6,-1.9,sm((k-0.4)/0.3)),0,0)
        elif k>=1: legs['R'].rotation_euler=(lerp(-1.9,0,sm((t-T_KICK-0.25)/0.5)),0,0)
        arms['L'].rotation_euler=(-0.4,0,0.9); arms['R'].rotation_euler=(-0.4,0,-0.9); mouth=0.8
        if t>=T_KICK: h['shoeR'].hide_render=True
        if t>=LT['d1']: r.rotation_euler=(0,0,KTH*0.5); mouth=0.2; brow=0.5
        if t>=LT['d2']: mouth=0.0; brow=-1.0; arms['L'].rotation_euler=(-1.5,0,-0.9); arms['R'].rotation_euler=(-1.5,0,0.9)
        if t>=T_RED: mouth=0.5
    if t>=T_KICK: h['shoeR'].hide_render=True
    if LT['e1']<=t<LT['e2']:
        r.location=(HX,HY+0.05,0.55); r.rotation_euler=(0,0,0); hips.location=(0,0,0.92+0.12*abs(math.sin(t*7))); legs['L'].rotation_euler=(0,0,0); legs['R'].rotation_euler=(0,0,0)
        arms['L'].rotation_euler=(-3.0,0,0.35); arms['R'].rotation_euler=(-3.0,0,-0.35); mouth=1.0; brow=-0.6
    if t>=LT['e2']:
        mouth=0.0; brow=0.0
        if t>=FR('e2',0.35): head.rotation_euler=(0.45,0,0); mouth=0.55; brow=1.4
    h['mouth'].scale=(1.2,0.3,0.45+1.1*mouth)
    for b,s in zip(h['brows'],(-1,1)): b.rotation_euler=(0,math.pi/2,s*0.3*brow)
    # phone
    ph=S['phone']; ph.rotation_euler=(0,0,0)
    pocket=Vector((HX+0.28,HY-0.42,0.95))
    foot=Vector((HX+0.2,HY-0.95,0.42))
    if t<T_HIDE: ph.location=pocket+(Vector((0.015*math.sin(t*90),0,0)) if t>=LT['a1'] else Vector((0,0,0))); ph.location.z+=0 if t>=LT['a1'] else -50
    elif t<T_HIDE+0.9: u=sm((t-T_HIDE)/0.9); ph.location=pocket.lerp(foot+Vector((0,0,0.25)),u)
    elif t<T_KICK: ph.location=foot+Vector((0.03*math.sin(t*70),0,0.18)); ph.rotation_euler=(0.3,0,0)
    else: ph.location=(0,0,-50)
    # flying shoe
    sh=S['shoe']; sh.scale=(1,1,1)
    if T_KICK<=t<T_SPLASH+0.2:
        q=clamp((t-T_KICK)/(T_SPLASH-T_KICK)); a=Vector((HX,HY,0))+KD*0.9+Vector((0,0,0.3)); b=TANK+Vector((0,0,0.1))
        p=a.lerp(b,q); p.z+=3.0*math.sin(q*math.pi); sh.location=p; sh.rotation_euler=(q*8,q*5,KTH)
    elif LT['d1']<=t:
        tm=S['teach']['arms']['L'].matrix_world; sh.location=tm@Vector((0,-0.1,-0.75)); sh.rotation_euler=(1.3,0,0.3)
    elif t>=T_SPLASH+0.2: sh.location=TANK+Vector((0,0.1,-0.25)); sh.rotation_euler=(0.3,0.2,1.0)
    else: sh.location=(0,0,-50)
    # splash + drips
    for i,d in enumerate(S['drops']):
        if T_SPLASH<=t<T_SPLASH+1.2:
            q=t-T_SPLASH; ang=i*2.4; v=Vector((math.cos(ang)*1.3,math.sin(ang)*1.3,3.0+0.7*(i%3)))
            d.location=TANK+Vector((0,0,0.5))+v*q+Vector((0,0,-4.9*q*q)); d.scale=(1,1,1)
        elif LT['d1']<=t<LT['d2']+1 and i<5:
            q=((t*1.3+i*0.21)%1.0); d.location=sh.location+Vector((0.05*(i-2),0,-0.2-2.0*q)); d.scale=(0.6,0.6,0.9)
        else: d.location=(0,0,-50)
    # fish dart
    for i,f in enumerate(S['fish']):
        base=Vector((5.62,0.9+i*0.5,1.5+0.15*i))
        if T_SPLASH<=t<LT['d1']: base.y+=0.6*math.sin((t-T_SPLASH)*9+i*2); base.z+=0.15*math.sin((t-T_SPLASH)*13+i)
        else: base.y+=0.15*math.sin(t*1.5+i)
        f.location=base
    # ringtone notes
    for i,n in enumerate(S['notes']):
        src=None
        if T_RING<=t<T_KICK: src=foot
        elif T_KICK<=t<T_SPLASH: src=sh.location
        elif T_SPLASH<=t<LT['d2']: src=TANK+Vector((-0.5,0,0.3))
        elif LT['d2']<=t<LT['e1']: src=None
        if src is not None:
            q=((t*0.9+i/6)%1.0); off=Vector((0.9+0.25*math.sin(i*2+t*3),-0.4,0.2+1.1*q)) if T_RING<=t<T_KICK else Vector((0.35*math.sin(i*2+t*3),-0.2,0.3+1.2*q)); n.location=src+off; n.rotation_euler=(0,0.3*math.sin(t*4+i),KTH if t>=T_KICK else 0); s=0.6+0.4*math.sin(q*math.pi); n.scale=(s,s,s)
        else: n.location=(0,0,-50)
    # teacher
    T=S['teach']; x,y,th,walking=teach_state(t)
    T['root'].location=(x,y,1.15 if t>=LT['e1'] else 0); T['root'].rotation_euler=(0,0,th); ta=T['arms']; tl=T['legs']
    ph_=t*7 if walking else 0
    tl['L'].rotation_euler=(0.4*math.sin(ph_),0,0); tl['R'].rotation_euler=(-0.4*math.sin(ph_),0,0)
    ta['L'].rotation_euler=(-0.3*math.sin(ph_),0,0.1); ta['R'].rotation_euler=(-1.2+0.15*math.sin(t*5),0,-0.2)
    T['mouth'].scale=(1.2,0.3,0.35); tb=0.0; T['head'].rotation_euler=(0,0,0)
    if t<LT['c1'] and LT['a2']<=t<LT['a3']: tb=1.2
    if LT['c1']<=t<LT['d1']: tb=1.6; ta['R'].rotation_euler=(-2.7,0,-0.2); T['mouth'].scale=(1.2,0.3,0.7)
    if LT['d1']<=t<LT['e1']:
        ta['L'].rotation_euler=(-2.2,0,0.25); T['mouth'].scale=(1.4,0.3,0.5); tb=1.3
        if t>=LT['d2']: ta['L'].rotation_euler=(-1.7,0,0.25); T['mouth'].scale=(1.0,0.3,0.25)
        if t>=T_RED: T['mouth'].scale=(1.2,0.3,1.3); tb=-1.2
    if t>=LT['e1']:
        sw=math.sin(t*7.5); T['hips'].rotation_euler=(0,0.25*sw,0); ta['L'].rotation_euler=(-2.6,0,0.6+0.3*sw); ta['R'].rotation_euler=(-2.6,0,-0.6+0.3*sw)
        tl['L'].rotation_euler=(0.3*max(0,sw),0,0); tl['R'].rotation_euler=(0.3*max(0,-sw),0,0); T['mouth'].scale=(1.3,0.3,0.9)
    else: T['hips'].rotation_euler=(0,0,0)
    for b,s in zip(T['brows'],(-1,1)): b.rotation_euler=(0,math.pi/2,s*0.3*tb)
    red=sm((t-T_RED)/0.6) if t<LT['e2'] else 1.0
    base=[(v/255)**2.2 for v in TEACH_SKIN]; rc=[(240/255)**2.2,(40/255)**2.2,(40/255)**2.2]
    S['tskin'].diffuse_color=(*[lerp(a,b,red*0.85) for a,b in zip(base,rc)],1)
    # teacher pocket phone
    tp=S['tphone']
    if LT['d2']<=t<LT['e1']:
        tp.location=T['hips'].matrix_world@Vector((0.25,-0.48,0.15))+Vector((0.02*math.sin(t*80),0,0)); tp.rotation_euler=(0,0,th)
        for i,n in enumerate(S['notes']):
            q=((t*0.9+i/6)%1.0); n.location=tp.location+Vector((0.3*math.sin(i*2+t*3),0,0.2+1.2*q)); n.rotation_euler=(0,0,th); n.scale=(0.8,0.8,0.8)
    else: tp.location=(0,0,-50)
    # crowd
    for i,c in enumerate(S['crowd']):
        o=c['o']; bx,by,bz=c['base']; o.location=(bx,by,bz); rot=0.0
        tgt=None
        if T_TURN<=t<LT['b4']: tgt=Vector((HX,HY))
        elif LT['c1']<=t<T_KICK: tgt=Vector((0,8.8))
        elif T_KICK<=t<LT['e1']: tgt=Vector((TANK.x,TANK.y)) if t<LT['d2'] else Vector((5.15,1.4))
        if tgt is not None:
            d=tgt-Vector((bx,by)); full=math.atan2(d.x,-d.y)
            u=sm((t-T_TURN)/0.25) if t<LT['b4'] else 1.0
            rot=full*u*0.85
        if LT['b4']<=t<LT['c1']+0.6:
            o.location=(bx,by,0.08*abs(math.sin(t*math.pi*2.07+i))); rot=0.12*math.sin(t*4+i)
        if LT['e1']<=t<LT['e2']:
            o.location=(bx,by,0.6+0.4*abs(math.sin(t*8+i*0.7))); rot=0.3*math.sin(t*5+i)
        o.rotation_euler=(0,0,rot)
    for i,p in enumerate(S['papers']):
        if LT['e1']<=t<LT['e2']:
            q=((t-LT['e1'])*0.6+i*0.1)%1.0; x0=COLS[i%4]; y0=ROWS[i%5]
            p.location=(x0+0.6*math.sin(i+t),y0-0.6,1.2+4.0*q); p.rotation_euler=(t*3+i,t*2,i)
        else: p.location=(0,0,-50)
SHOTS=[]
def shot(t0):
    def d(f): SHOTS.append((t0,f)); return f
    return d
def HEAD(c,dz=0.6): return c['head'].matrix_world.translation+Vector((0,0,dz))
def face(c,th,dist,yaw=0.0,dz=0.0,lens=35,tz=0.0):
    hd=HEAD(c); f=fwd(th+yaw); return (hd+f*dist+Vector((0,0,dz)),hd+Vector((0,0,tz)),lens)
def hth(): return 0.0
@shot(0)
def _(S,t,lt): return face(S['hero'],0,2.7-0.25*lt,0.15,0.05,32,-0.35)
@shot(FR('h1',0.35))
def _(S,t,lt): return (Vector((0.4,-0.9,3.3-0.1*lt)),Vector((0,8,0.9)),22)
@shot(FR('h1',0.7))
def _(S,t,lt): return (Vector((HX+0.5,HY-1.9,2.4)),Vector((HX+0.1,HY-0.75,1.15)),32)
@shot(LT['a1'])
def _(S,t,lt): p=Vector((HX+0.28,HY-0.42,0.95)); return (p+Vector((1.3,0.2,0.15)),p,38)
@shot(FR('a1',0.55))
def _(S,t,lt): return face(S['hero'],0,1.9-0.15*lt,-0.1,0.0,42,-0.15)
@shot(LT['a2'])
def _(S,t,lt): x,y,th,_=teach_state(t); return face(S['teach'],th,3.4,0.25,-0.1,30,-0.6)
@shot(FR('a2',0.55))
def _(S,t,lt): x,y,th,_=teach_state(t); return face(S['teach'],th,1.9,0.1,0.0,45,-0.1)
@shot(LT['a3'])
def _(S,t,lt): return face(S['hero'],0,2.5,0.4,0.1,34,-0.3)
@shot(FR('a3',0.45))
def _(S,t,lt): return (Vector((HX+1.0,HY-2.3,1.15)),Vector((HX+0.2,HY-0.95,0.55)),34)
@shot(LT['b1'])
def _(S,t,lt): return (Vector((HX+0.8,HY-2.0,1.0)),Vector((HX+0.2,HY-0.95,0.65)),36+4*lt)
@shot(FR('b1',0.5))
def _(S,t,lt): return face(S['hero'],0,2.0,-0.25,0.05,38,-0.2)
@shot(LT['b2'])
def _(S,t,lt): return (Vector((HX+1.0,HY+1.1,2.3)),Vector((-0.8,2.0,1.2)),24)
@shot(FR('b2',0.5))
def _(S,t,lt): return (Vector((HX+0.3,HY-2.6,2.0)),Vector((HX,HY+2.0,1.3)),24)
@shot(LT['b3'])
def _(S,t,lt): return face(S['hero'],0,2.6,0.5-0.3*lt,0.1,32,-0.4)
@shot(FR('b3',0.5))
def _(S,t,lt): return face(S['hero'],0,2.5,-0.2,0.0,36,-0.3)
@shot(LT['b4'])
def _(S,t,lt): return (Vector((6.2,9.5-0.3*lt,3.2)),Vector((-1.5,6.5,1.0)),22)
@shot(FR('b4',0.5))
def _(S,t,lt): return (Vector((0.6,-0.6,2.4)),Vector((0,9,1.3)),26)
@shot(LT['c1'])
def _(S,t,lt): x,y,th,_=teach_state(t); hd=HEAD(S['teach']); return (Vector((0.7,y-3.2,1.6)),hd+Vector((0,0,-0.3)),28)
@shot(FR('c1',0.5))
def _(S,t,lt): return face(S['teach'],0,1.8,0.15,-0.1,42,-0.1)
@shot(LT['c2'])
def _(S,t,lt): return face(S['hero'],0,2.7,0.2,0.05,34,-0.35)
@shot(FR('c2',0.4))
def _(S,t,lt): p=Vector((HX,HY,1.0)); return (p-KP*3.6+Vector((0,0,2.6)),p+KD*0.4,24)
@shot(LT['c3'])
def _(S,t,lt): p=S['shoe'].location.copy(); return (p-KD*1.6+KP*0.9+Vector((0,0,0.3)),p,32)
@shot(FR('c3',0.5))
def _(S,t,lt): p=S['shoe'].location.copy(); return (p+KD*2.0+KP*0.9+Vector((0,0,0.2)),p,34)
@shot(LT['c4'])
def _(S,t,lt): return (Vector((3.0,2.6,2.3)),Vector((6.1,1.4,1.9)),28)
@shot(FR('c4',0.62))
def _(S,t,lt): return (Vector((4.3,0.9,2.2)),Vector((6.1,1.4,1.9)),36)
@shot(LT['c5'])
def _(S,t,lt): return (Vector((4.5,1.3,1.6)),Vector((5.7,1.3,1.6)),36)
@shot(LT['d1'])
def _(S,t,lt): hd=HEAD(S['teach']); return (Vector((3.0,3.4,2.6)),hd+Vector((0.3,0,-0.4)),28)
@shot(FR('d1',0.5))
def _(S,t,lt): p=S['shoe'].location.copy(); return (p+Vector((-1.4,0.7,-0.1)),p+Vector((0,0,-0.3)),38)
@shot(LT['d2'])
def _(S,t,lt): return face(S['teach'],-math.pi/2,2.6,0.2,-0.2,32,-0.6)
@shot(FR('d2',0.55))
def _(S,t,lt): p=S['tphone'].location.copy(); return (p+Vector((-1.2,-0.35,0.2)),p,38)
@shot(LT['d3'])
def _(S,t,lt): return face(S['teach'],-math.pi/2,2.5-0.1*lt,0.1,0.0,40,-0.2)
@shot(FR('d3',0.55))
def _(S,t,lt): return face(S['hero'],KTH*0.5,2.2,0.1,0.0,36,-0.2)
@shot(LT['e1'])
def _(S,t,lt): return (Vector((0.3,-0.9,3.4)),Vector((0,8.5,1.2)),22)
@shot(FR('e1',0.33))
def _(S,t,lt): hd=HEAD(S['hero']); return (hd+Vector((0.9,-2.8,-1.3)),hd+Vector((0,0,-0.2)),26)
@shot(FR('e1',0.66))
def _(S,t,lt): return (Vector((-2.4,3.7,2.7)),HEAD(S['teach'])+Vector((0,0,-1.0)),26)
@shot(LT['e1']+D('e1')+0.6)
def _(S,t,lt): return (Vector((-4.5,13.5,3.2)),Vector((0,5,1.5)),22)
@shot(LT['e2'])
def _(S,t,lt): return face(S['hero'],0,2.6,0.1,0.1,32,-0.35)
@shot(FR('e2',0.3))
def _(S,t,lt): return (Vector((HX+0.05,HY-1.5,2.3)),Vector((HX,HY-0.7,1.2)),28)
@shot(FR('e2',0.55))
def _(S,t,lt): return face(S['hero'],0,2.7,0.15,0.25,36,-0.5)
def shot_at(t):
    cur=SHOTS[0]
    for s in SHOTS:
        if t>=s[0]: cur=s
    return cur
if __name__=="__main__":
    i,n=int(sys.argv[-2]),int(sys.argv[-1])
    S=build(); os.makedirs('/home/claude/exam/frames',exist_ok=True)
    NF=int(END*30); a=NF*i//n; b=NF*(i+1)//n
    frames=range(a,b)
    if os.environ.get('PREV'): frames=[int(float(x)*30) for x in os.environ['PREV'].split(',')]
    for fi in frames:
        fn='/home/claude/exam/frames/%05d.png'%fi
        if os.path.exists(fn) and not os.environ.get('PREV'): continue
        t=fi/30; apply(S,t); bpy.context.view_layer.update()
        t0,f=shot_at(t); loc,tgt,lens=f(S,t,t-t0); look(S['cam'],loc,tgt,lens)
        S['sc'].render.filepath=fn; bpy.ops.render.render(write_still=True)
    print('DONE',i,flush=True)
