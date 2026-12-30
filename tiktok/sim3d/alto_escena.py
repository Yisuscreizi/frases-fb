# Escena 3D "¿Qué tan alto puedes subir?" — se renderiza en la PC (Eevee + RTX).
# Uso: blender -b -P alto_escena.py -- params.json salida.mp4 [test frame1,frame2 res]
import bpy, math, json, sys, random
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:]
P = json.load(open(argv[0]))
OUT = argv[1]
TEST = len(argv) > 2 and argv[2] == 'test'
FPS = 30
U = 0.1  # 1 BU = 10 m
R = 6371000 * U

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
alts = P['alt']  # metros por frame
NF = len(alts)
sc.frame_start = 1; sc.frame_end = NF
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
random.seed(4)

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
    bpy.context.view_layer.update()
    child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted()

# Suelo cercano
terr = obj_add(bpy.ops.mesh.primitive_plane_add, size=300000, location=(0, 0, -3))
terr.data.materials.append(mat_terreno())

# Cordillera + Everest: malla con ruido "ridged" (montañas realistas)
from mathutils import noise as mnoise
def altura(x, y):
    d0 = math.hypot(x, y)
    valle = smoothstep_((d0 - 900) / 2500)
    v = Vector((x / 2600, y / 2600, 0.3))
    r = mnoise.ridged_multi_fractal(v, 0.9, 2.1, 7, 1.0, 2.2)
    base = max(0.0, r) * 230 * valle
    ev = 884.9 * math.exp(-((x - 700) ** 2 + (y - 2600) ** 2) / (2 * 700 ** 2))
    v2 = Vector((x / 900, y / 900, 1.7))
    r2 = mnoise.ridged_multi_fractal(v2, 0.8, 2.2, 6, 1.0, 2.4)
    ev *= (0.6 + 0.4 * max(0.0, r))
    ev += max(0.0, r2) * 140 * min(1.0, ev / 300)
    return base + ev
def smoothstep_(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
N = 420 if not TEST else 220
S = 16000.0
import bmesh
me = bpy.data.meshes.new('monte'); bm = bmesh.new()
vs = []
for j in range(N):
    for i in range(N):
        x = -S / 2 + S * i / (N - 1); y = -S * 0.25 + S * j / (N - 1)
        vs.append(bm.verts.new((x, y, altura(x, y))))
for j in range(N - 1):
    for i in range(N - 1):
        a = j * N + i
        bm.faces.new((vs[a], vs[a + 1], vs[a + N + 1], vs[a + N]))
bm.to_mesh(me); bm.free()
ever = bpy.data.objects.new('MONTES', me); sc.collection.objects.link(ever)
smooth(ever)
ever.data.materials.append(mat_montana(560))
# Planeta (para alturas grandes)
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=R, location=(0, 0, -R - 2))
tierra = bpy.context.object; smooth(tierra); tierra.data.materials.append(mat_tierra())
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=R + 600, location=(0, 0, -R))
nubesG = bpy.context.object; smooth(nubesG); nubesG.data.materials.append(mat_nubes(1/R * 3, 0.52, 'nubesG'))
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=R + 9000, location=(0, 0, -R))
atm = bpy.context.object; smooth(atm); atm.data.materials.append(mat_atmosfera())

# Capas de nubes cercanas (planos) a 2-6 km
capas = []
for z, s, dn in [(260, 0.00025, 0.56), (480, 0.00018, 0.62)]:
    o = obj_add(bpy.ops.mesh.primitive_plane_add, size=200000, location=(0, 0, z))
    o.data.materials.append(mat_nubes(s, dn, 'nube%d' % z)); capas.append(o)

# Globo de helio (estilo Red Bull Stratos) + cápsula
mglobo = principled('globo', (0.95, 0.95, 0.97), 0.35, coat=0.6)
mcaps = principled('capsula', (0.85, 0.86, 0.88), 0.25, metal=0.8)
mrojo = principled('rojo', (0.8, 0.05, 0.05), 0.4)
mvid = principled('vidrio', (0.05, 0.08, 0.12), 0.05, metal=0.3)
mcable = principled('cable', (0.2, 0.2, 0.2), 0.6)
globo = bpy.data.objects.new('GLOBO', None); sc.collection.objects.link(globo)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=6, location=(0, 0, 22))
g = bpy.context.object; g.scale = (1, 1, 1.35); smooth(g); g.data.materials.append(mglobo)
bpy.ops.object.transform_apply(scale=True)
sd = g.modifiers.new('w', 'WAVE'); sd.height = 0.15; sd.width = 2.5; sd.speed = 0.02
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.4, radius2=4.6, depth=6, location=(0, 0, 12.5))
cue = bpy.context.object; smooth(cue); cue.data.materials.append(mglobo); cue.scale=(0.6,0.6,1)
for i in range(8):
    a = i * math.pi / 4
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.03, depth=8.2, location=(math.cos(a)*0.7, math.sin(a)*0.7, 5.6))
    c = bpy.context.object; c.rotation_euler = (math.sin(a)*0.08, -math.cos(a)*0.08, 0); c.data.materials.append(mcable); par(c, globo)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.1, location=(0, 0, 0.9))
