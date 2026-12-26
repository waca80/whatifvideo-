import bpy, math, random
from mathutils import Vector
MATS={}
def M(col):
    k='m_%d_%d_%d'%col
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(k); m.diffuse_color=(*[(c/255)**2.2 for c in col],1); MATS[k]=m; return m
def fin(o,col,parent=None):
    o.data.materials.append(M(col))
    if parent: o.parent=parent
    return o
def box(sx,sy,sz,loc,col,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=(sx,sy,sz); return fin(o,col,parent)
def ico(r,loc,col,parent=None,sub=2,scale=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=loc,rotation=rot); o=bpy.context.object; o.scale=scale; return fin(o,col,parent)
def cyl(r,d,loc,col,parent=None,v=8,rot=(0,0,0),r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc,rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r2,depth=d,location=loc,rotation=rot)
    return fin(bpy.context.object,col,parent)
def cone(r,d,loc,col,parent=None,v=4,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=0,depth=d,location=loc,rotation=rot); return fin(bpy.context.object,col,parent)
def empty(name,loc,parent=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=loc
    if parent: e.parent=parent
    return e
SKIN_A=(222,168,120); SKIN_B=(140,92,62)
def person(name,skin,shirt,pants,hair,shoe=(240,240,240),cap=None,hoodie=False):
    R=empty(name,(0,0,0)); hips=empty(name+'_hips',(0,0,0.92),R)
    chest=empty(name+'_chest',(0,0,0),hips)
    cyl(0.17,0.52,(0,0,0.27),shirt,chest,v=8,r2=0.2)  # torso
    box(0.36,0.2,0.08,(0,0,0.52),shirt,chest)
    head=empty(name+'_head',(0,0,0.62),chest)
    cyl(0.055,0.12,(0,0,0.0),skin,head,v=6)
    hd=ico(0.17,(0,0,0.17),skin,head,sub=2,scale=(0.92,0.88,1.08))
    for s in (-1,1): ico(0.045,(s*0.155,0.0,0.16),skin,head,sub=1,scale=(0.5,1,1))
    hair_o=ico(0.18,(0,0.03,0.24),hair,head,sub=1,scale=(0.96,0.95,0.72))
    if not cap: box(0.2,0.08,0.07,(0.03,-0.13,0.29),hair,head,rot=(0.3,0,0.2))
    if cap:
        ico(0.185,(0,0.01,0.33),cap,head,sub=1,scale=(1,1,0.5)); box(0.2,0.14,0.025,(0,0.17,0.29),cap,head,rot=(-0.15,0,0))
    eyes=[ico(0.024,(s*0.062,-0.145,0.19),(25,20,20),head,sub=2,scale=(0.75,0.35,1.15)) for s in (-1,1)]
    brows=[box(0.065,0.02,0.018,(s*0.062,-0.15,0.245),(20,15,15),head) for s in (-1,1)]
    cone(0.026,0.05,(0,-0.16,0.14),tuple(int(c*0.92) for c in skin),head,v=4,rot=(math.pi/2,0,0))
    mouth=box(0.06,0.015,0.012,(0,-0.152,0.075),(90,40,40),head)
    arms={}
    for s,nm in ((-1,'L'),(1,'R')):
        sh=empty(name+'_sh'+nm,(s*0.22,0,0.46),chest)
        cyl(0.065,0.14,(0,0,-0.05),shirt,sh,v=6)
        cyl(0.045,0.28,(0,0,-0.15),skin if not hoodie else shirt,sh,v=6)
        el=empty(name+'_el'+nm,(0,0,-0.29),sh)
        cyl(0.04,0.26,(0,0,-0.13),skin if not hoodie else shirt,el,v=6)
        hand=empty(name+'_hand'+nm,(0,0,-0.28),el); ico(0.05,(0,0,0),skin,hand,sub=1,scale=(0.8,1,1.1))
        arms[nm]=dict(sh=sh,el=el,hand=hand)
    legs={}
    for s,nm in ((-1,'L'),(1,'R')):
        th=empty(name+'_th'+nm,(s*0.09,0,0),hips)
        cyl(0.075,0.46,(0,0,-0.23),pants,th,v=6)
        kn=empty(name+'_kn'+nm,(0,0,-0.46),th)
        cyl(0.065,0.42,(0,0,-0.21),pants,kn,v=6)
        box(0.1,0.2,0.08,(0,-0.04,-0.44),shoe,kn)
        legs[nm]=dict(th=th,kn=kn)
    return dict(root=R,hips=hips,chest=chest,head=head,eyes=eyes,brows=brows,mouth=mouth,arms=arms,legs=legs)
def reset(p):
    p['hips'].location=(0,0,0.92); p['hips'].rotation_euler=(0,0,0); p['chest'].rotation_euler=(0,0,0); p['head'].rotation_euler=(0,0,0)
    for a in p['arms'].values(): a['sh'].rotation_euler=(0,0,0); a['el'].rotation_euler=(0,0,0)
    for l in p['legs'].values(): l['th'].rotation_euler=(0,0,0); l['kn'].rotation_euler=(0,0,0)
    p['mouth'].scale=(0.06,0.015,0.012)
    for e in p['eyes']: e.scale=(0.75,0.35,1.15)
    for b,s in zip(p['brows'],(-1,1)): b.rotation_euler=(0,0,0); b.location.z=0.245
def sit(p,seat_h=0.48):
    p['hips'].location=(0,0,seat_h)
    for l in p['legs'].values(): l['th'].rotation_euler=(math.radians(-90),0,0); l['kn'].rotation_euler=(math.radians(90),0,0)
def face(p,mouth=0.0,brow=0.0,squint=0.0,look=0.0):
    p['mouth'].scale=(0.06+0.01*mouth,0.015,0.012*(1+mouth*4))
    for e in p['eyes']: e.scale=(0.75,0.35,1.15*(1-0.75*squint)); e.location.x=math.copysign(0.06,e.location.x)+look*0.012
    for b,s in zip(p['brows'],(-1,1)): b.rotation_euler=(0,-s*0.35*brow,0); b.location.z=0.245+0.012*abs(brow)*(1 if brow<0 else 0)
def setup():
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.fps=30
    sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_shadows=True; sh.shadow_intensity=0.45; sh.show_cavity=False; sh.use_dof=True; sh.show_specular_highlight=False
    sc.display.shadow_focus=0.3; sc.display.light_direction=(0.45,-0.3,0.85)
    sc.display.render_aa='FXAA'; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0.75
    sc.render.image_settings.file_format='PNG'
    return sc
