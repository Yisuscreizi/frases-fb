# Escena 3D "¿Qué es lo más rápido?" — se renderiza en la PC (Eevee + RTX).
# Uso: blender -b -P rapido_escena.py -- params.json salida [test frames res]
import bpy, math, json, sys, random
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
R = 6371000 * 0.1
# ---------- materiales ----------
def nodes_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out

def principled(name, col, rough=0.5, metal=0.0, emis=None, ems=0.0, coat=0.0):
    m, nt, out = nodes_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = ems
    nt.links.new(b.outputs[0], out.inputs[0])
    return m

def link(nt, a, b): nt.links.new(a, b)

def rampa(cr, pts):
    e = cr.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position = pts[0][0]; e[0].color = (*pts[0][1], 1)
    for p, c in pts[1:]:
        el = e.new(p); el.color = (*c, 1)

# Terreno: campos verdes con manchas, caminos, variación
def mat_terreno():
    m, nt, out = nodes_mat('terreno')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.004, 0.004, 0.004)
    link(nt, tc.outputs['Object'], mp.inputs[0])
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 3; n1.inputs['Detail'].default_value = 10
    link(nt, mp.outputs[0], n1.inputs['Vector'])
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 40
    link(nt, mp.outputs[0], vor.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    rampa(cr, [(0.3, (0.10, 0.20, 0.05)), (0.5, (0.16, 0.28, 0.07)), (0.7, (0.32, 0.36, 0.12))])
    link(nt, n1.outputs['Fac'], cr.inputs[0])
    cr2 = nt.nodes.new('ShaderNodeValToRGB')
    cr2.color_ramp.elements[0].color = (0.55, 0.45, 0.28, 1)
    cr2.color_ramp.elements[1].color = (0.12, 0.25, 0.06, 1)
    link(nt, vor.outputs['Color'], cr2.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['Factor'].default_value = 0.35
    link(nt, cr.outputs[0], mix.inputs[6]); link(nt, cr2.outputs[0], mix.inputs[7])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.95
    link(nt, mix.outputs[2], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.3
    link(nt, n1.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
    return m

# Montaña: roca + nieve según altura y pendiente
def mat_montana(snow_z):
    m, nt, out = nodes_mat('montana')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, geo.outputs['Position'], sep.inputs[0])
    sepn = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, geo.outputs['Normal'], sepn.inputs[0])
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 0.02; noise.inputs['Detail'].default_value = 12
    link(nt, geo.outputs['Position'], noise.inputs['Vector'])
    # altura normalizada + ruido
    mz = nt.nodes.new('ShaderNodeMath'); mz.operation = 'DIVIDE'; mz.inputs[1].default_value = snow_z
    link(nt, sep.outputs[2], mz.inputs[0])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MULTIPLY'; mn.inputs[1].default_value = 0.22
    link(nt, noise.outputs['Fac'], mn.inputs[0])
    link(nt, mz.outputs[0], add.inputs[0]); link(nt, mn.outputs[0], add.inputs[1])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'
    link(nt, add.outputs[0], mul2.inputs[0]); link(nt, sepn.outputs[2], mul2.inputs[1])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    rampa(cr, [(0.06, (0.09, 0.19, 0.04)), (0.14, (0.18, 0.22, 0.08)), (0.26, (0.17, 0.14, 0.11)), (0.70, (0.26, 0.24, 0.23)), (0.80, (0.93, 0.95, 0.99))])
    link(nt, mul2.outputs[0], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8
    link(nt, cr.outputs[0], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.3; n2.inputs['Detail'].default_value = 8
    link(nt, geo.outputs['Position'], n2.inputs['Vector'])
    link(nt, n2.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
    return m

# Planeta: océano + continentes
def mat_tierra():
    m, nt, out = nodes_mat('tierra')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/R,)*3
    link(nt, tc.outputs['Object'], mp.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.0; n.inputs['Detail'].default_value = 14; n.inputs['Roughness'].default_value = 0.62
    link(nt, mp.outputs[0], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    e = cr.color_ramp.elements
    rampa(cr, [(0.50, (0.005, 0.03, 0.12)), (0.53, (0.10, 0.20, 0.06)), (0.66, (0.30, 0.28, 0.16))])
    sepz = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, mp.outputs[0], sepz.inputs[0])
    msk = nt.nodes.new('ShaderNodeMapRange'); msk.inputs[1].default_value = 0.985; msk.inputs[2].default_value = 0.9995
    msk.inputs[3].default_value = 0.0; msk.inputs[4].default_value = 0.07
    link(nt, sepz.outputs[2], msk.inputs[0])
    addm = nt.nodes.new('ShaderNodeMath'); addm.operation = 'ADD'; addm.use_clamp = True
    link(nt, n.outputs['Fac'], addm.inputs[0]); link(nt, msk.outputs[0], addm.inputs[1])
    link(nt, addm.outputs[0], cr.inputs[0])
    rc = nt.nodes.new('ShaderNodeMapRange'); rc.inputs[1].default_value = 0.5; rc.inputs[2].default_value = 0.53
    rc.inputs[3].default_value = 0.15; rc.inputs[4].default_value = 0.9
    link(nt, addm.outputs[0], rc.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    link(nt, cr.outputs[0], b.inputs['Base Color']); link(nt, rc.outputs[0], b.inputs['Roughness'])
    link(nt, b.outputs[0], out.inputs[0])
    return m

def mat_nubes(scale, dens=0.55, name='nubes'):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,)*3
    link(nt, tc.outputs['Object'], mp.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 4; n.inputs['Detail'].default_value = 12; n.inputs['Roughness'].default_value = 0.6
    link(nt, mp.outputs[0], n.inputs['Vector'])
    rc = nt.nodes.new('ShaderNodeMapRange'); rc.inputs[1].default_value = dens; rc.inputs[2].default_value = dens + 0.15
    link(nt, n.outputs['Fac'], rc.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = 1
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    link(nt, rc.outputs[0], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, b.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m

def mat_atmosfera():
    m, nt, out = nodes_mat('atmos')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
    link(nt, lw.outputs['Facing'], pw.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.25, 0.55, 1.0, 1); em.inputs[1].default_value = 3.0
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    add = nt.nodes.new('ShaderNodeAddShader')
    mx = nt.nodes.new('ShaderNodeMixShader')
    link(nt, pw.outputs[0], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, em.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], add.inputs[0]); link(nt, tr.outputs[0], add.inputs[1])
    link(nt, mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

# ---------- objetos ----------
def obj_add(op, **kw):
    op(**kw); o = bpy.context.object; return o

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def par(child, parent):
    mw = child.matrix_world.copy(); child.parent = parent; child.matrix_world = mw


# ================= ESCENA: ¿Qué es lo más rápido? =================
P = json.load(open(argv[0])); OUT = argv[1]
TEST = len(argv) > 2 and argv[2] == 'test'
FPS = 30; NF = P['nf']
sc.frame_start = 1; sc.frame_end = NF
SEG = P['seg']  # lista [nombre, f0, f1]

def M(name, col, rough=0.5, metal=0.0, emis=None, ems=0.0, coat=0.0):
    return principled(name, col, rough, metal, emis, ems, coat)

def nuevo_grupo(nombre, loc=(0, 0, 0)):
    e = bpy.data.objects.new(nombre, None); sc.collection.objects.link(e); e.location = loc; return e

def prim(op, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0), sca=(1, 1, 1), sm=True, **kw):
    op(location=loc, **kw); o = bpy.context.object; o.rotation_euler = rot; o.scale = sca
    if mat: o.data.materials.append(mat)
    if sm: smooth(o)
    o.parent = parent
    return o

def pivote(nombre, parent, loc):
    e = bpy.data.objects.new(nombre, None); sc.collection.objects.link(e); e.parent = parent; e.location = loc; return e

# ---------- SET 1: carretera (x 0..4000, y 0) ----------
mAsf = None
def mat_asfalto():
    m, nt, out = nodes_mat('asfalto')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Object'], sep.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 8
    link(nt, tc.outputs['Object'], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.35, (0.05, 0.05, 0.055)), (0.7, (0.12, 0.12, 0.13))])
    link(nt, n.outputs['Fac'], cr.inputs[0])
    # rayas: centro discontinuo + bordes
    wave = nt.nodes.new('ShaderNodeMath'); wave.operation = 'SINE'
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; mx.inputs[1].default_value = 0.5
    link(nt, sep.outputs[0], mx.inputs[0]); link(nt, mx.outputs[0], wave.inputs[0])
    dash = nt.nodes.new('ShaderNodeMath'); dash.operation = 'GREATER_THAN'; dash.inputs[1].default_value = 0.2
    link(nt, wave.outputs[0], dash.inputs[0])
    ay = nt.nodes.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; link(nt, sep.outputs[1], ay.inputs[0])
    c1 = nt.nodes.new('ShaderNodeMath'); c1.operation = 'LESS_THAN'; c1.inputs[1].default_value = 0.12; link(nt, ay.outputs[0], c1.inputs[0])
    l1 = nt.nodes.new('ShaderNodeMath'); l1.operation = 'MULTIPLY'; link(nt, c1.outputs[0], l1.inputs[0]); link(nt, dash.outputs[0], l1.inputs[1])
    e1 = nt.nodes.new('ShaderNodeMath'); e1.operation = 'COMPARE'; e1.inputs[1].default_value = 5.6; e1.inputs[2].default_value = 0.15
    link(nt, ay.outputs[0], e1.inputs[0])
    lin = nt.nodes.new('ShaderNodeMath'); lin.operation = 'MAXIMUM'; link(nt, l1.outputs[0], lin.inputs[0]); link(nt, e1.outputs[0], lin.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    link(nt, lin.outputs[0], mix.inputs['Factor']); link(nt, cr.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (0.95, 0.9, 0.7, 1)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.7
    link(nt, mix.outputs[2], b.inputs['Base Color']); link(nt, b.outputs[0], out.inputs[0])
    return m
road = prim(bpy.ops.mesh.primitive_plane_add, mat_asfalto(), None, (2000, 0, 0.02), sca=(2100, 6.5, 1), size=2, sm=False)
pasto = prim(bpy.ops.mesh.primitive_plane_add, mat_terreno(), None, (2000, 0, 0), sca=(4000, 3000, 1), size=2, sm=False)
# árboles y postes a los lados (dan sensación de velocidad)
mTronco = M('tronco', (0.25, 0.15, 0.08), 0.9); mHoja = M('hoja', (0.08, 0.3, 0.06), 0.8)
mPoste = M('poste', (0.8, 0.8, 0.8), 0.4, 0.6)
random.seed(7)
arbol_src = []
for i in range(3):
    g = nuevo_grupo('arbol%d' % i, (0, 0, -500))
    prim(bpy.ops.mesh.primitive_cylinder_add, mTronco, g, (0, 0, 1.5), vertices=8, radius=0.25, depth=3)
    prim(bpy.ops.mesh.primitive_ico_sphere_add, mHoja, g, (0, 0, 4.2), sca=(1, 1, 1.25), subdivisions=2, radius=2.2 + i * 0.4)
    arbol_src.append(g)
x = -30
while x < 4100:
    for side in (-1, 1):
        if random.random() < 0.8:
            src = random.choice(arbol_src)
            for ch in src.children:
                o = ch.copy(); sc.collection.objects.link(o); o.parent = None
                o.location = (x + random.uniform(-6, 6) + ch.location.x, side * random.uniform(11, 40) + ch.location.y, ch.location.z)
    x += random.uniform(9, 16)
x = -20
while x < 4100:
    for side in (-1, 1):
        prim(bpy.ops.mesh.primitive_cylinder_add, mPoste, None, (x, side * 7.2, 0.6), vertices=8, radius=0.07, depth=1.2)
    x += 25
for g in arbol_src:
    for ch in list(g.children): bpy.data.objects.remove(ch)
    bpy.data.objects.remove(g)

# Persona (maniquí) — sirve para caminar y para Usain Bolt
def maniqui(nombre, cTorso, cPierna, cPiel=(0.75, 0.55, 0.4)):
    g = nuevo_grupo(nombre)
    mt = M(nombre + 't', cTorso, 0.6); mp = M(nombre + 'p', cPierna, 0.7); mk = M(nombre + 'k', cPiel, 0.5); ms = M(nombre + 's', (0.95, 0.95, 0.95), 0.4)
    cuerpo = pivote(nombre + 'cuerpo', g, (0, 0, 0))
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mt, cuerpo, (0, 0, 1.3), sca=(0.2, 0.28, 0.36), segments=24, ring_count=12, radius=1)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mk, cuerpo, (0, 0, 1.78), segments=24, ring_count=12, radius=0.14)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mp, cuerpo, (0, 0, 0.98), sca=(0.19, 0.25, 0.14), segments=24, ring_count=12, radius=1)
    piv = {}
    for side, y in (('L', 0.13), ('R', -0.13)):
        h = pivote(nombre + 'cad' + side, cuerpo, (0, y, 0.95))
        prim(bpy.ops.mesh.primitive_cylinder_add, mp, h, (0, 0, -0.24), vertices=12, radius=0.08, depth=0.5)
        k = pivote(nombre + 'rod' + side, h, (0, 0, -0.48))
        prim(bpy.ops.mesh.primitive_cylinder_add, mk, k, (0, 0, -0.22), vertices=12, radius=0.065, depth=0.46)
        prim(bpy.ops.mesh.primitive_cube_add, ms, k, (0.06, 0, -0.47), sca=(0.14, 0.06, 0.04), size=1)
        s_ = pivote(nombre + 'hom' + side, cuerpo, (0, y * 2.0, 1.55))
        prim(bpy.ops.mesh.primitive_cylinder_add, mk, s_, (0, 0, -0.3), vertices=10, radius=0.05, depth=0.6)
        piv[side] = (h, k, s_)
    return g, cuerpo, piv
peaton, peaton_c, peaton_p = maniqui('PEATON', (0.2, 0.35, 0.75), (0.15, 0.15, 0.2))
bolt, bolt_c, bolt_p = maniqui('BOLT', (0.98, 0.85, 0.05), (0.05, 0.45, 0.15), (0.35, 0.22, 0.14))

# Guepardo
def guepardo():
    g = nuevo_grupo('GUEPARDO')
    m, nt, out = nodes_mat('manchas')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 5; v.feature = 'DISTANCE_TO_EDGE' if False else 'F1'
    link(nt, tc.outputs['Object'], v.inputs['Vector'])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'LESS_THAN'; st.inputs[1].default_value = 0.22
    link(nt, v.outputs['Distance'], st.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    link(nt, st.outputs[0], mix.inputs['Factor']); mix.inputs[6].default_value = (0.9, 0.52, 0.15, 1); mix.inputs[7].default_value = (0.05, 0.03, 0.02, 1)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8
    link(nt, mix.outputs[2], b.inputs['Base Color']); link(nt, b.outputs[0], out.inputs[0])
    cuerpo = pivote('gcuerpo', g, (0, 0, 0))
    prim(bpy.ops.mesh.primitive_uv_sphere_add, m, cuerpo, (0, 0, 0.75), sca=(0.75, 0.22, 0.22), segments=32, ring_count=16, radius=1)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, m, cuerpo, (0.62, 0, 0.82), sca=(0.3, 0.2, 0.24), segments=24, ring_count=12, radius=1)
    cab = pivote('gcab', cuerpo, (0.95, 0, 0.95))
    prim(bpy.ops.mesh.primitive_uv_sphere_add, m, cab, (0.08, 0, 0), sca=(0.2, 0.13, 0.12), segments=24, ring_count=12, radius=1)
    for y in (-0.07, 0.07):
        prim(bpy.ops.mesh.primitive_uv_sphere_add, M('ojo', (0.02, 0.02, 0.02), 0.2), cab, (0.2, y, 0.05), segments=8, ring_count=6, radius=0.025)
        prim(bpy.ops.mesh.primitive_cone_add, m, cab, (0.0, y, 0.12), vertices=6, radius1=0.04, depth=0.08)
    cola = pivote('gcola', cuerpo, (-0.72, 0, 0.82))
    prim(bpy.ops.mesh.primitive_cylinder_add, m, cola, (-0.4, 0, -0.1), (0, math.radians(75), 0), vertices=8, radius=0.04, depth=0.85)
    piv = []
    for x, y in ((0.5, 0.12), (0.5, -0.12), (-0.5, 0.12), (-0.5, -0.12)):
        h = pivote('gp', cuerpo, (x, y, 0.72))
        prim(bpy.ops.mesh.primitive_cylinder_add, m, h, (0, 0, -0.35), vertices=10, radius=0.05, depth=0.7)
        piv.append(h)
    return g, cuerpo, piv, cola
gue, gue_c, gue_p, gue_cola = guepardo()

# Fórmula 1
def formula1():
    g = nuevo_grupo('F1')
    mr = M('f1rojo', (0.75, 0.02, 0.02), 0.25, coat=1.0); mn = M('f1negro', (0.02, 0.02, 0.02), 0.4)
    ml = M('llanta', (0.03, 0.03, 0.03), 0.8); mrin = M('rin', (0.7, 0.7, 0.72), 0.3, 0.9); mb = M('f1blanco', (0.95, 0.95, 0.95), 0.3)
    prim(bpy.ops.mesh.primitive_cube_add, mr, g, (0, 0, 0.35), sca=(2.4, 0.42, 0.22), size=1)
    prim(bpy.ops.mesh.primitive_cone_add, mr, g, (1.95, 0, 0.3), (0, math.pi/2, 0), (1, 1, 1), vertices=24, radius1=0.24, radius2=0.06, depth=1.6)
    prim(bpy.ops.mesh.primitive_cube_add, mr, g, (-0.2, 0, 0.32), sca=(1.4, 1.1, 0.22), size=1)
    prim(bpy.ops.mesh.primitive_cube_add, mr, g, (-0.7, 0, 0.62), sca=(1.2, 0.35, 0.35), size=1)
    prim(bpy.ops.mesh.primitive_cube_add, mn, g, (2.6, 0, 0.12), sca=(0.45, 1.9, 0.05), size=1)
    prim(bpy.ops.mesh.primitive_cube_add, mr, g, (-1.85, 0, 0.95), sca=(0.45, 1.3, 0.06), size=1)
    for y in (-0.62, 0.62):
        prim(bpy.ops.mesh.primitive_cube_add, mn, g, (-1.85, y, 0.6), sca=(0.5, 0.04, 0.75), size=1)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mb, g, (0.15, 0, 0.72), segments=24, ring_count=12, radius=0.17)
    prim(bpy.ops.mesh.primitive_cylinder_add, mn, g, (0.15, 0, 0.72), (0, math.pi/2, 0), vertices=24, radius=0.1, depth=0.36)
    ruedas = []
    for x, y, r in ((1.55, 0.78, 0.33), (1.55, -0.78, 0.33), (-1.4, 0.8, 0.37), (-1.4, -0.8, 0.37)):
        w = pivote('rueda', g, (x, y, r))
        prim(bpy.ops.mesh.primitive_cylinder_add, ml, w, (0, 0, 0), (math.pi/2, 0, 0), vertices=32, radius=r, depth=0.36)
        prim(bpy.ops.mesh.primitive_cylinder_add, mrin, w, (0, 0.19 if y > 0 else -0.19, 0), (math.pi/2, 0, 0), vertices=8, radius=r * 0.6, depth=0.02, sm=False)
        ruedas.append(w)
    return g, ruedas
f1, f1_r = formula1()

# ---------- SET 2: cielo (x 0.., z 3000) ----------
ZC = 3000
YS = 200000
nub = prim(bpy.ops.mesh.primitive_plane_add, mat_nubes(0.0012, 0.5, 'nubR'), None, (20000, YS, ZC - 350), sca=(30000, 6000, 1), size=2, sm=False)
nub2 = prim(bpy.ops.mesh.primitive_plane_add, mat_nubes(0.0007, 0.58, 'nubR2'), None, (20000, YS, ZC - 900), sca=(30000, 6000, 1), size=2, sm=False)
mar = prim(bpy.ops.mesh.primitive_plane_add, M('marR', (0.02, 0.08, 0.2), 0.2), None, (20000, YS, ZC - 2500), sca=(60000, 30000, 1), size=2, sm=False)
def avion_comercial():
    g = nuevo_grupo('AVION')
    mav = M('avion', (0.95, 0.95, 0.96), 0.3, coat=0.5); mavA = M('avionA', (0.05, 0.2, 0.6), 0.3); mv = M('ventana', (0.02, 0.02, 0.04), 0.1)
    prim(bpy.ops.mesh.primitive_cylinder_add, mav, g, (0, 0, 0), (0, math.pi/2, 0), vertices=48, radius=1.9, depth=36)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mav, g, (18, 0, 0), sca=(5, 1.9, 1.9), segments=32, ring_count=16, radius=1)
    prim(bpy.ops.mesh.primitive_cone_add, mav, g, (-21.5, 0, 0.4), (0, -math.pi/2, 0), vertices=32, radius1=1.9, radius2=0.4, depth=8)
    prim(bpy.ops.mesh.primitive_cube_add, mav, g, (1, 0, -0.8), sca=(6, 30, 0.35), size=1)
    prim(bpy.ops.mesh.primitive_cube_add, mavA, g, (-23, 0, 4.2), (0, 0.45, 0), sca=(4, 0.3, 5), size=1)
    prim(bpy.ops.mesh.primitive_cube_add, mav, g, (-23, 0, 0.9), sca=(3, 11, 0.25), size=1)
    for y in (-8, 8):
        prim(bpy.ops.mesh.primitive_cylinder_add, mavA, g, (3.5, y, -2.2), (0, math.pi/2, 0), vertices=32, radius=1.1, depth=5)
    prim(bpy.ops.mesh.primitive_cube_add, mavA, g, (0, 0, -0.6), sca=(36, 1.95, 0.35), size=1)
    prim(bpy.ops.mesh.primitive_cube_add, mv, g, (21.2, 0, 0.75), sca=(1.2, 2.2, 0.5), size=1)
    return g
avi = avion_comercial()
def concorde():
    g = nuevo_grupo('CONCORDE')
    mc = M('conc', (0.97, 0.97, 0.98), 0.25, coat=0.6); mb = M('concA', (0.1, 0.15, 0.45), 0.3)
    prim(bpy.ops.mesh.primitive_cylinder_add, mc, g, (0, 0, 0), (0, math.pi/2, 0), vertices=48, radius=1.45, depth=40)
    prim(bpy.ops.mesh.primitive_cone_add, mc, g, (24, 0, -0.1), (0, math.pi/2, 0), vertices=48, radius1=1.45, radius2=0.05, depth=8)
    prim(bpy.ops.mesh.primitive_cone_add, mc, g, (-21, 0, 0), (0, -math.pi/2, 0), vertices=32, radius1=1.45, radius2=0.5, depth=3)
    # ala delta
    me = bpy.data.meshes.new('delta')
    vs = [(10, 0, -0.6), (-19, 13, -0.9), (-21, 13, -0.9), (-21, -13, -0.9), (-19, -13, -0.9)]
    vs2 = [(x, y, z - 0.35) for x, y, z in vs]
    me.from_pydata(vs + vs2, [], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)])
    me.update(); d = bpy.data.objects.new('delta', me); sc.collection.objects.link(d); d.parent = g; d.data.materials.append(mc)
    me2 = bpy.data.meshes.new('cola')
    me2.from_pydata([(-12, 0, 1.2), (-21, 0, 1.2), (-21.5, 0, 9), (-19, 0, 9)], [], [(0, 1, 2, 3)]); me2.update()
    c = bpy.data.objects.new('colaC', me2); sc.collection.objects.link(c); c.parent = g; c.data.materials.append(mb)
    sol_ = c.modifiers.new('s', 'SOLIDIFY'); sol_.thickness = 0.35
    for y in (-4, -6.3, 4, 6.3):
        prim(bpy.ops.mesh.primitive_cube_add, mc, g, (-12, y, -1.6), sca=(9, 1.0, 1.1), size=1)
    prim(bpy.ops.mesh.primitive_cube_add, mb, g, (0, 0, 0), sca=(40, 1.5, 0.2), size=1)
    return g
