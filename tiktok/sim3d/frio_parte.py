
# ================= ESCENA: lo más frío =================
random.seed(5)
mHielo = transparente('hielo', (0.75, 0.9, 1.0), 0.55, 0.15)
# ---- SET 1: vaso con hielos (origen) ----
K0 = Vector((0, 0, 0))
prim(bpy.ops.mesh.primitive_cube_add, roca('madera', (0.35, 0.2, 0.1), (0.5, 0.32, 0.18), 4, 0.1), None, K0 + Vector((0, 0, -0.03)), sca=(3, 2, 0.06), size=1, sm=False)
prim(bpy.ops.mesh.primitive_cube_add, M('paredF', (0.7, 0.82, 0.92), 0.8), None, K0 + Vector((0, 1.0, 0.8)), sca=(3, 0.05, 1.8), size=1, sm=False)
vaso = prim(bpy.ops.mesh.primitive_cylinder_add, transparente('vidrio', (0.9, 0.95, 1.0), 0.25, 0.0), None, K0 + Vector((0, 0, 0.13)), vertices=48, radius=0.09, depth=0.26)
aguaV = prim(bpy.ops.mesh.primitive_cylinder_add, transparente('aguaV', (0.6, 0.8, 1.0), 0.35, 0.05), None, K0 + Vector((0, 0, 0.09)), vertices=48, radius=0.085, depth=0.17)
cubos = []
for i in range(4):
    c = prim(bpy.ops.mesh.primitive_cube_add, mHielo, None, K0 + Vector((random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03), 0.17 + i * 0.03)), (random.uniform(0, 1), random.uniform(0, 1), random.uniform(0, 1)), size=0.05)
    b = c.modifiers.new('b', 'BEVEL'); b.width = 0.006; b.segments = 3
    cubos.append(c)
Lk = bpy.data.lights.new('lk', 'AREA'); Lk.energy = 60; Lk.size = 1.5; lk = bpy.data.objects.new('lk', Lk); sc.collection.objects.link(lk); lk.location = K0 + Vector((-0.6, -0.8, 1.6)); lk.rotation_euler = (0.6, 0, -0.6)

# ---- SET 2: congelador por dentro ----
C0 = Vector((30000, 0, 0))
mBlanco = M('blancoF', (0.92, 0.95, 0.98), 0.4)
for (x, y, z, sx, sy, sz) in [(0, 0.5, 0.7, 1.2, 0.04, 1.4), (-0.6, 0, 0.7, 0.04, 1.0, 1.4), (0.6, 0, 0.7, 0.04, 1.0, 1.4), (0, 0, 0, 1.2, 1.0, 0.04), (0, 0, 1.4, 1.2, 1.0, 0.04), (0, 0, 0.7, 1.2, 1.0, 0.02)]:
    prim(bpy.ops.mesh.primitive_cube_add, mBlanco, None, C0 + Vector((x, y, z)), sca=(sx, sy, sz), size=1, sm=False)
