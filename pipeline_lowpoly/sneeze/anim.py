import bpy, math, sys, json, os
from mathutils import Vector
sys.path.insert(0,'/home/claude/sneeze')
#HDR
META=json.load(open('/home/claude/sneeze/meta.json'))
from script import LINES
ORDER=[k for k,_,_ in LINES]; VOICE={k:v for k,_,v in LINES}
GAP={k:0.3 for k in ORDER}; GAP.update({'h1':0.1,'a3':0.4,'b1':0.6,'c1':0.4,'c2':0.5,'d1':0.5,'d3':0.4,'e1':1.2,'e2':0.4})
LT={}; cur=0
for k in ORDER: cur+=GAP[k]; LT[k]=cur; cur+=META[k]['dur']
END=cur+1.6
def D(k): return META[k]['dur']
def FR(k,f): return LT[k]+D(k)*f
def clamp(x,a=0,b=1): return min(max(x,a),b)
def sm(x): x=clamp(x); return x*x*(3-2*x)
def lerp(a,b,u): return a+(b-a)*u
TL=[(0,'3d','cu_pinch'),(FR('h1',0.55),'3d','hosp_bed'),(LT['a1'],'3d','mall_walk'),(FR('a1',0.6),'3d','cu_ah'),(LT['a2'],'3d','mall_wide'),(LT['a3'],'3d','cu_pinch'),
 (LT['b1'],'scr','xray'),(LT['c1'],'scr','xray_pop'),(LT['c2'],'scr','xray_leak'),(LT['c3'],'3d','cu_swell'),(LT['c4'],'3d','hosp_doc'),
 (LT['d1'],'3d','hosp_bed'),(FR('d1',0.6),'3d','hosp_cu'),(LT['d2'],'3d','doc_cu'),(LT['d3'],'3d','sneeze_free'),(LT['e1'],'scr','speedo'),(LT['e2'],'3d','sneeze_free2')]
T_POP=LT['c1']
def seg_at(t):
    cur=TL[0]
    for s in TL:
        if t>=s[0]: cur=s
    i=TL.index(cur); t1=TL[i+1][0] if i+1<len(TL) else END
    return cur,t1
#ENDHDR
from sets import *
def blinkf(t,s=0): return 1.0 if ((t+s*1.3)%3.1)<0.1 else 0.0
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=setup(); w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.35,0.3,0.3)
    build_mall(120); build_hospital(200)
    g=person('guy',(230,180,140),(70,150,110),(50,55,75),(90,60,35),hoodie=True)
    doc=person('doc',(160,110,80),(245,245,248),(70,110,170),(20,18,18),hoodie=True)
    bx=person('bx',(200,150,110),(220,90,90),(40,40,50),(30,25,20),hoodie=True)
    neck=ico(0.11,(0,0,0.58),(230,180,140),g['chest'],sub=2,scale=(1,1,0.7))
    steth=empty('steth',(0,0,-5)); cyl(0.03,0.01,(0,0,0),(200,200,210),steth,v=10,rot=(math.pi/2,0,0)); box(0.01,0.01,0.3,(0,0.02,0.15),(40,40,50),steth)
    cloud=[ico(0.05,(0,0,-5),(225,240,250),sub=1) for k in range(24)]
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=0.03
    return dict(sc=sc,g=g,doc=doc,bx=bx,neck=neck,steth=steth,cloud=cloud,cam=cam,O=bpy.data.objects)
def shake(t,a=0.006): return Vector((a*math.sin(t*1.7)+a*0.5*math.sin(t*4.3),a*0.6*math.sin(t*2.3),a*math.sin(t*1.9+1)+a*0.4*math.sin(t*5.1)))
def look(S,L,T,lens,t,fstop=2.2):
    c=S['cam']; L=Vector(L)+shake(t); T=Vector(T); c.location=L; d=T-L; c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
    c.data.dof.use_dof=True; c.data.dof.focus_distance=d.length; c.data.dof.aperture_fstop=fstop
