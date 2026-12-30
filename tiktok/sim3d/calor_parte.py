
# ================= ESCENA: lo más caliente =================
random.seed(3)
# ---- SET 1: cocina, olla hirviendo (origen) ----
K0 = Vector((0, 0, 0))
mMesa = roca('granito', (0.12, 0.12, 0.13), (0.3, 0.3, 0.32), 3, 0.1)
prim(bpy.ops.mesh.primitive_cube_add, mMesa, None, K0 + Vector((0, 0, -0.03)), sca=(3, 2, 0.06), size=1, sm=False)
prim(bpy.ops.mesh.primitive_cube_add, M('pared', (0.85, 0.82, 0.76), 0.8), None, K0 + Vector((0, 1.0, 0.8)), sca=(3, 0.05, 1.8), size=1, sm=False)
mInox = M('inox', (0.75, 0.75, 0.78), 0.18, 1.0)
olla = prim(bpy.ops.mesh.primitive_cylinder_add, mInox, None, K0 + Vector((0, 0, 0.14)), vertices=64, radius=0.2, depth=0.26)
olla.data.flip_normals() if False else None
for y in (-0.24, 0.24):
    prim(bpy.ops.mesh.primitive_cube_add, M('asa', (0.05, 0.05, 0.05), 0.5), None, K0 + Vector((0, y, 0.23)), sca=(0.06, 0.06, 0.02), size=1, sm=False)
agua_m, agua_map = emisivo_ruido('agua', [(0.3, (0.25, 0.5, 0.75)), (0.7, (0.8, 0.9, 1.0))], 30, 0.6)
agua = prim(bpy.ops.mesh.primitive_cylinder_add, agua_m, None, K0 + Vector((0, 0, 0.271)), vertices=64, radius=0.19, depth=0.002, sm=False)
burb = []
mB = transparente('burbuja', (0.9, 0.95, 1.0), 0.5, 0.3)
for i in range(30):
    b = prim(bpy.ops.mesh.primitive_uv_sphere_add, mB, None, K0 + Vector((random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), 0.27)), segments=12, ring_count=6, radius=random.uniform(0.005, 0.012))
    burb.append((b, random.uniform(0, 1), b.location.copy()))
mVapor = transparente('vapor', (1, 1, 1), 0.02, 0.06)
vapores = []
for i in range(6):
    v = prim(bpy.ops.mesh.primitive_uv_sphere_add, mVapor, None, K0 + Vector((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), 0.35)), segments=16, ring_count=8, radius=0.05)
    v.visible_shadow = False; vapores.append((v, i / 6.0, v.location.copy()))
mFlama = M('flama', (0.2, 0.4, 1), 0.5, 0, (0.2, 0.45, 1.0), 20)
for a in range(16):
    an = a * math.pi / 8
    prim(bpy.ops.mesh.primitive_cone_add, mFlama, None, K0 + Vector((math.cos(an) * 0.13, math.sin(an) * 0.13, 0.01)), vertices=8, radius1=0.012, depth=0.035)
Lk = bpy.data.lights.new('lk', 'AREA'); Lk.energy = 60; Lk.size = 1.5; lk = bpy.data.objects.new('lk', Lk); sc.collection.objects.link(lk); lk.location = K0 + Vector((-0.6, -0.8, 1.6)); lk.rotation_euler = (0.6, 0, -0.6)

# ---- SET 2: horno de pizza ----
H0 = Vector((30000, 0, 0))
mLad = roca('ladrillo', (0.45, 0.18, 0.1), (0.65, 0.32, 0.18), 6, 0.4)
prim(bpy.ops.mesh.primitive_cube_add, mLad, None, H0 + Vector((0, 0, -0.5)), sca=(2.2, 2.2, 1.0), size=1, sm=False)
domo = prim(bpy.ops.mesh.primitive_uv_sphere_add, mLad, None, H0 + Vector((0, 0.1, 0)), sca=(0.95, 0.95, 0.65), segments=48, ring_count=24, radius=1)
boca = prim(bpy.ops.mesh.primitive_cylinder_add, M('negro', (0.01, 0.01, 0.01), 0.9), None, H0 + Vector((0, -0.84, 0.25)), (math.pi / 2, 0, 0), sca=(1, 0.75, 1), vertices=48, radius=0.38, depth=0.04, sm=False)
fuego_m, fuego_map = emisivo_ruido('fuego', [(0.3, (1.0, 0.2, 0.0)), (0.55, (1.0, 0.55, 0.05)), (0.8, (1.0, 0.95, 0.5))], 4, 25)
fuego = []
for i in range(7):
    fz = prim(bpy.ops.mesh.primitive_cone_add, fuego_m, None, H0 + Vector((random.uniform(-0.22, 0.22), -0.9, 0.12)), vertices=16, radius1=0.07, depth=0.28)
    fz.visible_shadow = False; fuego.append(fz)
