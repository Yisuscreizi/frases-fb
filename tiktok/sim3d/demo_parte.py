
# ================= DEMO realista: caza volando bajo sobre el mar =================
random.seed(21)
r_cielo_fisico(fuerza=1.0)
r_neblina(0.00003, (0.85, 0.82, 0.78), centro=(4000, 0, 0), tam=(30000, 30000, 4000))
mar, mar_mod = r_oceano((-600, 300, 0), tam=500, escala_ola=1.4, picos=1.6, rep=8)
# costa con ciudad (torres de vidrio)
mVid = M('vidrioT', (0.2, 0.3, 0.38), 0.06, 0.9); mCon = M('concT', (0.75, 0.73, 0.7), 0.6); mArena = M('arena', (0.75, 0.68, 0.52), 0.9)
prim(bpy.ops.mesh.primitive_cube_add, mArena, None, (3000, 1400, 1), sca=(9000, 600, 6), size=1, sm=False)
prim(bpy.ops.mesh.primitive_cube_add, M('pasto2', (0.18, 0.3, 0.1), 0.9), None, (3000, 2200, 3), sca=(9000, 1200, 6), size=1, sm=False)
for i in range(70):
    x = random.uniform(-1500, 7000); y = random.uniform(1500, 2400); h = random.uniform(40, 260) * (1.6 if 1500 < x < 3500 else 1)
    w_ = random.uniform(25, 55)
    prim(bpy.ops.mesh.primitive_cube_add, random.choice([mVid, mVid, mCon]), None, (x, y, h / 2), sca=(w_, w_ * random.uniform(0.7, 1.3), h), size=1, sm=False)
for i in range(120):
    x = random.uniform(-1500, 7000); y = random.uniform(1150, 1600)
    prim(bpy.ops.mesh.primitive_ico_sphere_add, M('palma', (0.08, 0.25, 0.06), 0.8) if i == 0 else bpy.data.materials['palma'], None, (x, y, 9), subdivisions=2, radius=random.uniform(3, 5))
