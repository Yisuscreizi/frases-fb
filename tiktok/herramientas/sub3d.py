import bpy, math, time, sys, os
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
SHOT=args[0]; OUT=args[1]; FR=[int(x) for x in args[2].split(',')] if len(args)>2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8
sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.volume_bounces=0
sc.render.resolution_x=540; sc.render.resolution_y=960
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92
NF=50; sc.frame_start=1; sc.frame_end=NF; sc.render.fps=15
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

if SHOT=='glide':   # submarino deslizándose bajo el agua, rayos de sol
    world_under((0,0.03,0.06),0.009,0.5); sun((15,5,30),9,(0.85,1,1))
    root,prop,h=submarine(); spin(prop); root.rotation_euler=(0,0,math.radians(-30))
    key(root,'location',1,(-25,0,0)); key(root,'location',NF,(20,-10,0))
    t=target_at((10,0,0)); c=cam((50,-85,-22),30,t); key(c,'location',NF,(62,-80,-14))
    seabed(-70)
elif SHOT=='hull':  # acercamiento al casco, presión
    world_under((0,0.02,0.04),0.02,0.3); sun((10,0,30),3)
    root,prop,h=submarine()
    t=target_at((10,0,2)); c=cam((10,-40,-6),28,t); key(c,'location',1,(18,-40,-8)); key(c,'location',NF,(8,-12,-3))
elif SHOT=='dive':  # se hunde inclinado
    world_under((0,0.03,0.06),0.016,0.5); sun((15,0,40),5)
    root,prop,h=submarine(); spin(prop)
    key(root,'rotation_euler',1,(0,math.radians(5),0)); key(root,'rotation_euler',NF,(0,math.radians(22),0))
    key(root,'location',1,(0,0,0)); key(root,'location',NF,(25,0,-30))
    t=target_at((5,0,-10)); c=cam((-120,-70,20),38,t); key(c,'location',NF,(-90,-60,0))
elif SHOT=='prop':  # hélice girando
    world_under((0,0.03,0.05),0.01,0.4); sun((30,0,10),5)
    root,prop,h=submarine(); spin(prop,4)
    t=target_at((-58,0,0)); c=cam((-75,-22,6),35,t); key(c,'location',1,(-78,-26,8)); key(c,'location',NF,(-72,-16,3))
elif SHOT=='abyss': # se pierde en la oscuridad
    world_under((0,0.03,0.06),0.012,0.5); sun((10,0,20),6)
    root,prop,h=submarine(); spin(prop)
    key(root,'location',1,(0,0,0)); key(root,'location',NF,(90,0,-15))
    t=target_at((0,0,0)); c=cam((-150,-30,10),45,t); key(t,'location',NF,(70,0,-12))
elif SHOT=='sonar': # desde abajo: barco arriba
    world_under((0,0.04,0.08),0.01,0.6); sun((0,0,0),6)
    root,prop,h=submarine()
    bpy.ops.mesh.primitive_cube_add(location=(0,0,120)); sh=bpy.context.object; sh.scale=(45,7,3); link(sh,mat('barco',(0.02,0.02,0.02),0.6))
    bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,124)); sf=bpy.context.object
    w=sf.modifiers.new('o','OCEAN'); w.size=2; w.spatial_size=80; w.resolution=10; w.repeat_x=10; w.repeat_y=10
    sf.scale=(1,1,1); link(sf,mat('sup',(0.6,0.85,1),0.05,0,(0.5,0.8,1),1.2))
    key(sh,'location',1,(-40,30,120)); key(sh,'location',NF,(30,20,120))
    t=target_at((0,0,60)); c=cam((-60,-90,-30),24,t)