con = concorde()

# ---------- SET 3: espacio (Tierra) ----------
U = 0.1
R = 6371000 * U
ZE = 0
E0 = Vector((400000, 0, 0))   # centro del set espacial (lejos del resto)
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=R, location=(E0.x, E0.y, E0.z - R - 40000))
tierraE = bpy.context.object; smooth(tierraE); tierraE.data.materials.append(mat_tierra())
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=R + 900, location=(E0.x, E0.y, E0.z - R - 40000))
nubE = bpy.context.object; smooth(nubE); nubE.data.materials.append(mat_nubes(3 / R, 0.52, 'nubesE'))
nubE.parent = tierraE; nubE.matrix_parent_inverse = tierraE.matrix_world.inverted()
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=R + 9000, location=(E0.x, E0.y, E0.z - R - 40000))
atmE = bpy.context.object; smooth(atmE); atmE.data.materials.append(mat_atmosfera())
def estacion():
    iss = nuevo_grupo('ISS')
    mpan = M('panel', (0.6, 0.42, 0.1), 0.25, metal=0.9)
    mpanB = M('panelB', (0.06, 0.12, 0.4), 0.2, metal=0.2, emis=(0.05, 0.12, 0.45), ems=2.0)
    mmod = M('modulo', (0.85, 0.85, 0.85), 0.35, metal=0.6)
    prim(bpy.ops.mesh.primitive_cube_add, mmod, iss, (0, 0, 0), sca=(10.8, 0.35, 0.35), size=1, sm=False)
    for x in (-0.5, 0.6, 1.6):
        prim(bpy.ops.mesh.primitive_cylinder_add, mmod, iss, (x, 0, 0), (math.pi/2, 0, 0), vertices=32, radius=0.3, depth=3)
    for sx in (-4.6, -3.3, 3.3, 4.6):
        for sy in (-1, 1):
            prim(bpy.ops.mesh.primitive_cube_add, mpanB, iss, (sx, sy * 3.4, 0), sca=(1.15, 6.2, 0.02), size=1, sm=False)
            prim(bpy.ops.mesh.primitive_cube_add, mpan, iss, (sx, sy * 3.4, -0.015), sca=(1.2, 6.25, 0.012), size=1, sm=False)
    for x in (-1.6, 2.4):
        prim(bpy.ops.mesh.primitive_cube_add, mmod, iss, (x, 0, 1.0), sca=(0.9, 0.02, 1.6), size=1, sm=False)
    return iss
