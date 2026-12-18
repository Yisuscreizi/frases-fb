"""3 videos del 18-dic.  python3 hoy3.py guiones.json idx voz.wav salida.mp4 miniatura.jpg"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from caricatura import *
GJ, IDX, WAV, OUT, THUMB = sys.argv[1:6]; IDX = int(IDX)
G = Guion(json.load(open(GJ, encoding='utf-8'))[IDX], WAV)
T = lambda w, k=1, a=0: G.at(w, k, a)
TOTAL = G.dur + G.delay + 1.0

def titulo(ctx, lt, l1, l2, y=300):
    a = text_surf(l1, 76, maxw=1040); b = text_surf(l2, 108, fill=(255, 204, 0), stroke=12, maxw=1040)
    paint_img(ctx, a, W / 2, y, pop(lt / 0.35))
    paint_img(ctx, b, W / 2, y + a.get_height() / 2 + b.get_height() / 2 - 6, pop((lt - 0.3) / 0.35))

def final(ctx, t, lt, l1, l2, emoji):
    sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e')
    titulo(ctx, lt, l1, l2, 320)
    card(ctx, 540, 1000 - 30 * abs(math.sin(t * 4)), emoji, 'COMENTA', (lt - 0.5) / 0.3, 160)

def ciudad_nieve(ctx, t):
    sky(ctx, '#8d99ae', '#d9e2ec'); ground(ctx, '#f1f5f9')
    for i, x in enumerate(range(-40, W, 260)):
        building(ctx, x, 900, 240, 460 + (i * 97) % 260, ['#8c4a3c', '#6d7b8c', '#7a5c48'][i % 3], roof='#4a3a3a')

if IDX == 0:  # limpiaparabrisas
    S = [0.0, T('Nueva York,'), T('Así que se'), T('En 1903'), T('Su patente'), T('¿Tú sabías'), TOTAL + 1]
    def s0(ctx, t, lt):
        sky(ctx, '#2b2d42', '#4a4e69', 1920)
        windshield(ctx, 540, 1150, 960, 640, 1.0, math.sin(t * 3))
        snow(ctx, t)
        titulo(ctx, lt, 'LO INVENTÓ UNA MUJER', '¡Y NO LE CREYERON!')
    def s1(ctx, t, lt):
        ciudad_nieve(ctx, t)
        tram(ctx, 540, 1350, 1.2, t, snowy=min(1, max(0, (t - T('nieve,')) / 1.5)))
        person(ctx, 820, 1840, 0.95, '#ff8fab', 'lady', 'normal', t=t, face_dir=-1, seed=31)
        snow(ctx, t)
        badge(ctx, 320, 330, '1902', 'NUEVA YORK', lt / 0.3)
        card(ctx, 800, 360, '🥶', 'NO SE VEÍA', (t - T('veía')) / 0.3, 110)
    def s2(ctx, t, lt):
        sky(ctx, '#2b2d42', '#4a4e69', 1920)
        windshield(ctx, 540, 900, 960, 640, 1.0, math.sin(t * 3) if t > T('palanca') else -1)
        snow(ctx, t, 40)
        person(ctx, 300, 1840, 1.1, '#ff8fab', 'lady', 'happy', talk=True, t=t, arm=(math.sin(t * 3) + 1) / 2, seed=32)
        card(ctx, 760, 1350, '💡', 'PALANCA ADENTRO', (t - T('palanca')) / 0.3, 120)
        card(ctx, 760, 1700, '🧽', 'PLUMA DE HULE', (t - T('hule')) / 0.3, 100)
    def s3(ctx, t, lt):
        sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#d9cfb8')
        no = t > T('empresa…')
        if not no:
            card(ctx, 540, 700, '📜', 'PATENTE 1903 ✅' if False else 'PATENTE 1903', lt / 0.3, 220)
            person(ctx, 540, 1800, 1.1, '#ff8fab', 'lady', 'happy', t=t, seed=33)
        else:
            building(ctx, 560, 1000, 460, 520, '#6d7b8c', win='#ffe8a3', lit=True)
            person(ctx, 300, 1800, 1.05, '#ff8fab', 'lady', 'sad', t=t, seed=33)
            person(ctx, 780, 1800, 1.05, '#2b2d42', 'top', 'normal', talk=True, t=t, face_dir=-1, seed=34)
            bubble(ctx, 600, 560, 'No tiene ningún valor', (t - T('valor,')) / 0.3, 1, 56, '❌')
            card(ctx, 540, 1080, '😵', 'DISTRAE', (t - T('distraer')) / 0.3, 110)
    def s4(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.6)
        late = t > T('años')
        if not late:
            card(ctx, 330, 520, '📜', 'VENCIDA', lt / 0.3, 130)
            card(ctx, 750, 520, '💸', '$0 PARA ELLA', (t - T('dinero')) / 0.3, 130)
        else:
            for k, (x, y, c) in enumerate(((300, 1350, '#e63946'), (760, 1450, '#2a9d8f'), (480, 1750, '#3d405b'))):
                modcar(ctx, x, y, 0.75, t, c)
            badge(ctx, 540, 400, 'TODOS', 'LOS CARROS DEL MUNDO', (t - T('años')) / 0.3, '#2a9d4b')
    SC = [s0, s1, s2, s3, s4, lambda c, t, lt: final(c, t, lt, '¿SABÍAS QUE LO INVENTÓ', 'UNA MUJER?', '👩')]
    booms = []; pops = [T(w) for w in ('Nueva York,', 'veía', 'palanca', 'hule', 'patentó.', 'valor,', 'distraer', 'dinero', 'traían.')]
elif IDX == 1:  # bolsa de aire
    S = [0.0, T('Estados Unidos,'), T('Mientras frenaba,'), T('Nadie salió'), T('Él había'), T('Así nació'), T('Hoy la traen'), T('¿A ti'), TOTAL + 1]
    ZANJA = T('zanja.')
    def s0(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0', 1500); ground(ctx, '#e0e0e0', 1500)
        seat_person(ctx, 420, 1640, 1.0, t, belt=1)
        airbag(ctx, 690, 1200, ((lt % 2.2) - 0.6) / 0.4 if (lt % 2.2) > 0.6 else 0, 1.1)
        titulo(ctx, lt, 'SE LE OCURRIÓ A UN PAPÁ', 'DESPUÉS DE CASI CHOCAR', 260)
    def s1(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#8bc34a'); road(ctx, t, speed=1.0 if t < ZANJA else 0, col='#6b6b72')
        rk = t > T('piedra') - 0.2
        if rk: rock(ctx, 540, 1250 + min(1, (t - T('piedra')) / 1.2) * 250, 0.6 + min(1, (t - T('piedra')) / 1.2) * 0.6)
        d = min(1, max(0, (t - (ZANJA - 0.8)) / 0.8))
        ctx.save(); ctx.translate(540 + 380 * ease(d), 1780 + 60 * ease(d)); ctx.rotate(0.25 * ease(d)); ctx.translate(-540, -1780)
        oldcar(ctx, 540, 1780, 1.0, t, col='#1d3557'); ctx.restore()
        badge(ctx, 320, 330, '1952', 'ESTADOS UNIDOS', lt / 0.3)
        if rk: card(ctx, 800, 560, '😱', '¡UNA PIEDRA!', (t - T('piedra')) / 0.3, 110)
    def s2(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#c9ada7')
        rrect(ctx, -40, 1350, 1160, 200, 40); fill_stroke(ctx, rgb('#5c4033'), 7)  # tablero
        person(ctx, 250, 1900, 1.0, '#1d3557', None, 'shock', t=t, arm=1, seed=41)
        person(ctx, 820, 1900, 1.0, '#e76f51', 'lady', 'shock', t=t, arm=1, face_dir=-1, seed=42)
        person(ctx, 540, 1950, 0.65, '#ffb703', 'girl', 'shock', t=t, seed=43)
        ctx.set_source_rgb(*SKIN); ctx.set_line_width(26); ctx.move_to(330, 1580); ctx.line_to(520, 1640); ctx.move_to(740, 1580); ctx.line_to(560, 1640); ctx.stroke()
        card(ctx, 540, 560, '✋', 'PARA PROTEGER A SU HIJA', (t - T('brazos')) / 0.3, 130)
    def s3(ctx, t, lt):
        sky(ctx, '#0b1d3a', '#2b3a67'); ground(ctx, '#3d405b')
        person(ctx, 380, 1780, 1.2, '#1d3557', None, 'sad', t=t, seed=44)
        bubble(ctx, 640, 700, '¿Y si hubiera sido peor?', (t - T('pensar:')) / 0.3, -1, 56, '💭')
        card(ctx, 820, 1200, '😥', 'NO DORMÍA' if False else 'PREOCUPADO', (lt - 0.3) / 0.3, 110)
    def s4(ctx, t, lt):
        sky(ctx, '#adb5bd', '#dee2e6', 1920); ctx.rectangle(0, 1400, W, 520); ctx.set_source_rgb(*rgb('#6c757d')); ctx.fill()
        torpedo(ctx, 600, 1250, 1.1, (t - T('infló')) / 0.8 if t > T('infló') else 0)
        person(ctx, 200, 1800, 1.0, '#1d3557', 'cap', 'shock' if t > T('infló') else 'normal', t=t, seed=45)
        badge(ctx, 320, 330, 'MARINA', 'TORPEDOS', (t - T('torpedos')) / 0.3, '#1d3557')
        card(ctx, 820, 560, '💨', 'AIRE COMPRIMIDO', (t - T('comprimido')) / 0.3, 110)
    def s5(ctx, t, lt):
        sky(ctx, '#bde0fe', '#e7f3ff', 1500); ground(ctx, '#e0e0e0', 1500)
        seat_person(ctx, 420, 1640, 1.0, t, belt=1, mood='happy')
        airbag(ctx, 690, 1200, (t - T('choque.')) / 0.5, 1.1)
        card(ctx, 540, 520, '💡', 'BOLSA QUE SE INFLA', lt / 0.3, 120)
        badge(ctx, 820, 900, '1953', 'PATENTE', (t - T('1953.')) / 0.3)
    def s6(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.6)
        for k, (x, y, c) in enumerate(((300, 1350, '#e63946'), (760, 1450, '#2a9d8f'), (480, 1750, '#3d405b'))):
            modcar(ctx, x, y, 0.75, t, c)
        badge(ctx, 540, 400, 'CASI TODOS', 'LOS CARROS LA TRAEN', lt / 0.3, '#2a9d4b')
    SC = [s0, s1, s2, s3, s4, s5, s6, lambda c, t, lt: final(c, t, lt, '¿A TI YA TE TOCÓ', 'QUE SE ABRIERA?', '🎈')]
    booms = [ZANJA]; pops = [T(w) for w in ('Estados Unidos,', 'piedra', 'brazos', 'pensar:', 'torpedos', 'infló', 'choque.', '1953.', 'Hoy la traen')]
else:  # primera atropellada
    S = [0.0, T('Londres,'), T('Al cruzar,'), T('Los testigos'), T('Bridget no'), T('En el juicio,'), T('Hoy, en'), T('Así que cuando'), T('¿Tú cruzas'), TOTAL + 1]
    ENC = T('encima.')
    def parque(ctx, t):
        sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342')
        building(ctx, 140, 900, 800, 300, '#d8f3ff', win='#9ec9f0', lit=True)
        ctx.arc(540, 600, 200, math.pi, 2 * math.pi); fill_stroke(ctx, rgb('#d8f3ff'), 5)
        for x in (60, 1000):
            ctx.rectangle(x - 15, 780, 30, 140); ctx.set_source_rgb(*rgb('#6b4226')); ctx.fill()
            ctx.arc(x, 740, 90, 0, 2 * math.pi); fill_stroke(ctx, rgb('#2d6a4f'), 5)
        road(ctx, t, speed=0, col='#c2a878', lines=False)
    def s0(ctx, t, lt):
        parque(ctx, t)
        benz(ctx, 540, 1700, 1.4, t * 0.6)
        gauge(ctx, 840, 1000, 150, 6, 20, 'km/h', (lt - 0.8) / 0.3)
        titulo(ctx, lt, 'LA PRIMERA ATROPELLADA', 'FUE A 6 KM/H')
    def s1(ctx, t, lt):
        parque(ctx, t)
        person(ctx, 300 + lt * 30, 1780, 1.05, '#6a4c93', 'lady', 'happy', t=t, seed=51)
        person(ctx, 450 + lt * 30, 1800, 0.7, '#ffb703', 'girl', 'happy', t=t, seed=52)
        benz(ctx, 850, 1500, 0.7, t)
        badge(ctx, 320, 330, '1896', 'LONDRES', lt / 0.3)
        card(ctx, 820, 1100, '🚗', 'PASEOS EN CARRO', (t - T('paseos')) / 0.3, 110)
    def s2(ctx, t, lt):
        parque(ctx, t)
        d = min(1, max(0, (t - S[2]) / max(0.5, ENC - S[2])))
        benz(ctx, 1150 - 500 * d, 1600 + 120 * d, 0.8 + 0.5 * d, t)
        person(ctx, 380, 1820, 1.1, '#6a4c93', 'lady', 'shock' if d > 0.4 else 'normal', t=t, seed=51)
        if t > ENC:
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0.8, 0, 0, min(0.6, (t - ENC) * 1.5)); ctx.fill()
            badge(ctx, 540, 600, '¡CUIDADO!', None, (t - ENC) / 0.25)
    def s3(ctx, t, lt):
        parque(ctx, t)
        six = t > T('seis', 2)
        for i, x in enumerate((220, 520, 820)):
            person(ctx, x, 1800, 0.95, ['#2b2d42', '#a23b72', '#4a6b3a'][i], 'top' if i != 1 else 'lady', 'shock', talk=not six, t=t, seed=53 + i)
        if not six:
            bubble(ctx, 540, 520, '¡Iba como camión de bomberos!', (t - T('rapidísimo,')) / 0.3, -1, 54, '🚒')
            firetruck(ctx, 540, 1200, 0.6, t) if t > T('bomberos…') else None
        else:
            gauge(ctx, 540, 700, 260, 6, 20, 'km/h', (t - T('seis', 2)) / 0.3)
            card(ctx, 860, 1150, '🐢', 'MÁS LENTO QUE UNA BICI', (t - T('seis', 2) - 0.6) / 0.3, 100)
    def s4(ctx, t, lt):
        sky(ctx, '#2b2d42', '#4a4e69'); ground(ctx, '#3d405b')
        card(ctx, 540, 820, '🕊️', 'NO SOBREVIVIÓ', lt / 0.4, 200)
    def s5(ctx, t, lt):
        sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#8d6e63')
        rrect(ctx, 260, 1150, 560, 300, 20); fill_stroke(ctx, rgb('#6b4226'), 7)
        person(ctx, 540, 1180, 1.0, '#2b2d42', 'glasses', 'sad', talk=True, t=t, seed=56)
        bubble(ctx, 540, 520, 'Que esto no vuelva a pasar nunca', (lt - 0.3) / 0.3, 1, 54, '⚖️')
        card(ctx, 880, 1650, '🔨', 'JUICIO', (lt - 0.1) / 0.3, 100)
    def s6(ctx, t, lt):
        sky(ctx, '#0b1d3a', '#1d3557'); ground(ctx, '#2a2a2e')
        card(ctx, 540, 640, '🌍', None, lt / 0.3, 200)
        v = int(min(1, lt / 2.0) ** 0.6 * 1_000_000)
        paint_img(ctx, text_surf(f'+{v:,}', 130, fill=(230, 57, 70), stroke=12), W / 2, 1000, pop((lt - 0.3) / 0.3))
        paint_img(ctx, text_surf('MUERTES AL AÑO EN EL MUNDO', 60), W / 2, 1140, pop((lt - 0.5) / 0.3))
    def s7(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#9e9e9e')
        ctx.rectangle(0, 1250, W, 400); ctx.set_source_rgb(*rgb('#3d3d46')); ctx.fill()
        for k in range(7):
            ctx.rectangle(60 + k * 145, 1280, 90, 340); ctx.set_source_rgb(1, 1, 1); ctx.fill()
        look = math.sin(t * 3) > 0
        person(ctx, 540, 1760, 1.15, '#2a9d8f', None, 'normal', t=t, face_dir=1 if look else -1, seed=57)
        card(ctx, 540, 560, '👀', 'VOLTEA A LOS DOS LADOS', (t - T('voltea')) / 0.3, 140)
    SC = [s0, s1, s2, s3, s4, s5, s6, s7, lambda c, t, lt: final(c, t, lt, '¿TÚ CRUZAS', 'VIENDO EL CELULAR?', '📱')]
    booms = []; pops = [T(w) for w in ('Londres,', 'paseos', 'encima.', 'rapidísimo,', 'nunca.', 'millón', 'voltea', 'celular?')] + [T('seis', 2)]

render_video(G, S, SC, OUT, THUMB, booms=booms, pops=pops)
