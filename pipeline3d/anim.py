import bpy, math, sys, json, os, time
from mathutils import Vector
sys.path.insert(0,'/home/claude/caf')
from scene import *
META=json.load(open('/home/claude/caf/meta.json'))
from script import LINES
ORDER=[k for k,_,_ in LINES]
GAP={k:0.06 for k in ORDER}; GAP.update({'c2':0.15,'d1':0.9,'d2':0.3,'v1':0.4,'e1':0.6,'e2':0.4})
LT={}; cur=0.1
for k in ORDER: cur+=GAP[k] if k!='h1' else 0; LT[k]=cur; cur+=META[k]['dur']
END=cur+1.3
def D(k): return META[k]['dur']
def FR(k,f): return LT[k]+D(k)*f
def clamp(x,a=0,b=1): return min(max(x,a),b)
def lerp(a,b,u): return a+(b-a)*u
def sm(x): x=clamp(x); return x*x*(3-2*x)
T_HURD=FR('b2',0.62); T_CHAIR=FR('b3',0.3); T_SPIN=FR('b3',0.55); T_SLIP=LT['c1']+0.45; T_LAND=FR('c4',0.62); T_HLAND=T_LAND-1.2
KEYS=[(LT['a4'],-2.0),(T_HURD-0.3,5.9),(T_HURD+0.4,7.3),(T_SPIN-0.1,10.0),(T_SPIN+0.6,11.2),(T_SLIP,17.1)]
def hero_y(t):
    if t<=KEYS[0][0]: return -2.0
    for (t0,y0),(t1,y1) in zip(KEYS,KEYS[1:]):
        if t<=t1: return lerp(y0,y1,(t-t0)/(t1-t0))
    return 17.1
