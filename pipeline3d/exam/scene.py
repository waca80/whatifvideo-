import bpy, math, random, sys, bmesh
from mathutils import Vector
sys.path.insert(0,'/home/claude/exam'); import rig
from rig import *
TEACH_SKIN=(238,190,158)
def join_new(before,name):
    meshes=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
    bpy.context.view_layer.update()
    for o in meshes: mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]; bpy.ops.object.join(); j=bpy.context.object; j.name=name
    for o in [o for o in bpy.data.objects if o not in before and o.type=='EMPTY']: bpy.data.objects.remove(o)
    return j
def box(sx,sy,sz,loc,col,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=(sx,sy,sz); return obj_finish(o,M(col),parent,smooth=False)
def rbox(sx,sy,sz,loc,col,parent=None,bevel=0.08,rot=(0,0,0)):
    o=box(sx,sy,sz,loc,col,parent,rot); md=o.modifiers.new('b','BEVEL'); md.width=bevel; md.segments=3; return o
def person(name,loc,skin=(244,196,160),shirt=(255,120,30),pants=(40,170,200),hair=(110,70,40),seated=False,big=1.0,bald=False,glasses=None,nose=(230,150,130),cap=None,ponytail=False,bun=False,shoes=(240,240,240)):
    c=character(name,loc,skin=skin,shirt=shirt,pants=pants,hair=hair,glasses=glasses,nose=nose,big=big,bald=bald,shoes=shoes)
    h=c['head']; c['brows']=[]
    for s in (-1,1):
        b=capsule(0.03,0.16*big,(s*0.23*big,-0.55*big,0.92*big),(40,30,30),h,rot=(0,math.pi/2,0)); c['brows'].append(b)
    if cap:
        sph(0.66*big,(0,0.06,0.92*big),cap,h,scale=(1,1,0.55)); sph(0.36*big,(0,0.55*big,0.8*big),cap,h,scale=(1.2,1,0.18))
    if ponytail: sph(0.3*big,(0,0.62*big,0.75*big),hair,h,scale=(0.8,1,1.3))
    if bun: sph(0.3*big,(0,0.35*big,1.3*big),hair,h)
    if seated:
        for nm in ('L','R'): c['legs'][nm].rotation_euler=(-1.45,0,0)
        c['hips'].location.z=0.62
        c['arms']['L'].rotation_euler=(-1.1,0,0.25); c['arms']['R'].rotation_euler=(-1.1,0,-0.25)
    return c
def desk(x,y):
    rbox(1.3,0.85,0.08,(x,y-0.75,1.05),(225,170,110),bevel=0.02)
    for dx in (-0.55,0.55): box(0.07,0.07,1.0,(x+dx,y-0.75,0.52),(90,90,100))
    box(1.2,0.75,0.02,(x,y-0.78,1.1),(250,250,250))  # exam paper
    rbox(0.6,0.55,0.07,(x,y+0.05,0.52),(60,90,200),bevel=0.02); box(0.6,0.06,0.6,(x,y+0.33,0.85),(60,90,200))
    for dx in (-0.25,0.25):
        for dy in (-0.22,0.22): box(0.05,0.05,0.5,(x+dx,y+0.05+dy,0.25),(90,90,100))
COLS=[-4.6,-1.6,1.6,4.6]; ROWS=[2.6,5.0,7.4,9.8,12.2]
HERO_SEAT=(-1.6,7.4)
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=setup(); sc.display.render_aa='FXAA'; sc.view_settings.exposure=0.9
    sh=sc.display.shading; sh.light='STUDIO'; sh.show_cavity=True; sh.cavity_type='WORLD'; sh.cavity_ridge_factor=0.6; sh.cavity_valley_factor=0.8
    w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.55,0.75,0.95)
    # floor: wood planks
    for parity,col in ((0,(214,160,105)),(1,(196,142,92))):
        me=bpy.data.meshes.new('fl%d'%parity); bm=bmesh.new()
        for i in range(-12,12):
            if i%2!=parity: continue
            x0=i*0.5; vs=[bm.verts.new((x0,-2,0)),bm.verts.new((x0+0.5,-2,0)),bm.verts.new((x0+0.5,16,0)),bm.verts.new((x0,16,0))]; bm.faces.new(vs)
        bm.to_mesh(me); ob=bpy.data.objects.new('fl%d'%parity,me); bpy.context.collection.objects.link(ob); ob.data.materials.append(M(col))
    WALL=(120,190,215); TRIM=(60,110,150)
    box(14,0.3,6,(0,-1.4,3),WALL); box(14,0.3,6,(0,15.5,3),WALL); box(0.3,18,6,(-6.9,7,3),WALL); box(0.3,18,6,(6.9,7,3),(110,180,205))
    box(14,18,0.2,(0,7,6),(245,245,235))
    for X in (-6.75,6.75): box(0.1,18,0.9,(X,7,0.45),TRIM)
    box(14,0.1,0.9,(0,-1.25,0.45),TRIM)
    # lights
    for y in (2,7,12):
        for x in (-3,3): box(2.2,0.6,0.05,(x,y,5.88),(255,255,240))
    # chalkboard
    box(7,0.08,2.4,(0,-1.22,2.9),(40,85,60)); box(7.3,0.1,0.15,(0,-1.18,1.65),(160,110,70))
    # clock
    cyl(0.4,0.05,(4.8,-1.22,4.4),(250,250,250),rot=(math.pi/2,0,0)); box(0.04,0.02,0.3,(4.8,-1.27,4.5),(20,20,20)); box(0.22,0.02,0.04,(4.9,-1.27,4.4),(20,20,20))
    # windows on left wall
    for y in (2,6.5,11):
        box(0.08,3,2.6,(-6.72,y,3.3),(190,230,255)); box(0.1,0.12,2.6,(-6.7,y,3.3),(250,250,250)); box(0.1,3,0.12,(-6.7,y,3.3),(250,250,250))
    # posters on right wall
    for y,c in ((4,(255,120,90)),(9,(255,210,80)),(13,(130,200,120))): box(0.05,1.4,1.8,(6.72,y,3.4),c)
    # teacher desk
    rbox(2.6,1.1,0.1,(-3.2,0.6,1.1),(160,100,60),bevel=0.02); box(2.5,1.0,1.0,(-3.2,0.6,0.55),(140,85,50))
    sph(0.18,(-2.4,0.5,1.3),(220,40,40)); capsule(0.03,0.12,(-2.4,0.5,1.5),(90,60,30))  # apple
    # fish tank on cabinet (right front)
    box(1.0,2.2,1.1,(6.1,1.4,0.55),(150,95,60))
    tank=box(0.9,2.0,1.1,(6.1,1.4,1.68),(90,200,235));
    box(0.95,2.05,0.08,(6.1,1.4,2.25),(40,40,50)); box(0.95,2.05,0.08,(6.1,1.4,1.12),(40,40,50))
    for k in range(4): capsule(0.03,0.35,(5.64,0.7+k*0.45,1.3),(60,170,80),rot=(0,0,0))
    fish=[]
    for k in range(3):
        before=set(bpy.data.objects)
        sph(0.13,(0,0,0),(255,140,30),scale=(0.6,1.3,0.9)); sph(0.09,(0,0.2,0),(255,110,20),scale=(0.3,1,1.4))
        sph(0.035,(-0.07,-0.1,0.05),(255,255,255)); sph(0.02,(-0.09,-0.11,0.05),(10,10,10))
        f=join_new(before,'fish%d'%k); f.location=(5.62,0.9+k*0.5,1.5+0.15*k); fish.append(f)
    # crowd
    random.seed(7)
    cols=[(60,130,230),(230,80,80),(255,200,60),(120,200,90),(200,90,200),(250,140,60),(80,200,210),(240,240,240),(90,90,110),(255,150,190)]
    hairs=[(60,40,30),(20,18,20),(230,190,90),(150,70,30),(90,60,40),(30,25,25)]
    crowd=[]
    for y in ROWS:
        for x in COLS:
            desk(x,y)
            if (x,y)==HERO_SEAT or (x,y)==(-1.6,5.0): continue
            nm='s_%d_%d'%(x*10,y*10); before=set(bpy.data.objects)
            p=person(nm,(0,0,0),skin=random.choice(SKINS),shirt=random.choice(cols),hair=random.choice(hairs),seated=True,nose=None,ponytail=random.random()<0.3)
            j=join_new(before,nm); j.location=(x,y,0); crowd.append(dict(o=j,base=(x,y,0)))
    desk(-1.6,5.0)
    # hero
    hero=person('hero',(HERO_SEAT[0],HERO_SEAT[1],0),skin=(244,196,160),shirt=(232,182,40),pants=(50,90,200),hair=(90,55,30),cap=(220,50,60),nose=(240,150,140),big=1.12,seated=True)
    hero['shoeR']=[c for c in hero['legs']['R'].children if c.type=='MESH'][-1]
    # teacher
    teach=person('teach',(0,13.5,0),skin=TEACH_SKIN,shirt=(140,70,170),pants=(50,40,70),hair=(170,170,175),glasses=(20,20,25),nose=(225,150,130),bun=True,shoes=(40,30,30))
    teach['root'].scale=(1.15,1.15,1.25)
    ruler=box(0.06,0.04,1.1,(0,0,-0.95),(220,180,90),teach['arms']['R'])
    tskin=bpy.data.materials['c_%d_%d_%d'%TEACH_SKIN]
    # props
    phone=box(0.24,0.05,0.44,(0,0,0),(20,20,25)); scr=box(0.2,0.01,0.38,(0,-0.03,0),(120,230,255),phone); scr.scale=(0.2/0.24,0.01/0.05,0.38/0.44); scr.location=(0,-0.6,0)
    shoe=sph(0.17,(0,0,0),(240,240,240),scale=(1,1.5,0.7)); sole=sph(0.17,(0,0,-0.05),(200,60,60),shoe,scale=(1.05,1.05,0.35))
    tphone=box(0.24,0.05,0.44,(0,0,0),(20,20,25)); ts_=box(0.2,0.01,0.38,(0,0,0),(255,240,120),tphone); ts_.scale=(0.2/0.24,0.01/0.05,0.38/0.44); ts_.location=(0,-0.6,0)
    drops=[sph(0.07,(0,0,-50),(120,210,245)) for k in range(14)]
    notes=[]
    for k in range(6):
        n=sph(0.1,(0,0,0),(255,255,255),scale=(1.2,0.5,0.9)); st=box(0.025,0.04,0.38,(0.09,0,0.19),(255,255,255),n); st.scale=(0.025/1.2,0.04/0.5,0.38/0.9)
        n.location=(0,0,-50); notes.append(n)
    papers=[box(0.5,0.02,0.65,(0,0,-50),(250,250,250)) for k in range(10)]
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera=cam; cam.data.lens=24; cam.data.clip_start=0.05
    return dict(sc=sc,crowd=crowd,hero=hero,teach=teach,ruler=ruler,tskin=tskin,phone=phone,shoe=shoe,tphone=tphone,drops=drops,notes=notes,papers=papers,fish=fish,cam=cam)
def look(cam,loc,target,lens=24,roll=0):
    cam.location=Vector(loc); d=Vector(target)-Vector(loc); q=d.to_track_quat('-Z','Y'); cam.rotation_euler=q.to_euler()
    if roll: cam.rotation_euler.rotate_axis('Z',roll)
    cam.data.lens=lens
