"""Formato TOP 5 / ranking.
uso: python3 top5.py proyecto_top5.json voz.wav salida.mp4 miniatura.jpg
proyecto: {"titulo": "5 cosas de tu carro...", "titulo_corto": ["5 COSAS DE TU CARRO", "QUE NO SABÍAS"],
           "items": [{"corto": "FLECHA DE GASOLINA", "escenas": [{escena3d}, {escena3d}]} x5  (orden 5..1)],
           "intro_escena": {escena3d}, "acc": [255,196,0], "portada": {...como render.py}}
El guion debe decir "Número cinco", "Número cuatro"... para sincronizar.
"""
import sys, os, json, math, subprocess, re
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R
from render import W, H, FPS, font, norm, sub_img, rgba_to_layers, blend, blend_scaled, ease, back

PJ, WAV, OUT, THUMB = sys.argv[1:5]
P = json.load(open(PJ, encoding='utf-8'))
ACC = tuple(P.get('acc', [255, 196, 0]))
guion = P['guion']; words = guion.split()
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', WAV],
                           capture_output=True, text=True).stdout)
times = R.align(words, R.speech_regions(WAV, dur))
nw = [norm(w) for w in words]
NUMS = ['cinco', 'cuatro', 'tres', 'dos', 'uno']
starts, pos = [], 0
for n in NUMS:
    k = next(i for i in range(pos, len(nw) - 1) if nw[i] == 'numero' and nw[i + 1] == n)
    starts.append(times[k][0]); pos = k + 1
fin = next((times[i][0] for i in range(pos, len(nw)) if '¿' in words[i]), dur)  # pregunta final

# ---- escenas 3D: intro + 2 por item ----
jobs = [('intro', P['intro_escena'])]
for i, it in enumerate(P['items']):
    for j, e in enumerate(it['escenas'][:2]):
        jobs.append((f'{i}_{j}', e))
