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
    elif hat == 'lady':
        ctx.save(); ctx.translate(0, hy - 55); ctx.scale(1.0, 0.28); ctx.arc(0, 0, 120, 0, 2 * math.pi); ctx.restore(); fill_stroke(ctx, rgb('#6a4c93'), 5)
        ctx.arc(0, hy - 70, 62, math.pi, 2 * math.pi); fill_stroke(ctx, rgb('#6a4c93'), 5)
        ctx.arc(45, hy - 85, 16, 0, 2 * math.pi); fill_stroke(ctx, rgb('#ff8fab'), 3)
        ctx.arc(-70, hy + 10, 24, 0, 2 * math.pi); ctx.set_source_rgb(0.35, 0.2, 0.1); ctx.fill()
    elif hat == 'girl':
        ctx.arc(0, hy - 20, 80, math.pi * 1.05, math.pi * 1.95); ctx.set_source_rgb(0.45, 0.25, 0.1); ctx.set_line_width(26); ctx.stroke()
        for sx in (-1, 1):
            ctx.arc(sx * 85, hy - 10, 26, 0, 2 * math.pi); ctx.set_source_rgb(0.45, 0.25, 0.1); ctx.fill()
            ctx.arc(sx * 70, hy - 40, 10, 0, 2 * math.pi); ctx.set_source_rgb(*rgb('#ff4d6d')); ctx.fill()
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
        self.wav = wav

    def at(self, palabra, k=1, after=0):
        """tiempo en que se dice la k-ésima aparición de 'palabra' (normalizada, puede ser 'a b')."""
        ps = [R.norm(x) for x in palabra.split()]
        c = 0
        for i in range(len(self.n) - len(ps) + 1):
            if self.n[i:i + len(ps)] == ps:
                c += 1
                if c == k: return self.times[i][0] + after
        raise KeyError(palabra)


