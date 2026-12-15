"""Escenas 3D estilo caricatura (low-poly) para portadas, con Blender (bpy).
uso: python3 escena3d.py '<json>' salida.png
json: {"preset": "calle|carretera|estacionamiento|elevador|cocina",
       "hora": "dia|tarde|noche", "lluvia": false, "colores": ["azul","rojo"],
       "extra": ["semaforo","camion","humo","agua","conos"], "seed": 1}
"""
import bpy, sys, json, math, random
from mathutils import Vector

ARGS = json.loads(sys.argv[-2]); OUT = sys.argv[-1]
random.seed(ARGS.get('seed', 1))
W, H = 1080, 1920

PAL = {'azul': (0.08, 0.25, 0.85), 'rojo': (0.85, 0.08, 0.06), 'blanco': (0.85, 0.86, 0.9),
       'gris': (0.45, 0.47, 0.52), 'amarillo': (0.95, 0.7, 0.05), 'negro': (0.05, 0.05, 0.06),
       'verde': (0.1, 0.5, 0.25), 'naranja': (0.95, 0.4, 0.05)}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = ARGS.get('samples', 24)
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = ARGS.get('pct', 100)
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

_mats = {}
def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, trans=0.0):
    k = (name, col, rough, metal, emit, alpha, trans)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1)
        b.inputs['Emission Strength'].default_value = emit
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    _mats[k] = m
    return m

def box(loc, size, m, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bm = o.modifiers.new('b', 'BEVEL'); bm.width = bevel; bm.segments = 3
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth() if bevel else None
    return o

def cyl(loc, r, d, m, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def sph(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=10)
    o = bpy.context.object; o.scale = scale; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def cone(loc, r, d, m):
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=d, location=loc, vertices=10)
    o = bpy.context.object; o.data.materials.append(m); return o

def group(objs, loc=(0, 0, 0), rotz=0):
    e = bpy.data.objects.new('g', None); sc.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, rotz); return e

NOCHE = ARGS.get('hora') == 'noche'
LLUVIA = ARGS.get('lluvia', False)

def prisma(loc, lb, wb, lt, wt, h, m, off=0.0, bevel=0.06):
    import bmesh
    me = bpy.data.meshes.new('p'); bm = bmesh.new()
    v = [bm.verts.new(c) for c in [(-lb/2,-wb/2,0),(lb/2,-wb/2,0),(lb/2,wb/2,0),(-lb/2,wb/2,0),
         (-lt/2+off,-wt/2,h),(lt/2+off,-wt/2,h),(lt/2+off,wt/2,h),(-lt/2+off,wt/2,h)]]
    for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([v[i] for i in f])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); o.location = loc
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    for pl in o.data.polygons: pl.use_smooth = True
    return o

def carro(col, tipo='sedan'):
    body = mat('car' + str(col), col, 0.25, 0.3)
    glass = mat('glass', (0.05, 0.08, 0.12), 0.05, 0.6)
    tire = mat('tire', (0.03, 0.03, 0.03), 0.8)
    rim = mat('rim', (0.7, 0.7, 0.75), 0.3, 0.9)
    head = mat('head', (1, 0.95, 0.8), emit=6 if NOCHE else 1.5)
    tail = mat('tail', (1, 0.05, 0.03), emit=4)
    plate = mat('plate', (0.95, 0.8, 0.1), 0.6)
    L, Wd = (4.3, 1.8) if tipo == 'sedan' else (4.6, 1.95)
    hb = 0.55 if tipo == 'sedan' else 0.75
    o = []
    o.append(box((0, 0, 0.35 + hb / 2), (L, Wd, hb), body, 0.15))
    cab_h = 0.6 if tipo == 'sedan' else 0.8
    cab_l = L * (0.55 if tipo == 'sedan' else 0.7)
    cx = -0.2 if tipo == 'sedan' else -0.35
    o.append(prisma((cx, 0, 0.35 + hb - 0.02), cab_l, Wd * 0.92, cab_l * (0.55 if tipo == 'sedan' else 0.8), Wd * 0.78, cab_h, glass, -0.1))
    o.append(prisma((cx, 0, 0.35 + hb + cab_h - 0.05), cab_l * (0.55 if tipo == 'sedan' else 0.8), Wd * 0.8, cab_l * (0.52 if tipo == 'sedan' else 0.78), Wd * 0.76, 0.07, body, -0.1, 0.02))
    neg = mat('defensa', (0.04, 0.04, 0.05), 0.6)
    o.append(box((L / 2 + 0.02, 0, 0.42), (0.16, Wd * 0.95, 0.22), neg, 0.05))
    o.append(box((-L / 2 - 0.02, 0, 0.42), (0.16, Wd * 0.95, 0.22), neg, 0.05))
    for x in (L * 0.32, -L * 0.32):
        for y in (Wd / 2 - 0.05, -Wd / 2 + 0.05):
            o.append(cyl((x, y, 0.36), 0.36, 0.28, tire, rot=(math.pi / 2, 0, 0)))
            o.append(cyl((x, y * 1.08, 0.36), 0.2, 0.05, rim, rot=(math.pi / 2, 0, 0), verts=12))
    for y in (Wd / 2 - 0.3, -Wd / 2 + 0.3):
        o.append(box((L / 2 + 0.01, y, 0.35 + hb * 0.65), (0.08, 0.38, 0.14), head, 0.03))
        o.append(box((-L / 2 - 0.01, y, 0.35 + hb * 0.65), (0.08, 0.38, 0.12), tail, 0.03))
    o.append(box((-L / 2 - 0.03, 0, 0.35 + hb * 0.35), (0.04, 0.5, 0.16), plate))
    return o