iss = estacion()
def apolo():
    g = nuevo_grupo('APOLO')
    mc = M('apolo', (0.75, 0.72, 0.65), 0.35, metal=0.7); ms = M('escudo', (0.25, 0.12, 0.06), 0.6)
    prim(bpy.ops.mesh.primitive_cone_add, mc, g, (0, 0, 0), (0, -math.pi/2, 0), vertices=48, radius1=1.95, radius2=0.45, depth=3.3)
    prim(bpy.ops.mesh.primitive_cylinder_add, ms, g, (1.7, 0, 0), (0, math.pi/2, 0), vertices=48, radius=1.98, depth=0.25)
    # plasma de reentrada (brillo naranja)
    m, nt, out = nodes_mat('plasma')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.6
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, 0.35, 0.05, 1); em.inputs[1].default_value = 6
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    link(nt, lw.outputs['Facing'], inv.inputs[1])
    link(nt, inv.outputs[0], mx.inputs[0]); link(nt, tr.outputs[0], mx.inputs[1]); link(nt, em.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    o2 = prim(bpy.ops.mesh.primitive_cone_add, m, g, (-6.2, 0, 0), (0, math.pi/2, 0), vertices=48, radius1=0.3, radius2=2.3, depth=9)
    o2.visible_shadow = False
    return g
apo = apolo()

# ---------- SET 4: el Sol (sonda Parker) ----------
S0 = Vector((-400000, 0, 0))
def mat_sol():
    m, nt, out = nodes_mat('sol')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); link(nt, tc.outputs['Object'], mp.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 0.02; n.inputs['Detail'].default_value = 10; n.inputs['Roughness'].default_value = 0.65
    link(nt, mp.outputs[0], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.35, (1.0, 0.25, 0.0)), (0.55, (1.0, 0.6, 0.08)), (0.75, (1.0, 0.95, 0.6))])
    link(nt, n.outputs['Fac'], cr.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = 6
    link(nt, cr.outputs[0], em.inputs[0]); link(nt, em.outputs[0], out.inputs[0])
    return m, mp
msol, msol_map = mat_sol()
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=900, location=(S0.x + 300, S0.y + 1400, S0.z - 200))
solE = bpy.context.object; smooth(solE); solE.data.materials.append(msol); solE.visible_shadow = False
def parker():
    g = nuevo_grupo('PARKER')
    mw = M('escudoP', (0.92, 0.92, 0.9), 0.5); mg = M('cuerpoP', (0.7, 0.55, 0.2), 0.3, 0.9); mpn = M('panelP', (0.05, 0.1, 0.35), 0.2, 0.4)
    prim(bpy.ops.mesh.primitive_cylinder_add, mw, g, (0, 1.2, 0), (math.pi/2, 0, 0), vertices=6, radius=2.4, depth=0.25, sm=False)
    prim(bpy.ops.mesh.primitive_cylinder_add, mg, g, (0, -0.6, 0), (math.pi/2, 0, 0), vertices=6, radius=0.9, depth=2.6, sm=False)
    for x in (-1.6, 1.6):
        prim(bpy.ops.mesh.primitive_cube_add, mpn, g, (x, -0.4, 0), (0, 0, 0.3 if x > 0 else -0.3), sca=(1.4, 0.05, 0.5), size=1, sm=False)
    prim(bpy.ops.mesh.primitive_cylinder_add, mg, g, (0, -2.4, 0.7), (0.3, 0, 0), vertices=8, radius=0.05, depth=2.0, sm=False)
    return g
