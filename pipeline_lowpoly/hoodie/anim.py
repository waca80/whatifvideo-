import bpy, math, sys, json, os
from mathutils import Vector
sys.path.insert(0,'/home/claude/hood')
#HDR
META=json.load(open('/home/claude/hood/meta.json'))
from script import LINES
ORDER=[k for k,_,_ in LINES]; VOICE={k:v for k,_,v in LINES}
GAP={k:0.38 for k in ORDER}; GAP.update({'h1':0.15,'a3':0.5,'a4':0.5,'b1':0.9,'b4':0.5,'b5':0.7,'b6':0.6,'c3':0.6,'d1':0.9,'d2':0.6,'d3':0.6,'d5':0.8,'e1':0.9,'e2':0.7,'e3':0.9})
LT={}; cur=0
for k in ORDER: cur+=GAP[k]; LT[k]=cur; cur+=META[k]['dur']
END=cur+1.8
def D(k): return META[k]['dur']
def FR(k,f): return LT[k]+D(k)*f
def clamp(x,a=0,b=1): return min(max(x,a),b)
def sm(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,u): return a+(b-a)*u
TL=[(0,'3d','bed_wide'),(FR('h1',0.55),'3d','mk_shiver'),(LT['a1'],'3d','me_bed'),(FR('a1',0.55),'3d','mk_shiver2'),(LT['a2'],'3d','mk_ask'),(LT['a3'],'3d','me_squint'),
 (LT['a4'],'3d','handoff'),(FR('a4',0.6),'scr','tag'),
 (LT['b1']-0.6,'3d','hall_walk'),(LT['b2'],'3d','hall_lean'),(LT['b3'],'3d','couch_hood'),(FR('b3',0.5),'3d','mall_hood'),
 (LT['b4'],'scr','chat_1'),(LT['b5']-0.25,'3d','mk_whathoodie'),(LT['b6'],'scr','chat_pfp'),
 (LT['c1'],'scr','story'),(FR('c2',0.6),'3d','me_twitch'),(LT['c3'],'3d','me_flop'),
 (LT['d1'],'3d','me_scroll'),(LT['d2'],'scr','listing'),(LT['d3'],'scr','tagzoom'),(LT['d4'],'scr','chat_mkt'),(LT['d5']+0.1,'3d','mk_firm'),
 (LT['e1'],'3d','me_dead'),(LT['e2'],'3d','pay'),(LT['e3']-0.2,'3d','end')]
def seg_at(t):
    cur=TL[0]
    for s in TL:
        if t>=s[0]: cur=s
    i=TL.index(cur); t1=TL[i+1][0] if i+1<len(TL) else END
    return cur,t1
#ENDHDR
from sets import *
import numpy as np, soundfile as sf
ENV={}
for k in ORDER:
    y,sr=sf.read('/home/claude/hood/%s.wav'%k); n=int(len(y)/sr*30)+1
    e=np.array([np.sqrt(np.mean(y[int(i*sr/30):int((i+1)*sr/30)]**2)+1e-9) for i in range(n)]); ENV[k]=np.clip(e/(e.max()+1e-9)*1.6,0,1)
def talk(t,voice):
    for k in ORDER:
        if VOICE[k]==voice and LT[k]<=t<LT[k]+D(k):
            i=int((t-LT[k])*30); return float(ENV[k][min(i,len(ENV[k])-1)])
    return 0.0
def blinkf(t,s=0): return 1.0 if ((t+s*1.3)%3.1)<0.1 else 0.0
GRAY=(150,150,158); YEL=(245,190,60); WHITE=(235,235,235); BLUE=(70,110,190)
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=setup(); w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.35,0.3,0.3)
    build_restaurant(0); tv,mscr=build_living(40); build_bedroom(80); build_mall(120); build_school(160); build_props()
    me=person('me',SKIN_A,BLUE,(40,40,50),(110,70,40),hoodie=True)
    mk=person('mk',SKIN_B,YEL,(60,70,110),(25,20,20),cap=(200,40,40),shoe=(250,250,250),hoodie=True)
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=0.03
    O=bpy.data.objects
    return dict(sc=sc,me=me,mk=mk,cam=cam,tv=tv,mscr=mscr,O=O)
def shake(t,a=0.006): return Vector((a*math.sin(t*1.7)+a*0.5*math.sin(t*4.3),a*0.6*math.sin(t*2.3),a*math.sin(t*1.9+1)+a*0.4*math.sin(t*5.1)))
def look(S,loc,tgt,lens,t,fstop=2.2,drift=(0,0,0),lt=0):
    c=S['cam']; L=Vector(loc)+Vector(drift)*lt+shake(t); T=Vector(tgt)
    c.location=L; d=T-L; c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
    c.data.dof.use_dof=True; c.data.dof.focus_distance=d.length; c.data.dof.aperture_fstop=fstop
