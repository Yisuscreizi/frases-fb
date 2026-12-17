"""Motor de CARICATURA 2D (estilo 'Le puso 11 curvas a su carretera').
Dibuja con cairo: cielo, nubes, calle en perspectiva, edificios, monitos (cabeza redonda, cuerpo, piernas de palito),
carruajes, carros, semáforos, explosiones, globos de diálogo, insignias y subtítulos.
Lo usa un guion de escenas (ver semaforo.py como ejemplo)."""
import math, os, sys, subprocess, re
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R
from render import W, H, FPS, font, emoji_img

OUT = (0.08, 0.08, 0.10)
SKIN = (0.96, 0.80, 0.62)


def rgb(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def pop(x):
    x = min(1, max(0, x)); c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ---------- PIL -> cairo ----------
def pil_surface(im):
    a = np.asarray(im.convert('RGBA')).astype(np.uint16)
    al = a[..., 3:4]
    pre = (a[..., :3] * al // 255).astype(np.uint8)
    bgra = np.dstack([pre[..., 2], pre[..., 1], pre[..., 0], a[..., 3].astype(np.uint8)])
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, im.width, im.height)
    st = s.get_stride()
    buf = np.ndarray((im.height, st), np.uint8, s.get_data())
    buf[:, :im.width * 4] = bgra.reshape(im.height, -1)
    s.mark_dirty()
    return s


def paint_img(ctx, surf, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale <= 0.01 or alpha <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(scale, scale)
    ctx.set_source_surface(surf, -surf.get_width() / 2, -surf.get_height() / 2)
    ctx.paint_with_alpha(alpha); ctx.restore()


_tc = {}
def text_surf(txt, size, fill=(255, 255, 255), stroke=8, sc=(0, 0, 0), maxw=980, w='Black'):
    k = (txt, size, fill, stroke, sc, maxw, w)
    if k in _tc: return _tc[k]
    f = font(size, w)
    lines = R.wrap(txt, f, maxw)
    lh = int(size * 1.15)
    tw = int(max(f.getlength(l) for l in lines)) + stroke * 2 + 10
    im = Image.new('RGBA', (tw, lh * len(lines) + stroke * 2 + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text(((tw - f.getlength(l)) / 2, stroke + i * lh), l, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=sc + (255,))
    _tc[k] = pil_surface(im); return _tc[k]


_ec = {}
def emoji_surf(e, size):
    k = (e, size)
    if k not in _ec: _ec[k] = pil_surface(emoji_img(e, size))
    return _ec[k]


# ---------- primitivas ----------
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def fill_stroke(ctx, col, lw=5, line=OUT):
    ctx.set_source_rgb(*col); ctx.fill_preserve()
    ctx.set_source_rgb(*line); ctx.set_line_width(lw); ctx.stroke()


def sky(ctx, top='#5aa9f0', bot='#bfe3ff', horizon=900):
    g = cairo.LinearGradient(0, 0, 0, horizon)
    g.add_color_stop_rgb(0, *rgb(top)); g.add_color_stop_rgb(1, *rgb(bot))
    ctx.rectangle(0, 0, W, horizon + 5); ctx.set_source(g); ctx.fill()


def cloud(ctx, x, y, s=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for dx, dy, r in ((0, 0, 55), (60, -25, 65), (125, 0, 50), (60, 15, 55)):
        ctx.arc(dx, dy, r, 0, 2 * math.pi); ctx.new_sub_path()
    ctx.set_source_rgba(1, 1, 1, a); ctx.fill(); ctx.restore()


def clouds(ctx, t, n=4, y0=180, a=1.0):
    for i in range(n):
        x = ((i * 380 + t * (18 + i * 6)) % (W + 500)) - 250
        cloud(ctx, x, y0 + (i * 97) % 260, 0.8 + 0.25 * (i % 3), a)


def ground(ctx, col='#e9c46a', horizon=900):
    ctx.rectangle(0, horizon, W, H - horizon); ctx.set_source_rgb(*rgb(col)); ctx.fill()


def road(ctx, t, horizon=900, speed=1.0, col='#3d3d46', cx=W / 2, wtop=60, wbot=1500, lines=True):
    ctx.move_to(cx - wtop / 2, horizon); ctx.line_to(cx + wtop / 2, horizon)
    ctx.line_to(cx + wbot / 2, H); ctx.line_to(cx - wbot / 2, H); ctx.close_path()
    ctx.set_source_rgb(*rgb(col)); ctx.fill()
    for side in (-1, 1):  # bordes blancos
        ctx.move_to(cx + side * wtop / 2 * 0.9, horizon); ctx.line_to(cx + side * wbot / 2 * 0.9, H)
        ctx.set_source_rgb(0.95, 0.95, 0.95); ctx.set_line_width(10); ctx.stroke()
    if lines:
        ph = (t * speed) % 1.0
        for k in range(12):
            z0 = (k + ph) / 12; z1 = (k + ph + 0.45) / 12
            y0 = horizon + (H - horizon) * z0 ** 2; y1 = horizon + (H - horizon) * min(1, z1) ** 2
            w0 = 4 + 22 * z0; w1 = 4 + 22 * min(1, z1)
            ctx.move_to(cx - w0 / 2, y0); ctx.line_to(cx + w0 / 2, y0); ctx.line_to(cx + w1 / 2, y1); ctx.line_to(cx - w1 / 2, y1)
            ctx.close_path(); ctx.set_source_rgb(1, 1, 1); ctx.fill()


def building(ctx, x, y, w, h, col, win='#ffe8a3', roof=None, lit=False):
    ctx.rectangle(x, y - h, w, h); fill_stroke(ctx, rgb(col), 5)
    if roof:
        ctx.move_to(x - 10, y - h); ctx.line_to(x + w / 2, y - h - 60); ctx.line_to(x + w + 10, y - h); ctx.close_path()
        fill_stroke(ctx, rgb(roof), 5)
    cols = max(1, int(w // 70))
    for i in range(cols):
        for j in range(int(h // 110)):
            wx = x + 18 + i * (w - 36) / cols; wy = y - h + 25 + j * 110
            ctx.rectangle(wx, wy, (w - 36) / cols - 18, 60)
            fill_stroke(ctx, rgb(win) if lit or (i + j) % 3 else rgb('#6b7b8c'), 3)


def bigben(ctx, x, y, s=1.0, night=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    c = rgb('#c9a46a') if not night else rgb('#6d5a40')
    ctx.rectangle(-55, -620, 110, 620); fill_stroke(ctx, c, 5)
    ctx.rectangle(-70, -760, 140, 150); fill_stroke(ctx, c, 5)
    ctx.arc(0, -685, 52, 0, 2 * math.pi); fill_stroke(ctx, (0.98, 0.96, 0.85), 5)
    ctx.move_to(0, -685); ctx.line_to(0, -720); ctx.move_to(0, -685); ctx.line_to(25, -685)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(-70, -760); ctx.line_to(0, -900); ctx.line_to(70, -760); ctx.close_path(); fill_stroke(ctx, rgb('#3e5a4a'), 5)
    for k in range(5):
        ctx.rectangle(-35, -580 + k * 110, 70, 55); fill_stroke(ctx, rgb('#8a6d43'), 3)
    ctx.restore()


# ---------- monitos ----------
def person(ctx, x, y, s=1.0, body='#2b6cb0', hat=None, mood='normal', talk=False, t=0.0, arm=0.0, face_dir=1, legs='#222', soot=False, seed=0):
    """(x,y)=pies. Cabeza grande redonda, cuerpo cápsula, piernas de palito."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * face_dir, s)
    bob = math.sin(t * 6 + seed) * 4
    # piernas
    ctx.set_source_rgb(*rgb(legs)); ctx.set_line_width(9)
    ctx.move_to(-18, -150 + bob); ctx.line_to(-22, 0); ctx.move_to(18, -150 + bob); ctx.line_to(22, 0); ctx.stroke()
    for sx in (-1, 1):
        ctx.save(); ctx.translate(sx * 22 + 10, 0); ctx.scale(1.6, 0.8); ctx.arc(0, 0, 12, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgb(*OUT); ctx.fill()
    # cuerpo
    rrect(ctx, -55, -330 + bob, 110, 195, 50); fill_stroke(ctx, rgb(body), 6)
    # brazos
    ctx.set_source_rgb(*OUT); ctx.set_line_width(9)
    ctx.move_to(-48, -280 + bob); ctx.line_to(-75, -190 + bob); ctx.stroke()
    a = arm
    ctx.move_to(48, -280 + bob); ctx.line_to(48 + 60 * math.cos(-0.9 - a * 1.6), -280 + bob + 85 * math.sin(1.2 - a * 2.6)); ctx.stroke()
    # cabeza
    hy = -400 + bob
    ctx.arc(0, hy, 78, 0, 2 * math.pi); fill_stroke(ctx, (0.25, 0.22, 0.2) if soot else SKIN, 6)
    blink = (t * 1.3 + seed * 0.37) % 3.2 < 0.12
    ex = 20
    for sx in (-1, 1):
        if mood == 'shock':
            ctx.arc(ex * sx + 8, hy - 8, 15, 0, 2 * math.pi); fill_stroke(ctx, (1, 1, 1), 4)
            ctx.arc(ex * sx + 8, hy - 8, 6, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
        elif blink or mood == 'happy':
            ctx.move_to(ex * sx - 2, hy - 8); ctx.curve_to(ex * sx + 4, hy - 18 if mood == 'happy' else hy - 8, ex * sx + 12, hy - 18 if mood == 'happy' else hy - 8, ex * sx + 18, hy - 8)
            ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.stroke()
        else:
            ctx.arc(ex * sx + 8, hy - 8, 7, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
    # boca
    my = hy + 32
    if mood == 'shock':
        ctx.save(); ctx.translate(12, my); ctx.scale(1, 1.4); ctx.arc(0, 0, 14, 0, 2 * math.pi); ctx.restore(); fill_stroke(ctx, (0.45, 0.1, 0.1), 4)
    elif talk and int(t * 9) % 2 == 0:
        ctx.save(); ctx.translate(12, my); ctx.scale(1.5, 0.9); ctx.arc(0, 0, 12, 0, 2 * math.pi); ctx.restore(); fill_stroke(ctx, (0.45, 0.1, 0.1), 4)
    elif mood == 'happy':
        ctx.arc(12, my - 8, 20, 0.2, math.pi - 0.2); ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.stroke()
    elif mood == 'sad':
        ctx.arc(12, my + 14, 16, math.pi + 0.4, -0.4); ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.stroke()
    else:
        ctx.move_to(0, my); ctx.line_to(24, my); ctx.set_source_rgb(*OUT); ctx.set_line_width(5); ctx.stroke()
    if soot:  # pelos parados y humo
        ctx.set_source_rgb(*OUT); ctx.set_line_width(5)
        for k in range(7):
            ang = -math.pi / 2 + (k - 3) * 0.28
            ctx.move_to(70 * math.cos(ang), hy + 70 * math.sin(ang)); ctx.line_to(105 * math.cos(ang), hy + 105 * math.sin(ang))
        ctx.stroke()
    # sombreros
    if hat == 'top':
        ctx.rectangle(-75, hy - 72, 150, 16); fill_stroke(ctx, (0.12, 0.12, 0.14), 4)
        ctx.rectangle(-48, hy - 175, 96, 106); fill_stroke(ctx, (0.12, 0.12, 0.14), 4)
        ctx.rectangle(-48, hy - 95, 96, 16); ctx.set_source_rgb(0.6, 0.1, 0.1); ctx.fill()
    elif hat == 'police' and not soot:
        ctx.move_to(-72, hy - 45); ctx.curve_to(-70, hy - 190, 70, hy - 190, 72, hy - 45); ctx.close_path(); fill_stroke(ctx, rgb('#1c2a4a'), 5)
        ctx.arc(0, hy - 175, 12, 0, 2 * math.pi); fill_stroke(ctx, rgb('#c9c9c9'), 3)
        ctx.arc(0, hy - 95, 16, 0, 2 * math.pi); fill_stroke(ctx, rgb('#f2c94c'), 3)
    elif hat == 'cap':
        ctx.arc(0, hy - 40, 74, math.pi, 2 * math.pi); fill_stroke(ctx, rgb('#1c2a4a'), 5)
        rrect(ctx, -10, hy - 52, 110, 20, 10); fill_stroke(ctx, (0.1, 0.1, 0.12), 4)
        ctx.arc(0, hy - 80, 13, 0, 2 * math.pi); fill_stroke(ctx, rgb('#f2c94c'), 3)
    elif hat == 'hard':
        ctx.arc(0, hy - 30, 82, math.pi, 2 * math.pi); fill_stroke(ctx, rgb('#f2c94c'), 5)
        rrect(ctx, -95, hy - 38, 190, 18, 9); fill_stroke(ctx, rgb('#f2c94c'), 4)
    elif hat == 'glasses':
        for sx in (-1, 1):
            ctx.arc(ex * sx + 8, hy - 8, 19, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.set_line_width(4); ctx.stroke()
        ctx.arc(0, hy - 40, 76, math.pi * 1.05, math.pi * 1.95); ctx.set_source_rgb(0.4, 0.3, 0.2); ctx.set_line_width(22); ctx.stroke()
    ctx.restore()


# ---------- vehículos ----------
def wheel(ctx, x, y, r, t, spokes=True):
    ctx.arc(x, y, r, 0, 2 * math.pi); fill_stroke(ctx, (0.15, 0.15, 0.17), 5)
    ctx.arc(x, y, r * 0.55, 0, 2 * math.pi); fill_stroke(ctx, (0.75, 0.75, 0.78), 4)
    if spokes:
        ctx.set_source_rgb(*OUT); ctx.set_line_width(3)
        for k in range(6):
            a = t * 8 + k * math.pi / 3
            ctx.move_to(x, y); ctx.line_to(x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a))
        ctx.stroke()


def carriage(ctx, x, y, s, t, col='#7a2e2e', dirx=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * dirx, s)
    # caballo
    leg = math.sin(t * 14) * 18
    ctx.set_source_rgb(*rgb('#6b4226')); ctx.set_line_width(12)
    for lx, ph in ((150, 1), (175, -1), (230, -1), (255, 1)):
        ctx.move_to(lx, -110); ctx.line_to(lx + ph * leg, -10); ctx.stroke()
    ctx.save(); ctx.translate(200, -140); ctx.scale(1.6, 0.8); ctx.arc(0, 0, 55, 0, 2 * math.pi); ctx.restore(); fill_stroke(ctx, rgb('#8b5a2b'), 5)
    ctx.move_to(265, -160); ctx.line_to(300, -240); ctx.line_to(335, -225); ctx.line_to(300, -150); ctx.close_path(); fill_stroke(ctx, rgb('#8b5a2b'), 5)
    ctx.arc(318, -238, 6, 0, 2 * math.pi); ctx.set_source_rgb(*OUT); ctx.fill()
    # carruaje
    rrect(ctx, -170, -270, 250, 190, 30); fill_stroke(ctx, rgb(col), 6)
    rrect(ctx, -130, -240, 80, 70, 10); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(6); ctx.move_to(80, -140); ctx.line_to(150, -140); ctx.stroke()
    wheel(ctx, -120, -60, 60, t * dirx); wheel(ctx, 40, -60, 60, t * dirx)
    ctx.restore()


def oldcar(ctx, x, y, s, t, dirx=1, col='#1d1d22'):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * dirx, s)
    rrect(ctx, -200, -170, 400, 90, 20); fill_stroke(ctx, rgb(col), 6)
    ctx.rectangle(-150, -320, 170, 160); fill_stroke(ctx, rgb(col), 6)
    ctx.rectangle(-125, -295, 120, 90); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    rrect(ctx, 60, -230, 140, 70, 14); fill_stroke(ctx, rgb(col), 6)
    ctx.arc(205, -160, 18, 0, 2 * math.pi); fill_stroke(ctx, rgb('#fff2a8'), 4)
    wheel(ctx, -130, -70, 68, t * dirx); wheel(ctx, 130, -70, 68, t * dirx)
    ctx.restore()


def modcar(ctx, x, y, s, t, col='#e63946', driver=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-260, -90); ctx.line_to(-250, -190); ctx.line_to(-130, -200); ctx.line_to(-60, -300); ctx.line_to(120, -300)
    ctx.line_to(200, -200); ctx.line_to(270, -185); ctx.line_to(270, -90); ctx.close_path(); fill_stroke(ctx, rgb(col), 6)
    ctx.move_to(-40, -285); ctx.line_to(110, -285); ctx.line_to(175, -205); ctx.line_to(-105, -205); ctx.close_path(); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    if driver:
        ctx.arc(60, -235, 30, 0, 2 * math.pi); fill_stroke(ctx, SKIN, 4)
    wheel(ctx, -150, -80, 62, t, False); wheel(ctx, 160, -80, 62, t, False)
    ctx.restore()


def train(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -300, -260, 420, 170, 30); fill_stroke(ctx, rgb('#2d3a4a'), 6)
    ctx.rectangle(120, -330, 160, 240); fill_stroke(ctx, rgb('#9b2226'), 6)
    ctx.rectangle(150, -300, 100, 80); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    ctx.rectangle(-240, -360, 60, 100); fill_stroke(ctx, rgb('#2d3a4a'), 6)
    for k in range(3):
        r = 40 + 25 * k + (t * 60 % 25)
        ctx.arc(-210 - k * 60 - (t * 80) % 60, -400 - k * 70, r, 0, 2 * math.pi); ctx.set_source_rgba(0.95, 0.95, 0.95, 0.85 - k * 0.2); ctx.fill()
    for wx in (-230, -100, 30, 200):
        wheel(ctx, wx, -70, 55, t)
    ctx.restore()


# ---------- semáforos ----------
def lamp(ctx, x, y, r, col, on):
    if on:
        g = cairo.RadialGradient(x, y, r * 0.3, x, y, r * 2.6)
        g.add_color_stop_rgba(0, *col, 0.7); g.add_color_stop_rgba(1, *col, 0)
        ctx.arc(x, y, r * 2.6, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.arc(x, y, r, 0, 2 * math.pi); fill_stroke(ctx, col if on else tuple(c * 0.3 for c in col), 5)


RED, YEL, GRN = rgb('#ff3b30'), rgb('#ffcc00'), rgb('#34c759')


def gas_signal(ctx, x, y, s, state='red', t=0, arms=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-18, -700, 36, 700); fill_stroke(ctx, rgb('#2f4f3f'), 5)
    rrect(ctx, -60, -60, 120, 60, 10); fill_stroke(ctx, rgb('#2f4f3f'), 5)
    if arms:  # brazos de semáforo de tren
        ang = 0.0 if state == 'red' else -0.6
        for sx in (-1, 1):
            ctx.save(); ctx.translate(0, -640); ctx.rotate(sx * ang); ctx.rectangle(0 if sx > 0 else -210, -14, 210, 28)
            fill_stroke(ctx, RED, 4); ctx.restore()
    rrect(ctx, -55, -780, 110, 130, 20); fill_stroke(ctx, rgb('#2f4f3f'), 5)
    lamp(ctx, 0, -715, 38, RED if state == 'red' else GRN, True)
    ctx.restore()


def traffic_light(ctx, x, y, s, state='red', yellow=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-16, -520, 32, 520); fill_stroke(ctx, rgb('#3a3a40'), 5)
    n = 3 if yellow else 2
    rrect(ctx, -75, -520 - n * 135, 150, n * 135 + 20, 30); fill_stroke(ctx, rgb('#2a2a2e'), 6)
    cols = [('red', RED)] + ([('yellow', YEL)] if yellow else []) + [('green', GRN)]
    for k, (nm, c) in enumerate(cols):
        lamp(ctx, 0, -520 - n * 135 + 75 + k * 135, 48, c, state == nm)
    ctx.restore()


# ---------- efectos ----------
def explosion(ctx, x, y, p, s=1.0):
    """p: 0..1 progreso."""
    if p <= 0 or p >= 1: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    R1 = 120 + 380 * ease(p * 1.6)
    for k, (col, f) in enumerate(((rgb('#ff6b00'), 1.0), (rgb('#ffd000'), 0.7), (rgb('#fff6c2'), 0.4))):
        ctx.new_path()
        n = 14
        for i in range(n * 2):
            a = i * math.pi / n + p * 0.6
            r = R1 * f * (1 if i % 2 == 0 else 0.62)
            (ctx.move_to if i == 0 else ctx.line_to)(r * math.cos(a), r * math.sin(a))
        ctx.close_path(); ctx.set_source_rgba(*col, max(0, 1 - max(0, p - 0.55) / 0.45)); ctx.fill()
    for i in range(9):  # humo
        a = i * 0.7; d = R1 * 0.9 * ease(p)
        ctx.arc(d * math.cos(a), d * math.sin(a) - p * 120, 60 + 50 * p, 0, 2 * math.pi)
        ctx.set_source_rgba(0.3, 0.3, 0.32, 0.55 * (1 - p)); ctx.fill()
    ctx.restore()


def bubble(ctx, x, y, txt, p=1.0, tail=-1, size=50, emoji=None):
    """Globo de diálogo centrado en (x,y). tail: -1 cola a la izquierda abajo, 1 derecha."""
    if p <= 0: return
    ts = text_surf(txt, size, fill=(20, 20, 20), stroke=0, maxw=560, w='ExtraBold')
    tw, th = ts.get_width(), ts.get_height()
    ew = int(size * 1.6) if emoji else 0
    bw, bh = tw + 70 + ew, th + 50
    sc = pop(p)
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    rrect(ctx, -bw / 2, -bh / 2, bw, bh, 40)
    ctx.move_to(tail * bw * 0.18, bh / 2 - 4); ctx.line_to(tail * bw * 0.3, bh / 2 + 60); ctx.line_to(tail * bw * 0.05, bh / 2 - 4)
    fill_stroke(ctx, (1, 1, 1), 6)
    rrect(ctx, -bw / 2 + 6, -bh / 2 + 6, bw - 12, bh - 12, 36); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    ctx.set_source_surface(ts, -bw / 2 + 35 + ew, -th / 2); ctx.paint()
    if emoji:
        paint_img(ctx, emoji_surf(emoji, int(size * 1.4)), -bw / 2 + 30 + ew / 2, 0)
    ctx.restore()


def badge(ctx, x, y, big, small=None, p=1.0, col='#e63946', rot=-0.05):
    """Insignia roja estilo '11 CURVAS'."""
    if p <= 0: return
    bs = text_surf(big, 120, stroke=0)
    ss = text_surf(small, 44, stroke=0) if small else None
    bw = max(bs.get_width(), ss.get_width() if ss else 0) + 60
    bh = bs.get_height() + (ss.get_height() if ss else 0) + 30
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(pop(p), pop(p))
    rrect(ctx, -bw / 2 - 8, -bh / 2 - 8, bw + 16, bh + 16, 30); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    rrect(ctx, -bw / 2, -bh / 2, bw, bh, 24); fill_stroke(ctx, rgb(col), 0.1, rgb(col))
    ctx.set_source_surface(bs, -bs.get_width() / 2, -bh / 2 + 6); ctx.paint()
    if ss: ctx.set_source_surface(ss, -ss.get_width() / 2, -bh / 2 + bs.get_height() - 4); ctx.paint()
    ctx.restore()


def card(ctx, x, y, emoji, label=None, p=1.0, size=150):
    if p <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(pop(p), pop(p))
    w = size + 60; h = size + (70 if label else 50)
    rrect(ctx, -w / 2, -h / 2, w, h, 28); fill_stroke(ctx, (1, 1, 1), 6)
    paint_img(ctx, emoji_surf(emoji, size), 0, -h / 2 + 25 + size / 2)
    if label:
        ls = text_surf(label, 34, fill=(20, 20, 20), stroke=0)
        ctx.set_source_surface(ls, -ls.get_width() / 2, h / 2 - 52); ctx.paint()
    ctx.restore()


def speed_lines(ctx, t, n=10, a=0.5):
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(6)
    for i in range(n):
        y = 300 + (i * 137) % 1300; x = W - ((t * 2200 + i * 311) % (W + 600))
        ctx.move_to(x, y); ctx.line_to(x + 220, y); ctx.stroke()


# ---------- tiempo del guion ----------
class Guion:
    def __init__(self, txt, wav, delay=0.3):
        self.words = txt.split()
        self.dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav],
                                        capture_output=True, text=True).stdout)
        self.times = [(a + delay, b + delay) for a, b in R.align(self.words, R.speech_regions(wav, self.dur))]
        self.n = [R.norm(w) for w in self.words]
        self.delay = delay

    def at(self, palabra, k=1, after=0):
        """tiempo en que se dice la k-ésima aparición de 'palabra' (normalizada, puede ser 'a b')."""
        ps = [R.norm(x) for x in palabra.split()]
        c = 0
        for i in range(len(self.n) - len(ps) + 1):
            if self.n[i:i + len(ps)] == ps:
                c += 1
                if c == k: return self.times[i][0] + after
        raise KeyError(palabra)