par_ = parker()

# ---------- mundo ----------
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld')
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sep.inputs[0])
cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.0, (0.78, 0.87, 1.0)), (0.45, (0.10, 0.32, 0.88))])
link(nt, sep.outputs[2], cr.inputs[0])
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 900
link(nt, tc.outputs['Generated'], vor.inputs['Vector'])
st = nt.nodes.new('ShaderNodeMapRange'); st.inputs[1].default_value = 0.0; st.inputs[2].default_value = 0.06; st.inputs[3].default_value = 3.0; st.inputs[4].default_value = 0.0
link(nt, vor.outputs['Distance'], st.inputs[0])
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.85; link(nt, vor.outputs['Color'], gt.inputs[0])
sm_ = nt.nodes.new('ShaderNodeMath'); sm_.operation = 'MULTIPLY'; link(nt, st.outputs[0], sm_.inputs[0]); link(nt, gt.outputs[0], sm_.inputs[1])
mixw = nt.nodes.new('ShaderNodeMix'); mixw.data_type = 'RGBA'
link(nt, cr.outputs[0], mixw.inputs[6]); link(nt, sm_.outputs[0], mixw.inputs[7])
bg = nt.nodes.new('ShaderNodeBackground'); link(nt, mixw.outputs[2], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])
fac = mixw.inputs['Factor']

