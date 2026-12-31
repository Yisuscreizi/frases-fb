# sobre.py CARPETA FONDO.mp4 [params.json]  -> CARPETA/video.mp4 + portada.jpg
# Pone encima del video 3D (render de la PC): título, medidor, letreros, subtítulo chico arriba
# y subtítulos grandes estilo viral (palabra clave en cajita blanca). Audio: voz limpia + whooshes suaves.
import json, sys, math, os, subprocess
import numpy as np, cairocffi as cairo, cv2
from collections import namedtuple
_TE = namedtuple('TE', 'x_bearing y_bearing width height x_advance y_advance')
_orig = cairo.Context.text_extents
cairo.Context.text_extents = lambda self, s: _TE(*_orig(self, s))
D, FONDO = sys.argv[1], sys.argv[2]
PAR = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
ONLY = os.environ.get('ONLY')
W, H, FPS = 1080, 1920, 30
G = json.load(open(f'{D}/guion.json', encoding='utf8')); TM = json.load(open(f'{D}/out/tiempos.json', encoding='utf8'))
E = json.load(open(f'{D}/escena.json', encoding='utf8'))
FR = {f['id']: f for f in TM['frases']}
_fin = max(p['t1'] for f in TM['frases'] for p in f['palabras'])
DUR = max(min(TM['duracion'], _fin + 1.2) + 0.6, 61.5)
FB, FX = 'FigB', 'FigX'
def T(fid, word=None, k=1):
    f = FR[fid]
    if word is None: return f['t0']
    n = 0
    for p in f['palabras']:
        if p['w'].lower().strip('¿?¡!.,:;*').startswith(word.lower()):
            n += 1
            if n == k: return p['t0']
    return f['t0']
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
YEL = hexc('#ffd23f')
ALT = PAR.get('alt')
TXT = sorted([(T(fid, w) if w else T(fid), v) for fid, w, v in E.get('textos', [])])
KF = sorted([(T(fid, w) if w else T(fid), v) for fid, w, v in E['claves']]) if E.get('claves') else [(0, 0)]
def valor(t):
    if ALT:
        i = min(len(ALT) - 1, max(0, int(t * FPS))); return ALT[i]
    if t <= KF[0][0]: return KF[0][1]
    for (a, va), (b, vb) in zip(KF, KF[1:]):
        if t < b:
            s = max(a, b - 2.2)
            return va if t < s else va + (vb - va) * ease((t - s) / (b - s))
    return KF[-1][1]