r_nubes_vol((3000, 2500, 900), (16000, 9000, 500), dens=0.08, escala=2.2, cobertura=0.56)
# caza (procedural, con más detalle)
jet = nuevo_grupo('JET')
mGris = M('gris_jet', (0.3, 0.33, 0.36), 0.42, 0.3, coat=0.3); mOsc = M('gris_osc', (0.2, 0.21, 0.23), 0.4, 0.4)
mCab = M('cabina', (0.25, 0.2, 0.08), 0.03, 0.9); mTob = M('tobera', (0.15, 0.13, 0.12), 0.35, 0.9)
def mat_llama():
    m, nt, out = nodes_mat('postq')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.4
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; link(nt, lw.outputs['Facing'], inv.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, 0.5, 0.2, 1); em.inputs[1].default_value = 25
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; link(nt, inv.outputs[0], pw.inputs[0])
    link(nt, pw.outputs[0], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, em.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
mFuego = mat_llama()
prim(bpy.ops.mesh.primitive_cylinder_add, mGris, jet, (0, 0, 0), (0, math.pi / 2, 0), sca=(0.9, 1.0, 1), vertices=48, radius=0.75, depth=11)
prim(bpy.ops.mesh.primitive_cone_add, mGris, jet, (7.6, 0, 0), (0, math.pi / 2, 0), vertices=48, radius1=0.75, radius2=0.05, depth=4.2)
prim(bpy.ops.mesh.primitive_uv_sphere_add, mCab, jet, (4.1, 0, 0.62), sca=(1.9, 0.48, 0.42), segments=32, ring_count=16, radius=1)
def placa(mat, verts, esp=0.12):
    me = bpy.data.meshes.new('placa'); me.from_pydata(verts, [], [list(range(len(verts)))]); me.update()
    o = bpy.data.objects.new('placa', me); sc.collection.objects.link(o); o.parent = jet; o.data.materials.append(mat)
    s_ = o.modifiers.new('s', 'SOLIDIFY'); s_.thickness = esp; s_.offset = 0
    return o
placa(mGris, [(2.6, 0.6, -0.2), (-3.6, 5.6, -0.25), (-4.8, 5.6, -0.25), (-4.6, 0.6, -0.2)])
placa(mGris, [(2.6, -0.6, -0.2), (-4.6, -0.6, -0.2), (-4.8, -5.6, -0.25), (-3.6, -5.6, -0.25)])
placa(mGris, [(-4.2, 0.6, -0.1), (-6.4, 2.6, -0.1), (-6.9, 2.6, -0.1), (-6.9, 0.6, -0.1)])
placa(mGris, [(-4.2, -0.6, -0.1), (-6.9, -0.6, -0.1), (-6.9, -2.6, -0.1), (-6.4, -2.6, -0.1)])
for y in (0.55, -0.55):
    t_ = placa(mOsc, [(-3.8, y, 0.5), (-6.6, y * 1.5, 3.0), (-7.3, y * 1.5, 3.0), (-7.0, y, 0.5)], 0.1)
    t_.rotation_euler = (0.25 if y > 0 else -0.25, 0, 0)
    prim(bpy.ops.mesh.primitive_cylinder_add, mTob, jet, (-6.4, y * 0.75, -0.05), (0, math.pi / 2, 0), vertices=32, radius=0.42, depth=1.2)
    f_ = prim(bpy.ops.mesh.primitive_cone_add, mFuego, jet, (-8.3, y * 0.75, -0.05), (0, -math.pi / 2, 0), vertices=24, radius1=0.38, radius2=0.05, depth=2.6)
    f_.visible_shadow = False
for y in (1.0, -1.0):
    prim(bpy.ops.mesh.primitive_cube_add, mOsc, jet, (1.4, y, -0.35), sca=(3.2, 0.5, 0.45), size=1)
jet.scale = (1, 1, 1)
r_detalle_geom([o for o in jet.children_recursive if o.type == 'MESH'], 0.01)
r_pbr()
nt = mGris.node_tree; b_ = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.2; br.inputs['Mortar Size'].default_value = 0.008
tcj = nt.nodes.new('ShaderNodeTexCoord'); link(nt, tcj.outputs['Object'], br.inputs['Vector'])
br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.92, 0.92, 0.92, 1); br.inputs['Mortar'].default_value = (0.35, 0.35, 0.35, 1)
mxj = nt.nodes.new('ShaderNodeMix'); mxj.data_type = 'RGBA'; mxj.blend_type = 'MULTIPLY'; mxj.inputs['Factor'].default_value = 1
src = b_.inputs['Base Color'].links[0].from_socket if b_.inputs['Base Color'].is_linked else None
if src: link(nt, src, mxj.inputs[6])
else: mxj.inputs[6].default_value = (0.3, 0.33, 0.36, 1)
link(nt, br.outputs['Color'], mxj.inputs[7]); link(nt, mxj.outputs[2], b_.inputs['Base Color'])
# animación: vuela a lo largo de la costa, 250 m/s, a 25 m sobre el agua, con banqueo
V = 250.0
for f in range(1, NF + 1):
    t = f / FPS
    x = -1800 + V * t; y = 700 + 120 * math.sin(t * 0.35); z = 28 + 6 * math.sin(t * 0.7)
    roll = 0.5 * math.sin(t * 0.35 + 1.2); pitch = 0.03 * math.sin(t * 0.7)
    jet.location = (x, y, z); jet.rotation_euler = (roll, pitch, 0.12 * math.cos(t * 0.35))
    jet.keyframe_insert('location', frame=f); jet.keyframe_insert('rotation_euler', frame=f)
    k = ss(t / (NF / FPS))
    off = Vector((lerp(-26, -10, k), lerp(-16, 16, k), lerp(5, 3.5, k)))
    camara(f, Vector((x, y, z)) + off, Vector((x + 6, y, z)))
    luz(f, 78, 160, 4.5, (1, 0.9, 0.78)); cielo(f, 0, 1.0)
mar.visible_shadow = True
r_camara_cine(jet, f_stop=4.0, temblor=0.18)
cam.lens = 30
finalizar()
