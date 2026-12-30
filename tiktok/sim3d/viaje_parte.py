
# ================= ESCENA: ¿cuánto tardarías en llegar a la Luna? =================
random.seed(11)
RE = 100.0
R = RE  # para mat_tierra
TI = Vector((0, 0, 0))
LU = Vector((60 * RE, 0, 0))
tierra = prim(bpy.ops.mesh.primitive_uv_sphere_add, mat_tierra(), None, TI, segments=192, ring_count=96, radius=RE)
nubes = prim(bpy.ops.mesh.primitive_uv_sphere_add, mat_nubes(1.2 / RE, 0.56, 'nubV'), None, TI, segments=192, ring_count=96, radius=RE * 1.008)
atm = prim(bpy.ops.mesh.primitive_uv_sphere_add, mat_atmosfera(), None, TI, segments=128, ring_count=64, radius=RE * 1.03)
def crater_mat(name):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 14; link(nt, tc.outputs['Generated'], v.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; n.inputs['Detail'].default_value = 12; link(nt, tc.outputs['Generated'], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.3, (0.22, 0.22, 0.22)), (0.7, (0.62, 0.61, 0.6))]); link(nt, n.outputs['Fac'], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.95; link(nt, cr.outputs[0], b.inputs['Base Color'])
    rc = nt.nodes.new('ShaderNodeMapRange'); rc.inputs[2].default_value = 0.25; link(nt, v.outputs['Distance'], rc.inputs[0])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; link(nt, rc.outputs[0], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0]); return m
mLuna = crater_mat('lunaV')
luna = prim(bpy.ops.mesh.primitive_uv_sphere_add, mLuna, None, LU, segments=128, ring_count=64, radius=27)
# camino brillante de la Tierra a la Luna
mCam = M('camino', (0.3, 0.7, 1.0), 0.5, 0, (0.3, 0.7, 1.0), 3)
camino = prim(bpy.ops.mesh.primitive_cube_add, mCam, None, ((RE + LU.x - 27) / 2, 0, 0), sca=(LU.x - 27 - RE, 0.6, 0.02), size=1, sm=False)
for o_ in (tierra, nubes, atm, luna, camino): o_.visible_shadow = False
def punto(k): return Vector((RE + (LU.x - 27 - RE) * k, 0, 0.05))

# vehículos
pers, pers_c, pers_b = maniqui('CAMINANTE', (0.2, 0.4, 0.8), (0.15, 0.15, 0.2))
pers.scale = (2, 2, 2)
carro = nuevo_grupo('CARRO')
mR = M('carroR', (0.8, 0.05, 0.05), 0.25, 0.3, coat=1.0); mN = M('carroN', (0.02, 0.02, 0.02), 0.6); mV = M('carroV', (0.05, 0.08, 0.12), 0.05, 0.5)
prim(bpy.ops.mesh.primitive_cube_add, mR, carro, (0, 0, 0.75), sca=(4.2, 1.8, 0.7), size=1)
prim(bpy.ops.mesh.primitive_cube_add, mV, carro, (-0.3, 0, 1.35), sca=(2.2, 1.6, 0.6), size=1)
ruedas = []
for x in (1.35, -1.35):
    for y in (0.85, -0.85):
        w_ = nuevo_grupo('rueda'); w_.parent = carro; w_.location = (x, y, 0.38)
        prim(bpy.ops.mesh.primitive_cylinder_add, mN, w_, (0, 0, 0), (math.pi / 2, 0, 0), vertices=24, radius=0.38, depth=0.3); ruedas.append(w_)