def fmt(v):
    u = E['unidad']
    if E.get('km') and v >= 100000: return f'{v/1000:,.0f} km'
    return ('-' if E.get('negativo') and round(v) != 0 else '') + f'{int(round(v)):,}' + u
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()
def stroke_text(c, s, x, y, size, col, font=FX, sw=10, align='c', a=1.0):
    c.select_font_face(font, 0, 1); c.set_font_size(size); e = c.text_extents(s)
    xx = x - e.width / 2 - e.x_bearing if align == 'c' else x
    c.new_path(); c.move_to(xx, y); c.text_path(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(0, 0, 0, a); c.set_line_width(sw); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.fill(); c.new_path()
    return e
def bloques():
    out = []
    for f in TM['frases']:
        cur = []
        for p in f['palabras']:
            cur.append(p)
            if len(cur) >= 3 or p['w'][-1:] in ',.?:;!':
                out.append(cur); cur = []
        if cur: out.append(cur)
    return out
BL = bloques()
def bloque_en(t):
    for i, b in enumerate(BL):
        nxt = BL[i + 1][0]['t0'] if i + 1 < len(BL) else 1e9
        if b[0]['t0'] - 0.05 <= t < min(nxt, b[-1]['t1'] + 0.6): return b
    return None
def limpio(w): return w.replace('*', '')

def overlay(c, t):
    v = valor(t)
    # viñeta suave para que resalte el texto
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, .35); g.add_color_stop_rgba(.22, 0, 0, 0, 0)
    g.add_color_stop_rgba(.7, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, .35)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    # medidor (arriba derecha, estilo vidrio)
    mx, my, mw, mh = 600, 470, 440, 150
    rr(c, mx, my, mw, mh, 22); c.set_source_rgba(0, 0, 0, .55); c.fill()
    rr(c, mx, my, mw, mh, 22); c.set_source_rgba(1, 1, 1, .25); c.set_line_width(2); c.stroke()
    c.rectangle(mx + 18, my + 22, 8, mh - 44); c.set_source_rgb(*YEL); c.fill()
    s_ = fmt(v)
    if TXT:
        s_ = TXT[0][1]
        for tt_, vv in TXT:
            if t >= tt_: s_ = vv
    c.select_font_face(FX, 0, 1); c.set_font_size(66); e = c.text_extents(s_)
    sz = 66 if e.width < mw - 70 else 66 * (mw - 70) / e.width
    c.set_font_size(sz); e = c.text_extents(s_)
    c.move_to(mx + 40, my + 88); c.text_path(s_); c.set_source_rgb(*YEL); c.fill(); c.new_path()
    c.select_font_face(FB, 0, 1); c.set_font_size(28); c.move_to(mx + 42, my + 126); c.set_source_rgba(1, 1, 1, .9); c.show_text(E['medidor']); c.new_path()
    # letreros de zona
    for fid, w, txt, col in E.get('zonas', []):
        z0 = T(fid, w)
        if z0 <= t < z0 + 2.4:
            k_ = t - z0; s2 = 1.3 - .3 * ease(k_ / .22); a_ = 1 if k_ < 2.0 else 1 - (k_ - 2.0) / .4
            c.save(); c.translate(540, 1000); c.scale(s2, s2)
            c.select_font_face(FX, 0, 1); c.set_font_size(84); e = c.text_extents(txt)
            if e.width > 880: c.set_font_size(84 * 880 / e.width); e = c.text_extents(txt)
            rr(c, -e.width / 2 - 36, -92, e.width + 72, 126, 20); c.set_source_rgba(*hexc(col), .92 * a_); c.fill()
            c.move_to(-e.width / 2 - e.x_bearing, 0); c.text_path(txt); c.set_source_rgba(1, 1, 1, a_); c.fill(); c.new_path(); c.restore()
    # título al inicio
    t1 = T(G['frases'][1]['id'])
    if t < t1:
        a = ease(t / .35); s3 = 0.8 + 0.2 * a
        c.select_font_face(FX, 0, 1); c.set_font_size(96)
        wmax = max(c.text_extents(l).width for l in E['titulo']); fs_ = 96 * min(1.0, 960 / wmax)
        for k, line in enumerate(E['titulo']):
            stroke_text(c, line, 540, 820 + k * 120, fs_ * s3, YEL if k == len(E['titulo']) - 1 else (1, 1, 1), sw=16, a=a)
    # subtítulo chico arriba (frase actual, cajita negra)
    fa = None
    for f in TM['frases']:
        if f['t0'] - .1 <= t: fa = f
    if fa and t < fa['t1'] + .4:
        ws = [limpio(p['w']) for p in fa['palabras']]; lines = []; cur = ''
        c.select_font_face(FB, 0, 0); c.set_font_size(36)
        for w in ws:
            if c.text_extents(cur + ' ' + w).width > 800 and cur: lines.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        lines.append(cur); lines = lines[:3]
        for k, ln in enumerate(lines):
            e = c.text_extents(ln); y_ = 300 + k * 50
            c.rectangle(540 - e.width / 2 - 12, y_ - 37, e.width + 24, 49); c.set_source_rgba(0, 0, 0, .72); c.fill()
            c.move_to(540 - e.width / 2 - e.x_bearing, y_); c.set_source_rgb(1, 1, 1); c.show_text(ln); c.new_path()
    # subtítulos grandes (palabra clave en cajita blanca)
    b = bloque_en(t)
    if b and t >= T(G['frases'][1]['id']) - 0.05:
        size = 92; c.select_font_face(FX, 0, 1); c.set_font_size(size)
        words = [limpio(p['w']) for p in b]
        sp = c.text_extents(' ').x_advance * 1.1
        widths = [c.text_extents(w).x_advance for w in words]
        tot = sum(widths) + sp * (len(words) - 1)
        if tot > 960:
            size = size * 960 / tot; c.set_font_size(size)
            sp = c.text_extents(' ').x_advance * 1.1; widths = [c.text_extents(w).x_advance for w in words]; tot = sum(widths) + sp * (len(words) - 1)
        x = 540 - tot / 2; yb = E.get('cap_y', 1330)
        for p, w, ww in zip(b, words, widths):
            if t >= p['t0']:
                pop = 1 + .12 * (1 - ease((t - p['t0']) / .12))
                c.save(); c.translate(x + ww / 2, yb); c.scale(pop, pop)
                if p['clave']:
                    rr(c, -ww / 2 - 14, -size * .86, ww + 28, size * 1.12, 14); c.set_source_rgb(1, 1, 1); c.fill()
                    c.move_to(-ww / 2, 0); c.text_path(w); c.set_source_rgb(0, 0, 0); c.fill(); c.new_path()
                else:
                    c.move_to(-ww / 2, 0); c.text_path(w)
                    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(0, 0, 0); c.set_line_width(13); c.stroke_preserve()
                    c.set_source_rgb(1, 1, 1); c.fill(); c.new_path()
                c.restore()
            x += ww + sp

