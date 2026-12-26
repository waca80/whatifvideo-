import bpy, math, sys, json, os
from mathutils import Vector
sys.path.insert(0,'/home/claude/wal')
#HDR
META=json.load(open('/home/claude/wal/meta.json'))
from script import LINES
ORDER=[k for k,_,_ in LINES]; VOICE={k:v for k,_,v in LINES}
GAP={k:0.35 for k in ORDER}; GAP.update({'h1':0.15,'b3':0.6,'b4':0.5,'b7':0.6,'c4':0.5,'d2':0.4,'d3':0.8,'d5':0.4,'e2':0.7,'e3':0.7,'e4':0.8})
LT={}; cur=0
for k in ORDER: cur+=GAP[k]; LT[k]=cur; cur+=META[k]['dur']
END=cur+1.6
def D(k): return META[k]['dur']
def FR(k,f): return LT[k]+D(k)*f
def clamp(x,a=0,b=1): return min(max(x,a),b)
def sm(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,u): return a+(b-a)*u
# timeline: (t0, kind, name)  kind '3d' or 'scr'
TL=[(0,'3d','wide'),(1.9,'3d','mk_cu'),(LT['a1'],'3d','me_cu'),(FR('a1',0.5),'3d','check'),(LT['a2'],'3d','mk_pat'),(FR('a2',0.62),'3d','me_cu'),(LT['a3'],'3d','mk_cu'),(LT['a4'],'3d','me_cu'),(LT['a5'],'3d','mk_heart'),
 (LT['b1'],'3d','card'),(FR('b1',0.5),'scr','chat1_1'),(LT['b2'],'scr','chat1_2'),(LT['b3'],'scr','chat1_3'),
 (LT['b4'],'3d','mk_couch'),(FR('b4',0.42),'3d','phone_table'),(FR('b4',0.68),'3d','mk_flip'),(LT['b5'],'scr','chat1_4'),(LT['b6'],'scr','chat1_5'),(LT['b6']+D('b6')+0.05,'3d','mk_couch_cu'),
 (LT['b7'],'3d','me_bed'),(LT['c1'],'scr','story_load'),(LT['c2'],'scr','story'),(FR('c2',0.5),'3d','mk_mall'),(LT['c3'],'scr','chat2'),(LT['c4'],'3d','mk_mall_cu'),
 (LT['d1'],'scr','pay_req'),(LT['d2'],'scr','pay_declined'),(LT['d3'],'3d','me_buzz'),(LT['d4'],'scr','pay_gas'),(LT['d5'],'3d','me_floor'),
 (LT['e1'],'scr','group'),(LT['e2'],'3d','me_bed2'),(LT['e3'],'scr','group_bet'),(LT['e4'],'3d','wide_end')]
def seg_at(t):
    cur=TL[0]
    for s in TL:
        if t>=s[0]: cur=s
    i=TL.index(cur); t1=TL[i+1][0] if i+1<len(TL) else END
    return cur,t1
#ENDHDR
from sets import *
import wave, struct
def env_load():
    import numpy as np, soundfile as sf
    E={}
    for k in ORDER:
        y,sr=sf.read('/home/claude/wal/%s.wav'%k); n=int(len(y)/sr*30)+1
        e=np.array([np.sqrt(np.mean(y[int(i*sr/30):int((i+1)*sr/30)]**2)+1e-9) for i in range(n)]); E[k]=np.clip(e/(e.max()+1e-9)*1.6,0,1)
    return E
ENV=env_load()
def talk(t,voice):
    for k in ORDER:
        if VOICE[k]==voice and LT[k]<=t<LT[k]+D(k):
            i=int((t-LT[k])*30); return float(ENV[k][min(i,len(ENV[k])-1)])
    return 0.0
