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
def person(name,skin,shirt,pants,hair,shoe=(240,240,240),cap=None,hoodie=False,hairstyle='short'):
    R=empty(name,(0,0,0)); hips=empty(name+'_hips',(0,0,0.92),R)
    chest=empty(name+'_chest',(0,0,0),hips)
    sm_=bpy.data.materials.new(name+'_shirt'); sm_.diffuse_color=(*[(c/255)**2.2 for c in shirt],1); MATS[name+'_shirt']=sm_
    def S(o): o.data.materials.clear(); o.data.materials.append(sm_); return o
    S(cyl(0.155,0.5,(0,0,0.26),shirt,chest,v=8,r2=0.19))
    for s in (-1,1): S(ico(0.085,(s*0.18,0,0.46),shirt,chest,sub=1,scale=(1,0.9,0.8)))
    hood=S(ico(0.15,(0,0.11,0.5),shirt,chest,sub=1,scale=(1.1,0.7,0.55)))
    hood.hide_render=not hoodie
    strings=[box(0.012,0.012,0.16,(s*0.045,-0.165,0.38),(235,235,235),chest) for s in (-1,1)]
    for st in strings: st.hide_render=not hoodie
    head=empty(name+'_head',(0,0,0.6),chest)
    cyl(0.05,0.12,(0,0,0.0),skin,head,v=6)
    hs=empty(name+'_hs',(0,0,0.02),head); hs.scale=(1.2,1.2,1.2)
    ico(0.17,(0,0,0.15),skin,hs,sub=2,scale=(0.9,0.88,1.06))
    for s in (-1,1): ico(0.04,(s*0.15,0.0,0.14),skin,hs,sub=1,scale=(0.5,1,1))
    if hairstyle=='short':
        ico(0.178,(0,0.025,0.22),hair,hs,sub=1,scale=(0.97,0.96,0.7))
        if not cap: box(0.2,0.08,0.07,(0.03,-0.12,0.27),hair,hs,rot=(0.3,0,0.2)); box(0.12,0.07,0.06,(-0.07,-0.125,0.27),hair,hs,rot=(0.35,0,-0.3))
    if cap:
        ico(0.183,(0,0.01,0.31),cap,hs,sub=1,scale=(1,1,0.5)); box(0.2,0.14,0.025,(0,0.17,0.27),cap,hs,rot=(-0.15,0,0))
    eyes=[ico(0.024,(s*0.06,-0.143,0.17),(25,20,20),hs,sub=2,scale=(0.75,0.35,1.15)) for s in (-1,1)]
    for s in (-1,1): ico(0.007,(s*0.06+0.006,-0.152,0.182),(255,255,255),hs,sub=1)
    brows=[box(0.06,0.02,0.016,(s*0.06,-0.148,0.225),(20,15,15),hs) for s in (-1,1)]
    cone(0.024,0.045,(0,-0.158,0.12),tuple(int(c*0.92) for c in skin),hs,v=4,rot=(math.pi/2,0,0))
    mouth=box(0.055,0.015,0.012,(0,-0.15,0.06),(90,40,40),hs)
    arms={}
    for s,nm in ((-1,'L'),(1,'R')):
        sh=empty(name+'_sh'+nm,(s*0.2,0,0.45),chest)
        S(cyl(0.058,0.2,(0,0,-0.08),shirt,sh,v=6))
        lo=cyl(0.042,0.12,(0,0,-0.23),skin,sh,v=6)
        if hoodie: S(lo)
        el=empty(name+'_el'+nm,(0,0,-0.28),sh)
        lo2=cyl(0.038,0.25,(0,0,-0.125),skin,el,v=6)
        if hoodie: S(lo2)
        hand=empty(name+'_hand'+nm,(0,0,-0.27),el); ico(0.052,(0,0,-0.01),skin,hand,sub=1,scale=(0.75,1,1.15)); ico(0.022,(0,-0.04,0.0),skin,hand,sub=1)
        arms[nm]=dict(sh=sh,el=el,hand=hand)
    legs={}
    for s,nm in ((-1,'L'),(1,'R')):
        th=empty(name+'_th'+nm,(s*0.085,0,0),hips)
        cyl(0.075,0.46,(0,0,-0.23),pants,th,v=6)
        kn=empty(name+'_kn'+nm,(0,0,-0.46),th)
        cyl(0.062,0.42,(0,0,-0.21),pants,kn,v=6)
        box(0.1,0.21,0.08,(0,-0.045,-0.44),shoe,kn)
        legs[nm]=dict(th=th,kn=kn)
    return dict(root=R,hips=hips,chest=chest,head=head,eyes=eyes,brows=brows,mouth=mouth,arms=arms,legs=legs,shirt=sm_,hood=[hood]+strings)