# ---- capa 8: posproceso de cine (bloom, aberración cromática, viñeta, grano) ----
REALP = E.get('real', False)
_yy, _xx = np.mgrid[0:H, 0:W]
_vig = (1 - 0.22 * (((_xx - W / 2) / (H / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) ** 1.5).clip(0.7, 1).astype(np.float32)[..., None]
_rng = np.random.default_rng(7)
def post_real(bg):
    f = bg.astype(np.float32)
    small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip(small - 225, 0, None)
    bloom = cv2.GaussianBlur(hi, (0, 0), 9) * 0.8 + cv2.GaussianBlur(hi, (0, 0), 25) * 0.5
    f += cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR)
    # aberración cromática leve (rojo y azul se separan en los bordes)
    M1 = np.float32([[1.003, 0, -W * 0.0015], [0, 1.003, -H * 0.0015]]); M2 = np.float32([[0.997, 0, W * 0.0015], [0, 0.997, H * 0.0015]])
    f[..., 0] = cv2.warpAffine(f[..., 0], M1, (W, H), borderMode=cv2.BORDER_REFLECT)
    f[..., 2] = cv2.warpAffine(f[..., 2], M2, (W, H), borderMode=cv2.BORDER_REFLECT)
    # contraste tipo película
    f = 255 * (1 / (1 + np.exp(-(f / 255 - 0.5) * 3.6)) - 0.142) / 0.716
    f *= _vig
    f += _rng.normal(0, 3.0, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    return np.clip(f, 0, 255).astype(np.uint8)

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
def componer(bg_rgb, t):
    if REALP: bg_rgb = post_real(bg_rgb)
    buf[:, :, 0] = bg_rgb[:, :, 2]; buf[:, :, 1] = bg_rgb[:, :, 1]; buf[:, :, 2] = bg_rgb[:, :, 0]; buf[:, :, 3] = 255
    surf.mark_dirty(); c = cairo.Context(surf); overlay(c, t); surf.flush()
    return buf[:, :, :3].copy()  # BGR

def lector():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', FONDO, '-vf', f'scale={W}:{H},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    while True:
        raw = p.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        last = np.frombuffer(raw, np.uint8).reshape(H, W, 3); yield last
    while True: yield last

if ONLY:
    ts = [float(x) for x in ONLY.split(',')]
    for tt in ts:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tt), '-i', FONDO, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        bg = np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3) if len(r.stdout) == W * H * 3 else np.full((H, W, 3), 90, np.uint8)
        cv2.imwrite(f'/tmp/sb_{tt}.jpg', componer(bg, tt), [cv2.IMWRITE_JPEG_QUALITY, 90])
    sys.exit()

# ---- audio ----
SR = 48000; N = int(DUR * SR)
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/out/voz.wav', '-af', 'highpass=f=80,afftdn=nf=-30,lowpass=f=11000,loudnorm=I=-15:TP=-1.5', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
vz = np.frombuffer(r.stdout, np.float32); mix = np.zeros(N, np.float32); mix[:min(N, len(vz))] += vz[:N]
rng = np.random.default_rng(1); tt = np.arange(N) / SR
mix += ((np.sin(2 * np.pi * 55 * tt) * .02 + np.sin(2 * np.pi * 82.4 * tt) * .012) * .35).astype(np.float32)
def add(at, snd):
    i = int(at * SR); j = min(N, i + len(snd))
    if 0 <= i < N: mix[i:j] += snd[:j - i]
def whoosh(d=.6):
    n = int(d * SR); x = rng.normal(0, 1, n).astype(np.float32); env = np.sin(np.linspace(0, np.pi, n)) ** 2
    x = np.convolve(x, np.ones(160) / 160, 'same'); return x * env * .045
for f in TM['frases'][1:]: add(f['t0'] - .35, whoosh())
mix = np.clip(mix, -1, 1)
aud = f'{D}/tmp_aud.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', aud], input=mix.tobytes(), check=True)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', aud,
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                        '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{D}/video.mp4'], stdin=subprocess.PIPE)
src = lector()
for i in range(int(DUR * FPS)):
    t = i / FPS; fr = componer(next(src), t); enc.stdin.write(fr.tobytes())
    if abs(t - E.get('portada', 3.0)) < 1 / FPS / 2: cv2.imwrite(f'{D}/portada.jpg', fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
enc.stdin.close(); enc.wait(); print('OK', D)