avion = nuevo_grupo('AVION')
mav = M('avionV', (0.95, 0.95, 0.96), 0.3, coat=0.5); mavA = M('avionVA', (0.05, 0.2, 0.6), 0.3)
prim(bpy.ops.mesh.primitive_cylinder_add, mav, avion, (0, 0, 0), (0, math.pi / 2, 0), vertices=32, radius=1.0, depth=18)
prim(bpy.ops.mesh.primitive_uv_sphere_add, mav, avion, (9, 0, 0), sca=(2.5, 1, 1), segments=24, ring_count=12, radius=1)
prim(bpy.ops.mesh.primitive_cube_add, mav, avion, (0.5, 0, -0.4), sca=(3, 15, 0.18), size=1)
prim(bpy.ops.mesh.primitive_cube_add, mavA, avion, (-8.5, 0, 2.0), (0, 0.45, 0), sca=(2, 0.15, 2.6), size=1)
prim(bpy.ops.mesh.primitive_cube_add, mav, avion, (-8.5, 0, 0.4), sca=(1.5, 5.5, 0.12), size=1)
for y in (-4, 4): prim(bpy.ops.mesh.primitive_cylinder_add, mavA, avion, (1.8, y, -1.1), (0, math.pi / 2, 0), vertices=24, radius=0.55, depth=2.5)
apolo = nuevo_grupo('APOLO')
mAp = M('apoloV', (0.85, 0.85, 0.85), 0.3, 0.8); mSM = M('smV', (0.7, 0.7, 0.72), 0.3, 0.9)
prim(bpy.ops.mesh.primitive_cone_add, mAp, apolo, (1.6, 0, 0), (0, math.pi / 2, 0), vertices=48, radius1=2.0, radius2=0.4, depth=3.2)
prim(bpy.ops.mesh.primitive_cylinder_add, mSM, apolo, (-1.6, 0, 0), (0, math.pi / 2, 0), vertices=48, radius=2.0, depth=3.6)
prim(bpy.ops.mesh.primitive_cone_add, M('tobera', (0.3, 0.3, 0.32), 0.4, 0.8), apolo, (-4.0, 0, 0), (0, math.pi / 2, 0), vertices=32, radius1=1.1, radius2=0.4, depth=1.4)
llama = prim(bpy.ops.mesh.primitive_cone_add, M('llamaA', (0.5, 0.7, 1), 0.5, 0, (0.5, 0.75, 1.0), 25), apolo, (-6.2, 0, 0), (0, math.pi / 2, 0), vertices=24, radius1=0.15, radius2=1.0, depth=3.2)
llama.visible_shadow = False
sonda = nuevo_grupo('SONDA')
mOro = M('oroV', (0.9, 0.65, 0.15), 0.25, 0.95)
prim(bpy.ops.mesh.primitive_uv_sphere_add, M('disco', (0.92, 0.92, 0.9), 0.35), sonda, (0, 0, 0), (0, math.pi / 2, 0), sca=(1, 2.1, 2.1), segments=32, ring_count=16, radius=1)
prim(bpy.ops.mesh.primitive_cube_add, mOro, sonda, (-1.2, 0, 0), sca=(1.4, 1.4, 1.0), size=1, sm=False)
prim(bpy.ops.mesh.primitive_cylinder_add, M('rtg', (0.3, 0.3, 0.3), 0.5, 0.8), sonda, (-1.4, 0, -2.2), (0.4, 0, 0), vertices=8, radius=0.25, depth=3, sm=False)
haz = prim(bpy.ops.mesh.primitive_uv_sphere_add, M('luzH', (1, 1, 0.9), 0.5, 0, (1, 0.97, 0.85), 60), None, (0, 0, 0), sca=(260, 6, 6), segments=16, ring_count=8, radius=1)
haz.visible_shadow = False
VEH = {'pie': pers, 'carro': carro, 'avion': avion, 'apolo': apolo, 'sonda': sonda, 'luz': haz}
# noche en el pasto (gancho/cierre)
N0 = Vector((0, 0, -30000))
pasto = prim(bpy.ops.mesh.primitive_plane_add, mat_terreno(), None, N0, sca=(3000, 3000, 1), size=2, sm=False)
lunaN = prim(bpy.ops.mesh.primitive_uv_sphere_add, M('lunaNoche', (0.9, 0.9, 0.85), 0.9, 0, (0.95, 0.95, 0.88), 2.2), None, N0 + Vector((200, 2500, 700)), segments=64, ring_count=32, radius=140)
lunaN.visible_shadow = False
mira, mira_c, mira_b = maniqui('MIRON', (0.3, 0.3, 0.35), (0.1, 0.1, 0.12))
mira.location = N0