mCarne = M('carne', (0.6, 0.12, 0.1), 0.4, coat=0.8)
mBolsa = M('bolsa', (0.2, 0.45, 0.85), 0.3, coat=1.0)
for i in range(6):
    m_ = mCarne if i % 2 == 0 else mBolsa
    prim(bpy.ops.mesh.primitive_cube_add, m_, None, C0 + Vector((-0.35 + 0.35 * (i % 3), -0.1 + 0.2 * (i // 3), 0.06 + 0.7 * (i // 3))), (0, 0, random.uniform(-0.3, 0.3)), sca=(0.25, 0.18, 0.08), size=1)
escarcha_m, escarcha_map = emisivo_ruido('escarcha', [(0.5, (0.0, 0.0, 0.0)), (0.8, (0.6, 0.8, 1.0))], 30, 0.5)
Lc = bpy.data.lights.new('lc', 'POINT'); Lc.energy = 40; Lc.color = (0.75, 0.88, 1.0); lc = bpy.data.objects.new('lc', Lc); sc.collection.objects.link(lc); lc.location = C0 + Vector((0, 0.2, 1.3))
vaho = []
mVaho = transparente('vaho', (0.9, 0.95, 1), 0.015, 0.04)
for i in range(8):
    v = prim(bpy.ops.mesh.primitive_uv_sphere_add, mVaho, None, C0 + Vector((random.uniform(-0.5, 0.5), -0.6, random.uniform(0.2, 1.2))), segments=12, ring_count=6, radius=0.15)
    v.visible_shadow = False; vaho.append((v, random.uniform(0, 1), v.location.copy()))

# ---- SET 3: Antártida ----
A0 = Vector((0, 30000, 0))
from mathutils import noise as mnoise
def alt_a(x, y):
    r = mnoise.ridged_multi_fractal(Vector((x / 900, y / 900, 0.7)), 0.9, 2.1, 6, 1.0, 2.2)
    base = max(0.0, r) * 180 * min(1.0, max(0.0, (y - 300) / 1500))
    return base + mnoise.noise(Vector((x / 200, y / 200, 0.1))) * 3
N = 240 if not TEST else 140; S = 8000.0
me = bpy.data.meshes.new('hielo'); bm = bmesh.new(); vs = []
for j in range(N):
    for i in range(N):
        x = -S / 2 + S * i / (N - 1); y = -S * 0.2 + S * j / (N - 1)
        vs.append(bm.verts.new((x, y, alt_a(x, y))))
for j in range(N - 1):
    for i in range(N - 1):
        a = j * N + i; bm.faces.new((vs[a], vs[a + 1], vs[a + N + 1], vs[a + N]))
bm.to_mesh(me); bm.free()
ant = bpy.data.objects.new('ANTARTIDA', me); sc.collection.objects.link(ant); ant.location = A0; smooth(ant)
ant.data.materials.append(roca('nieveA', (0.82, 0.88, 0.96), (0.97, 0.98, 1.0), 0.02, 0.3))
est = nuevo_grupo('ESTACION', A0 + Vector((14, 30, 0)))
prim(bpy.ops.mesh.primitive_cube_add, M('estR', (0.8, 0.15, 0.1), 0.4), est, (0, 0, 2.5), sca=(10, 5, 3), size=1, sm=False)
for x in (-4, 0, 4):
    prim(bpy.ops.mesh.primitive_cylinder_add, M('pataE', (0.3, 0.3, 0.32), 0.5, 0.8), est, (x, 0, 0.5), vertices=12, radius=0.25, depth=1.0)
explor, explor_c, explor_b = maniqui('EXPLORADOR', (0.95, 0.4, 0.05), (0.1, 0.1, 0.15), gorro=(0.1, 0.1, 0.15))
explor.location = A0 + Vector((0, 0, 0))
aliento = []
for i in range(5):
    v = prim(bpy.ops.mesh.primitive_uv_sphere_add, transparente('aliento', (1, 1, 1), 0.025, 0.06), None, A0 + Vector((0.2, 0, 1.8)), segments=12, ring_count=6, radius=0.06)
    v.visible_shadow = False; aliento.append((v, i / 5))
copos = []
mCopo = M('copo', (1, 1, 1), 0.5, 0, (1, 1, 1), 1.5)
for i in range(120):
    c = prim(bpy.ops.mesh.primitive_ico_sphere_add, mCopo, None, A0 + Vector((random.uniform(-6, 6), random.uniform(-6, 6), random.uniform(0, 5))), subdivisions=1, radius=0.02)
    c.visible_shadow = False; copos.append((c, c.location.copy(), random.uniform(0.3, 0.8)))

# ---- SET 4: nitrógeno líquido y flor ----
N0 = Vector((-30000, 0, 0))
prim(bpy.ops.mesh.primitive_cube_add, M('mesaLab', (0.15, 0.15, 0.17), 0.4, 0.3), None, N0 + Vector((0, 0, -0.03)), sca=(3, 2, 0.06), size=1, sm=False)
prim(bpy.ops.mesh.primitive_cube_add, M('paredLab', (0.25, 0.3, 0.38), 0.8), None, N0 + Vector((0, 1.0, 0.8)), sca=(3, 0.05, 1.8), size=1, sm=False)
termo = prim(bpy.ops.mesh.primitive_cylinder_add, M('termo', (0.75, 0.76, 0.8), 0.2, 1.0), None, N0 + Vector((0.25, 0.1, 0.16)), vertices=48, radius=0.12, depth=0.32)
vaso2 = prim(bpy.ops.mesh.primitive_cylinder_add, transparente('vidrio2', (0.9, 0.95, 1.0), 0.25), None, N0 + Vector((-0.15, -0.05, 0.1)), vertices=48, radius=0.1, depth=0.2)
nit = prim(bpy.ops.mesh.primitive_cylinder_add, transparente('nitro', (0.8, 0.9, 1.0), 0.3, 0.2), None, N0 + Vector((-0.15, -0.05, 0.08)), vertices=48, radius=0.095, depth=0.14)
niebla = []
for i in range(10):
    v = prim(bpy.ops.mesh.primitive_uv_sphere_add, transparente('niebla', (0.92, 0.96, 1.0), 0.02, 0.05), None, N0 + Vector((-0.15, -0.05, 0.2)), segments=12, ring_count=6, radius=0.07)
    v.visible_shadow = False; niebla.append((v, i / 10, Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)).normalized()))
flor = nuevo_grupo('FLOR', N0 + Vector((-0.15, -0.05, 0.45)))
prim(bpy.ops.mesh.primitive_cylinder_add, M('tallo', (0.1, 0.5, 0.1), 0.6), flor, (0, 0, 0.2), vertices=8, radius=0.006, depth=0.4)
petalos = []
mPet = M('petalo', (0.9, 0.15, 0.35), 0.5)
for i in range(8):
    an = i * math.pi / 4
    p = prim(bpy.ops.mesh.primitive_uv_sphere_add, mPet, flor, (math.cos(an) * 0.03, math.sin(an) * 0.03, 0.41), (0, 0, an), sca=(0.035, 0.015, 0.006), segments=12, ring_count=6, radius=1)
    petalos.append((p, an))
prim(bpy.ops.mesh.primitive_uv_sphere_add, M('centroF', (1, 0.8, 0.1), 0.5), flor, (0, 0, 0.415), segments=12, ring_count=6, radius=0.015)
Ln = bpy.data.lights.new('ln', 'AREA'); Ln.energy = 50; Ln.size = 1.2; Ln.color = (0.85, 0.92, 1); ln = bpy.data.objects.new('ln', Ln); sc.collection.objects.link(ln); ln.location = N0 + Vector((-0.5, -0.8, 1.4)); ln.rotation_euler = (0.6, 0, -0.5)

# ---- SET 5: espacio (galaxia lejana) ----
E0 = Vector((0, -30000, 0))
gal_m, gal_map = emisivo_ruido('galaxia', [(0.45, (0.0, 0.0, 0.0)), (0.6, (0.35, 0.25, 0.6)), (0.8, (1.0, 0.85, 0.7))], 3, 2.5, 'Generated')
gal = prim(bpy.ops.mesh.primitive_uv_sphere_add, gal_m, None, E0 + Vector((0, 4000, 300)), sca=(900, 900, 120), segments=64, ring_count=32, radius=1)
gal.rotation_euler = (1.1, 0.2, 0.3); gal.visible_shadow = False
planeta = prim(bpy.ops.mesh.primitive_uv_sphere_add, roca('planetaH', (0.5, 0.6, 0.75), (0.85, 0.9, 0.98), 2, 0.3, 'Generated'), None, E0 + Vector((60, 400, -40)), segments=96, ring_count=48, radius=60)

# ---- SET 6: átomos que se detienen (cero absoluto) ----
Z0 = Vector((0, 0, -30000))
mAt = M('atomo', (0.3, 0.6, 1.0), 0.2, 0.2, (0.2, 0.5, 1.0), 2.5)
atomos = []
for i in range(6):
    for j in range(6):
        for k in range(4):
            a = prim(bpy.ops.mesh.primitive_uv_sphere_add, mAt, None, Z0 + Vector((i - 2.5, j - 2.5, k - 1.5)) * 1.2, segments=16, ring_count=8, radius=0.22)
            a.visible_shadow = False; atomos.append((a, a.location.copy(), Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))), random.uniform(0, 6)))