def hide_props(S):
    for n in ('hoodie_flat','hoodie_bundle','cash','candle','rose','yphone','ctrl','shoebox','check'): S['O'][n].location=(0,0,-5)
def attach(S,name,p,side,off=(0,0,0),rot=None):
    bpy.context.view_layer.update(); o=S['O'][name]; o.matrix_world=p['arms'][side]['hand'].matrix_world.copy(); o.location=o.location+Vector(off)
    if rot: o.rotation_euler=rot
def stand(p,loc,yaw=0): reset(p); p['root'].location=loc; p['root'].rotation_euler=(0,0,yaw)
def HDW(p,dz=0.2): return p['head'].matrix_world@Vector((0,0,dz))
def frontcam(p,dist,h=0.0,side=0.0,yaw=0.0):
    bpy.context.view_layer.update(); hd=HDW(p); a=yaw+side
    f=Vector((math.sin(a),-math.cos(a),0)); return hd+f*dist+Vector((0,0,h)),hd
def apply(S,t,name,lt):
    me,mk=S['me'],S['mk']; hide_props(S)
    mt=talk(t,'am_puck')
    hooded=t>=LT['b1']-0.6 and t<LT['d5']
    set_shirt(mk,GRAY if hooded else (WHITE if t>=LT['d5'] else YEL),hood=hooded)
    set_shirt(me,GRAY if name=='end' else BLUE,hood=(name=='end'))
    for p in (me,mk): reset(p)
    breathe(me,t); breathe(mk,t,1.0)
    # ---------- bedroom ----------
    if name in ('bed_wide','mk_shiver','me_bed','mk_shiver2','mk_ask','me_squint','handoff','me_twitch','me_flop','me_scroll','me_dead','pay','end'):
        # me on bed edge
        me['root'].location=(79.2,1.15,0); me['root'].rotation_euler=(0,0,0.15); sit(me,0.5)
        me['arms']['L']['sh'].rotation_euler=(-0.35,0,-0.15); me['arms']['R']['sh'].rotation_euler=(-0.35,0,0.15)
        face(me,squint=0.4+0.6*blinkf(t),brow=0)
        # marcus standing
        mk['root'].location=(80.3,-0.2,0); mk['root'].rotation_euler=(0,0,-2.5)
        if name in ('me_twitch','me_flop','me_scroll','me_dead','end'): mk['root'].location=(0,0,-20)
        face(mk,mouth=mt,squint=blinkf(t,1),brow=0.3)
        if name in ('bed_wide','mk_shiver','mk_shiver2','me_bed') or (name=='mk_ask'):
            for nm,s in (('L',-1),('R',1)): mk['arms'][nm]['sh'].rotation_euler=(-1.1,0,-s*0.55); mk['arms'][nm]['el'].rotation_euler=(-1.7,0,0)
            sv=0.02*math.sin(t*45); mk['chest'].rotation_euler=(0,sv,0); mk['head'].rotation_euler=(0.1,0,0)
            face(mk,mouth=mt,brow=0.9,squint=0.2+blinkf(t,1))
        if name=='mk_ask':
            mk['arms']['R']['sh'].rotation_euler=(-0.5,0,0.2); mk['arms']['R']['el'].rotation_euler=(-1.0,0,0); gesture(mk,t,mt,'R')
        if name=='handoff':
            stand(me,(79.7,0.6,0),0.64); me['arms']['R']['sh'].rotation_euler=(-1.3,0,0.1); me['arms']['R']['el'].rotation_euler=(-0.2,0,0)
            face(me,squint=0.4,brow=-0.2)
            u=sm(lt/1.4); attach(S,'hoodie_bundle',me if u<0.6 else mk,'R',(0,0,0))
            mk['arms']['R']['sh'].rotation_euler=(-1.2*u,0,-0.1); mk['arms']['R']['el'].rotation_euler=(-0.3,0,0)
            face(mk,mouth=0.4,brow=0.9)
            if u>=0.6: attach(S,'hoodie_bundle',mk,'R')
        if name=='me_twitch': face(me,squint=0.25 if (t*7)%1<0.5 else 0.9,brow=-1.0); me['arms']['R']['sh'].rotation_euler=(-1.0,0,0.3); me['arms']['R']['el'].rotation_euler=(-1.3,0,0); attach(S,'yphone',me,'R',rot=(1.2,0,0.15))
        if name in ('me_scroll',): me['arms']['R']['sh'].rotation_euler=(-1.0,0,0.3); me['arms']['R']['el'].rotation_euler=(-1.3,0,0); me['head'].rotation_euler=(0.3,0,0); attach(S,'yphone',me,'R',rot=(1.2,0,0.15))
        if name=='me_flop':
            u=sm(lt/0.8); me['hips'].rotation_euler=(1.3*u,0,0); me['arms']['L']['sh'].rotation_euler=(-2.6*u,0,-0.5); me['arms']['R']['sh'].rotation_euler=(-2.6*u,0,0.5)
        if name=='me_dead': face(me,squint=0.15,brow=0.3); me['head'].rotation_euler=(0,0,0)
        if name=='pay':
            stand(me,(79.7,0.6,0),0.64); me['arms']['R']['sh'].rotation_euler=(-1.3,0,0.1); attach(S,'cash',me if lt<1.0 else mk,'R')
            face(me,squint=0.6,brow=0.5); mk['arms']['R']['sh'].rotation_euler=(-1.25,0,-0.1); face(mk,mouth=0.5,brow=-0.5)
            mk['arms']['L']['sh'].rotation_euler=(-1.2,0,0.4); mk['arms']['L']['el'].rotation_euler=(-0.8,0,0); attach(S,'hoodie_bundle',mk,'L')
            if lt>=1.0: attach(S,'cash',mk,'R')
        if name=='end':
            me['arms']['L']['sh'].rotation_euler=(-0.2,0,-0.1); me['arms']['R']['sh'].rotation_euler=(-0.2,0,0.1); face(me,squint=0.5,brow=0.6)
            mk['root'].location=(0,0,-20)
        bpy.context.view_layer.update()
        if name=='bed_wide': look(S,(81.6,-1.6,1.55),(79.9,0.6,1.0),24,t,4,(-0.08,0.05,0),lt)
        elif name in ('mk_shiver','mk_shiver2','mk_ask'): L,T=frontcam(mk,1.4 if name!='mk_shiver2' else 2.0,-0.05,0.2 if name=='mk_ask' else -0.25,-2.5); look(S,L,T-Vector((0,0,0.12 if name!='mk_shiver2' else 0.35)),32,t,2,(0,0,0),lt)
        elif name in ('me_bed','me_squint','me_twitch','me_dead','me_scroll','end'):
            dist={'me_bed':1.7,'me_squint':1.1,'me_twitch':1.0,'me_dead':1.3,'me_scroll':1.6,'end':1.9}[name]; L,T=frontcam(me,dist,0.0,{'me_bed':0.3,'me_squint':-0.1,'me_twitch':0.15,'me_dead':0,'me_scroll':-0.35,'end':0.2}[name],0.15)
            look(S,L,T-Vector((0,0,0.18 if dist<1.5 else 0.4)),34,t,2,(0,0,0),lt)
        elif name=='me_flop': look(S,(80.2,-0.5,1.6),(79.2,1.4,0.6),26,t,3)
        elif name in ('handoff','pay'): look(S,(81.45,1.3,1.5),(80.0,0.2,1.2),26,t,3,(0,-0.06,0),lt)
    elif name in ('hall_walk','hall_lean'):
        if name=='hall_walk':
            stand(mk,(160.2,3.0-1.1*lt,0),0); walk(mk,t); face(mk,squint=0.3,brow=-0.3); mk['head'].rotation_euler=(0,0,0.1*math.sin(t*2))
            bpy.context.view_layer.update(); hd=HDW(mk); look(S,hd+Vector((0.35,-1.9,0.0)),hd-Vector((0,0,0.45)),30,t,2.5)
        else:
            stand(mk,(161.75,0.4,0),-math.pi/2+0.35)
            mk['arms']['L']['sh'].rotation_euler=(0,0,-0.2); mk['arms']['R']['sh'].rotation_euler=(-1.0,0,0.2); mk['arms']['R']['el'].rotation_euler=(-1.5,0,0)
            mk['legs']['L']['th'].rotation_euler=(0,0.25,0); face(mk,squint=0.45,brow=0.2); attach(S,'yphone',mk,'R',rot=(1.2,0,1.8))
            bpy.context.view_layer.update(); hd=HDW(mk); look(S,(160.3,-0.9,1.6),hd-Vector((0,0,0.3)),30,t,2.4,(0.04,0,0),lt)
    elif name in ('couch_hood','mk_whathoodie','mk_firm'):
        stand(mk,(40,1.25,0),0); sit(mk,0.5); mk['chest'].rotation_euler=(-0.12,0,0)
        for nm,s in (('L',-1),('R',1)): mk['arms'][nm]['sh'].rotation_euler=(-0.8,0,s*0.25); mk['arms'][nm]['el'].rotation_euler=(-1.1,0,0)
        S['tv'].data.materials[0].diffuse_color=(*[v*(0.8+0.2*math.sin(t*9)) for v in (0.13,0.3,0.75)],1)
        face(mk,mouth=mt,squint=0.45+0.55*blinkf(t,1),brow=0)
        if name=='mk_firm': mk['arms']['R']['sh'].rotation_euler=(-1.0,0,0.3); mk['arms']['R']['el'].rotation_euler=(-1.3,0,0); attach(S,'yphone',mk,'R',rot=(1.2,0,-0.1)); face(mk,mouth=mt,squint=0.5,brow=-0.6)
        else:
            bpy.context.view_layer.update(); S['O']['ctrl'].location=(mk['arms']['L']['hand'].matrix_world.translation+mk['arms']['R']['hand'].matrix_world.translation)/2; S['O']['ctrl'].rotation_euler=(0.5,0,0)
        if name=='mk_whathoodie': face(mk,mouth=mt,squint=0.2,brow=0.7); mk['head'].rotation_euler=(0,0,0.15)
        bpy.context.view_layer.update(); hd=HDW(mk)
        if name=='couch_hood': look(S,(41.2,-0.9,1.35),hd-Vector((0,0,0.4)),28,t,2.5,(-0.05,0.05,0),lt)
        else: look(S,hd+Vector((0.25,-1.15,-0.05)),hd-Vector((0,0,0.15)),34,t,2,(0,0.04,0),lt)
    elif name=='mall_hood':
        stand(mk,(120.3,0.8-0.9*lt,0),0); walk(mk,t,0.9); face(mk,squint=0.3,brow=0.4,mouth=0.3)
        bpy.context.view_layer.update(); hd=HDW(mk); look(S,hd+Vector((-0.8,-1.8,0.05)),hd-Vector((0,0,0.4)),28,t,2.6)
    elif name=='story_still':
        set_shirt(mk,GRAY,True); stand(mk,(0.3,-0.85,0),math.pi); sit(mk)
        for a in mk['arms'].values(): a['sh'].rotation_euler=(-0.9,0,0); a['el'].rotation_euler=(-0.7,0,0)
        mk['arms']['R']['sh'].rotation_euler=(-2.8,0,0.3); face(mk,mouth=0.55,brow=0.8,squint=0.1)
        S['O']['candle'].location=(0.1,0,0.79); S['O']['rose'].location=(-0.2,0.1,0.79); me['root'].location=(0,0,-20)
        bpy.context.view_layer.update(); look(S,(0.05,0.55,1.3),(0.3,-0.85,1.15),30,0,2.4)
    elif name=='listing_still':
        me['root'].location=(0,0,-20); mk['root'].location=(0,0,-20)
        S['O']['hoodie_flat'].location=(78.95,1.55,0.6); S['O']['hoodie_flat'].rotation_euler=(0,0,0.1)
        look(S,(78.95,1.35,2.6),(78.95,1.6,0.56),30,0,6)
    elif name=='pfp_still':
        set_shirt(mk,GRAY,True); stand(mk,(40,1.25,0),0); sit(mk,0.5); face(mk,mouth=0.0,squint=0.1,brow=0.5)
        mk['arms']['R']['sh'].rotation_euler=(-2.2,0,0.6); mk['arms']['R']['el'].rotation_euler=(-1.5,0,0)
        bpy.context.view_layer.update(); hd=HDW(mk); look(S,hd+Vector((0.0,-1.0,0.0)),hd-Vector((0,0,0.1)),40,0,2)
if __name__=="__main__":
    S=build(); os.makedirs('/home/claude/hood/frames',exist_ok=True)
    if os.environ.get('STILL'):
        for nm in (os.environ.get('ONLY','story_still,listing_still,pfp_still').split(',')):
            apply(S,LT['c1'],nm,0); bpy.context.view_layer.update(); S['sc'].render.filepath='/home/claude/hood/%s.png'%nm; bpy.ops.render.render(write_still=True)
        sys.exit()
    i,n=int(sys.argv[-2]),int(sys.argv[-1])
    frames=[f for f in range(int(END*30)) if seg_at(f/30)[0][1]=='3d'][i::n]
    if os.environ.get('PREV'): frames=[int(float(x)*30) for x in os.environ['PREV'].split(',')]
    for fi in frames:
        fn='/home/claude/hood/frames/%05d.png'%fi
        if os.path.exists(fn) and not os.environ.get('PREV'): continue
        t=fi/30; (t0,kind,name),t1=seg_at(t)
        if kind!='3d': continue
        apply(S,t,name,t-t0); bpy.context.view_layer.update()
        S['sc'].render.filepath=fn; bpy.ops.render.render(write_still=True)
    print('DONE',i,flush=True)
