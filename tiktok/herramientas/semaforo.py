"""Video caricatura: el primer semáforo explotó.  python3 semaforo.py guion.json voz.wav salida.mp4 miniatura.jpg"""
import sys, os, json, math, subprocess
import numpy as np, cv2, cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from caricatura import *
import render as R

GJ, WAV, OUT, THUMB = sys.argv[1:5]
txt = json.load(open(GJ, encoding='utf-8'))[0]
G = Guion(txt, WAV)
T = lambda w, k=1, a=0: G.at(w, k, a)
TOTAL = G.dur + G.delay + 1.0

# inicio de cada escena
S = [0.0, T('En 1868,'), T('Entonces'), T('Rojo'), T('Lo pusieron'), T('Todos'), T('Lo quitaron,'),
     T('Hasta que llegaron'), T('Y unos años'), T('Así que'), T('¿Tú'), TOTAL + 1]
print("S", [round(x,1) for x in S]); BOOM1 = T('explotó'); BOOM2 = T('explotó', 2); BOOM3 = T('explotaba')


def sc_hook(ctx, t, lt):  # policía junto al semáforo de gas -> explota
    sky(ctx, '#2b3a67', '#8a6fb0'); ground(ctx, '#6d6d6d')
    for i, (x, h, c) in enumerate(((-40, 520, '#8c4a3c'), (230, 600, '#7a5c48'), (560, 480, '#8c4a3c'), (820, 640, '#6d4c3d'))):
        building(ctx, x, 900, 270, h, c, lit=True)
    gas_signal(ctx, 640, 1500, 1.0, 'red', t)
    b = t >= BOOM1
    person(ctx, 330, 1560, 1.15, '#1c2a4a', 'police', 'shock' if b else 'normal', t=t, soot=b and t > BOOM1 + 0.25, seed=1)
    explosion(ctx, 640, 780, (t - BOOM1) / 1.1, 1.3)
    if t < BOOM1 + 0.6:
        paint_img(ctx, text_surf('EL PRIMER SEMÁFORO', 84, maxw=1040), W / 2, 300, pop((t - 0.05) / 0.35))
        paint_img(ctx, text_surf('EXPLOTÓ 💥' if False else 'EXPLOTÓ', 150, fill=(255, 204, 0), stroke=12), W / 2, 450, pop((t - 0.3) / 0.35))
    else:
        badge(ctx, 760, 330, '¡BOOM!', None, (t - BOOM1 - 0.6) / 0.3)


def sc_londres(ctx, t, lt):
    sky(ctx, '#7f9cc0', '#d9d2c3'); ground(ctx, '#8d8d8d')
    for i, x in enumerate(range(-60, W, 230)):
        building(ctx, x, 900, 220, 420 + (i * 97) % 220, ['#8c4a3c', '#7a5c48', '#6d4c3d'][i % 3], roof='#4a3a3a')
    ctx.rectangle(0, 1080, W, 340); ctx.set_source_rgb(*rgb('#5a5a60')); ctx.fill()
    for k in range(3):
        x = ((lt * 900 + k * 620) % (W + 900)) - 450
        carriage(ctx, x, 1250 + (k % 2) * 140, 0.75, t, ['#7a2e2e', '#2e4a7a', '#2e6a3e'][k])
    for k in range(2):
        x = W + 400 - ((lt * 700 + k * 800) % (W + 900))
        carriage(ctx, x, 1180, 0.55, t, '#5a3e2e', dirx=-1)
    shake = math.sin(t * 40) * 6
    person(ctx, 880 + shake, 1720, 1.0, '#4a6b3a', 'top', 'shock', t=t, face_dir=-1, seed=2)
    badge(ctx, 300, 330, '1868', 'LONDRES', (lt - 0.1) / 0.35)
    card(ctx, 800, 520, '😱', 'PELIGRO', (lt - 1.6) / 0.3)