# ---------- piezas extra ----------
def benz(ctx, x, y, s, t, col='#2b2d42', driver=True, hat='top', body='#4a4e69'):
    """carro de 1896 (tipo Benz): ruedas grandes de rayos, asiento alto, sin techo."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    vib = math.sin(t * 50) * 3
    ctx.translate(0, vib)
    rrect(ctx, -170, -200, 300, 70, 14); fill_stroke(ctx, rgb(col), 6)
    rrect(ctx, -150, -290, 120, 95, 18); fill_stroke(ctx, rgb('#7a2e2e'), 6)  # asiento
    ctx.set_source_rgb(*OUT); ctx.set_line_width(8); ctx.move_to(90, -200); ctx.line_to(60, -330); ctx.stroke()
    ctx.arc(60, -335, 14, 0, 2 * math.pi); fill_stroke(ctx, (0.3, 0.3, 0.3), 4)
    if driver:
        ctx.restore(); ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.translate(0, vib)
        person(ctx, -80, -190, 0.62, body, hat, 'happy', t=t, seed=11)
    wheel(ctx, -130, -90, 95, t); wheel(ctx, 150, -70, 65, t)
    for k in range(3):  # humo
        a = (t * 1.5 + k / 3) % 1
        ctx.arc(-230 - a * 160, -150 - a * 60, 20 + 40 * a, 0, 2 * math.pi); ctx.set_source_rgba(0.55, 0.55, 0.58, 0.7 * (1 - a)); ctx.fill()
    ctx.restore()


def bike_cop(ctx, x, y, s, t, sweat=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    a = t * 9
    wheel(ctx, -130, -70, 70, t * 1.5); wheel(ctx, 130, -70, 70, t * 1.5)
    ctx.set_source_rgb(*rgb('#1d3557')); ctx.set_line_width(12)
    ctx.move_to(-130, -70); ctx.line_to(-20, -70); ctx.line_to(60, -190); ctx.line_to(-60, -190); ctx.close_path()
    ctx.move_to(60, -190); ctx.line_to(130, -70); ctx.move_to(60, -190); ctx.line_to(80, -240); ctx.stroke()
    person(ctx, -40, -60, 0.75, '#1c2a4a', 'police', 'shock' if sweat else 'normal', t=t, seed=12)
    if sweat:
        for k in range(3):
            q = (t * 2 + k / 3) % 1
            ctx.save(); ctx.translate(30 + 40 * k, -420 + q * 120); ctx.scale(0.7, 1); ctx.arc(0, 0, 12, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(0.4, 0.7, 1, 1 - q); ctx.fill()
    ctx.restore()


def speed_sign(ctx, x, y, s, num, p=1.0):
    if p <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s * pop(p), s * pop(p))
    ctx.rectangle(-12, 0, 24, 380); fill_stroke(ctx, (0.6, 0.6, 0.62), 4)
    ctx.arc(0, 0, 150, 0, 2 * math.pi); fill_stroke(ctx, RED, 5)
    ctx.arc(0, 0, 115, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    ts = text_surf(str(num), 130, fill=(20, 20, 20), stroke=0)
    ctx.set_source_surface(ts, -ts.get_width() / 2, -ts.get_height() / 2 - 15); ctx.paint()
    us = text_surf('km/h', 34, fill=(20, 20, 20), stroke=0)
    ctx.set_source_surface(us, -us.get_width() / 2, 50); ctx.paint()
    ctx.restore()


def gauge(ctx, x, y, r, val, vmax, label='km/h', p=1.0):
    if p <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(pop(p), pop(p))
    ctx.arc(0, 0, r, 0, 2 * math.pi); fill_stroke(ctx, rgb('#1d1d22'), 8, (1, 1, 1))
    for k in range(11):
        a = math.pi * 0.75 + k / 10 * math.pi * 1.5
        ctx.move_to(r * 0.8 * math.cos(a), r * 0.8 * math.sin(a)); ctx.line_to(r * 0.92 * math.cos(a), r * 0.92 * math.sin(a))
    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(6); ctx.stroke()
    a = math.pi * 0.75 + min(1, val / vmax) * math.pi * 1.5
    ctx.move_to(0, 0); ctx.line_to(r * 0.78 * math.cos(a), r * 0.78 * math.sin(a)); ctx.set_source_rgb(*RED); ctx.set_line_width(12); ctx.stroke()
    ctx.arc(0, 0, 18, 0, 2 * math.pi); ctx.set_source_rgb(*RED); ctx.fill()
    ts = text_surf(f'{int(val)}', int(r * 0.55)); ctx.set_source_surface(ts, -ts.get_width() / 2, r * 0.15); ctx.paint()
    ls = text_surf(label, int(r * 0.18), stroke=0); ctx.set_source_surface(ls, -ls.get_width() / 2, r * 0.62); ctx.paint()
    ctx.restore()


def item_row(ctx, x, y, emoji, txt, p, w=880, col='#ffffff'):
    if p <= 0: return
    ctx.save(); ctx.translate(x + (1 - ease(p)) * 700, y)
    rrect(ctx, -w / 2, -60, w, 120, 30); fill_stroke(ctx, rgb(col), 6)
    paint_img(ctx, emoji_surf(emoji, 80), -w / 2 + 75, 0)
    ts = text_surf(txt, 50, fill=(20, 20, 20), stroke=0, maxw=w - 180)
    ctx.set_source_surface(ts, -w / 2 + 140, -ts.get_height() / 2); ctx.paint()
    ctx.restore()


def seat_person(ctx, x, y, s, t, belt=0.0, lap=False, mood='normal', body='#2b6cb0'):
    """persona sentada de lado en un asiento (vista lateral); belt 0..1 dibuja el cinturón de 3 puntos."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -170, -560, 90, 520, 40); fill_stroke(ctx, rgb('#5c4033'), 6)  # respaldo
    rrect(ctx, -170, -120, 360, 90, 30); fill_stroke(ctx, rgb('#5c4033'), 6)  # asiento
    ctx.set_source_rgb(*OUT); ctx.set_line_width(10)
    ctx.move_to(60, -110); ctx.line_to(230, -110); ctx.line_to(230, 40); ctx.stroke()
    person(ctx, -20, -10, 0.95, body, None, mood, t=t, seed=21)
    if lap:
        ctx.move_to(-110, -150); ctx.line_to(90, -150); ctx.set_source_rgb(*RED); ctx.set_line_width(22); ctx.stroke()
    if belt > 0:
        ctx.set_source_rgb(*RED); ctx.set_line_width(24); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        p1 = (-120, -520); p2 = (70, -150); p3 = (-120, -150)
        q = min(1, belt * 2)
        ctx.move_to(*p1); ctx.line_to(p1[0] + (p2[0] - p1[0]) * q, p1[1] + (p2[1] - p1[1]) * q); ctx.stroke()
        if belt > 0.5:
            q2 = (belt - 0.5) * 2
            ctx.move_to(*p2); ctx.line_to(p2[0] + (p3[0] - p2[0]) * q2, p2[1]); ctx.stroke()
            ctx.arc(p2[0], p2[1], 22, 0, 2 * math.pi); fill_stroke(ctx, (0.8, 0.8, 0.82), 4)
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    rrect(ctx, -260, -125, 560, 260, 40); fill_stroke(ctx, rgb('#c1121f'), 7)  # puerta del carro
    ctx.rectangle(-200, -80, 440, 14); ctx.set_source_rgb(0.55, 0.05, 0.1); ctx.fill()
    rrect(ctx, 150, -40, 90, 26, 12); fill_stroke(ctx, (0.85, 0.85, 0.88), 4)
    ctx.restore()