def blinkf(t,s=0): return 1.0 if ((t+s*1.3)%3.1)<0.1 else 0.0
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=setup(); w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.35,0.3,0.3)
    build_restaurant(0); tv,mscr=build_living(40); build_bedroom(80); build_mall(120)
    me=person('me',SKIN_A,(70,110,190),(40,40,50),(110,70,40))
    mk=person('mk',SKIN_B,(245,190,60),(60,70,110),(25,20,20),cap=(200,40,40),shoe=(250,250,250))
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=0.03
    O=bpy.data.objects
    return dict(sc=sc,me=me,mk=mk,cam=cam,tv=tv,mscr=mscr,check=O['check'],card=[o for o in O if o.name.startswith('Cube') and abs(o.location.z+5)<0.01 and o.dimensions.x<0.1][0],
                mphone=O['mphone'],ctrl=O['ctrl'],yphone=O['yphone'],sbox=O['shoebox'])
def look(S,loc,tgt,lens,fstop=2.8):
    c=S['cam']; c.location=Vector(loc); d=Vector(tgt)-Vector(loc); c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
    c.data.dof.use_dof=True; c.data.dof.focus_distance=d.length; c.data.dof.aperture_fstop=fstop
def HD(p,dz=0.17): return p['head'].matrix_world@Vector((0,0,dz))
def hand_to(p,side,phone):
    phone.parent=None; phone.matrix_world=p['arms'][side]['hand'].matrix_world.copy()
def pose_restaurant(S,t):
    me,mk=S['me'],S['mk']
    for p in (me,mk): reset(p)
    me['root'].location=(-0.3,0.85,0); me['root'].rotation_euler=(0,0,0); sit(me)
    mk['root'].location=(0.3,-0.85,0); mk['root'].rotation_euler=(0,0,math.pi); sit(mk)
    for p in (me,mk):
        for a in p['arms'].values(): a['sh'].rotation_euler=(-0.9,0,0); a['el'].rotation_euler=(-0.7,0,0)
    me['head'].rotation_euler=(0,0,0.04*math.sin(t*1.3))
    mk['head'].rotation_euler=(0,0,0.05*math.sin(t*1.1))
