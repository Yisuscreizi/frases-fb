
# ================= CAPA DE REALISMO (8 capas) =================
# 1 geometría con detalle (bisel + subdivisión)   2 materiales PBR con variación
# 3 dispersión atmosférica (cielo físico)         4 luz global / trazado de rayos
# 5 nubes volumétricas                             6 océano con olas y espuma
# 7 desenfoque de movimiento + profundidad de campo + vibración de cámara
# 8 posproceso (bloom, aberración, grano, viñeta) -> se hace en sobre.py
REAL = P.get('real', {})

def r_detalle_geom(objs=None, ancho=0.02):
    for o in (objs or [o for o in bpy.data.objects if o.type == 'MESH']):
        if len(o.data.polygons) > 4000 or o.dimensions.length > 2000: continue
        if any(m.type == 'BEVEL' for m in o.modifiers): continue
        dims = [d for d in o.dimensions if d > 1e-4] or [1]
        w_world = min(0.5, 0.04 * min(dims), ancho * max(dims))
        sc_ = max(abs(o.scale.x), abs(o.scale.y), abs(o.scale.z), 1e-6)
        b = o.modifiers.new('bisel', 'BEVEL'); b.width = w_world / sc_; b.segments = 2
        b.limit_method = 'ANGLE'
        b.harden_normals = False

def r_pbr(mats=None, var=0.25, micro=0.15):
    for m in (mats or list(bpy.data.materials)):
        if not m.use_nodes: continue
        nt = m.node_tree
        bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']
        for b in bs:
            if b.inputs['Roughness'].is_linked or b.inputs['Normal'].is_linked: continue
            r0 = b.inputs['Roughness'].default_value
            tc = nt.nodes.new('ShaderNodeTexCoord')
            n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 18; n.inputs['Detail'].default_value = 10
            link(nt, tc.outputs['Object'], n.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = max(0.02, r0 - var * 0.5); mr.inputs[4].default_value = min(1, r0 + var * 0.5)
            link(nt, n.outputs['Fac'], mr.inputs[0]); link(nt, mr.outputs[0], b.inputs['Roughness'])
            bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = micro; bump.inputs['Distance'].default_value = 0.02
            n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 120; n2.inputs['Detail'].default_value = 6
            link(nt, tc.outputs['Object'], n2.inputs['Vector']); link(nt, n2.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
            # suciedad sutil en el color
            if not b.inputs['Base Color'].is_linked:
                c0 = b.inputs['Base Color'].default_value[:]
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
                mx.inputs[6].default_value = c0
                n3 = nt.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 4; link(nt, tc.outputs['Object'], n3.inputs['Vector'])
                cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.3, (0.82, 0.82, 0.82)), (0.7, (1, 1, 1))]); link(nt, n3.outputs['Fac'], cr.inputs[0])
                link(nt, cr.outputs[0], mx.inputs[7]); mx.inputs['Factor'].default_value = 1.0
                link(nt, mx.outputs[2], b.inputs['Base Color'])

def r_cielo_fisico(elev=25, rot=200, alt=0.0, fuerza=1.0, mezcla_espacio=None):
    """Cielo físico (dispersión de Rayleigh/Mie). Reemplaza el gradiente del mundo."""
    nt = sc.world.node_tree
    sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(rot); sky.altitude = alt
    sky.air_density = 1.0; sky.aerosol_density = 1.2; sky.ozone_density = 1.0; sky.sun_intensity = 0.35
    # el cielo físico entra en lugar del degradado azul (crW)
    for l in list(nt.links):
        if l.from_node == crW: nt.links.remove(l)
    link(nt, sky.outputs[0], mixw.inputs[6])
    SKY[0] = sky; SKY_K[0] = 0.07 * fuerza
    return sky

