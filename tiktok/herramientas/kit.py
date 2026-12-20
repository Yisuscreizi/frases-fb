import bpy, math, time, sys, os
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
SHOT=args[0]; OUT=args[1]; FR=[int(x) for x in args[2].split(',')] if len(args)>2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=6
sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.volume_bounces=0
sc.render.resolution_x=540; sc.render.resolution_y=960
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92
NF=24; sc.frame_start=1; sc.frame_end=NF; sc.render.fps=15
def mat(name,col,rough=0.4,metal=0.0,emit=None,es=0,alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if emit: p.inputs['Emission Color'].default_value=(*emit,1); p.inputs['Emission Strength'].default_value=es
    if alpha<1: p.inputs['Alpha'].default_value=alpha
    return m
def link(o,m): o.data.materials.append(m); return o
def smooth(o):
    for pg in o.data.polygons: pg.use_smooth=True
    return o
MS=mat('casco',(0.025,0.027,0.03),0.38,0.55)
_n=MS.node_tree; _b=_n.nodes.new('ShaderNodeBump'); _t=_n.nodes.new('ShaderNodeTexBrick'); _t.inputs['Scale'].default_value=0.35
_b.inputs['Strength'].default_value=0.15; _n.links.new(_t.outputs['Fac'],_b.inputs['Height']); _n.links.new(_b.outputs[0],_n.nodes['Principled BSDF'].inputs['Normal'])
def submarine(cut=False):
    objs=[]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1)
    h=bpy.context.object; h.scale=(60,4.6,4.6); smooth(h); link(h,MS); objs.append(h)
    # tail taper
    for v in h.data.vertices:
        if v.co.x< -0.2: f=1-0.55*((-v.co.x-0.2)/0.8)**1.5; v.co.y*=f; v.co.z*=f
    bpy.ops.mesh.primitive_cube_add(location=(16,0,6.0)); s=bpy.context.object; s.scale=(6,1.2,3.6)
    bpy.ops.object.transform_apply(scale=True)
    for v in s.data.vertices:
        if v.co.x>0: v.co.x-=0.0
        if v.co.z>0 and v.co.x<0: v.co.x+=1.5
    bv=s.modifiers.new('b','BEVEL'); bv.width=0.9; bv.segments=6; link(s,MS); objs.append(s)
    bpy.ops.mesh.primitive_cube_add(location=(18,0,7.6)); p=bpy.context.object; p.scale=(1.6,5.5,0.18); link(p,MS); objs.append(p)
    for z,sy in ((0,1),):
        bpy.ops.mesh.primitive_cube_add(location=(-54,0,0)); f=bpy.context.object; f.scale=(3.5,0.25,7.5); link(f,MS); objs.append(f)
        bpy.ops.mesh.primitive_cube_add(location=(-54,0,0)); f=bpy.context.object; f.scale=(3.5,7.5,0.25); link(f,MS); objs.append(f)
    # propeller
    bpy.ops.object.empty_add(location=(-61,0,0)); prop=bpy.context.object
    MP=mat('bronce',(0.5,0.3,0.12),0.3,1.0)
    for k in range(7):
        bpy.ops.mesh.primitive_cube_add(location=(-61,0,0)); b=bpy.context.object; b.scale=(0.3,0.9,3.2)
        b.data.transform(__import__('mathutils').Matrix.Translation((0,0,1.0)))
        b.rotation_euler=(math.radians(360/7*k),math.radians(25),0); link(b,MP); b.parent=prop
    objs.append(prop)
    bpy.ops.object.empty_add(); root=bpy.context.object
    for o in objs: o.parent=root
    return root,prop,h
def world_under(col=(0.0,0.05,0.09),dens=0.012,strength=0.6):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
    nt.nodes['Background'].inputs[0].default_value=(*col,1); nt.nodes['Background'].inputs[1].default_value=strength
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-40)); b=bpy.context.object; b.scale=(700,700,240)
    m=bpy.data.materials.new('vol'); m.use_nodes=True; n=m.node_tree
    n.nodes.remove(n.nodes['Principled BSDF'])
    v=n.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(0.1,0.5,0.75,1); v.inputs['Anisotropy'].default_value=0.6; v.inputs['Density'].default_value=dens
    v.inputs['Absorption Color'].default_value=(0.05,0.35,0.45,1)
    n.links.new(v.outputs[0],n.nodes['Material Output'].inputs['Volume'])
    b.data.materials.append(m)
def sun(rot=(30,0,20),e=4,c=(0.8,0.95,1)):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o)
    o.rotation_euler=[math.radians(a) for a in rot]; return o
def cam(loc,lens=35,target=None):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object; sc.camera=c; c.data.lens=lens; c.data.clip_end=20000
    if target is not None:
        t=c.constraints.new('TRACK_TO'); t.target=target
    return c
def key(o,attr,frame,val):
    setattr(o,attr,val); o.keyframe_insert(attr,frame=frame)
def target_at(loc):
    bpy.ops.object.empty_add(location=loc); return bpy.context.object
def spin(prop,turns=3):
    key(prop,'rotation_euler',1,(0,0,0)); key(prop,'rotation_euler',NF,(math.radians(360*turns),0,0))
    for fc in prop.animation_data.action.fcurves if hasattr(prop.animation_data.action,'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def linear_all():
    for a in bpy.data.actions:
        try:
            for fc in a.fcurves:
                for kp in fc.keyframe_points: kp.interpolation='LINEAR'
        except Exception:
            for l in a.layers:
                for st in l.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def seabed(z=-60):
    bpy.ops.mesh.primitive_plane_add(size=1200,location=(0,0,z)); g=bpy.context.object
    d=g.modifiers.new('s','SUBSURF'); d.levels=0
    link(g,mat('arena',(0.25,0.22,0.17),0.9))


if os.environ.get('QUICK'):
    sc.render.resolution_x=135; sc.render.resolution_y=240; sc.cycles.samples=2
import random
random.seed(SHOT)
def sky(elev=4,rot=200,stren=0.6):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
    sk=nt.nodes.new('ShaderNodeTexSky')
    try: sk.sky_type='NISHITA'
    except: pass
    try: sk.sun_elevation=math.radians(elev); sk.sun_rotation=math.radians(rot)
    except: pass
    nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=stren
def black(c=(0,0,0)):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*c,1)
def point(loc,e,col):
    l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=col; o=bpy.data.objects.new('p',l); sc.collection.objects.link(o); o.location=loc; return o
def ground(z=0,col=(0.25,0.24,0.22),size=3000):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); g=bpy.context.object; link(g,mat('suelo',col,0.85)); return g
MW=mat('blanco',(0.75,0.75,0.74),0.35,0.1); MB=mat('negro',(0.02,0.02,0.02),0.4,0.2); MN=mat('tobera',(0.15,0.13,0.12),0.3,1.0)
def fire_mat():
    m=bpy.data.materials.new('fuego'); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    v=nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value=0.0
    v.inputs['Emission Color'].default_value=(1,0.35,0.06,1)
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0])
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=4; nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
    pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.5; nt.links.new(sp.outputs['Z'],pw.inputs[0])
    m1=nt.nodes.new('ShaderNodeMath'); m1.operation='MULTIPLY'; nt.links.new(pw.outputs[0],m1.inputs[0]); nt.links.new(nz.outputs[0],m1.inputs[1])
    m2=nt.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=6; nt.links.new(m1.outputs[0],m2.inputs[0])
    nt.links.new(m2.outputs[0],v.inputs['Emission Strength'])
    nt.links.new(v.outputs[0],nt.nodes['Material Output'].inputs['Volume']); return m
MF=fire_mat()
def rocket(flame=0, legs=False, short=False):
    objs=[]; Hh=30 if short else 50
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.8,depth=Hh,location=(0,0,Hh/2)); b=bpy.context.object; smooth(b); link(b,MW); objs.append(b)
    for z in ((Hh*0.62,),(Hh*0.95,)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.83,depth=1.2,location=(0,0,z[0])); link(bpy.context.object,MB); objs.append(bpy.context.object)
    if not short:
        bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=1.8,radius2=0.1,depth=6,location=(0,0,Hh+3)); n=bpy.context.object; smooth(n); link(n,MW); objs.append(n)
    for k in range(9):
        a=k/8*2*math.pi; r=0 if k==8 else 1.1
        bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=0.55,radius2=0.25,depth=1.6,location=(r*math.cos(a),r*math.sin(a),-0.8)); link(bpy.context.object,MN); objs.append(bpy.context.object)
    if legs:
        for k in range(4):
            a=k/4*2*math.pi+0.78
            bpy.ops.mesh.primitive_cube_add(location=(3.2*math.cos(a),3.2*math.sin(a),1.5)); l=bpy.context.object; l.scale=(0.2,0.2,4)
            l.rotation_euler=(math.radians(-30)*math.sin(a),math.radians(30)*math.cos(a),0); link(l,MB); objs.append(l)
    fl=None
    if flame:
        bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=1.4,radius2=1.0,depth=flame,location=(0,0,-1.6-flame/2)); fl=bpy.context.object; smooth(fl); link(fl,MF); objs.append(fl)
        point((0,0,-6),200000,(1,0.55,0.2))
    bpy.ops.object.empty_add(); root=bpy.context.object
    for o in objs:
        if o.parent is None: o.parent=root
    return root,fl
def smoke(n=60,spread=30,z=0,grow=True,col=(0.55,0.53,0.5)):
    M=mat('humo',col,1.0)
    for k in range(n):
        x=random.uniform(-spread,spread); y=random.uniform(-spread,spread)*0.6; r=random.uniform(2,6)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(x,y,z+r*0.5)); o=bpy.context.object; smooth(o); link(o,M)
        if grow:
            s0=random.uniform(0.2,0.6); key(o,'scale',1,(s0,s0,s0)); key(o,'scale',NF,(1.3,1.3,1.3))
def tower():
    for x,y in ((6,-1),(6,1),(8,-1),(8,1)):
        bpy.ops.mesh.primitive_cube_add(location=(x,y,32)); t=bpy.context.object; t.scale=(0.25,0.25,32); link(t,mat('torre',(0.5,0.12,0.08),0.6,0.4))
    for z in range(4,64,4):
        bpy.ops.mesh.primitive_cube_add(location=(7,0,z)); t=bpy.context.object; t.scale=(1.2,1.2,0.12); link(t,mat('torre',(0.5,0.12,0.08),0.6,0.4))
def earth(R=600,c=(0,0,-640)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=R,location=c); e=bpy.context.object; smooth(e)
    m=bpy.data.materials.new('tierra'); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3; nz.inputs['Detail'].default_value=12
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=0.48; cr.color_ramp.elements[0].color=(0.01,0.06,0.25,1)
    cr.color_ramp.elements[1].position=0.62; cr.color_ramp.elements[1].color=(0.9,0.92,0.95,1)
    nt.links.new(nz.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=0.95
    e.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=R*1.02,location=c); a=bpy.context.object; smooth(a)
    ma=bpy.data.materials.new('atm'); ma.use_nodes=True; nt=ma.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(0.2,0.5,1,1); em.inputs[1].default_value=3
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=0.12
    mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2])
    nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0]); a.data.materials.append(ma)
    return e
