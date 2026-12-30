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

