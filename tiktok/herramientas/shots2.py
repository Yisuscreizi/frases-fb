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
NF=40; sc.frame_start=1; sc.frame_end=NF; sc.render.fps=15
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
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object; sc.camera=c; c.data.lens=lens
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

# ================= COHETE =================
if SHOT=='c_pad':
    sky(3,190,0.5); sun((87,0,190),3,(1,0.6,0.4)); ground(); tower()
    r,_=rocket(); smoke(25,18,0,True,(0.85,0.85,0.88))
    point((0,-15,8),20000,(1,0.9,0.7))
    t=target_at((0,0,28)); c=cam((-25,-70,4),30,t); key(c,'location',NF,(-18,-60,6))
elif SHOT=='c_lift':
    sky(5,190,0.5); sun((85,0,190),3,(1,0.6,0.4)); ground(); tower()
    r,fl=rocket(flame=14); key(r,'location',1,(0,0,2)); key(r,'location',NF,(0,0,22)); smoke(140,40,0,True)
    t=target_at((0,0,25)); c=cam((-40,-95,3),28,t); key(t,'location',NF,(0,0,40))
elif SHOT=='c_cut':
    black((0.005,0.008,0.015)); sun((40,0,30),3)
    MG=bpy.data.materials.new('vid'); MG.use_nodes=True; pb=MG.node_tree.nodes['Principled BSDF']; pb.inputs['Base Color'].default_value=(0.6,0.8,1,1); pb.inputs['Alpha'].default_value=0.12
    pb.inputs['Emission Color'].default_value=(0.3,0.6,1,1); pb.inputs['Emission Strength'].default_value=0.3
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.8,depth=50,location=(0,0,25)); link(bpy.context.object,MG)
    for z0,h,col in ((4,18,(1,0.45,0.05)),(25,10,(0.1,0.5,1))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.6,depth=1,location=(0,0,z0)); tk=bpy.context.object
        tk.data.transform(__import__('mathutils').Matrix.Translation((0,0,0.5))); link(tk,mat('tk',col,0.2,0,col,3))
        key(tk,'scale',1,(1,1,0.1)); key(tk,'scale',NF,(1,1,h))
    point((6,-6,20),3000,(0.6,0.8,1))
    t=target_at((0,0,20)); c=cam((14,-38,22),35,t); key(c,'location',NF,(-14,-38,24))
elif SHOT=='c_engine':
    black((0.01,0.01,0.015)); r,fl=rocket(flame=10)
    point((5,-6,2),4000,(0.6,0.7,1))
    t=target_at((0,0,-2)); c=cam((7,-10,-6),24,t); key(c,'location',NF,(-7,-10,-5))
elif SHOT=='c_climb':
    sky(8,200,0.6); sun((80,0,200),4,(1,0.75,0.55))
    r,fl=rocket(flame=22); key(r,'location',1,(0,0,0)); key(r,'location',NF,(0,0,30))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=2.5,depth=400,location=(0,0,-200)); tr=bpy.context.object; link(tr,mat('estela',(0.9,0.88,0.85),1.0))
    t=target_at((0,0,10)); c=cam((30,-40,-15),30,t); key(t,'location',NF,(0,0,38)); key(c,'location',NF,(30,-40,12))
elif SHOT=='c_stage':
    black((0,0,0.005)); sun((10,0,60),4); earth(R=600,c=(0,300,-560))
    up,fl=rocket(flame=6,short=True); lo,_=rocket(short=True)
    key(up,'location',1,(0,0,32)); key(up,'location',NF,(0,0,46)); key(lo,'location',1,(0,0,0)); key(lo,'location',NF,(2,0,-12))
    key(lo,'rotation_euler',1,(0,0,0)); key(lo,'rotation_euler',NF,(math.radians(10),math.radians(6),0))
    t=target_at((0,0,30)); c=cam((40,-60,40),35,t)
elif SHOT=='c_space':
    black(); sun((60,0,40),5); earth(R=600,c=(0,0,-640))
    r,fl=rocket(flame=8,short=True); r.rotation_euler=(0,math.radians(80),0)
    key(r,'location',1,(-20,0,10)); key(r,'location',NF,(20,0,12))
    t=target_at((0,0,6)); c=cam((10,-70,20),30,t)
elif SHOT=='c_orbit':
    black(); sun((40,0,-30),6); e=earth(R=600,c=(0,0,0))
    key(e,'rotation_euler',1,(0,0,0)); key(e,'rotation_euler',NF,(0,0,math.radians(6)))
    r,fl=rocket(flame=4,short=True); r.scale=(0.02,0.02,0.02); r.location=(0,-640,60); r.rotation_euler=(0,math.radians(90),0)
    t=target_at((0,-600,0)); c=cam((300,-1500,500),35,t); key(c,'location',NF,(200,-1450,420))