def camion():
    c = mat('cam', PAL['blanco'], 0.4); cab = mat('camcab', PAL['rojo'], 0.3, 0.2)
    tire = mat('tire', (0.03, 0.03, 0.03), 0.8); glass = mat('glass', (0.05, 0.08, 0.12), 0.05, 0.6)
    o = [box((-1.5, 0, 2.0), (8, 2.5, 2.9), c, 0.05), box((3.3, 0, 1.5), (1.9, 2.4, 2.2), cab, 0.12),
         box((4.1, 0, 2.0), (0.4, 2.1, 0.8), glass, 0.05)]
    for x in (3.4, -0.5, -4.2, -5.0):
        for y in (1.1, -1.1):
            o.append(cyl((x, y, 0.5), 0.5, 0.35, tire, rot=(math.pi / 2, 0, 0)))
    return o

def arbol(x, y, s=1):
    t = mat('tronco', (0.3, 0.18, 0.1), 0.8); h = mat('hoja', (0.12, 0.42, 0.15), 0.7)
    return group([cyl((0, 0, 1.0 * s), 0.15 * s, 2 * s, t), sph((0, 0, 2.6 * s), 1.1 * s, h, (1, 1, 1.15)),
                  sph((0.5 * s, 0.3 * s, 2.2 * s), 0.8 * s, h)], (x, y, 0))

def poste(x, y):
    p = mat('poste', (0.25, 0.27, 0.3), 0.4, 0.6); l = mat('lamp', (1, 0.85, 0.6), emit=25 if NOCHE else 0.5)
    o = [cyl((0, 0, 3), 0.08, 6, p), box((0.6, 0, 6), (1.3, 0.15, 0.12), p), box((1.2, 0, 5.9), (0.5, 0.3, 0.12), l)]
    g = group(o, (x, y, 0))
    if NOCHE:
        bpy.ops.object.light_add(type='POINT', location=(x + 1.2 * math.cos(g.rotation_euler.z), y, 5.6))
        bpy.context.object.data.energy = 900; bpy.context.object.data.color = (1, 0.8, 0.55)
    return g