SPAG_T=None
def apply(S,t):
    h=S['hero']; r=h['root']; hips=h['hips']; arms=h['arms']; legs=h['legs']
    walking=LT['a4']<=t<T_SLIP
    y=hero_y(t); r.location=(0,y,0); r.rotation_euler=(0,0,math.pi); hips.location=(0,0,0.9); hips.rotation_euler=(0,0,0)
    ph=t*9 if walking else 0
    legs['L'].rotation_euler=(0.45*math.sin(ph),0,0); legs['R'].rotation_euler=(-0.45*math.sin(ph),0,0)
    hips.location.z=0.9+0.05*abs(math.sin(ph))
    arms['L'].rotation_euler=(-1.35,0,0.25); arms['R'].rotation_euler=(-1.35,0,-0.25)
    head=h['head']; head.rotation_euler=(0,0,0)
    mouth_open=0.0; brow=0.0; eye=1.0
    # hurdle
    if abs(t-T_HURD)<0.35:
        q=(t-T_HURD+0.35)/0.7; hips.location.z=0.9+1.0*math.sin(q*math.pi); legs['L'].rotation_euler=(-1.3*math.sin(q*math.pi),0,0); legs['R'].rotation_euler=(1.0*math.sin(q*math.pi),0,0)
    if T_SPIN<=t<T_SPIN+0.6:
        q=(t-T_SPIN)/0.6; r.rotation_euler=(0,0,math.pi+2*math.pi*sm(q)); legs['L'].rotation_euler=(-0.6,0,0); hips.location.z=0.95
    # slip + flight
    if t>=T_SLIP:
        q=clamp((t-T_SLIP)/(T_HLAND-T_SLIP)); 
        z=0.9+2.2*math.sin(q*math.pi) if q<1 else 0.35
        yy=lerp(17.1,20.0,q)
        r.location=(0,yy,0); hips.location=(0,0,z)
        rotx=-(math.pi*2.0)*sm(q) - (math.pi/2)*sm(q)  # backflip then lie on back
        hips.rotation_euler=(rotx,0,0)
        legs['L'].rotation_euler=(-1.0,0,0.3); legs['R'].rotation_euler=(-0.6,0,-0.3)
        arms['L'].rotation_euler=(-2.6,0,0.6); arms['R'].rotation_euler=(-2.6,0,-0.6)
        mouth_open=1.0; eye=1.4
        if q>=1: hips.rotation_euler=(-math.pi/2-0.05,0,0); hips.location=(0,0,0.45); arms['R'].rotation_euler=(-1.6,0,-0.4)
        if t>=LT['e1']+0.6:
            u=sm((t-LT['e1']-0.6)/0.8); hips.rotation_euler=(lerp(-math.pi/2,0,u),0,0); hips.location=(0,0,lerp(0.45,0.9+0.15*abs(math.sin(t*8)),u)); arms['R'].rotation_euler=(lerp(-1.6,-3.0,u),0,0); arms['L'].rotation_euler=(lerp(-2.6,-3.0,u),0,0.4)
            mouth_open=0.6; eye=1.0
        if t>=LT['e2']: hips.location.z=0.9; arms['R'].rotation_euler=(-1.4,0,-0.2); arms['L'].rotation_euler=(0,0,0); mouth_open=0.0; eye=0.75
    else:
        if LT['b1']<=t<LT['b2']: eye=1.25
        if LT['b4']<=t<T_SLIP: mouth_open=0.7; eye=1.4
        if LT['a3']<=t<LT['a4']: mouth_open=0.3
    m=h['mouth']; m.scale=(1.2,0.3,0.45+1.2*mouth_open)
    for b,s in zip(h['brows'],(-1,1)): b.rotation_euler=(0,math.pi/2,s*0.3*brow)
    # tray & food
    hp=Vector((0,y,0)); trayp=hp+Vector((0,0.85,1.45))
    S['tray'].location=trayp; S['tray'].rotation_euler=(0,0,0)
    sp0=trayp+Vector((-0.2,0,0.08)); mk0=trayp+Vector((0.25,0.12,0.18)); pd0=trayp+Vector((0.25,-0.15,0.1))
    S['spag'].location=sp0; S['milk'].location=mk0; S['pud'].location=pd0; S['spag'].rotation_euler=(0,0,0); S['milk'].rotation_euler=(0,0,0); S['pud'].rotation_euler=(0,0,0)
    vp=S['vp']; vpr=vp['root']
    if t>=T_SLIP:
        q=clamp((t-T_SLIP)/(T_LAND-T_SLIP)); a=Vector((0,17.9,1.45))
        def arc(p0,p1,u,hgt): p=p0.lerp(p1,u); p.z+=hgt*math.sin(u*math.pi); return p
        S['tray'].location=arc(a,Vector((-0.8,21.5,0.05)),min(1,q*1.3),2.5); S['tray'].rotation_euler=(q*9,q*4,0)
        vphead=Vector((1.6,24,3.25))
        S['spag'].location=arc(a+Vector((-0.2,0,0.1)),vphead,q,4.0); S['spag'].rotation_euler=(q*math.pi,q*2*math.pi,0)
        qm=clamp((t-T_SLIP)/(T_HLAND+0.6-T_SLIP)); S['milk'].location=arc(a+Vector((0.25,0,0.2)),Vector((0.2,20.0,0.15)),qm,3.4); S['milk'].rotation_euler=(qm*8,qm*5,0)
        qp=clamp((t-T_SLIP)/(T_HLAND+0.3-T_SLIP)); S['pud'].location=arc(a+Vector((0.25,0,0.1)),Vector((0.75,20.3,1.0)),qp,3.0); S['pud'].rotation_euler=(qp*10*(1-qp),0,0)
        if t>=LT['e1']+0.6:
            u=sm((t-LT['e1']-0.6)/0.8); S['pud'].location=Vector((0.75,20.3,1.0)).lerp(Vector((0.55,20.0,3.4)),u)
        if t>=LT['e2']: S['pud'].location=Vector((0.55,20.4,1.6))
        if t>=T_LAND: S['spag'].location=vphead+Vector((0,0,0.05)); S['spag'].rotation_euler=(math.pi,0,0); S['spag'].scale=(1.5,1.5,1.5)
    # VP
    vpr.rotation_euler=(0,0,0); va=vp['arms']
    va['L'].rotation_euler=(0,0,0); va['R'].rotation_euler=(0,0,0)
    vp['mouth'].scale=(1.2,0.3,0.45)
    if t>=T_LAND and t<T_LAND+0.6: vp['hips'].location.z=0.9-0.25*math.sin((t-T_LAND)/0.6*math.pi)
    else: vp['hips'].location.z=0.9
    if LT['d2']<=t<LT['e1']:
        q=(t-LT['d2'])/D('d2')
        va['R'].rotation_euler=(-2.9*sm(q/0.4) + 0.9*sm((q-0.5)/0.3),0,-0.3)
    if LT['v1']<=t<LT['v1']+D('v1'): vp['mouth'].scale=(1.2,0.3,0.45+0.9*abs(math.sin(t*14)))
    if t>=LT['e1']: va['L'].rotation_euler=(-3.0,0,0.3); va['R'].rotation_euler=(-3.0,0,-0.3); vp['hips'].location.z=0.9+0.15*abs(math.sin(t*8))
    # obstacles
    S['chair'].location=(lerp(2.9,0.95,sm((t-T_CHAIR)/0.25)),10.5,0.55)
    pk=S['pushk']['root']; pk.location=(lerp(3.3,1.4,sm((t-T_CHAIR)/0.25)),10.6,0.1)
    # crowd
    stare=LT['d1']<=t<LT['e1']; cheer=t>=LT['e1']
    hero_pos=Vector((0,20,1))
    for i,c in enumerate(S['crowd']+S['cool']):
        o=c['o']; bx,by,bz=c['base']; o.location=(bx,by,bz); o.rotation_euler=(0,0,c['rot'])
        if stare or cheer:
            d=hero_pos-Vector((bx,by,bz)); ang=math.atan2(d.x,-d.y) if True else 0
            tgt=math.atan2(-d.x,d.y)+math.pi; o.rotation_euler=(0,0,lerp(c['rot'],tgt,0.6))
        if cheer: o.location=(bx,by,bz+0.5+0.35*abs(math.sin(t*9+i)))
    cr=S['crush']
    cr['mouth'].scale=(1.2,0.3,0.45+(0.6 if t>=LT['e1'] else (0.3 if stare else 0)))
    if t>=LT['e1']: cr['arms']['L'].rotation_euler=(-3.0,0,0); cr['arms']['R'].rotation_euler=(-3.0,0,0); cr['hips'].location.z=0.55+0.3*abs(math.sin(t*9))