imgs = {}
base = os.path.splitext(OUT)[0]
for a in range(0, len(jobs), 2):
    procs = []
    for key, e in jobs[a:a + 2]:
        e = dict(e); e.setdefault('samples', 14); e.setdefault('seed', hash(key) % 97)
        if e.get('preset', 'calle') in ('calle', 'carretera'):
            e.setdefault('cam', [7.5, -9.5, 4.2]); e.setdefault('mira', [-0.4, -1.8, -0.1])
        pth = f'{base}_{key}.png'
        procs.append((key, pth, subprocess.Popen([sys.executable, os.path.join(HERE, 'escena3d.py'), json.dumps(e), pth],
                                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
    for key, pth, p in procs:
        p.wait(); im = cv2.imread(pth)
        imgs[key] = cv2.resize(im, (int(W * 1.15), int(H * 1.15)), interpolation=cv2.INTER_AREA) if im is not None else None

# ---- linea de tiempo de cortes (cada ~3.2 s alterna escena del item) ----
cuts = [(0.0, 'intro')]
bounds = starts + [fin]
for i in range(5):
    t, k = bounds[i], 0
    while t < bounds[i + 1] - 0.4:
        cuts.append((t, f'{i}_{k % 2}')); t += 3.2; k += 1
cuts.append((fin, '4_1'))
def cut_at(t):
    c = cuts[0]
    for x in cuts:
        if x[0] <= t: c = x
    return c

def frame_scene(key, t0, t):
    img = imgs.get(key)
    if img is None: img = imgs.get('intro')
    p = t - t0
    k = 1.0 / (1.10 - 0.08 * min(1, p / 3.2))          # zoom lento
    punch = 1 + 0.06 * max(0, 1 - p / 0.18)             # golpe al cortar
    bw, bh = img.shape[1], img.shape[0]
    cw, ch = int(W / (k * punch) * 1.0), int(H / (k * punch))
    cw, ch = min(bw, max(200, int(bw / 1.15 * (1.10 - 0.08 * min(1, p / 3.2)) / punch))), min(bh, max(200, int(bh / 1.15 * (1.10 - 0.08 * min(1, p / 3.2)) / punch)))
    x0, y0 = (bw - cw) // 2, (bh - ch) // 2
    return cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)

yy = np.linspace(0, 1, H)[:, None]
shade = np.clip(1 - 0.5 * np.clip((0.22 - yy) / 0.22, 0, 1) - 0.65 * np.clip((yy - 0.58) / 0.3, 0, 1), 0.28, 1)
shade = np.repeat((shade * 255).astype(np.uint8)[:, :, None], W, axis=1).repeat(3, axis=2)

# ---- capas de texto ----
def rgba(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
f_rank_n = font(58); f_rank_t = font(30, 'ExtraBold')
def ranking_layer(cur):
    im = rgba(330, 5 * 96 + 10); d = ImageDraw.Draw(im)
    for r in range(5):          # fila 0 = #5 ... fila 4 = #1  (se muestra 1 arriba)
        idx = 4 - r              # dibujar #1 arriba
        y = r * 96
        on = idx == cur; seen = idx <= cur if cur >= 0 else False
        fill = ACC + (245,) if on else ((25, 25, 30, 215) if seen else (15, 15, 18, 150))
        d.rounded_rectangle((0, y, 320, y + 84), 14, fill=fill, outline=(255, 255, 255, 60), width=2)
        num = str(5 - idx)
        d.text((16, y + 8), num, font=f_rank_n, fill=(15, 15, 15) if on else (255, 255, 255))
        txt = P['items'][idx]['corto'] if seen else '???'
        lines = R.wrap(txt, f_rank_t, 230)[:2]
        ty = y + (26 if len(lines) == 1 else 10)
        for ln in lines:
            d.text((78, ty), ln, font=f_rank_t, fill=(15, 15, 15) if on else (230, 230, 235)); ty += 34
    return im
rank_cache = {c: rgba_to_layers(ranking_layer(c)) for c in range(-1, 5)}

f_big = font(330); f_tit = font(74)
def big_num(n):
    im = rgba(420, 400); d = ImageDraw.Draw(im)
    t = f'#{n}'; w = f_big.getlength(t)
    d.text(((420 - w) / 2, 0), t, font=f_big, fill=ACC + (255,), stroke_width=12, stroke_fill=(0, 0, 0, 255))
    return im
nums_img = [big_num(5 - i) for i in range(5)]
def title_img(txt):
    lines = R.wrap(txt.upper(), f_tit, 960)
    im = rgba(W, 90 * len(lines) + 40); d = ImageDraw.Draw(im)
    for k, ln in enumerate(lines):
        w = f_tit.getlength(ln)
        d.text(((W - w) / 2, 10 + 90 * k), ln, font=f_tit, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
    return im
intro_t = title_img(P['titulo'])
item_t = [rgba_to_layers(title_img(it['corto'])) for it in P['items']]
intro_l = rgba_to_layers(intro_t)
top_tag = R.pill('🏆 TOP 5', font(46), ACC + (255,), (15, 15, 15, 255))

# subtítulos
sf = font(84)
gs = R.groups(words)
gimgs = [[(times[g[a]][0], sub_img([words[j] for j in g], a, ACC, sf)) for a in range(len(g))] for g in gs]
gstart = [times[g[0]][0] for g in gs]

# ---- audio: golpe en cada número + pad ----
sr = 44100; n = int((dur + 1.2) * sr)
fx = np.zeros(n, np.float32); rng = np.random.default_rng(1)
for s in starts:
    i0 = int((s + 0.35) * sr); L = int(0.45 * sr)
    tt = np.arange(L) / sr
    boom = (np.sin(2 * np.pi * (70 - 40 * tt) * tt) * np.exp(-tt * 9)) * 0.9
    swish = rng.standard_normal(L) * np.exp(-((tt - 0.05) ** 2) / 0.002) * 0.25
    seg = boom + swish
    fx[i0:i0 + L] += seg[:max(0, min(L, n - i0))]
import soundfile as sf_
sf_.write(base + '_fx.wav', np.stack([fx, fx], 1), sr)

NCOV = int(0.5 * FPS)
cover = None
if P.get('portada'):
    pv = P['portada']; esc = base + '_portada.png'
    ej = dict(pv['escena']); ej.setdefault('samples', 20)
    subprocess.run([sys.executable, os.path.join(HERE, 'escena3d.py'), json.dumps(ej), esc], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    from portada import portada
    portada(esc, THUMB, pv['kicker'], pv['linea1'], pv['linea2'], pv['franja'], pv.get('marca', 'lalo tv'))
    cover = cv2.imread(THUMB)
if cover is None: NCOV = 0
d_ms = int(NCOV * 1000 / FPS) + 350
nfr = int(math.ceil((dur + 0.9) * FPS)) + NCOV
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', WAV, '-i', R.PAD, '-i', base + '_fx.wav', '-filter_complex',
                       f'[1:a]adelay={d_ms}:all=1,apad=pad_dur=1[v];[2:a]volume=0.10[m];[3:a]adelay={int(NCOV*1000/FPS)}:all=1,volume=0.8[f];[v][m][f]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]',
                       '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
cache = {}
for fi in range(nfr):
    if fi < NCOV:
        ff.stdin.write(cover.tobytes()); continue
    t = (fi - NCOV) / FPS - 0.35       # la voz entra 0.35 s después
    tc = max(0, t)
    c0, key = cut_at(tc)
    frame = frame_scene(key, c0, tc)
    if tc - c0 < 0.06 and fi > NCOV:  # flash blanco en el corte
        frame = cv2.addWeighted(frame, 0.55, np.full_like(frame, 255), 0.45, 0)
    frame = cv2.multiply(frame, shade, scale=1 / 255.0)
    cur = max([i for i, s in enumerate(starts) if s <= tc] or [-1])
    if cur < 0:
        blend(frame, rgba_to_layers(top_tag), (W - top_tag.width) // 2, 230)
        blend(frame, intro_l, 0, 330)
    else:
        blend(frame, item_t[cur], 0, 150)
        blend(frame, rank_cache[cur], W - 350, 560)
        lt = tc - starts[cur]
        if lt < 1.6:
            s = 2.2 - 1.2 * ease(lt / 0.25) if lt < 0.25 else 1.0
            a = 1.0 if lt < 1.2 else max(0, 1 - (lt - 1.2) / 0.4)
            blend_scaled(frame, nums_img[cur], 300, 820, s * 0.9, a)
    # subtitulos
    gi = max([i for i, g in enumerate(gstart) if g <= tc + 0.05] or [0])
    ims = gimgs[gi]; ai = max([a for a, (st, _) in enumerate(ims) if st <= tc + 0.05] or [0])
    k = (gi, ai)
    if k not in cache: cache[k] = (rgba_to_layers(ims[ai][1]), ims[ai][1].size)
    lay, (iw, ih) = cache[k]
    blend(frame, lay, (W - iw) // 2, int(1430 - ih / 2))
    cv2.rectangle(frame, (60, 1800), (W - 60, 1812), (60, 60, 60), -1)
    cv2.rectangle(frame, (60, 1800), (60 + int((W - 120) * min(1, tc / dur)), 1812), ACC[::-1], -1)
    ff.stdin.write(frame.tobytes())
ff.stdin.close(); ff.wait()
print('OK', OUT)
