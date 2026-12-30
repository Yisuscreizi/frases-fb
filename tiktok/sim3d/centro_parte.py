
# ================= ESCENA: cavar hasta el centro de la Tierra =================
P = json.load(open(argv[0])); OUT = argv[1]
TEST = len(argv) > 2 and argv[2] == 'test'
FPS = 30; NF = P['nf']
sc.frame_start = 1; sc.frame_end = NF
SEG = P['seg']
import bmesh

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
def roca(name, c1, c2, scale=0.8, bumpS=0.5):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 12
    link(nt, tc.outputs['Object'], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.35, c1), (0.7, c2)]); link(nt, n.outputs['Fac'], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.9
    link(nt, cr.outputs[0], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = bumpS
    link(nt, n.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
    return m

# ---------- TIERRA CORTADA (centro en C0) ----------
C0 = Vector((0, 0, 0)); RT = 1000.0
R = RT
def mat_capas():
    m, nt, out = nodes_mat('capas')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; link(nt, tc.outputs['Object'], ln.inputs[0])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = RT; link(nt, ln.outputs['Value'], dv.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 0.012; n.inputs['Detail'].default_value = 8
    link(nt, tc.outputs['Object'], n.inputs['Vector'])
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MULTIPLY_ADD'; mn.inputs[1].default_value = 0.03; mn.inputs[2].default_value = -0.015
    link(nt, n.outputs['Fac'], mn.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; link(nt, dv.outputs[0], ad.inputs[0]); link(nt, mn.outputs[0], ad.inputs[1])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'LINEAR'
    rampa(cr, [(0.0, (1.0, 0.97, 0.75)), (0.18, (1.0, 0.85, 0.35)), (0.195, (1.0, 0.55, 0.08)), (0.53, (0.95, 0.35, 0.03)),
               (0.548, (0.75, 0.12, 0.02)), (0.75, (0.55, 0.08, 0.02)), (0.975, (0.35, 0.06, 0.02)), (0.985, (0.32, 0.22, 0.14)), (1.0, (0.25, 0.18, 0.12))])
    link(nt, ad.outputs[0], cr.inputs[0])
    # emisión más fuerte en el núcleo
    em_s = nt.nodes.new('ShaderNodeMapRange'); em_s.inputs[1].default_value = 0.0; em_s.inputs[2].default_value = 0.6
    em_s.inputs[3].default_value = 4.0; em_s.inputs[4].default_value = 0.6
    link(nt, dv.outputs[0], em_s.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); link(nt, cr.outputs[0], em.inputs[0]); link(nt, em_s.outputs[0], em.inputs[1])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8; link(nt, cr.outputs[0], b.inputs['Base Color'])
    add = nt.nodes.new('ShaderNodeAddShader'); link(nt, em.outputs[0], add.inputs[0]); link(nt, b.outputs[0], add.inputs[1])
    link(nt, add.outputs[0], out.inputs[0])
    return m
mcap = mat_capas()
# superficie con el octante quitado (x>0, y<0, z>0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=RT, location=C0)
tierra = bpy.context.object; smooth(tierra); tierra.data.materials.append(mat_tierra())
bm = bmesh.new(); bm.from_mesh(tierra.data)
dl = [f for f in bm.faces if (lambda c: c.x > 0 and c.y < 0 and c.z > 0)(f.calc_center_median())]
bmesh.ops.delete(bm, geom=dl, context='FACES'); bm.to_mesh(tierra.data); bm.free()
# 3 cuartos de disco en los planos del corte
def cuarto(eje):
    me = bpy.data.meshes.new('corte'); bm = bmesh.new(); NR, NA = 90, 48; vs = {}
    for i in range(NR + 1):
        r = RT * i / NR
        for j in range(NA + 1):
            a = (math.pi / 2) * j / NA; u, v = r * math.cos(a), r * math.sin(a)
            p = {'y': (u, 0, v), 'x': (0, -u, v), 'z': (u, -v, 0)}[eje]
            vs[i, j] = bm.verts.new(p)
    for i in range(NR):
        for j in range(NA):
            q = [vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]]
            try: bm.faces.new(q)
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('corte_' + eje, me); sc.collection.objects.link(o); o.data.materials.append(mcap); return o
cortes = [cuarto('y'), cuarto('x'), cuarto('z')]
nubC = None
atmC = None
# túnel de lado a lado (línea oscura en la cara y=0) y cápsula que cae
mT = M('tunel', (0.02, 0.02, 0.02), 0.9)
tunel = prim(bpy.ops.mesh.primitive_cube_add, mT, None, (20, -0.8, RT / 2), sca=(14, 1.2, RT * 1.01), size=1, sm=False)
tunel.hide_render = True
capsula = prim(bpy.ops.mesh.primitive_uv_sphere_add, M('capsula', (1, 1, 1), 0.3, 0, (0.3, 0.8, 1.0), 6), None, (14, -4, RT), segments=24, ring_count=12, radius=22)
capsula.hide_render = True
marca = prim(bpy.ops.mesh.primitive_cone_add, M('marca', (1, 0.05, 0.05), 0.4, 0, (1, 0.1, 0.1), 3), None, (0, -1, RT + 40), (math.pi, 0, 0), vertices=24, radius1=18, depth=50)

# Líneas de campo magnético (Tierra entera, set aparte)
CM = Vector((0, 60000, 0))
tierraM = prim(bpy.ops.mesh.primitive_uv_sphere_add, mat_tierra(), None, CM, segments=128, ring_count=64, radius=RT)
mcampo = M('campo', (0.2, 0.6, 1.0), 0.5, 0, (0.2, 0.6, 1.0), 5)
lineas = []
for k in range(12):
    phi = k * math.pi / 6
    for L in (1.6, 2.3, 3.2):
        cu = bpy.data.curves.new('campo', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 5; cu.bevel_resolution = 2
        sp = cu.splines.new('POLY'); pts = []
        for s in range(61):
            lat = -math.acos(math.sqrt(1 / L)) + 2 * math.acos(math.sqrt(1 / L)) * s / 60
            r = RT * L * math.cos(lat) ** 2
            pts.append((r * math.cos(lat) * math.cos(phi), r * math.cos(lat) * math.sin(phi), r * math.sin(lat)))
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        o = bpy.data.objects.new('linea', cu); sc.collection.objects.link(o); o.location = CM; o.data.materials.append(mcampo); lineas.append(o)

# ---------- SET superficie: persona con pala (lejos) ----------
S0 = Vector((-60000, 0, 0))
pasto = prim(bpy.ops.mesh.primitive_plane_add, mat_terreno(), None, S0, sca=(400, 400, 1), size=2, sm=False)
hoyo = prim(bpy.ops.mesh.primitive_cylinder_add, M('hoyo', (0.03, 0.02, 0.01), 0.9), None, S0 + Vector((1.2, 0, 0.0)), vertices=32, radius=0.7, depth=0.02, sm=False)
tierraMont = prim(bpy.ops.mesh.primitive_uv_sphere_add, roca('montonT', (0.25, 0.16, 0.08), (0.4, 0.27, 0.15), 3), None, S0 + Vector((2.6, 0.8, 0)), sca=(0.8, 0.7, 0.35), segments=24, ring_count=12, radius=1)
def maniqui(nombre, cTorso, cPierna, cPiel=(0.75, 0.55, 0.4)):
    g = nuevo_grupo(nombre)
    mt = M(nombre + 't', cTorso, 0.6); mp = M(nombre + 'p', cPierna, 0.7); mk = M(nombre + 'k', cPiel, 0.5)
    cuerpo = pivote(nombre + 'c', g, (0, 0, 0))
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mt, cuerpo, (0, 0, 1.3), sca=(0.2, 0.28, 0.36), segments=24, ring_count=12, radius=1)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mk, cuerpo, (0, 0, 1.78), segments=24, ring_count=12, radius=0.14)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, M('casco', (1, 0.75, 0.05), 0.3), cuerpo, (0, 0, 1.86), sca=(1, 1, 0.6), segments=24, ring_count=12, radius=0.16)
    for y in (0.13, -0.13):
        prim(bpy.ops.mesh.primitive_cylinder_add, mp, cuerpo, (0, y, 0.48), vertices=12, radius=0.08, depth=0.95)
    brazos = pivote(nombre + 'b', cuerpo, (0, 0, 1.5))
    for y in (0.28, -0.28):
        prim(bpy.ops.mesh.primitive_cylinder_add, mk, brazos, (0.25, y * 0.8, -0.1), (0, 1.2, 0), vertices=10, radius=0.05, depth=0.6)
    pala = pivote(nombre + 'pala', brazos, (0.5, 0, -0.2))
    prim(bpy.ops.mesh.primitive_cylinder_add, M('palo', (0.45, 0.3, 0.15), 0.7), pala, (0.2, 0, -0.4), (0, 0.5, 0), vertices=8, radius=0.03, depth=1.3)
    prim(bpy.ops.mesh.primitive_cube_add, M('fierro', (0.5, 0.5, 0.52), 0.4, 0.9), pala, (0.5, 0, -0.98), (0, 0.5, 0), sca=(0.25, 0.22, 0.02), size=1)
    return g, cuerpo, brazos
pers, pers_c, pers_b = maniqui('CAVADOR', (0.85, 0.35, 0.05), (0.15, 0.2, 0.35))
pers.location = S0

# ---------- SET mina (tiro vertical) ----------
MI = Vector((60000, 0, 0))
mRoca = roca('rocaMina', (0.18, 0.15, 0.12), (0.38, 0.33, 0.28), 0.6, 0.8)
H = 600
for dx, dy, sx, sy in ((6, 0, 0.5, 6), (-6, 0, 0.5, 6), (0, 6, 6, 0.5), (0, -6, 6, 0.5)):
    prim(bpy.ops.mesh.primitive_cube_add, mRoca, None, MI + Vector((dx, dy, -H / 2)), sca=(sx * 2, sy * 2, H), size=1, sm=False)
mLamp = M('lampara', (1, 0.8, 0.4), 0.3, 0, (1, 0.75, 0.35), 25)
for z in range(0, H, 14):
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mLamp, None, MI + Vector((-5.4, 0, -z)), segments=12, ring_count=6, radius=0.25)
    if z % 42 == 0:
        L = bpy.data.lights.new('lm', 'POINT'); L.energy = 600; L.color = (1, 0.75, 0.4); L.shadow_soft_size = 0.5
        lo = bpy.data.objects.new('lm', L); sc.collection.objects.link(lo); lo.location = MI + Vector((-4.5, 0, -z))
jaula = nuevo_grupo('JAULA', MI)
mMet = M('metal', (0.55, 0.55, 0.58), 0.35, 0.9)
for x in (-1.5, 1.5):
    for y in (-1.5, 1.5):
        prim(bpy.ops.mesh.primitive_cube_add, mMet, jaula, (x, y, 1.5), sca=(0.12, 0.12, 3), size=1, sm=False)
for z in (0.05, 3):
    prim(bpy.ops.mesh.primitive_cube_add, mMet, jaula, (0, 0, z), sca=(3.1, 3.1, 0.1), size=1, sm=False)
minero, minero_c, _ = maniqui('MINERO', (0.9, 0.5, 0.05), (0.15, 0.2, 0.35))
minero.parent = jaula; minero.location = (0, 0, 0.1)
cable = prim(bpy.ops.mesh.primitive_cylinder_add, mMet, jaula, (0, 0, 300), vertices=8, radius=0.05, depth=600, sm=False)

# ---------- SET Kola (pozo en la nieve) ----------
KO = Vector((0, -60000, 0))
nieve = prim(bpy.ops.mesh.primitive_plane_add, M('nieve', (0.92, 0.94, 0.98), 0.6), None, KO, sca=(600, 600, 1), size=2, sm=False)
torre = nuevo_grupo('TORRE', KO)
mRojo = M('torreR', (0.75, 0.1, 0.08), 0.5, 0.3)
for x in (-3, 3):
    for y in (-3, 3):
        prim(bpy.ops.mesh.primitive_cylinder_add, mRojo, torre, (x * 0.75, y * 0.75, 14), (math.atan2(-y, 40) * 0.3 * (1 if x > 0 else 1), 0, 0), vertices=8, radius=0.18, depth=28, sm=False)
for z in range(3, 28, 4):
    s = 3.2 - z * 0.06
    for a in range(4):
        prim(bpy.ops.mesh.primitive_cube_add, mRojo, torre, (math.cos(a * math.pi / 2) * s * 0.75, math.sin(a * math.pi / 2) * s * 0.75, z), (0, 0, a * math.pi / 2 + math.pi / 2), sca=(s * 1.5, 0.12, 0.12), size=1, sm=False)
prim(bpy.ops.mesh.primitive_cube_add, M('caseta', (0.5, 0.55, 0.6), 0.5), torre, (9, 0, 2.5), sca=(8, 6, 5), size=1, sm=False)
# pozo: tubo largo hacia abajo
pozo = prim(bpy.ops.mesh.primitive_cylinder_add, roca('rocaKola', (0.2, 0.14, 0.1), (0.42, 0.3, 0.22), 0.4, 0.9), None, KO + Vector((0, 0, -500)), vertices=48, radius=3.5, depth=1000, sm=True)
pozo.data.flip_normals() if hasattr(pozo.data, 'flip_normals') else None
fondo = prim(bpy.ops.mesh.primitive_cylinder_add, M('calorK', (1, 0.3, 0.05), 0.5, 0, (1, 0.3, 0.05), 8), None, KO + Vector((0, 0, -998)), vertices=48, radius=3.4, depth=0.5, sm=False)

# ---------- mundo ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sep.inputs[0])
cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.0, (0.78, 0.87, 1.0)), (0.45, (0.10, 0.32, 0.88))]); link(nt, sep.outputs[2], cr.inputs[0])
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 800; link(nt, tc.outputs['Generated'], vor.inputs['Vector'])
st = nt.nodes.new('ShaderNodeMapRange'); st.inputs[1].default_value = 0.0; st.inputs[2].default_value = 0.06; st.inputs[3].default_value = 3.0; st.inputs[4].default_value = 0.0
link(nt, vor.outputs['Distance'], st.inputs[0])
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.85; link(nt, vor.outputs['Color'], gt.inputs[0])
sm_ = nt.nodes.new('ShaderNodeMath'); sm_.operation = 'MULTIPLY'; link(nt, st.outputs[0], sm_.inputs[0]); link(nt, gt.outputs[0], sm_.inputs[1])
mixw = nt.nodes.new('ShaderNodeMix'); mixw.data_type = 'RGBA'; link(nt, cr.outputs[0], mixw.inputs[6]); link(nt, sm_.outputs[0], mixw.inputs[7])
bg = nt.nodes.new('ShaderNodeBackground'); link(nt, mixw.outputs[2], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])
fac = mixw.inputs['Factor']; strn = bg.inputs['Strength']
sun = bpy.data.lights.new('sol', 'SUN'); sun.energy = 4.5; sun.angle = math.radians(1.5)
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
    cam.clip_start = 0.1 if (pos - tgt).length < 300 else 2.0; cam.keyframe_insert('clip_start', frame=f)
