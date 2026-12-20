"""python3 hoy20.py guiones.json idx voz.wav salida.mp4 miniatura.jpg
20 dic: 0 = Eno (el del alto nunca manejó), 1 = Ley de la Bandera Roja PARTE 1, 2 = Florence Lawrence (direccional)."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from caricatura import *
GJ, IDX, WAV, OUTP, THUMB = sys.argv[1:6]; IDX = int(IDX)
G = Guion(json.load(open(GJ, encoding='utf-8'))[IDX], WAV)
T = lambda w, k=1, a=0: G.at(w, k, a)
TOTAL = G.dur + G.delay + 1.0
_card = card
def card(ctx, x, y, e, l=None, p=1.0, size=150): _card(ctx, x, y, e, l, p, size * 1.3)


def titulo(ctx, lt, l1, l2, y=300):
    a = text_surf(l1, 76, maxw=1040); b = text_surf(l2, 108, fill=(255, 204, 0), stroke=12, maxw=1040)
    paint_img(ctx, a, W / 2, y, pop(lt / 0.35))
    paint_img(ctx, b, W / 2, y + a.get_height() / 2 + b.get_height() / 2 - 6, pop((lt - 0.3) / 0.35))


def final(ctx, t, lt, l1, l2, emoji, lab='SÍGUEME'):
    sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e')
    titulo(ctx, lt, l1, l2, 320)
    card(ctx, 540, 1000 - 30 * abs(math.sin(t * 4)), emoji, lab, (lt - 0.5) / 0.3, 160)


def alto(ctx, x, y, r, p=1.0):
    """señal de ALTO octagonal con poste."""
    if p <= 0: return
    s = pop(p)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-12, 0, 24, r * 3.2); ctx.set_source_rgb(0.55, 0.55, 0.58); ctx.fill()
    ctx.new_path()
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        ctx.line_to(r * math.cos(a), r * math.sin(a))
    ctx.close_path(); fill_stroke(ctx, rgb('#d62828'), 8)
    lbl = text_surf('ALTO', int(r * 0.55), stroke=0)
    ctx.restore()
    paint_img(ctx, lbl, x, y, s)


def calle_vieja(ctx, t):
    sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#a1887f')
    for i, x in enumerate(range(-40, W, 270)):
        building(ctx, x, 900, 250, 420 + (i * 131) % 300, ['#8c6a5a', '#6d7b8c', '#a08060'][i % 3])


def flor(ctx, x, y, s, t, mood='happy', talk=False, arm=0.0, fd=1):
    person(ctx, x, y, s, '#c9184a', 'lady', mood, talk=talk, t=t, arm=arm, face_dir=fd, seed=61)


def señal_brazo(ctx, x, y, s, side, p):
    """brazo/banderita que sale de la defensa (side=-1 izq, 1 der, 0 STOP)."""
    if p <= 0: return
    q = ease(p)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if side == 0:
        h = 220 * q
        ctx.rectangle(-8, -h, 16, h); ctx.set_source_rgb(*OUT); ctx.fill()
        rrect(ctx, -110, -h - 120, 220, 120, 16); fill_stroke(ctx, rgb('#d62828'), 7)
        ctx.restore()
        paint_img(ctx, text_surf('STOP', 70, stroke=0), x, y - (h + 60) * s, s)
        return
    ctx.rotate(-side * (math.pi / 2) * (1 - q) * 0.9)
    ctx.rectangle(0 if side > 0 else -200, -10, 200, 20); ctx.set_source_rgb(*OUT); ctx.fill()
    ctx.new_path(); tip = 200 * side
    ctx.move_to(tip, -45); ctx.line_to(tip + 70 * side, 0); ctx.line_to(tip, 45); ctx.close_path()
    fill_stroke(ctx, rgb('#ffb703'), 6)
    ctx.restore()


if IDX == 0:
    S = [0.0, T('William'), T('1867,'), T('docena'), T('obsesionó'), T('1903'), T('impulsó'), T('Pero aquí'),
         T('Pensaba'), T('ordenó'), T('¿Tú respetas'), TOTAL + 1]
    def eno(ctx, x, y, s, t, mood='happy', talk=False, arm=0.0, fd=1, kid=False):
        person(ctx, x, y, s * (0.7 if kid else 1), '#3d405b', None if kid else 'top', mood, talk=talk, t=t, arm=arm, face_dir=fd, seed=71)
    def s0(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342'); road(ctx, t, speed=0.8)
        alto(ctx, 820, 1150, 130, (lt - 0.6) / 0.3)
        modcar(ctx, 420, 1720, 1.2, t, '#2a9d8f')
        titulo(ctx, lt, 'EL QUE INVENTÓ EL ALTO', 'NUNCA SUPO MANEJAR')
    def s1(ctx, t, lt):
        calle_vieja(ctx, t)
        eno(ctx, 400, 1820, 1.3, t, 'happy', talk=True, arm=0.5)
        badge(ctx, 320, 330, 'WILLIAM', 'PHELPS ENO', lt / 0.3, '#1d3557')
        badge(ctx, 800, 700, '1858', 'NUEVA YORK', (t - T('1858.')) / 0.3)
    def s2(ctx, t, lt):
        calle_vieja(ctx, t)
        carriage(ctx, 540, 1650, 1.2, t * 0.2)
        eno(ctx, 860, 1850, 1.0, t, 'shock', kid=True, fd=-1)
        badge(ctx, 300, 330, '1867', '9 AÑOS', lt / 0.3)
        card(ctx, 800, 650, '😰', 'ATORADOS', (t - T('atorados.')) / 0.3, 120)
    def s3(ctx, t, lt):
        calle_vieja(ctx, t)
        for k, (x, y, d) in enumerate(((220, 1350, 1), (760, 1380, -1), (480, 1560, 1), (180, 1780, -1), (860, 1760, 1))):
            ctx.save(); ctx.translate(x, y); ctx.rotate(0.05 * math.sin(t * 9 + k)); ctx.translate(-x, -y)
            carriage(ctx, x, y, 0.7, 0, col=['#7a2e2e', '#2b2d42', '#6a4c93', '#4a6b3a', '#8d6e63'][k], dirx=d); ctx.restore()
        badge(ctx, 540, 380, '¡ATORADOS!', 'TRÁFICO DE CABALLOS', (t - T('embotellamientos')) / 0.3, '#e63946')
        card(ctx, 540, 800, '🐴', '¡NADIE CEDE!', (t - T('cedía')) / 0.3, 110)
    def s4(ctx, t, lt):
        sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#8d6e63')
        eno(ctx, 380, 1820, 1.3, t, 'normal', talk=True, arm=0.7)
        card(ctx, 820, 600, '🚦', 'OBSESIONADO', lt / 0.3, 120)
        card(ctx, 820, 1050, '📄', 'FOLLETO 1900', (t - T('folleto')) / 0.3, 120)
    def s5(ctx, t, lt):
        sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#8d6e63')
        rrect(ctx, 290, 600, 500, 680, 20); fill_stroke(ctx, rgb('#fdf6e3'), 8)
        for k in range(8):
            if lt > 0.3 + k * 0.25:
                ctx.rectangle(340, 700 + k * 70, 400 - (k % 3) * 60, 18); ctx.set_source_rgb(0.3, 0.3, 0.3); ctx.fill()
        badge(ctx, 540, 380, '1903', 'PRIMER REGLAMENTO', lt / 0.3, '#1d3557')
        card(ctx, 540, 1500, '🗽', 'NUEVA YORK', (t - T('York', 2)) / 0.3, 120)
    def s6(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342')
        item_row(ctx, 540, 520, '⬆️', 'UN SOLO SENTIDO', (t - T('sentido,')) / 0.3)
        item_row(ctx, 540, 700, '🔄', 'GLORIETAS', (t - T('glorietas')) / 0.3)
        alto(ctx, 540, 950, 130, (t - T('señal')) / 0.3)
        badge(ctx, 540, 1300, 'PADRE DE LA', 'SEGURIDAD VIAL', (t - T('padre')) / 0.3, '#2a9d4b')
    def s7(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#d4a373')
        eno(ctx, 540, 1820, 1.4, t, 'happy')
        card(ctx, 540, 520, '🚫', 'NUNCA MANEJÓ', (t - T('aprendió', 2)) / 0.3, 160)
    def s8(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.8)
        oldcar(ctx, 540, 1700, 1.3, t, col='#1d3557')
        bubble(ctx, 360, 650, 'El carro es una moda…', (lt - 0.2) / 0.3, 1, 54, '🙄')
        card(ctx, 820, 1100, '🧑‍✈️', 'SU CHOFER', (t - T('chofer.')) / 0.3, 120)
    def s9(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#d4a373')
        eno(ctx, 380, 1820, 1.3, t, 'happy', arm=0.5)
        alto(ctx, 800, 900, 120, lt / 0.3)
        card(ctx, 800, 1450, '❌', 'NI UN VOLANTE', (t - T('volante.')) / 0.3, 110)
    SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, lambda c, t, lt: final(c, t, lt, '¿RESPETAS EL ALTO', 'O NOMÁS BAJAS?', '🛑')]
    pops = [T(w) for w in ('1858.', 'atorados.', 'cedía', 'folleto', '1903', 'glorietas', 'señal', 'padre', 'chofer.', 'volante.')]
    booms = []

elif IDX == 1:
    S = [0.0, T('Inglaterra,'), T('Asustaban'), T('Locomotoras,'), T('Uno:'), T('Dos:'), T('Y tres,'), T('Imagínate'),
         T('mientras'), T('basta.'), TOTAL + 1]
    def maquina(ctx, x, y, s, t):
        tractor(ctx, x, y, s, t, col='#3d405b')
        for k in range(3):
            a = (t * 1.2 + k / 3) % 1
            ctx.arc(x + 40 * s - a * 80 * s, y - 330 * s - a * 260 * s, (25 + 50 * a) * s, 0, 2 * math.pi)
            ctx.set_source_rgba(0.5, 0.5, 0.52, 0.7 * (1 - a)); ctx.fill()
    def bandera(ctx, x, y, s, t):
        person(ctx, x, y, s, '#4a6b3a', 'top', 'normal', t=t, arm=1.0, seed=51)
        ctx.save(); ctx.translate(x + 60 * s, y - 330 * s); ctx.scale(s, s)
        ctx.set_source_rgb(*OUT); ctx.set_line_width(7); ctx.move_to(0, 0); ctx.line_to(0, -200); ctx.stroke()
        w = math.sin(t * 8) * 15
        ctx.move_to(0, -200); ctx.curve_to(50, -200 + w, 90, -200 - w, 130, -195); ctx.line_to(130, -120); ctx.curve_to(90, -125 - w, 50, -125 + w, 0, -125)
        ctx.close_path(); fill_stroke(ctx, rgb('#d62828'), 5); ctx.restore()
    def campo(ctx, t):
        sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342'); road(ctx, t, speed=0.15, col='#a1887f', lines=False)
    def s0(ctx, t, lt):
        campo(ctx, t)
        maquina(ctx, 720, 1750, 1.0, t); bandera(ctx, 260, 1820, 1.0, t)
        titulo(ctx, lt, 'LA LEY MÁS RIDÍCULA', 'DE LOS CARROS', 260)
        badge(ctx, 760, 760, 'PARTE 1', None, (lt - 0.7) / 0.3, '#e63946')
    def s1(ctx, t, lt):
        sky(ctx, '#adb5bd', '#e9ecef'); ground(ctx, '#7cb342')
        bigben(ctx, 820, 900, 0.9)
        maquina(ctx, 400, 1750, 1.1, t)
        badge(ctx, 300, 330, '1865', 'INGLATERRA', lt / 0.3)
        card(ctx, 300, 900, '😱', 'PÁNICO', (t - T('pánico.')) / 0.3, 110)
    def s2(ctx, t, lt):
        campo(ctx, t)
        maquina(ctx, 700, 1750, 1.0, t)
        carriage(ctx, 250 - min(lt, 3) * 60, 1700, 0.8, t * 2, dirx=-1)
        card(ctx, 280, 650, '🐴', 'CABALLOS ASUSTADOS', lt / 0.3, 110)
        card(ctx, 800, 650, '💨', 'RUIDO Y HUMO', (t - T('humo.')) / 0.3, 110)
    def s3(ctx, t, lt):
        sky(ctx, '#e8e2d0', '#f6f1e3'); ground(ctx, '#8d6e63')
        rrect(ctx, 240, 650, 600, 760, 20); fill_stroke(ctx, rgb('#fdf6e3'), 8)
        paint_img(ctx, text_surf('LEY DE', 60, fill=(40, 40, 40), stroke=0), 540, 760, 1)
        paint_img(ctx, text_surf('LOCOMOTORAS', 64, fill=(40, 40, 40), stroke=0, maxw=560), 540, 850, 1)
        bandera(ctx, 540, 1380, 0.9, t)
        badge(ctx, 540, 380, 'LEY DE LA', 'BANDERA ROJA', (t - T('Bandera', 2)) / 0.3, '#d62828')
    def s4(ctx, t, lt):
        campo(ctx, t)
        maquina(ctx, 540, 1650, 1.0, t)
        for k, x in enumerate((200, 540, 880)):
            if lt > 0.4 + k * 0.3: person(ctx, x, 1880, 0.8, ['#e63946', '#2a9d8f', '#6a4c93'][k], 'cap', 'normal', t=t, seed=40 + k)
        badge(ctx, 540, 400, '1', '3 PERSONAS POR MÁQUINA', lt / 0.3)
    def s5(ctx, t, lt):
        campo(ctx, t)
        maquina(ctx, 640, 1720, 0.9, t * 0.3)
        speed_sign(ctx, 260, 700, 1.0, 6, (t - T('seis')) / 0.3)
        if t > T('ciudad,'): speed_sign(ctx, 820, 700, 1.0, 3, (t - T('tres.')) / 0.3)
        badge(ctx, 540, 330, '2', 'KM/H MÁXIMO', lt / 0.3)
        if t > T('trotando.') - 0.3:
            person(ctx, 250 + (t - T('trotando.')) * 120, 1880, 0.8, '#f4a261', 'cap', 'happy', t=t * 2, seed=47)
            card(ctx, 300, 1150, '🏃', 'TE GANA TROTANDO', (t - T('trotando.')) / 0.3, 100)
    def s6(ctx, t, lt):
        campo(ctx, t)
        maquina(ctx, 820, 1650, 0.8, t * 0.3)
        bandera(ctx, 260, 1850, 1.1, t)
        ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(6); ctx.set_dash([20, 14])
        ctx.move_to(330, 1500); ctx.line_to(700, 1500); ctx.stroke(); ctx.set_dash([])
        badge(ctx, 540, 380, '3', 'LA MÁS LOCA', lt / 0.3, '#e63946')
        badge(ctx, 560, 1200, '55 METROS', 'ADELANTE', (t - T('metros,')) / 0.3, '#1d3557')
    def s7(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.2)
        oldcar(ctx, 620, 1750, 1.1, t * 0.3, col='#e63946')
        bandera(ctx, 250, 1850, 1.0, t)
        bubble(ctx, 600, 650, '¡Ahí viene, compa!', (t - T('compa')) / 0.3, -1, 56, '🚩')
    def s8(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342'); road(ctx, t, speed=1.0)
        benz(ctx, 540, 1720, 1.3, t)
        speed_lines(ctx, t, 8, 0.4)
        card(ctx, 280, 650, '🌍', 'OTROS PAÍSES', lt / 0.3, 110)
        card(ctx, 800, 650, '🇬🇧', 'ATRAPADOS', (t - T('atrapados')) / 0.3, 110)
    def s9(ctx, t, lt):
        sky(ctx, '#adb5bd', '#e9ecef'); ground(ctx, '#7cb342')
        person(ctx, 540, 1820, 1.3, '#2b2d42', 'top', 'shock', talk=True, arm=1.0, t=t, seed=55)
        bubble(ctx, 540, 600, '¡YA BASTA!', lt / 0.3, -1, 80, '✋')
        card(ctx, 540, 1100, '❓', '¿QUÉ PASÓ?', (t - T('cambió')) / 0.3, 120)
    SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, lambda c, t, lt: final(c, t, lt, 'NO TE PIERDAS', 'LA PARTE 2', '🚩')]
    pops = [T(w) for w in ('pánico.', 'humo.', 'seis', 'tres.', 'trotando.', 'metros,', 'compa', 'atrapados')]
    booms = [T('basta.')]

else:
    S = [0.0, T('Florence'), T('ni siquiera'), T('1910'), T('famosa,'), T('avisaban'), T('Apretabas'), T('pisabas'),
         T('triste.'), T('recibió'), T('¿Tú usas'), TOTAL + 1]
    def s0(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.8)
        oldcar(ctx, 540, 1720, 1.3, t, col='#c9184a')
        señal_brazo(ctx, 700, 1560, 1.0, 1, (lt - 0.6) / 0.4)
        titulo(ctx, lt, 'LA DIRECCIONAL', 'LA INVENTÓ UNA ACTRIZ')
    def s1(ctx, t, lt):
        sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#d4a373')
        flor(ctx, 400, 1820, 1.3, t, 'happy', talk=True, arm=0.6)
        badge(ctx, 320, 330, 'FLORENCE', 'LAWRENCE', lt / 0.3, '#c9184a')
        badge(ctx, 800, 700, '1886', 'CANADÁ', (t - T('1886.')) / 0.3)
    def s2(ctx, t, lt):
        sky(ctx, '#1b1b1b', '#3a3a3a', 1920)
        rrect(ctx, 140, 500, 800, 560, 10); fill_stroke(ctx, rgb('#d9d9d9'), 10)
        flor(ctx, 540, 1000, 0.9, t, 'happy', fd=-1)
        badge(ctx, 540, 1230, '¿NOMBRE?', 'NI EN PANTALLA', lt / 0.3, '#3d405b')
        card(ctx, 540, 1760, '🎞️', 'LA CHICA BIOGRAPH', (t - T('Biograph,')) / 0.3, 110)
    def s3(ctx, t, lt):
        sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e')
        flor(ctx, 540, 1820, 1.3, t, 'happy', arm=1.0)
        badge(ctx, 540, 360, '1910', 'SU NOMBRE EN PANTALLA', lt / 0.3)
        card(ctx, 540, 850, '⭐', 'PRIMERA ESTRELLA', (t - T('estrella')) / 0.3, 140)
    def s4(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=1.0)
        oldcar(ctx, 540, 1720, 1.3, t, col='#c9184a')
        card(ctx, 280, 650, '🚗', 'SU PROPIO CARRO', (t - T('carro:')) / 0.3, 110)
        card(ctx, 800, 650, '❤️', 'AMABA MANEJAR', (t - T('manejar.')) / 0.3, 110)
    def s5(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.6)
        oldcar(ctx, 330, 1500, 0.8, t, col='#c9184a'); oldcar(ctx, 760, 1750, 0.9, t, col='#2b2d42', dirx=-1)
        card(ctx, 540, 600, '❓', '¿VUELTA O FRENO?', lt / 0.3, 130)
        if t > T('1914') - 0.2: badge(ctx, 540, 1050, '1914', 'SE LE OCURRE ALGO', (t - T('1914')) / 0.3)
    def s6(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.4)
        oldcar(ctx, 480, 1720, 1.4, t, col='#c9184a')
        side = 1 if int(max(0, lt - 1.0) / 1.6) % 2 == 0 else -1
        p = (lt - 1.0) % 1.6 / 0.4
        señal_brazo(ctx, 480 + 190 * side, 1560, 1.0, side, p if lt > 1.0 else 0)
        card(ctx, 540, 600, '🔘', 'UN BOTÓN', lt / 0.3, 120)
        card(ctx, 820, 1000, '👉' if side > 0 else '👈', None, (lt - 1.0) / 0.3, 100)
    def s7(ctx, t, lt):
        sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=0.1)
        oldcar(ctx, 480, 1720, 1.4, 0, col='#c9184a')
        señal_brazo(ctx, 300, 1600, 1.0, 0, (t - T('STOP.')) / 0.3)
        card(ctx, 800, 600, '🦶', 'PISAS EL FRENO', lt / 0.3, 110)
        badge(ctx, 560, 1050, 'PRIMERA LUZ', 'DE FRENO', (t - T('lámina.')) / 0.3, '#d62828')
    def s8(ctx, t, lt):
        sky(ctx, '#adb5bd', '#e9ecef'); ground(ctx, '#6c757d')
        flor(ctx, 380, 1820, 1.3, t, 'sad')
        card(ctx, 800, 600, '📜', 'SIN PATENTE', (t - T('patentó.')) / 0.3, 120)
        if t > T('eléctricas') - 0.3:
            for k, (x, y, c) in enumerate(((700, 1300, '#2a9d8f'), (880, 1500, '#e63946'))):
                modcar(ctx, x, y, 0.6, t, c)
            badge(ctx, 780, 1000, 'TODOS', 'LOS CARROS', (t - T('eléctricas')) / 0.3, '#2a9d4b')
    def s9(ctx, t, lt):
        sky(ctx, '#adb5bd', '#e9ecef'); ground(ctx, '#6c757d')
        flor(ctx, 540, 1820, 1.4, t, 'sad')
        card(ctx, 300, 650, '🏆', 'NI CRÉDITO', lt / 0.3, 120)
        card(ctx, 780, 650, '💸', 'NI DINERO', (t - T('dinero.')) / 0.3, 120)
    SC = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, lambda c, t, lt: final(c, t, lt, '¿USAS LA DIRECCIONAL', 'O NOMÁS TE AVIENTAS?', '🚗')]
    pops = [T(w) for w in ('1886.', 'Biograph,', 'estrella', 'carro:', '1914', 'botón', 'STOP.', 'patentó.', 'dinero.')]
    booms = []

render_video(G, S, SC, OUTP, THUMB, booms=booms, pops=pops)