# láseres del laboratorio (enfriamiento)
mLas = M('laser', (1, 0.1, 0.1), 0.5, 0, (1, 0.1, 0.1), 30)
lasers = []
for rot in [(0, math.pi / 2, 0), (math.pi / 2, 0, 0), (0, 0, 0)]:
    l_ = prim(bpy.ops.mesh.primitive_cylinder_add, mLas, None, Z0, rot, vertices=12, radius=0.04, depth=14, sm=False); l_.visible_shadow = False; lasers.append(l_)
nube = prim(bpy.ops.mesh.primitive_uv_sphere_add, M('nubeA', (0.6, 0.85, 1), 0.5, 0, (0.6, 0.85, 1), 12), None, Z0, segments=24, ring_count=12, radius=0.35); nube.visible_shadow = False
camara_vac = prim(bpy.ops.mesh.primitive_uv_sphere_add, transparente('camaraV', (0.8, 0.85, 0.9), 0.08), None, Z0, segments=48, ring_count=24, radius=5.5)

for o in lasers + [nube, camara_vac]: o.hide_render = True

# ---------- animación ----------
for nombre, f0, f1_ in SEG:
    dur = (f1_ - f0) / FPS
    for o in lasers + [nube, camara_vac]: vis(o, f0, nombre in ('lab', 'lab2'))
    for a, p0, d, ph in atomos: vis(a, f0, nombre in ('absoluto', 'nadie'))
    for f in range(f0, f1_ + 1):
        t = (f - f0) / FPS; u = ss(t / max(dur, 0.1)); ul = t / max(dur, 0.1); T = f / FPS
        if nombre in ('gancho', 'cero'):
            for i, c in enumerate(cubos):
                c.rotation_euler.z = 0.2 * math.sin(T * 0.5 + i); c.keyframe_insert('rotation_euler', frame=f)
            d = lerp(0.9, 0.5, u)
            pos = K0 + Vector((-d * 0.55, -d, 0.35 - 0.1 * u)); camara(f, pos, K0 + Vector((0, 0, 0.15)))
            luz(f, 50, -40, 3); cielo(f, 0, 0.5, 1, (0.12, 0.14, 0.16))
        elif nombre == 'congelador':
            for v, ph, v0 in vaho:
                k = (T * 0.3 + ph) % 1.0
                v.location = v0 + Vector((0, -k * 0.6, -k * 0.5)); v.scale = (0.5 + 1.5 * k,) * 3
                v.keyframe_insert('location', frame=f); v.keyframe_insert('scale', frame=f)
            pos = C0 + Vector((-0.3 + 0.3 * ul, -1.9 + 0.4 * u, 0.9)); camara(f, pos, C0 + Vector((0, 0, 0.6)))
            luz(f, 60, -20, 0.3, (0.8, 0.9, 1)); cielo(f, 0, 0.2, 1, (0.05, 0.07, 0.1))
        elif nombre in ('antartida', 'antartida2', 'cierre'):
            for c, c0, sp_ in copos:
                c.location = c0 + Vector((math.sin(T * 0.7 + c0.x) * 0.3, T * 0.6, -((T * sp_) % 5))); c.keyframe_insert('location', frame=f)
            for v, ph in aliento:
                k = (T * 0.5 + ph) % 1.0
                v.location = A0 + Vector((0.25 + k * 0.6, -0.1, 1.8 + k * 0.15)); v.scale = (0.5 + 3 * k,) * 3
                v.keyframe_insert('location', frame=f); v.keyframe_insert('scale', frame=f)
            if nombre == 'antartida':
                a = math.radians(-120 + 40 * ul); d = lerp(22, 9, u)
                pos = A0 + Vector((math.cos(a) * d, math.sin(a) * d, 3.5 + d * 0.2)); camara(f, pos, A0 + Vector((0, 8, 2.5)))
            else:
                pos = A0 + Vector((1.6 - 0.3 * ul, -2.2, 1.8)); camara(f, pos, A0 + Vector((0.2, 0, 1.6)))
            luz(f, 75, -30, 3.5, (0.95, 0.97, 1)); cielo(f, 0, 1.0)
        elif nombre == 'nitrogeno':
            for v, ph, dr in niebla:
                k = (T * 0.4 + ph) % 1.0
                v.location = N0 + Vector((-0.15, -0.05, 0.19)) + dr * k * 0.25 + Vector((0, 0, -k * 0.12)); v.scale = (0.6 + 2.5 * k,) * 3
                v.keyframe_insert('location', frame=f); v.keyframe_insert('scale', frame=f)
            # la flor baja al nitrógeno y luego se rompe
            zf = 0.45 - 0.33 * ss(t / 2.0)
            flor.location = N0 + Vector((-0.15, -0.05, zf)); flor.keyframe_insert('location', frame=f)
            rompe = max(0.0, t - 3.4)
            for p, an in petalos:
                if rompe > 0:
                    p.location = (math.cos(an) * (0.03 + rompe * 0.25), math.sin(an) * (0.03 + rompe * 0.25), 0.41 + rompe * 0.3 - rompe * rompe * 1.2)
                    p.rotation_euler = (rompe * 5, rompe * 3, an)
                else:
                    p.location = (math.cos(an) * 0.03, math.sin(an) * 0.03, 0.41); p.rotation_euler = (0, 0, an)
                p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
            pos = N0 + Vector((-0.45 + 0.1 * ul, -0.85, 0.5)); camara(f, pos, N0 + Vector((-0.15, -0.05, 0.3)))
            luz(f, 55, -40, 1.5, (0.9, 0.95, 1)); cielo(f, 0, 0.3, 1, (0.03, 0.04, 0.06))
        elif nombre == 'espacio':
            gal_map.inputs['Location'].default_value = (T * 0.01, 0, 0); gal_map.inputs['Location'].keyframe_insert('default_value', frame=f)
            pos = E0 + Vector((-40 + 30 * ul, 0, 20)); camara(f, pos, E0 + Vector((40, 400, -30)))
            luz(f, 70, 120, 2); cielo(f, 1, 1)
        elif nombre in ('absoluto', 'nadie', 'lab'):
            amp = {'absoluto': lerp(0.35, 0.05, u), 'nadie': 0.04, 'lab': 0.01}[nombre]
            for a, p0, d, ph in atomos:
                a.location = p0 + d * amp * math.sin(T * 9 + ph); a.keyframe_insert('location', frame=f)
            if nombre == 'lab':
                pos = Z0 + Vector((-8 + 3 * ul, -11, 4)); camara(f, pos, Z0)
            else:
                a_ = math.radians(-60 + 30 * ul); pos = Z0 + Vector((math.cos(a_) * 11, math.sin(a_) * 11, 3.5)); camara(f, pos, Z0)
            luz(f, 60, 30, 1.0, (0.7, 0.85, 1)); cielo(f, 0, 0.0, 1, (0.0, 0.01, 0.03))
        elif nombre == 'lab2':
            pos = Z0 + Vector((-3, -4.5, 1.5)); camara(f, pos, Z0)
            luz(f, 60, 30, 1.0, (0.7, 0.85, 1)); cielo(f, 0, 0.0, 1, (0.0, 0.01, 0.03))
for o_ in (ant, gal, planeta, camara_vac):
    o_.visible_shadow = False
for v_ in [x[0] for x in vaho] + [x[0] for x in niebla]:
    v_.hide_render = True
finalizar([gal_map.id_data])
