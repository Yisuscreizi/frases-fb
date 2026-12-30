# medidor.py carpeta  -> carpeta/video.mp4 + portada.jpg
# carpeta: guion.json, out/tiempos.json, out/voz.wav, escena.json
import json, sys, math, os, subprocess, random, glob
import numpy as np, cairocffi as cairo, cv2
from collections import namedtuple
_TE=namedtuple('TE','x_bearing y_bearing width height x_advance y_advance')
_orig=cairo.Context.text_extents
cairo.Context.text_extents=lambda self,s: _TE(*_orig(self,s))
D = sys.argv[1]; ONLY = os.environ.get('ONLY')
W, H, FPS = 1080, 1920, 30
G = json.load(open(f'{D}/guion.json', encoding='utf8')); TM = json.load(open(f'{D}/out/tiempos.json', encoding='utf8'))
E = json.load(open(f'{D}/escena.json', encoding='utf8'))
FR = {f['id']: f for f in TM['frases']}
DUR = max(TM['duracion'] + 0.6, 61.5)
KIT = os.path.dirname(os.path.abspath(__file__)); SPR = f'{KIT}/spr'
FONT = 'DejaVu Sans'
def T(fid, word=None, k=1):
    f = FR[fid]
    if word is None: return f['t0']
    n = 0
    for p in f['palabras']:
        if p['w'].lower().strip('¿?¡!.,:;') .startswith(word.lower()):
            n += 1
            if n == k: return p['t0']
    return f['t0']
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, p): return a + (b - a) * p
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
# ---- valor del medidor en el tiempo ----
KF = [(T(fid, w) if w else T(fid), v) for fid, w, v in E['claves']]
KF.sort()
def valor(t):
    if t <= KF[0][0]: return KF[0][1]
    for (t0, v0), (t1, v1) in zip(KF, KF[1:]):
        if t < t1:
            # transición de 1.6 s al llegar a la clave
            s = max(t0, t1 - 1.8); p = ease((t - s) / (t1 - s)) if t > s else 0
            return lerp(v0, v1, p)
    return KF[-1][1]
K = E.get('escala', 2000); BASE = E.get('base', 20); SIGNO = 1 if E['modo'] == 'baja' else -1
def pos(v): return K * math.log10(1 + max(v, 0) / BASE)
# ---- colores de fondo por valor ----
CS = [(v, hexc(a), hexc(b)) for v, a, b in E['colores']]
def colores(v):
    for (v0, a0, b0), (v1, a1, b1) in zip(CS, CS[1:]):
        if v <= v1:
            p = (pos(v) - pos(v0)) / max(1e-6, pos(v1) - pos(v0)); p = min(1, max(0, p))
            return tuple(lerp(a0[i], a1[i], p) for i in range(3)), tuple(lerp(b0[i], b1[i], p) for i in range(3))
    return CS[-1][1], CS[-1][2]
# ---- sprites ----
cache = {}
def sprite(name):
    if name not in cache:
        fs = sorted(glob.glob(f'{KIT}/spr2/{name}/{name}_*.png')) or sorted(glob.glob(f'{SPR}/{name}/{name}_*.png')); cache[name] = [cairo.ImageSurface.create_from_png(f) for f in fs]
    return cache[name]
def draw_sprite(c, name, x, y, size, t, flip=False, a=1.0, rot=0):
    fr = sprite(name); s = fr[int(t * 12) % len(fr)]
    sc = size / s.get_width()
    c.save(); c.translate(x, y); c.rotate(rot)
    if flip: c.scale(-1, 1)
    c.scale(sc, sc); c.set_source_surface(s, -s.get_width() / 2, -s.get_height() / 2); c.paint_with_alpha(a); c.restore()
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def text(c, s, x, y, size, col=(1, 1, 1), bold=True, align='c', stroke=0, scol=(0, 0, 0)):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e = c.text_extents(s); xx = x - e.width / 2 - e.x_bearing if align == 'c' else (x if align == 'l' else x - e.width)
    c.move_to(xx, y)
    if stroke:
        c.text_path(s); c.set_source_rgb(*scol); c.set_line_width(stroke); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
    else: c.set_source_rgb(*col); c.show_text(s)
    return e