def coins(ctx, x, y, n, t):
    for k in range(n):
        cx = x + ((k * 73) % 300) - 150; cy = y - (k // 4) * 50 - (k % 4) * 8
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, 0.45); ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.restore()
        fill_stroke(ctx, rgb('#f2c94c'), 5)


# ---------- render genérico ----------
def render_video(G, S, SCENES, OUT, THUMB, booms=(), pops=(), sub_y=1530, no_subs_last=True, music_vol=0.12):
    import soundfile as sfw, cv2
    TOTAL = S[-1] - 1
    sub_l, g_end = [], []
    for g in R.groups(G.words):
        sub_l.append([(G.times[g[a]][0], R.rgba_to_layers(R.sub_img([G.words[j] for j in g], a, (255, 204, 0), R.font(76)))) for a in range(len(g))])
        g_end.append(G.times[g[-1]][1] + 0.2)
    sr = 44100; n = int(TOTAL * sr); fx = np.zeros(n, np.float32)
    def add(t0, sig):
        i0 = int(t0 * sr); L = min(len(sig), n - i0)
        if L > 0 and i0 >= 0: fx[i0:i0 + L] += sig[:L]
    q = np.arange(int(0.9 * sr)) / sr
    boom = (np.sin(2 * np.pi * (55 - 25 * q) * q) + np.random.default_rng(1).standard_normal(len(q)) * 0.5) * np.exp(-q * 4.5)
    qq = np.arange(int(0.12 * sr)) / sr
    popf = np.sin(2 * np.pi * (500 + 1800 * qq) * qq) * np.exp(-qq * 30) * 0.35
    whoosh = np.random.default_rng(2).standard_normal(int(0.35 * sr)) * np.hanning(int(0.35 * sr)) * 0.12
    for b in booms: add(b, boom * 0.8)
    for s in S[1:-1]: add(s - 0.12, whoosh)
    for p in pops: add(p, popf)
    base = os.path.splitext(OUT)[0]
    sfw.write(base + '_fx.wav', np.stack([fx, fx], 1), sr)
    tmp = base + '_tmp.mp4'
    ONLY = os.environ.get('ONLY')
    ff = None if ONLY else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', G.wav, '-stream_loop', '-1', '-i', R.PAD, '-i', base + '_fx.wav', '-filter_complex',
                       f'[1:a]adelay={int(G.delay * 1000)}:all=1,apad[v];[2:a]volume={music_vol}[m];[v][m][3:a]amix=inputs=3:duration=longest:normalize=0,atrim=0:{TOTAL:.2f},alimiter=limit=0.95[a]',
                       '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-t', f'{TOTAL:.2f}', tmp], stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    frames = [float(x) * FPS for x in ONLY.split(',')] if ONLY else range(int(TOTAL * FPS))
    XF = 0.22
    for fi in frames:
        t = fi / FPS
        si = max(k for k in range(len(S) - 1) if S[k] <= t)
        ctx = cairo.Context(surf)
        lt = t - S[si]
        z = 1.0 + 0.05 * min(1, lt / max(0.5, S[si + 1] - S[si]))
        shake = 0
        for b in booms:
            if 0 <= t - b < 0.5: shake = (1 - (t - b) / 0.5) * 22
        ctx.save()
        ctx.translate(W / 2 + math.sin(t * 57) * shake, H / 2 + math.cos(t * 43) * shake); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2)
        if si > 0 and lt < XF:
            off = W * (1 - ease(lt / XF))
            ctx.save(); ctx.translate(off - W, 0); SCENES[si - 1](ctx, t, t - S[si - 1]); ctx.restore()
            ctx.save(); ctx.translate(off, 0); SCENES[si](ctx, t, lt); ctx.restore()
        else:
            SCENES[si](ctx, t, lt)
        ctx.restore()
        for b in booms:
            if 0 <= t - b < 0.12:
                ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
        surf.flush()
        fr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
        gi = max([k for k, g in enumerate(sub_l) if g[0][0] <= t] or [-1])
        if gi >= 0 and t < g_end[gi] + 0.4 and not (no_subs_last and si == len(SCENES) - 1):
            aa = max([a for a, (s0, _) in enumerate(sub_l[gi]) if s0 <= t] or [0])
            pre, inv = sub_l[gi][aa][1]
            bgr = np.ascontiguousarray(fr[:, :, :3]); R.blend(bgr, (pre, inv), (W - pre.shape[1]) // 2, sub_y); fr[:, :, :3] = bgr
        if ONLY:
            cv2.imwrite(f'/tmp/sm_{t:.1f}.png', fr[:, :, :3]); continue
        if fi == int(1.0 * FPS): cv2.imwrite(THUMB, fr[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
        ff.stdin.write(fr.tobytes())
    if ff:
        ff.stdin.close(); ff.wait()
        if ff.returncode == 0: os.replace(tmp, OUT); print('OK', OUT)


def snow(ctx, t, n=60, a=0.9):
    for i in range(n):
        x = (i * 173 + math.sin(t + i) * 30) % W
        y = (i * 97 + t * (120 + (i % 5) * 30)) % H
        ctx.arc(x, y, 5 + i % 4, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()


def tram(ctx, x, y, s, t, col='#2a9d8f', snowy=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgb(*OUT); ctx.set_line_width(6); ctx.move_to(-100, -470); ctx.line_to(-40, -600); ctx.stroke()
    rrect(ctx, -330, -470, 660, 380, 40); fill_stroke(ctx, rgb(col), 7)
    for k in range(4):
        ctx.rectangle(-290 + k * 150, -420, 120, 140); fill_stroke(ctx, rgb('#cfe8ff'), 5)
        if snowy > 0:
            ctx.rectangle(-290 + k * 150, -420 + 140 * (1 - snowy), 120, 140 * snowy); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
    ctx.rectangle(-330, -150, 660, 30); ctx.set_source_rgb(*rgb('#e9c46a')); ctx.fill()
    wheel(ctx, -200, -70, 50, t); wheel(ctx, 200, -70, 50, t)
    ctx.restore()


def windshield(ctx, x, y, w, h, snowy, wiper_ang=None):
    """parabrisas visto desde adentro con nieve y pluma."""
    rrect(ctx, x - w / 2, y - h / 2, w, h, 50); fill_stroke(ctx, rgb('#bfe3ff'), 12)
    if snowy > 0:
        ctx.save(); rrect(ctx, x - w / 2, y - h / 2, w, h, 50); ctx.clip()
        ctx.rectangle(x - w / 2, y - h / 2, w, h); ctx.set_source_rgba(1, 1, 1, 0.9 * snowy); ctx.fill()
        if wiper_ang is not None:  # zona limpia en abanico
            ctx.move_to(x, y + h / 2); ctx.arc(x, y + h / 2, h * 0.95, math.pi + 0.15, math.pi + 0.15 + (wiper_ang + 1) / 2 * (math.pi - 0.3))
            ctx.close_path(); ctx.set_source_rgb(*rgb('#bfe3ff')); ctx.fill()
        ctx.restore()
    if wiper_ang is not None:
        a = math.pi + 0.15 + (wiper_ang + 1) / 2 * (math.pi - 0.3)
        ctx.move_to(x, y + h / 2); ctx.line_to(x + h * 0.95 * math.cos(a), y + h / 2 + h * 0.95 * math.sin(a))
        ctx.set_source_rgb(*OUT); ctx.set_line_width(16); ctx.stroke()


def airbag(ctx, x, y, p, s=1.0):
    if p <= 0: return
    r = 170 * ease(min(1, p * 2)) * s
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.85)
    ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); fill_stroke(ctx, (0.97, 0.97, 0.97), 6)


def torpedo(ctx, x, y, s, p=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -300, -60, 560, 120, 60); fill_stroke(ctx, rgb('#6c757d'), 6)
    ctx.move_to(260, -60); ctx.line_to(330, -100); ctx.line_to(330, 100); ctx.line_to(260, 60); ctx.close_path(); fill_stroke(ctx, rgb('#495057'), 5)
    if p > 0:  # lona que sale volando
        yy = -120 - ease(min(1, p)) * 500
        ctx.move_to(-280, yy); ctx.curve_to(-100, yy - 80, 100, yy - 80, 240, yy); ctx.curve_to(100, yy + 40, -100, yy + 40, -280, yy)
        fill_stroke(ctx, rgb('#d4a373'), 5)
        for k in range(6):
            ctx.move_to(-200 + k * 80, -70); ctx.line_to(-200 + k * 80, -70 - 200 * ease(min(1, p)))
        ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - min(1, p))); ctx.set_line_width(8); ctx.stroke()
    ctx.restore()


def rock(ctx, x, y, s):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-120, 0); ctx.line_to(-90, -110); ctx.line_to(10, -150); ctx.line_to(110, -90); ctx.line_to(130, 0); ctx.close_path()
    fill_stroke(ctx, rgb('#8d8d8d'), 6); ctx.restore()