def apply(S,t,name,lt):
    me,mk=S['me'],S['mk']; cam=S['cam']
    S['card'].location=(0,0,-5); S['sbox'].location=(0,0,-5); S['ctrl'].location=(0,0,-5); S['yphone'].location=(0,0,-5)
    S['mphone'].parent=None; S['mphone'].location=(40.1,0.05,0.46); S['mphone'].rotation_euler=(0,0,0.2)
    S['check'].location=(0,0,0.79) if t>=FR('a1',0.45) else (0,0,-5)
    mt=talk(t,'am_puck')
    if name in ('wide','check','mk_pat','mk_cu','me_cu','mk_heart','card','wide_end'):
        pose_restaurant(S,t)
        face(me,mouth=0,squint=0.35+0.65*blinkf(t),brow=0)
        face(mk,mouth=mt,brow=0.6 if name in('mk_cu','mk_pat') else 0,squint=blinkf(t,1),look=0.0)
        if name=='mk_pat':
            u=(t*3.2)%2
            a=mk['arms']['L'] if u<1 else mk['arms']['R']; b=mk['arms']['R'] if u<1 else mk['arms']['L']
            a['sh'].rotation_euler=(0.15,0,0.35 if a is mk['arms']['L'] else -0.35); a['el'].rotation_euler=(-0.3,0,0)
            b['sh'].rotation_euler=(-0.5,0,0.1); b['el'].rotation_euler=(-1.4,0,0)
            mk['chest'].rotation_euler=(0,0,0.15*math.sin(t*6)); face(mk,mouth=0,brow=0.8,look=math.sin(t*4))
            mk['head'].rotation_euler=(0,0,0.25*math.sin(t*4))
        if name=='mk_heart':
            mk['arms']['R']['sh'].rotation_euler=(-0.6,0,0.5); mk['arms']['R']['el'].rotation_euler=(-1.9,0,0)
            mk['arms']['L']['sh'].rotation_euler=(-1.3,0,-0.3); mk['arms']['L']['el'].rotation_euler=(-0.8,0,0)
            face(mk,mouth=mt,brow=0.9,squint=0.2)
        if name=='me_cu': face(me,mouth=talk(t,'am_michael') if LT['a4']<=t<LT['a5'] else 0,squint=0.5+0.5*blinkf(t),brow=-0.3)
        if name=='card':
            S['card'].location=(lerp(-0.25,-0.02,sm(lt/0.8)),lerp(0.35,0.02,sm(lt/0.8)),0.81); S['card'].rotation_euler=(0,0,0.3)
            me['arms']['R']['sh'].rotation_euler=(-1.25,0,0.25); me['arms']['R']['el'].rotation_euler=(-0.2,0,0)
        if name=='wide_end':
            mk['arms']['R']['sh'].rotation_euler=(-2.9,0,-0.2); mk['arms']['R']['el'].rotation_euler=(-0.4*math.sin(t*8),0,0); face(mk,mouth=0.5,brow=0.8)
        shots={'wide':((1.9,-1.4,1.75),(0,0,1.0),22),'check':((0.25,-0.35,1.15),(0,0,0.8),40),'mk_pat':((0.0,0.3,1.35),(0.3,-0.85,1.05),30),
               'mk_cu':((0.15,0.05,1.3),(0.3,-0.85,1.27),42),'me_cu':((-0.15,-0.05,1.3),(-0.3,0.85,1.27),42),'mk_heart':((0.1,0.15,1.28),(0.3,-0.85,1.2),34),
               'card':((0.35,-0.25,1.25),(-0.05,0.05,0.8),38),'wide_end':((1.9,-1.4,1.75),(0,0,1.0),22)}
        loc,tgt,lens=shots[name]
        if name in ('wide','wide_end'): loc=(loc[0]-0.3*lt/4,loc[1]+0.3*lt/4,loc[2])
        elif name.endswith('cu'): loc=Vector(loc).lerp(Vector(tgt),0.04*lt)
        look(S,loc,tgt,lens,2.0)
    elif name in ('mk_couch','phone_table','mk_flip','mk_couch_cu'):
        reset(mk); mk['root'].location=(40,1.25,0); mk['root'].rotation_euler=(0,0,0); sit(mk,0.5)
        mk['chest'].rotation_euler=(-0.15,0,0)
        for a in mk['arms'].values(): a['sh'].rotation_euler=(-0.8,0,0); a['el'].rotation_euler=(-1.1,0,0)
        mk['arms']['L']['sh'].rotation_euler=(-0.8,0,-0.25); mk['arms']['R']['sh'].rotation_euler=(-0.8,0,0.25)
        bpy.context.view_layer.update()
        S['ctrl'].matrix_world=mk['arms']['R']['hand'].matrix_world.copy(); S['ctrl'].location=(mk['arms']['L']['hand'].matrix_world.translation+mk['arms']['R']['hand'].matrix_world.translation)/2
        S['ctrl'].rotation_euler=(0.5,0,0)
        face(mk,mouth=mt,squint=0.45,look=0.0); S['tv'].data.materials[0].diffuse_color=(*[v*(0.8+0.2*math.sin(t*9)) for v in (0.13,0.3,0.75)],1)
        if name in ('phone_table','mk_flip'):
            S['mscr'].data.materials[0].diffuse_color=(0.6,0.9,1,1) if (t*3)%1<0.6 else (0.2,0.4,0.6,1)
        if name=='mk_flip' and lt>0.6:
            S['mphone'].rotation_euler=(math.pi,0,0.2); S['mphone'].location=(40.1,0.05,0.465)
            mk['head'].rotation_euler=(0,0,0)
        if name=='mk_flip' and lt<0.8:
            mk['arms']['R']['sh'].rotation_euler=(-1.3,0,0.35); mk['arms']['R']['el'].rotation_euler=(-0.2,0,0); mk['chest'].rotation_euler=(-0.35,0,0)
        if name=='mk_couch_cu': face(mk,mouth=mt,squint=0.6,brow=0)
        shots={'mk_couch':((41.3,-1.2,1.4),(40,1.1,0.9),26),'phone_table':((40.45,-0.3,0.85),(40.1,0.05,0.46),45),'mk_flip':((41.0,-0.7,1.1),(40.1,0.6,0.7),28),'mk_couch_cu':((40.25,0.15,1.15),(40,1.2,1.15),40)}
        loc,tgt,lens=shots[name]; look(S,loc,tgt,lens,2.0)
    elif name in ('me_bed','me_buzz','me_floor','me_bed2'):
        reset(me); me['root'].location=(79.3,1.3,0); me['root'].rotation_euler=(0,0,0.25); sit(me,0.5)
        me['arms']['R']['sh'].rotation_euler=(-0.9,0,0.3); me['arms']['R']['el'].rotation_euler=(-1.3,0,0)
        me['arms']['L']['sh'].rotation_euler=(-0.3,0,-0.1); me['head'].rotation_euler=(0.25,0,0)
        bpy.context.view_layer.update(); S['yphone'].matrix_world=me['arms']['R']['hand'].matrix_world.copy(); S['yphone'].rotation_euler=(1.2,0,0.25)
        face(me,squint=0.55+0.45*blinkf(t),brow=-0.2)
        if name=='me_buzz':
            S['yphone'].location.x+=0.006*math.sin(t*90); face(me,squint=0.3 if (t%0.5)<0.25 else 0.8,brow=-0.8)
        if name=='me_floor':
            reset(me); me['root'].location=(80.6,-1.0,0.13); me['root'].rotation_euler=(-math.pi/2,0,0); me['hips'].location=(0,0,0.92)
            for a,s in ((me['arms']['L'],-1),(me['arms']['R'],1)): a['sh'].rotation_euler=(0,0,s*0.6)
            face(me,squint=0.2,brow=0)
            look(S,(80.75,-0.45,1.9),(80.6,0.35,0.15),30,4.0); return
        shots={'me_bed':((79.0,0.0,1.3),(79.3,1.3,1.1),34),'me_buzz':((78.95,0.25,1.2),(79.3,1.3,1.15),40),'me_bed2':((78.9,0.2,1.25),(79.3,1.3,1.12),40)}
        loc,tgt,lens=shots[name]; loc=Vector(loc).lerp(Vector(tgt),0.03*lt); look(S,loc,tgt,lens,2.0)
    elif name in ('mk_mall','mk_mall_cu','story_still'):
        reset(mk); mk['root'].location=(120,1.0,0); mk['root'].rotation_euler=(0,0,0)
        mk['arms']['R']['sh'].rotation_euler=(-1.4,0,0.2); mk['arms']['R']['el'].rotation_euler=(-0.5,0,0)
        mk['arms']['L']['sh'].rotation_euler=(-2.9,0,-0.3); mk['arms']['L']['el'].rotation_euler=(-0.3,0,0)
        bpy.context.view_layer.update(); S['sbox'].matrix_world=mk['arms']['R']['hand'].matrix_world.copy(); S['sbox'].rotation_euler=(0,0,0.1); S['sbox'].location.y-=0.1
        face(mk,mouth=mt if name=='mk_mall_cu' else 0.4,brow=0.9,squint=0.1)
        mk['head'].rotation_euler=(0.05*math.sin(t*3),0,0.08*math.sin(t*2))
        shots={'mk_mall':((120.5,-0.8,1.4),(120,1.0,1.1),32),'mk_mall_cu':((120.15,0.05,1.55),(120,1.0,1.55),40),'story_still':((120.4,-1.2,1.35),(120,1.0,1.1),30)}
        loc,tgt,lens=shots[name]; look(S,loc,tgt,lens,2.0)
if __name__=="__main__":
    S=build(); os.makedirs('/home/claude/wal/frames',exist_ok=True)
    if os.environ.get('STILL'):
        apply(S,LT['c2'],'story_still',0); bpy.context.view_layer.update(); S['sc'].render.filepath='/home/claude/wal/story.png'; bpy.ops.render.render(write_still=True); sys.exit()
    i,n=int(sys.argv[-2]),int(sys.argv[-1])
    frames=[f for f in range(int(END*30)) if seg_at(f/30)[0][1]=='3d']
    frames=frames[i::n]
    if os.environ.get('PREV'): frames=[int(float(x)*30) for x in os.environ['PREV'].split(',')]
    for fi in frames:
        fn='/home/claude/wal/frames/%05d.png'%fi
        if os.path.exists(fn) and not os.environ.get('PREV'): continue
        t=fi/30; (t0,kind,name),t1=seg_at(t)
        if kind!='3d': continue
        apply(S,t,name,t-t0); bpy.context.view_layer.update()
        S['sc'].render.filepath=fn; bpy.ops.render.render(write_still=True)
    print('DONE',i,flush=True)