elif SHOT=='surface': # superficie al atardecer con olas
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
    sky=nt.nodes.new('ShaderNodeTexSky')
    try: sky.sky_type='NISHITA'
    except: pass
    try: sky.sun_elevation=math.radians(3); sky.sun_rotation=math.radians(160)
    except: pass
    nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=0.5
    l=sun((87,0,160),3,(1,0.6,0.4))
    root,prop,h=submarine(); root.location=(0,0,-2.5)
    bpy.ops.mesh.primitive_plane_add(size=1); sf=bpy.context.object
    w2=sf.modifiers.new('o','OCEAN'); w2.size=4; w2.spatial_size=120; w2.resolution=14; w2.repeat_x=12; w2.repeat_y=12; w2.choppiness=1.2; w2.wave_scale=1.4
    link(sf,mat('agua',(0.004,0.015,0.03),0.05))
    w2.time=1; sf.modifiers['o'].keyframe_insert('time',frame=1); w2.time=5; sf.modifiers['o'].keyframe_insert('time',frame=NF)
    key(root,'location',1,(-10,0,-2.5)); key(root,'location',NF,(12,0,-2.5))
    t=target_at((0,0,0)); c=cam((-140,-150,55),45,t); key(c,'location',NF,(-100,-150,40))
elif SHOT=='rise':  # sube de golpe soltando burbujas
    world_under((0,0.04,0.08),0.008,0.6); sun((10,0,30),9)
    root,prop,h=submarine(); spin(prop)
    key(root,'rotation_euler',1,(0,math.radians(-18),0)); key(root,'rotation_euler',NF,(0,math.radians(-26),0))
    key(root,'location',1,(0,0,-25)); key(root,'location',NF,(20,0,10))
    t=target_at((0,0,-5)); c=cam((35,-75,-35),28,t); key(t,'location',NF,(15,0,8))
elif SHOT=='tanks': # corte: tanques llenándose
    world_under((0,0.02,0.04),0.004,0.4); sun((40,0,30),5)
    MG=bpy.data.materials.new('vidrio'); MG.use_nodes=True; n=MG.node_tree; pb=n.nodes['Principled BSDF']
    pb.inputs['Base Color'].default_value=(0.3,0.7,0.9,1); pb.inputs['Alpha'].default_value=0.12; pb.inputs['Emission Color'].default_value=(0.2,0.6,0.9,1); pb.inputs['Emission Strength'].default_value=0.15
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1); hh=bpy.context.object; hh.scale=(60,4.6,4.6); smooth(hh); link(hh,MG)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=3.4,depth=70,rotation=(0,math.radians(90),0)); ph=bpy.context.object; link(ph,mat('acero',(0.4,0.42,0.45),0.3,0.9))
    MW=mat('aguat',(0.05,0.4,0.9),0.1,0,(0.05,0.45,1),2.5)
    for x0 in (44,-44):
        bpy.ops.mesh.primitive_cube_add(location=(x0,0,-3.6)); w=bpy.context.object; w.scale=(9,2.6,0.3)
        w.data.transform(__import__('mathutils').Matrix.Translation((0,0,1))); link(w,MW)
        key(w,'scale',1,(9,2.6,0.2)); key(w,'scale',NF,(9,2.6,3.4))
        bpy.ops.mesh.primitive_cube_add(location=(x0,0,0)); fr=bpy.context.object; fr.scale=(9.2,2.8,3.7); link(fr,MG)
    t=target_at((40,0,-1)); c=cam((30,-34,9),26,t); key(c,'location',NF,(36,-28,6))
elif SHOT=='reactor': # núcleo brillando
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=6,depth=14,location=(0,0,0)); v=bpy.context.object; link(v,mat('vasija',(0.35,0.37,0.4),0.25,1.0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=5.2,depth=0.2,location=(0,0,7.05)); g=bpy.context.object; link(g,mat('nucleo',(0.1,0.5,1),0.2,0,(0.15,0.55,1),25))
    for k in range(16):
        a=k/16*2*math.pi; r=2.5+1.8*(k%2)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=0.25,depth=10,location=(r*math.cos(a),r*math.sin(a),10)); link(bpy.context.object,mat('barra',(0.6,0.6,0.62),0.2,1.0))
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-7)); link(bpy.context.object,mat('piso',(0.08,0.08,0.09),0.5,0.3))
    l=bpy.data.lights.new('p','POINT'); l.energy=40000; l.color=(0.3,0.6,1); lo=bpy.data.objects.new('p',l); sc.collection.objects.link(lo); lo.location=(0,0,10)
    t=target_at((0,0,6)); c=cam((0,-30,24),28,t); key(c,'location',NF,(4,-20,20))
