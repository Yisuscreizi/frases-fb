"""Formato "CÓMO FUNCIONA" estilo documental con HUD (como el del bombardero invisible).
uso: python3 hud.py proyecto.json carpeta_clips voz.wav salida.mp4 miniatura.jpg
proyecto: {"texto": guion, "kit": "KIT DEL SUBMARINO", "items": [["CASCO","Primero:"],...],
           "keywords": [["palabra ancla","TEXTO GRANDE","rojo|verde|amarillo"],...], "booms": ["ancla",...],
           "radar": "SONAR", "pings": true}
Clips: clip_00.mp4, clip_01.mp4 ... (en orden del guion), se reparten a lo largo de la voz.
"""
import sys, os, json, math, glob, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R
from render import W, H, FPS, font, rgba_to_layers, blend
from caricatura import Guion

PJ, CD, WAV, OUT, THUMB = sys.argv[1:6]
P = json.load(open(PJ, encoding='utf-8'))
G = Guion(P['texto'], WAV, delay=0.25)
T = lambda w, k=1: G.at(w, k)
TOTAL = max(G.dur + G.delay + 0.8, 61.5)
COL = {'rojo': (235, 50, 50), 'verde': (60, 220, 110), 'amarillo': (255, 204, 0), 'blanco': (255, 255, 255)}

# ---------- clips: escalar a 1080x1920 y leer ----------
files = sorted(glob.glob(os.path.join(CD, 'clip_*.mp4')))
N = len(files)
seg = TOTAL / N
import bisect
if P.get('cortes') and len(P['cortes']) == N:
    ST = [0.0] + [T(a) - 0.1 for a in P['cortes'][1:]]
else:
    ST = [k * seg for k in range(N)]
EN = ST[1:] + [TOTAL]
_cache = {}
def load(i):
    if i in _cache: return _cache[i]
    _cache.clear()
    cap = cv2.VideoCapture(files[i]); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    _cache[i] = fr; return fr
def up(im):
    s = max(W / im.shape[1], H / im.shape[0])
    im = cv2.resize(im, (int(im.shape[1] * s + 0.5), int(im.shape[0] * s + 0.5)), interpolation=cv2.INTER_CUBIC)
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2
    return np.ascontiguousarray(im[y0:y0 + H, x0:x0 + W])
blur = lambda im: cv2.GaussianBlur(im, (0, 0), 1.0)