sun = bpy.data.lights.new('sol', 'SUN'); sun.energy = 5; sun.angle = math.radians(1.5); sun.color = (1, 0.97, 0.92)
so = bpy.data.objects.new('sol', sun); sc.collection.objects.link(so)

cam = bpy.data.cameras.new('cam'); cam.lens = 26; cam.clip_start = 0.1; cam.clip_end = 3e6
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.rotation_mode = 'QUATERNION'

# ---------- animación por segmento ----------
# velocidades de "mundo" en BU/s (1 BU = 1 m en tierra y cielo)
VEL = {'peaton': 1.4, 'bolt': 12.4, 'guepardo': 30, 'f1': 97, 'avion': 250, 'concorde': 600, 'iss': 7660 * U * 0.35, 'apolo': 11000 * U * 0.3, 'parker': 60}
SUJ = {'peaton': peaton, 'bolt': bolt, 'guepardo': gue, 'f1': f1, 'avion': avi, 'concorde': con, 'iss': iss, 'apolo': apo, 'parker': par_}
todos = list(SUJ.values())
def hijos(o):
    out = [o]
    for c in o.children: out += hijos(c)
    return out
prevq = [None]
def clave_vis(f, activo):
    for nombre, o in SUJ.items():
        hid = (nombre != activo)
        for h in hijos(o):
            h.hide_render = hid; h.keyframe_insert('hide_render', frame=f)