elif SHOT=='c_gimbal':
    black((0.01,0.012,0.02)); r,fl=rocket(flame=12)
    for k,o in enumerate([o for o in bpy.data.objects if o.name.startswith('Cone')][:9]):
        pass
    key(r,'rotation_euler',1,(0,math.radians(-4),0)); key(r,'rotation_euler',NF//2,(0,math.radians(4),0)); key(r,'rotation_euler',NF,(0,math.radians(-4),0))
    point((6,-8,6),5000,(0.7,0.8,1))
    t=target_at((0,0,0)); c=cam((0,-24,-4),28,t)
elif SHOT=='c_land':
    sky(2,170,0.45); sun((88,0,170),2,(1,0.55,0.35)); ground(0,(0.2,0.2,0.21))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=14,depth=0.3,location=(0,0,0.15)); link(bpy.context.object,mat('pad',(0.35,0.35,0.36),0.7))
    r,fl=rocket(flame=8,legs=True,short=True); key(r,'location',1,(0,0,30)); key(r,'location',NF,(0,0,3))
    smoke(30,20,0,True,(0.6,0.55,0.5))
    t=target_at((0,0,12)); c=cam((-35,-70,6),30,t); key(t,'location',NF,(0,0,8))
elif SHOT=='c_end':
    sky(2,200,0.5); sun((88,0,200),3,(1,0.55,0.4)); ground(); tower(); r,_=rocket()
    t=target_at((0,0,30)); c=cam((20,-30,1),18,t); key(c,'location',NF,(26,-26,1))
# ================= ELEVADOR =================
elif SHOT=='e_tower':
    sky(1,200,0.35); sun((89,0,200),1.5,(1,0.55,0.35)); ground(0,(0.08,0.08,0.09)); building(420,0,0,34)
    for k in range(10): building(random.uniform(60,200),random.uniform(-140,140),random.uniform(40,200),random.uniform(18,30))
    t=target_at((0,0,300)); c=cam((-40,-80,3),20,t); key(c,'location',NF,(-30,-70,3))
elif SHOT=='e_shaft':
    black(); shaft(); cr=car(0); key(cr,'location',1,(0,0,-20)); key(cr,'location',NF,(0,0,40))
    c=cam((0,-1,-60),20); c.rotation_euler=(0,0,0); key(c,'location',NF,(0,-1,-30))
elif SHOT=='e_cables':
    black(); shaft(); cr=car(0); key(cr,'location',1,(0,0,-8)); key(cr,'location',NF,(0,0,4))
    t=target_at((0,0,6)); c=cam((3,-4,3),22,t); key(t,'location',NF,(0,0,9))
elif SHOT=='e_counter':
    black(); shaft(); cr=car(0); key(cr,'location',1,(0,0,-15)); key(cr,'location',NF,(0,0,15))
    bpy.ops.mesh.primitive_cube_add(location=(4.2,1,0)); cw=bpy.context.object; cw.scale=(0.7,1.4,2.5); link(cw,MCW)
    key(cw,'location',1,(4.2,1,15)); key(cw,'location',NF,(4.2,1,-15))
    t=target_at((2,0,0)); c=cam((6,-14,0),20,t)
elif SHOT=='e_balance':
    black((0.01,0.01,0.012)); 
    sheave((0,0,40),3,1.2)
    bpy.ops.mesh.primitive_cube_add(location=(-3,0,10)); cb=bpy.context.object; cb.scale=(2,2,2.5); link(cb,MC)
    bpy.ops.mesh.primitive_cube_add(location=(3,0,22)); cw=bpy.context.object; cw.scale=(1,1.2,3); link(cw,MCW)
    for o,x in ((cb,-3),(cw,3)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=0.12,depth=40,location=(x,0,30)); k=bpy.context.object; link(k,MK)
    key(cb,'location',1,(-3,0,8)); key(cb,'location',NF,(-3,0,20)); key(cw,'location',1,(3,0,24)); key(cw,'location',NF,(3,0,12))
    point((10,-14,30),6000,(1,0.85,0.65)); point((-10,-10,10),3000,(0.5,0.7,1))
    t=target_at((0,0,24)); c=cam((0,-58,24),30,t); key(c,'location',NF,(8,-55,26))
