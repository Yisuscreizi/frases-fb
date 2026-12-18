"""python3 multa.py guiones.json idx voz.wav salida.mp4 miniatura.jpg"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from caricatura import *
GJ, IDX, WAV, OUT, THUMB = sys.argv[1:6]
G = Guion(json.load(open(GJ, encoding='utf-8'))[int(IDX)], WAV)
T = lambda w, k=1, a=0: G.at(w, k, a)
TOTAL = G.dur + G.delay + 1.0
S = [0.0, T('Inglaterra,'), T('En ese tiempo,'), T('Y Walter'), T('Un policía'), T('Pedaleó'), T('Y no le'), T('¿Te imaginas'), T('¿Cuál'), TOTAL + 1]

def campo(ctx, t, spd=1.0):
    sky(ctx); clouds(ctx, t); ground(ctx, '#8bc34a'); road(ctx, t, speed=spd, col='#b08d57', lines=False)
    for k in range(5):
        x = ((k * 260 - t * 120 * spd) % (W + 300)) - 150
        ctx.arc(x, 900, 70, math.pi, 2 * math.pi); ctx.set_source_rgb(*rgb('#558b2f')); ctx.fill()

def s0(ctx, t, lt):
    campo(ctx, t, 0.6)
    benz(ctx, 540, 1640, 1.6, t)
    paint_img(ctx, text_surf('LA PRIMERA MULTA', 92, maxw=1040), W / 2, 300, pop(lt / 0.35))
    paint_img(ctx, text_surf('FUE A 13 KM/H', 120, fill=(255, 204, 0), stroke=12), W / 2, 450, pop((lt - 0.3) / 0.35))
    card(ctx, 860, 700, '🧾', 'MULTA', (lt - 0.8) / 0.3, 110)

def s1(ctx, t, lt):
    campo(ctx, t, 1.0)
    for i, x in enumerate((-30, 830)):
        building(ctx, x, 900, 280, 300, ['#a0522d', '#8c6a5a'][i], roof='#5a3a2a')
    benz(ctx, 470, 1650, 1.45, t)
    badge(ctx, 300, 340, '1896', 'INGLATERRA', (lt - 0.1) / 0.35)
    bubble(ctx, 760, 620, '¡PRRR PRRR!', (t - T('ruidazo.')) / 0.3, -1, 58, '💨')
    card(ctx, 820, 340, '🚗', 'DE LOS PRIMEROS', (t - T('primeros')) / 0.3, 100)

def s2(ctx, t, lt):
    campo(ctx, t, 0.15)
    speed_sign(ctx, 780, 640, 1.2, 3, lt / 0.3)
    wx = 150 + lt * 90
    person(ctx, wx, 1720, 1.0, '#6a4c93', 'top', 'happy', t=t * 2, seed=13)
    benz(ctx, 260 + lt * 40, 1820, 0.9, t * 0.3, driver=True) if False else None
    card(ctx, 300, 560, '🚶', 'MÁS RÁPIDO A PIE', (t - T('caminando.')) / 0.3, 110)
    card(ctx, 300, 900, '🐌', None, (t - T('lento')) / 0.3, 100)

def s3(ctx, t, lt):
    sky(ctx, '#ff9f68', '#ffe0c2'); ground(ctx, '#8bc34a'); road(ctx, t, speed=2.5, col='#b08d57', lines=False)
    speed_lines(ctx, t, 12, 0.6)
    v = min(13, 3 + lt * 12)
    gauge(ctx, 540, 640, 260, v, 20, 'km/h', lt / 0.3)
    benz(ctx, 540 + math.sin(t * 30) * 8, 1700, 1.3, t * 2)
    badge(ctx, 540, 1100, '¡4 VECES', 'MÁS DEL LÍMITE!', (lt - 0.5) / 0.3)

def s4(ctx, t, lt):
    campo(ctx, t, 1.6); speed_lines(ctx, t, 8, 0.5)
    benz(ctx, 760, 1500, 1.0, t * 2)
    bike_cop(ctx, 300 + math.sin(t * 3) * 20, 1820, 1.05, t, sweat=False)
    bubble(ctx, 420, 620, '¡Alto ahí!', (t - T('bicicleta,')) / 0.3, -1, 62, '👮')
    badge(ctx, 780, 330, 'PERSECUCIÓN', None, (t - T('persecución.')) / 0.3)

def s5(ctx, t, lt):
    campo(ctx, t, 1.2)
    bike_cop(ctx, 440, 1820, 1.1, t, sweat=True)
    benz(ctx, 820, 1520, 0.8, t)
    km = min(8, lt * 4)
    badge(ctx, 540, 360, f'{km:.0f} KM', 'PEDALEANDO', lt / 0.3, '#1d3557')
    card(ctx, 820, 700, '😮‍💨' if False else '🥵', None, (lt - 0.6) / 0.3, 110)

def s6(ctx, t, lt):
    sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#d9cfb8')
    paint_img(ctx, text_surf('4 MULTAS', 140, fill=(230, 57, 70), stroke=12), W / 2, 300, pop(lt / 0.3))
    items = [('💨', 'Por ir rápido', 'rápido,'), ('🐴', 'Por usar un carro sin caballo', 'caballo,'),
             ('🪪', 'Por no traer su nombre', 'nombre'), ('👥', 'Por no llevar a 3 personas a cargo', ('tres', 2))]
    for k, (e, tx, w) in enumerate(items):
        item_row(ctx, W / 2, 560 + k * 170, e, tx, (t - (T(*w) if isinstance(w, tuple) else T(w))) / 0.3)
    person(ctx, 870, 1860, 0.75, '#4a4e69', 'top', 'sad', t=t, seed=14, face_dir=-1)

def s7(ctx, t, lt):
    sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.1)
    gauge(ctx, 540, 600, 220, 13, 200, 'km/h', lt / 0.3)
    modcar(ctx, 470, 1700, 1.4, t * 0.2, '#2a9d8f')
    card(ctx, 860, 1100, '🤣', None, (lt - 0.8) / 0.3, 110)

def s8(ctx, t, lt):
    sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e')
    paint_img(ctx, text_surf('¿CUÁL ES LA MULTA', 80, maxw=1050), W / 2, 300, pop(lt / 0.3))
    paint_img(ctx, text_surf('MÁS ABSURDA?', 110, fill=(255, 204, 0), stroke=12, maxw=1050), W / 2, 440, pop((lt - 0.2) / 0.3))
    card(ctx, 540, 1000 - 30 * abs(math.sin(t * 4)), '🧾', 'COMENTA 👇' if False else 'COMENTA', (lt - 0.5) / 0.3, 160)

render_video(G, S, [s0, s1, s2, s3, s4, s5, s6, s7, s8], OUT, THUMB, booms=(),
             pops=[T(w) for w in ('Inglaterra,', 'ruidazo.', 'tres', 'trece.', 'bicicleta,', 'Pedaleó', 'rápido,', 'caballo,', 'nombre', '¿Cuál')] + [T('tres', 2)])