def firetruck(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -320, -230, 640, 150, 20); fill_stroke(ctx, RED, 6)
    rrect(ctx, 150, -330, 170, 110, 16); fill_stroke(ctx, RED, 6)
    ctx.rectangle(180, -310, 110, 60); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    ctx.set_source_rgb(0.85, 0.85, 0.85); ctx.set_line_width(10)
    ctx.move_to(-280, -260); ctx.line_to(120, -260); ctx.stroke()
    for k in range(8): ctx.move_to(-270 + k * 50, -260); ctx.line_to(-270 + k * 50, -240)
    ctx.stroke()
    lamp(ctx, 230, -350, 18, RED if int(t * 6) % 2 else rgb('#3a86ff'), True)
    wheel(ctx, -200, -70, 60, t); wheel(ctx, 200, -70, 60, t)
    ctx.restore()


def parking_meter(ctx, x, y, s, t=0, expired=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-14, -420, 28, 420); fill_stroke(ctx, (0.45, 0.45, 0.48), 4)
    rrect(ctx, -75, -600, 150, 200, 50); fill_stroke(ctx, rgb('#3d405b'), 6)
    ctx.arc(0, -510, 52, math.pi, 2 * math.pi); fill_stroke(ctx, (0.95, 0.95, 0.9), 4)
    a = math.pi + (0.1 if expired else 0.2 + 0.6 * (0.5 + 0.5 * math.sin(t)))*math.pi
    ctx.move_to(0, -510); ctx.line_to(45 * math.cos(a), -510 + 45 * math.sin(a)); ctx.set_source_rgb(*RED); ctx.set_line_width(6); ctx.stroke()
    if expired:
        rrect(ctx, -50, -470, 100, 30, 6); fill_stroke(ctx, RED, 3)
    ctx.rectangle(-8, -440, 16, 30); ctx.set_source_rgb(*OUT); ctx.fill()
    ctx.restore()


