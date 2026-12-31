
# ================= utilidades comunes =================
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
def roca(name, c1, c2, scale=0.8, bumpS=0.5, coords='Object'):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 12
    link(nt, tc.outputs[coords], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, [(0.35, c1), (0.7, c2)]); link(nt, n.outputs['Fac'], cr.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.9
    link(nt, cr.outputs[0], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = bumpS
    link(nt, n.outputs['Fac'], bump.inputs['Height']); link(nt, bump.outputs[0], b.inputs['Normal'])
    link(nt, b.outputs[0], out.inputs[0])
    return m
def emisivo_ruido(name, cols, scale=1.0, fuerza=6.0, coords='Object'):
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); link(nt, tc.outputs[coords], mp.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 10; n.inputs['Roughness'].default_value = 0.65
    link(nt, mp.outputs[0], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); rampa(cr, cols); link(nt, n.outputs['Fac'], cr.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = fuerza
    link(nt, cr.outputs[0], em.inputs[0]); link(nt, em.outputs[0], out.inputs[0])
    return m, mp
def transparente(name, col, alpha=0.3, emis=0.0):
    m, nt, out = nodes_mat(name)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.05
    try:
        b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.31
    except Exception: pass
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 1 - alpha
    link(nt, b.outputs[0], mx.inputs[1]); link(nt, tr.outputs[0], mx.inputs[2])
    if emis:
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = emis
        ad = nt.nodes.new('ShaderNodeAddShader'); link(nt, mx.outputs[0], ad.inputs[0]); link(nt, em.outputs[0], ad.inputs[1]); link(nt, ad.outputs[0], out.inputs[0])
    else:
        link(nt, mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
def maniqui(nombre, cTorso, cPierna, cPiel=(0.75, 0.55, 0.4), gorro=None):
    g = nuevo_grupo(nombre)
    mt = M(nombre + 't', cTorso, 0.6); mp = M(nombre + 'p', cPierna, 0.7); mk = M(nombre + 'k', cPiel, 0.5)
    cuerpo = pivote(nombre + 'c', g, (0, 0, 0))
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mt, cuerpo, (0, 0, 1.3), sca=(0.24, 0.32, 0.4), segments=24, ring_count=12, radius=1)
    prim(bpy.ops.mesh.primitive_uv_sphere_add, mk, cuerpo, (0, 0, 1.8), segments=24, ring_count=12, radius=0.14)
    if gorro:
        prim(bpy.ops.mesh.primitive_uv_sphere_add, M(nombre + 'g', gorro, 0.8), cuerpo, (0, 0, 1.86), sca=(1.15, 1.15, 0.9), segments=24, ring_count=12, radius=0.17)
    for y in (0.13, -0.13):
        prim(bpy.ops.mesh.primitive_cylinder_add, mp, cuerpo, (0, y, 0.48), vertices=12, radius=0.09, depth=0.95)
    brazos = pivote(nombre + 'b', cuerpo, (0, 0, 1.5))
    for y in (0.3, -0.3):
        prim(bpy.ops.mesh.primitive_cylinder_add, mt, brazos, (0.15, y, -0.25), (0, 0.5, 0), vertices=10, radius=0.07, depth=0.6)
    return g, cuerpo, brazos

# mundo con cielo de día / espacio / color plano
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
wo = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sep.inputs[0])
crW = nt.nodes.new('ShaderNodeValToRGB'); rampa(crW, [(0.0, (0.78, 0.87, 1.0)), (0.45, (0.10, 0.32, 0.88))]); link(nt, sep.outputs[2], crW.inputs[0])
vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 800; link(nt, tc.outputs['Generated'], vor.inputs['Vector'])
st = nt.nodes.new('ShaderNodeMapRange'); st.inputs[1].default_value = 0.0; st.inputs[2].default_value = 0.06; st.inputs[3].default_value = 3.0; st.inputs[4].default_value = 0.0
link(nt, vor.outputs['Distance'], st.inputs[0])
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.85; link(nt, vor.outputs['Color'], gt.inputs[0])
sm_ = nt.nodes.new('ShaderNodeMath'); sm_.operation = 'MULTIPLY'; link(nt, st.outputs[0], sm_.inputs[0]); link(nt, gt.outputs[0], sm_.inputs[1])
mixw = nt.nodes.new('ShaderNodeMix'); mixw.data_type = 'RGBA'; link(nt, crW.outputs[0], mixw.inputs[6]); link(nt, sm_.outputs[0], mixw.inputs[7])
mixc = nt.nodes.new('ShaderNodeMix'); mixc.data_type = 'RGBA'; link(nt, mixw.outputs[2], mixc.inputs[6]); mixc.inputs[7].default_value = (0.02, 0.02, 0.03, 1)
bg = nt.nodes.new('ShaderNodeBackground'); link(nt, mixc.outputs[2], bg.inputs[0]); link(nt, bg.outputs[0], wo.inputs[0])
fac = mixw.inputs['Factor']; facC = mixc.inputs['Factor']; colC = mixc.inputs[7]; strn = bg.inputs['Strength']
sun = bpy.data.lights.new('sol', 'SUN'); sun.energy = 4.5; sun.angle = math.radians(1.5)
so = bpy.data.objects.new('sol', sun); sc.collection.objects.link(so)
cam = bpy.data.cameras.new('cam'); cam.lens = 26; cam.clip_start = 0.05; cam.clip_end = 1e6
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co; co.rotation_mode = 'QUATERNION'
prevq = [None]
def camara(f, pos, tgt):
    q = (tgt - pos).to_track_quat('-Z', 'Y')
    if prevq[0] is not None and prevq[0].dot(q) < 0: q.negate()
    prevq[0] = q.copy()
    co.location = pos; co.rotation_quaternion = q
    co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f)
    d = (pos - tgt).length
    cam.clip_start = 0.1 if d < 300 else 2.0; cam.keyframe_insert('clip_start', frame=f)
SKY = [None]; SKY_K = [1.0]
def luz(f, rx, rz, e=4.5, col=(1, 0.97, 0.92)):
    if SKY[0] is not None:
        SKY[0].sun_elevation = math.radians(max(1, 90 - rx)); SKY[0].sun_rotation = math.radians(rz - 180)
        SKY[0].keyframe_insert('sun_elevation', frame=f); SKY[0].keyframe_insert('sun_rotation', frame=f)
    so.rotation_euler = (math.radians(rx), 0, math.radians(rz)); so.keyframe_insert('rotation_euler', frame=f)
    sun.energy = e; sun.keyframe_insert('energy', frame=f); sun.color = col; sun.keyframe_insert('color', frame=f)
def cielo(f, espacio=0.0, s=1.0, plano=0.0, col=(0.02, 0.02, 0.03)):
    fac.default_value = espacio; fac.keyframe_insert('default_value', frame=f)
    facC.default_value = plano; facC.keyframe_insert('default_value', frame=f)
    colC.default_value = (*col, 1); colC.keyframe_insert('default_value', frame=f)
    strn.default_value = s * SKY_K[0]; strn.keyframe_insert('default_value', frame=f)
def lerp(a, b, x): return a + (b - a) * x
def ss(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def vis(o, f, on):
    for h in [o] + list(o.children_recursive):
        h.hide_render = not on; h.keyframe_insert('hide_render', frame=f)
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
def finalizar(extra_ids=()):
    sc.frame_start = P.get('f_ini', 1); sc.frame_end = P.get('f_fin', NF)
    for idb in [o for o in bpy.data.objects] + [cam, sun, sc.world.node_tree] + list(extra_ids):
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
        if P.get('real'): r_render(P['real'].get('muestras', 24))
        im = sc.render.image_settings
        try: im.media_type = 'VIDEO'
        except Exception: pass
        im.file_format = 'FFMPEG'
        sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
        sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.ffmpeg.ffmpeg_preset = 'GOOD'
        if P.get('stills'):
            try: im.media_type = 'IMAGE'
            except Exception: pass
            im.file_format = 'JPEG'; im.quality = 92
            import time
            for fr in P['stills']:
                sc.frame_set(fr); sc.render.filepath = OUT + '%04d.jpg' % fr
                t0 = time.time(); bpy.ops.render.render(write_still=True); print('TIEMPO', fr, round(time.time() - t0, 2))
        else:
            sc.render.filepath = OUT
            bpy.ops.render.render(animation=True)
    print('LISTO_RENDER')
