"""python3 cinturon.py guiones.json idx voz.wav salida.mp4 miniatura.jpg"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from caricatura import *
GJ, IDX, WAV, OUT, THUMB = sys.argv[1:6]
G = Guion(json.load(open(GJ, encoding='utf-8'))[int(IDX)], WAV)
T = lambda w, k=1, a=0: G.at(w, k, a)
TOTAL = G.dur + G.delay + 1.0
S = [0.0, T('En los años'), T('Los cinturones'), T('En 1959,'), T('cruza'), T('Volvo pudo'), T('Hoy,'), T('Así que'), T('¿Tú siempre'), TOTAL + 1]
CRASH = T('masacre.')

def interior(ctx, col1='#cfe8ff', col2='#9ec9f0'):
    sky(ctx, col1, col2, 1920)
    rrect(ctx, 60, 220, 960, 600, 60); fill_stroke(ctx, rgb('#e8f4ff'), 10)  # ventana
    clouds(ctx, 0, 2, 380, 0.9)

def s0(ctx, t, lt):
    sky(ctx, '#ffd6a5', '#fff3e0', 1500); ground(ctx, '#e0e0e0', 1500)
    seat_person(ctx, 520, 1640, 1.0, t, belt=min(1, lt / 1.5))
    paint_img(ctx, text_surf('INVENTÓ EL CINTURÓN', 78, maxw=1060), W / 2, 280, pop(lt / 0.35))
    paint_img(ctx, text_surf('Y LO REGALÓ', 130, fill=(255, 204, 0), stroke=12), W / 2, 420, pop((lt - 0.3) / 0.35))
    card(ctx, 880, 820, '🎁', 'GRATIS', (t - T('Gratis.')) / 0.3, 120)

def s1(ctx, t, lt):
    sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); ctx.rectangle(0, 1200, W, 400); ctx.set_source_rgb(*rgb('#3d3d46')); ctx.fill()
    d = min(1, max(0, (t - (CRASH - 1.0)) / 1.0))
    ctx.save(); ctx.translate(540, 1500); ctx.scale(-1, 1); ctx.translate(-540, -1500)
    oldcar(ctx, 540 + 760 - 600 * ease(d), 1500, 0.8, t, col='#2e6a8a'); ctx.restore()
    oldcar(ctx, 540 - 760 + 600 * ease(d), 1500, 0.8, t, col='#8a2e2e')
    explosion(ctx, 540, 1350, (t - CRASH) / 0.9, 0.9)
    badge(ctx, 320, 340, 'AÑOS 50', None, lt / 0.3, '#3d405b')
    card(ctx, 800, 560, '💥', 'CHOQUES', (t - CRASH) / 0.3, 110)

def s2(ctx, t, lt):
    sky(ctx, '#ffd6a5', '#fff3e0', 1500); ground(ctx, '#e0e0e0', 1500)
    hurt = t > T('lastimaban')
    seat_person(ctx, 520, 1640, 1.0, t, lap=True, mood='shock' if hurt else 'normal')
    card(ctx, 820, 520, '😖', 'SOLO LA PANZA', (t - T('tira')) / 0.3, 120)
    if hurt: badge(ctx, 300, 340, '¡AUCH!', None, (t - T('lastimaban')) / 0.3)

def s3(ctx, t, lt):
    sky(ctx); clouds(ctx, t, 3); ground(ctx, '#9e9e9e')
    building(ctx, 520, 900, 520, 420, '#e0e0e0', win='#9ec9f0', lit=True)
    vs = text_surf('VOLVO', 70, fill=(29, 53, 87), stroke=0); ctx.set_source_surface(vs, 780 - vs.get_width() / 2, 500); ctx.paint()
    person(ctx, 330, 1720, 1.25, '#e0e0e0', 'glasses', 'happy', talk=True, t=t, arm=0.6, seed=15)
    badge(ctx, 300, 330, '1959', 'NILS BOHLIN', lt / 0.3, '#1d3557')
    bubble(ctx, 620, 700, 'Cinturón de 3 puntos', (t - T('cinturón', 2)) / 0.3, -1, 56, '💡')

def s4(ctx, t, lt):
    sky(ctx, '#bde0fe', '#e7f3ff', 1500); ground(ctx, '#e0e0e0', 1500)
    seat_person(ctx, 520, 1640, 1.0, t, belt=min(1, lt / 2.5), mood='happy' if lt > 2.5 else 'normal')
    card(ctx, 830, 480, '✋', 'UNA SOLA MANO', (t - T('una sola')) / 0.3, 110)
    badge(ctx, 280, 330, '3 PUNTOS', 'PECHO + CADERA', lt / 0.3)

def s5(ctx, t, lt):
    sky(ctx, '#fff3b0', '#fffbe6'); ground(ctx, '#e9c46a')
    free = t > T('libre,')
    if not free:
        coins(ctx, 540, 1500, min(24, int(lt * 10)), t)
        card(ctx, 540, 600, '💰', 'MILLONES', lt / 0.3, 150)
    else:
        card(ctx, 540, 560, '🔓', 'PATENTE LIBRE', (t - T('libre,')) / 0.3, 160)
        for k, x in enumerate((220, 540, 860)):
            oldcar(ctx, x, 1600, 0.55, t, col=['#e63946', '#2a9d8f', '#3d405b'][k])
        badge(ctx, 540, 1120, 'PARA TODAS', 'LAS MARCAS', (t - T('cualquier')) / 0.3, '#2a9d4b')

def s6(ctx, t, lt):
    sky(ctx, '#ffccd5', '#fff0f3'); ground(ctx, '#ffe5ec')
    v = int(min(1, lt / 2.2) ** 0.6 * 1_000_000)
    paint_img(ctx, text_surf(f'+{v:,}'.replace(',', ','), 140, fill=(230, 57, 70), stroke=12), W / 2, 520, pop(lt / 0.3))
    paint_img(ctx, text_surf('VIDAS SALVADAS', 80), W / 2, 680, pop((lt - 0.3) / 0.3))
    for k in range(7):
        x = 120 + k * 140
        person(ctx, x, 1700 + (k % 2) * 60, 0.65, ['#e63946', '#2a9d8f', '#3d405b', '#f4a261', '#6a4c93', '#1d3557', '#2b6cb0'][k], None, 'happy', t=t, seed=20 + k)
    card(ctx, 540, 1000, '❤️', None, (lt - 0.6) / 0.3, 120)

def s7(ctx, t, lt):
    sky(ctx, '#ffd6a5', '#fff3e0', 1500); ground(ctx, '#e0e0e0', 1500)
    lazy = t < T('acuérdate:')
    seat_person(ctx, 520, 1640, 1.0, t, belt=0 if lazy else min(1, (t - T('acuérdate:')) / 1.5), mood='normal' if lazy else 'happy')
    card(ctx, 830, 480, '🥱' if lazy else '🙏', 'FLOJERA' if lazy else 'LLEGA VIVO', lt / 0.3 if lazy else (t - T('acuérdate:')) / 0.3, 110)

def s8(ctx, t, lt):
    sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e')
    paint_img(ctx, text_surf('¿TÚ SIEMPRE', 96), W / 2, 330, pop(lt / 0.3))
    paint_img(ctx, text_surf('TE LO PONES?', 120, fill=(255, 204, 0), stroke=12), W / 2, 470, pop((lt - 0.2) / 0.3))
    seat_person(ctx, 520, 1700, 0.8, t, belt=1, mood='happy')

render_video(G, S, [s0, s1, s2, s3, s4, s5, s6, s7, s8], OUT, THUMB, booms=[CRASH],
             pops=[T(w) for w in ('Gratis.', 'tira', '1959,', 'cinturón', 'libre,', 'millón', 'acuérdate:', '¿Tú')])
