"""Formato DOCUMENTAL realista (estilo 'ADX Florence').
uso: python3 documental.py proyecto.json carpeta_img voz.wav salida.mp4 miniatura.jpg
proyecto: {"guion": "...", "gancho": ["LÍNEA 1", "LÍNEA 2"], "acc": [255,196,0]}
Imágenes img_00.png, img_01.png... en orden del guion (se reparten a lo largo de la voz).
"""
import sys, os, json, math, subprocess, glob
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R
from render import W, H, FPS, font, sub_img, rgba_to_layers, blend

PJ, IMGD, WAV, OUT, THUMB = sys.argv[1:6]
P = json.load(open(PJ, encoding='utf-8'))
ACC = tuple(P.get('acc', [255, 196, 0]))
words = P['guion'].split()
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', WAV],
                           capture_output=True, text=True).stdout)
times = R.align(words, R.speech_regions(WAV, dur))
DELAY = 0.3
files = sorted(glob.glob(os.path.join(IMGD, 'img_*.png')))
N = len(files)
total = dur + DELAY + 0.8
# cada imagen arranca en la palabra proporcional del guion
cuts = [0.0] + [times[int(len(words) * k / N)][0] + DELAY for k in range(1, N)] + [total]
XF = 0.35

def cover(path):
    im = cv2.imread(path)
    s = max(W / im.shape[1], H / im.shape[0]) * 1.13
    return cv2.resize(im, (int(im.shape[1] * s + 1), int(im.shape[0] * s + 1)), interpolation=cv2.INTER_CUBIC)