pizza = nuevo_grupo('PIZZA', H0 + Vector((0, -1.35, 0.02)))
prim(bpy.ops.mesh.primitive_cylinder_add, M('masa', (0.85, 0.6, 0.3), 0.7), pizza, (0, 0, 0), vertices=48, radius=0.3, depth=0.03)
prim(bpy.ops.mesh.primitive_cylinder_add, M('salsa', (0.75, 0.12, 0.05), 0.5), pizza, (0, 0, 0.012), vertices=48, radius=0.26, depth=0.012)
for i in range(9):
    prim(bpy.ops.mesh.primitive_cylinder_add, M('pepperoni', (0.6, 0.08, 0.05), 0.4), pizza, (random.uniform(-0.18, 0.18), random.uniform(-0.18, 0.18), 0.022), vertices=24, radius=0.04, depth=0.008)
Lh = bpy.data.lights.new('lh', 'POINT'); Lh.energy = 300; Lh.color = (1, 0.5, 0.15); lh = bpy.data.objects.new('lh', Lh); sc.collection.objects.link(lh); lh.location = H0 + Vector((0, -0.7, 0.35))

# ---- SET 3: volcán y lava ----
V0 = Vector((0, 30000, 0))
from mathutils import noise as mnoise
def alt_v(x, y):
    d = math.hypot(x, y)
    cono = 260 * math.exp(-(d / 240) ** 2) - 120 * math.exp(-(d / 50) ** 2)
    r = mnoise.ridged_multi_fractal(Vector((x / 120, y / 120, 0.4)), 0.9, 2.1, 6, 1.0, 2.2)
    return max(0, cono) + max(0.0, r) * 18
N = 260 if not TEST else 150; S = 1400.0
me = bpy.data.meshes.new('volcan'); bm = bmesh.new(); vs = []
for j in range(N):
    for i in range(N):
        x = -S / 2 + S * i / (N - 1); y = -S / 2 + S * j / (N - 1)
        vs.append(bm.verts.new((x, y, alt_v(x, y))))
for j in range(N - 1):
    for i in range(N - 1):
        a = j * N + i; bm.faces.new((vs[a], vs[a + 1], vs[a + N + 1], vs[a + N]))
bm.to_mesh(me); bm.free()
volcan = bpy.data.objects.new('VOLCAN', me); sc.collection.objects.link(volcan); volcan.location = V0; smooth(volcan)
volcan.data.materials.append(roca('basalto', (0.04, 0.035, 0.035), (0.16, 0.13, 0.12), 0.05, 0.8))
lava_m, lava_map = emisivo_ruido('lava', [(0.4, (0.25, 0.02, 0.0)), (0.55, (1.0, 0.25, 0.0)), (0.75, (1.0, 0.75, 0.2))], 0.04, 18)
# río de lava: cinta curva bajando del cráter
me = bpy.data.meshes.new('rio'); bm = bmesh.new(); prev = None
for k in range(120):
    tt = k / 119; ang = 1.2 * tt
    cx = math.sin(ang) * 40 + tt * 520 * math.cos(0.4); cy = -tt * 520 * math.sin(0.4) - 20
    wdt = 6 + 22 * tt
    nx, ny = math.sin(0.4), math.cos(0.4)
    a = bm.verts.new((cx - nx * wdt, cy - ny * wdt, alt_v(cx - nx * wdt, cy - ny * wdt) + 1.2))
    b = bm.verts.new((cx + nx * wdt, cy + ny * wdt, alt_v(cx + nx * wdt, cy + ny * wdt) + 1.2))
    if prev: bm.faces.new((prev[0], prev[1], b, a))
    prev = (a, b)
