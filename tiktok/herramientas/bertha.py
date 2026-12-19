"""python3 bertha.py guiones.json 0 voz.wav salida.mp4 miniatura.jpg"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from caricatura import *
GJ, IDX, WAV, OUT, THUMB = sys.argv[1:6]
G = Guion(json.load(open(GJ, encoding='utf-8'))[int(IDX)], WAV)
T = lambda w, k=1, a=0: G.at(w, k, a)
TOTAL = G.dur + G.delay + 1.0
S = [0.0, T('Alemania,'), T('Así que su'), T('Una madrugada,'), T('A medio camino'), T('Así que entró'), T('Luego se tapó'),
     T('En las subidas,'), T('Llegó de noche,'), T('El viaje salió'), T('¿Tú te hubieras'), TOTAL + 1]

def titulo(ctx, lt, l1, l2, y=300):
    a = text_surf(l1, 76, maxw=1040); b = text_surf(l2, 108, fill=(255, 204, 0), stroke=12, maxw=1040)
    paint_img(ctx, a, W / 2, y, pop(lt / 0.35))
    paint_img(ctx, b, W / 2, y + a.get_height() / 2 + b.get_height() / 2 - 6, pop((lt - 0.3) / 0.35))

def campo(ctx, t, spd=1.0, night=False):
    if night: sky(ctx, '#0b1d3a', '#3a4a7a')
    else: sky(ctx); clouds(ctx, t)
    ground(ctx, '#7cb342' if not night else '#2d4a2d'); road(ctx, t, speed=spd, col='#b08d57', lines=False)

def bertha(ctx, x, y, s, t, mood='happy', talk=False, arm=0.0, fd=1):
    person(ctx, x, y, s, '#8e44ad', 'lady', mood, talk=talk, t=t, arm=arm, face_dir=fd, seed=61)

def hijos(ctx, x, y, s, t, mood='happy'):
    person(ctx, x, y, s * 0.78, '#2a9d8f', None, mood, t=t, seed=62)
    person(ctx, x + 150 * s, y, s * 0.72, '#e76f51', None, mood, t=t, seed=63)

def s0(ctx, t, lt):
    campo(ctx, t, 1.0)
    benz(ctx, 540, 1700, 1.45, t, hat='lady', body='#8e44ad')
    titulo(ctx, lt, 'SE ROBÓ EL PRIMER CARRO', 'DE LA HISTORIA')
    card(ctx, 860, 900, '🤫', None, (lt - 0.8) / 0.3, 110)

def s1(ctx, t, lt):
    sky(ctx, '#c9b79c', '#efe6d8'); ground(ctx, '#8d6e63')
    building(ctx, -20, 900, 520, 380, '#8c4a3c', roof='#4a3a3a')
    benz(ctx, 360, 1560, 0.9, t * 0.2, driver=False)
    person(ctx, 160, 1800, 1.0, '#2b2d42', 'top', 'sad', t=t, seed=64)
    for i, x in enumerate((700, 900)):
        person(ctx, x, 1800, 0.9, ['#6a4c93', '#4a6b3a'][i], 'top', 'shock', talk=True, t=t, face_dir=-1, seed=65 + i)
    badge(ctx, 320, 330, '1888', 'ALEMANIA', lt / 0.3)
    bubble(ctx, 680, 620, '¡Es una máquina del diablo!', (t - T('diablo.')) / 0.3, 1, 54, '😈')
    card(ctx, 820, 1050, '💸', 'NADIE LO COMPRA', (t - T('comprar:')) / 0.3, 100)

def s2(ctx, t, lt):
    sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#e0c9a6')
    bertha(ctx, 540, 1800, 1.5, t, 'happy', talk=True, arm=0.8)
    card(ctx, 830, 600, '💪', 'NADIE SE ATREVÍA', (t - T('atrevía.')) / 0.3, 120)
    badge(ctx, 300, 360, 'BERTHA', 'BENZ', lt / 0.3, '#8e44ad')

def s3(ctx, t, lt):
    campo(ctx, t, 0.4, night=True)
    for k in range(25):
        ctx.arc((k * 197) % W, (k * 89) % 700, 3, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    benz(ctx, 620, 1650, 1.15, t, hat='lady', body='#8e44ad')
    hijos(ctx, 150, 1820, 1.0, t)
    card(ctx, 800, 520, '🤫', 'A ESCONDIDAS', (t - T('escondidas')) / 0.3, 120)
    badge(ctx, 320, 380, '+100 KM', 'A CASA DE SU MAMÁ', (t - T('cien')) / 0.3)
    if t > T('jamás.'): badge(ctx, 540, 1050, '¡NADIE', 'HABÍA IDO TAN LEJOS!', (t - T('jamás.')) / 0.3, '#1d3557')

def s4(ctx, t, lt):
    campo(ctx, t, 0)
    benz(ctx, 540, 1650, 1.2, 0, hat='lady', body='#8e44ad')
    gauge(ctx, 540, 650, 220, 0, 10, 'gasolina', lt / 0.3)
    card(ctx, 820, 1050, '⛽', 'NO HABÍA GASOLINERAS', (t - T('existían')) / 0.3, 110)

def s5(ctx, t, lt):
    sky(ctx); clouds(ctx, t, 3); ground(ctx, '#bdbdbd')
    building(ctx, 140, 1000, 800, 520, '#f1faee', win='#a8dadc', lit=True)
    fs = text_surf('FARMACIA', 80, fill=(29, 53, 87), stroke=0); ctx.set_source_surface(fs, 540 - fs.get_width() / 2, 395); ctx.paint()
    bertha(ctx, 330, 1800, 1.1, t, 'happy', talk=True, arm=0.6)
    person(ctx, 760, 1800, 1.0, '#ffffff', 'glasses', 'shock', t=t, face_dir=-1, seed=67)
    card(ctx, 540, 1150, '🧴', 'LÍQUIDO LIMPIADOR', (t - T('limpiador')) / 0.3, 110)
    if t > T('gasolinera'): badge(ctx, 540, 300, '1ª GASOLINERA', 'DEL MUNDO', (t - T('gasolinera')) / 0.3, '#2a9d4b')

def s6(ctx, t, lt):
    sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#e0c9a6')
    benz(ctx, 600, 1700, 1.3, 0, driver=False)
    bertha(ctx, 180, 1820, 1.0, t, 'normal', arm=1)
    item_row(ctx, W / 2, 520, '📌', 'Manguera tapada → alfiler del sombrero', (t - T('alfiler')) / 0.3)
    item_row(ctx, W / 2, 700, '🎀', 'Cable pelado → lo forró con su liga', (t - T('liga.')) / 0.3)

def s7(ctx, t, lt):
    sky(ctx); clouds(ctx, t)
    ctx.move_to(0, 1500); ctx.line_to(W, 900); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.set_source_rgb(*rgb('#7cb342')); ctx.fill()
    ctx.save(); ctx.translate(560, 1260); ctx.rotate(-0.5); ctx.translate(-560, -1260)
    benz(ctx, 560, 1260, 1.0, t * 0.3, hat='lady', body='#8e44ad')
    person(ctx, 280, 1300, 0.75, '#2a9d8f', None, 'shock', t=t * 2, arm=1, seed=62)
    person(ctx, 170, 1300, 0.7, '#e76f51', None, 'shock', t=t * 2, arm=1, seed=63)
    ctx.restore()
    card(ctx, 300, 520, '😓', 'A EMPUJAR', (t - T('empujar.')) / 0.3, 120)

def s8(ctx, t, lt):
    sky(ctx, '#0b1d3a', '#2b3a67'); ground(ctx, '#2d4a2d')
    for i, x in enumerate((-20, 640)):
        building(ctx, x, 900, 400, 360, '#6d5a40', lit=True)
    bertha(ctx, 330, 1800, 1.1, t, 'happy', talk=True, arm=1)
    hijos(ctx, 560, 1820, 1.0, t)
    card(ctx, 800, 520, '📨', 'TELEGRAMA', (t - T('telegrama')) / 0.3, 120)
    bubble(ctx, 520, 1000, '¡Lo logramos!', (t - T('logramos.')) / 0.3, -1, 64, '🎉')

def s9(ctx, t, lt):
    sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.8, col='#b08d57', lines=False)
    benz(ctx, 540, 1500, 0.9, t, hat='lady', body='#8e44ad')
    for i, x in enumerate((120, 300, 780, 960)):
        person(ctx, x, 1850, 0.8, ['#e63946', '#2a9d8f', '#3d405b', '#f4a261'][i], 'top' if i % 2 else 'lady', 'happy', t=t, seed=70 + i, face_dir=1 if x < 540 else -1)
    card(ctx, 300, 500, '📰', 'EN TODOS LADOS', lt / 0.3, 120)
    if t > T('creyó'): badge(ctx, 760, 400, '¡TODOS', 'QUERÍAN UNO!', (t - T('creyó')) / 0.3, '#2a9d4b')

def s10(ctx, t, lt):
    sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e')
    titulo(ctx, lt, '¿TÚ TE HUBIERAS', 'ATREVIDO?', 320)
    card(ctx, 540, 1000 - 30 * abs(math.sin(t * 4)), '👉', 'SÍGUEME', (lt - 0.5) / 0.3, 160)

render_video(G, S, [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10], OUT, THUMB, booms=[],
             pops=[T(w) for w in ('Alemania,', 'diablo.', 'atrevía.', 'escondidas', 'cien', 'existían', 'limpiador', 'gasolinera', 'alfiler', 'liga.', 'empujar.', 'telegrama', 'creyó')])