def lerp_log(a, b, x): return math.exp(math.log(a) + (math.log(b) - math.log(a)) * x)
for nombre, f0, f1_ in SEG:
    dur = (f1_ - f0) / FPS
    for k_, o_ in VEH.items(): vis(o_, f0, k_ == nombre)
    for f in range(f0, f1_ + 1):
        t = (f - f0) / FPS; u = ss(t / max(dur, 0.1)); ul = t / max(dur, 0.1); T = f / FPS
        tierra.rotation_euler.z = T * 0.03; tierra.keyframe_insert('rotation_euler', frame=f)
        if nombre in ('gancho', 'cierre'):
            pos = N0 + Vector((-1.8 + 0.6 * ul, -3.2, 0.9)); camara(f, pos, N0 + Vector((0.6, 4, 1.9 + 0.6 * u)))
            luz(f, 70, 160, 0.6, (0.7, 0.75, 0.9)); cielo(f, 1, 0.8)
        elif nombre == 'promesa':
            a = math.radians(-60 + 30 * ul); d = 600
            pos = TI + Vector((math.cos(a) * d, math.sin(a) * d, 120)); camara(f, pos, TI + Vector((300 * u, 0, 0))); luz(f, 70, -60, 4); cielo(f, 1, 1)
        elif nombre in ('dist', 'resumen'):
            pos = TI + Vector((lerp(-420, -380, u), lerp(-160, -120, u), 70)); camara(f, pos, LU + Vector((0, 0, 0)))
            luz(f, 60, -90, 4); cielo(f, 1, 1)
        else:
            prog = {'pie': 0.02, 'carro': 0.08, 'avion': 0.2, 'apolo': 0.5, 'sonda': 0.75, 'luz': 0.4}[nombre]
            vel = {'pie': 0.0004, 'carro': 0.003, 'avion': 0.01, 'apolo': 0.04, 'sonda': 0.05, 'luz': 0.0}[nombre]
            p = punto(prog + vel * t)
            o = VEH[nombre]
            if nombre == 'pie':
                ph = 2 * math.pi * 1.0 * t
                mira_b.rotation_euler = (0, 0, 0)
                pers_c.rotation_euler = (0, 0.05, 0); pers_c.keyframe_insert('rotation_euler', frame=f)
                pers_b.rotation_euler = (0, 0.4 * math.sin(ph), 0); pers_b.keyframe_insert('rotation_euler', frame=f)
                o.location = p; o.rotation_euler = (0, 0, 0)
                cam_off = Vector((8.4 + 2 * ul, -2.5, 2.6)); tgt = p + Vector((0, 0, 2.2))
            elif nombre == 'carro':
                for w_ in ruedas: w_.rotation_euler = (0, T * 12, 0); w_.keyframe_insert('rotation_euler', frame=f)
                o.location = p; cam_off = Vector((11 - 2 * ul, -3, 2.4)); tgt = p + Vector((0, 0, 1))
            elif nombre == 'avion':
                o.location = p + Vector((0, 0, 3)); cam_off = Vector((45 - 8 * ul, -11, 8)); tgt = p + Vector((0, 0, 3))
            elif nombre == 'apolo':
                llama.scale = (1, 1, 1 + 0.25 * math.sin(T * 30)); llama.keyframe_insert('scale', frame=f)
                o.location = p + Vector((0, 0, 2)); cam_off = Vector((22 - 5 * ul, -6, 4)); tgt = p + Vector((0, 0, 2))
            elif nombre == 'sonda':
                o.location = p + Vector((0, 0, 2)); o.rotation_euler = (0, 0, T * 0.2); o.keyframe_insert('rotation_euler', frame=f)
                cam_off = Vector((12 - 3 * ul, -3, 2.5)); tgt = p + Vector((0, 0, 2))
            else:  # luz: un destello que va de la Tierra a la Luna en ~1.3 s y se repite
                k = (t / 1.3) % 1.0
                q = punto(k); o.location = q + Vector((0, 0, 1))
                o.keyframe_insert('location', frame=f)
                camara(f, TI + Vector((-400, -150, 60)), LU); luz(f, 60, -90, 4); cielo(f, 1, 1)
                continue
            o.keyframe_insert('location', frame=f)
            camara(f, p + cam_off, tgt); luz(f, 55, 110, 4); cielo(f, 1, 1)
pasto.visible_shadow = False
finalizar()