def sc_idea(ctx, t, lt):
    sky(ctx); clouds(ctx, t); ground(ctx, '#7cb342')
    ctx.rectangle(0, 1000, W, 40); ctx.set_source_rgb(*rgb('#6b4b3a')); ctx.fill()
    for x in range(0, W, 70):
        ctx.rectangle(x, 990, 30, 60); ctx.set_source_rgb(*rgb('#4a3020')); ctx.fill()
    train(ctx, -500 + lt * 420, 1000, 0.9, t)
    gas_signal(ctx, 930, 1000, 0.6, 'red', t)
    person(ctx, 420, 1700, 1.3, '#3d405b', 'top', 'happy' if t > T('idea:') else 'normal', talk=True, t=t, arm=min(1, max(0, (t - T('idea:')) * 3)), seed=3)
    card(ctx, 640, 860, '💡', None, (t - T('idea:')) / 0.3, 120)
    bubble(ctx, 560, 520, '¿Y si usamos las señales del tren en la calle?', (t - T('poner')) / 0.3, -1, 52, '🚂')


def sc_colores(ctx, t, lt):
    sky(ctx, '#ffd6a5', '#fff3e0'); ground(ctx, '#bdbdbd')
    tv = T('verde')
    st = 'green' if t >= tv else 'red'
    gas_signal(ctx, 540, 1700, 1.55, st, t)
    if t < tv:
        badge(ctx, 540, 380, 'ALTO', 'ROJO = DETENERSE', (lt) / 0.3, '#e63946')
    else:
        badge(ctx, 540, 380, 'SIGA', 'VERDE = AVANZAR', (t - tv) / 0.3, '#2a9d4b', 0.05)


def sc_parlamento(ctx, t, lt):
    tn = T('día y'); night = t > T('noche') + 0.2
    if night: sky(ctx, '#0b1d3a', '#2b3a67')
    else: sky(ctx, '#ffb86b', '#ffe3c2')
    ground(ctx, '#7a7a7a')
    bigben(ctx, 820, 940, 0.95, night)
    building(ctx, -20, 940, 640, 360, '#c9a46a' if not night else '#6d5a40', win='#ffe8a3', lit=night)
    gas_signal(ctx, 560, 1640, 1.15, 'red' if int(t * 1.2) % 2 else 'green', t)
    person(ctx, 300, 1720, 1.1, '#1c2a4a', 'police', 'sad' if t > tn else 'normal', t=t, arm=(math.sin(t * 5) + 1) / 2, seed=4)
    card(ctx, 830, 1150, '🔥', 'GAS', (t - T('gas,')) / 0.3, 110)
    if t > tn:
        card(ctx, 200, 420, '☀️' if not night else '🌙', 'DÍA Y NOCHE', (t - tn) / 0.3, 110)


def sc_boom(ctx, t, lt):
    sky(ctx); clouds(ctx, t, 3); ground(ctx, '#7a7a7a')
    bigben(ctx, 900, 940, 0.8)
    b = t >= BOOM2
    gas_signal(ctx, 560, 1620, 1.1, 'red', t) if not b or t < BOOM2 + 0.4 else None
    for i, (x, c) in enumerate(((140, '#a23b72'), (900, '#4a6b3a'))):
        person(ctx, x, 1760, 0.9, c, 'top', 'shock' if b else 'happy', t=t, seed=5 + i, face_dir=1 if x < 500 else -1)
    person(ctx, 360, 1740, 1.1, '#1c2a4a', 'police', 'shock' if b else 'happy', t=t, soot=b and t > BOOM2 + 0.3, seed=7)
    card(ctx, 540, 450, '😃', None, (lt - 0.1) / 0.3, 120) if not b else None
    explosion(ctx, 560, 900, (t - BOOM2) / 1.2, 1.6)
    if b: badge(ctx, 540, 330, '¡BOOM!', 'GAS', (t - BOOM2 - 0.5) / 0.3)


def sc_quitaron(ctx, t, lt):
    sky(ctx, '#9db4c0', '#dfe7ec'); ground(ctx, '#8d8d8d')
    gas_signal(ctx, 540, 1600, 1.0, 'red', t, arms=False)
    p = ease((lt - 0.3) / 0.4)
    if p > 0:
        ctx.set_source_rgba(0.9, 0.1, 0.1, 0.9); ctx.set_line_width(40)
        ctx.move_to(260, 800); ctx.line_to(260 + 560 * p, 800 + 900 * p); ctx.stroke()
        ctx.move_to(820, 800); ctx.line_to(820 - 560 * p, 800 + 900 * p); ctx.stroke()
    ta = T('cincuenta')
    if t > ta - 0.3:
        y = 1869 + int(min(1, max(0, (t - ta) / 1.6)) * 45)
        badge(ctx, 540, 450, str(y), 'CASI 50 AÑOS SIN SEMÁFOROS', (t - ta + 0.3) / 0.3, '#3d405b')