def edificio(x, y, w, d, h, col):
    m = mat('ed' + str(col), col, 0.8)
    win = mat('ventana', (1, 0.8, 0.45) if NOCHE else (0.4, 0.55, 0.7), 0.2, emit=3 if NOCHE else 0)
    o = [box((0, 0, h / 2), (w, d, h), m)]
    nf = int(h // 2.2); nc = max(1, int(w // 1.6))
    for f in range(nf):
        for c in range(nc):
            if random.random() < (0.55 if NOCHE else 0.9):
                o.append(box((-w / 2 + 0.8 + c * (w - 1.6) / max(1, nc - 1) if nc > 1 else 0, -d / 2 - 0.02, 1.4 + f * 2.2), (0.7, 0.05, 1.0), win))
    return group(o, (x, y, 0))

def semaforo(x, y):
    p = mat('poste', (0.25, 0.27, 0.3), 0.4, 0.6); n = mat('semn', (0.05, 0.05, 0.05), 0.5)
    r = mat('semr', (1, 0.05, 0.02), emit=15)
    return group([cyl((0, 0, 2), 0.08, 4, p), box((0, 0, 4.4), (0.45, 0.45, 1.3), n), sph((0, -0.24, 4.8), 0.15, r)], (x, y, 0))

def conos(x, y):
    c = mat('cono', PAL['naranja'], 0.5)
    return [cone((x + i * 0.9, y, 0.35), 0.22, 0.7, c) for i in range(3)]

def lluvia():
    m = mat('gota', (0.75, 0.8, 0.95), 0.1, emit=0.25)
    for _ in range(700):
        x, y, z = random.uniform(-4, 25), random.uniform(-6, 14), random.uniform(0.3, 10)
        cyl((x, y, z), 0.008, random.uniform(0.35, 0.6), m, verts=4)

def humo(x, y, z):
    m = mat('humo', (0.85, 0.85, 0.85), 1.0)
    for i in range(6):
        sph((x + random.uniform(-0.4, 0.4), y + random.uniform(-0.4, 0.4), z + i * 0.5), 0.35 + i * 0.12, m)

def cielo():
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    hora = ARGS.get('hora', 'dia')
    col = {'dia': (0.45, 0.62, 0.95), 'tarde': (0.95, 0.55, 0.35), 'noche': (0.02, 0.025, 0.07)}[hora]
    if LLUVIA and hora != 'noche': col = (0.45, 0.5, 0.58)
    bg.inputs['Color'].default_value = (*col, 1)
    bg.inputs['Strength'].default_value = 0.6 if hora == 'noche' else 1.2
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(35)))
    s = bpy.context.object.data
    s.energy = 0.12 if hora == 'noche' else (2.0 if LLUVIA else 4.0)
    s.color = (0.6, 0.7, 1) if hora == 'noche' else ((1, 0.75, 0.55) if hora == 'tarde' else (1, 0.97, 0.9))
    s.angle = math.radians(8)

def camara(loc, target, lens=32):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object; sc.camera = cam; cam.data.lens = lens
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def piso_calle(mojado=False):
    asf = mat('asfalto', (0.08, 0.085, 0.1), 0.12 if mojado else 0.75, 0.0)
    acera = mat('acera', (0.55, 0.55, 0.58), 0.8)
    linea = mat('linea', (0.95, 0.95, 0.95), 0.6)
    amar = mat('lineaam', (0.95, 0.75, 0.1), 0.6)
    box((0, 0, -0.05), (80, 9, 0.1), asf)
    box((0, 6.5, 0.05), (80, 4, 0.3), acera); box((0, -6.5, 0.05), (80, 4, 0.3), acera)
    pasto = mat('pasto', (0.15, 0.4, 0.15), 0.9)
    box((0, 25, -0.1), (80, 30, 0.1), pasto); box((0, -25, -0.1), (80, 30, 0.1), pasto)
    for i in range(-20, 20):
        box((i * 3.5, 0, 0.005), (1.8, 0.15, 0.02), amar if ARGS.get('preset') == 'carretera' else linea)

cielo()
P = ARGS.get('preset', 'calle')
cols = [PAL.get(c, PAL['azul']) for c in ARGS.get('colores', ['azul'])]
extra = ARGS.get('extra', [])

if P in ('calle', 'carretera'):
    piso_calle(LLUVIA)
    g = group(carro(cols[0], ARGS.get('tipo', 'sedan')), (0, -2, 0), 0)
    if len(cols) > 1:
        group(carro(cols[1]), (-8, 2.2, 0), math.pi)
    if 'camion' in extra:
        group(camion(), (13, -2, 0), 0)
    if P == 'calle':
        for i, x in enumerate(range(-10, 34, 8)):
            edificio(x, 15, 7, 5, random.choice([8, 11, 14, 17]), random.choice([(0.75, 0.6, 0.45), (0.5, 0.55, 0.65), (0.8, 0.75, 0.6), (0.6, 0.45, 0.4)]))
        for x in range(-4, 30, 7): arbol(x, 7.5, 0.9)
    else:
        for x in range(-6, 40, 6): arbol(x + random.uniform(-1, 1), random.choice([10, 13, -11]), random.uniform(0.9, 1.4))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=25, location=(30, 45, -12)); o = bpy.context.object
        o.data.materials.append(mat('cerro', (0.2, 0.42, 0.2), 0.9))
    for x in range(-2, 34, 12): poste(x, 5.2)
    if 'semaforo' in extra: semaforo(-4.5, -5.2)
    if 'conos' in extra: conos(2.5, -4.6)
    if 'humo' in extra: humo(2.2, -2, 1.1)
    if 'agua' in extra:
        box((4, -2.2, 0.005), (5, 3, 0.012), mat('charco', (0.05, 0.07, 0.1), 0.02, 0.5))
    if LLUVIA: lluvia()
    camara(tuple(ARGS.get('cam', (7.5, -9.5, 5.0))), tuple(ARGS.get('mira', (-0.4, -1.7, -2.4))), ARGS.get('lens', 38))