def r_neblina(dens=0.00015, col=(0.75, 0.82, 0.95), aniso=0.2, centro=(0, 0, 0), tam=(40000, 40000, 6000)):
    """Neblina de lejanía (perspectiva aérea) dentro de una caja grande."""
    bpy.ops.mesh.primitive_cube_add(location=(centro[0], centro[1], centro[2] + tam[2] / 2 - 50), size=1); o = bpy.context.object; o.scale = tam
    m = bpy.data.materials.new('neblina'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = dens
    v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = aniso
    link(nt, v.outputs[0], out.inputs['Volume']); o.data.materials.append(m); o.visible_shadow = False
    return o

def r_nubes_vol(centro, tam, dens=0.6, escala=3.0, cobertura=0.55, color=(1, 1, 1)):
    bpy.ops.mesh.primitive_cube_add(location=centro, size=1); o = bpy.context.object; o.scale = tam
    m = bpy.data.materials.new('nubeVol'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = 0.6
    link(nt, tc.outputs['Generated'], n.inputs['Vector'])
    # forma: más denso al centro vertical (base plana arriba esponjoso)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sep.inputs[0])
    g = nt.nodes.new('ShaderNodeMapRange'); g.inputs[1].default_value = 0.0; g.inputs[2].default_value = 0.35; link(nt, sep.outputs[2], g.inputs[0])
    g2 = nt.nodes.new('ShaderNodeMapRange'); g2.inputs[1].default_value = 1.0; g2.inputs[2].default_value = 0.6; link(nt, sep.outputs[2], g2.inputs[0])
    mlt = nt.nodes.new('ShaderNodeMath'); mlt.operation = 'MULTIPLY'; link(nt, g.outputs[0], mlt.inputs[0]); link(nt, g2.outputs[0], mlt.inputs[1])
    th = nt.nodes.new('ShaderNodeMapRange'); th.inputs[1].default_value = cobertura; th.inputs[2].default_value = cobertura + 0.12; link(nt, n.outputs['Fac'], th.inputs[0])
    d = nt.nodes.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; link(nt, th.outputs[0], d.inputs[0]); link(nt, mlt.outputs[0], d.inputs[1])
    d2 = nt.nodes.new('ShaderNodeMath'); d2.operation = 'MULTIPLY'; d2.inputs[1].default_value = dens; link(nt, d.outputs[0], d2.inputs[0])
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (*color, 1); v.inputs['Anisotropy'].default_value = 0.5
    link(nt, d2.outputs[0], v.inputs['Density']); link(nt, v.outputs[0], out.inputs['Volume'])
    o.data.materials.append(m); o.visible_shadow = True
    return o, n

def r_oceano(centro, tam=400, escala_ola=1.6, picos=1.4, profundo=(0.01, 0.05, 0.08), rep=4):
    bpy.ops.mesh.primitive_plane_add(location=centro, size=2); o = bpy.context.object
    om = o.modifiers.new('oceano', 'OCEAN')
    om.geometry_mode = 'GENERATE'; om.spatial_size = int(tam); om.resolution = 14; om.repeat_x = rep; om.repeat_y = rep
    om.wave_scale = escala_ola; om.choppiness = picos; om.wind_velocity = 18; om.use_foam = False
    o.location = (centro[0] - tam * rep / 2, centro[1] - tam * rep / 2, centro[2])
    m = bpy.data.materials.new('agua'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*profundo, 1); b.inputs['Roughness'].default_value = 0.04
    try: b.inputs['Coat Weight'].default_value = 0.6
    except Exception: pass
    link(nt, b.outputs[0], out.inputs[0]); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    om.time = 0; om.keyframe_insert('time', frame=1); om.time = NF / FPS; om.keyframe_insert('time', frame=NF)
    return o, om

def r_camara_cine(enfoque=None, f_stop=2.8, temblor=0.0):
    cam.dof.use_dof = enfoque is not None
    if enfoque is not None:
        cam.dof.focus_object = enfoque; cam.dof.aperture_fstop = f_stop
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    if temblor > 0:
        # vibración suave (ruido) encima de la animación de la cámara
        try:
            ad = co.animation_data
            for fc in todas_fcurves(co):
                if fc.data_path == 'location':
                    nm = fc.modifiers.new('NOISE'); nm.scale = 18; nm.strength = temblor; nm.phase = fc.array_index * 13
        except Exception: pass

def r_render(muestras=24):
    ee = sc.eevee
    for k, v in [('taa_render_samples', min(muestras, 16)), ('use_raytracing', True), ('use_shadows', True), ('shadow_resolution_scale', 0.75),
                 ('use_fast_gi', True), ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('volumetric_tile_size', '8'), ('volumetric_samples', 48),
                 ('use_volumetric_shadows', True), ('volumetric_end', 20000.0), ('motion_blur_steps', 1)]:
        try: setattr(ee, k, v)
        except Exception: pass
    try:
        ee.ray_tracing_method = 'SCREEN'; ee.ray_tracing_options.resolution_scale = '2'
    except Exception: pass
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