cap = bpy.context.object; smooth(cap); cap.data.materials.append(mcaps)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.15, depth=0.25, location=(0, 0, 0.3))
an = bpy.context.object; an.data.materials.append(mrojo)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.45, depth=0.4, location=(0, -1.0, 1.0))
ven = bpy.context.object; ven.rotation_euler.x = math.pi/2; ven.data.materials.append(mvid)
for o in (g, cue, cap, an, ven): par(o, globo)

# Avión comercial
mav = principled('avion', (0.95, 0.95, 0.96), 0.3, coat=0.5)
mavA = principled('avionA', (0.05, 0.2, 0.6), 0.3)
avion = bpy.data.objects.new('AVION', None); sc.collection.objects.link(avion)
def av(op, mat, loc, rot=(0, 0, 0), sca=(1, 1, 1), **kw):
    op(location=loc, **kw); o = bpy.context.object; o.rotation_euler = rot; o.scale = sca
    o.data.materials.append(mat); smooth(o); par(o, avion); return o
av(bpy.ops.mesh.primitive_cylinder_add, mav, (0, 0, 0), (0, math.pi/2, 0), (1, 1, 1), vertices=48, radius=0.32, depth=6)
av(bpy.ops.mesh.primitive_uv_sphere_add, mav, (3, 0, 0), (0, 0, 0), (0.9, 0.32, 0.32), segments=32, ring_count=16, radius=1)
av(bpy.ops.mesh.primitive_cone_add, mav, (-3.6, 0, 0.05), (0, -math.pi/2, 0), (1, 1, 1), vertices=32, radius1=0.32, radius2=0.08, depth=1.4)
av(bpy.ops.mesh.primitive_cube_add, mav, (0.2, 0, -0.1), (0, 0, 0), (0.9, 4.2, 0.05), size=1)
av(bpy.ops.mesh.primitive_cube_add, mavA, (-3.7, 0, 0.7), (0, 0.5, 0), (0.6, 0.05, 0.75), size=1)
av(bpy.ops.mesh.primitive_cube_add, mav, (-3.7, 0, 0.15), (0, 0, 0), (0.45, 1.6, 0.04), size=1)
for y in (-1.4, 1.4):
    av(bpy.ops.mesh.primitive_cylinder_add, mavA, (0.5, y, -0.35), (0, math.pi/2, 0), (1, 1, 1), vertices=32, radius=0.16, depth=0.9)
av(bpy.ops.mesh.primitive_cube_add, mavA, (0, 0, -0.05), (0, 0, 0), (5.6, 0.33, 0.06), size=1)

# Estación Espacial
mpan = principled('panel', (0.6, 0.42, 0.1), 0.25, metal=0.9)
mpanB = principled('panelB', (0.06, 0.12, 0.4), 0.2, metal=0.2, emis=(0.05, 0.12, 0.45), ems=2.0)
mmod = principled('modulo', (0.85, 0.85, 0.85), 0.35, metal=0.6)
iss = bpy.data.objects.new('ISS', None); sc.collection.objects.link(iss)
def ia(op, mat, loc, rot=(0, 0, 0), sca=(1, 1, 1), **kw):
    op(location=loc, **kw); o = bpy.context.object; o.rotation_euler = rot; o.scale = sca
    o.data.materials.append(mat); par(o, iss); return o
ia(bpy.ops.mesh.primitive_cube_add, mmod, (0, 0, 0), sca=(10.8, 0.35, 0.35), size=1)
for x in (-0.5, 0.6, 1.6):
    ia(bpy.ops.mesh.primitive_cylinder_add, mmod, (x, 0, 0), (math.pi/2, 0, 0), vertices=32, radius=0.3, depth=3)