elif P == 'estacionamiento':
    box((0, 0, -0.05), (60, 60, 0.1), mat('asfalto', (0.12, 0.13, 0.16), 0.7))
    lm = mat('linea', (0.95, 0.95, 0.95), 0.6)
    for i in range(-3, 4):
        box((i * 3, 2, 0.005), (0.12, 5.5, 0.02), lm)
    for i, c in enumerate(cols + [PAL['gris'], PAL['blanco']]):
        group(carro(c, 'suv' if i % 2 else 'sedan'), (-4.5 + i * 3, 2, 0), math.pi / 2)
    camara((-9, -10, 7), (0, 1, 0.5), 30)
elif P == 'elevador':
    metal = mat('acero', (0.45, 0.47, 0.5), 0.3, 1.0)
    piso = mat('pisoel', (0.15, 0.15, 0.17), 0.4)
    box((0, 0, 0), (3, 3, 0.1), piso)
    box((0, 1.5, 1.5), (3, 0.1, 3), metal); box((-1.5, 0, 1.5), (0.1, 3, 3), metal); box((1.5, 0, 1.5), (0.1, 3, 3), metal)
    box((0, 0, 3), (3, 3, 0.1), mat('techo', (0.85, 0.85, 0.85), 0.5))
    box((0, 0, 2.94), (1.5, 1.5, 0.04), mat('luzel', (1, 0.55, 0.4), emit=2.5))
    box((1.42, -0.8, 1.3), (0.05, 0.35, 0.6), mat('panel', (0.1, 0.1, 0.1), 0.3))
    for i in range(4):
        sph((1.38, -0.8, 1.1 + i * 0.13), 0.04, mat('boton', (1, 0.2, 0.1) if i == 0 else (1, 0.85, 0.4), emit=6))
    pers = mat('pers', (0.9, 0.7, 0.55), 0.6); ropa = mat('ropa', PAL['azul'], 0.6)
    group([cyl((0, 0, 0.45), 0.25, 0.9, ropa), cyl((0, 0, 1.25), 0.32, 0.8, ropa), sph((0, 0, 1.9), 0.25, pers)], (0, 0.5, 0))
    bpy.ops.object.light_add(type='POINT', location=(0, -0.3, 2.6)); bpy.context.object.data.energy = 60
    bpy.context.object.data.color = (1, 0.6, 0.45)
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.15
    camara((0.6, -4.0, 2.3), (0, 0.6, 0.3), 22)
elif P == 'cocina':
    piso = mat('pisoc', (0.7, 0.62, 0.5), 0.5); pared = mat('paredc', (0.85, 0.82, 0.75), 0.8)
    box((0, 0, 0), (8, 8, 0.1), piso); box((0, 3, 2), (8, 0.2, 4), pared); box((-3, 0, 2), (0.2, 8, 4), pared)
    mueble = mat('mueble', (0.25, 0.35, 0.45), 0.5)
    box((0, 2.4, 0.5), (5, 1.0, 1.0), mueble); box((0, 2.4, 1.02), (5.1, 1.1, 0.06), mat('cubierta', (0.9, 0.9, 0.9), 0.3))
    estufa = box((0.5, 2.3, 1.07), (1.2, 0.8, 0.05), mat('estufa', (0.1, 0.1, 0.1), 0.3))
    cyl((0.5, 2.3, 1.25), 0.3, 0.3, mat('olla', (0.6, 0.6, 0.62), 0.3, 0.9))
    if 'fuego' in extra:
        f = mat('fuego', (1, 0.4, 0.05), emit=30)
        for i in range(5): cone((0.5 + random.uniform(-0.2, 0.2), 2.3 + random.uniform(-0.15, 0.15), 1.6 + i * 0.12), 0.25 - i * 0.03, 0.7, f)
        bpy.ops.object.light_add(type='POINT', location=(0.5, 2, 2)); bpy.context.object.data.energy = 600
        bpy.context.object.data.color = (1, 0.5, 0.15)
        humo(0.5, 2.3, 2.4)
    camara((3.5, -4, 2.6), (0, 2, 1.2), 26)

sc.render.filepath = OUT
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