bm.to_mesh(me); bm.free()
rio = bpy.data.objects.new('RIO', me); sc.collection.objects.link(rio); rio.location = V0; rio.data.materials.append(lava_m); smooth(rio)
crater = prim(bpy.ops.mesh.primitive_cylinder_add, lava_m, None, V0 + Vector((0, 0, alt_v(0, 0) + 3)), vertices=48, radius=48, depth=1, sm=False)
Lv = bpy.data.lights.new('lv', 'POINT'); Lv.energy = 4e6; Lv.color = (1, 0.35, 0.05); Lv.shadow_soft_size = 40; lv = bpy.data.objects.new('lv', Lv); sc.collection.objects.link(lv); lv.location = V0 + Vector((150, -150, 140))

# ---- SET 4: el Sol (y Sol cortado para el núcleo) ----
S0 = Vector((-30000, 0, 0))
sol_m, sol_map = emisivo_ruido('sol', [(0.35, (1.0, 0.25, 0.0)), (0.55, (1.0, 0.6, 0.08)), (0.75, (1.0, 0.95, 0.6))], 0.012, 6)
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=600, location=S0)
solE = bpy.context.object; smooth(solE); solE.data.materials.append(sol_m); solE.visible_shadow = False
bmx = bmesh.new(); bmx.from_mesh(solE.data)
# (el Sol entero: no se corta)
bmx.free()
SC = Vector((-30000, 30000, 0))
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=600, location=SC)
solC = bpy.context.object; smooth(solC); solC.data.materials.append(sol_m); solC.visible_shadow = False
bm = bmesh.new(); bm.from_mesh(solC.data)
dl = [f for f in bm.faces if (lambda c: c.x > 0 and c.y < 0 and c.z > 0)(f.calc_center_median())]
bmesh.ops.delete(bm, geom=dl, context='FACES'); bm.to_mesh(solC.data); bm.free()
def mat_capas_sol():
    m, nt, out = nodes_mat('capasSol')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; link(nt, tc.outputs['Object'], ln.inputs[0])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 600; link(nt, ln.outputs['Value'], dv.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.0, (1, 1, 1)), (0.25, (1, 0.95, 0.7)), (0.7, (1, 0.55, 0.1)), (1.0, (0.9, 0.25, 0.02))])
    link(nt, dv.outputs[0], cr.inputs[0])
    es = nt.nodes.new('ShaderNodeMapRange'); es.inputs[3].default_value = 30; es.inputs[4].default_value = 5; link(nt, dv.outputs[0], es.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); link(nt, cr.outputs[0], em.inputs[0]); link(nt, es.outputs[0], em.inputs[1]); link(nt, em.outputs[0], out.inputs[0])
    return m
mcs = mat_capas_sol()
def cuarto(eje, centro, RR, mat):
    me = bpy.data.meshes.new('corte'); bm = bmesh.new(); NR, NA = 60, 40; vs = {}
    for i in range(NR + 1):
        r = RR * i / NR
        for j in range(NA + 1):
            a = (math.pi / 2) * j / NA; u, v = r * math.cos(a), r * math.sin(a)
            vs[i, j] = bm.verts.new({'y': (u, 0, v), 'x': (0, -u, v), 'z': (u, -v, 0)}[eje])
    for i in range(NR):
        for j in range(NA):
            try: bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('corte_' + eje, me); sc.collection.objects.link(o); o.location = centro; o.data.materials.append(mat); return o
cortesS = [cuarto(e, SC, 600, mcs) for e in 'yxz']