SHOTS=[]
def shot(t0):
    def d(f): SHOTS.append((t0,f)); return f
    return d
def H(t): return Vector((0,hero_y(t),0))
def HEAD(S): S['hero']['head'].matrix_world; return S['hero']['head'].matrix_world.translation+Vector((0,0,0.6))
@shot(0)
def _(S,t,lt): hd=HEAD(S); return (hd+Vector((0.5,3.4-0.3*lt,-0.2)),hd-Vector((0,0,0.6)),30)
@shot(FR('h1',0.5))
def _(S,t,lt): hd=HEAD(S); return (hd+Vector((1.9,1.9-0.2*lt,0.7)),hd,35)
@shot(LT['a1'])
def _(S,t,lt): p=S['spag'].location; return (p+Vector((0.6,1.0-0.05*lt,0.8)),p,40)
@shot(FR('a1',0.33))
def _(S,t,lt): p=S['milk'].location; return (p+Vector((0.7,0.8,0.3)),p,45)
@shot(FR('a1',0.55))
def _(S,t,lt): p=S['pud'].location; return (p+Vector((0.05,0.45,0.95)),p,45)
@shot(LT['a2'])
def _(S,t,lt): return (Vector((0,-6-0.5*lt,4.6)),Vector((0,22,1.0)),24)
@shot(FR('a2',0.55))
def _(S,t,lt): return (Vector((0.3,30,3.0)),Vector((0,38,1.2)),24)
@shot(LT['a3'])
def _(S,t,lt): c=S['crush']['head'].matrix_world.translation+Vector((0,0,0.6)); return (c+Vector((0.2,-3.0+0.3*lt,0.1)),c,45)
@shot(FR('a3',0.6))
def _(S,t,lt): hd=HEAD(S); return (hd+Vector((0.3,2.8,0.2)),hd,40)
@shot(LT['a4'])
def _(S,t,lt): p=H(t); return (p+Vector((0.6,4.2,2.0)),p+Vector((0,0,1.8)),26)
@shot(LT['b1'])
def _(S,t,lt): hd=HEAD(S); return (hd+Vector((0.2,2.6,0.1)),hd,38)
@shot(FR('b1',0.5))
def _(S,t,lt): hd=HEAD(S); return (hd+Vector((-0.8,3.0,0.5)),hd-Vector((0,0,0.3)),30)
@shot(LT['b2'])
def _(S,t,lt): return (Vector((0.4,9.0,0.6)),Vector((-0.2,6.5,0.4)),30)
@shot(FR('b2',0.45))
def _(S,t,lt): p=H(t); return (Vector((2.2,p.y,1.4)),p+Vector((0,0,1.2)),22)
@shot(LT['b3'])
def _(S,t,lt): p=H(t); return (p+Vector((1.8,4.8,1.9)),p+Vector((0.9,0,1.3)),22)
@shot(FR('b3',0.5))
def _(S,t,lt): p=H(t); return (p+Vector((0.2,3.2,1.0)),p+Vector((0,0,1.4)),22)
@shot(LT['b4'])
def _(S,t,lt): return (Vector((0.1,15.2-0.0,1.0)),Vector((0.6,17.2,0.6)),38+10*lt)
@shot(FR('b4',0.6))
def _(S,t,lt): hd=HEAD(S); return (hd+Vector((0.2,2.6,0.2)),hd,40)
@shot(LT['c1'])
def _(S,t,lt): p=Vector((0,17.2,0)); return (Vector((1.6,15.6,0.5)),p+Vector((0,0,0.6)),24)
@shot(LT['c2'])
def _(S,t,lt):
    p=S['hero']['hips'].matrix_world.translation; return (Vector((-1.9,18.4+0.15*lt,1.5)),p,20)