elif SHOT=='turbine': # turbina girando
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.005,0,1)
    bpy.ops.object.empty_add(); rot=bpy.context.object
    MT=mat('alabe',(0.7,0.6,0.45),0.25,1.0)
    for ring,(x,r) in enumerate(((0,5),(3,6),(6,7))):
        for k in range(28):
            a=k/28*2*math.pi
            bpy.ops.mesh.primitive_cube_add(location=(x,(r/2+1)*math.cos(a),(r/2+1)*math.sin(a))); b=bpy.context.object
            b.scale=(0.6,0.08,r/2); b.rotation_euler=(a-math.pi/2,0,math.radians(30)); link(b,MT); b.parent=rot
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1.2,depth=20,rotation=(0,math.radians(90),0),location=(3,0,0)); sh=bpy.context.object; link(sh,MT); sh.parent=rot
    key(rot,'rotation_euler',1,(0,0,0)); key(rot,'rotation_euler',NF,(math.radians(300),0,0))
    for pos,col in (((10,-12,8),(1,0.55,0.25)),((-6,-10,-6),(0.3,0.5,1))):
        l=bpy.data.lights.new('p','POINT'); l.energy=12000; l.color=col; lo=bpy.data.objects.new('p',l); sc.collection.objects.link(lo); lo.location=pos
    t=target_at((3,0,0)); c=cam((-14,-16,6),30,t); key(c,'location',NF,(-10,-14,4))
elif SHOT=='inside': # pasillo con luz roja
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
    MW2=mat('pared',(0.18,0.19,0.2),0.45,0.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=2.2,depth=80,rotation=(math.radians(90),0,0)); tu=bpy.context.object
    tu.data.flip_normals() if hasattr(tu.data,'flip_normals') else None; link(tu,MW2)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-1.6)); fl=bpy.context.object; fl.scale=(2.4,80,1); link(fl,mat('rejilla',(0.12,0.12,0.12),0.6,0.8))
    MR=mat('luzroja',(1,0.05,0.02),0.5,0,(1,0.08,0.03),6)
    for y in range(-38,40,6):
        bpy.ops.mesh.primitive_cube_add(location=(0,y,1.95)); lb=bpy.context.object; lb.scale=(0.5,0.6,0.05); link(lb,MR)
        l=bpy.data.lights.new('p','POINT'); l.energy=18; l.color=(1,0.12,0.05); lo=bpy.data.objects.new('p',l); sc.collection.objects.link(lo); lo.location=(0,y,1.5)
        for sx in (-1.6,1.6):
            bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=0.12,depth=6,location=(sx,y,0.8),rotation=(math.radians(90),0,0)); link(bpy.context.object,mat('tubo',(0.5,0.45,0.3),0.3,1.0))
    c=cam((0,-36,0.3),18); c.rotation_euler=(math.radians(90),0,0); key(c,'location',NF,(0,-26,0.3))
elif SHOT=='below': # desde abajo, silueta contra la superficie
    world_under((0,0.025,0.05),0.011,0.5); sun((8,0,0),9)
    root,prop,h=submarine(); spin(prop)
    key(root,'location',1,(-30,0,0)); key(root,'location',NF,(25,0,0))
    t=target_at((0,0,10)); c=cam((10,-30,-70),24,t); key(c,'location',NF,(0,-25,-65))
linear_all()
os.makedirs(OUT,exist_ok=True)
frames=FR or range(1,NF+1)
for f in frames:
    if os.path.exists(f'{OUT}/f_{f:03d}.jpg') and os.path.getsize(f'{OUT}/f_{f:03d}.jpg')>1000 and f<max(frames)-0: 
        if os.path.exists(f'{OUT}/f_{f+1:03d}.jpg'): continue
    sc.frame_set(f); sc.render.filepath=f'{OUT}/f_{f:03d}.jpg'
    t0=time.time(); bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t0,1),flush=True)