def sc_1914(ctx, t, lt):
    sky(ctx); clouds(ctx, t); ground(ctx, '#e9c46a'); road(ctx, t, speed=1.2)
    traffic_light(ctx, 900, 1350, 0.9, 'green' if int(t * 0.8) % 2 else 'red', yellow=False)
    oldcar(ctx, 540 + math.sin(t * 3) * 6, 1620, 1.25, t)
    badge(ctx, 280, 360, '1914', '⚡ ELÉCTRICO' if False else 'ELÉCTRICO', (t - T('1914,')) / 0.3)
    card(ctx, 800, 600, '⚡', None, (t - T('eléctrico.')) / 0.3, 120)


def sc_detroit(ctx, t, lt):
    sky(ctx); clouds(ctx, t, 3); ground(ctx, '#9e9e9e')
    for i, x in enumerate(range(-40, W, 270)):
        building(ctx, x, 900, 250, 500 + (i * 131) % 300, ['#8c6a5a', '#6d7b8c', '#a08060'][i % 3])
    ta = T('amarillo,')
    yel = t > ta
    traffic_light(ctx, 700, 1500, 1.25, 'yellow' if yel and int((t - ta) * 2) % 2 == 0 else ('red' if not yel else 'yellow'), yellow=yel)
    person(ctx, 300, 1760, 1.15, '#1c2a4a', 'cap', 'happy' if yel else 'normal', talk=t > ta, t=t, arm=1 if yel else 0, seed=8)
    badge(ctx, 430, 330, 'DETROIT', '1920', (t - T('Detroit')) / 0.3, '#1d3557')
    bubble(ctx, 560, 560, '¡Aguas, ya va a cambiar!', (t - T('avisar')) / 0.3, -1, 54, '⚠️')


def sc_hoy(ctx, t, lt):
    sky(ctx, '#ff9f68', '#ffe0c2'); ground(ctx, '#e9c46a'); road(ctx, t, speed=0)
    tb = BOOM3
    traffic_light(ctx, 870, 1300, 1.0, 'red')
    explosion(ctx, 870, 790, (t - tb) / 0.9, 0.55)
    modcar(ctx, 470, 1700, 1.4, 0, '#e63946')
    card(ctx, 300, 560, '🔴', 'ANTES EXPLOTABA', (t - T('acuérdate:')) / 0.3, 120)


def sc_final(ctx, t, lt):
    sky(ctx, '#1d3557', '#457b9d'); ground(ctx, '#2a2a2e'); road(ctx, t, speed=0.5)
    traffic_light(ctx, 540, 1650, 1.2, 'yellow' if int(t * 2.5) % 2 else 'none')
    paint_img(ctx, text_surf('¿TE PASAS EL AMARILLO', 86), W / 2, 330, pop(lt / 0.3))
    paint_img(ctx, text_surf('O FRENAS?', 130, fill=(255, 204, 0), stroke=12), W / 2, 470, pop((lt - 0.2) / 0.3))
    card(ctx, 540, 1380 - 30 * abs(math.sin(t * 4)), '👇', 'COMENTA', (lt - 0.8) / 0.3, 100) if False else None


SCENES = [sc_hook, sc_londres, sc_idea, sc_colores, sc_parlamento, sc_boom, sc_quitaron, sc_1914, sc_detroit, sc_hoy, sc_final]

# ---- subtítulos (2-3 palabras, blancos con borde, centrados como el ejemplo) ----
gs = R.groups(G.words)
sub_l = [[(G.times[g[a]][0], R.rgba_to_layers(R.sub_img([G.words[j] for j in g], a, (255, 204, 0), R.font(76)))) for a in range(len(g))] for g in gs]
g_end = [G.times[g[-1]][1] + 0.2 for g in gs]