def luz(f, rx, rz):
    so.rotation_euler = (math.radians(rx), 0, math.radians(rz)); so.keyframe_insert('rotation_euler', frame=f)
def cielo(f, v, s=1.0):
    fac.default_value = v; fac.keyframe_insert('default_value', frame=f); strn.default_value = s; strn.keyframe_insert('default_value', frame=f)
def lerp(a, b, x): return a + (b - a) * x
def ss(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def vis(o, f, on):
    for h in [o] + list(o.children_recursive):
        h.hide_render = not on; h.keyframe_insert('hide_render', frame=f)
vis(capsula, 1, False); vis(tunel, 1, False)
D = Vector((1, -1, 1)).normalized()   # dirección del octante abierto
for nombre, f0, f1_ in SEG:
    dur = (f1_ - f0) / FPS
    vis(capsula, f0, nombre == 'caer'); vis(tunel, f0, nombre == 'caer')
    for o_ in [tierraM] + lineas: vis(o_, f0, nombre == 'iman')
    for f in range(f0, f1_ + 1):
        t = (f - f0) / FPS; u = ss(t / max(dur, 0.1)); ul = t / max(dur, 0.1)
        if nombre == 'cavar':
            ph = 2 * math.pi * 0.8 * t
            pers_b.rotation_euler = (0, 0.5 + 0.45 * math.sin(ph), 0); pers_b.keyframe_insert('rotation_euler', frame=f)
            pers_c.rotation_euler = (0, 0.25 + 0.15 * math.sin(ph), 0); pers_c.keyframe_insert('rotation_euler', frame=f)
            pos = S0 + Vector((-2.5 + 1.5 * ul, -3.6, 1.0 + 0.4 * ul)); camara(f, pos, S0 + Vector((1.0, 0, 0.6))); luz(f, 55, -50); cielo(f, 0)
        elif nombre == 'cortada':
            a = math.radians(-40 + 30 * ul)
            d = lerp(3400, 2900, u)
            pos = Vector((math.cos(a) * d, math.sin(a) * d, 1300)); camara(f, pos, Vector((0, 0, 80))); luz(f, 40, 20); cielo(f, 1, 1)
        elif nombre == 'mina':
            z = -lerp(5, 520, ul)
            jaula.location = MI + Vector((0, 0, z)); jaula.keyframe_insert('location', frame=f)
            pos = MI + Vector((3.8, -4.2, z + 4.2)); camara(f, pos, MI + Vector((0, 0, z + 1.2))); luz(f, 80, 0); cielo(f, 0, 0.05)
        elif nombre == 'kola':
            a = math.radians(-60 + 25 * ul)
            pos = KO + Vector((math.cos(a) * 55, math.sin(a) * 55, 9 + 6 * ul)); camara(f, pos, KO + Vector((0, 0, 12))); luz(f, 75, -30); cielo(f, 0, 0.9)
        elif nombre == 'kola2':
            z = -lerp(5, 980, u)
            pos = KO + Vector((0.4, -0.4, z)); camara(f, pos, KO + Vector((0, 0, z - 30))); luz(f, 75, -30); cielo(f, 0, 0.9)
        elif nombre == 'poquito':
            marca.location = D * 0 + Vector((0, -1, RT + 40)); marca.keyframe_insert('location', frame=f)
            d = lerp(140, 3200, u * u)
            pos = Vector((0, -d * 0.55, RT + 40 + d * 0.8)); camara(f, pos, Vector((0, 0, RT * (1 - u * 0.5)))); luz(f, 40, 20); cielo(f, 1, 1)
        elif nombre in ('manto', 'externo', 'interno'):
            r0, r1 = {'manto': (0.97, 0.62), 'externo': (0.53, 0.30), 'interno': (0.17, 0.02)}[nombre]
            r = RT * lerp(r0, r1, u)
            # cámara frente a la cara y=0, mirando el punto del radio r a 45°
            p = Vector((r * 0.707, 0, r * 0.707))
            pos = p + Vector((350, -1300, 150)) * (0.75 if nombre == 'interno' else 1.0)
            camara(f, pos, p); luz(f, 40, 20); cielo(f, 1, 1)
        elif nombre == 'iman':
            a = math.radians(-30 + 40 * ul)
            pos = CM + Vector((math.cos(a) * 7600, math.sin(a) * 7600, 1600)); camara(f, pos, CM); luz(f, 60, 60); cielo(f, 1, 1)
        elif nombre == 'caer':
            z = RT * (1 - ss(ul * 1.05)) + 20
            capsula.location = (20, -24, z); capsula.keyframe_insert('location', frame=f)
            pos = Vector((900, -2600, 900)); camara(f, pos, Vector((100, 0, 450))); luz(f, 40, 20); cielo(f, 1, 1)
        elif nombre == 'resumen':
            a = math.radians(-60 + 50 * ul)
            pos = Vector((math.cos(a) * 3100, math.sin(a) * 3100, 1600)); camara(f, pos, Vector((0, 0, 0))); luz(f, 40, 20); cielo(f, 1, 1)
for o_ in [tierra, tierraM] + cortes + lineas + [pasto, nieve, pozo]:
    o_.visible_shadow = False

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
for idb in [o for o in bpy.data.objects] + [cam, w.node_tree]:
    for fc in todas_fcurves(idb):
        for kp in fc.keyframe_points:
            fr_ = int(round(kp.co.x))
            kp.interpolation = 'CONSTANT' if (fc.data_path == 'hide_render' or any(fr_ == s[2] for s in SEG)) else 'LINEAR'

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