elif SHOT=='e_motor':
    black((0.01,0.008,0.006)); ground(0,(0.15,0.15,0.16),200)
    s=sheave((0,0,4),3.5,2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=2.6,depth=5,location=(-4,0,4),rotation=(0,math.radians(90),0)); link(bpy.context.object,mat('motor',(0.05,0.25,0.12),0.4,0.6))
    for y in (-0.6,-0.2,0.2,0.6):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=0.08,depth=8,location=(0.3,y+3.5*0,0.5)); link(bpy.context.object,MK)
    point((6,-8,10),4000,(1,0.8,0.55)); point((-6,-6,8),1500,(0.4,0.6,1))
    t=target_at((-1,0,4)); c=cam((10,-14,8),26,t); key(c,'location',NF,(6,-16,7))
elif SHOT=='e_pulley':
    black((0.01,0.008,0.006)); s=sheave((0,0,0),3.5,2.5)
    point((5,-6,4),3000,(1,0.8,0.55))
    t=target_at((0,0,0)); c=cam((4,-6,2),24,t)
elif SHOT=='e_fast':
    black(); shaft(); cr=car(0); key(cr,'location',1,(0,0,-60)); key(cr,'location',NF,(0,0,120))
    c=cam((0,-1,-80),16); c.rotation_euler=(0,0,0)
elif SHOT=='e_brakes':
    black(); shaft(); cr=car(0); key(cr,'location',1,(0,0,10)); key(cr,'location',NF//2,(0,0,0)); key(cr,'location',NF,(0,0,-0.6))
    MS2=mat('chispa',(1,0.7,0.2),0.5,0,(1,0.6,0.15),60)
    for k in range(40):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=0.05,location=(random.choice((-2.4,2.4)),random.uniform(-0.5,0.5),-1.5)); sp=bpy.context.object; link(sp,MS2)
        f0=random.randint(NF//2-5,NF-5); key(sp,'scale',1,(0,0,0)); key(sp,'scale',f0,(0,0,0)); key(sp,'scale',f0+1,(1,1,1))
        key(sp,'location',f0,sp.location.copy()); key(sp,'location',NF,(sp.location.x*random.uniform(1,2),random.uniform(-3,-1),-1.5-random.uniform(1,4)))
    t=target_at((0,0,-1.5)); c=cam((5,-8,-3),22,t)
elif SHOT=='e_city':
    sky(-1,200,0.25); ground(0,(0.05,0.05,0.06)); building(420,0,0,34)
    for k in range(10): building(random.uniform(60,200),random.uniform(-140,140),random.uniform(40,200),random.uniform(18,30))
    t=target_at((0,0,100)); c=cam((90,-160,30),30,t); key(t,'location',NF,(0,0,380)); key(c,'location',NF,(90,-160,260))
elif SHOT=='e_lobby':
    black((0.02,0.02,0.025)); ground(0,(0.6,0.58,0.55),200)
    bpy.ops.mesh.primitive_cube_add(location=(0,4,5)); wl=bpy.context.object; wl.scale=(30,0.3,5); link(wl,mat('marmol',(0.35,0.3,0.25),0.2,0.2))
    for x in range(-15,16,6):
        bpy.ops.mesh.primitive_cube_add(location=(x,3.65,2.3)); d=bpy.context.object; d.scale=(1.5,0.05,2.3); link(d,mat('puerta',(0.8,0.75,0.6),0.15,1.0))
        bpy.ops.mesh.primitive_cube_add(location=(x,3.6,5.2)); i=bpy.context.object; i.scale=(0.6,0.02,0.2); link(i,mat('ind',(1,0.3,0.1),0.5,0,(1,0.35,0.1),15))
        point((x,1,8),300,(1,0.85,0.65))
    c=cam((-14,-12,2.2),24); t=target_at((0,3,2.5)); tc=c.constraints.new('TRACK_TO'); tc.target=t; key(c,'location',NF,(12,-12,2.2))
elif SHOT=='e_city_old':
    sky(-2,200,0.2); ground(0,(0.05,0.05,0.06)); building(500,0,0,36)
    for k in range(14): building(random.uniform(80,260),random.uniform(-200,200),random.uniform(-150,250),random.uniform(18,34))
    t=target_at((0,0,0)); c=cam((10,-60,40),24,t); key(c,'location',NF,(10,-60,380)); key(t,'location',1,(0,0,60)); key(t,'location',NF,(0,0,420))
linear_all()
os.makedirs(OUT,exist_ok=True)
frames=FR or range(1,NF+1)
for f in frames:
    if os.path.exists(f'{OUT}/f_{f:03d}.jpg') and os.path.getsize(f'{OUT}/f_{f:03d}.jpg')>1000 and f<max(frames)-0: 
        if os.path.exists(f'{OUT}/f_{f+1:03d}.jpg'): continue
    sc.frame_set(f); sc.render.filepath=f'{OUT}/f_{f:03d}.jpg'
    t0=time.time(); bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