# ---- elevador ----
def building(h=400,x=0,y=0,w=30):
    bpy.ops.mesh.primitive_cube_add(location=(x,y,h/2)); b=bpy.context.object; b.scale=(w/2,w/2,h/2)
    m=bpy.data.materials.new('edif'); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']
    br=nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=0.35; br.inputs['Mortar Size'].default_value=0.04
    br.inputs['Color1'].default_value=(1,0.75,0.4,1); br.inputs['Color2'].default_value=(0.05,0.07,0.1,1); br.inputs['Mortar'].default_value=(0.02,0.02,0.03,1)
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(w/2,w/2,h/2)
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs[0],br.inputs['Vector'])
    nt.links.new(br.outputs['Color'],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.5
    p.inputs['Base Color'].default_value=(0.03,0.04,0.06,1); p.inputs['Metallic'].default_value=0.8; p.inputs['Roughness'].default_value=0.15
    b.data.materials.append(m); return b
MC=mat('cabina',(0.7,0.7,0.72),0.25,1.0); MR=mat('riel',(0.3,0.3,0.32),0.4,1.0); MK=mat('cable',(0.5,0.5,0.52),0.35,1.0); MCW=mat('contrapeso',(0.12,0.1,0.08),0.6,0.6)
def car(z):
    bpy.ops.mesh.primitive_cube_add(location=(0,0,z)); c=bpy.context.object; c.scale=(2.2,2,1.6); link(c,MC)
    bpy.ops.mesh.primitive_cube_add(location=(0,-2.01,z)); g=bpy.context.object; g.scale=(1.6,0.02,1.3); g.parent=c; g.location=(0,-1.005,0); g.scale=(0.72,0.01,0.8)
    link(g,mat('luzcab',(1,0.9,0.7),0.3,0,(1,0.85,0.6),6))
    for x in (-0.6,-0.2,0.2,0.6):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=0.06,depth=200,location=(x,0,z+101.6)); k=bpy.context.object; link(k,MK); k.parent=c; k.location=(x/2.2,0,101.6/1.6); k.scale=(1/2.2,1/2,1/1.6)
    return c
def shaft():
    for x in (-2.5,2.5):
        bpy.ops.mesh.primitive_cube_add(location=(x,0,100)); r=bpy.context.object; r.scale=(0.15,0.3,200); link(r,MR)
    for z in range(-100,300,6):
        bpy.ops.mesh.primitive_cube_add(location=(0,3.5,z)); b=bpy.context.object; b.scale=(5,0.2,0.15); link(b,MR)
        point((3.5,-2,z),400,(1,0.85,0.6))
    bpy.ops.mesh.primitive_cube_add(location=(0,4.2,100)); wl=bpy.context.object; wl.scale=(8,0.2,400); link(wl,mat('muro',(0.35,0.34,0.33),0.8))
    for x in (-6,6):
        bpy.ops.mesh.primitive_cube_add(location=(x,0,100)); wl=bpy.context.object; wl.scale=(0.2,5,400); link(wl,mat('muro',(0.3,0.3,0.3),0.8))
def sheave(loc,r=3,spin_turns=1.5,axis='x'):
    bpy.ops.object.empty_add(location=loc); e=bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=1.2,location=loc,rotation=(0,math.radians(90),0)); w=bpy.context.object; link(w,mat('polea',(0.35,0.36,0.38),0.3,1.0)); w.parent=e; w.location=(0,0,0)
    for k in range(8):
        a=k/8*2*math.pi
        bpy.ops.mesh.primitive_cube_add(location=(0.7,r*0.6*math.cos(a),r*0.6*math.sin(a))); s=bpy.context.object; s.scale=(0.2,0.35,0.35); link(s,mat('rayo',(0.9,0.3,0.05),0.4,0.5)); s.parent=e; s.location=(0.7,r*0.6*math.cos(a),r*0.6*math.sin(a))
    key(e,'rotation_euler',1,(0,0,0)); key(e,'rotation_euler',NF,(math.radians(360*spin_turns),0,0)); return e

import mathutils
TOP,IDX=SHOT.split(':'); IDX=int(IDX)
KEYLIGHT=[False]
def C(frm,to,tgt,tgt2=None,lens=30):
    if KEYLIGHT[0]:
        d=(mathutils.Vector(tgt)-mathutils.Vector(frm)); d.rotate(mathutils.Euler((0,0,math.radians(35)))); d.z-=d.length*0.3
        l=bpy.data.lights.new('key','SUN'); l.energy=4; l.color=(1,0.97,0.9); lo=bpy.data.objects.new('key',l); sc.collection.objects.link(lo)
        lo.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    t=target_at(tgt); c=cam(frm,lens,t); key(c,'location',1,frm); key(c,'location',NF,to)
    if tgt2: key(t,'location',1,tgt); key(t,'location',NF,tgt2)
    return c
def box(loc,sc_,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.scale=sc_; o.rotation_euler=rot; link(o,m); return o
def cyl(loc,r,d,m,rot=(0,0,0),v=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc,rotation=rot); o=bpy.context.object; link(o,m); return o
def sph(loc,r,m,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=loc); o=bpy.context.object; o.scale=scale; smooth(o); link(o,m); return o
def group(objs,loc=(0,0,0)):
    bpy.ops.object.empty_add(location=loc); e=bpy.context.object
    for o in objs:
        if o.parent is None: mw=o.matrix_world.copy(); o.parent=e; o.matrix_world=mw
    return e
def spinner(e,axis,turns):
    r0=tuple(e.rotation_euler); r1=list(r0); r1[axis]+=math.radians(360*turns)
    key(e,'rotation_euler',1,r0); key(e,'rotation_euler',NF,tuple(r1))
def mv(o,a,b_): key(o,'location',1,a); key(o,'location',NF,b_)
def ocean(z=0,col=(0.01,0.04,0.07),size=6,chop=1.0,t0=1,t1=3):
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,z)); sf=bpy.context.object
    w=sf.modifiers.new('o','OCEAN'); w.size=size; w.spatial_size=150; w.resolution=12; w.repeat_x=14; w.repeat_y=14; w.choppiness=chop; w.wave_scale=1.0
    link(sf,mat('agua',col,0.06))
    w.time=t0; w.keyframe_insert('time',frame=1); w.time=t1; w.keyframe_insert('time',frame=NF); return sf
def day(elev=25,rot=150): sky(elev,rot,0.42); sun((90-elev,0,rot),2.6,(1,0.95,0.88))
def dusk(): sky(3,190,0.5); sun((87,0,190),3,(1,0.6,0.4))
def night(): black((0.003,0.006,0.015)); sun((60,0,30),0.25,(0.6,0.7,1))
M={}
def m_(k,*a,**kw):
    if k not in M: M[k]=mat(k,*a,**kw)
    return M[k]
# ---------- barcos ----------
def ship(kind='carga',L=120):
    hull_col={'carga':(0.5,0.06,0.05),'hielo':(0.65,0.08,0.05),'carrier':(0.3,0.32,0.34)}[kind]
    bpy.ops.mesh.primitive_cube_add(); h=bpy.context.object; h.scale=(L/2,L/12,L/20)
    bpy.ops.object.transform_apply(scale=True)
    for v in h.data.vertices:
        if v.co.x>L*0.32:
            f=1-((v.co.x-L*0.32)/(L*0.18))**1.6*0.85; v.co.y*=max(f,0.08)
        if v.co.z<0: v.co.y*=0.85
    bv=h.modifiers.new('b','BEVEL'); bv.width=1.2; bv.segments=3
    link(h,m_('casco_'+kind,hull_col,0.5,0.3)); objs=[h]
    if kind=='carga':
        cols=[(0.1,0.3,0.6),(0.7,0.2,0.1),(0.8,0.6,0.1),(0.2,0.5,0.3),(0.6,0.6,0.6)]
        for i in range(-5,5):
            for j in range(-2,3):
                for k in range(3):
                    objs.append(box((i*L*0.06,j*2.6,L/20+1.3+k*2.6),(L*0.028,1.2,1.2),m_('cont%d'%((i+j+k)%5),cols[(i*3+j+k)%5],0.6,0.2)))
        objs.append(box((-L*0.4,0,L/20+6),(L*0.04,L/14,6),m_('puente',(0.9,0.9,0.88),0.5)))
    elif kind=='hielo':
        objs.append(box((-L*0.1,0,L/20+5),(L*0.18,L/16,5),m_('sup',(0.92,0.92,0.9),0.5)))
        objs.append(box((-L*0.05,0,L/20+11),(L*0.08,L/20,2),m_('sup',(0.92,0.92,0.9),0.5)))
        objs.append(cyl((-L*0.2,0,L/20+15),1.5,6,m_('chim',(0.8,0.6,0.1),0.5)))
    elif kind=='carrier':
        objs.append(box((0,L*0.02,L/20+0.4),(L*0.52,L/9,0.4),m_('cubierta',(0.18,0.19,0.2),0.8)))
        objs.append(box((-L*0.1,L/10,L/20+6),(L*0.05,2.5,6),m_('isla',(0.35,0.37,0.39),0.6)))
        objs.append(box((L*0.15,0,L/20+0.85),(L*0.3,0.15,0.02),m_('linea',(1,1,1),0.5,0,(1,1,1),1)))
    return group(objs)
def plane(s=1,col=(0.92,0.92,0.94)):
    W=m_('fus',col,0.3,0.2); D=m_('gris',(0.5,0.52,0.55),0.4,0.5)
    o=[]; f=cyl((0,0,0),2.2*s,40*s,W,(0,math.radians(90),0),48); smooth(f); o.append(f)
    o.append(sph((20*s,0,0),2.2*s,W,(2.2,1,1))); o.append(sph((-20*s,0,0.4*s),2.0*s,W,(3,0.9,0.9)))
    for y in (1,-1):
        o.append(box((0,y*11*s,-0.6*s),(4*s,10*s,0.25*s),W,(0,0,math.radians(-y*22))))
        o.append(cyl((2.5*s,y*7*s,-2.2*s),1.1*s,4.5*s,D,(0,math.radians(90),0)))
        o.append(box((-21*s,y*4*s,0.8*s),(1.8*s,4*s,0.15*s),W,(0,0,math.radians(-y*25))))
    o.append(box((-22*s,0,4*s),(2.5*s,0.2*s,4*s),m_('cola',(0.1,0.2,0.6),0.4),(0,math.radians(-25),0)))
    return group(o)
def jet():
    G=m_('jet',(0.35,0.38,0.42),0.45,0.4); o=[]
    f=cyl((0,0,0),1,14,G,(0,math.radians(90),0)); smooth(f); o.append(f)
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=1,radius2=0.05,depth=4,location=(9,0,0),rotation=(0,math.radians(90),0)); n=bpy.context.object; link(n,G); o.append(n)
    for y in (1,-1):
        o.append(box((-1,y*3.5,0),(3,3,0.12),G,(0,0,math.radians(-y*35))))
        o.append(box((-6,y*1.2,1.4),(1.2,0.08,1.4),G,(math.radians(y*20),math.radians(-20),0)))
    return group(o)
