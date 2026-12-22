import bpy, math, random
from mathutils import Vector
def mat(name,col):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.diffuse_color=(*col,1); return m
def srgb(c): return tuple((v/255)**2.2 for v in c)
def obj_finish(o,m,parent=None,smooth=True):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o
def sphere(name,r,loc,col,parent=None,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=40,ring_count=20); o=bpy.context.object; o.name=name; o.scale=scale
    return obj_finish(o,mat(name+'_m' if not isinstance(col,str) else col,col if not isinstance(col,str) else (1,1,1)) if not isinstance(col,str) else bpy.data.materials[col],parent)
def M(col): 
    key='c_%d_%d_%d'%col
    return bpy.data.materials.get(key) or mat(key,srgb(col))
def sph(r,loc,col,parent=None,scale=(1,1,1),seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=scale; return obj_finish(o,M(col),parent)
def cyl(r,depth,loc,col,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,location=loc,rotation=rot,vertices=32); o=bpy.context.object; return obj_finish(o,M(col),parent)
def capsule(r,length,loc,col,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(0,0,0),segments=32,ring_count=16); o=bpy.context.object
    for v in o.data.vertices:
        v.co.x*=r; v.co.y*=r; v.co.z=v.co.z*r+(length/2 if v.co.z>0 else -length/2)
    o.location=loc; o.rotation_euler=rot; return obj_finish(o,M(col),parent)
def torus(R,r,loc,col,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=40,minor_segments=12); o=bpy.context.object; return obj_finish(o,M(col),parent)
def empty(name,loc=(0,0,0),parent=None):
    bpy.ops.object.empty_add(location=loc); e=bpy.context.object; e.name=name
    if parent: e.parent=parent
    return e
SKINS=[(244,196,160),(222,170,128),(176,120,84),(120,80,58)]
def character(name,loc=(0,0,0),skin=(244,196,160),shirt=(255,120,30),pants=(40,170,200),hair=(110,70,40),glasses=None,nose=(255,80,110),big=1.0,hat=None,bald=False,shoes=(240,240,240)):
    """returns dict of controllable empties: root, hips, head, armL, armR, legL, legR"""
    root=empty(name,loc); hips=empty(name+'_hips',(0,0,0.9),root)
    body=capsule(0.42,0.45,(0,0,0.45),shirt,hips); body.scale=(1,0.85,1)
    head=empty(name+'_head',(0,0,1.15),hips)
    hd=sph(0.62*big,(0,0,0.55*big),skin,head)
    if not bald:
        hr=sph(0.64*big,(0,0.04,0.7*big),hair,head,scale=(1,1,0.78))
    else: sph(0.12,(0.18,-0.35,1.0),(255,255,255),head)
    # eyes
    for s in (-1,1):
        if glasses:
            torus(0.2*big,0.035,(s*0.24*big,-0.58*big,0.6*big),glasses,head,rot=(math.pi/2,0,0))
            sph(0.17*big,(s*0.24*big,-0.55*big,0.6*big),(255,255,255),head,scale=(1,0.4,1))
        else:
            sph(0.19*big,(s*0.23*big,-0.5*big,0.62*big),(255,255,255),head,scale=(1,0.45,1.2))
        sph(0.095*big,(s*0.23*big,-0.6*big,0.6*big),(25,22,30),head,scale=(1,0.5,1.05))
        sph(0.03*big,(s*0.23*big+0.035*big,-0.65*big,0.65*big),(255,255,255),head)
        sph(0.1*big,(s*0.38*big,-0.5*big,0.38*big),(255,140,160),head,scale=(1,0.3,0.7))
    if nose: sph(0.075*big,(0,-0.63*big,0.45*big),nose,head)
    mouth=sph(0.12*big,(0,-0.58*big,0.22*big),(90,20,35),head,scale=(1.2,0.3,0.45))
    if hat: cyl(0.5*big,0.25,(0,0,1.15*big),hat,head)
    arms={}
    for s,nm in ((-1,'L'),(1,'R')):
        sh=empty(name+'_arm'+nm,(s*0.46,0,0.8),hips)
        capsule(0.13,0.55,(0,0,-0.32),shirt,sh); sph(0.15,(0,0,-0.68),skin,sh)
        arms[nm]=sh
    legs={}
    for s,nm in ((-1,'L'),(1,'R')):
        lg=empty(name+'_leg'+nm,(s*0.2,0,0.0),hips)
        capsule(0.15,0.55,(0,0,-0.4),pants,lg); sph(0.17,(0,-0.08,-0.85),shoes,lg,scale=(1,1.5,0.7))
        legs[nm]=lg
    return dict(root=root,hips=hips,head=head,arms=arms,legs=legs,mouth=mouth)
def setup(scene_res=(1080,1920)):
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x,sc.render.resolution_y=scene_res
    sh=sc.display.shading; sh.light='STUDIO'; sh.studio_light='paint.sl' if False else sh.studio_light; sh.color_type='MATERIAL'; sh.show_object_outline=True; sh.object_outline_color=(0.02,0.02,0.03)
    sh.show_shadows=True; sh.shadow_intensity=0.35; sh.show_cavity=True; sh.cavity_type='WORLD'; sh.cavity_ridge_factor=0.6; sh.cavity_valley_factor=0.8; sh.show_specular_highlight=False
    sc.display.shadow_shift=0.1; sc.display.light_direction=(0.4,-0.6,0.7)
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=False
    sh.background_type='VIEWPORT' if hasattr(sh,'background_type') else None
    return sc