def racecar(ctx, x, y, s, t, col='#e63946', num='7'):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-330, -70); ctx.line_to(-320, -140); ctx.line_to(-120, -160); ctx.line_to(-40, -230); ctx.line_to(80, -230)
    ctx.line_to(150, -160); ctx.line_to(320, -130); ctx.line_to(340, -70); ctx.close_path(); fill_stroke(ctx, rgb(col), 6)
    ctx.move_to(-20, -220); ctx.line_to(70, -220); ctx.line_to(120, -165); ctx.line_to(-80, -165); ctx.close_path(); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    ctx.arc(-200, -120, 34, 0, 2 * math.pi); fill_stroke(ctx, (1, 1, 1), 4)
    ns = text_surf(num, 40, fill=(20, 20, 20), stroke=0); ctx.set_source_surface(ns, -200 - ns.get_width() / 2, -120 - ns.get_height() / 2); ctx.paint()
    wheel(ctx, -200, -60, 58, t, False); wheel(ctx, 210, -60, 58, t, False)
    ctx.restore()


def tractor(ctx, x, y, s, t, col='#f2c94c'):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -60, -260, 300, 130, 18); fill_stroke(ctx, rgb(col), 6)
    ctx.rectangle(-200, -380, 160, 220); fill_stroke(ctx, rgb(col), 6)
    ctx.rectangle(-175, -355, 110, 110); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    ctx.rectangle(150, -330, 24, 80); fill_stroke(ctx, (0.25, 0.25, 0.25), 4)
    wheel(ctx, -130, -120, 120, t); wheel(ctx, 200, -70, 70, t)
    ctx.restore()


