"""Render genérico de semana_guiones.  python3 generico.py idx voz.wav salida.mp4 miniatura.jpg"""
import sys, os, json, math, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from caricatura import *
import render as R
spec = importlib.util.spec_from_file_location('sg', os.path.join(HERE, 'semana_guiones.py')); SG = importlib.util.module_from_spec(spec); spec.loader.exec_module(SG)
IDX, WAV, OUT, THUMB = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
VD = SG.V[IDX]
G = Guion(VD['texto'], WAV)
def T(w, k=1):
    try: return G.at(w, k)
    except KeyError: print('ANCLA FALTA', w); return 1e9
TOTAL = G.dur + G.delay + 1.0
qi = max(i for i, w in enumerate(G.words) if w.startswith('¿'))
TQ = G.times[qi][0]

# ---------- fondos ----------
def f_carretera(ctx, t, spd=1.0):
    sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=spd)
def f_carretera_vieja(ctx, t):
    sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342'); road(ctx, t, speed=0.8, col='#b08d57', lines=False)
def f_carretera_tope(ctx, t):
    f_carretera(ctx, t, 0.6)
    for k in range(2):
        y = 1350 + k * 280; w = 260 + 520 * (y - 900) / 1020
        rrect(ctx, 540 - w / 2, y, w, 40 + k * 15, 20); fill_stroke(ctx, rgb('#ffcc00'), 5)
def f_ciudad(ctx, t, old=False):
    sky(ctx); clouds(ctx, t, 3); ground(ctx, '#9e9e9e')
    pal = ['#8c4a3c', '#7a5c48', '#6d4c3d'] if old else ['#8c6a5a', '#6d7b8c', '#a08060']
    for i, x in enumerate(range(-40, W, 270)):
        building(ctx, x, 900, 250, 480 + (i * 131) % 300, pal[i % 3], roof='#4a3a3a' if old else None)
    ctx.rectangle(0, 1180, W, 400); ctx.set_source_rgb(*rgb('#5a5a60' if old else '#3d3d46')); ctx.fill()