def heli(rotor=True):
    B=m_('heli',(0.15,0.2,0.12),0.45,0.3); K=m_('aspa',(0.08,0.08,0.08),0.5,0.3); o=[]
    o.append(sph((0,0,0),2.6,B,(1.6,0.9,1))); o.append(cyl((-7,0,0.6),0.45,9,B,(0,math.radians(90),0)))
    o.append(box((-11,0,1.8),(1,0.15,1.6),B)); o.append(sph((2.6,0,0.4),1.2,m_('vidrio',(0.05,0.1,0.15),0.05,0.8),(1.2,1.4,1)))
    for y in (1.6,-1.6): o.append(box((0,y,-2.6),(3.5,0.12,0.12),K))
    root=group(o)
    rot=group([box((0,0,3),(9,0.35,0.05),K),box((0,0,3),(0.35,9,0.05),K)]); rot.parent=root
    if rotor: spinner(rot,2,6)
    tr=group([box((-11,0.4,2),(0.1,0.2,1.6),K)],(-11,0.4,2)); tr.parent=root
    if rotor: spinner(tr,1,8)
    return root,rot
def drone():
    K=m_('dron',(0.12,0.12,0.13),0.35,0.4); P=m_('helice',(0.9,0.9,0.92),0.3); o=[box((0,0,0),(1.2,0.8,0.35),K)]
    rots=[]
    for a in (45,135,225,315):
        x,y=3*math.cos(math.radians(a)),3*math.sin(math.radians(a))
        o.append(box((x/2,y/2,0),(1.6,0.12,0.12),K,(0,0,math.radians(a)))); o.append(cyl((x,y,0.3),0.25,0.5,K))
        r=group([box((x,y,0.6),(1.5,0.12,0.02),P)],(x,y,0.6)); spinner(r,2,10 if a in (45,225) else -10); rots.append(r)
    o.append(box((0.9,0,-0.45),(0.3,0.3,0.25),m_('cam',(0.02,0.02,0.02),0.2,0.6)))
    root=group(o)
    for r in rots: r.parent=root
    return root
def wind(x=0,y=0,turns=0.6):
    T_=m_('torre_w',(0.92,0.92,0.92),0.4); o=[]
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=2.2,radius2=1.3,depth=80,location=(x,y,40)); tw=bpy.context.object; link(tw,T_); smooth(tw); o.append(tw)
    o.append(box((x-1,y,81.5),(5,1.8,1.8),T_)); 
    bpy.ops.object.empty_add(location=(x+4.5,y,81.5)); hub=bpy.context.object
    sp_=sph((x+4.5,y,81.5),1.4,T_,(1.4,1,1)); sp_.parent=hub; sp_.location=(0,0,0)
    for k in range(3):
        bpy.ops.object.empty_add(location=(x+4.5,y,81.5)); arm=bpy.context.object; arm.parent=hub; arm.location=(0.6,0,0); arm.rotation_euler=(k*2*math.pi/3,0,0)
        bl=box((0,0,0),(0.25,1.1,19),T_); bl.parent=arm; bl.location=(0,0,20)
    spinner(hub,0,turns); return hub
def earthy(R=600,c=(0,0,-640)): return earth(R,c)
def panel_mat(): return m_('panel',(0.05,0.12,0.35),0.2,0.8,(0.05,0.15,0.4),0.4)
def iss():
    G=m_('iss',(0.8,0.8,0.78),0.4,0.5); o=[box((0,0,0),(30,0.6,0.6),G)]
    for x in (-24,-12,12,24):
        for y in (1,-1): o.append(box((x,y*12,0),(4,10,0.05),panel_mat()))
    for k in range(5): o.append(cyl((0,0,-2-k*0),1.8,6,G,(math.radians(90),0,0)) if k==0 else cyl((0,-3-k*5,0),1.8,5,G,(math.radians(90),0,0)))
    return group(o)
def satellite():
    G=m_('oro',(0.9,0.65,0.2),0.3,1.0); o=[box((0,0,0),(1.5,1.5,1.5),G)]
    for y in (1,-1): o.append(box((0,y*5.5,0),(1.4,3.5,0.05),panel_mat()))
    o.append(cyl((1.8,0,0),0.6,0.6,m_('ant',(0.9,0.9,0.9),0.3),(0,math.radians(90),0)))
    return group(o)
def capsule():
    G=m_('caps',(0.85,0.85,0.86),0.35,0.2); H=m_('escudo',(0.15,0.1,0.07),0.8); o=[]
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=2.5,radius2=1.1,depth=3.4,location=(0,0,1.7)); c=bpy.context.object; smooth(c); link(c,G); o.append(c)
    o.append(cyl((0,0,0),2.55,0.35,H,v=48)); return group(o)
def chute(loc,r=6,col=(1,0.45,0.1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=loc); h=bpy.context.object; smooth(h)
    for v in h.data.vertices:
        if v.co.z<0: v.co.z*=0.05
    link(h,m_('chute',col,0.7)); return h
def train(n=4):
    W=m_('tren',(0.95,0.95,0.95),0.25,0.2); B=m_('franja',(0.05,0.2,0.6),0.3,0.2); o=[]
    for k in range(n):
        x=-k*26
        c=box((x,0,2.2),(12.5,1.7,1.8),W); bv=c.modifiers.new('b','BEVEL'); bv.width=0.6; bv.segments=4; o.append(c)
        o.append(box((x,0,1.6),(12.6,1.72,0.25),B)); o.append(box((x,0,3.0),(11,1.73,0.35),m_('vent',(0.03,0.04,0.06),0.1,0.6)))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1,location=(12.5,0,2.2)); nose=bpy.context.object; nose.scale=(9,1.7,1.8); smooth(nose)
    for v in nose.data.vertices:
        if v.co.x<0: v.co.x=0
    link(nose,W); o.append(nose); return group(o)
def rails(L=2000):
    R=m_('riel',(0.4,0.4,0.42),0.3,1.0)
    box((0,0,-0.2),(L,4,0.25),m_('balasto',(0.35,0.33,0.3),0.9)); box((0,0.75,0.15),(L,0.08,0.1),R); box((0,-0.75,0.15),(L,0.08,0.1),R)
    for x in range(-600,600,40): cyl((x,-4,4),0.2,8,m_('poste',(0.5,0.5,0.5),0.4,0.6))
def engine_block(t_turns=3):
    G=m_('motor',(0.55,0.56,0.58),0.35,1.0); P=m_('piston',(0.75,0.75,0.78),0.25,1.0); F=m_('fuego2',(1,0.4,0.05),0.5,0,(1,0.45,0.08),25)
    o=[]; crank=group([cyl((0,0,-3),0.4,16,G,(0,math.radians(90),0))],(0,0,-3)); spinner(crank,0,t_turns)
    pist=[]
    for k in range(4):
        x=-5.4+k*3.6; ph=(k%2)*math.pi
        p=cyl((x,0,0),1.2,1.6,P); pist.append(p)
        for f in range(1,NF+1,2):
            a=2*math.pi*t_turns*(f-1)/(NF-1)+ph; p.location=(x,0,0.9*math.cos(a)); p.keyframe_insert('location',frame=f)
        cyl((x,0,0.2),1.3,4.4,m_('cil',(0.6,0.75,0.9),0.05,0,(0.2,0.4,0.6),0.2,alpha=0.15))
        cyl((x,0,2.6),0.12,0.6,m_('bujia',(0.9,0.9,0.9),0.3))
    return crank,pist
def bridge():
    Tm=m_('torreP',(0.75,0.18,0.08),0.5,0.3); K=m_('cableP',(0.75,0.2,0.1),0.4,0.5); D=m_('deck',(0.3,0.3,0.32),0.7); o=[]
    for x in (-150,150):
        for y in (-12,12): o.append(box((x,y,60),(3,2.5,60),Tm))
        o.append(box((x,0,110),(3,12,2.5),Tm)); o.append(box((x,0,70),(3,12,2),Tm))
    o.append(box((0,0,28),(400,12,1.6),D))
    for y in (-12,12):
        for i in range(-60,61):
            x=i*5; z=30+80*(x/150)**2 if abs(x)<=150 else 120-90*((abs(x)-150)/250)
            o.append(cyl((x,y,z),0.7,5.2,K,(0,math.radians(90),0),12))
            if abs(x)<150 and i%2==0: o.append(cyl((x,y,(z+28)/2),0.1,z-28,K,v=6))
    return group(o)
def tbm():
    G=m_('tbm',(0.8,0.6,0.1),0.4,0.6); S=m_('acero',(0.5,0.5,0.52),0.3,1.0); o=[cyl((0,0,0),6,30,G,(0,math.radians(90),0),64)]
    head=group([cyl((15.2,0,0),6.1,0.8,S,(0,math.radians(90),0),64)]+[box((15.8,4*math.cos(a),4*math.sin(a)),(0.4,0.5,0.5),m_('diente',(0.2,0.2,0.2),0.4,0.9)) for a in [k*0.5 for k in range(13)]]+[box((15.8,0,0),(0.3,5.8,0.5),S,(a,0,0)) for a in (0,1.05,2.1)],(15.2,0,0))
    spinner(head,0,1.2); return group(o),head
def tunnel(L=300):
    R=m_('anillo',(0.55,0.55,0.55),0.8)
    for k in range(int(L/2)):
        bpy.ops.mesh.primitive_torus_add(major_radius=6.6,minor_radius=0.35,location=(-k*2,0,0),rotation=(0,math.radians(90),0)); link(bpy.context.object,R)
    for k in range(0,int(L),12): point((-k,0,5),300,(1,0.8,0.55))
def cooling_tower(x,y,h=90,r=35):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=(x,y,h/2),end_fill_type='NOTHING'); t=bpy.context.object
    for v in t.data.vertices:
        z=(v.co.z+h/2)/h; f=0.62+0.38*((z-0.72)/0.72)**2*1.9; f=min(f,1); v.co.x*=f; v.co.y*=f
    sol=t.modifiers.new('s','SOLIDIFY'); sol.thickness=1.0; link(t,m_('concreto',(0.75,0.73,0.7),0.9)); return t
def crane(h=120):
    Y=m_('grua',(0.95,0.75,0.05),0.5,0.3); o=[]
    for x,y in ((-1.5,-1.5),(-1.5,1.5),(1.5,-1.5),(1.5,1.5)): o.append(box((x,y,h/2),(0.2,0.2,h/2),Y))
    for z in range(0,h,4): o.append(box((0,0,z),(1.6,1.6,0.1),Y))
    jib=[box((20,0,h+2),(30,1.2,1),Y),box((-12,0,h+2),(12,1.2,1),Y),box((-18,0,h-1),(4,2,2.5),m_('contra',(0.5,0.5,0.5),0.8)),box((0,0,h+7),(1,1,6),Y),box((2,-2,h+1),(1.8,1.5,1.5),m_('cabinaG',(0.9,0.9,0.9),0.3))]
    o+=jib; root=group(o)
    tro=box((10,0,h+0.6),(1.2,1.4,0.5),m_('gris2',(0.3,0.3,0.3),0.5,0.6)); mv(tro,(10,0,h+0.6),(40,0,h+0.6))
    hook=cyl((10,0,h-15),0.08,30,m_('cableG',(0.2,0.2,0.2),0.4,0.8)); mv(hook,(10,0,h-15),(40,0,h-15))
    load=box((10,0,h-31),(4,1,1),m_('viga',(0.6,0.2,0.1),0.6,0.4)); mv(load,(10,0,h-31),(40,0,h-24))
    return root