def fmt(v): return ('-' if E.get('negativo') and round(v) != 0 else '') + f'{int(round(v)):,}'

def d_sol(c, x, y, sz, t, o):
    r = sz / 2
    for k in range(16):
        a = k * math.pi / 8 + t * .3; c.move_to(x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05); c.line_to(x + math.cos(a + .1) * r * 1.4, y + math.sin(a + .1) * r * 1.4); c.line_to(x + math.cos(a - .1) * r * 1.4, y + math.sin(a - .1) * r * 1.4); c.close_path(); c.set_source_rgba(1, .75, .1, .8); c.fill()
    g = cairo.RadialGradient(x, y, r * .1, x, y, r); g.add_color_stop_rgb(0, 1, 1, .7); g.add_color_stop_rgb(1, 1, .55, .05); c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
def d_llama(c, x, y, sz, t, o):
    for k, (col, f) in enumerate((((1, .3, .05), 1), ((1, .65, .1), .7), ((1, .95, .5), .4))):
        h = sz * f * (1 + .08 * math.sin(t * 9 + k)); w = sz * .45 * f
        c.move_to(x, y + sz * .4); c.curve_to(x - w, y + sz * .4, x - w * .8, y - h * .3, x, y - h * .6); c.curve_to(x + w * .8, y - h * .3, x + w, y + sz * .4, x, y + sz * .4); c.set_source_rgb(*col); c.fill()
def d_rayo(c, x, y, sz, t, o):
    on = (int(t * 6) % 5) != 0; s = sz / 100
    pts = [(0, -50), (-18, 0), (2, 0), (-12, 50), (24, -10), (4, -10), (16, -50)]
    c.move_to(x + pts[0][0] * s, y + pts[0][1] * s)
    for px, py in pts[1:]: c.line_to(x + px * s, y + py * s)
    c.close_path(); c.set_source_rgba(1, 1, .4, 1 if on else .5); c.fill_preserve(); c.set_source_rgba(1, 1, 1, .6); c.set_line_width(4); c.stroke()
def d_hielo(c, x, y, sz, t, o):
    w = sz * .5; c.save(); c.translate(x, y); c.rotate(.2 * math.sin(t * .5))
    rr(c, -w, -w, 2 * w, 2 * w, w * .25); c.set_source_rgba(.75, .92, 1, .85); c.fill(); rr(c, -w * .7, -w * .7, w * .6, w * .5, w * .15); c.set_source_rgba(1, 1, 1, .7); c.fill(); c.restore()
def d_planeta(c, x, y, sz, t, o):
    r = sz / 2; col = hexc(o.get('color', '#c1440e')); g = cairo.RadialGradient(x - r * .3, y - r * .3, r * .1, x, y, r)
    g.add_color_stop_rgb(0, min(1, col[0] + .3), min(1, col[1] + .3), min(1, col[2] + .3)); g.add_color_stop_rgb(1, col[0] * .5, col[1] * .5, col[2] * .5)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    if o.get('tierra'):
        random.seed(5)
        for k in range(7): c.arc(x + (random.random() - .5) * r * 1.2, y + (random.random() - .5) * r * 1.2, r * (.15 + random.random() * .2), 0, 2 * math.pi); c.set_source_rgba(.2, .65, .3, .8); c.fill()
def d_texto(c, x, y, sz, t, o):
    text(c, o['texto'], x, y, sz, hexc(o.get('color', '#ffffff')), stroke=10)
