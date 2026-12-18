import sys, math, json, subprocess
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import render as R
import render2 as R2
from render import W, H, FPS, anton, mont, eob, eoc, clamp, place, pill, stamp, headline, check_icon, YEL, WHITE, RED, GREEN, NAVY

SKIN = (224, 172, 130); HAIR = (40, 28, 22)

def person(w, shirt=(70, 130, 220), hair_long=False, uniform=False):
    h = int(w * 1.6); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((w * .1, h * .45, w * .9, h), int(w * .3), fill=shirt)
    if uniform:
        d.polygon([(w * .4, h * .45), (w * .5, h * .62), (w * .6, h * .45)], fill=WHITE)
        d.rectangle((w * .62, h * .55, w * .75, h * .6), fill=YEL)
    if hair_long: d.rounded_rectangle((w * .2, h * .08, w * .8, h * .55), int(w * .25), fill=HAIR)
    d.ellipse((w * .27, h * .1, w * .73, h * .45), fill=SKIN)
    d.chord((w * .25, h * .07, w * .75, h * .35), 180, 360, fill=HAIR)
    d.ellipse((w * .38, h * .25, w * .43, h * .29), fill=(30, 30, 30)); d.ellipse((w * .57, h * .25, w * .62, h * .29), fill=(30, 30, 30))
    return im
GIRL = person(260, (230, 90, 140), hair_long=True)
BOY = person(260, (60, 140, 90))
def P(s): return BOY if s.get("who") == "hombre" else GIRL
CONSUL = person(260, (30, 50, 110), uniform=True)

def doc(label, w=300, col=WHITE):
    h = int(w * 1.3); im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 16, w + 10, h + 16), 18, fill=(0, 0, 0, 110)); d.rounded_rectangle((10, 6, w + 10, h + 6), 18, fill=col)
    for i in range(6): d.rounded_rectangle((40, 120 + i * 48, w - 20 - (i % 3) * 40, 140 + i * 48), 8, fill=(200, 205, 215))
    f = anton(int(w * .12)); tw = f.getlength(label); d.text((10 + (w - tw) / 2, 30), label, font=f, fill=NAVY)
    return im
DOCS = [doc("DOMICILIO"), doc("IMPUESTOS"), doc("TRABAJO")]

def folder(w=620):
    h = int(w * .75); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * .4, 80), 20, fill=(230, 170, 40)); d.rounded_rectangle((0, 40, w, h), 30, fill=(245, 190, 60))
    return im
FOLDER = folder()

def visa_card(w=520):
    h = int(w * .63); im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 16, w + 10, h + 16), 26, fill=(0, 0, 0, 110)); d.rounded_rectangle((10, 6, w + 10, h + 6), 26, fill=(235, 240, 250))
    im.alpha_composite(R.FLAG.resize((150, 79)), (40, 30)); d = ImageDraw.Draw(im)
    d.text((210, 35), "VISA", font=anton(70), fill=NAVY); d.text((210, 115), "B1/B2", font=mont(36, 800), fill=RED)
    d.rounded_rectangle((40, 140, 170, 300), 16, fill=(180, 190, 205))
    d.ellipse((75, 160, 135, 220), fill=(150, 160, 180)); d.rounded_rectangle((60, 225, 150, 295), 30, fill=(150, 160, 180))
    for i in range(3): d.rounded_rectangle((210, 200 + i * 35, w - 40, 215 + i * 35), 6, fill=(190, 198, 212))
    return im
VISA = visa_card()

def heart(s, col=RED):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s * .55, s * .55), fill=col); d.ellipse((s * .45, 0, s, s * .55), fill=col)
    d.polygon([(s * .03, s * .38), (s * .97, s * .38), (s * .5, s * .95)], fill=col); return im

def source_tag(b, txt):
    f = mont(30, 700); im = Image.new("RGBA", (int(f.getlength(txt)) + 40, 54), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 53), 26, fill=(0, 0, 0, 150)); d.text((20, 9), txt, font=f, fill=(220, 225, 240))
    b.alpha_composite(im, (W - im.width - 30, 45))

# ---------- escenas ----------
def h_hook(b, t, d, s):
    place(b, pill(s.get("tag", "HISTORIA REAL"), mont(46, 900), RED), 540, 200, scale=eob(t / .3))
    hl = s.get("h", ["LE NEGARON LA VISA", "POR NO SABER", "UN NOMBRE"])
    for j, line in enumerate(hl[:3]):
        headline(b, line, 360 + j * 155, (120, 130, 150)[j], t, .05 + .12 * j, WHITE if j == 0 else YEL)
    place(b, P(s), 540, 1130 + 20 * math.sin(t * 3), scale=1.6 * eob((t - .2) / .4))
    for i, (x, y) in enumerate([(300, 900), (790, 950), (840, 1200)]):
        lt = (t - .5 - i * .25) / .3
        if lt > 0: place(b, text_q(), x, y + 10 * math.sin(t * 4 + i), scale=eob(lt) * .9, rot=(-12, 10, 6)[i])

def text_q():
    return R.text_img("?", anton(150), fill=YEL, stroke=8, sfill=(0, 0, 0))

