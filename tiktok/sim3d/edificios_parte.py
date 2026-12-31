
# ================= ESCENA: lo más alto que hemos construido =================
random.seed(9)
if REAL:
    r_cielo_fisico(fuerza=1.0)
    r_neblina(0.00004, (0.78, 0.84, 0.95), centro=(1200, 2000, 0))
from mathutils import noise as mnoise
# Suelo ciudad + edificios en fila (x), todos en el plano z=0, escala real (1 BU = 1 m)
suelo = prim(bpy.ops.mesh.primitive_plane_add, mat_terreno(), None, (0, 0, -0.05), sca=(30000, 30000, 1), size=2, sm=False)
mCalle = M('calle', (0.08, 0.08, 0.09), 0.8)
prim(bpy.ops.mesh.primitive_plane_add, mCalle, None, (1500, -120, 0.0), sca=(3000, 30, 1), size=2, sm=False)
mVidrio = M('vidrioE', (0.15, 0.3, 0.45), 0.08, 0.9)
mVidrioC = M('vidrioC', (0.35, 0.5, 0.6), 0.1, 0.8)
mPiedra = M('piedra', (0.62, 0.58, 0.52), 0.7)
mFierro = M('fierroE', (0.32, 0.25, 0.18), 0.5, 0.6)
mAcero = M('aceroE', (0.75, 0.77, 0.8), 0.2, 1.0)
def caja(mat, c, s, rot=0.0):
    return prim(bpy.ops.mesh.primitive_cube_add, mat, None, c, (0, 0, rot), sca=s, size=1, sm=False)
X = {}
# casa (x=0)
X['casa'] = Vector((0, 0, 0))
caja(M('muro', (0.85, 0.75, 0.6), 0.8), (0, 0, 3), (9, 8, 6))
prim(bpy.ops.mesh.primitive_cone_add, M('teja', (0.6, 0.2, 0.12), 0.7), None, (0, 0, 7.2), (0, 0, math.pi / 4), vertices=4, radius1=7.5, depth=2.5, sm=False)
for x in (-2.5, 2.5):
    caja(M('ventanaC', (0.2, 0.35, 0.5), 0.1, 0.5), (x, -4.02, 4.2), (1.6, 0.05, 1.4))
caja(M('puerta', (0.4, 0.25, 0.12), 0.6), (0, -4.02, 1.1), (1.4, 0.05, 2.2))
# Torre Latinoamericana (x=150) 182 m + antena
X['latino'] = Vector((150, 0, 0))
L0 = X['latino']
caja(mVidrioC, L0 + Vector((0, 0, 70)), (34, 34, 140))
caja(mVidrioC, L0 + Vector((0, 0, 150)), (28, 28, 20))
caja(mVidrioC, L0 + Vector((0, 0, 168)), (20, 20, 16))
prim(bpy.ops.mesh.primitive_cylinder_add, mAcero, None, L0 + Vector((0, 0, 193)), vertices=8, radius=1.2, depth=22)
for z in range(6, 176, 4):
    caja(M('franja', (0.85, 0.85, 0.82), 0.5) if z == 6 else bpy.data.materials['franja'], L0 + Vector((0, 0, z)), (34.4 if z < 140 else (28.4 if z < 160 else 20.4), 34.4 if z < 140 else (28.4 if z < 160 else 20.4), 0.5))
# Torre Eiffel (x=450) 330 m
X['eiffel'] = Vector((450, 0, 0))
E0 = X['eiffel']
def tramo(z0, z1, w0, w1):
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = Vector((sx * w0 / 2, sy * w0 / 2, z0)); b = Vector((sx * w1 / 2, sy * w1 / 2, z1))
            d = b - a; c = (a + b) / 2
            o = prim(bpy.ops.mesh.primitive_cylinder_add, mFierro, None, E0 + c, vertices=6, radius=max(0.8, w0 * 0.035), depth=d.length, sm=False)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    for z in range(int(z0), int(z1), 12):
        k = (z - z0) / max(1, (z1 - z0)); w = w0 + (w1 - w0) * k
        for ang in range(4):
            o = caja(mFierro, E0 + Vector((math.cos(ang * math.pi / 2) * w / 2, math.sin(ang * math.pi / 2) * w / 2, z)), (0.6 if ang % 2 == 0 else w, w if ang % 2 == 0 else 0.6, 0.6))