# gradación: contraste + tono frío en sombras
lut = np.arange(256, dtype=np.float32)
curve = np.clip(255 * (1 / (1 + np.exp(-(lut / 255 - 0.5) * 6.5)) - 0.0376) / 0.9248, 0, 255)
lutb = np.clip(curve * 1.0 + 8 * (1 - lut / 255), 0, 255).astype(np.uint8)
lutg = np.clip(curve * 0.98, 0, 255).astype(np.uint8)
lutr = np.clip(curve * 0.96, 0, 255).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.55 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2, 0, 1)
vig = cv2.merge([(vig * 255).astype(np.uint8)] * 3)
rng = np.random.default_rng(3)
grains = [cv2.merge([rng.normal(0, 9, (H // 2, W // 2)).astype(np.int16)] * 3) for _ in range(6)]
grains = [cv2.resize(g, (W, H)) for g in grains]

def grade(f):
    f = cv2.merge([cv2.LUT(f[:, :, 0], lutb), cv2.LUT(f[:, :, 1], lutg), cv2.LUT(f[:, :, 2], lutr)])
    return cv2.multiply(f, vig, scale=1 / 255.0)

cache = {}
def shot(i, t):
    if i not in cache:
        if len(cache) > 3: cache.pop(min(cache))
        cache[i] = cover(files[i])
    im = cache[i]
    a, b = cuts[i], cuts[i + 1] + XF
    u = min(1, max(0, (t - a) / max(0.1, b - a)))
    mode = i % 4
    z = 1.0 + (0.10 * u if mode in (0, 2) else 0.10 * (1 - u))
    ih, iw = im.shape[:2]
    # recorte centrado con desplazamiento lento
    vw, vh = iw / (1.13 * z), ih / (1.13 * z)
    px = (iw - vw) * (0.5 + (0.35 * (u - 0.5) if mode == 1 else (-0.35 * (u - 0.5) if mode == 3 else 0)))
    py = (ih - vh) * 0.5
    M = np.float32([[W / vw, 0, -px * W / vw], [0, H / vh, -py * H / vh]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# gancho de entrada
def hook_img(lines):
    f = font(96)
    im = Image.new('RGBA', (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 20
    for k, ln in enumerate(lines):
        tw = f.getlength(ln); sz = f
        if tw > W - 80: sz = font(int(96 * (W - 80) / tw)); tw = sz.getlength(ln)
        d.text(((W - tw) / 2, y), ln, font=sz, fill=(ACC if k == len(lines) - 1 else (255, 255, 255)) + (255,),
               stroke_width=10, stroke_fill=(0, 0, 0, 255))
        y += 125
    return im
hook = rgba_to_layers(hook_img(P['gancho']))
sf = font(74)
gs = R.groups(words)
gimgs = [[(times[g[a]][0] + DELAY, rgba_to_layers(sub_img([words[j] for j in g], a, ACC, sf))) for a in range(len(g))] for g in gs]
gend = [times[g[-1]][1] + DELAY + 0.15 for g in gs]

# ---- sonido: dron oscuro + golpe/whoosh en cada corte ----
sr = 44100; n = int(total * sr); tt = np.arange(n) / sr
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt)
dr = (np.sin(2 * np.pi * 55 * tt) * 0.5 + np.sin(2 * np.pi * 82.4 * tt + 0.3) * 0.3 + np.sin(2 * np.pi * 110.3 * tt) * 0.15) * lfo
nz = np.convolve(np.random.default_rng(2).standard_normal(n), np.ones(60) / 60, 'same') * 0.6
mus = (dr + nz) * 0.18
fx = np.zeros(n)
for k, c in enumerate(cuts[:-1]):
    i0 = int(max(0, c - 0.25) * sr); L = int(0.6 * sr); q = np.arange(L) / sr
    w = np.random.default_rng(k).standard_normal(L) * np.exp(-((q - 0.22) ** 2) / 0.006) * 0.12
    if k in (0, 3, 7, 11): w += np.sin(2 * np.pi * (60 - 30 * q) * q) * np.exp(-np.clip(q - 0.25, 0, None) * 7) * (q > 0.25) * 0.7
    fx[i0:i0 + L] += w[:max(0, min(L, n - i0))]
fade = np.minimum(1, np.minimum(tt / 1.0, (total - tt) / 1.2))
mix = (mus + fx) * fade
import soundfile as sfw
base = os.path.splitext(OUT)[0]
sfw.write(base + '_fx.wav', np.stack([mix, mix], 1).astype(np.float32), sr)

nfr = int(total * FPS)
d_ms = int(DELAY * 1000)
tmp = base + '_tmp.mp4'
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', WAV, '-i', base + '_fx.wav', '-filter_complex',
                       f'[1:a]adelay={d_ms}:all=1,apad[v];[v][2:a]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]',
                       '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
thumb_done = False
for fi in range(nfr):
    t = fi / FPS
    i = max(k for k in range(N) if cuts[k] <= t)
    fr = shot(i, t)
    if i + 1 < N and t > cuts[i + 1] - XF:
        pass
    if i > 0 and t < cuts[i] + XF:  # fundido desde la toma anterior
        a = (t - cuts[i]) / XF
        fr = cv2.addWeighted(shot(i - 1, t), 1 - a, fr, a, 0)
    fr = grade(fr)
    fr = cv2.add(fr, grains[fi % 6], dtype=cv2.CV_8U) if False else np.clip(fr.astype(np.int16) + grains[fi % 6], 0, 255).astype(np.uint8)
    if t < 3.2:
        blend(fr, hook, 0, 300)
    gi = max([k for k, g in enumerate(gimgs) if g[0][0] <= t] or [-1])
    if gi >= 0 and t < gend[gi] + 0.6 and t > 2.6:
        aa = max([a for a, (s, _) in enumerate(gimgs[gi]) if s <= t] or [0])
        lay = gimgs[gi][aa][1]
        blend(fr, lay, (W - lay[0].shape[1]) // 2, 1430)
    if not thumb_done and t >= 0.9:
        cv2.imwrite(THUMB, fr, [cv2.IMWRITE_JPEG_QUALITY, 92]); thumb_done = True
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
if ff.returncode == 0:
    os.replace(tmp, OUT); print('OK', OUT)
