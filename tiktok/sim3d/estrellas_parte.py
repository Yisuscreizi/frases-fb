
# ================= ESCENA: tamaño de las estrellas =================
# Todo en un mismo lugar; los cuerpos se alinean y la cámara se aleja (escala logarítmica en el tiempo).
R = 1.0  # para mat_tierra
def esfera(loc, r, mat, seg=128):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object; smooth(o); o.data.materials.append(mat); return o
def mat_bandas(name, cols, scale=6):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w_ = nt.nodes.new('ShaderNodeTexWave'); w_.wave_type = 'BANDS'; w_.bands_direction = 'Z'; w_.inputs['Scale'].default_value = scale; w_.inputs['Distortion'].default_value = 6; w_.inputs['Detail'].default_value = 4
    link(nt, tc.outputs['Generated'], w_.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, cols); link(nt, w_.outputs['Fac'], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8; link(nt, cr.outputs[0], b.inputs['Base Color'])
    link(nt, b.outputs[0], out.inputs[0]); return m
def estrella_mat(name, cols, f=6):
    m, mp = emisivo_ruido(name, cols, 4, f, 'Generated'); return m, mp
# radios en "unidades Tierra" (escalados)
RT = 1.0
cuerpos = {}
cuerpos['tierra'] = esfera((0, 0, 0), RT, mat_tierra(), 128)
cuerpos['jupiter'] = esfera((0, 0, 0), 11.2, mat_bandas('jup', [(0.2, (0.75, 0.6, 0.45)), (0.5, (0.9, 0.82, 0.7)), (0.8, (0.6, 0.4, 0.28))]), 128)
ms, msm = estrella_mat('solE', [(0.35, (1.0, 0.35, 0.02)), (0.6, (1.0, 0.7, 0.15)), (0.8, (1.0, 0.95, 0.6))], 6)
cuerpos['sol'] = esfera((0, 0, 0), 109, ms, 128)
msi, msim = estrella_mat('sirio', [(0.35, (0.6, 0.75, 1.0)), (0.7, (0.95, 0.97, 1.0))], 8)
cuerpos['sirio'] = esfera((0, 0, 0), 109 * 1.7, msi, 128)
mbe, mbem = estrella_mat('betel', [(0.3, (0.6, 0.06, 0.0)), (0.55, (1.0, 0.25, 0.02)), (0.8, (1.0, 0.55, 0.2))], 4)
cuerpos['betel'] = esfera((0, 0, 0), 109 * 700, mbe, 128)
mst, mstm = estrella_mat('steph', [(0.3, (0.5, 0.03, 0.0)), (0.55, (0.95, 0.18, 0.02)), (0.8, (1.0, 0.45, 0.15))], 4)
cuerpos['steph'] = esfera((0, 0, 0), 109 * 2150, mst, 128)
for o in cuerpos.values(): o.visible_shadow = False
# todos se apoyan en una línea: el borde izquierdo de cada uno en x=0 (para comparar), centrados en z=0
orden = ['tierra', 'jupiter', 'sol', 'sirio', 'betel', 'steph']
xs = {}
x = 0.0
for k in orden:
    r = cuerpos[k].dimensions.x / 2
    cuerpos[k].location = (x + r, r, 0); xs[k] = x + r
    x += 2 * r * 1.08
avion = nuevo_grupo('AVION')
mav = M('avionB', (0.95, 0.95, 0.96), 0.3)
prim(bpy.ops.mesh.primitive_cylinder_add, mav, avion, (0, 0, 0), (0, math.pi / 2, 0), vertices=24, radius=0.25, depth=4)
prim(bpy.ops.mesh.primitive_cube_add, mav, avion, (0, 0, 0), sca=(0.8, 4, 0.08), size=1)
prim(bpy.ops.mesh.primitive_cube_add, mav, avion, (-1.8, 0, 0.5), (0, 0.4, 0), sca=(0.5, 0.06, 0.9), size=1)
sun.energy = 4

_cam0 = camara
def camara(f, pos, tgt, plano=True):
    if plano:
        dy = tgt.y; pos = pos - Vector((0, dy, 0)); tgt = Vector((tgt.x, 0, tgt.z))
    _cam0(f, pos, tgt)
def mirar(f, k, factor, lateral=0.0, alto=0.12):
    c = Vector(cuerpos[k].location); r = cuerpos[k].dimensions.x / 2
    d = r * factor
    pos = c + Vector((lateral * d, -d, alto * d)); camara(f, pos, c)
for nombre, f0, f1_ in SEG:
    dur = (f1_ - f0) / FPS
    vis(avion, f0, nombre == 'avion')
    nivel = {'gancho': ['tierra', 'sol'], 'tierra': ['tierra'], 'jupiter': ['tierra', 'jupiter'], 'sol': ['tierra', 'jupiter', 'sol'],
             'sirio': ['tierra', 'jupiter', 'sol', 'sirio'], 'betel': ['tierra', 'jupiter', 'sol', 'sirio', 'betel'], 'cierre': ['tierra']}.get(nombre, orden)
    for k_, o_ in cuerpos.items(): vis(o_, f0, k_ in nivel)
    for f in range(f0, f1_ + 1):
        t = (f - f0) / FPS; u = ss(t / max(dur, 0.1)); ul = t / max(dur, 0.1); T = f / FPS
        for mp_ in (msm, msim, mbem, mstm):
            mp_.inputs['Location'].default_value = (T * 0.02, 0, T * 0.015); mp_.inputs['Location'].keyframe_insert('default_value', frame=f)
        cuerpos['tierra'].rotation_euler.z = T * 0.15; cuerpos['tierra'].keyframe_insert('rotation_euler', frame=f)
        cuerpos['jupiter'].rotation_euler.z = T * 0.25; cuerpos['jupiter'].keyframe_insert('rotation_euler', frame=f)
        if nombre == 'gancho':
            mirar(f, 'sol', lerp(5.5, 4.0, u), 0.2); luz(f, 90, 0, 3)
        elif nombre == 'tierra':
            mirar(f, 'tierra', lerp(3.5, 4.5, u), -0.3); luz(f, 70, -60, 4)
        elif nombre == 'jupiter':
            # se ve la Tierra a la izquierda y Júpiter
            c = (Vector(cuerpos['tierra'].location) + Vector(cuerpos['jupiter'].location)) / 2
            d = lerp(45, 60, u); camara(f, c + Vector((0, -d, d * 0.15)), c); luz(f, 70, -60, 4)
        elif nombre == 'sol':
            c = Vector(cuerpos['sol'].location) - Vector((60, 0, 0)); d = lerp(300, 420, u)
            camara(f, c + Vector((0, -d, d * 0.12)), c); luz(f, 70, -60, 4)
        elif nombre == 'sirio':
            c = (Vector(cuerpos['sol'].location) + Vector(cuerpos['sirio'].location)) / 2; d = lerp(700, 900, u)
            camara(f, c + Vector((0, -d, d * 0.1)), c); luz(f, 70, -60, 4)
        elif nombre == 'betel':
            c0 = (Vector(cuerpos['sol'].location) + Vector(cuerpos['sirio'].location)) / 2
            c1 = Vector(cuerpos['betel'].location)
            d0, d1 = 900, 109 * 700 * 3.2
            k_ = ss(ul * 1.4)
            d = math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * k_)
            c = c0.lerp(c1, k_)
            camara(f, c + Vector((0, -d, d * 0.1)), c); luz(f, 70, -60, 4)
        elif nombre in ('uy', 'tierrita'):
            if nombre == 'uy':
                c0 = Vector(cuerpos['betel'].location); c1 = Vector(cuerpos['steph'].location)
                d0, d1 = 109 * 700 * 3.2, 109 * 2150 * 3.4
                k_ = ss(ul * 1.3)
                d = math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * k_)
                c = c0.lerp((c0 + c1) / 2, k_)
                camara(f, c + Vector((0, -d, d * 0.1)), c)
            else:
                # acercamiento brutal hasta la Tierra junto a la estrella gigante
                c1 = Vector(cuerpos['tierra'].location)
                d0, d1 = 109 * 2150 * 3.4, 6.0
                d = math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * ss(ul))
                c0 = (Vector(cuerpos['betel'].location) + Vector(cuerpos['steph'].location)) / 2
                c = c0.lerp(c1, ss(ul) ** 0.15)
                camara(f, c + Vector((0, -d, d * 0.1)), c)
            luz(f, 70, -60, 4)
        elif nombre == 'avion':
            st = cuerpos['steph']; r = st.dimensions.x / 2; c = Vector(st.location)
            a = -math.pi / 2 + 0.03 * t
            p = c + Vector((math.cos(a) * r * 1.0006, math.sin(a) * r * 1.0006, 0))
            avion.location = p + Vector((0, 0, 0)); avion.rotation_euler = (math.pi / 2, 0, a + math.pi / 2)
            avion.keyframe_insert('location', frame=f); avion.keyframe_insert('rotation_euler', frame=f)
            camara(f, p + Vector((-6, -10, 3)), p, False); luz(f, 70, -60, 4)
        elif nombre == 'resumen':
            k_ = ss(ul); d = math.exp(math.log(80) + (math.log(109 * 2150 * 3.4) - math.log(80)) * k_)
            c = Vector(cuerpos['tierra'].location).lerp((Vector(cuerpos['betel'].location) + Vector(cuerpos['steph'].location)) / 2, k_ ** 0.3)
            camara(f, c + Vector((0, -d, d * 0.1)), c); luz(f, 70, -60, 4)
        elif nombre == 'cierre':
            mirar(f, 'tierra', lerp(3.0, 2.2, u), 0.3); luz(f, 70, -60, 4)
        cielo(f, 1, 1)
cam.clip_end = 1e8
# clip_start proporcional a la distancia (escala gigante)
for fc in todas_fcurves(cam):
    pass
finalizar([msm.id_data, msim.id_data, mbem.id_data, mstm.id_data])