def site_building(h=110):
    G=m_('obra',(0.6,0.6,0.62),0.9); o=[]
    for z in range(0,h,4): o.append(box((-30,0,z),(16,16,0.3),G))
    for x in (-44,-16):
        for y in (-14,14): o.append(box((x,y,h/2),(0.6,0.6,h/2),G))
    return group(o)
def coaster(R=25):
    T_=m_('via',(0.85,0.1,0.1),0.4,0.6)
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=0.5,location=(0,0,R+5),rotation=(math.radians(90),0,0)); link(bpy.context.object,T_)
    box((0,0,0.5),(150,0.6,0.5),T_)
    for x in range(-140,141,20): cyl((x,0,2.5),0.4,5,m_('sop',(0.8,0.8,0.8),0.5,0.6))
    for k in range(-1,2): cyl((k*14,0,(R+5)/2),0.5,R+5,m_('sop',(0.8,0.8,0.8),0.5,0.6))
    cart=group([box((0,0,0),(2.5,1.4,0.8),m_('carro',(0.1,0.3,0.9),0.3,0.4)),box((0,0,1),(2.4,1.3,0.2),m_('carro',(0.1,0.3,0.9),0.3,0.4))])
    for f in range(1,NF+1):
        a=-math.pi/2+2*math.pi*(f-1)/(NF-1)*0.9
        cart.location=(R*math.cos(a),0,R+5+R*math.sin(a)); cart.rotation_euler=(0,-(a+math.pi/2),0)
        cart.keyframe_insert('location',frame=f); cart.keyframe_insert('rotation_euler',frame=f)
    return cart
def lock(wl0,wl1):
    C_=m_('muroL',(0.6,0.58,0.55),0.9); o=[box((0,-18,10),(160,3,10),C_),box((0,18,10),(160,3,10),C_),box((0,0,-0.5),(160,18,0.5),C_)]
    for x in (-150,150): o.append(box((x,0,8),(1.5,15,8),m_('compuerta',(0.25,0.27,0.3),0.5,0.7)))
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,wl0)); w=bpy.context.object; w.scale=(150,15,1); link(w,mat('aguaL',(0.03,0.12,0.12),0.05))
    mv(w,(0,0,wl0),(0,0,wl1)); return w
def lighthouse():
    o=[]
    for k in range(8):
        col=(0.85,0.08,0.06) if k%2==0 else (0.95,0.95,0.95)
        bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=5-k*0.3,radius2=5-(k+1)*0.3,depth=5,location=(0,0,2.5+k*5)); c=bpy.context.object; smooth(c); link(c,m_('faro%d'%(k%2),col,0.5)); o.append(c)
    o.append(cyl((0,0,42.5),2.4,4,m_('lampara',(1,0.95,0.7),0.2,0,(1,0.9,0.6),30))); o.append(cyl((0,0,45),2.8,0.6,m_('techo',(0.1,0.1,0.1),0.4,0.5)))
    bpy.ops.object.empty_add(location=(0,0,42.5)); piv=bpy.context.object
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=0.5,radius2=12,depth=400,location=(200,0,42.5),rotation=(0,math.radians(-90),0)); beam=bpy.context.object
    bm=bpy.data.materials.new('haz'); bm.use_nodes=True; nt=bm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    v=nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value=0; v.inputs['Emission Color'].default_value=(1,0.92,0.7,1); v.inputs['Emission Strength'].default_value=0.05
    nt.links.new(v.outputs[0],nt.nodes['Material Output'].inputs['Volume']); beam.data.materials.append(bm)
    mw=beam.matrix_world.copy(); beam.parent=piv; beam.matrix_world=mw; spinner(piv,2,0.35)
    l=bpy.data.lights.new('sp','SPOT'); l.energy=3e6; l.spot_size=math.radians(8); l.color=(1,0.9,0.7); lo=bpy.data.objects.new('sp',l); sc.collection.objects.link(lo); lo.location=(0,0,42.5); lo.rotation_euler=(0,math.radians(90),0); lo.parent=piv
    box((0,0,-2),(30,30,3),m_('roca',(0.15,0.14,0.13),0.9)); return group(o)
def ice(n=80):
    I=m_('hielo',(0.85,0.92,1),0.25)
    box((0,0,-0.5),(2000,2000,0.8),I)
    for k in range(n):
        x=random.uniform(30,300); y=random.uniform(-40,40)
        box((x,y,0.4),(random.uniform(2,8),random.uniform(2,8),0.6),I,(0,0,random.uniform(0,3)))
def tank():
    G=m_('tanque',(0.28,0.3,0.18),0.7,0.2); K=m_('oruga',(0.06,0.06,0.06),0.8,0.3); o=[]
    h=box((0,0,1.6),(4.8,1.9,0.8),G); bv=h.modifiers.new('b','BEVEL'); bv.width=0.4; bv.segments=2; o.append(h)
    for y in (2.1,-2.1):
        o.append(box((0,y,0.9),(5,0.45,0.9),K))
        for x in range(-4,5,1): o.append(cyl((x,y*1.12,0.8),0.6,0.2,G,(math.radians(90),0,0)))
    tur=group([box((-0.4,0,2.9),(2.2,1.6,0.55),G),cyl((5,0,3),0.18,7,G,(0,math.radians(90),0)),cyl((1.5,0,3),0.35,2,G,(0,math.radians(90),0))],(0,0,2.9))
    root=group(o); tur.parent=root; return root,tur
def desert(): ground(0,(0.75,0.58,0.38))
def webb():
    Gd=m_('oroW',(1,0.72,0.25),0.12,1.0,(1,0.6,0.15),0.6); o=[]
    pos=[(0,0)]+[(math.cos(a)*2.6,math.sin(a)*2.6) for a in [k*math.pi/3+math.pi/6 for k in range(6)]]+[(math.cos(a)*5.2,math.sin(a)*5.2) for a in [k*math.pi/3+math.pi/6 for k in range(6)]]+[(math.cos(a)*4.5,math.sin(a)*4.5) for a in [k*math.pi/3 for k in range(6)]]
    for (y,z) in pos[1:19]: o.append(cyl((0,y,z+8),1.45,0.15,Gd,(0,math.radians(90),0),6))
    for k in range(5): 
        s_=box((-3-k*0.6,0,0),(9-k*0.2,14-k*0.4,0.03),m_('escudoW%d'%(k%2),(0.75,0.6,0.85),0.3,0.5,(0.35,0.25,0.45),0.4),(0,0,0)); o.append(s_)
    o.append(box((-1,0,2),(0.6,0.6,2),m_('gris3',(0.3,0.3,0.32),0.4,0.6)))
    return group(o)
def rig():
    Y=m_('rigY',(0.85,0.7,0.1),0.5,0.4); G=m_('rigG',(0.5,0.5,0.52),0.5,0.6); o=[]
    for x in (-15,15):
        for y in (-15,15): o.append(cyl((x,y,0),2.5,80,Y))
    o.append(box((0,0,42),(22,22,2),G)); o.append(box((0,0,48),(20,20,4),m_('modulo',(0.85,0.85,0.85),0.5)))
    for x,y in ((-1.5,-1.5),(-1.5,1.5),(1.5,-1.5),(1.5,1.5)): o.append(box((x*3-6,y*3,72),(0.25,0.25,20),m_('torreR',(0.8,0.2,0.1),0.5,0.4)))
    o.append(cyl((14,14,54),6,0.3,m_('heli_p',(0.2,0.4,0.25),0.7))); o.append(box((22,-10,54),(10,0.6,0.6),G,(0,math.radians(-30),0)))
    return group(o)
def balloon(col=0):
    m=bpy.data.materials.new('globo%d'%col); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']
    wv=nt.nodes.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='Z'; wv.inputs['Scale'].default_value=1.2
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation='CONSTANT'
    cs=[((0.9,0.1,0.1,1),(1,0.8,0.1,1)),((0.1,0.4,0.9,1),(1,1,1,1)),((0.1,0.7,0.3,1),(0.95,0.5,0.05,1))][col%3]
    cr.color_ramp.elements[0].color=cs[0]; cr.color_ramp.elements[1].position=0.5; cr.color_ramp.elements[1].color=cs[1]
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=0.6
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=10); b=bpy.context.object; smooth(b)
    for v in b.data.vertices:
        if v.co.z<0: f=1+v.co.z/10*0.6; v.co.x*=f; v.co.y*=f
    b.data.materials.append(m)
    bk=box((0,0,-14),(1.4,1.4,1),m_('mimbre',(0.45,0.3,0.15),0.9))
    for x,y in ((1,1),(1,-1),(-1,1),(-1,-1)): cyl((x*1.6,y*1.6,-10.5),0.05,7,m_('cuerda',(0.2,0.15,0.1),0.8))
    fl=cyl((0,0,-11),0.4,1.4,m_('llama',(1,0.5,0.1),0.5,0,(1,0.5,0.1),40))
    point((0,0,-10),3000,(1,0.6,0.25))
    return group([b,bk,fl])
def heliostats(n=10):
    Mi=m_('espejo',(0.8,0.85,0.9),0.02,1.0); o=[]
    for r_ in range(1,n):
        R_=40+r_*18
        for k in range(int(R_*0.8/10)):
            a=-0.4+k*10/R_
            x,y=R_*math.cos(a),R_*math.sin(a)
            o.append(cyl((x,y,2),0.25,4,m_('sopE',(0.4,0.4,0.4),0.5,0.6)))
            o.append(box((x,y,4.5),(4,4,0.06),Mi,(math.radians(40)*math.sin(a+1.57),math.radians(40)*math.cos(a+1.57)*-1,0)))
    tw=cyl((0,0,70),5,140,m_('torreS',(0.85,0.85,0.82),0.6)); top=cyl((0,0,135),6,16,m_('recept',(1,0.85,0.5),0.3,0,(1,0.8,0.4),40))
    return group(o)
def dam():
    C_=m_('presaC',(0.62,0.6,0.56),0.9); R=m_('canon',(0.45,0.3,0.2),0.95)
    bpy.ops.mesh.primitive_cube_add(location=(0,0,50)); w=bpy.context.object; w.scale=(30,120,50); bpy.ops.object.transform_apply(scale=True)
    for v in w.data.vertices:
        if v.co.z>0 and v.co.x<0: v.co.x=18
    link(w,C_)
    for y in (-160,160): box((0,y,60),(300,45,80),R)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(160,0,92)); up_=bpy.context.object; up_.scale=(300,250,1); link(up_,mat('lago',(0.02,0.08,0.1),0.04))
    ground(-1,(0.35,0.3,0.25))
    bpy.ops.mesh.primitive_plane_add(size=1,location=(-150,0,2)); dn=bpy.context.object; dn.scale=(240,60,1); link(dn,mat('rio',(0.05,0.14,0.15),0.1))
    for y in (-40,0,40): box((-31,y,8),(2,8,6),m_('salida',(0.9,0.95,1),0.3,0,(0.8,0.9,1),3))
    return w
