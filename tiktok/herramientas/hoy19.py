"""python3 hoy19.py guiones.json idx voz.wav salida.mp4 miniatura.jpg"""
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
    card(ctx, 540, 1000 - 30 * abs(math.sin(t * 4)), emoji, 'SÍGUEME', (lt - 0.5) / 0.3, 160)

def ralph(ctx, x, y, s, t, mood='happy', talk=False, arm=0.0, fd=1):
    person(ctx, x, y, s, '#3d405b', 'glasses', mood, talk=talk, t=t, arm=arm, face_dir=fd, seed=81)
    # lentes oscuros
    ctx.save(); ctx.translate(x, y); ctx.scale(s * fd, s)
    for sx in (-1, 1):
        ctx.arc(20 * sx + 8, -408, 19, 0, 2 * math.pi); ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.fill()
    ctx.restore()

if IDX == 0:
    S = [0.0, T('Ralph Teetor'), T('Una universidad'), T('Llegó a ser'), T('Un día iba'), T('Así todo el camino.'), T('Ralph se mareó'),
         T('Hizo un aparato'), T('Después de años'), T('Todo gracias'), T('¿Tú usas'), TOTAL + 1]
    def s0(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=1.0)
        modcar(ctx, 540, 1720, 1.3, t, '#2a9d8f')
        gauge(ctx, 820, 1050, 140, 100, 200, 'km/h', (lt - 0.6) / 0.3)
        titulo(ctx, lt, 'EL CONTROL DE CRUCERO', 'LO INVENTÓ UN CIEGO')
    def s1(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#d4a373')
        ralph(ctx, 400, 1800, 1.3, t, 'happy', arm=0.7)
        card(ctx, 820, 600, '🕶️', 'CIEGO A LOS 5 AÑOS', (t - T('cinco')) / 0.3, 120)
        card(ctx, 820, 1050, '🔧', 'ARMABA TODO A MANO', (t - T('manos.')) / 0.3, 120)
        badge(ctx, 300, 330, 'RALPH', 'TEETOR', lt / 0.3, '#3d405b')
    def s2(ctx, t, lt):
        sky(ctx); clouds(ctx, t, 3); ground(ctx, '#7cb342')
        ok = t > T('aceptó,')
        building(ctx, 160, 950, 760, 480, '#c9ada7' if not ok else '#a8dadc', win='#ffe8a3', lit=True)
        ralph(ctx, 540, 1820, 1.1, t, 'happy' if ok else 'sad')
        card(ctx, 260, 1150, '❌', 'RECHAZADO', (t - T('rechazó')) / 0.3, 110)
        if ok: card(ctx, 820, 1150, '🎓', 'INGENIERO', (t - T('ingeniero.')) / 0.3, 120)
    def s3(ctx, t, lt):
        sky(ctx, '#adb5bd', '#e9ecef'); ground(ctx, '#6c757d')
        building(ctx, 100, 950, 880, 450, '#495057', win='#ffe8a3', lit=True)
        ralph(ctx, 540, 1820, 1.15, t, 'happy', talk=True)
        badge(ctx, 540, 330, 'PRESIDENTE', 'FÁBRICA DE PIEZAS', lt / 0.3, '#1d3557')
        n = int(min(40, max(0, (t - T('cuarenta')) * 30)))
        if t > T('cuarenta') - 0.2: badge(ctx, 540, 1130, f'+{n}', 'PATENTES', (t - T('cuarenta')) / 0.3)
    def s4(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=1.0)
        oldcar(ctx, 540, 1700, 1.3, t, col='#1d3557')
        habla = T('frenaba,') <= t < T('aceleraba.')
        v = 40 if habla else 90
        gauge(ctx, 820, 600, 150, v, 120, 'km/h', (t - T('frenaba,')) / 0.3)
        bubble(ctx, 330, 700, 'Bla bla bla…', (t - T('abogado,')) / 0.3, 1, 56, '🗣️')
    def s5(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.8)
        k = int(lt * 2.2) % 2
        ctx.save(); ctx.translate(540, 1700); ctx.rotate(0.06 if k else -0.06); ctx.translate(-540, -1700)
        oldcar(ctx, 540, 1700, 1.3, t, col='#1d3557'); ctx.restore()
        badge(ctx, 540, 450, 'FRENA' if k == 0 else 'ACELERA', None, 1, '#e63946' if k == 0 else '#2a9d4b', 0.05 if k else -0.05)
        gauge(ctx, 820, 900, 130, 40 if k == 0 else 95, 120, 'km/h', 1)
    def s6(ctx, t, lt):
        sky(ctx, '#d8f3dc', '#f1faee'); ground(ctx, '#95d5b2')
        ralph(ctx, 400, 1800, 1.3, t, 'shock' if lt < 1.5 else 'happy', talk=t > T('pensó:'))
        card(ctx, 820, 600, '🤢', 'MAREADO', lt / 0.3, 120)
        card(ctx, 820, 1050, '💡', 'MISMA VELOCIDAD SOLITO', (t - T('solito.')) / 0.3, 120)
    def s7(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0', 1920)
        rrect(ctx, 140, 700, 800, 700, 40); fill_stroke(ctx, rgb('#3d3d46'), 8)
        pd = 0.5 + 0.5 * math.sin(t * 3)
        ctx.save(); ctx.translate(540, 1300); ctx.rotate(-0.4 + 0.3 * pd)
        rrect(ctx, -90, -260, 180, 260, 30); fill_stroke(ctx, (0.2, 0.2, 0.22), 6); ctx.restore()
        ctx.move_to(800, 1100); ctx.line_to(640, 1150); ctx.set_source_rgb(*RED); ctx.set_line_width(14); ctx.stroke()
        badge(ctx, 540, 400, 'EMPUJA EL PEDAL', 'SI VAS MUY RÁPIDO', (t - T('pedal')) / 0.3)
    def s8(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.6)
        for k, (x, y, c) in enumerate(((300, 1350, '#e63946'), (760, 1450, '#2a9d8f'), (480, 1750, '#3d405b'))):
            modcar(ctx, x, y, 0.75, t, c)
        badge(ctx, 540, 400, 'CASI TODOS', 'LOS CARROS LO TRAEN', (t - T('traer,')) / 0.3, '#2a9d4b')
    def s9(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#d4a373')
        ralph(ctx, 540, 1820, 1.4, t, 'happy')
        card(ctx, 540, 600, '❤️', 'NUNCA PUDO MANEJAR', lt / 0.3, 140)
    SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, lambda c, t, lt: final(c, t, lt, '¿TÚ USAS EL', 'CONTROL DE CRUCERO?', '🚗')]
    pops = [T(w) for w in ('cinco', 'manos.', 'rechazó', 'ingeniero.', 'cuarenta', 'frenaba,', 'aceleraba.', 'solito.', 'pedal', 'traer,', 'manejar.')]
else:
    S = [0.0, T('Oklahoma City,'), T('Así que le'), T('Su idea:'), T('El dieciséis'), T('La gente estaba'), T('Uno de los primeros'),
         T('Pero pasó'), T('Otras ciudades'), T('¿Tú qué'), TOTAL + 1]
    def calle(ctx, t, full=True):
        sky(ctx); clouds(ctx, t, 3); ground(ctx, '#bdbdbd')
        for i, x in enumerate(range(-40, W, 270)):
            building(ctx, x, 900, 250, 480 + (i * 131) % 300, ['#8c6a5a', '#6d7b8c', '#a08060'][i % 3])
        ctx.rectangle(0, 1180, W, 360); ctx.set_source_rgb(*rgb('#3d3d46')); ctx.fill()
        ctx.rectangle(0, 1150, W, 40); ctx.set_source_rgb(*rgb('#d9d9d9')); ctx.fill()
        if full:
            for k, (x, c) in enumerate(((150, '#e63946'), (520, '#2a9d8f'), (890, '#3d405b'))):
                oldcar(ctx, x, 1430, 0.55, 0, col=c)
    def s0(ctx, t, lt):
        calle(ctx, t)
        parking_meter(ctx, 540, 1800, 1.4, t)
        titulo(ctx, lt, 'LA MÁQUINA MÁS ODIADA', 'DE LA CALLE', 260)
        card(ctx, 860, 1100, '😡', None, (lt - 0.8) / 0.3, 110)
    def s1(ctx, t, lt):
        calle(ctx, t)
        person(ctx, 300, 1850, 1.0, '#6a4c93', 'lady', 'sad', t=t, seed=91)
        person(ctx, 800, 1850, 1.0, '#4a6b3a', 'top', 'shock', talk=True, t=t, face_dir=-1, seed=92)
        badge(ctx, 320, 330, '1935', 'OKLAHOMA CITY', lt / 0.3)
        card(ctx, 800, 560, '🅿️', 'SIN LUGAR', (t - T('dejar')) / 0.3, 110)
        card(ctx, 540, 1100, '😩', 'COMERCIANTES', (t - T('desesperados.')) / 0.3, 100)
    def s2(ctx, t, lt):
        sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#d9cfb8')
        person(ctx, 400, 1820, 1.3, '#2b2d42', 'top', 'happy', talk=True, arm=0.6, t=t, seed=93)
        badge(ctx, 320, 330, 'CARL MAGEE', 'ABOGADO Y PERIODISTA', (t - T('Magee,')) / 0.3, '#1d3557')
        card(ctx, 820, 900, '📰', None, (t - T('periodista')) / 0.3, 120)
    def s3(ctx, t, lt):
        calle(ctx, t, False)
        parking_meter(ctx, 540, 1800, 1.5, t)
        card(ctx, 250, 620, '🪙', 'UNA MONEDA', (t - T('moneda')) / 0.3, 120)
        badge(ctx, 760, 620, '5¢', 'LA HORA', (t - T('centavos')) / 0.3, '#2a9d4b')
    def s4(ctx, t, lt):
        calle(ctx, t, False)
        n = int(min(150, max(0, (t - T('cien')) * 120)))
        for k in range(7):
            parking_meter(ctx, 80 + k * 155, 1560, 0.55, t + k)
        if t > T('cien') - 0.2: badge(ctx, 540, 420, f'+{max(n,1)}', 'PARQUÍMETROS', (t - T('cien')) / 0.3)
        badge(ctx, 280, 760, '16 JULIO', '1935', lt / 0.3, '#1d3557')
    def s5(ctx, t, lt):
        calle(ctx, t)
        for i, x in enumerate((180, 420, 660, 900)):
            person(ctx, x, 1860, 0.85, ['#e63946', '#2a9d8f', '#6a4c93', '#f4a261'][i], 'top' if i % 2 else 'lady', 'shock', talk=True, t=t, arm=1, seed=94 + i)
        bubble(ctx, 540, 560, '¡La calle es de todos!', (t - T('todos,')) / 0.3, -1, 58, '😡')
    def s6(ctx, t, lt):
        sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#8d6e63')
        rrect(ctx, 260, 1150, 560, 300, 20); fill_stroke(ctx, rgb('#6b4226'), 7)
        person(ctx, 540, 1180, 1.0, '#2b2d42', 'glasses', 'normal', t=t, seed=98)
        person(ctx, 180, 1850, 1.0, '#4a6b3a', 'top', 'shock', talk=True, t=t, seed=99)
        card(ctx, 860, 600, '🧾', 'MULTADO', lt / 0.3, 110)
        card(ctx, 860, 1650, '⚖️', 'A JUICIO', (t - T('tribunales', 2)) / 0.3, 110)
    def s7(ctx, t, lt):
        calle(ctx, t, full=t < T('liberarse,'))
        if t > T('liberarse,'):
            oldcar(ctx, 300, 1430, 0.55, 0, col='#2a9d8f')
            parking_meter(ctx, 650, 1500, 0.6, t)
        person(ctx, 820, 1850, 1.0, '#6a4c93', 'lady', 'happy', t=t, face_dir=-1, seed=91)
        card(ctx, 540, 520, '✅', 'YA HAY LUGAR', (t - T('liberarse,')) / 0.3, 130)
    def s8(ctx, t, lt):
        sky(ctx, '#0b1d3a', '#1d3557'); ground(ctx, '#2a2a2e')
        card(ctx, 540, 640, '🌍', None, lt / 0.3, 200)
        badge(ctx, 540, 1080, 'EN TODO', 'EL MUNDO', (t - T('mundo.')) / 0.3, '#2a9d4b')
        for k in range(5): parking_meter(ctx, 140 + k * 200, 1800, 0.5, t + k)
    SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, lambda c, t, lt: final(c, t, lt, '¿PAGAR PARQUÍMETRO', 'O DAR VUELTAS?', '🅿️')]
    pops = [T(w) for w in ('Oklahoma City,', 'desesperados.', 'Magee,', 'moneda', 'centavos', 'cien', 'todos,', 'multados', 'liberarse,', 'mundo.')]

render_video(G, S, SC, OUT, THUMB, booms=[], pops=pops)