tramo(0, 58, 125, 70); caja(mFierro, E0 + Vector((0, 0, 58)), (72, 72, 4))
tramo(58, 116, 66, 40); caja(mFierro, E0 + Vector((0, 0, 116)), (42, 42, 3))
tramo(116, 276, 38, 8); caja(mFierro, E0 + Vector((0, 0, 276)), (12, 12, 4))
prim(bpy.ops.mesh.primitive_cylinder_add, mFierro, None, E0 + Vector((0, 0, 303)), vertices=8, radius=1.5, depth=54)
# Empire State (x=850) 443 m
X['empire'] = Vector((850, 0, 0))
M0 = X['empire']
mEmp = M('empire', (0.7, 0.66, 0.58), 0.6)
for (w, z0, z1) in [(130, 0, 25), (90, 25, 80), (60, 80, 320), (45, 320, 370), (30, 370, 381)]:
    caja(mEmp, M0 + Vector((0, 0, (z0 + z1) / 2)), (w, w * 0.65, z1 - z0))
prim(bpy.ops.mesh.primitive_cone_add, mAcero, None, M0 + Vector((0, 0, 400)), vertices=8, radius1=8, radius2=1, depth=38, sm=False)
prim(bpy.ops.mesh.primitive_cylinder_add, mAcero, None, M0 + Vector((0, 0, 432)), vertices=8, radius=0.8, depth=24)
# Burj Khalifa (x=1400) 828 m
X['burj'] = Vector((1400, 0, 0))
B0 = X['burj']
tiers = [(0, 160, 80), (160, 300, 66), (300, 430, 52), (430, 540, 40), (540, 610, 28), (610, 640, 18)]
for (z0, z1, w) in tiers:
    for ang in range(3):
        a = ang * 2 * math.pi / 3
        caja(mVidrio, B0 + Vector((math.cos(a) * w * 0.35, math.sin(a) * w * 0.35, (z0 + z1) / 2)), (w * 0.7, w * 0.36, z1 - z0), a)
    caja(mVidrio, B0 + Vector((0, 0, (z0 + z1) / 2)), (w * 0.45, w * 0.45, z1 - z0))
prim(bpy.ops.mesh.primitive_cone_add, mAcero, None, B0 + Vector((0, 0, 734)), vertices=12, radius1=7, radius2=0.6, depth=188, sm=False)
# Torre Jeddah (x=2100) ~1000 m (en construcción: grúas arriba)
X['jeddah'] = Vector((2100, 0, 0))
J0 = X['jeddah']
for (z0, z1, w) in [(0, 300, 85), (300, 600, 65), (600, 850, 45), (850, 950, 28)]:
    caja(mVidrioC, J0 + Vector((0, 0, (z0 + z1) / 2)), (w, w * 0.8, z1 - z0))
prim(bpy.ops.mesh.primitive_cone_add, mAcero, None, J0 + Vector((0, 0, 990)), vertices=12, radius1=6, radius2=0.5, depth=80, sm=False)
mGrua = M('grua', (0.95, 0.75, 0.05), 0.5)
caja(mGrua, J0 + Vector((6, 0, 965)), (2, 2, 30)); caja(mGrua, J0 + Vector((16, 0, 980)), (40, 1.2, 1.2))
# Everest de fondo (lejos, detrás)
X['everest'] = Vector((1400, 30000, 0))
def alt_e(x, y):
    d = math.hypot(x, y)
    r = mnoise.ridged_multi_fractal(Vector((x / 2500, y / 2500, 0.3)), 0.9, 2.1, 7, 1.0, 2.2)
    return 8849 * math.exp(-(d / 7000) ** 2) * (0.6 + 0.4 * max(0, r)) + max(0, r) * 600
N = 200 if not TEST else 120; S = 50000.0
me = bpy.data.meshes.new('ever'); bm = bmesh.new(); vs = []
for j in range(N):
    for i in range(N):
        x = -S / 2 + S * i / (N - 1); y = -S / 2 + S * j / (N - 1)
        vs.append(bm.verts.new((x, y, alt_e(x, y))))
for j in range(N - 1):
    for i in range(N - 1):
        a = j * N + i; bm.faces.new((vs[a], vs[a + 1], vs[a + N + 1], vs[a + N]))