def d_flor(c, x, y, sz, t, o):
    for k in range(6): a = k * math.pi / 3; c.arc(x + math.cos(a) * sz * .25, y + math.sin(a) * sz * .25, sz * .18, 0, 2 * math.pi); c.set_source_rgb(.95, .3, .5); c.fill()
    c.arc(x, y, sz * .14, 0, 2 * math.pi); c.set_source_rgb(1, .85, .2); c.fill()
def d_capa(c, x, y, sz, t, o):
    pass
def d_disco(c, x, y, sz, t, o):
    g = cairo.RadialGradient(x, y, 4, x, y, sz / 2); g.add_color_stop_rgb(0, 1, .95, .6); g.add_color_stop_rgb(.6, .95, .7, .2); g.add_color_stop_rgb(1, .7, .45, .1)
    c.set_source(g); c.arc(x, y, sz / 2, 0, 2 * math.pi); c.fill(); c.arc(x, y, sz * .08, 0, 2 * math.pi); c.set_source_rgb(.3, .2, .05); c.fill()
DIB = dict(sol=d_sol, llama=d_llama, rayo=d_rayo, hielo=d_hielo, planeta=d_planeta, texto=d_texto, flor=d_flor, disco=d_disco)
# ---- objetos ----
OBJ = E['objetos']   # {sprite|dibujo, v, x, size, etiqueta}
random.seed(3)
PART = [(random.random(), random.random(), random.random()) for _ in range(140)]
# ---- palabras / subtítulos ----
PAL = [(p, f['id']) for f in TM['frases'] for p in f['palabras']]
def bloques():
    out = []
    for f in TM['frases']:
        ps = f['palabras']; cur = []
        for p in ps:
            cur.append(p)
            if len(cur) >= 3 or p['w'][-1:] in ',.?:;!':
                out.append(cur); cur = []
        if cur: out.append(cur)
    return out
BL = bloques()
def bloque_en(t):
    for i, b in enumerate(BL):
        nxt = BL[i + 1][0]['t0'] if i + 1 < len(BL) else 1e9
        if b[0]['t0'] - 0.05 <= t < nxt: return b
    return None