def moto(ctx, x, y, s, t, col='#e63946', rider=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    wheel(ctx, -150, -70, 70, t); wheel(ctx, 160, -70, 70, t)
    ctx.move_to(-150, -70); ctx.line_to(-40, -170); ctx.line_to(110, -170); ctx.line_to(160, -70)
    ctx.set_source_rgb(*rgb(col)); ctx.set_line_width(18); ctx.stroke()
    rrect(ctx, -60, -220, 150, 60, 25); fill_stroke(ctx, rgb(col), 5)
    ctx.move_to(110, -170); ctx.line_to(140, -260); ctx.set_source_rgb(*OUT); ctx.set_line_width(8); ctx.stroke()
    if rider: person(ctx, 0, -110, 0.55, '#3d405b', 'cap', 'happy', t=t, seed=7)
    ctx.restore()


def avion(ctx, x, y, s, t, col='#8d99ae'):
    ctx.save(); ctx.translate(x, y + math.sin(t * 2) * 15); ctx.scale(s, s)
    rrect(ctx, -280, -40, 520, 80, 40); fill_stroke(ctx, rgb(col), 6)
    for dy in (-90, 60):
        rrect(ctx, -90, dy, 200, 30, 10); fill_stroke(ctx, rgb(col), 5)
    ctx.move_to(-280, -20); ctx.line_to(-330, -110); ctx.line_to(-250, -40); ctx.close_path(); fill_stroke(ctx, rgb(col), 5)
    ctx.save(); ctx.translate(250, 0); ctx.scale(0.25, 1); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(0.2, 0.2, 0.2, 0.5); ctx.fill()
    paint_img(ctx, emoji_surf('🐎', 60), -60, -2)
    ctx.restore()


def truck(ctx, x, y, s, t, col='#8d6e63'):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -330, -330, 420, 250, 14); fill_stroke(ctx, rgb(col), 6)
    rrect(ctx, 100, -270, 200, 190, 20); fill_stroke(ctx, rgb('#c1121f'), 6)
    ctx.rectangle(150, -245, 110, 70); fill_stroke(ctx, rgb('#cfe8ff'), 4)
    for wx in (-250, -120, 220): wheel(ctx, wx, -70, 60, t)
    ctx.restore()


def taxi(ctx, x, y, s, t, col='#ffcc00'):
    oldcar(ctx, x, y, s, t, col=col)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -110, -360, 120, 40, 8); fill_stroke(ctx, (0.15, 0.15, 0.15), 4)
    ts = text_surf('TAXI', 26, fill=(255, 204, 0), stroke=0); ctx.set_source_surface(ts, -50 - ts.get_width() / 2, -357); ctx.paint()
    ctx.restore()