def camara(f, pos, tgt):
    q = (tgt - pos).to_track_quat('-Z', 'Y')
    if prevq[0] is not None and prevq[0].dot(q) < 0: q.negate()
    prevq[0] = q.copy()
    co.location = pos; co.rotation_quaternion = q
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f)

def anim_maniqui(cuerpo, piv, t, freq, amp, lean, f):
    ph = 2 * math.pi * freq * t
    cuerpo.rotation_euler = (0, lean, 0); cuerpo.location = (0, 0, abs(math.sin(ph)) * 0.04 * (amp / 0.5))
    cuerpo.keyframe_insert('rotation_euler', frame=f); cuerpo.keyframe_insert('location', frame=f)
    for side, s in (('L', 1), ('R', -1)):
        h, k, sh = piv[side]
        a = s * amp * math.sin(ph)
        h.rotation_euler = (0, -a, 0); k.rotation_euler = (0, max(0, a) * 1.4 + 0.1, 0); sh.rotation_euler = (0, a * 1.1, 0)
        for o in (h, k, sh): o.keyframe_insert('rotation_euler', frame=f)

for nombre, f0, f1_ in SEG:
    o = SUJ[nombre]
    clave_vis(f0, nombre)
    dur = (f1_ - f0) / FPS
    for f in range(f0, f1_ + 1, 1):
        t = (f - f0) / FPS
        u = t / max(dur, 0.1)
        v = VEL[nombre]
        if nombre in ('peaton', 'bolt', 'guepardo', 'f1'):
            x = 20 + v * t; base = Vector((x, 0, 0))
            o.location = base; o.keyframe_insert('location', frame=f)
            if nombre == 'peaton':
                anim_maniqui(peaton_c, peaton_p, t, 0.9, 0.35, 0.03, f)
                off = Vector((-3.0 + 5.0 * u, -4.2, 1.5)); tg = base + Vector((0.3, 0, 1.15))
            elif nombre == 'bolt':
                anim_maniqui(bolt_c, bolt_p, t, 2.4, 0.95, 0.22, f)
                off = Vector((2.5 - 4.5 * u, -4.0, 1.2)); tg = base + Vector((0.4, 0, 1.1))
            elif nombre == 'guepardo':
                ph = 2 * math.pi * 3.0 * t
                for i, h in enumerate(gue_p):
                    s = 1 if i < 2 else -1
                    h.rotation_euler = (0, s * 0.8 * math.sin(ph + (0.4 if i % 2 else 0)), 0); h.keyframe_insert('rotation_euler', frame=f)
                gue_c.rotation_euler = (0, 0.06 * math.sin(ph), 0); gue_c.location = (0, 0, 0.12 * abs(math.sin(ph))); gue_c.keyframe_insert('rotation_euler', frame=f); gue_c.keyframe_insert('location', frame=f)
                gue_cola.rotation_euler = (0, 0, 0.3 * math.sin(ph * 0.5)); gue_cola.keyframe_insert('rotation_euler', frame=f)
                off = Vector((3.5 - 6.0 * u, -3.2, 0.7)); tg = base + Vector((0.3, 0, 0.75))
            else:
                for wh in f1_r:
                    wh.rotation_euler = (0, v * t / 0.35, 0); wh.keyframe_insert('rotation_euler', frame=f)
                off = Vector((5.5 - 9.0 * u, -5.0 + 1.5 * u, 1.3 + 0.4 * math.sin(f * 1.7) * 0.02)); tg = base + Vector((0.2, 0, 0.45))
            camara(f, base + off, tg)
            fac.default_value = 0.0; fac.keyframe_insert('default_value', frame=f)
            so.rotation_euler = (math.radians(55), 0, math.radians(-120)); so.keyframe_insert('rotation_euler', frame=f)
        elif nombre in ('avion', 'concorde'):
            x = v * t; base = Vector((x, YS, ZC)); o.location = base
            o.rotation_euler = (0.03 * math.sin(t * 0.7), 0, 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            if nombre == 'avion': off = Vector((30 - 55 * u, -62, 12)); tg = base + Vector((0, 0, -2))
            else: off = Vector((-40 + 60 * u, -48, 8 - 4 * u)); tg = base + Vector((2, 0, -1))
            camara(f, base + off, tg)
            fac.default_value = 0.0 if nombre == 'avion' else 0.35; fac.keyframe_insert('default_value', frame=f)
            so.rotation_euler = (math.radians(50), 0, math.radians(-60)); so.keyframe_insert('rotation_euler', frame=f)
        elif nombre in ('iss', 'apolo'):
            base = E0 + Vector((v * t, 0, 0 if nombre == 'iss' else -36000))
            o.location = base; o.keyframe_insert('location', frame=f)
            if nombre == 'iss':
                off = Vector((-10 + 8 * u, -15, 4)); tg = base + Vector((0, 0, -2))
            else:
                o.rotation_euler = (0, 0.35, 0); o.keyframe_insert('rotation_euler', frame=f)
                off = Vector((9 - 6 * u, -12, 3)); tg = base + Vector((-2, 0, -1))
            camara(f, base + off, tg)
            tierraE.rotation_euler = (0, -0.002 * t * (3 if nombre == 'apolo' else 1), 0); tierraE.keyframe_insert('rotation_euler', frame=f)
            fac.default_value = 1.0; fac.keyframe_insert('default_value', frame=f)
            so.rotation_euler = (math.radians(70), 0, math.radians(-40)); so.keyframe_insert('rotation_euler', frame=f)
        else:  # parker
            base = S0 + Vector((v * t, 0, 0)); o.location = base; o.rotation_euler = (0, 0, 0.25); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            off = Vector((-6 + 5 * u, -9, 1.5)); tg = base + Vector((0, 4, 0))
            camara(f, base + off, tg)
            msol_map.inputs['Location'].default_value = (t * 8, 0, t * 3); msol_map.inputs['Location'].keyframe_insert('default_value', frame=f)
            fac.default_value = 1.0; fac.keyframe_insert('default_value', frame=f)
            d = (Vector(solE.location) - base).normalized()
            so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); so.keyframe_insert('rotation_euler', frame=f)