lut = np.clip(255 * (1 / (1 + np.exp(-(np.arange(256) / 255 - 0.5) * 5.5)) - 0.06) / 0.88, 0, 255).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]
vig = (255 * (1 - 0.6 * np.clip(((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2, 0, 1))).astype(np.uint8)
vig = cv2.merge([vig] * 3)
sharp_k = np.array([[0, -0.5, 0], [-0.5, 3, -0.5], [0, -0.5, 0]], np.float32)

def clip_frame(t):
    i = max(0, bisect.bisect_right(ST, t) - 1); fr = load(i)
    u = min(1, (t - ST[i]) / (EN[i] - ST[i]))  # estira el clip para llenar su segmento
    fx = u * (len(fr) - 1); k0 = min(len(fr) - 1, int(fx)); k1 = min(len(fr) - 1, k0 + 1); a_ = fx - k0
    im = up(fr[k0] if k1 == k0 or a_ < 0.02 else cv2.addWeighted(fr[k0], 1 - a_, fr[k1], a_, 0))
    m = cv2.resize(im, (54, 96)).mean()
    if m < 70: im = cv2.convertScaleAbs(im, alpha=min(1.9, 70 / max(m, 1)), beta=4)
    z = 1.0 + 0.06 * u
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    im = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if i > 0 and t - ST[i] < 0.25:  # destello en el corte
        a = 1 - (t - ST[i]) / 0.25
        im = cv2.addWeighted(im, 1 - 0.5 * a, np.full_like(im, 255), 0.5 * a, 0)
    return im

def grade(im):
    im = cv2.filter2D(im, -1, sharp_k)
    im = cv2.LUT(im, lut)
    return cv2.multiply(im, vig, scale=1 / 255)

# ---------- HUD ----------
fH = lambda s, w='Black': font(s, w)
def text_layer(txt, size, fill, stroke=8, maxw=1000):
    f = fH(size); lines = R.wrap(txt, f, maxw); lh = int(size * 1.1)
    tw = int(max(f.getlength(l) for l in lines)) + stroke * 2 + 10
    im = Image.new('RGBA', (tw, lh * len(lines) + stroke * 2 + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        d.text(((tw - f.getlength(l)) / 2, stroke + k * lh), l, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    return im

items = P['items']
istart = [T(a) for _, a in items]
iend = istart[1:] + [T(P['fin_kit'])]
def kit_img(t):
    im = Image.new('RGBA', (470, 90 + 62 * len(items)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=(5, 15, 25, 170), outline=(255, 204, 0, 255), width=3)
    d.text((22, 16), P['kit'], font=fH(34), fill=(255, 204, 0, 255))
    for k, (lab, _) in enumerate(items):
        y = 74 + k * 62
        done = t >= iend[k]; cur = istart[k] <= t < iend[k]
        d.rounded_rectangle((22, y, 62, y + 40), 8, outline=(255, 255, 255, 255), width=3, fill=(40, 170, 90, 255) if done else None)
        if done: d.line((30, y + 20, 40, y + 31, 56, y + 8), fill=(255, 255, 255, 255), width=5)
        d.text((80, y + 2), lab, font=fH(32, 'ExtraBold'), fill=(255, 204, 0, 255) if cur else ((255, 255, 255, 255) if done else (170, 180, 190, 255)))
    return im
kit_cache = {}
def kit_layer(t):
    key = tuple((t >= e, s <= t < e) for s, e in zip(istart, iend))
    if key not in kit_cache: kit_cache[key] = rgba_to_layers(kit_img(t))
    return kit_cache[key]

def radar_layer(t, label):
    s = 230; im = Image.new('RGBA', (s, s + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s // 2; r = c - 6
    d.ellipse((6, 6, s - 6, s - 6), fill=(0, 40, 20, 200), outline=(60, 220, 110, 255), width=4)
    for k in (0.33, 0.66):
        rr = r * k; d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(60, 220, 110, 140), width=2)
    d.line((c, 10, c, s - 10), fill=(60, 220, 110, 110), width=1); d.line((10, c, s - 10, c), fill=(60, 220, 110, 110), width=1)
    a = t * 2.2
    for k in range(18):
        aa = a - k * 0.05
        d.line((c, c, c + r * math.cos(aa), c + r * math.sin(aa)), fill=(60, 220, 110, int(200 * (1 - k / 18))), width=4)
    bx, by = c + r * 0.55 * math.cos(1.0), c + r * 0.55 * math.sin(1.0)
    if (a % (2 * math.pi)) - 1.0 < 1.2 and (a % (2 * math.pi)) > 1.0:
        d.ellipse((bx - 9, by - 9, bx + 9, by + 9), fill=(255, 60, 60, 255))
    tw = fH(26).getlength(label); d.text(((s - tw) / 2, s + 6), label, font=fH(26), fill=(60, 220, 110, 255))
    return rgba_to_layers(im)

kws = [(T(a), rgba_to_layers(text_layer(txt, 112, COL.get(c, (255, 255, 255)), 10))) for a, txt, c in P['keywords']]
sub_f = font(56)
groups = R.groups(G.words)
subs = [(G.times[g[0]][0], G.times[g[-1]][1] + 0.15,
         rgba_to_layers(text_layer(' '.join(G.words[j] for j in g).upper(), 56, (255, 255, 255), 6, 940))) for g in groups]

def pop(x):
    x = min(1, max(0, x)); return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1

def blend_scaled(fr, lay, cx, cy, sc):
    pre, inv = lay
    if sc <= 0.02: return
    if abs(sc - 1) > 0.02:
        w2, h2 = max(1, int(pre.shape[1] * sc)), max(1, int(pre.shape[0] * sc))
        pre = cv2.resize(pre, (w2, h2)); inv = cv2.resize(inv, (w2, h2))
    x0 = int(cx - pre.shape[1] / 2); y0 = int(cy - pre.shape[0] / 2)
    blend(fr, (pre, inv), max(0, x0), max(0, y0))

# ---------- audio ----------
sr = 44100; n = int(TOTAL * sr); tt = np.arange(n) / sr
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * tt)
dr = (np.sin(2 * np.pi * 49 * tt) * 0.5 + np.sin(2 * np.pi * 73.4 * tt) * 0.3 + np.sin(2 * np.pi * 98 * tt) * 0.15) * lfo
nz = np.convolve(np.random.default_rng(2).standard_normal(n), np.ones(80) / 80, 'same') * 0.7
mix = (dr + nz) * 0.16
def add(t0, sig, g=1.0):
    i0 = int(t0 * sr); L = min(len(sig), n - i0)
    if L > 0 and i0 >= 0: mix[i0:i0 + L] += sig[:L] * g
q = np.arange(int(1.2 * sr)) / sr
ping = np.sin(2 * np.pi * 1180 * q) * np.exp(-q * 3.2) * 0.25 + np.sin(2 * np.pi * 1180 * (q - 0.35)) * np.exp(-np.clip(q - 0.35, 0, None) * 4) * (q > 0.35) * 0.08
q2 = np.arange(int(0.9 * sr)) / sr
boom = (np.sin(2 * np.pi * (52 - 22 * q2) * q2) + np.random.default_rng(1).standard_normal(len(q2)) * 0.4) * np.exp(-q2 * 4)
whoosh = np.random.default_rng(3).standard_normal(int(0.4 * sr)) * np.hanning(int(0.4 * sr)) * 0.12
hit = np.sin(2 * np.pi * 90 * q2[:int(0.4 * sr)]) * np.exp(-q2[:int(0.4 * sr)] * 9) * 0.6
for k in range(1, N): add(ST[k] - 0.15, whoosh)
for t0, _ in kws: add(t0, hit)
for s in istart: add(s, ping)
for a in P.get('booms', []): add(T(a), boom, 0.8)
fade = np.minimum(1, np.minimum(tt / 1.0, (TOTAL - tt) / 1.0)); mix *= fade
import soundfile as sfw
base = os.path.splitext(OUT)[0]; sfw.write(base + '_fx.wav', np.stack([mix, mix], 1).astype(np.float32), sr)

ONLY = os.environ.get('ONLY')
tmp = base + '_tmp.mp4'
ff = None if ONLY else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', WAV, '-i', base + '_fx.wav', '-filter_complex',
                       f'[1:a]adelay={int(G.delay * 1000)}:all=1,apad[v];[v][2:a]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]',
                       '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
frames = [float(x) * FPS for x in ONLY.split(',')] if ONLY else range(int(TOTAL * FPS))
shake_t = [T(a) for a in P.get('booms', [])]
for fi in frames:
    t = fi / FPS
    fr = grade(clip_frame(t))
    sh = 0
    for b in shake_t:
        if 0 <= t - b < 0.4: sh = (1 - (t - b) / 0.4) * 18
    if sh:
        M = np.float32([[1, 0, math.sin(t * 60) * sh], [0, 1, math.cos(t * 47) * sh]]); fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if t > 0.4:
        blend(fr, kit_layer(t), 30, 120)
        blend(fr, radar_layer(t, P.get('radar', 'RADAR')), W - 270, 110)
    act = [(t0, lay) for t0, lay in kws if t0 <= t < t0 + 1.9]
    if act:
        t0, lay = act[-1]; blend_scaled(fr, lay, W / 2, 980, pop((t - t0) / 0.25))
    for s0, e0, lay in subs:
        if s0 <= t < e0 + 0.2:
            blend_scaled(fr, lay, W / 2, 1180, 1.0); break
    if ONLY:
        cv2.imwrite(f'/tmp/hd_{t:.1f}.png', fr); continue
    if fi == int(1.2 * FPS): cv2.imwrite(THUMB, fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
    ff.stdin.write(fr.tobytes())
if ff:
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(tmp, OUT); print('OK', OUT)