def f_ciudad_vieja(ctx, t): f_ciudad(ctx, t, True)
def f_pista(ctx, t):
    sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342')
    ctx.rectangle(0, 1250, W, 420); ctx.set_source_rgb(*rgb('#4a4a52')); ctx.fill()
    for k in range(0, W, 60):
        ctx.rectangle(k, 1230, 30, 20); ctx.set_source_rgb(*(RED if (k // 60) % 2 else (1, 1, 1))); ctx.fill()
    for k in range(10):
        for j in range(2):
            ctx.rectangle(860 + k * 22, 1250 + j * 22 + (k % 2) * 0, 22, 22); ctx.set_source_rgb(*((0, 0, 0) if (k + j) % 2 else (1, 1, 1))); ctx.fill()
    ctx.rectangle(0, 700, W, 200); ctx.set_source_rgb(*rgb('#adb5bd')); ctx.fill()
    for k in range(40):
        ctx.arc(20 + k * 27, 760 + (k % 3) * 40, 14, 0, 2 * math.pi); ctx.set_source_rgb(*rgb(['#e63946', '#2a9d8f', '#f4a261', '#3d405b'][k % 4])); ctx.fill()
def f_interior(ctx, t, wall='#f1e3d3', floor='#c9a27e'):
    sky(ctx, wall, wall, 1300); ground(ctx, floor, 1300)
def f_casa(ctx, t):
    f_interior(ctx, t)
    rrect(ctx, 640, 380, 320, 300, 20); fill_stroke(ctx, rgb('#bde0fe'), 8)
    ctx.rectangle(120, 400, 220, 260); fill_stroke(ctx, rgb('#ffe5b4'), 6)
def f_oficina(ctx, t):
    f_interior(ctx, t, '#e9ecef', '#adb5bd')
    rrect(ctx, 160, 1250, 760, 120, 16); fill_stroke(ctx, rgb('#8d6e63'), 6)
    rrect(ctx, 680, 380, 300, 260, 16); fill_stroke(ctx, rgb('#bde0fe'), 8)
def f_taller(ctx, t):
    f_interior(ctx, t, '#adb5bd', '#6c757d')
    for k in range(5):
        ctx.rectangle(80 + k * 200, 420, 120, 18); ctx.set_source_rgb(*rgb('#495057')); ctx.fill()
    paint_img(ctx, emoji_surf('🔧', 90), 900, 600); paint_img(ctx, emoji_surf('⚙️', 90), 160, 620)
def f_fabrica(ctx, t):
    sky(ctx, '#b0b7c0', '#e3e6ea'); ground(ctx, '#7a7a7a')
    for i, x in enumerate((0, 380, 740)):
        building(ctx, x, 900, 340, 360, '#8d6e63', win='#ffe8a3', lit=True)
        ctx.rectangle(x + 240, 380, 50, 160); fill_stroke(ctx, rgb('#5c4033'), 5)
        q = (t * 0.4 + i * 0.3) % 1
        ctx.arc(x + 265 + q * 60, 360 - q * 160, 30 + 40 * q, 0, 2 * math.pi); ctx.set_source_rgba(0.6, 0.6, 0.6, 0.7 * (1 - q)); ctx.fill()
def f_linea(ctx, t):
    f_interior(ctx, t, '#ced4da', '#6c757d')
    ctx.rectangle(0, 1450, W, 60); ctx.set_source_rgb(*rgb('#343a40')); ctx.fill()
    for k in range(3):
        x = ((t * 120 + k * 420) % (W + 420)) - 300
        oldcar(ctx, x, 1450, 0.6, 0, col='#2b2d42')
    for k in range(4):
        person(ctx, 120 + k * 280, 1880, 0.7, '#1d3557', 'cap', 'normal', t=t, seed=40 + k, arm=(math.sin(t * 4 + k) + 1) / 2)
def f_salon(ctx, t):
    f_interior(ctx, t, '#2b2d42', '#3d405b')
    for k in range(6):
        g = cairo.RadialGradient(90 + k * 180, 300, 10, 90 + k * 180, 300, 260)
        g.add_color_stop_rgba(0, 1, 1, 0.8, 0.35); g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
        ctx.rectangle(0, 0, W, 1300); ctx.set_source(g); ctx.fill()
def f_noche(ctx, t):
    sky(ctx, '#0b1d3a', '#2b3a67'); ground(ctx, '#2d3142')
    for k in range(30):
        ctx.arc((k * 197) % W, (k * 89) % 800, 3, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
def f_noche_road(ctx, t):
    sky(ctx, '#0b1d3a', '#1d2b4a'); ground(ctx, '#1b2b1b'); road(ctx, t, speed=0.8, col='#2b2b30', lines=False)
    for k in range(8):
        z = ((k + t * 0.8) % 8) / 8; y = 900 + (H - 900) * z * z; ww = 6 + 30 * z
        ctx.arc(540, y, ww, 0, 2 * math.pi); ctx.set_source_rgb(1, 0.95, 0.6); ctx.fill()
def f_desierto(ctx, t, linea=False):
    sky(ctx, '#ffb86b', '#ffe8c2'); ground(ctx, '#e0b973')
    road(ctx, t, speed=0.6, col='#8d7b68', lines=linea)
    for x in (120, 960):
        ctx.rectangle(x - 15, 760, 30, 150); ctx.set_source_rgb(*rgb('#2d6a4f')); ctx.fill()
        ctx.rectangle(x - 55, 800, 40, 18); ctx.fill(); ctx.rectangle(x + 15, 780, 40, 18); ctx.fill()
def f_desierto_linea(ctx, t): f_desierto(ctx, t, True)
def f_cielo(ctx, t):
    sky(ctx, '#4ea8de', '#cde7ff', 1920); clouds(ctx, t * 3, 6, 300)
def f_campo(ctx, t):
    sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342')
    for k in range(6):
        ctx.rectangle(0, 950 + k * 160, W, 50); ctx.set_source_rgb(*rgb('#689f38')); ctx.fill()
def f_universidad(ctx, t):
    sky(ctx); clouds(ctx, t, 3); ground(ctx, '#7cb342')
    building(ctx, 120, 950, 840, 520, '#c9ada7', win='#ffe8a3', lit=True)
    ctx.move_to(100, 430); ctx.line_to(540, 250); ctx.line_to(980, 430); ctx.close_path(); fill_stroke(ctx, rgb('#9a8c98'), 6)
    ctx.rectangle(0, 1250, W, 300); ctx.set_source_rgb(*rgb('#3d3d46')); ctx.fill()
def f_lab(ctx, t):
    f_interior(ctx, t, '#e0fbfc', '#98c1d9')
    rrect(ctx, 120, 1220, 840, 100, 14); fill_stroke(ctx, rgb('#ffffff'), 6)
    for k, e in enumerate(('🧪', '⚗️', '🧫')): paint_img(ctx, emoji_surf(e, 100), 300 + k * 240, 1150)
def f_espacio(ctx, t):
    sky(ctx, '#03071e', '#0b1d3a', 1920)
    for k in range(60):
        ctx.arc((k * 197) % W, (k * 89) % H, 2 + k % 3, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    ctx.arc(540, 1500, 380, 0, 2 * math.pi); fill_stroke(ctx, rgb('#3a86ff'), 6)
    ctx.arc(480, 1420, 120, 0, 2 * math.pi); ctx.set_source_rgb(*rgb('#2a9d4b')); ctx.fill()
    a = t * 0.6; paint_img(ctx, emoji_surf('🛰️', 110), 540 + 470 * math.cos(a), 1500 + 200 * math.sin(a))
def f_juzgado(ctx, t):
    sky(ctx, '#e8e2d0', '#f6f1e3', 1300); ground(ctx, '#8d6e63', 1300)
    rrect(ctx, 600, 1100, 400, 260, 20); fill_stroke(ctx, rgb('#6b4226'), 7)
    person(ctx, 800, 1130, 0.9, '#2b2d42', 'glasses', 'normal', t=t, seed=77, face_dir=-1)
FONDOS = {k[2:]: v for k, v in globals().items() if k.startswith('f_')}

VEH = {'modcar': lambda c, x, y, s, t, col: modcar(c, x, y, s, t, col), 'oldcar': lambda c, x, y, s, t, col: oldcar(c, x, y, s, t, col=col),
       'benz': lambda c, x, y, s, t, col: benz(c, x, y, s, t, col=col), 'carriage': lambda c, x, y, s, t, col: carriage(c, x, y, s, t, col),
       'race': lambda c, x, y, s, t, col: racecar(c, x, y, s, t, col), 'tractor': lambda c, x, y, s, t, col: tractor(c, x, y, s, t, col),
       'moto': lambda c, x, y, s, t, col: moto(c, x, y, s, t, col), 'avion': lambda c, x, y, s, t, col: avion(c, x, y, s, t, col),
       'truck': lambda c, x, y, s, t, col: truck(c, x, y, s, t, col), 'taxi': lambda c, x, y, s, t, col: taxi(c, x, y, s, t, col)}

def titulo(ctx, lt, l1, l2, y=290):
    a = text_surf(l1, 76, maxw=1040); b = text_surf(l2, 104, fill=(255, 204, 0), stroke=12, maxw=1040)
    paint_img(ctx, a, W / 2, y, pop(lt / 0.35))
    paint_img(ctx, b, W / 2, y + a.get_height() / 2 + b.get_height() / 2 - 6, pop((lt - 0.3) / 0.35))

def anc(a):
    return T(a[0], a[1]) if isinstance(a, tuple) else T(a)

def make_scene(e, first=False):
    fondo = FONDOS.get(e.get('fondo', 'ciudad'), f_ciudad)
    def sc(ctx, t, lt):
        fondo(ctx, t)
        if e.get('speed'): speed_lines(ctx, t, 10, 0.5)
        for (tipo, x, y, s, col) in e.get('veh', []):
            VEH[tipo](ctx, x, y + (math.sin(t * 7 + x) * 4 if tipo not in ('avion',) else 0), s, t, col)
            if e.get('smoke'):
                for k in range(3):
                    q = (t * 0.8 + k / 3) % 1
                    ctx.arc(x - 260 * s - q * 120, y - 120 * s - q * 160, 30 + 60 * q, 0, 2 * math.pi); ctx.set_source_rgba(0.45, 0.45, 0.48, 0.6 * (1 - q)); ctx.fill()
        for p in e.get('per', []):
            x, hat, col, mood, talk = p[:5]; s = p[5] if len(p) > 5 else 1.05
            person(ctx, x, 1850 if s >= 0.9 else 1870, s, col, hat, mood, talk=talk, t=t, seed=int(x) % 17, face_dir=1 if x < 540 else -1, arm=0.6 if talk else 0)
        if 'boom' in e:
            tb = T(e['boom']); explosion(ctx, 540, 1250, (t - tb) / 1.0, 1.1)
        if first:
            titulo(ctx, lt, *VD['hook'])
        if 'badge' in e:
            big, small, a = e['badge']
            badge(ctx, 330 if not first else 300, 330 if not first else 640, big, small, (t - T(a)) / 0.3, ['#e63946', '#1d3557', '#2a9d4b', '#6a4c93'][len(big) % 4])
        pos = [(810, 580), (810, 1000)] if not first else [(860, 780), (860, 1080)]
        for k, c in enumerate(e.get('cards', [])):
            em, lab, a = c[:3]; kk = c[3] if len(c) > 3 else 1
            card(ctx, pos[k % 2][0], pos[k % 2][1], em, lab, (t - T(a, kk)) / 0.3, 115)
        if 'bubble' in e:
            tx, em, a = e['bubble']
            bubble(ctx, 540, 700, tx, (t - T(a) + 1.2) / 0.3, -1, 54, em)
    return sc

esc = VD['escenas']
S = [0.0] + [T(e['en']) for e in esc[1:]] + [TQ, TOTAL + 1]
SC = [make_scene(e, i == 0) for i, e in enumerate(esc)]
l1, l2, em = VD['final']
def fin(ctx, t, lt):
    sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e')
    titulo(ctx, lt, l1, l2, 330)
    card(ctx, 540, 1020 - 30 * abs(math.sin(t * 4)), em, 'SÍGUEME', (lt - 0.5) / 0.3, 160)
SC.append(fin)
booms = [T(e['boom']) for e in esc if 'boom' in e]
pops = sorted(set([T(e['badge'][2]) for e in esc if 'badge' in e] + [T(c[2], c[3] if len(c) > 3 else 1) for e in esc for c in e.get('cards', [])]))
pops = [p for p in pops if p < 1e8 and all(abs(p - b) > 0.3 for b in booms)]
render_video(G, S, SC, OUT, THUMB, booms=[b for b in booms if b < 1e8], pops=pops)