def h_docs(b, t, d, s):
    headline(b, s.get("h", ["LLEVÓ TODO"])[0], 220, 140, t, 0, WHITE)
    DOCS = [doc(x) for x in s.get("docs", ["DOMICILIO", "IMPUESTOS", "TRABAJO"])][:3]
    place(b, FOLDER, 540, 1250, scale=eob(t / .4))
    for i, dc in enumerate(DOCS):
        k = d * (0.2 + 0.25 * i); lt = (t - k) / .45
        if lt <= 0: continue
        x0, y0 = (300 + i * 240), 650
        x = x0 + (540 - x0) * .35 * eoc(lt); y = y0 + 420 * eoc(lt) * (0.6 + 0.1 * i)
        place(b, dc, x, y, scale=.9, rot=(-10, 4, 12)[i] * (1 - eoc(lt) * .5))
        cl = (t - k - .3) / .2
        if cl > 0: place(b, check_icon(90), x + 120, y - 160, scale=eob(cl))

def h_visa(b, t, d, s):
    hl = s.get("h", ["Y LA VISA", "DE SU NOVIO"])
    headline(b, hl[0], 220, 150, t, 0, WHITE)
    if len(hl) > 1: headline(b, hl[1], 380, 150, t, .1, YEL)
    place(b, P(s), 300, 1150, scale=1.2)
    place(b, VISA, 640 + 300 * (1 - eoc(t / .5)), 900, scale=1.15, rot=-6 + 3 * math.sin(t * 2))
    lt = (t - .5) / .3
    if lt > 0 and s.get("heart", True): place(b, heart(130), 870, 700 - 30 * (t - .5), scale=eob(lt))

def h_consul(b, t, d, s):
    d0 = ImageDraw.Draw(b)
    place(b, CONSUL, 800, 950, scale=1.3)
    d0.rectangle((540, 1100, 1080, 1500), fill=(110, 80, 60)); d0.rectangle((540, 1100, 1080, 1130), fill=(140, 105, 80))
    d0.rectangle((520, 500, 545, 1500), fill=(200, 220, 240, 255))
    place(b, P(s), 280, 1180, scale=1.25)
    vt = clamp(t / (d * .35)); place(b, VISA, 400 + 330 * eoc(vt), 1050 + 140 * eoc(vt), scale=.45, rot=-8)
    if t > d * .4:
        place(b, R2.bubble(s.get("q", "¿CÓMO SE LLAMAN\nLOS PAPÁS DE\nTU NOVIO?"), s.get("qs", 80)), 540, 420, scale=eob((t - d * .4) / .35), rot=-2)

def h_denied(b, t, d, s):
    place(b, P(s), 540, 1050, scale=1.7)
    for i in range(3):
        lt = (t - i * .25) / .25
        if lt > 0 and t < d * .45: place(b, R.text_img(".", anton(200), fill=WHITE, stroke=6), 400 + i * 130, 520, scale=eob(lt))
    if t > d * .45:
        lt = (t - d * .45) / .2
        ok = s.get("result", "DENEGADA") == "APROBADA"
        place(b, stamp(s.get("result", "DENEGADA"), GREEN if ok else RED, 170), 540, 1000, scale=2 - eoc(lt), rot=-12, alpha=clamp(lt * 3))
    headline(b, s.get("h", ["SE QUEDÓ EN BLANCO"])[0], 250, 115, t, 0, WHITE)

def h_lesson(b, t, d, s):
    headline(b, s.get("h", ["LA LECCIÓN"])[0], 220, 150, t, 0, YEL)
    items = [(x, RED, "✕") for x in s.get("bad", ["NO BASTA CON PAPELES"])] + [(x, GREEN, "✓") for x in s.get("good", ["PREPÁRATE PARA TODO"])]
    for i, (lb, col, mk) in enumerate(items):
        lt = (t - d * (.12 + (.7 / max(1, len(items))) * i)) / .3
        if lt <= 0: continue
        c = Image.new("RGBA", (960, 200), (0, 0, 0, 0)); dd = ImageDraw.Draw(c)
        dd.rounded_rectangle((0, 14, 959, 199), 40, fill=(0, 0, 0, 120)); dd.rounded_rectangle((0, 0, 959, 185), 40, fill=WHITE)
        dd.ellipse((30, 32, 150, 152), fill=col)
        if mk == "✓": c.alpha_composite(check_icon(120, col), (30, 32))
        else:
            dd.line([(62, 64), (118, 120)], fill=WHITE, width=16); dd.line([(118, 64), (62, 120)], fill=WHITE, width=16)
        f = anton(86 if len(lb) <= 20 else 70); dd.text((180, 92 - f.size * .62), lb, font=f, fill=NAVY)
        place(c, Image.new("RGBA", (1, 1)), 0, 0)
        place(b, c, 540 + 700 * (1 - eoc(lt)), 640 + i * 240)

R2.TYPES.update(hhook=h_hook, hdocs=h_docs, hvisa=h_visa, hconsul=h_consul, hdenied=h_denied, hlesson=h_lesson)

_orig_bg = R.background
def bg_with_source(T):
    b = _orig_bg(T)
    return b
if __name__ == "__main__":
    src = None
    meta = json.load(open(sys.argv[1]))
    # agrega crédito de la fuente en todas las escenas
    _types = dict(R2.TYPES)
    for k, f in _types.items():
        def wrap(b, t, d, s, f=f):
            f(b, t, d, s)
            if s.get("src"): source_tag(b, s["src"])
        R2.TYPES[k] = wrap
    R2.main()