def HDW(p,dz=0.2): return p['head'].matrix_world@Vector((0,0,dz))
def stand(p,loc,yaw=0): reset(p); p['root'].location=loc; p['root'].rotation_euler=(0,0,yaw)
def hs(p): return [c for c in p['head'].children if c.type=='EMPTY'][0]
def pinch(p,t,amt=1.0):
    a=p['arms']['R']; a['sh'].rotation_euler=(-1.7*amt,0,-0.7*amt); a['el'].rotation_euler=(-1.3*amt,0,0)
    h=hs(p); puff=1.2*(1+0.12*amt+0.01*math.sin(t*30)); h.scale=(puff,1.2,1.2)
    for e in p['eyes']: e.scale=(0.75*(1+0.4*amt),0.35,1.15*(1+0.45*amt))
    p['mouth'].scale=(0.04,0.015,0.006)
    p['head'].rotation_euler=(0.02*math.sin(t*40)*amt,0,0.02*math.sin(t*33)*amt)
def apply(S,t,name,lt):
    g,doc,bx=S['g'],S['doc'],S['bx']
    for p in (g,doc,bx): reset(p); hs(p).scale=(1.2,1.2,1.2); breathe(p,t)
    doc['root'].location=(0,0,-30); bx['root'].location=(0,0,-30); S['steth'].location=(0,0,-5)
    for c in S['cloud']: c.location=(0,0,-5)
    sw=0.0
    if t>=FR('c2',0.4): sw=sm((t-FR('c2',0.4))/2.5)
    if t>=LT['d3']: sw=0
    S['neck'].scale=(0.42+1.3*sw,0.42+1.1*sw,0.5+0.7*sw)
    face(g,squint=blinkf(t),brow=0)
    if name in ('cu_pinch','mall_walk','cu_ah','mall_wide','cu_swell','sneeze_free','sneeze_free2'):
        if name=='mall_walk':
            stand(g,(120.3,0.6-0.8*lt,0),0); walk(g,t,0.9); face(g,squint=0.2,brow=0)
            bpy.context.view_layer.update(); hd=HDW(g); look(S,hd+Vector((0.5,-1.8,0.0)),hd-Vector((0,0,0.4)),30,t,2.6)
        elif name=='mall_wide':
            stand(g,(120.3,0.2,0),0.15); stand(bx,(121.6,1.3,0),-0.9); sit(bx,0.42); face(bx,squint=0.5)
            u=clamp(lt/1.5); g['head'].rotation_euler=(-0.25*u,0,0.4*math.sin(t*3)*u); face(g,squint=0.6,brow=0.8,mouth=0.4*u)
            look(S,(119.0,-2.3,1.6),(120.6,0.6,1.1),24,t,4)
        else:
            stand(g,(120.3,0.2,0),0.1)
            if name=='cu_ah':
                u=clamp(lt/1.4); g['head'].rotation_euler=(-0.35*u,0,0); g['chest'].rotation_euler=(-0.12*u,0,0)
                face(g,squint=0.6+0.4*u,brow=1.0,mouth=0.6*u); g['arms']['R']['sh'].rotation_euler=(-0.5*u,0,0.2)
            elif name=='cu_pinch':
                u=1.0 if t<LT['a1'] else sm(lt/0.5); pinch(g,t,u); face(g,squint=0,brow=1.1*u,mouth=0)
                for e in g['eyes']: e.scale=(0.75*(1+0.4*u),0.35,1.15*(1+0.45*u))
                g['mouth'].scale=(0.04,0.015,0.006)
            elif name=='cu_swell':
                g['arms']['R']['sh'].rotation_euler=(-1.9,0,0.6); g['arms']['R']['el'].rotation_euler=(-1.9,0,0)
                g['arms']['L']['sh'].rotation_euler=(-1.6,0,-0.4); g['arms']['L']['el'].rotation_euler=(-1.6,0,0)
                face(g,squint=0,brow=1.2,mouth=0.6); g['head'].rotation_euler=(0,0,0.15*math.sin(t*5))
                for e in g['eyes']: e.scale=(0.95,0.35,1.5)
            elif name in ('sneeze_free','sneeze_free2'):
                ph=lt if name=='sneeze_free' else lt-0.5
                if ph<0.45: g['head'].rotation_euler=(-0.4*sm(ph/0.45),0,0); face(g,squint=0.8,brow=1,mouth=0.5)
                else:
                    q=ph-0.45; g['head'].rotation_euler=(0.35*math.exp(-q*3),0,0); g['chest'].rotation_euler=(0.2*math.exp(-q*3),0,0); face(g,squint=1.0,brow=-0.5,mouth=1.0 if q<0.4 else 0.2)
                    bpy.context.view_layer.update(); src=g['head'].matrix_world@Vector((0,-0.25,0.1))
                    for k,c in enumerate(S['cloud']):
                        a=k*2.39; r=0.12+0.06*(k%4); v=Vector((0.18*math.cos(a),-1.0-0.5*(k%3),0.18*math.sin(a)))
                        c.location=src+v*min(q,1.2)*0.3+Vector((r*math.cos(a)*q,0,r*math.sin(a)*q)); s=0.4+0.8*min(q,1.0); c.scale=(s,s,s)
            bpy.context.view_layer.update(); hd=HDW(g)
            if name=='cu_pinch': look(S,hd+Vector((0.12,-0.95+0.05*lt,-0.03)),hd-Vector((0,0,0.08)),36,t,1.8)
            elif name=='cu_ah': look(S,hd+Vector((-0.2,-1.0,-0.15)),hd-Vector((0,0,0.05)),36,t,1.8)
            elif name=='cu_swell': look(S,hd+Vector((0.25,-1.05,-0.2)),hd-Vector((0,0,0.22)),34,t,1.8)
            else: look(S,hd+Vector((1.3,-1.6,-0.15)),hd+Vector((0,-0.6,-0.2)),26,t,3)
    elif name in ('hosp_bed','hosp_cu','hosp_doc','doc_cu'):
        stand(g,(200,0.85,0.72),0); g['root'].rotation_euler=(-1.25,0,math.pi); g['hips'].location=(0,0,0.92)
        g['legs']['L']['th'].rotation_euler=(-0.3,0,0); g['legs']['R']['th'].rotation_euler=(-0.3,0,0)
        g['arms']['L']['sh'].rotation_euler=(0,0,-0.2); g['arms']['R']['sh'].rotation_euler=(0,0,0.2)
        face(g,squint=0.55+0.45*blinkf(t),brow=1.0); g['mouth'].scale=(0.045,0.015,0.008)
        if name in ('hosp_doc','doc_cu'):
            stand(doc,(200.75,-0.2,0),0.9); face(doc,squint=0.3+0.7*blinkf(t,1),brow=0.3)
            if name=='hosp_doc':
                doc['arms']['R']['sh'].rotation_euler=(-1.4,0,0.2); doc['arms']['R']['el'].rotation_euler=(-0.4,0,0); doc['chest'].rotation_euler=(-0.2,0,0)
                bpy.context.view_layer.update(); S['steth'].matrix_world=doc['arms']['R']['hand'].matrix_world.copy()
                look(S,(201.9,-1.4,1.7),(200.2,0.5,1.0),26,t,3)
            else:
                stand(doc,(200.9,-0.6,0),0.3); doc['arms']['R']['sh'].rotation_euler=(-2.6,0,0.3); doc['arms']['R']['el'].rotation_euler=(-0.3,0,0); face(doc,squint=0.3,brow=0.6,mouth=0.15*abs(math.sin(t*9)))
                bpy.context.view_layer.update(); hd=HDW(doc); look(S,hd+Vector((-0.45,-1.25,-0.05)),hd-Vector((0,0,0.25)),32,t,2)
        elif name=='hosp_bed': look(S,(201.6,-1.6,1.9),(200,0.6,0.9),26,t,3.5)
        else:
            bpy.context.view_layer.update(); hd=HDW(g,0.0); look(S,hd+Vector((0.0,0.95,0.8)),hd,30,t,2)
if __name__=="__main__":
    S=build(); os.makedirs('/home/claude/sneeze/frames',exist_ok=True)
    i,n=int(sys.argv[-2]),int(sys.argv[-1])
    frames=[f for f in range(int(END*30)) if seg_at(f/30)[0][1]=='3d'][i::n]
    if os.environ.get('PREV'): frames=[int(float(x)*30) for x in os.environ['PREV'].split(',')]
    for fi in frames:
        fn='/home/claude/sneeze/frames/%05d.png'%fi
        if os.path.exists(fn) and not os.environ.get('PREV'): continue
        t=fi/30; (t0,kind,name),t1=seg_at(t)
        if kind!='3d': continue
        apply(S,t,name,t-t0); bpy.context.view_layer.update()
        S['sc'].render.filepath=fn; bpy.ops.render.render(write_still=True)
    print('DONE',i,flush=True)