@shot(FR('c2',0.55))
def _(S,t,lt): p=S['pud'].location; return (p+Vector((0.5,-1.3,0.6)),p,40)
@shot(LT['c3'])
def _(S,t,lt): p=S['milk'].location; return (p+Vector((-0.6,-1.4,0.6)),p,40)
@shot(FR('c3',0.45))
def _(S,t,lt): p=S['hero']['hips'].matrix_world.translation; return (Vector((-0.8,23.0,2.4)),p,28)
@shot(LT['c4'])
def _(S,t,lt): p=S['spag'].location; return (p+Vector((0.9,-1.8,0.6)),p,35)
@shot(FR('c4',0.5))
def _(S,t,lt): v=Vector((1.6,24,2.9)); return (v+Vector((-0.6,-3.8,0.1)),v+Vector((0,0,0.2)),32)
@shot(LT['d1'])
def _(S,t,lt): return (Vector((-1.0,25.5,4.2-0.1*lt)),Vector((0.8,20.5,0.6)),22)
@shot(FR('d1',0.4))
def _(S,t,lt): return (Vector((-0.6,19.8,2.5)),Vector((-4.4,11,1.1)),26)
@shot(FR('d1',0.7))
def _(S,t,lt): c=S['crush']['head'].matrix_world.translation+Vector((0,0,0.6)); return (c+Vector((0.1,-2.8,0.0)),c,45)
@shot(LT['d2'])
def _(S,t,lt): v=Vector((1.6,24,2.85)); return (v+Vector((-0.6,-3.8,0.0)),v+Vector((0,0,0.15)),32)
@shot(LT['v1'])
def _(S,t,lt): v=Vector((1.6,24,2.85)); return (v+Vector((-0.3,-3.1,0.0)),v+Vector((0,0,0.2)),36)
@shot(LT['e1'])
def _(S,t,lt): return (Vector((0,13.5,4.5)),Vector((0,24,1.5)),22)
@shot(FR('e1',0.5))
def _(S,t,lt): p=Vector((0,20,1.8)); return (p+Vector((0.3,-3.0,0.6)),p,30)
@shot(LT['e2'])
def _(S,t,lt): hd=S['hero']['head'].matrix_world.translation+Vector((0,0,0.6)); return (hd+Vector((0.3,2.8,0.2)),hd,40)
def shot_at(t):
    cur=SHOTS[0]
    for s in SHOTS:
        if t>=s[0]: cur=s
    return cur
if __name__=="__main__":
    i,n=int(sys.argv[-2]),int(sys.argv[-1])
    S=build(); os.makedirs('/home/claude/caf/frames',exist_ok=True)
    NF=int(END*30); a=NF*i//n; b=NF*(i+1)//n
    if n==0: pass
    frames=range(a,b)
    if os.environ.get('PREV'): frames=[int(float(x)*30) for x in os.environ['PREV'].split(',')]
    for fi in frames:
        fn='/home/claude/caf/frames/%05d.png'%fi
        if os.path.exists(fn) and not os.environ.get('PREV'): continue
        t=fi/30; apply(S,t); bpy.context.view_layer.update()
        t0,f=shot_at(t); loc,tgt,lens=f(S,t,t-t0); look(S['cam'],loc,tgt,lens)
        S['sc'].render.filepath=fn; bpy.ops.render.render(write_still=True)
    print('DONE',i)