# ---- SET 5: tormenta con rayo ----
R0 = Vector((0, -30000, 0))
prim(bpy.ops.mesh.primitive_plane_add, mat_terreno(), None, R0, sca=(2500, 2500, 1), size=2, sm=False)
nubR = prim(bpy.ops.mesh.primitive_plane_add, mat_nubes(0.004, 0.45, 'nubTorm'), None, R0 + Vector((0, 0, 900)), sca=(2500, 2500, 1), size=2, sm=False)
mRayo = M('rayo', (0.8, 0.85, 1), 0.5, 0, (0.75, 0.8, 1.0), 60)
cu = bpy.data.curves.new('rayo', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.6
sp = cu.splines.new('POLY'); pts = []; x, y = 0.0, 0.0
for k in range(26):
    z = 900 - k * 36; x += random.uniform(-25, 25); y += random.uniform(-12, 12); pts.append((x, y, z))
sp.points.add(len(pts) - 1)
for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
rayo = bpy.data.objects.new('RAYO', cu); sc.collection.objects.link(rayo); rayo.location = R0 + Vector((0, 600, 0)); rayo.data.materials.append(mRayo); rayo.visible_shadow = False
Lr = bpy.data.lights.new('lr', 'POINT'); Lr.energy = 0; Lr.color = (0.75, 0.8, 1); lr = bpy.data.objects.new('lr', Lr); sc.collection.objects.link(lr); lr.location = R0 + Vector((0, 550, 400))

# ---- SET 6: túnel del acelerador (LHC) ----
T0 = Vector((0, 0, -5000))
RT_ = 400.0
mConc = M('concreto', (0.62, 0.62, 0.6), 0.8)
mIman = M('iman', (0.1, 0.25, 0.75), 0.3, 0.6)
mHaz = M('haz', (0.4, 0.8, 1.0), 0.5, 0, (0.4, 0.8, 1.0), 40)
lhc = nuevo_grupo('LHC', T0)
NSEG = 60
for k in range(NSEG):
    a = -0.5 + 1.0 * k / NSEG
    c = Vector((math.sin(a) * RT_, math.cos(a) * RT_ - RT_, 0))
    L_ = RT_ * 1.0 / NSEG
    prim(bpy.ops.mesh.primitive_cylinder_add, mIman, lhc, c + Vector((0, 0, 0.6)), (0, math.pi / 2, -a), vertices=32, radius=0.45, depth=L_ * 0.92)
    prim(bpy.ops.mesh.primitive_cube_add, mConc, lhc, c + Vector((0, 0, -0.05)), (0, 0, -a), sca=(L_ + 0.1, 3.4, 0.1), size=1, sm=False)
    prim(bpy.ops.mesh.primitive_cube_add, M('lamparaT', (1, 1, 1), 0.5, 0, (1, 0.95, 0.85), 40) if k == 0 else bpy.data.materials['lamparaT'], lhc, c + Vector((0, 0, 3.0)), (0, 0, -a), sca=(1.2, 0.2, 0.05), size=1, sm=False)
    for sgn in (-1, 1):
        prim(bpy.ops.mesh.primitive_cube_add, mConc, lhc, c + Vector((math.sin(a) * 1.7 * sgn, math.cos(a) * 1.7 * sgn, 1.5)), (0, 0, -a), sca=(L_ + 0.1, 0.1, 3.1), size=1, sm=False)
    prim(bpy.ops.mesh.primitive_cube_add, mConc, lhc, c + Vector((0, 0, 3.1)), (0, 0, -a), sca=(L_ + 0.1, 3.4, 0.1), size=1, sm=False)
for k in range(0, NSEG, 2):
    a = -0.5 + 1.0 * k / NSEG
    Lq = bpy.data.lights.new('lq', 'POINT'); Lq.energy = 250; Lq.color = (1, 0.95, 0.88); Lq.shadow_soft_size = 0.5
    lq = bpy.data.objects.new('lq', Lq); sc.collection.objects.link(lq); lq.location = T0 + Vector((math.sin(a) * RT_, math.cos(a) * RT_ - RT_, 2.6))
Lt = bpy.data.lights.new('lt', 'POINT'); Lt.energy = 600; Lt.color = (1, 0.95, 0.85); lt = bpy.data.objects.new('lt', Lt); sc.collection.objects.link(lt)
# haces que viajan y el choque
haz1 = prim(bpy.ops.mesh.primitive_uv_sphere_add, mHaz, None, T0, sca=(0.12, 2.5, 0.12), segments=16, ring_count=8, radius=1); haz1.visible_shadow = False
haz2 = prim(bpy.ops.mesh.primitive_uv_sphere_add, M('haz2', (1, 0.5, 0.3), 0.5, 0, (1, 0.5, 0.3), 40), None, T0, sca=(0.12, 2.5, 0.12), segments=16, ring_count=8, radius=1); haz2.visible_shadow = False
choque = prim(bpy.ops.mesh.primitive_ico_sphere_add, M('choque', (1, 1, 1), 0.5, 0, (1, 0.95, 0.85), 80), None, T0 + Vector((0, 0, 0.6)), subdivisions=3, radius=1); choque.visible_shadow = False
chispas = []
for i in range(40):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.6, 1))).normalized()
    c = prim(bpy.ops.mesh.primitive_uv_sphere_add, M('chispa%d' % (i % 3), [(1, 0.8, 0.3), (0.4, 0.8, 1), (1, 0.3, 0.8)][i % 3], 0.5, 0, [(1, 0.8, 0.3), (0.4, 0.8, 1), (1, 0.3, 0.8)][i % 3], 50), None, T0, segments=8, ring_count=4, radius=0.04)
    c.visible_shadow = False; chispas.append((c, d))