# ---- audio: música + pop en cada insignia + boom ----
sr = 44100; n = int(TOTAL * sr); fx = np.zeros(n, np.float32)
def add(t0, sig):
    i0 = int(t0 * sr); L = min(len(sig), n - i0)
    if L > 0 and i0 >= 0: fx[i0:i0 + L] += sig[:L]
q = np.arange(int(0.9 * sr)) / sr
boom = (np.sin(2 * np.pi * (55 - 25 * q) * q) * 1.0 + np.random.default_rng(1).standard_normal(len(q)) * 0.5) * np.exp(-q * 4.5)
qq = np.arange(int(0.12 * sr)) / sr
popf = np.sin(2 * np.pi * (500 + 1800 * qq) * qq) * np.exp(-qq * 30) * 0.35
whoosh = np.random.default_rng(2).standard_normal(int(0.35 * sr)) * np.hanning(int(0.35 * sr)) * 0.12
for b in (BOOM1, BOOM2): add(b, boom * 0.8)
add(BOOM3, boom * 0.4)
for s in S[1:-1]: add(s - 0.12, whoosh)
for w in ('1868,', 'idea:', 'Rojo', 'verde', 'gas,', 'cincuenta', '1914,', 'Detroit', 'avisar', 'acuérdate:'):
    add(T(w), popf)
import soundfile as sfw
base = os.path.splitext(OUT)[0]
sfw.write(base + '_fx.wav', np.stack([fx, fx], 1), sr)

tmp = base + '_tmp.mp4'
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', WAV, '-stream_loop', '-1', '-i', R.PAD, '-i', base + '_fx.wav', '-filter_complex',
                       f'[1:a]adelay={int(G.delay * 1000)}:all=1,apad[v];[2:a]volume=0.12[m];[v][m][3:a]amix=inputs=3:duration=longest:normalize=0,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[a]',
                       '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-t', f'{TOTAL:.2f}', tmp], stdin=subprocess.PIPE)
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ONLY = os.environ.get('ONLY')  # pruebas: lista de tiempos
frames = [float(x) * FPS for x in ONLY.split(',')] if ONLY else range(int(TOTAL * FPS))
XF = 0.22
for fi in frames:
    t = fi / FPS
    si = max(k for k in range(len(S) - 1) if S[k] <= t)
    ctx = cairo.Context(surf)
    lt = t - S[si]
    z = 1.0 + 0.05 * min(1, lt / max(0.5, S[si + 1] - S[si]))
    shake = 0
    for b in (BOOM1, BOOM2):
        if 0 <= t - b < 0.5: shake = (1 - (t - b) / 0.5) * 22
    ctx.save()
    ctx.translate(W / 2 + math.sin(t * 57) * shake, H / 2 + math.cos(t * 43) * shake); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2)
    if si > 0 and lt < XF:  # entra deslizando desde la derecha
        off = W * (1 - ease(lt / XF))
        ctx.save(); ctx.translate(off - W, 0); SCENES[si - 1](ctx, t, t - S[si - 1]); ctx.restore()
        ctx.save(); ctx.translate(off, 0); SCENES[si](ctx, t, lt); ctx.restore()
    else:
        SCENES[si](ctx, t, lt)
    ctx.restore()
    for b in (BOOM1, BOOM2):
        if 0 <= t - b < 0.12:
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    surf.flush()
    fr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    gi = max([k for k, g in enumerate(sub_l) if g[0][0] <= t] or [-1])
    if gi >= 0 and t < g_end[gi] + 0.4 and si < len(SCENES) - 1:
        aa = max([a for a, (s0, _) in enumerate(sub_l[gi]) if s0 <= t] or [0])
        pre, inv = sub_l[gi][aa][1]
        bgr = np.ascontiguousarray(fr[:, :, :3])
        R.blend(bgr, (pre, inv), (W - pre.shape[1]) // 2, 1530)
        fr[:, :, :3] = bgr
    if ONLY:
        cv2.imwrite(f'/tmp/sm_{fi / FPS:.1f}.png', fr[:, :, :3]); continue
    if fi == int(1.0 * FPS): cv2.imwrite(THUMB, fr[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
if not ONLY and ff.returncode == 0:
    os.replace(tmp, OUT); print('OK', OUT)
