import bpy, math, random, sys, json, os
from mathutils import Vector, Euler, Quaternion
sys.path.insert(0,'/home/claude/caf'); import rig
from rig import *
SKIN=(244,196,160)
def join_new(before,name):
    meshes=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
    bpy.context.view_layer.update()
    for o in meshes: mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]; bpy.ops.object.join(); j=bpy.context.object; j.name=name
    for o in [o for o in bpy.data.objects if o not in before and o.type=='EMPTY']: bpy.data.objects.remove(o)
    # set origin at base
    return j
def box(sx,sy,sz,loc,col,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=(sx,sy,sz); return obj_finish(o,M(col),parent,smooth=False)
def rbox(sx,sy,sz,loc,col,parent=None,bevel=0.08):
    o=box(sx,sy,sz,loc,col,parent); md=o.modifiers.new('b','BEVEL'); md.width=bevel; md.segments=3; return o
def person(name,loc,skin=SKIN,shirt=(255,120,30),pants=(40,170,200),hair=(110,70,40),seated=False,big=1.0,bald=False,glasses=None,nose=(230,150,130),cap=None,ponytail=False,mustache=False,suit=False):
    c=character(name,loc,skin=skin,shirt=shirt,pants=pants,hair=hair,glasses=glasses,nose=nose,big=big,bald=bald)
    h=c['head']
    # brows
    c['brows']=[]
    for s in (-1,1):
        b=capsule(0.03,0.16*big,(s*0.22*big,-0.55*big,0.85*big),(40,30,30),h,rot=(0,math.pi/2,0)); c['brows'].append(b)
    if cap:
        sph(0.66*big,(0,0.06,0.92*big),cap,h,scale=(1,1,0.55)); sph(0.36*big,(0,-0.5*big,0.86*big),cap,h,scale=(1.2,1,0.18))
    if ponytail:
        sph(0.3*big,(0,0.62*big,0.75*big),hair,h,scale=(0.8,1,1.3))
    if mustache:
        capsule(0.07*big,0.25*big,(0,-0.62*big,0.33*big),(70,50,40),h,rot=(0,math.pi/2,0))
    if suit:
        box(0.12,0.05,0.45,(0,-0.36,0.5),(200,40,50),c['hips'])
    if seated:
        for nm in ('L','R'): c['legs'][nm].rotation_euler=(math.radians(90),0,0)
        c['hips'].location.z=0.55
    return c
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=setup(); sc.display.render_aa='FXAA'; sc.view_settings.exposure=0.9
    w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.55,0.75,0.95)
    # floor checker
    import bmesh
    for parity,col in ((0,(235,238,250)),(1,(90,110,200))):
        me=bpy.data.meshes.new('floor%d'%parity); bm=bmesh.new()
        for i in range(-10,10):
            for j in range(-6,40):
                if (i+j)%2!=parity: continue
                vs=[bm.verts.new((i*1.2,j*1.2,0)),bm.verts.new((i*1.2+1.2,j*1.2,0)),bm.verts.new((i*1.2+1.2,j*1.2+1.2,0)),bm.verts.new((i*1.2,j*1.2+1.2,0))]; bm.faces.new(vs)
        bm.to_mesh(me); ob=bpy.data.objects.new('floor%d'%parity,me); bpy.context.collection.objects.link(ob); ob.data.materials.append(M(col))
    # walls
    box(24,70,0.2,(0,18,8),(60,70,150)); box(24,0.3,8,(0,44,4),(110,140,235)); box(24,0.3,8,(0,-8,4),(110,140,235)); box(0.3,60,8,(-11,18,4),(100,125,225)); box(0.3,60,8,(11,18,4),(100,125,225))
    box(24,0.35,1.4,(0,43.8,0.7),(40,50,110)); box(0.35,60,1.4,(-10.8,18,0.7),(40,50,110)); box(0.35,60,1.4,(10.8,18,0.7),(40,50,110))
    for k in range(6):
        box(0.05,3.2,2.6,(-10.82,2+k*7,4.2),(160,215,245)); box(0.05,3.2,2.6,(10.82,2+k*7,4.2),(160,215,245))
    box(9,0.1,1.4,(0,43.8,6.2),(220,60,60))
    bpy.ops.object.text_add(location=(0,43.7,5.75),rotation=(math.pi/2,0,0)); tx=bpy.context.object; tx.data.body='CAFETERIA'; tx.data.align_x='CENTER'; tx.data.size=1.0; tx.data.extrude=0.03; tx.data.materials.append(M((255,240,200)))
    # tables + crowd
    random.seed(4)
    cols=[(60,130,230),(230,80,80),(255,200,60),(120,200,90),(200,90,200),(250,140,60),(80,200,210),(240,240,240),(90,90,110)]
    hairs=[(60,40,30),(20,18,20),(230,190,90),(150,70,30),(90,60,40)]
    crowd=[]
    for side in (-1,1):
        for ti in range(5):
            ty=3+ti*7; tx_=side*4.6
            box(2.2,5.6,0.15,(tx_,ty,1.05),(240,240,245)); box(0.15,0.15,1.0,(tx_-0.9,ty-2.5,0.5),(120,120,130)); box(0.15,0.15,1.0,(tx_+0.9,ty+2.5,0.5),(120,120,130))
            for bside in (-1,1):
                box(0.6,5.6,0.15,(tx_+bside*1.7,ty,0.55),(70,120,200))
                for k in range(4):
                    if random.random()<0.12: continue
                    nm='c_%d_%d_%d_%d'%(side,ti,bside,k); before=set(bpy.data.objects)
                    p=person(nm,(0,0,0),skin=random.choice(SKINS),shirt=random.choice(cols),hair=random.choice(hairs),seated=True,bald=random.random()<0.08,nose=None)
                    p['arms']['L'].rotation_euler=(-1.2,0,0); p['arms']['R'].rotation_euler=(-1.2,0,0)
                    j=join_new(before,nm); j.location=(tx_+bside*1.7,ty-2.1+k*1.4,0.1); j.rotation_euler=(0,0,(math.pi/2 if bside<0 else -math.pi/2))
                    crowd.append(dict(o=j,base=tuple(j.location),rot=j.rotation_euler.z))
    # cool table at end
    box(5,2.2,0.15,(0,37,1.05),(255,230,120)); box(5,0.6,0.15,(0,38.6,0.55),(200,80,120))
    cool=[]
    for k,x in enumerate((-1.8,1.8)):
        before=set(bpy.data.objects); p=person('cool%d'%k,(0,0,0),skin=random.choice(SKINS),shirt=(30,30,40),hair=(20,18,20),seated=True,nose=None)
        j=join_new(before,'cool%d'%k); j.location=(x,38.8,0.1); j.rotation_euler=(0,0,0); cool.append(dict(o=j,base=tuple(j.location),rot=0))
    crush=person('crush',(0,38.8,0.1),skin=(222,170,128),shirt=(170,90,230),pants=(40,40,60),hair=(40,25,20),seated=True,ponytail=True,nose=None)
    # vice principal
    vp=person('vp',(1.6,24,0),skin=(176,120,84),shirt=(110,110,125),pants=(60,60,72),bald=True,glasses=(20,20,25),nose=(150,100,70),mustache=True,suit=True)
    # hero
    hero=person('hero',(0,-2,0),skin=(244,196,160),shirt=(250,210,40),pants=(50,90,200),hair=(70,45,30),cap=(220,50,60),nose=(240,150,140),big=1.12)
    # tray + food
    tray=box(0.9,0.6,0.05,(0,0,0),(170,175,185))
    before=set(bpy.data.objects)
    cyl(0.26,0.03,(0,0,0),(250,250,250))
    random.seed(11)
    for k in range(34):
        a=random.uniform(0,6.28); rr_=random.uniform(0,0.15); capsule(0.018,random.uniform(0.12,0.3),(rr_*math.cos(a),rr_*math.sin(a),0.03+random.uniform(0,0.08)),(250,215,120),rot=(random.uniform(1.2,1.9),0,random.uniform(0,6.28)))
    sph(0.1,(0,0,0.1),(200,40,30),scale=(1,1,0.45))
    for k in range(3): sph(0.045,(0.07*math.cos(k*2.1),0.07*math.sin(k*2.1),0.12),(110,60,40))
    spag=join_new(before,'spag')
    milk=rbox(0.16,0.16,0.26,(0,0,0),(250,250,250),bevel=0.02); box(0.165,0.165,0.08,(0,0,0.08),(140,80,40),milk)
    pud=cyl(0.1,0.14,(0,0,0),(120,70,40))
    # obstacles
    bp=rbox(0.55,0.35,0.6,(-0.2,6.5,0.3),(140,60,200),bevel=0.1)
    chair=rbox(0.6,0.6,0.08,(2.9,10.5,0.55),(230,90,40),bevel=0.03); box(0.6,0.06,0.6,(0,0.3,0.3),(230,90,40),chair)
    for dx in (-0.25,0.25):
        for dy in (-0.25,0.25): box(0.05,0.05,0.55,(dx,dy,-0.27),(60,60,60),chair)
    pushk=person('pushkid',(3.3,10.6,0.1),shirt=(60,200,120),hair=(230,190,90),seated=True,nose=None); pushk['root'].rotation_euler=(0,0,math.pi/2)
    sign=bpy.data.objects.new('signE',None); bpy.context.collection.objects.link(sign); sign.location=(0.6,17.2,0)
    for s in (-1,1): box(0.6,0.04,1.1,(0,s*0.2,0.5),(255,214,0),sign,rot=(s*0.35,0,0))
    puddle=sph(1.0,(0,17.6,0.01),(150,210,240),scale=(1.1,0.8,0.01))
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera=cam; cam.data.lens=24; cam.data.clip_start=0.05
    return dict(sc=sc,crowd=crowd,cool=cool,crush=crush,vp=vp,hero=hero,tray=tray,spag=spag,milk=milk,pud=pud,bp=bp,chair=chair,pushk=pushk,sign=sign,puddle=puddle,cam=cam)
def look(cam,loc,target,lens=24,roll=0):
    cam.location=Vector(loc); d=Vector(target)-Vector(loc); q=d.to_track_quat('-Z','Y'); cam.rotation_euler=q.to_euler()
    if roll: cam.rotation_euler.rotate_axis('Z',roll)
    cam.data.lens=lens