# interpolación constante para los cortes (visibilidad/fondo) y lineal en movimiento
def todas_fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try:
        return list(ad.action.fcurves)
    except Exception:
        out = []
        try:
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags: out += list(cb.fcurves)
        except Exception: pass
        return out
for idb in [o for o in bpy.data.objects] + [w.node_tree, msol.node_tree]:
    for fc in todas_fcurves(idb):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if fc.data_path == 'hide_render' else 'LINEAR'

for o_ in (tierraE, nubE, atmE, nub, nub2, mar):
    o_.visible_shadow = False
# ---------- render ----------
if TEST:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = True
    sc.render.resolution_percentage = int(float(argv[4]) * 100) if len(argv) > 4 else 25
    for fr in [int(x) for x in argv[3].split(',')]:
        sc.frame_set(fr); sc.render.filepath = OUT + '_%04d.png' % fr
        bpy.ops.render.render(write_still=True)
else:
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    for k, v in [('taa_render_samples', 10), ('use_shadows', True), ('use_raytracing', False), ('shadow_resolution_scale', 0.5)]:
        try: setattr(ee, k, v)
        except Exception: pass
    im = sc.render.image_settings
    try: im.media_type = 'VIDEO'
    except Exception: pass
    im.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
    sc.render.filepath = OUT
    bpy.ops.render.render(animation=True)
print('LISTO_RENDER')