A0 = -0.08
def pos_lhc(a, z=0.6):
    return T0 + Vector((math.sin(a) * RT_, math.cos(a) * RT_ - RT_, z))

# ---------- animación ----------
todos_sets = {}
for nombre, f0, f1_ in SEG:
    dur = (f1_ - f0) / FPS
    for f in range(f0, f1_ + 1):
        t = (f - f0) / FPS; u = ss(t / max(dur, 0.1)); ul = t / max(dur, 0.1); T = f / FPS
        if nombre == 'agua':
            for b, ph, b0 in burb:
                k = (T * 0.9 + ph) % 1.0
                b.location = b0 + Vector((0, 0, 0.002 + 0.006 * math.sin(k * math.pi)))
                b.scale = (1 + k,) * 3
                b.keyframe_insert('location', frame=f); b.keyframe_insert('scale', frame=f)
            for v, ph, v0 in vapores:
                k = (T * 0.25 + ph) % 1.0
                v.location = v0 + Vector((0.05 * math.sin(T + ph * 6), 0, k * 0.6)); v.scale = (0.5 + 1.5 * k,) * 3
                v.keyframe_insert('location', frame=f); v.keyframe_insert('scale', frame=f)
            agua_map.inputs['Location'].default_value = (T * 0.3, T * 0.2, T * 0.5); agua_map.inputs['Location'].keyframe_insert('default_value', frame=f)
            pos = K0 + Vector((-0.55 + 0.25 * ul, -0.75 + 0.15 * ul, 0.55 - 0.1 * ul)); camara(f, pos, K0 + Vector((0, 0, 0.25)))
            luz(f, 50, -40, 3); cielo(f, 0, 0.5, 1, (0.08, 0.07, 0.06))
        elif nombre == 'horno':
            fuego_map.inputs['Location'].default_value = (0, 0, -T * 2.5); fuego_map.inputs['Location'].keyframe_insert('default_value', frame=f)
            for i, fz in enumerate(fuego):
                fz.scale = (1, 1, 1 + 0.35 * math.sin(T * 9 + i * 1.7)); fz.keyframe_insert('scale', frame=f)
            pizza.location = H0 + Vector((0, -1.35 + 0.9 * u, 0.02)); pizza.keyframe_insert('location', frame=f)
            pos = H0 + Vector((-1.1 + 0.6 * ul, -2.8, 0.75)); camara(f, pos, H0 + Vector((0, -0.6, 0.15)))
            luz(f, 60, -30, 1.5); cielo(f, 0, 0.6, 1, (0.05, 0.04, 0.035))
        elif nombre == 'lava':
            lava_map.inputs['Location'].default_value = (T * 0.8, -T * 0.6, 0); lava_map.inputs['Location'].keyframe_insert('default_value', frame=f)
            a = math.radians(-70 + 30 * ul)
            pos = V0 + Vector((math.cos(a) * 620, math.sin(a) * 620, 260)); camara(f, pos, V0 + Vector((120, -80, 120)))
            luz(f, 80, 40, 0.6, (1, 0.6, 0.4)); cielo(f, 0, 0.15, 1, (0.12, 0.04, 0.02))
        elif nombre in ('sol', 'resumen_sol', 'gancho'):
            sol_map.inputs['Location'].default_value = (T * 0.05, 0, T * 0.03); sol_map.inputs['Location'].keyframe_insert('default_value', frame=f)
            d = lerp(2200, 1500, u) if nombre != 'gancho' else lerp(3000, 1900, u)
            pos = S0 + Vector((-d * 0.3, -d, d * 0.15)); camara(f, pos, S0); luz(f, 90, 0, 1); cielo(f, 1, 1)
        elif nombre == 'rayo':
            on = ((t % 1.3) < 0.22) or ((t % 1.3) > 0.32 and (t % 1.3) < 0.4)
            rayo.hide_render = not on; rayo.keyframe_insert('hide_render', frame=f)
            Lr.energy = 5e7 if on else 0; Lr.keyframe_insert('energy', frame=f)
            pos = R0 + Vector((-120 + 60 * ul, -900, 160)); camara(f, pos, R0 + Vector((0, 600, 380)))
            luz(f, 70, 0, 0.8 if on else 0.35, (0.6, 0.65, 0.8)); cielo(f, 0, 0.9 if on else 0.4, 1, (0.12, 0.13, 0.18))
        elif nombre == 'nucleo':
            sol_map.inputs['Location'].default_value = (T * 0.05, 0, T * 0.03); sol_map.inputs['Location'].keyframe_insert('default_value', frame=f)
            a = math.radians(-50 + 25 * ul); d = lerp(2600, 1900, u)
            pos = SC + Vector((math.cos(a) * d, math.sin(a) * d, d * 0.45)); camara(f, pos, SC + Vector((60, -60, 60))); luz(f, 90, 0, 1); cielo(f, 1, 1)
        elif nombre in ('humanos', 'lhc', 'lhc2', 'seguro'):
            if nombre == 'humanos':
                a = -0.12 + 0.08 * ul; pos = pos_lhc(a, 1.9) + Vector((0, 0.9, 0)); tgt = pos_lhc(a + 0.03, 0.8)
            elif nombre == 'lhc':
                a = A0; pos = pos_lhc(A0 - 0.02 + 0.006 * ul, 1.9) + Vector((0, 0.9, 0)); tgt = pos_lhc(A0, 0.7)
            else:
                a = A0; pos = pos_lhc(A0 - 0.011, 1.7) + Vector((0, 0.9, 0)); tgt = pos_lhc(A0, 0.7)
            camara(f, pos, tgt)
            lt.location = pos + Vector((0, 0, 1)); lt.keyframe_insert('location', frame=f)
            # haces hacia el punto 0 y choque
            k = (T * 0.8) % 1.0
            haz1.location = pos_lhc(A0 - 0.06 * (1 - k)); haz2.location = pos_lhc(A0 + 0.06 * (1 - k))
            haz1.rotation_euler = (0, 0, math.pi / 2 - 0.06 * (1 - k)); haz2.rotation_euler = (0, 0, math.pi / 2 + 0.06 * (1 - k))
            for o in (haz1, haz2): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            boom = k > 0.85
            esc = (0.05 + 1.6 * (k - 0.85) / 0.15) if boom else 0.001
            choque.scale = (esc,) * 3; choque.location = pos_lhc(A0); choque.keyframe_insert('scale', frame=f); choque.keyframe_insert('location', frame=f)
            for c, d in chispas:
                c.location = pos_lhc(A0) + d * ((k - 0.85) * 18 if boom else 0) ; c.scale = ((1.0 if boom else 0.001),) * 3
                c.keyframe_insert('location', frame=f); c.keyframe_insert('scale', frame=f)
            luz(f, 80, 0, 0.0); cielo(f, 0, 0.0, 1, (0.0, 0.0, 0.0))
        elif nombre == 'cierre':
            pos = K0 + Vector((-0.4, -0.6, 0.45)); camara(f, pos, K0 + Vector((0, 0, 0.25)))
            luz(f, 50, -40, 3); cielo(f, 0, 0.5, 1, (0.08, 0.07, 0.06))
for o_ in (volcan, rio, crater, solE, solC, nubR) + tuple(cortesS):
    o_.visible_shadow = False
finalizar([agua_map.id_data, fuego_map.id_data, lava_map.id_data, sol_map.id_data, Lr])
