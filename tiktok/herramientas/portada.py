"""Portada estilo 'Mundo Motor': escena 3D arriba, degradado oscuro abajo, etiqueta, titulo en 2 colores y franja amarilla.
uso: from portada import portada; portada(escena_png, salida_jpg, kicker, linea1, linea2, franja, marca)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
AMAR = (255, 196, 0)

def F(size, w='Black'):
    f = ImageFont.truetype(MONT, size); f.set_variation_by_name(w); return f

def ajusta(txt, maxw, size, w='Black', minsize=60):
    while size > minsize:
        f = F(size, w)
        if f.getlength(txt) <= maxw: return f
        size -= 4
    return F(minsize, w)

def portada(esc, out, kicker, l1, l2, franja, marca='lalo tv'):
    W, H = 1080, 1920
    im = Image.open(esc).convert('RGB').resize((W, H))
    a = np.asarray(im).astype(np.float32)
    y = np.linspace(0, 1, H)[:, None]
    k = np.clip((y - 0.56) / 0.2, 0, 1) ** 1.2
    dark = np.array([12, 12, 22], np.float32)
    a = a * (1 - k[..., None] * 0.96) + dark * (k[..., None] * 0.96)
    top = np.clip((0.07 - y) / 0.07, 0, 1) * 0.45
    a = a * (1 - top[..., None])
    im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    # marca arriba a la izquierda
    fm = F(40, 'ExtraBold'); d.ellipse((70, 118, 106, 154), outline=(255, 255, 255, 235), width=6)
    d.text((118, 112), marca, font=fm, fill=(255, 255, 255, 235))
    x0, y0 = 72, 1330
    fk = F(34, 'Bold')
    d.text((x0, y0), kicker.upper(), font=fk, fill=(220, 220, 228), spacing=4)
    y = y0 + 62
    f1 = ajusta(l1.upper(), W - 2 * x0, 128)
    d.text((x0, y), l1.upper(), font=f1, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    y += int(f1.size * 1.0)
    f2 = ajusta(l2.upper(), W - 2 * x0, 150)
    d.text((x0, y), l2.upper(), font=f2, fill=AMAR, stroke_width=2, stroke_fill=(0, 0, 0))
    y += int(f2.size * 1.08) + 18
    fp = F(42, 'ExtraBold'); t = franja.upper(); tw = fp.getlength(t)
    d.rounded_rectangle((x0, y, x0 + tw + 36, y + 64), 6, fill=AMAR)
    d.text((x0 + 18, y + 9), t, font=fp, fill=(20, 20, 20))
    im.convert('RGB').save(out, quality=92)
    return out