bm.to_mesh(me); bm.free()
ever = bpy.data.objects.new('EVEREST', me); sc.collection.objects.link(ever); ever.location = X['everest']; smooth(ever)
def mat_nieve_roca():
    m, nt, out = nodes_mat('everM')
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, geo.outputs['Position'], sep.inputs[0])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 8849; link(nt, sep.outputs[2], dv.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.1, (0.2, 0.18, 0.16)), (0.45, (0.3, 0.28, 0.27)), (0.55, (0.93, 0.95, 0.99))]); link(nt, dv.outputs[0], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.85; link(nt, cr.outputs[0], b.inputs['Base Color']); link(nt, b.outputs[0], out.inputs[0]); return m
ever.data.materials.append(mat_nieve_roca()); ever.visible_shadow = False
# ciudad de relleno: bloques bajos
for i in range(160):
    x = random.uniform(-300, 2600); y = random.uniform(60, 900)
    h = random.uniform(8, 60)
    caja(random.choice([mPiedra, mVidrioC, mEmp]), (x, y, h / 2), (random.uniform(15, 35), random.uniform(15, 35), h))
# persona chiquita junto a la casa (escala)
pers = nuevo_grupo('PERS', (8, -7, 0))
prim(bpy.ops.mesh.primitive_cylinder_add, M('persT', (0.8, 0.15, 0.1), 0.6), pers, (0, 0, 0.9), vertices=12, radius=0.25, depth=1.0)
prim(bpy.ops.mesh.primitive_uv_sphere_add, M('persK', (0.75, 0.55, 0.4), 0.5), pers, (0, 0, 1.6), segments=12, ring_count=6, radius=0.18)
for y in (-0.12, 0.12):
    prim(bpy.ops.mesh.primitive_cylinder_add, M('persP', (0.15, 0.2, 0.35), 0.7), pers, (0, y, 0.2), vertices=8, radius=0.09, depth=0.6)
# elevador del Burj (para la frase de la puesta de sol)
elev = prim(bpy.ops.mesh.primitive_cube_add, M('elev', (1, 0.9, 0.6), 0.3, 0, (1, 0.85, 0.5), 15), None, B0 + Vector((0, -16, 600)), sca=(3, 1, 4), size=1, sm=False)
ALT = {'casa': 6, 'latino': 182, 'eiffel': 330, 'empire': 443, 'burj': 828, 'jeddah': 1000, 'everest': 8849}
def subir(f, k, u, lado=1.0, dist=None):
    h = ALT[k]; c = X[k]
    d = dist if dist else max(30, h * 0.75)
    z = lerp(h * 0.15, h * 0.85, u)
    pos = c + Vector((lado * d * 0.45, -d, z * 0.75 + 2)); camara(f, pos, c + Vector((0, 0, z)))
for nombre, f0, f1_ in SEG:
    dur = (f1_ - f0) / FPS
    for f in range(f0, f1_ + 1):
        t = (f - f0) / FPS; u = ss(t / max(dur, 0.1)); ul = t / max(dur, 0.1)
        sol_e = 0
        if nombre == 'gancho':
            # vista general: todos en fila, la cámara sube
            c = Vector((1100, 0, 300)); d = lerp(1900, 2400, u)
            camara(f, c + Vector((-400, -d, 150 + 200 * u)), c + Vector((0, 0, 100 + 150 * u)))
        elif nombre == 'casa':
            pos = X['casa'] + Vector((-16 + 6 * ul, -24, 4)); camara(f, pos, X['casa'] + Vector((0, 0, 3.5)))
        elif nombre in ('latino', 'eiffel', 'empire', 'burj'):
            subir(f, nombre, u, 1.0 if nombre in ('latino', 'empire') else -1.0)
        elif nombre == 'burj2':
            # atardecer: sube el elevador
            elev.location = B0 + Vector((0, -16, lerp(600, 30, u))); elev.keyframe_insert('location', frame=f)
            pos = B0 + Vector((140, -360, 380)); camara(f, pos, B0 + Vector((0, 0, 360)))
            sol_e = 1
        elif nombre == 'jeddah':
            subir(f, 'jeddah', u, -1.0)
        elif nombre == 'everest':
            d = lerp(3000, 9000, u)
            pos = Vector((1400, -d, 400 + d * 0.35)); camara(f, pos, Vector((1400, 15000, 2500 * u + 300)))
        elif nombre == 'resumen':
            c = Vector((800, 0, 200)); d = lerp(1100, 1600, u)
            camara(f, c + Vector((0, -d, 200)), c + Vector((300 * u, 0, 250)))
        elif nombre == 'cierre':
            pos = B0 + Vector((-20 - 30 * ul, -40, 835)); camara(f, pos, B0 + Vector((-700, -1500, 450)))
        if sol_e:
            luz(f, 86, -70, 3.0, (1, 0.55, 0.3)); cielo(f, 0.15, 0.7)
        else:
            luz(f, 50, -40, 4.0); cielo(f, 0, 1.0)
suelo.visible_shadow = False
if REAL:
    r_detalle_geom([o for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('EVEREST',)], 0.01)
    r_pbr()
    r_nubes_vol((1200, 4000, 1600), (9000, 7000, 500), dens=0.05, escala=2.5, cobertura=0.55)
    r_camara_cine(None, temblor=0.25)
finalizar()
