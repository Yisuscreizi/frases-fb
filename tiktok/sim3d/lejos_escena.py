# Escena 3D "¿Qué tan lejos?" — se renderiza en la PC (Eevee + RTX).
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


# ================= ESCENA: ¿Qué tan lejos hemos llegado? =================
P = json.load(open(argv[0])); OUT = argv[1]
TEST = len(argv) > 2 and argv[2] == 'test'
FPS = 30; NF = P['nf']
sc.frame_start = 1; sc.frame_end = NF
SEG = P['seg']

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

def mat_planeta(name, cols, scale=3.0, detail=12, bumpS=0.4, emis=None):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = 0.6
    link(nt, tc.outputs['Generated'], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, cols); link(nt, n.outputs['Fac'], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.9
    link(nt, cr.outputs[0], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = bumpS
    link(nt, n.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
    return m
def crater_mat(name):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 14
    link(nt, tc.outputs['Generated'], v.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; n.inputs['Detail'].default_value = 12
    link(nt, tc.outputs['Generated'], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.3, (0.22, 0.22, 0.22)), (0.7, (0.62, 0.61, 0.6))])
    link(nt, n.outputs['Fac'], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.95
    link(nt, cr.outputs[0], b.inputs['Base Color'])
    rc = nt.nodes.new('ShaderNodeMapRange'); rc.inputs[1].default_value = 0.0; rc.inputs[2].default_value = 0.25
    link(nt, v.outputs['Distance'], rc.inputs[0])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6
    link(nt, rc.outputs[0], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
    return m

# Sets separados en el espacio (unidades libres, todo a escala "de cine")
def esfera(loc, r, mat, seg=128):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; smooth(o); o.data.materials.append(mat); return o

# SET Tierra (0,0,0)
R = 1000.0
tierra = esfera((0, 0, 0), R, mat_tierra(), 192)
nubT = esfera((0, 0, 0), R * 1.006, mat_nubes(1.2 / R, 0.56, 'nubT'), 192); nubT.parent = tierra
atmT = esfera((0, 0, 0), R * 1.03, mat_atmosfera(), 192)
# ISS cerca
def estacion(loc):
    iss = nuevo_grupo('ISS', loc)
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
    return iss
iss = estacion((0, 0, R + 63))

# SET Luna (lejos)
L0 = Vector((60000, 0, 0))
luna = esfera(L0, 270, crater_mat('luna'), 192)
tierraLejos = esfera(L0 + Vector((-2600, 9000, 900)), 260, mat_tierra(), 96)
# Superficie lunar con módulo y bandera
LS = Vector((60000, 0, 5000))
suelo = prim(bpy.ops.mesh.primitive_plane_add, crater_mat('sueloL'), None, LS, sca=(400, 400, 1), size=2, sm=False)
sub = suelo.modifiers.new('s', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = 6; sub.render_levels = 6
tx = bpy.data.textures.new('lunaD', 'CLOUDS'); tx.noise_scale = 18
dd = suelo.modifiers.new('d', 'DISPLACE'); dd.texture = tx; dd.strength = 4
mOro = M('oro', (0.9, 0.65, 0.15), 0.25, 0.95); mGris = M('gris', (0.6, 0.6, 0.62), 0.4, 0.7); mBlanco = M('blancoT', (0.95, 0.95, 0.95), 0.6)
lem = nuevo_grupo('LEM', LS + Vector((0, 0, 2.2)))
prim(bpy.ops.mesh.primitive_cylinder_add, mOro, lem, (0, 0, 0), vertices=8, radius=2.0, depth=1.7, sm=False)
prim(bpy.ops.mesh.primitive_cube_add, mGris, lem, (0, 0, 1.8), sca=(2.6, 2.6, 1.8), size=1, sm=False)
for a in range(4):
    an = a * math.pi / 2 + math.pi / 4
    prim(bpy.ops.mesh.primitive_cylinder_add, mGris, lem, (math.cos(an) * 2.4, math.sin(an) * 2.4, -1.2), (math.sin(an) * 0.5, -math.cos(an) * 0.5, 0), vertices=8, radius=0.08, depth=3)
    prim(bpy.ops.mesh.primitive_cylinder_add, mGris, lem, (math.cos(an) * 3.1, math.sin(an) * 3.1, -2.4), vertices=16, radius=0.4, depth=0.1)
band = nuevo_grupo('BANDERA', LS + Vector((5, -3, 0)))
prim(bpy.ops.mesh.primitive_cylinder_add, mGris, band, (0, 0, 1.6), vertices=8, radius=0.04, depth=3.4)
prim(bpy.ops.mesh.primitive_cube_add, M('bandera', (0.75, 0.1, 0.1), 0.6), band, (0.75, 0, 2.85), sca=(1.5, 0.02, 0.9), size=1, sm=False)
astro = nuevo_grupo('ASTRO', LS + Vector((3.5, -5, 0)))
prim(bpy.ops.mesh.primitive_uv_sphere_add, mBlanco, astro, (0, 0, 1.25), sca=(0.32, 0.26, 0.45), segments=24, ring_count=12, radius=1)
prim(bpy.ops.mesh.primitive_uv_sphere_add, mBlanco, astro, (0, 0, 1.95), segments=24, ring_count=12, radius=0.24)
prim(bpy.ops.mesh.primitive_uv_sphere_add, mOro, astro, (0.13, 0, 1.97), sca=(0.6, 0.85, 0.7), segments=24, ring_count=12, radius=0.2)
prim(bpy.ops.mesh.primitive_cube_add, mBlanco, astro, (-0.33, 0, 1.35), sca=(0.25, 0.45, 0.55), size=1)
for y in (-0.13, 0.13):
    prim(bpy.ops.mesh.primitive_cylinder_add, mBlanco, astro, (0, y, 0.45), vertices=12, radius=0.11, depth=0.9)
    prim(bpy.ops.mesh.primitive_cylinder_add, mBlanco, astro, (0.05, y * 3, 1.3), (0.2 if y > 0 else -0.2, 0.3, 0), vertices=12, radius=0.08, depth=0.75)

# SET Marte
MA = Vector((120000, 0, 0))
marte = esfera(MA, 520, mat_planeta('marte', [(0.3, (0.45, 0.15, 0.06)), (0.5, (0.72, 0.32, 0.12)), (0.68, (0.85, 0.55, 0.3))], 4.0, 14, 0.6), 192)
# SET Sol
SO = Vector((-60000, 0, 0))
def mat_sol():
    m, nt, out = nodes_mat('solM')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); link(nt, tc.outputs['Generated'], mp.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 12; n.inputs['Roughness'].default_value = 0.65
    link(nt, mp.outputs[0], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.35, (1.0, 0.25, 0.0)), (0.55, (1.0, 0.6, 0.08)), (0.75, (1.0, 0.95, 0.6))])
    link(nt, n.outputs['Fac'], cr.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = 6
    link(nt, cr.outputs[0], em.inputs[0]); link(nt, em.outputs[0], out.inputs[0])
    return m, mp
msol, msol_map = mat_sol()
solO = esfera(SO, 1200, msol, 128); solO.visible_shadow = False
# corona
mc, ntc, outc = nodes_mat('corona')
lw = ntc.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.5
emc = ntc.nodes.new('ShaderNodeEmission'); emc.inputs[0].default_value = (1, 0.55, 0.15, 1); emc.inputs[1].default_value = 4
trc = ntc.nodes.new('ShaderNodeBsdfTransparent'); mxc = ntc.nodes.new('ShaderNodeMixShader')
inv = ntc.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; link(ntc, lw.outputs['Facing'], inv.inputs[1])
pw = ntc.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2; link(ntc, inv.outputs[0], pw.inputs[0])
link(ntc, pw.outputs[0], mxc.inputs[0]); link(ntc, trc.outputs[0], mxc.inputs[1]); link(ntc, emc.outputs[0], mxc.inputs[2]); link(ntc, mxc.outputs[0], outc.inputs[0])
try: mc.surface_render_method = 'BLENDED'
except Exception: pass
cor = esfera(SO, 1500, mc, 96); cor.visible_shadow = False

# SET Voyager (oscuridad total)
VO = Vector((0, 120000, 0))
voy = nuevo_grupo('VOYAGER', VO)
mDish = M('dish', (0.92, 0.92, 0.9), 0.35, 0.3); mBus = M('bus', (0.35, 0.32, 0.3), 0.4, 0.8)
d_ = prim(bpy.ops.mesh.primitive_uv_sphere_add, mDish, voy, (0, 0, 1.0), sca=(1.8, 1.8, 0.3), segments=48, ring_count=24, radius=1)
prim(bpy.ops.mesh.primitive_cylinder_add, mBus, voy, (0, 0, 0.1), vertices=10, radius=0.9, depth=0.8, sm=False)
prim(bpy.ops.mesh.primitive_cylinder_add, mOro, voy, (0.95, 0, 0.1), (0, math.pi/2, 0), vertices=32, radius=0.35, depth=0.05, sm=False)
for a in (0, 2.3, 4.2):
    prim(bpy.ops.mesh.primitive_cylinder_add, mBus, voy, (math.cos(a) * 3, math.sin(a) * 3, -0.2), (0, math.pi/2, a), vertices=6, radius=0.05, depth=5.5, sm=False)
prim(bpy.ops.mesh.primitive_cylinder_add, mBus, voy, (0, -1.8, -0.6), (0.6, 0, 0), vertices=8, radius=0.25, depth=1.6, sm=False)
solLejos = esfera(VO + Vector((-3000, 9000, 500)), 6, M('estrellaS', (1, 1, 1), 0.5, 0, (1, 0.95, 0.8), 80), 24)

for o_ in (tierra, nubT, atmT, luna, marte, solO, cor):
    o_.visible_shadow = False
# ---------- mundo: negro con estrellas ----------
w = bpy.data.worlds.new('espacio'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord')
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 700; link(nt, tc.outputs['Generated'], vor.inputs['Vector'])
st = nt.nodes.new('ShaderNodeMapRange'); st.inputs[1].default_value = 0.0; st.inputs[2].default_value = 0.07; st.inputs[3].default_value = 4.0; st.inputs[4].default_value = 0.0
link(nt, vor.outputs['Distance'], st.inputs[0])
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.8; link(nt, vor.outputs['Color'], gt.inputs[0])
sm_ = nt.nodes.new('ShaderNodeMath'); sm_.operation = 'MULTIPLY'; link(nt, st.outputs[0], sm_.inputs[0]); link(nt, gt.outputs[0], sm_.inputs[1])
neb = nt.nodes.new('ShaderNodeTexNoise'); neb.inputs['Scale'].default_value = 2.5; link(nt, tc.outputs['Generated'], neb.inputs['Vector'])
nc = nt.nodes.new('ShaderNodeValToRGB'); rampa(nc, [(0.45, (0.0, 0.0, 0.004)), (0.75, (0.03, 0.012, 0.05))]); link(nt, neb.outputs['Fac'], nc.inputs[0])
add = nt.nodes.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs['Factor'].default_value = 1
link(nt, nc.outputs[0], add.inputs[6]); link(nt, sm_.outputs[0], add.inputs[7])
bg = nt.nodes.new('ShaderNodeBackground'); link(nt, add.outputs[2], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])

sun = bpy.data.lights.new('sol', 'SUN'); sun.energy = 5; sun.angle = math.radians(1.0)
so = bpy.data.objects.new('sol', sun); sc.collection.objects.link(so)
cam = bpy.data.cameras.new('cam'); cam.lens = 26; cam.clip_start = 0.1; cam.clip_end = 1e6
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co; co.rotation_mode = 'QUATERNION'
prevq = [None]
def camara(f, pos, tgt):
    q = (tgt - pos).to_track_quat('-Z', 'Y')
    if prevq[0] is not None and prevq[0].dot(q) < 0: q.negate()
    prevq[0] = q.copy()
    co.location = pos; co.rotation_quaternion = q
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f)
    clip = 0.1 if (pos - tgt).length < 200 else 2.0
    cam.clip_start = clip; cam.keyframe_insert('clip_start', frame=f)
def luz(f, rx, rz):
    so.rotation_euler = (math.radians(rx), 0, math.radians(rz)); so.keyframe_insert('rotation_euler', frame=f)
def lerp(a, b, x): return a + (b - a) * x
def ss(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

for nombre, f0, f1_ in SEG:
    dur = (f1_ - f0) / FPS
    for f in range(f0, f1_ + 1):
        t = (f - f0) / FPS; u = ss(t / max(dur, 0.1)); ul = t / max(dur, 0.1)
        if nombre == 'tierra':
            a = math.radians(-30 + 25 * ul)
            pos = Vector((math.sin(a) * 2900, -math.cos(a) * 2900, 900 - 300 * ul)); camara(f, pos, Vector((0, 0, 150))); luz(f, 70, -60)
        elif nombre == 'alejarse':
            d = lerp(2600, 5200, u); pos = Vector((-800, -d, 600 + 600 * u)); camara(f, pos, Vector((0, 0, 0))); luz(f, 70, -60)
        elif nombre == 'iss':
            c = iss.location
            pos = Vector(c) + Vector((-14 + 10 * ul, -18, 5)); camara(f, pos, Vector(c) + Vector((0, 0, -3))); luz(f, 60, -40)
        elif nombre == 'luna':
            a = math.radians(10 * ul)
            pos = L0 + Vector((-420 + 120 * ul, -900, 120)); camara(f, pos, L0 + Vector((0, 0, 0))); luz(f, 80, 30)
        elif nombre == 'apolo':
            pos = LS + Vector((-14 + 9 * ul, -13, 4.5)); camara(f, pos, LS + Vector((2, 0, 2.2))); luz(f, 65, 70)
        elif nombre == 'marte':
            a = math.radians(-20 + 20 * ul)
            pos = MA + Vector((math.sin(a) * 1500, -math.cos(a) * 1500, 300)); camara(f, pos, MA + Vector((0, 0, 60))); luz(f, 75, -50)
        elif nombre == 'sol':
            pos = SO + Vector((-1200 + 700 * ul, -4200 + 400 * ul, 400)); camara(f, pos, SO + Vector((0, 0, 0))); luz(f, 90, 0)
            msol_map.inputs['Location'].default_value = (t * 0.04, 0, t * 0.02); msol_map.inputs['Location'].keyframe_insert('default_value', frame=f)
        elif nombre == 'voyager':
            a = math.radians(30 + 40 * ul)
            pos = VO + Vector((math.sin(a) * 9, -math.cos(a) * 9, 2.5)); camara(f, pos, VO + Vector((0, 0, 0.5))); luz(f, 80, 160)
            voy.rotation_euler = (0, 0, 0.05 * t); voy.keyframe_insert('rotation_euler', frame=f)
        elif nombre == 'disco':
            pos = VO + Vector((3.2, -1.6 + 0.6 * ul, 0.5)); camara(f, pos, VO + Vector((0.95, 0, 0.1))); luz(f, 80, 160)
        elif nombre == 'estrella':
            d = lerp(10, 400, u * u)
            pos = VO + Vector((d * 0.25, -d, d * 0.12 + 2)); camara(f, pos, VO + Vector((-3000, 9000, 500)) * 0.0 + VO); luz(f, 80, 160)

def todas_fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except Exception:
        out = []
        try:
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags: out += list(cb.fcurves)
        except Exception: pass
        return out
for idb in [o for o in bpy.data.objects] + [bpy.data.cameras['cam'], msol.node_tree]:
    for fc in todas_fcurves(idb):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# cortes: en el primer frame de cada segmento la cámara salta (constante en el frame anterior)
for idb in [co, so, bpy.data.cameras['cam']]:
    for fc in todas_fcurves(idb):
        for kp in fc.keyframe_points:
            fr_ = int(round(kp.co.x))
            if any(fr_ == s[2] for s in SEG): kp.interpolation = 'CONSTANT'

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