for sx in (-4.6, -3.3, 3.3, 4.6):
    for sy in (-1, 1):
        ia(bpy.ops.mesh.primitive_cube_add, mpanB, (sx, sy * 3.4, 0), sca=(1.15, 6.2, 0.02), size=1)
        ia(bpy.ops.mesh.primitive_cube_add, mpan, (sx, sy * 3.4, -0.015), sca=(1.2, 6.25, 0.012), size=1)
        ia(bpy.ops.mesh.primitive_cylinder_add, mpan, (sx, sy * 0.4, 0), (math.pi/2, 0, 0), vertices=8, radius=0.06, depth=0.8)
for x in (-1.6, 2.4):
    ia(bpy.ops.mesh.primitive_cube_add, mmod, (x, 0, 1.0), sca=(0.9, 0.02, 1.6), size=1)

# ---------- mundo (cielo según altura) ----------
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld')
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sep.inputs[0])
cr = nt.nodes.new('ShaderNodeValToRGB')  # cielo de día: horizonte claro -> cenit azul
e = cr.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.75, 0.85, 1.0, 1)
e[1].position = 0.45; e[1].color = (0.08, 0.28, 0.85, 1)
cr2 = nt.nodes.new('ShaderNodeValToRGB')  # estratósfera: banda azul fina y negro
e2 = cr2.color_ramp.elements
e2[0].position = 0.0; e2[0].color = (0.25, 0.5, 1.0, 1)
e2[1].position = 0.12; e2[1].color = (0.0, 0.0, 0.01, 1)
link(nt, sep.outputs[2], cr.inputs[0]); link(nt, sep.outputs[2], cr2.inputs[0])
# estrellas
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 900; vor.feature = 'F1'
link(nt, tc.outputs['Generated'], vor.inputs['Vector'])
st = nt.nodes.new('ShaderNodeMapRange'); st.inputs[1].default_value = 0.0; st.inputs[2].default_value = 0.06
st.inputs[3].default_value = 3.0; st.inputs[4].default_value = 0.0
link(nt, vor.outputs['Distance'], st.inputs[0])
wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); link(nt, tc.outputs['Generated'], wn.inputs['Vector'])
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.85
link(nt, vor.outputs['Color'], gt.inputs[0])
sm = nt.nodes.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'
link(nt, st.outputs[0], sm.inputs[0]); link(nt, gt.outputs[0], sm.inputs[1])
addst = nt.nodes.new('ShaderNodeMix'); addst.data_type = 'RGBA'; addst.blend_type = 'ADD'; addst.inputs['Factor'].default_value = 1
link(nt, cr2.outputs[0], addst.inputs[6]); link(nt, sm.outputs[0], addst.inputs[7])
mixw = nt.nodes.new('ShaderNodeMix'); mixw.data_type = 'RGBA'
link(nt, cr.outputs[0], mixw.inputs[6]); link(nt, addst.outputs[2], mixw.inputs[7])
bg = nt.nodes.new('ShaderNodeBackground')
link(nt, mixw.outputs[2], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])
fac = mixw.inputs['Factor']
strn = bg.inputs['Strength']

# Sol
sun = bpy.data.lights.new('sol', 'SUN'); sun.energy = 5; sun.angle = math.radians(1.5); sun.color = (1, 0.97, 0.92)
so = bpy.data.objects.new('sol', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(62), 0, math.radians(-70))

# ---------- cámara y animación ----------
cam = bpy.data.cameras.new('cam'); cam.lens = 22; cam.clip_start = 0.3; cam.clip_end = 3e6
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co

GLOBO_MAX = P.get('globo_max', 38969)
avion_f = P.get('avion_f', [0, 0])
iss_alt = 400000
iss.location = (40, 120, iss_alt * U)