YEL = hexc('#ffd23f')
def frame(t):
    v = valor(t); top, bot = colores(v)
    img = np.zeros((H, W, 3), np.float32); g = np.linspace(0, 1, H)[:, None]
    for i in range(3): img[:, :, i] = (top[i] * (1 - g) + bot[i] * g)
    arr = (img[:, :, ::-1] * 255).astype(np.uint8)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    # fondo
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data()); buf[:, :, :3] = arr; buf[:, :, 3] = 255; surf.mark_dirty()
    cy = pos(v)  # mundo y en el centro de pantalla (ancla en y=960)
    def scr(vv): return 960 + SIGNO * (pos(vv) - cy)
    mode = E['modo']
    # superficie / suelo
    if mode == 'baja' and not E.get('decor'):
        ys = scr(0)
        if ys > -200:
            c.rectangle(0, 0, W, ys); c.set_source_rgb(*hexc('#8fd3ff')); c.fill()
            for k in range(14):
                xx = (k * 90 + t * 40) % (W + 90) - 45; c.arc(xx, ys, 50, 0, math.pi); c.set_source_rgba(1, 1, 1, .25); c.fill()
        # rayos de sol cerca de la superficie
        alpha = max(0, 1 - v / 250) * .22
        if alpha > 0:
            for k in range(7):
                x0 = 80 + k * 160 + 30 * math.sin(t * .7 + k); c.move_to(x0 - 30, max(ys, 0)); c.line_to(x0 + 30, max(ys, 0)); c.line_to(x0 + 160, H); c.line_to(x0 + 40, H); c.close_path(); c.set_source_rgba(1, 1, 1, alpha); c.fill()
        # nieve marina / partículas
        for (a, b, s) in PART:
            yy = (b * H * 3 - (pos(v) * .6) - t * 30 * s) % H; xx = a * W + 10 * math.sin(t + a * 9)
            c.arc(xx, yy, 1.5 + 3 * s, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .25 + .3 * s); c.fill()
        # bioluminiscencia en lo hondo
        if v > 700:
            k_ = min(1, (v - 700) / 800)
            for (a, b, s) in PART[:50]:
                yy = (b * H * 2 - pos(v) * .9) % H; xx = (a * W * 1.7) % W
                pul = .5 + .5 * math.sin(t * 3 + a * 20)
                c.arc(xx, yy, 3 + 4 * s, 0, 2 * math.pi); c.set_source_rgba(.3, 1, .9, .6 * pul * k_); c.fill()
        yb = scr(E.get('fondo', 1e9))
        if yb < H + 300:
            c.move_to(0, yb); 
            for k in range(13): c.line_to(k * 90, yb - 40 * math.sin(k * 1.7) - 30)
            c.line_to(W, yb); c.line_to(W, H + 400); c.line_to(0, H + 400); c.close_path(); c.set_source_rgb(*hexc('#1b1a2e')); c.fill()
    elif E.get('decor') in ('calor', 'frio'):
        for (a, b, s_) in PART[:90]:
            if E['decor'] == 'calor':
                yy = H - ((b * H + t * 120 * (.3 + s_)) % (H + 100)); xx = a * W + 30 * math.sin(t * 2 + a * 10)
                c.arc(xx, yy, 2 + 4 * s_, 0, 2 * math.pi); c.set_source_rgba(1, .6 + .3 * s_, .2, .5 + .4 * s_); c.fill()
            else:
                yy = (b * H + t * 90 * (.3 + s_)) % (H + 100); xx = a * W + 40 * math.sin(t + a * 10)
                c.arc(xx, yy, 2 + 5 * s_, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .5 + .4 * s_); c.fill()
    elif E.get('decor') == 'espacio':
        for (a, b, s_) in PART:
            c.arc(a * W, (b * H + pos(v) * .08) % H, 1 + 2 * s_, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .4 + .6 * s_ * (.7 + .3 * math.sin(t * 3 + a * 50))); c.fill()
    elif E.get('decor') == 'tierra':
        for (a, b, s_) in PART[:70]:
            yy = (b * H * 2 - pos(v) * .7) % H; xx = a * W
            c.arc(xx, yy, 4 + 9 * s_, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, .15); c.fill()
        ys = scr(0)
        if ys > -200:
            c.rectangle(0, 0, W, ys); c.set_source_rgb(*hexc('#8fd3ff')); c.fill(); c.rectangle(0, ys - 30, W, 30); c.set_source_rgb(*hexc('#3a7d3a')); c.fill()
    elif E.get('decor') == 'velocidad':
        sp = 200 + 600 * math.log10(2 + v)
        for k, (a, b, s_) in enumerate(PART[:60]):
            yy = b * H; ln = 80 + 300 * s_ * min(1, math.log10(2 + v) / 3)
            xx = W - ((a * W * 3 + t * sp * (0.5 + s_)) % (W + 600))
            c.move_to(xx, yy); c.line_to(xx + ln, yy); c.set_line_width(2 + 4 * s_); c.set_source_rgba(1, 1, 1, .15 + .35 * s_); c.stroke()
        yg = scr(0)
        if yg < H + 300:
            c.rectangle(0, yg, W, H + 400 - yg); c.set_source_rgb(*hexc('#2f2f38')); c.fill()
    else:
        yg = scr(0)
        if yg < H + 300:
            c.rectangle(0, yg, W, H + 400 - yg); c.set_source_rgb(*hexc('#3a7d3a')); c.fill()
        # nubes / estrellas
        if v < 15000:
            for k, (a, b, s) in enumerate(PART[:18]):
                vv = 1500 + b * 9000; yy = scr(vv); xx = (a * W + t * 15 * (s + .3)) % (W + 300) - 150
                if -100 < yy < H + 100:
                    for d in range(4): c.arc(xx + d * 45, yy - 15 * (d % 2), 45 + 10 * s, 0, 2 * math.pi)
                    c.set_source_rgba(1, 1, 1, .85); c.fill()
        ks = min(1, max(0, (pos(v) - pos(15000)) / (pos(60000) - pos(15000))))
        if ks > 0:
            for (a, b, s) in PART:
                c.arc(a * W, (b * H + pos(v) * .05) % H, 1 + 2 * s, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, ks * (.4 + .6 * s)); c.fill()
    # objetos
    for o in OBJ:
        yy = scr(o['v']) + o.get('dy', 0)
        if -500 < yy < H + 500:
            ap = T(*o['aparece']) if 'aparece' in o else -1
            sz = o['size'] * (ease((t - ap) / .5) if ap >= 0 else 1)
            if sz <= 1: continue
            x = o['x'] + o.get('mx', 0) * math.sin(t * .8); c.new_path()
            if 'sprite' in o: draw_sprite(c, o['sprite'], x, yy, sz, t + o['v'] % 7, o.get('flip', False))
            elif o.get('dibujo') in DIB:
                DIB[o['dibujo']](c, x, yy, sz, t, o)
            elif o.get('dibujo') == 'medusa':
                pul = .85 + .15 * math.sin(t * 3 + o['v']); r_ = sz / 2
                c.save(); c.translate(x, yy + 8 * math.sin(t * 1.5 + o['v'])); c.scale(1, pul)
                c.arc(0, 0, r_, math.pi, 2 * math.pi); c.close_path(); c.set_source_rgba(1, .45, .85, .75); c.fill()
                c.restore(); c.new_path(); c.set_line_width(5)
                for k in range(6):
                    xx = x - r_ * .8 + k * r_ * .32; c.move_to(xx, yy)
                    for j in range(1, 8): c.line_to(xx + 12 * math.sin(t * 2 + j + k), yy + j * r_ * .25)
                    c.set_source_rgba(1, .6, .9, .6); c.stroke()
            elif o.get('dibujo') == 'linterna':
                c.save(); c.translate(x, yy)
                c.scale(1.6, 1); c.arc(0, 0, sz / 3, 0, 2 * math.pi); c.restore(); c.set_source_rgb(.18, .12, .22); c.fill()
                for k in range(5): c.move_to(x + sz * .42, yy - 20 + k * 10); c.line_to(x + sz * .5, yy - 15 + k * 10); c.line_to(x + sz * .42, yy - 10 + k * 10); c.set_source_rgb(1, 1, 1); c.fill()
                c.set_line_width(4); c.move_to(x + sz * .2, yy - sz * .3); c.curve_to(x + sz * .4, yy - sz * .7, x + sz * .6, yy - sz * .6, x + sz * .62, yy - sz * .45); c.set_source_rgb(.3, .25, .35); c.stroke()
                g_ = .6 + .4 * math.sin(t * 4); c.arc(x + sz * .62, yy - sz * .45, 14 + 10 * g_, 0, 2 * math.pi); c.set_source_rgba(.5, 1, .9, .35); c.fill(); c.arc(x + sz * .62, yy - sz * .45, 10, 0, 2 * math.pi); c.set_source_rgb(.7, 1, .95); c.fill()
                c.arc(x + sz * .3, yy - sz * .08, 10, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
            if 'etiqueta' in o and (ap < 0 or t > ap + .3):
                lab = o['etiqueta']; c.select_font_face(FONT, 0, 1); c.set_font_size(40); e = c.text_extents(lab)
                lx = o.get('lx', x) ; ly = yy - sz * o.get('ly', .42)
                rr(c, lx - e.width / 2 - 22, ly - 40, e.width + 44, 62, 10); c.set_source_rgb(*YEL); c.fill()
                text(c, lab, lx, ly + 6, 40, (0.08, 0.08, 0.1))
    # protagonista
    PR = E.get('protagonista')
    if PR:
        px = PR.get('x', 540) + 25 * math.sin(t * .9); py = PR.get('y', 1000) + 18 * math.sin(t * 1.3)
        if E['modo'] == 'baja' and not E.get('decor'):
            for k in range(14):
                ph = (t * .9 + k / 14) % 1; bx = px + 40 * math.sin(k * 2.1 + t) ; by = py - PR['size'] * .25 - ph * 700
                c.arc(bx, by, 6 + 10 * (k % 3) * (1 - ph), 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .5 * (1 - ph)); c.set_line_width(3); c.stroke()
            # luz de faro hacia abajo cuando oscurece
            if v > 300:
                k_ = min(1, (v - 300) / 700); g_ = cairo.LinearGradient(0, py, 0, py + 900); g_.add_color_stop_rgba(0, 1, 1, .85, .35 * k_); g_.add_color_stop_rgba(1, 1, 1, .85, 0)
                c.move_to(px - 40, py + 40); c.line_to(px + 40, py + 40); c.line_to(px + 330, py + 900); c.line_to(px - 330, py + 900); c.close_path(); c.set_source(g_); c.fill()
        draw_sprite(c, PR['sprite'], px, py, PR['size'], t, PR.get('flip', False), rot=PR.get('rot', 0) + .04 * math.sin(t))
    # letreros de zona
    for fid, w, txt, col in E.get('zonas', []):
        z0 = T(fid, w)
        if z0 <= t < z0 + 2.2:
            k_ = (t - z0); sc_ = 1.35 - .35 * ease(k_ / .25); a_ = 1 if k_ < 1.8 else 1 - (k_ - 1.8) / .4
            c.save(); c.translate(540, 760); c.scale(sc_, sc_)
            c.select_font_face(FONT, 0, 1); c.set_font_size(86); e = c.text_extents(txt)
            if e.width > 900: c.set_font_size(86 * 900 / e.width); e = c.text_extents(txt)
            rr(c, -e.width / 2 - 34, -88, e.width + 68, 120, 18); c.set_source_rgba(0, 0, 0, .55 * a_); c.fill()
            c.move_to(-e.width / 2 - e.x_bearing, 0); c.text_path(txt); c.set_source_rgba(*hexc(col), a_); c.fill(); c.restore()
    # regla lateral
    c.set_source_rgba(1, 1, 1, .5); c.set_line_width(4); c.move_to(70, 0); c.line_to(70, H); c.stroke()
    for mv in E['marcas']:
        yy = scr(mv)
        if -50 < yy < H + 50:
            c.move_to(55, yy); c.line_to(100, yy); c.set_source_rgba(1, 1, 1, .8); c.stroke(); text(c, fmt(mv) + E['unidad'], 110, yy + 12, 30, (1, 1, 1), align='l')
    # medidor
    mx, my = 660, 560
    rr(c, mx - 10, my - 70, 400, 130, 16); c.set_source_rgba(0, 0, 0, .55); c.fill()
    c.rectangle(mx - 10, my - 70, 10, 130); c.set_source_rgb(1, .25, .25); c.fill()
    c.select_font_face('DejaVu Sans Mono', 0, 1); c.set_font_size(60); s_ = fmt(v) + E['unidad']; e = c.text_extents(s_)
    c.move_to(mx + 190 - e.width / 2, my + 8); c.text_path(s_); c.set_source_rgb(*YEL); c.fill()
    c.set_font_size(26); e = c.text_extents(E['medidor']); c.move_to(mx + 190 - e.width / 2, my + 46); c.set_source_rgb(1, 1, 1); c.show_text(E['medidor'])
    # título al inicio
    t1 = T(G['frases'][1]['id'])
    if t < t1:
        a = ease(t / .4)
        for k, line in enumerate(E['titulo']):
            text(c, line, 540, 760 + k * 110, 80 * a + 1, YEL if k == len(E['titulo']) - 1 else (1, 1, 1), stroke=14)
    # subtítulo chico arriba (frase actual)
    fa = None
    for f in TM['frases']:
        if f['t0'] - .1 <= t: fa = f
    if fa and t < fa['t1'] + .4:
        ws = [p['w'] for p in fa['palabras']]; lines = []; cur = ''
        c.select_font_face(FONT, 0, 0); c.set_font_size(34)
        for w in ws:
            if c.text_extents(cur + ' ' + w).width > 760 and cur: lines.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        lines.append(cur); lines = lines[:3]
        for k, ln in enumerate(lines):
            e = c.text_extents(ln); y_ = 330 + k * 46
            c.rectangle(540 - e.width / 2 - 10, y_ - 34, e.width + 20, 44); c.set_source_rgba(0, 0, 0, .55); c.fill()
            c.move_to(540 - e.width / 2, y_); c.set_source_rgb(1, 1, 1); c.show_text(ln)
    # subtítulos
    b = bloque_en(t)
    if b:
        c.select_font_face(FONT, 0, 1); size = 78
        words = [p['w'].upper() for p in b]; c.set_font_size(size)
        widths = [c.text_extents(w + ' ').x_advance for w in words]; tot = sum(widths); x = 540 - tot / 2
        for p, w, ww in zip(b, words, widths):
            on = t >= p['t0']; s = size * (1.12 if on and t < p['t0'] + .12 else 1)
            col = YEL if p['clave'] else (1, 1, 1)
            if on: text(c, w, x + ww / 2 - 10, E.get('cap_y', 1540), s, col, stroke=12)
            x += ww
    surf.flush()
    return np.ndarray((H, W, 4), np.uint8, surf.get_data())[:, :, :3].copy()
if ONLY:
    for tt in ONLY.split(','):
        cv2.imwrite(f'/tmp/md_{tt}.jpg', frame(float(tt)))
    sys.exit()
# ---- audio: voz + ambiente + whoosh/pop ----
SR = 48000; N = int(DUR * SR)
voz, _ = None, None
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/out/voz.wav', '-af', 'highpass=f=80,afftdn=nf=-30,lowpass=f=11000', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
vz = np.frombuffer(r.stdout, np.float32); mix = np.zeros(N, np.float32); mix[:min(N, len(vz))] += vz[:N]
rng = np.random.default_rng(1); tt = np.arange(N) / SR
amb = (np.sin(2 * np.pi * 55 * tt) * .02 + np.sin(2 * np.pi * 82.4 * tt) * .012)
nz = rng.normal(0, 1, N).astype(np.float32); k = 400; nz = np.convolve(nz, np.ones(k) / k, 'same') * .25
mix += (amb * .4).astype(np.float32)
def add(at, snd):
    i = int(at * SR); j = min(N, i + len(snd))
    if 0 <= i < N: mix[i:j] += snd[:j - i]
def whoosh(d=.6):
    n = int(d * SR); x = rng.normal(0, 1, n).astype(np.float32); env = np.sin(np.linspace(0, np.pi, n)) ** 2
    x = np.convolve(x, np.ones(120) / 120, 'same'); return x * env * .05
def ping():
    n = int(1.2 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 1300 * x) * np.exp(-x * 5) * .05).astype(np.float32)
for f in TM['frases'][1:]: add(f['t0'] - .35, whoosh())
for o in OBJ:
    if 'aparece' in o: add(T(*o['aparece']), ping() if E['modo'] == 'baja' else whoosh(.3) * 1.5)
mix = np.clip(mix, -1, 1)
aud = f'{D}/tmp_aud.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', aud], input=mix.tobytes(), check=True)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', aud,
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', f'{D}/video.mp4'], stdin=subprocess.PIPE)
best = None
for i in range(int(DUR * FPS)):
    fr = frame(i / FPS); p.stdin.write(fr.tobytes())
    if abs(i / FPS - E.get('portada', 3.0)) < 1 / FPS / 2: cv2.imwrite(f'{D}/portada.jpg', fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
p.stdin.close(); p.wait(); print('OK', D)