random.seed(TOP+str(IDX))
t=TOP; i=IDX
# ===================== BARCO =====================
if t=='barco':
    if i in (0,1,7,8):
        dusk() if i in (0,8) else day(18)
        ocean(0,(0.01,0.04,0.07),5,1.0); s_=ship('carga',140); mv(s_,(-20,0,-2),(15,0,-2))
        cams={0:((-150,-170,30),(-120,-160,25),(0,0,5)),1:((90,-60,6),(70,-70,6),(0,0,8)),7:((0,-60,90),(20,-60,95),(0,0,0)),8:((150,-120,20),(170,-90,25),(0,0,5))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=32)
    elif i==2:  # forma: tina
        black((0.01,0.012,0.02)); point((20,-30,40),60000,(1,0.95,0.9)); ground(-8,(0.1,0.1,0.11))
        bpy.ops.mesh.primitive_cube_add(location=(0,0,0)); h=bpy.context.object; h.scale=(30,8,5); sol=h.modifiers.new('s','SOLIDIFY'); sol.thickness=0.6
        bpy.ops.object.mode_set(mode='EDIT'); import bmesh; bm=bmesh.from_edit_mesh(h.data)
        for f in bm.faces:
            if f.normal.z>0.9: bm.faces.remove(f); break
        bmesh.update_edit_mesh(h.data); bpy.ops.object.mode_set(mode='OBJECT'); link(h,m_('casco_carga',(0.5,0.06,0.05),0.5,0.3))
        C((-30,-50,35),(-10,-55,30),(0,0,0),lens=30)
    elif i==3:  # agua desplazada: bajo el agua mirando el casco
        world_under((0,0.05,0.09),0.008,0.6); sun((10,0,30),8)
        s_=ship('carga',140); s_.location=(0,0,-2)
        bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0)); sf=bpy.context.object; sf.scale=(800,800,1); link(sf,m_('sup2',(0.5,0.8,0.9),0.05,0,(0.4,0.7,0.9),0.8))
        C((-40,-70,-30),(-20,-70,-25),(0,0,-4),lens=26)
    elif i==4:  # doble casco: corte transversal
        black((0.01,0.012,0.02)); point((10,-30,30),30000,(1,0.95,0.9)); point((-20,-10,5),8000,(0.4,0.6,1))
        for k,(sy,sz,col) in enumerate(((10,6,(0.5,0.06,0.05)),(8.5,5,(0.6,0.6,0.62)))):
            bpy.ops.mesh.primitive_cube_add(); o=bpy.context.object; o.scale=(14,sy,sz); sol=o.modifiers.new('s','SOLIDIFY'); sol.thickness=0.5
            link(o,m_('dc%d'%k,col,0.5,0.4))
            bq=o.modifiers.new('b','BOOLEAN'); bpy.ops.mesh.primitive_cube_add(location=(-14,0,0)); cu=bpy.context.object; cu.scale=(14,20,20); cu.hide_render=True; bq.object=cu; bq.operation='DIFFERENCE'
        C((-25,-28,8),(-25,-20,6),(0,0,0),lens=24)
    elif i==5:  # compartimentos
        black((0.01,0.012,0.02)); point((0,-30,30),40000,(1,0.95,0.9))
        for k in range(8):
            col=(0.1,0.4,0.9) if k==3 else (0.6,0.6,0.62)
            box((-28+k*8,0,0),(3.8,6,4),m_('comp%d'%(k==3),col,0.4,0.3,(0.1,0.4,1) if k==3 else None,2 if k==3 else 0))
        C((-40,-30,22),(20,-30,22),(-10,0,0),(10,0,0),lens=26)
    elif i==6:  # lastre: barco vacío, olas
        day(10); ocean(0,(0.01,0.04,0.07),7,1.3,1,4); s_=ship('hielo',120); s_.location=(0,0,0); 
        key(s_,'rotation_euler',1,(math.radians(-4),0,0)); key(s_,'rotation_euler',NF//2,(math.radians(4),0,0)); key(s_,'rotation_euler',NF,(math.radians(-4),0,0))
        C((-30,-110,10),(-10,-100,12),(0,0,5),lens=30)
# ===================== AEROGENERADOR =====================
elif t=='aerogenerador':
    day(14,160) if i not in (0,8) else dusk()
    if i in (0,1,7,8):
        ground(0,(0.25,0.35,0.15)); hubs=[wind(x,y,0.5) for x,y in ((0,0),(60,140),(-90,200),(150,260))]
        cams={0:((-40,-160,4),(-20,-160,6),(0,0,60)),1:((60,-40,10),(50,-30,12),(0,0,82)),7:((30,-25,95),(25,-15,90),(5,0,82)),8:((-120,-250,30),(-80,-240,30),(0,80,60))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
    elif i==2:
        ground(0,(0.25,0.35,0.15)); wind(0,0,0.5); C((10,-10,60),(14,-6,70),(5,0,82),lens=22)
    elif i in (3,4):
        black((0.01,0.01,0.012)); point((0,-20,20),20000,(1,0.85,0.6)); point((10,10,-5),6000,(0.4,0.6,1))
        g1=group([cyl((0,0,0),4,1,m_('engr',(0.7,0.6,0.4),0.3,1.0),(0,math.radians(90),0),40)]); spinner(g1,0,0.2 if i==3 else 0.5)
        g2=group([cyl((0,0,5.2),1.3,1,m_('engr',(0.7,0.6,0.4),0.3,1.0),(0,math.radians(90),0),20)],(0,0,5.2)); spinner(g2,0,-0.6 if i==3 else -1.5)
        if i==4:
            for k in range(12):
                a=k*math.pi/6; cyl((3,3*math.cos(a),5.2+3*math.sin(a)),0.6,2,m_('bobina',(0.8,0.4,0.1),0.3,1.0),(0,math.radians(90),0))
        C((12,-14,6),(10,-12,4),(0,0,2.5),lens=28)
    elif i==5:
        ground(0,(0.25,0.35,0.15)); h_=wind(0,0,0.4); C((-30,-60,90),(-30,-60,90),(0,0,82),lens=30)
    elif i==6:
        sky(10,200,0.35); sun((80,0,200),2,(0.8,0.85,1)); ground(0,(0.2,0.28,0.12)); wind(0,0,0.05); C((-60,-120,20),(-40,-120,25),(0,0,70),lens=30)
# ===================== PRESA =====================
elif t=='presa':
    day(30,140)
    dam()
    cams={0:((-260,-120,60),(-240,-90,70),(0,0,50)),1:((-90,-40,8),(-80,-30,10),(0,0,60)),2:((-60,-60,110),(-50,-50,112),(0,0,95)),3:((60,-60,120),(40,-50,120),(0,0,60)),
          4:((-60,-20,6),(-50,-15,6),(-30,0,8)),5:((-120,30,20),(-110,40,25),(-30,0,10)),6:((-220,0,140),(-200,0,150),(0,0,60)),7:((-35,-10,4),(-40,-8,3),(-30,0,8)),8:((-300,-60,60),(-280,-50,65),(0,0,50))}
    a,b_,tg=cams[i]
    if i in (4,7):
        tb=group([cyl((0,0,0),3,0.5,m_('turb',(0.6,0.6,0.62),0.3,1.0),(0,0,0),24)]+[box((2,0,0),(2,0.3,0.1),m_('turb',(0.6,0.6,0.62),0.3,1.0),(0,0,k*0.785)) for k in range(8)],(-45,0,8)); spinner(tb,2,2)
    C(a,b_,tg,lens=28)
# ===================== AVION =====================
elif t=='avion':
    if i in (0,1,4,6,7):
        sky(20 if i!=7 else 4,170,0.6); sun((70,0,170),4); p=plane(1); 
        for k in range(30): sph((random.uniform(-400,400),random.uniform(-200,600),random.uniform(-120,-40)),random.uniform(20,60),m_('nube',(0.95,0.95,0.97),1.0),(1.6,1,0.5))
        mv(p,(-10,0,0),(10,0,0))
        cams={0:((-60,-50,-8),(-40,-50,-5),(0,0,0)),1:((20,-30,10),(25,-20,8),(0,0,0)),4:((10,-14,-3),(6,-14,-2),(2,7,-2)),6:((-30,-25,-2),(-30,-20,-1),(-20,0,1)),7:((60,-90,10),(70,-80,8),(0,0,0))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=30)
    elif i in (2,3):
        black((0.01,0.01,0.015)); point((0,-15,10),20000,(1,0.9,0.75)); point((10,10,-5),5000,(0.4,0.6,1))
        tb=group([cyl((0,0,0),2,0.3,m_('fan',(0.6,0.6,0.65),0.3,1.0),(0,math.radians(90),0),40)]+[box((0,0,0),(0.05,1.9,0.25),m_('fan',(0.6,0.6,0.65),0.3,1.0),(k*0.35,0,0)) for k in range(18)],(0,0,0)); spinner(tb,0,4)
        cyl((-2,0,0),2.2,4,m_('nacelle',(0.85,0.85,0.88),0.3,0.4),(0,math.radians(90),0),48)
        C((6,-4,1),(5,-3,0.5),(0,0,0),lens=24) if i==2 else C((-8,-6,1),(-6,-6,1),(-2,0,0),lens=24)
    elif i==5:
        dusk(); ground(0,(0.15,0.15,0.16)); box((0,0,0.05),(800,25,0.05),m_('pista',(0.08,0.08,0.09),0.8))
        for x in range(-400,400,20): box((x,0,0.12),(4,0.4,0.02),m_('lin',(1,1,1),0.5,0,(1,1,1),2))
        p=plane(1); mv(p,(80,0,12),(0,0,3)); key(p,'rotation_euler',1,(0,math.radians(-4),0))
        for x in (-6,6):
            for y in (5,-5,0):
                cyl((x if y else 18, y if y else 0, -2.5),0.9,0.6,m_('llanta',(0.03,0.03,0.03),0.8),(math.radians(90),0,0)).parent=p
        C((-30,-40,2),(-30,-40,2),(80,0,10),(0,0,3),lens=30)
    elif i==8:
        dusk(); p=plane(1); mv(p,(-30,0,0),(30,0,6)); C((0,-120,-20),(0,-120,-20),(-30,0,0),(30,0,6),lens=40)
# ===================== RASCACIELOS =====================
elif t=='rascacielos':
    if i in (0,1,2,6,8):
        dusk() if i in (0,8) else day(12); ground(0,(0.1,0.1,0.11)); building(420,0,0,36)
        for k in range(10): building(random.uniform(60,200),random.uniform(-160,160),random.uniform(60,260),random.uniform(18,30))
        if i==2: box((0,0,-30),(30,30,30),m_('cim',(0.5,0.48,0.45),0.9))
        cams={0:((-50,-90,3),(-40,-80,3),(0,0,300)),1:((150,-250,120),(170,-230,220),(0,0,250)),2:((-60,-70,-5),(-55,-65,-2),(0,0,-20)),6:((40,-60,410),(30,-50,400),(0,0,380)),8:((-250,-350,60),(-220,-330,100),(0,0,200))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=26)
    elif i==3:
        black((0.01,0.01,0.012)); point((20,-30,40),40000,(1,0.9,0.75))
        for z in range(0,60,6):
            box((0,0,z),(10,10,0.3),m_('losa',(0.6,0.6,0.62),0.6))
        for x in (-10,10):
            for y in (-10,10): box((x,y,30),(0.4,0.4,30),m_('viga',(0.6,0.2,0.1),0.5,0.6))
        C((-30,-40,10),(-25,-40,30),(0,0,20),(0,0,35),lens=26)
    elif i==4:
        black((0.01,0.01,0.012)); point((10,-20,15),15000,(1,0.9,0.75))
        b_=box((0,0,6),(10,10,4),m_('base',(0.6,0.6,0.62),0.6))
        for x in (-6,0,6):
            for y in (-6,0,6): cyl((x,y,1),1.6,2,m_('hule',(0.08,0.08,0.08),0.8))
        key(b_,'location',1,(-0.6,0,6)); key(b_,'location',NF//3,(0.6,0,6)); key(b_,'location',2*NF//3,(-0.6,0,6)); key(b_,'location',NF,(0.4,0,6))
        C((-20,-24,4),(-16,-24,4),(0,0,2),lens=26)
    elif i==5:
        black((0.01,0.01,0.012)); point((15,-20,25),25000,(1,0.9,0.75))
        bpy.ops.object.empty_add(location=(0,0,30)); pv=bpy.context.object
        ball=sph((0,0,10),6,m_('bola',(0.9,0.75,0.2),0.2,1.0)); ball.parent=pv; ball.location=(0,0,-20)
        for k in range(4): c_=cyl((0,0,-10),0.2,20,m_('cab',(0.4,0.4,0.42),0.4,0.8)); c_.parent=pv; c_.location=((k-1.5)*1.2,0,-10)
        key(pv,'rotation_euler',1,(0,math.radians(-8),0)); key(pv,'rotation_euler',NF//2,(0,math.radians(8),0)); key(pv,'rotation_euler',NF,(0,math.radians(-8),0))
        for z in (0,20): box((0,0,z),(14,14,0.3),m_('losa',(0.6,0.6,0.62),0.6))
        C((-25,-35,14),(-20,-35,14),(0,0,10),lens=26)
    elif i==7:
        day(10); ground(0,(0.1,0.1,0.11)); b_=building(420,0,0,36)
        key(b_,'rotation_euler',1,(0,math.radians(-0.6),0)); key(b_,'rotation_euler',NF//2,(0,math.radians(0.6),0)); key(b_,'rotation_euler',NF,(0,math.radians(-0.6),0))
        C((-150,-250,200),(-150,-250,200),(0,0,300),lens=26)
# ===================== ESTACION =====================
elif t in ('estacion','gps','webb','capsula'):
    black(); KEYLIGHT[0]=True
    if t=='estacion':
        if i in (0,1,2,5,6,7,8):
            e=earth(600,(0,0,-660)); key(e,'rotation_euler',1,(0,0,0)); key(e,'rotation_euler',NF,(0,0,math.radians(3)))
            s_=iss(); s_.rotation_euler=(0,0,math.radians(20))
            cams={0:((-40,-80,20),(-30,-75,22),(0,0,0)),1:((60,-30,-10),(55,-20,-8),(0,0,0)),2:((-24,-20,4),(-20,-22,3),(-24,12,0)),5:((10,-15,8),(5,-15,6),(0,0,0)),6:((0,-100,-30),(10,-100,-28),(0,0,0)),7:((-200,-300,40),(-180,-300,60),(0,0,-100)),8:((80,-120,30),(60,-125,30),(0,0,0))}
            a,b_,tg=cams[i]; C(a,b_,tg,lens=30)
        else:
            e=earth(600,(0,0,-660)); s_=iss(); point((0,-10,6),3000,(0.9,0.95,1))
            C((4,-14,3),(-2,-14,2),(0,-10,0),lens=26) if i==3 else C((-10,-30,-4),(-14,-28,-3),(0,-12,0),lens=26)
    elif t=='gps':
        e=earth(600,(0,0,0)); key(e,'rotation_euler',1,(0,0,0)); key(e,'rotation_euler',NF,(0,0,math.radians(5)))
        sats=[]
        for k in range(8):
            a=k*math.pi/4; s_=satellite(); s_.scale=(25,25,25); s_.location=(900*math.cos(a),900*math.sin(a),300*math.sin(2*a)); sats.append(s_)
        if i in (0,1,4,5,7,8):
            cams={0:((0,-2600,600),(400,-2500,600),(0,0,0)),1:((1000,-250,80),(980,-260,60),(900,0,0)),4:((300,-1800,300),(200,-1800,250),(0,0,0)),5:((0,-1500,1200),(-200,-1500,1100),(0,0,0)),7:((-1500,-1500,200),(-1300,-1600,200),(0,0,0)),8:((600,-2000,-200),(700,-1900,-150),(0,0,0))}
            a,b_,tg=cams[i]; C(a,b_,tg,lens=30)
        elif i==2: C((1050,-150,60),(1040,-140,50),(900,0,0),lens=24)
        elif i==3:
            for s_ in sats[:4]:
                bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=3,depth=1,location=(0,0,0)); ln=bpy.context.object
            C((0,-2400,0),(0,-2300,100),(0,0,0),lens=30)
        elif i==6: C((0,-1100,100),(50,-1100,120),(0,0,0),lens=30)
    elif t=='webb':
        w_=webb(); w_.rotation_euler=(0,0,math.radians(30)); key(w_,'rotation_euler',1,(0,0,math.radians(20))); key(w_,'rotation_euler',NF,(0,0,math.radians(35)))
        point((10,-10,15),20000,(1,0.9,0.7)); point((-10,-15,5),8000,(0.6,0.7,1)); point((5,-5,12),5000,(1,0.85,0.5))
        if i==5: earth(60,(-3000,2000,-500))
        cams={0:((-30,-40,15),(-25,-38,18),(0,0,6)),1:((10,-20,10),(12,-18,12),(0,0,8)),2:((6,-4,9),(6,-2,8),(0,0,8)),3:((-25,-20,-6),(-22,-22,-4),(-3,0,0)),4:((20,-25,5),(18,-25,8),(0,0,6)),
              5:((-60,-60,10),(-55,-60,15),(0,0,5)),6:((3,-8,2),(4,-6,3),(-1,0,1)),7:((40,0,30),(35,10,30),(0,0,5)),8:((-50,-30,25),(-45,-25,25),(0,0,6))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
    elif t=='capsula':
        if i in (0,1,2,3):
            e=earth(600,(0,0,-640)); c_=capsule(); c_.rotation_euler=(math.radians(150),0,0); mv(c_,(0,0,12),(4,0,9))
            bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=3.4,radius2=6,depth=10,location=(0,0,0)); fl=bpy.context.object; link(fl,fire_mat()); fl.parent=c_; fl.location=(0,0,-5); fl.rotation_euler=(0,0,0)
            point((0,0,14),60000,(1,0.45,0.15))
            cams={0:((-20,-25,15),(-16,-24,14),(0,0,10)),1:((10,-12,6),(9,-10,6),(0,0,10)),2:((-6,-10,4),(-5,-9,5),(0,0,10)),3:((-60,-50,20),(-50,-50,20),(0,0,8))}
            a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
        elif i==4:
            day(30); c_=capsule(); mv(c_,(0,0,40),(0,0,30)); ch=[chute((x,y,62),8,(1,0.45,0.1) if k%2 else (1,1,1)) for k,(x,y) in enumerate(((-7,0),(7,0),(0,8)))]
            for h_ in ch: mv(h_,h_.location.copy(),(h_.location.x,h_.location.y,52))
            C((-50,-60,30),(-45,-60,30),(0,0,40),(0,0,35),lens=30)
        elif i in (5,6):
            day(25); ocean(0,(0.01,0.05,0.08),3,0.8); c_=capsule(); c_.location=(0,0,-0.8)
            if i==6:
                s_=ship('hielo',80); s_.location=(-90,40,-1); mv(s_,(-110,50,-1),(-80,40,-1))
            C((-25,-30,6),(-20,-30,5),(0,0,1),lens=30) if i==5 else C((60,-60,15),(50,-60,15),(-40,20,0),lens=30)
        else:
            black((0.01,0.01,0.015)); c_=capsule(); point((0,-8,6),800,(1,0.6,0.3))
            for k in range(30): sph((random.uniform(-6,6),random.uniform(-6,6),random.uniform(-2,8)),0.15,m_('chisp',(1,0.5,0.1),0.5,0,(1,0.45,0.1),20))
            C((-8,-10,4),(-6,-10,4),(0,0,1.5),lens=26)
# ===================== TREN BALA =====================
elif t=='trenbala':
    dusk() if i in (0,8) else day(20,120); ground(-0.5,(0.3,0.35,0.2)); rails()
    tr=train(5); mv(tr,(-60,0,0),(80,0,0))
    if i==4:
        for k in range(5): 
            for x in (-6,6): cyl((-k*26+x,1.75,0.8),0.6,0.2,m_('rueda',(0.2,0.2,0.2),0.4,0.9),(math.radians(90),0,0)).parent=tr
    cams={0:((-20,-30,1),(40,-30,1.5),(0,0,2),(80,0,2)),1:((30,-12,2),(60,-12,2),(0,0,2),(80,0,2)),2:((30,-8,3),(70,-6,3),(10,0,2),(95,0,2)),3:((0,-3,8),(30,-3,8),(-200,0,0),(-170,0,0)),
          4:((-30,-6,0.6),(10,-6,0.6),(-40,0,1),(0,0,1)),5:((0,-40,20),(30,-40,20),(-20,0,0),(50,0,0)),6:((-80,-60,40),(-40,-60,40),(0,0,0),(40,0,0)),7:((60,-20,2),(60,-20,2),(-60,0,2),(80,0,2)),8:((100,-120,30),(120,-120,30),(0,0,0),(60,0,0))}
    a,b_,tg,tg2=cams[i]; C(a,b_,tg,tg2,lens=26)
# ===================== HELICOPTERO =====================
elif t=='helicoptero':
    day(25) if i not in (0,8) else dusk(); ground(0,(0.3,0.33,0.22))
    for k in range(25): box((random.uniform(-300,300),random.uniform(50,400),random.uniform(5,30)),(random.uniform(5,12),random.uniform(5,12),random.uniform(5,30)),m_('casa',(0.6,0.55,0.5),0.8))
    h_,rot=heli(); h_.location=(0,0,30)
    if i==3: h_.rotation_euler=(0,0,0); key(h_,'rotation_euler',1,(0,0,0)); key(h_,'rotation_euler',NF,(0,0,math.radians(40)))
    if i==6: mv(h_,(0,0,40),(0,0,15))
    if i==1: mv(h_,(0,0,30),(8,0,30)); key(h_,'rotation_euler',NF,(0,math.radians(-8),0))
    cams={0:((-25,-35,26),(-20,-32,28),(0,0,30)),1:((5,-30,28),(10,-30,28),(4,0,30)),2:((3,-7,34),(2,-6,34),(0,0,32.8)),3:((-30,-10,32),(-28,-14,32),(-10,0,31)),4:((4,-6,32),(3,-6,32),(0,0,31)),
          5:((-12,-14,31),(-10,-15,31),(-9,0,31.5)),6:((-30,-40,20),(-30,-40,20),(0,0,40),(0,0,15)),7:((4,-9,31),(5,-8,31),(0,0,30)),8:((-60,-80,20),(-50,-80,25),(0,0,30))}
    v_=cams[i]; C(*v_,lens=28) if len(v_)==4 else C(v_[0],v_[1],v_[2],lens=28)
# ===================== MOTOR =====================
elif t=='motor':
    black((0.01,0.01,0.012)); point((8,-12,10),8000,(1,0.85,0.65)); point((-8,-6,-2),3000,(0.4,0.6,1))
    if i==6: pass
    crank,pist=engine_block(3 if i!=7 else 6)
    if i in (2,):
        for p in pist: pass
    if i==3:
        for x in (-5.4,-1.8,1.8,5.4): sph((x,0,2.2),0.6,m_('chispaM',(1,0.8,0.4),0.5,0,(1,0.7,0.3),30))
    if i==5:
        for k in range(10): box((0,4+k*0.3,0),(6,0.05,3),m_('rad',(0.6,0.6,0.62),0.4,0.8))
    cams={0:((-14,-16,8),(-10,-17,7),(0,0,0)),1:((10,-14,4),(8,-15,5),(0,0,0)),2:((-3,-5,1),(-1.5,-5,1),(-1.8,0,0.5)),3:((-4,-4,4),(-2,-4.5,4),(-1.8,0,2)),4:((-12,-6,-3),(-12,-8,-2.5),(0,0,-3)),
          5:((-8,-4,6),(-6,-2,6),(0,5,0)),6:((0,-18,12),(4,-17,10),(0,0,0)),7:((6,-8,1),(5,-8,1),(0,0,0)),8:((-16,-14,10),(-14,-16,8),(0,0,0))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== PUENTE =====================
elif t=='puente':
    dusk() if i in (0,8) else day(15,130); ocean(0,(0.01,0.04,0.07),4,0.8); bridge()
    cams={0:((-350,-300,40),(-300,-300,50),(0,0,60)),1:((-150,-40,3),(-140,-35,4),(-150,0,110)),2:((-150,-25,120),(-120,-25,115),(-60,-12,60)),3:((0,-16,32),(30,-16,32),(100,0,40)),4:((-40,-60,35),(-20,-60,38),(0,-12,30)),
          5:((-420,-60,30),(-400,-50,30),(-390,0,10)),6:((20,-6,30),(22,-5,30),(0,0,28.5)),7:((300,-250,60),(280,-260,60),(0,0,30)),8:((0,-500,90),(60,-500,90),(0,0,50))}
    a,b_,tg=cams[i]
    if i==5: box((-400,0,0),(20,30,15),m_('ancla',(0.55,0.53,0.5),0.9))
    if i==7:
        pass
    C(a,b_,tg,lens=28)
# ===================== TUNEL =====================
elif t=='tunel':
    if i in (0,8):
        day(15) if i==0 else dusk(); ocean(0,(0.01,0.04,0.07),4,0.8); s_=ship('carga',120); mv(s_,(-20,0,-2),(10,0,-2))
        C((-150,-160,30),(-130,-160,30),(0,0,0),lens=30)
    elif i in (1,2,3,7):
        black((0.01,0.01,0.012)); tunnel(260); tb_,h_=tbm()
        point((25,-4,4),6000,(1,0.8,0.55))
        cams={1:((-30,-4,2),(-20,-4,2),(10,0,0)),2:((26,-3,2),(24,-3,1),(15,0,0)),3:((-60,2,-2),(-45,2,-2),(0,0,0)),7:((-100,0,0),(-90,0,0),(20,0,0))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=22)
    elif i==4:
        black(); tunnel(200); point((-20,0,-5),1500,(0.3,0.6,1))
        bpy.ops.mesh.primitive_plane_add(size=1,location=(-60,0,-5.8)); w=bpy.context.object; w.scale=(200,5,1); link(w,mat('aguaT',(0.05,0.15,0.2),0.05))
        C((-10,0,-3),(-30,0,-3),(-120,0,-4),lens=22)
    elif i==5:
        black(); tunnel(200)
        for k in range(3): tb=group([box((-30-k*40,0,4.6),(0.1,1.6,0.15),m_('aspaV',(0.6,0.6,0.62),0.4,0.8),(a,0,0)) for a in (0,1.05,2.1)],(-30-k*40,0,4.6)); spinner(tb,0,3)
        C((-5,0,2),(-15,0,2),(-120,0,3),lens=22)
    elif i==6:
        world_under((0,0.04,0.08),0.008,0.6); sun((10,0,30),8); seabed(-30)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=8,depth=900,location=(0,0,-40),rotation=(0,math.radians(90),0)); link(bpy.context.object,m_('tubo',(0.5,0.5,0.52),0.6))
        C((-40,-60,-10),(-20,-60,-10),(0,0,-35),lens=28)
# ===================== NUCLEAR =====================
elif t=='nuclear':
    if i in (0,1,5,8):
        dusk() if i in (0,8) else day(20); ground(0,(0.3,0.33,0.22))
        for x,y in ((0,0),(90,0)): cooling_tower(x,y)
        box((45,-90,15),(30,20,15),m_('edifN',(0.75,0.75,0.75),0.7)); cyl((-10,-100,25),15,50,m_('domo',(0.8,0.8,0.8),0.6)); sph((-10,-100,50),15,m_('domo',(0.8,0.8,0.8),0.6))
        for x in (0,90): smoke(25,25,95,True,(0.92,0.92,0.94))
        cams={0:((-200,-300,20),(-180,-290,25),(40,0,50)),1:((-50,-200,10),(-30,-200,10),(-10,-100,40)),5:((-30,-60,5),(-20,-60,5),(0,0,80)),8:((250,-300,60),(230,-300,60),(40,0,50))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
    else:
        black()
        cyl((0,0,0),6,14,m_('vasija',(0.35,0.37,0.4),0.25,1.0)); cyl((0,0,7.05),5.2,0.2,m_('nucleo',(0.1,0.5,1),0.2,0,(0.15,0.55,1),25))
        rods=[cyl((r*math.cos(k/16*6.28),r*math.sin(k/16*6.28),10),0.25,10,m_('barra',(0.6,0.6,0.62),0.2,1.0),v=12) for k in range(16) for r in [2.5+1.8*(k%2)]]
        if i==3:
            for r_ in rods: mv(r_,r_.location.copy(),(r_.location.x,r_.location.y,7))
        bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-7)); link(bpy.context.object,m_('piso',(0.08,0.08,0.09),0.5,0.3))
        point((0,0,10),40000,(0.3,0.6,1))
        if i==4: point((16,-8,6),6000,(1,0.8,0.55))
        if i==4: tb=group([box((12,0,0),(0.3,3,0.3),m_('alabe',(0.7,0.6,0.45),0.25,1.0),(a,0,0)) for a in [k*0.5 for k in range(12)]],(12,0,0)); spinner(tb,0,3)
        cams={2:((0,-30,24),(4,-20,20),(0,0,6)),3:((8,-10,14),(6,-10,13),(0,0,9)),4:((18,-10,4),(16,-10,4),(12,0,0)),6:((-20,-25,8),(-15,-25,10),(0,0,4)),7:((0,-8,16),(1,-6,14),(0,0,7))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=26)
# ===================== GRUA =====================
elif t=='grua':
    dusk() if i in (0,8) else day(22,140); ground(0,(0.35,0.33,0.3)); crane(120); site_building(100)
    for k in range(8): building(random.uniform(40,140),random.uniform(-250,250),random.uniform(80,300),random.uniform(18,28))
    if i==2: box((0,0,-3),(8,8,3),m_('zapata',(0.55,0.53,0.5),0.9))
    cams={0:((-60,-140,8),(-50,-130,10),(0,0,110)),1:((60,-120,60),(70,-110,80),(0,0,100)),2:((-12,-14,3),(-10,-14,4),(0,0,2)),3:((-6,-6,60),(-5,-5,90),(0,0,80),(0,0,110)),4:((25,-30,128),(30,-28,126),(25,0,121)),
          5:((-30,-25,118),(-28,-22,120),(-18,0,119)),6:((-25,-40,95),(-25,-40,105),(0,0,100)),7:((8,-12,124),(10,-12,124),(20,0,121)),8:((150,-200,60),(130,-210,70),(0,0,90))}
    v_=cams[i]; C(*v_,lens=28) if len(v_)==4 else C(v_[0],v_[1],v_[2],lens=28)
# ===================== MONTAÑA RUSA =====================
elif t=='montana':
    day(20,140) if i not in (0,8) else dusk(); ground(0,(0.25,0.35,0.15)); cart=coaster(25)
    cams={0:((-40,-70,10),(-30,-70,12),(0,0,30)),1:((0,-60,5),(10,-58,6),(0,0,25)),2:((-120,-20,8),(-110,-20,10),(-80,0,2)),3:((30,-40,40),(30,-40,40),(0,0,30)),4:((4,-6,2),(5,-5,2),(0,0,0.5)),
          5:((80,-20,3),(80,-18,3),(130,0,1)),6:((-10,-80,50),(10,-80,50),(0,0,25)),7:((0,-14,30),(0,-14,30),(0,0,30)),8:((-150,-150,40),(-130,-150,45),(0,0,25))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=26)
# ===================== PANAMA =====================
elif t=='panama':
    day(30,120) if i not in (0,8) else dusk(); ground(-2,(0.25,0.4,0.15))
    w=lock(2,14 if i in (3,5) else 3); s_=ship('carga',110); s_.scale=(1,0.9,1)
    key(s_,'location',1,(0,0,w.location.z-1)); key(s_,'location',NF,(0,0,(14 if i in (3,5) else 3)-1))
    if i==4:
        for y in (-20,20): 
            lo=box((40,y,21),(3,1.5,1.5),m_('mula',(0.3,0.4,0.3),0.4,0.5)); mv(lo,(40,y,21),(52,y,21))
    if i==6: box((0,0,-8),(60,4,4),m_('tuboP',(0.4,0.4,0.42),0.6,0.4))
    cams={0:((-260,-200,60),(-240,-200,70),(0,0,10)),1:((-150,-60,30),(-140,-60,32),(0,0,10)),2:((-160,-30,40),(-150,-30,42),(-150,0,8)),3:((80,-60,18),(80,-60,25),(0,0,10),(0,0,18)),4:((60,-35,24),(65,-34,24),(40,-20,21)),
          5:((-60,-80,40),(-60,-80,45),(0,0,10)),6:((-60,-40,-4),(-50,-40,-4),(0,0,-8)),7:((0,-30,70),(0,-25,70),(0,0,8)),8:((300,-200,60),(280,-200,60),(0,0,10))}
    v_=cams[i]; C(*v_,lens=28) if len(v_)==4 else C(v_[0],v_[1],v_[2],lens=28)
# ===================== FARO =====================
elif t=='faro':
    night() if i!=3 else black((0.01,0.01,0.012)); ocean(-1,(0.005,0.015,0.03),4,1.0); lh=lighthouse()
    if i==6:
        s_=ship('carga',100); s_.location=(220,120,-2)
    for k in range(80): sph((random.uniform(-2000,2000),3000,random.uniform(200,1500)),3,m_('estrella',(1,1,1),0.5,0,(1,1,1),8))
    cams={0:((-80,-140,10),(-70,-135,12),(0,0,35)),1:((-30,-40,5),(-25,-38,6),(0,0,40)),2:((-60,-100,70),(-50,-95,72),(0,0,30)),3:((5,-6,43),(4,-5,43),(0,0,42.5)),4:((-150,-200,15),(-140,-200,15),(0,0,40)),
          5:((-80,-120,40),(-80,-120,40),(100,0,40)),6:((250,60,5),(245,50,5),(0,0,40)),7:((-20,-30,46),(-15,-28,46),(0,0,42)),8:((-200,-300,30),(-180,-300,30),(0,0,30))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== ROMPEHIELOS =====================
elif t=='rompehielos':
    sky(8,180,0.5); sun((82,0,180),3,(1,0.85,0.75)); ice(); s_=ship('hielo',110); s_.location=(0,0,0)
    key(s_,'location',1,(-20,0,0)); key(s_,'location',NF,(10,0,0.4 if i==4 else 0))
    if i==4: key(s_,'rotation_euler',1,(0,0,0)); key(s_,'rotation_euler',NF,(0,math.radians(-3),0))
    if i==6:
        for k in range(40): sph((random.uniform(-40,40),random.choice((-10,10)),0.3),random.uniform(0.3,1),m_('burbH',(1,1,1),0.3))
    cams={0:((150,-120,20),(140,-110,22),(0,0,5)),1:((90,-30,4),(85,-25,5),(30,0,5)),2:((70,-12,3),(68,-10,3),(55,0,2)),3:((20,-25,3),(10,-25,3),(0,0,4)),4:((90,-50,15),(80,-50,15),(40,0,0)),
          5:((-80,-40,30),(-70,-40,30),(-20,0,10)),6:((10,-20,2),(5,-20,2),(0,0,1)),7:((150,0,5),(140,0,5),(0,0,5)),8:((0,-250,60),(30,-250,60),(0,0,5))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== TANQUE =====================
elif t=='tanque':
    dusk() if i in (0,8) else day(18,140); desert(); tk,tur=tank(); mv(tk,(-10,0,0),(10,0,0))
    if i==5:
        key(tk,'rotation_euler',1,(0,math.radians(-4),0)); key(tk,'rotation_euler',NF//2,(0,math.radians(4),0)); key(tk,'rotation_euler',NF,(0,math.radians(-4),0))
    if i==4:
        bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=0.3,radius2=1.5,depth=3,location=(0,0,0),rotation=(0,math.radians(90),0)); f=bpy.context.object; link(f,m_('fuegoT',(1,0.5,0.1),0.5,0,(1,0.5,0.1),30)); f.parent=tur; f.location=(10,0,3)
    smoke(12,10,0,True,(0.7,0.6,0.45))
    cams={0:((30,-25,2),(25,-25,2.5),(0,0,2)),1:((-20,-20,8),(-15,-20,8),(0,0,2)),2:((10,-6,3),(8,-6,3),(0,0,2)),3:((-6,-8,0.8),(-2,-8,0.8),(0,-2,0.8)),4:((20,-8,3),(20,-8,3),(10,0,3)),
          5:((10,-12,3),(14,-12,3),(10,0,3)),6:((-4,-3,4.5),(-3,-3,4.5),(0,0,3)),7:((-25,-8,2),(-25,-8,2),(0,0,1.5)),8:((60,-60,10),(55,-60,10),(0,0,2))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== PLATAFORMA =====================
elif t=='plataforma':
    dusk() if i in (0,8,7) else day(18,140)
    if i==2:
        world_under((0,0.04,0.08),0.008,0.6); sun((10,0,30),8); r_=rig(); r_.location=(0,0,-40)
        C((-60,-70,-30),(-50,-70,-28),(0,0,-50),lens=26)
    else:
        ocean(0,(0.01,0.04,0.07),5 if i!=7 else 9,1.2); r_=rig(); r_.location=(0,0,-40)
        f=cyl((32,-10,24),0.6,6,m_('flama',(1,0.5,0.1),0.5,0,(1,0.5,0.1),30))
        if i==6:
            h_,rot=heli(); h_.location=(14,14,30); mv(h_,(-40,40,40),(14,14,20))
        cams={0:((-120,-150,10),(-110,-150,15),(0,0,20)),1:((-40,-50,20),(-35,-48,30),(-6,0,40)),3:((-25,-30,8),(-22,-30,10),(0,0,8)),4:((30,-40,14),(25,-40,15),(0,0,10)),5:((40,-30,30),(38,-28,30),(14,14,14)),
              6:((60,-60,30),(60,-60,30),(14,14,15)),7:((-150,-100,5),(-140,-100,5),(0,0,10)),8:((200,-200,40),(180,-200,40),(0,0,20))}
        a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== DRON =====================
elif t=='dron':
    day(25,140) if i not in (0,8) else dusk(); ground(0,(0.3,0.4,0.2))
    for k in range(20): sph((random.uniform(-100,100),random.uniform(20,200),random.uniform(3,8)),random.uniform(3,8),m_('arbol',(0.1,0.3,0.08),0.9))
    d=drone(); d.location=(0,0,10)
    if i==7: key(d,'rotation_euler',1,(0,0,0)); key(d,'rotation_euler',NF,(0,math.radians(15),0)); mv(d,(0,0,10),(6,0,10))
    if i==5: mv(d,(2,1,10),(0,0,10))
    cams={0:((-6,-10,9),(-5,-9,10),(0,0,10)),1:((4,-6,11),(5,-5,11),(0,0,10)),2:((2,-2.5,11),(2.4,-2.2,11),(2.1,2.1,10.6)),3:((0,0,16),(0,0,16),(0,0,10)),4:((-3,-3,10),(-2.5,-3.4,10),(0,0,10)),
          5:((0,-30,30),(5,-28,30),(0,0,10)),6:((1,-2,9.4),(1.3,-1.8,9.4),(0,0,10)),7:((0,-10,10),(4,-10,10),(3,0,10)),8:((-20,-25,4),(-18,-25,5),(0,0,10))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== GLOBO =====================
elif t=='globo':
    sky(6 if i in (0,8) else 15,150,0.55); sun((84 if i in (0,8) else 75,0,150),3,(1,0.8,0.6)); ground(0,(0.3,0.38,0.2))
    gs=[balloon(k) for k in range(4)]
    for k,g in enumerate(gs): g.location=(k*45-60,k*60,40+k*12); mv(g,g.location.copy(),(g.location.x+5,g.location.y,g.location.z+8))
    for k in range(20): sph((random.uniform(-500,500),random.uniform(200,900),random.uniform(120,200)),random.uniform(30,60),m_('nube',(0.95,0.95,0.97),1.0),(1.6,1,0.5))
    cams={0:((-90,-90,20),(-85,-85,25),(-60,0,40)),1:((-60,-30,30),(-58,-28,34),(-60,0,40)),2:((-62,-3,27),(-61.5,-3,28),(-60,0,32)),3:((-80,-25,45),(-78,-24,48),(-60,0,42)),4:((-63,-2,60),(-62,-2,62),(-60,0,48)),
          5:((-66,-6,25),(-65,-6,26),(-60,0,26)),6:((-200,-200,100),(-180,-200,100),(0,60,50)),7:((-30,-50,10),(-25,-50,12),(0,50,60)),8:((100,-200,40),(80,-200,40),(0,60,50))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== SOLAR =====================
elif t=='solar':
    sky(35 if i not in (0,8) else 4,150,0.55); sun((55 if i not in (0,8) else 86,0,150),4,(1,0.92,0.8)); desert(); heliostats(9)
    cams={0:((-260,-300,30),(-240,-300,40),(0,0,100)),1:((-80,-60,4),(-70,-60,5),(0,0,135)),2:((-60,-10,5),(-58,-8,5),(-58,0,3)),3:((-40,-40,140),(-35,-38,138),(0,0,135)),4:((-20,-30,120),(-15,-28,120),(0,0,128)),
          5:((-120,-120,40),(-110,-120,45),(0,0,70)),6:((150,-150,90),(140,-150,90),(0,0,80)),7:((0,-500,400),(30,-500,400),(0,0,100)),8:((-300,-150,10),(-280,-150,10),(0,0,120))}
    a,b_,tg=cams[i]; C(a,b_,tg,lens=28)
# ===================== PORTAAVIONES =====================
elif t=='portaaviones':
    dusk() if i in (0,8) else day(18,140); ocean(0,(0.01,0.04,0.07),5,1.0); s_=ship('carrier',300); s_.location=(0,0,-2)
    j=jet(); j.location=(40,0,15.6+0.8)
    if i in (1,2): mv(j,(30,0,16.4),(140,0,22))
    if i==3: mv(j,(-140,0,30),(-60,0,16.4))
    if i==7:
        for k in range(10): jj=jet(); jj.location=(random.uniform(-120,120),random.uniform(-25,25),16.4); jj.rotation_euler=(0,0,random.uniform(0,6))
    cams={0:((-300,-260,40),(-280,-250,45),(0,0,10)),1:((10,-25,20),(30,-25,20),(60,0,16)),2:((-20,-8,17),(-10,-8,17),(100,0,18)),3:((-40,-30,18),(-40,-30,18),(-140,0,30),),4:((-160,-80,40),(-150,-80,45),(0,0,15)),
          5:((-40,-60,30),(-35,-60,32),(-30,30,25)),6:((-100,-80,-1),(-90,-80,-1),(0,0,0)),7:((-120,-120,80),(-110,-120,80),(0,0,15)),8:((250,-250,30),(230,-250,30),(0,0,10))}
    v_=cams[i]
    if i==3: C(v_[0],v_[1],(-140,0,30),(-60,0,16),lens=28)
    else: C(v_[0],v_[1],v_[2],lens=28)
linear_all()
os.makedirs(OUT,exist_ok=True)
frames=FR or range(1,NF+1)
for f in frames:
    fp=f'{OUT}/f_{f:03d}.jpg'
    if os.path.exists(fp) and os.path.getsize(fp)>1000 and os.path.exists(f'{OUT}/f_{f+1:03d}.jpg'): continue
    sc.frame_set(f); sc.render.filepath=fp
    t0=time.time(); bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