def set_shirt(p,col,hood=False):
    p['shirt'].diffuse_color=(*[(c/255)**2.2 for c in col],1)
    for h in p['hood']: h.hide_render=not hood
def walk(p,t,speed=1.0):
    ph=t*6.0*speed
    for nm,s in (('L',1),('R',-1)):
        p['legs'][nm]['th'].rotation_euler=(s*0.45*math.sin(ph),0,0); p['legs'][nm]['kn'].rotation_euler=(max(0,s*0.7*math.sin(ph+1.2)) ,0,0)
        p['arms'][nm]['sh'].rotation_euler=(-s*0.4*math.sin(ph),0,0.05*s); p['arms'][nm]['el'].rotation_euler=(-0.35,0,0)
    p['hips'].location.z=0.92+0.025*abs(math.cos(ph))
    p['chest'].rotation_euler=(0,0,0.06*math.sin(ph))
def breathe(p,t,k=0):
    p['chest'].scale=(1,1,1+0.012*math.sin(t*2.2+k))
def gesture(p,t,amt,side='R',k=0):
    a=p['arms'][side]; base_sh=a['sh'].rotation_euler.copy(); base_el=a['el'].rotation_euler.copy()
    g=amt*(0.6+0.4*math.sin(t*5+k))
    a['sh'].rotation_euler=(base_sh.x-0.6*g,base_sh.y,base_sh.z+(0.25 if side=='R' else -0.25)*g)
    a['el'].rotation_euler=(base_el.x-0.9*g,0,0)
def reset(p):
    p['hips'].location=(0,0,0.92); p['hips'].rotation_euler=(0,0,0); p['chest'].rotation_euler=(0,0,0); p['head'].rotation_euler=(0,0,0)
    for a in p['arms'].values(): a['sh'].rotation_euler=(0,0,0); a['el'].rotation_euler=(0,0,0)
    for l in p['legs'].values(): l['th'].rotation_euler=(0,0,0); l['kn'].rotation_euler=(0,0,0)
    p['mouth'].scale=(0.055,0.015,0.012)
    for e in p['eyes']: e.scale=(0.75,0.35,1.15)
    for b,s in zip(p['brows'],(-1,1)): b.rotation_euler=(0,0,0); b.location.z=0.225
    p['chest'].scale=(1,1,1); p['root'].rotation_euler=(0,0,0)
def sit(p,seat_h=0.48):
    p['hips'].location=(0,0,seat_h)
    for l in p['legs'].values(): l['th'].rotation_euler=(math.radians(-90),0,0); l['kn'].rotation_euler=(math.radians(90),0,0)
def face(p,mouth=0.0,brow=0.0,squint=0.0,look=0.0):
    p['mouth'].scale=(0.055+0.012*mouth,0.015,0.012*(1+mouth*4.5))
    for e in p['eyes']: e.scale=(0.75,0.35,1.15*(1-0.75*squint)); e.location.x=math.copysign(0.06,e.location.x)+look*0.012
    for b,s in zip(p['brows'],(-1,1)): b.rotation_euler=(0,-s*0.35*brow,0); b.location.z=0.225+0.012*abs(brow)*(1 if brow<0 else 0)
def setup():
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.fps=30
    sh=sc.display.shading; sh.light='STUDIO'; sh.studio_light='paint.sl'; sh.use_world_space_lighting=True; sh.studiolight_rotate_z=0.8; sh.color_type='MATERIAL'; sh.show_shadows=True; sh.shadow_intensity=0.55; sh.show_cavity=True; sh.cavity_type='WORLD'; sh.cavity_ridge_factor=0.5; sh.cavity_valley_factor=1.0; sh.use_dof=True; sh.show_specular_highlight=False
    sc.display.shadow_focus=0.3; sc.display.light_direction=(0.45,-0.3,0.85)
    sc.display.render_aa='FXAA'; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=1.0
    sc.render.image_settings.file_format='PNG'
    return sc