def smoothstep(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

co.rotation_mode = 'QUATERNION'
ISS = Vector(iss.location)
prevq = None
def lerp(a, b, x): return a + (b - a) * x
for f in list(range(1, NF + 1, 2)) + [NF]:
    A = alts[f - 1]; z = A * U; zb = min(A, GLOBO_MAX) * U; t = f / FPS
    globo.location = (0, 0, zb); globo.rotation_euler = (0, 0, 0.05 * t)
    globo.keyframe_insert('location', frame=f); globo.keyframe_insert('rotation_euler', frame=f)
    lg = math.log10(max(A, 1))
    k = smoothstep((lg - 3.3) / 1.3)      # 2 km -> 40 km
    ks = smoothstep((lg - 4.6) / 0.9)     # espacio
    ki = smoothstep((lg - 5.3) / 0.3)     # llegada a la estación
    intro = smoothstep(t / 4.0)
    ang = math.radians(-18) + 0.010 * t
    dist = lerp(16, 38, intro) + 16 * k
    h = lerp(1.0, 4.0, intro) + 14 * k
    T = Vector((0, 0, zb + 9 - 5 * k))
    if A > GLOBO_MAX:
        # la cámara sigue subiendo sola y mira hacia la Tierra
        T = Vector((0, 0, z + 9 - 5)) + Vector((0, 0, -60 * ks))
    pos = T + Vector((-dist * math.sin(ang), -dist * math.cos(ang), h + 20 * ks))
    if ki > 0:
        pI = ISS + Vector((-8, -11, 3.5)); tI = ISS + Vector((0, 0, -1.5))
        pos = pos.lerp(pI, ki); T = T.lerp(tI, ki)
    q = (T - pos).to_track_quat('-Z', 'Y')
    if prevq is not None and prevq.dot(q) < 0: q.negate()
    prevq = q.copy()
    co.location = pos; co.rotation_quaternion = q
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f)
    cam.clip_start = 0.3 + 12 * k * (1 - ki) + 40 * ks * (1 - ki); cam.keyframe_insert('clip_start', frame=f)
    sky = smoothstep((lg - 4.0) / 0.75)
    fac.default_value = sky; fac.keyframe_insert('default_value', frame=f)
    strn.default_value = 1.0 - 0.3 * sky; strn.keyframe_insert('default_value', frame=f)

# Ocultar terreno / capas al subir mucho (con keyframes de visibilidad)
def vis(o, ranges):
    for f in range(1, NF + 1, 15):
        A = alts[f - 1]
        on = any(a <= A <= b for a, b in ranges)
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)
        o.hide_viewport = not on; o.keyframe_insert('hide_viewport', frame=f)
for o in [terr, ever]:
    vis(o, [(0, 21000)])
for o in capas:
    vis(o, [(0, 21000)])
vis(nubesG, [(18000, 1e9)])
vis(atm, [(15000, 1e9)])
vis(tierra, [(15000, 1e9)])
vis(iss, [(150000, 1e9)])

# Avión cruza durante su frase
f0, f1 = avion_f
if f1 > f0:
    for f in list(range(max(1, f0 - 1), f1 + 1, 3)) + [f1]:
        A = alts[min(NF, max(1, f)) - 1]
        x = -90 + 180 * (f - f0) / max(1, (f1 - f0)) if f >= f0 else -90
        avion.location = (x * 0.7, 14, min(A, GLOBO_MAX) * U + 16)
        avion.keyframe_insert('location', frame=f)
    avion.scale = (3.2, 3.2, 3.2)
    vis_frames = [(1, True), (f0 - 2, True), (f0 - 1, False), (f1 + 1, False), (f1 + 2, True)]
    for f, hid in vis_frames:
        if f >= 1:
            avion.hide_render = hid; avion.keyframe_insert('hide_render', frame=f)
            for ch in avion.children:
                ch.hide_render = hid; ch.keyframe_insert('hide_render', frame=f)
for fc_owner in [co, globo, avion]:
    ad = fc_owner.animation_data
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except Exception:
            pass

for o_ in (tierra, nubesG, atm) + tuple(capas):
    o_.visible_shadow = False
sc.frame_start = P.get('f_ini', 1); sc.frame_end = P.get('f_fin', NF)
# ---------- render ----------
eng = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
if TEST:
    try:
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = True
    except Exception:
        sc.render.engine = eng
    res = float(argv[4]) if len(argv) > 4 else 0.25
    sc.render.resolution_percentage = int(res * 100)
    for fr in [int(x) for x in argv[3].split(',')]:
        sc.frame_set(fr)
        sc.render.filepath = OUT + '_%04d.png' % fr
        bpy.ops.render.render(write_still=True)
else:
    sc.render.engine = eng
    ee = sc.eevee
    for k, v in [('taa_render_samples', 10), ('use_shadows', True), ('use_raytracing', False), ('shadow_resolution_scale', 0.5)]:
        try: setattr(ee, k, v)
        except Exception: pass
    sc.render.use_motion_blur = False
    im = sc.render.image_settings
    try: im.media_type = 'VIDEO'
    except Exception: pass
    im.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'HIGH'
    sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
    sc.render.filepath = OUT
    bpy.ops.render.render(animation=True)
print('LISTO_RENDER')
