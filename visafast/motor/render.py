import sys, math, json, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
import os
UP = os.environ.get("VF_EVID", os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidencias")) + "/"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
NAVY = (10, 22, 60); RED = (220, 30, 45); YEL = (255, 214, 0); WHITE = (255, 255, 255); GREEN = (37, 211, 102)

_fc = {}
def F(path, size, wght=None):
    k = (path, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(path, size)
        if wght:
            f.set_variation_by_axes([wght])
        _fc[k] = f
    return _fc[k]
def anton(s): return F(ANTON, s)
def mont(s, w=800): return F(MONT, s, w)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def eob(t):  # ease out back
    t = clamp(t); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def eoc(t): t = clamp(t); return 1 - (1 - t) ** 3

# ---------- assets ----------
def load(name, blur_boxes=()):
    p = UP + name
    if not os.path.exists(p): p = UP + name.rsplit("-", 1)[0] + "-image.jpg"
    im = Image.open(p).convert("RGB")
    for (x0, y0, x1, y1) in blur_boxes:
        reg = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(18))
        im.paste(reg, (x0, y0))
    return im
A = load("ab95e505-image.png")                                    # carta Hermosillo
B = load("1622870b-image.png", [(130, 90, 560, 190), (160, 240, 520, 310)])  # chat 1 (nombre y pdf difuminados)
C = load("72c44acd-image.png", [(130, 90, 400, 190)])             # chat 2
D = load("59eabea9-image.png")                                    # Juárez + pasaporte

def card(im, w, border=14, radius=36):
    h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    cw, ch = w + 2 * border, h + 2 * border
    out = Image.new("RGBA", (cw + 40, ch + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rounded_rectangle((20, 30, cw + 20, ch + 30), radius, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); out.alpha_composite(sh)
    d = ImageDraw.Draw(out); d.rounded_rectangle((20, 20, cw + 20, ch + 20), radius, fill=WHITE)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), radius - 8, fill=255)
    out.paste(im, (20 + border, 20 + border), m)
    return out
CA, CB, CC, CD = card(A, 760), card(B, 560), card(C, 560), card(D, 760)

def place(base, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0: return
    im2 = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot: im2 = im2.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 1:
        a = im2.split()[3].point(lambda v: int(v * alpha)); im2.putalpha(a)
    base.alpha_composite(im2, (int(cx - im2.width / 2), int(cy - im2.height / 2)))

def text_img(txt, font, fill=WHITE, stroke=0, sfill=(0, 0, 0), shadow=True):
    bb = font.getbbox(txt, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow:
        d.text((20 - bb[0] + 8, 20 - bb[1] + 10), txt, font=font, fill=(0, 0, 0, 160), stroke_width=stroke, stroke_fill=(0, 0, 0, 160))
    d.text((20 - bb[0], 20 - bb[1]), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return im

def pill(txt, font, bg, fg=WHITE, padx=44, pady=22, r=None):
    bb = font.getbbox(txt); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 2 * padx, th + 2 * pady
    im = Image.new("RGBA", (w + 20, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 18, w + 10, h + 18), r or h // 2, fill=(0, 0, 0, 110))
    d.rounded_rectangle((10, 6, w + 10, h + 6), r or h // 2, fill=bg)
    d.text((10 + padx - bb[0], 6 + pady - bb[1]), txt, font=font, fill=fg)
    return im

def check_icon(size, col=GREEN):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=col)
    s = size
    d.line([(s * .27, s * .52), (s * .44, s * .69), (s * .74, s * .34)], fill=WHITE, width=int(s * .11), joint="curve")
    return im

def stamp(txt, col=RED, size=120):
    f = anton(size); bb = f.getbbox(txt); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + 80, th + 70
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 4, h - 4), 22, outline=col, width=12)
    d.text((40 - bb[0], 35 - bb[1]), txt, font=f, fill=col)
    return im

def flag(w):
    h = int(w * 10 / 19); im = Image.new("RGBA", (w, h), WHITE); d = ImageDraw.Draw(im)
    for i in range(13):
        if i % 2 == 0: d.rectangle((0, i * h / 13, w, (i + 1) * h / 13), fill=(178, 34, 52))
    d.rectangle((0, 0, w * .4, h * 7 / 13), fill=(60, 59, 110))
    for r in range(5):
        for c in range(6):
            x, y = w * .4 * (c + .5) / 6, h * 7 / 13 * (r + .5) / 5
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=WHITE)
    return im
FLAG = flag(300)

def wa_icon(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=GREEN)
    s = size; d.ellipse((s * .2, s * .2, s * .8, s * .8), outline=WHITE, width=int(s * .07))
    d.polygon([(s * .22, s * .84), (s * .28, s * .64), (s * .4, s * .76)], fill=WHITE)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(s * .36))
    bb = f.getbbox("\u260E"); d.text((s / 2 - (bb[0] + bb[2]) / 2, s / 2 - (bb[1] + bb[3]) / 2), "\u260E", font=f, fill=WHITE)
    return im
WA = wa_icon(120); WA_BIG = wa_icon(300)

# ---------- background ----------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([12, 28, 82]); bot = np.array([4, 10, 32])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    return g.astype(np.uint8)
BG = make_bg()
STRIPES = np.zeros((H + 400, W + 400), np.uint8)
for i in range(0, H + W + 800, 160):
    cv2.line(STRIPES, (i, 0), (i - (H + 400), H + 400), 255, 46)
def background(t):
    off = int(t * 60) % 160
    s = STRIPES[off:off + H, off:off + W]
    bg = BG.copy()
    mask = (s > 0)
    bg[mask] = (bg[mask] * 0.82 + np.array([180, 25, 40]) * 0.18).astype(np.uint8)
    return Image.fromarray(bg).convert("RGBA")

# ---------- persistent overlays ----------
LOGO = Image.new("RGBA", (520, 120), (0, 0, 0, 0))
_d = ImageDraw.Draw(LOGO); _d.rounded_rectangle((0, 0, 519, 119), 30, fill=WHITE)
_vw = anton(76).getlength("VISA ")
_d.text((40, 14), "VISA", font=anton(76), fill=NAVY); _d.text((40 + _vw, 14), "FAST", font=anton(76), fill=RED)
LOGO.alpha_composite(FLAG.resize((120, 63)), (int(40 + _vw + anton(76).getlength("FAST") + 24), 28))
def footer():
    im = Image.new("RGBA", (W, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 230), fill=(5, 10, 30, 225)); d.rectangle((0, 0, W, 8), fill=RED)
    im.alpha_composite(WA.resize((86, 86)), (60, 30))
    d.text((165, 38), "642 109 2078", font=anton(66), fill=WHITE)
    d.text((560, 50), "WhatsApp", font=mont(40, 800), fill=GREEN)
    d.text((60, 140), "IG @visafastmx   ·   FB @VisaFast   ·   YT @VisaFast", font=mont(34, 700), fill=(200, 210, 235))
    return im
FOOT = footer()

def caption(base, txt, t, dur):
    # muestra la frase por bloques de ~4 palabras, sincronizados al largo del audio
    words = txt.split(); n = max(1, math.ceil(len(words) / 4))
    k = min(n - 1, int(t / dur * n)); chunk = " ".join(words[k * 4:(k + 1) * 4]).upper()
    f = mont(54, 900)
    im = text_img(chunk, f, fill=YEL, stroke=8, sfill=(0, 0, 0), shadow=False)
    if im.width > W - 50:
        sc = (W - 50) / im.width; im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    lt = (t - k * dur / n) / 0.15
    place(base, im, W / 2, 1560, scale=0.85 + 0.15 * eob(lt))

def headline(base, txt, cy, size, t, delay=0, col=WHITE, stroke=10):
    lt = (t - delay) / 0.35
    if lt <= 0: return
    im = text_img(txt, anton(size), fill=col, stroke=stroke, sfill=(0, 0, 0))
    if im.width > W - 60:
        sc = (W - 60) / im.width; im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    place(base, im, W / 2, cy, scale=0.4 + 0.6 * eob(lt), alpha=clamp(lt * 2))

# ---------- scenes ----------
CUR = {}
PLACES = ["HERMOSILLO", "CD. JUÁREZ", "MONTERREY"]
def s_hook(b, t, d):
    f = CUR["face"]
    sc = 1.04 + 0.03 * t / d
    fi = f.resize((int(1068 * sc), int(1150 * sc)), Image.BILINEAR)
    b.alpha_composite(fi, (int(W / 2 - fi.width / 2), 330))
    k = [0.35, d * .45, d * .72]
    items = [(CA, 200, 1430, -8), (CD, 880, 1430, 7), (CB, 540, 1460, -3)]
    for i, (im, x, y, r) in enumerate(items):
        lt = (t - k[i]) / 0.22
        if lt > 0:
            place(b, im, x, y, scale=(0.56 - 0.2 * eoc(lt)) * (1.05 if im is CB else 1), rot=r)
            place(b, pill(PLACES[i], anton(42), GREEN), x, y + 215, scale=eob((t - k[i] - .1) / .25))
    headline(b, "¡OTRA VISA", 170, 150, t, 0, YEL)
    headline(b, "APROBADA!", 330, 170, t, 0.1, WHITE)

def s_brand(b, t, d):
    lt = t / 0.5
    place(b, LOGO, W / 2, 640, scale=(0.3 + 1.5 * eob(lt)) * (1 + 0.03 * math.sin(t * 6)))
    headline(b, "TU MEJOR OPCIÓN", 900, 120, t, 0.35, YEL)
    headline(b, "PARA TU VISA AMERICANA", 1060, 78, t, 0.6, WHITE, 8)
    place(b, FLAG, W / 2, 1290, scale=eob((t - 0.8) / 0.4) * 1.1, rot=4 * math.sin(t * 4))

def s_refs(b, t, d):
    place(b, CC, 300 - 300 * (1 - eoc(t / .5)), 1030, scale=.82, rot=8)
    place(b, CB, 780 + 300 * (1 - eoc((t - .15) / .5)), 1060, scale=.82, rot=-7)
    n = int(1500 * eoc(t / (d * .6)))
    headline(b, f"+{n:,}", 260, 230, t, 0, YEL, 12)
    headline(b, "REFERENCIAS", 470, 120, t, 0.15, WHITE)
    if t > d * .6:
        place(b, stamp("CLIENTES SATISFECHOS", GREEN, 66), W / 2, 1380, scale=eob((t - d * .6) / .3), rot=-5)

def s_help(b, t, d):
    headline(b, "TE AYUDAMOS", 260, 140, t, 0, WHITE)
    headline(b, "DESDE CERO", 420, 160, t, .1, YEL)
    labels = ["TRÁMITE", "ASESORÍA", "ADELANTO DE CITA"]
    for i, lb in enumerate(labels):
        delay = d * (0.22 + 0.22 * i)
        lt = (t - delay) / 0.3
        if lt <= 0: continue
        c = Image.new("RGBA", (900, 190), (0, 0, 0, 0)); dd = ImageDraw.Draw(c)
        dd.rounded_rectangle((0, 14, 899, 189), 40, fill=(0, 0, 0, 120))
        dd.rounded_rectangle((0, 0, 899, 175), 40, fill=WHITE)
        c.alpha_composite(check_icon(120), (30, 28))
        dd.text((180, 30), lb, font=anton(96), fill=NAVY)
        place(c, Image.new("RGBA", (1, 1)), 0, 0)
        x = W / 2 + 700 * (1 - eoc(lt))
        place(b, c, x, 700 + i * 230, scale=1 + 0.08 * (1 - eob(lt)))

def s_citas(b, t, d):
    sc = 1.0 + 0.06 * t / d
    place(b, CD, W / 2, 900, scale=sc, rot=-3 + 2 * t / d)
    headline(b, "TÚ SOLO VE", 220, 150, t, 0, WHITE)
    headline(b, "A TUS CITAS", 380, 150, t, .1, YEL)
    if t > d * .5:
        place(b, pill("LO DEMÁS LO HACEMOS NOSOTROS", mont(50, 900), RED), W / 2, 1400, scale=eob((t - d * .5) / .3))

def s_renew(b, t, d):
    place(b, CA, W / 2, 950, scale=0.85 + 0.05 * t / d, rot=3)
    headline(b, "¿SE TE VENCE", 210, 140, t, 0, WHITE)
    headline(b, "TU VISA?", 370, 170, t, .1, YEL)
    if t > d * .45:
        lt = (t - d * .45) / .25
        place(b, stamp("RENOVAMOS TU VISA", GREEN, 84), W / 2, 1000, scale=1.8 - .8 * eoc(lt), rot=-8, alpha=clamp(lt * 3))

def starburst(r, col):
    im = Image.new("RGBA", (2 * r + 4, 2 * r + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for i in range(48):
        a = i * math.pi / 24; rr = r if i % 2 == 0 else r * .86
        pts.append((r + 2 + rr * math.cos(a), r + 2 + rr * math.sin(a)))
    d.polygon(pts, fill=col); return im
BURST = starburst(380, YEL)
def s_price(b, t, d):
    place(b, BURST, W / 2, 820, scale=eob(t / .4), rot=t * 25)
    headline(b, "PRECIO", 700, 190, t, .15, RED, 0)
    headline(b, "ESPECIAL", 900, 190, t, .25, NAVY, 0)
    labels = [("FAMILIAS", 1300), ("GESTORES", 1300)]
    if t > d * .35:
        place(b, pill("TRÁMITES FAMILIARES", anton(70), WHITE, NAVY), W / 2, 1270, scale=eob((t - d * .35) / .3))
    if t > d * .6:
        place(b, pill("Y GESTORES", anton(70), RED), W / 2, 1420, scale=eob((t - d * .6) / .3))

def s_cta(b, t, d):
    headline(b, "MÁS INFORMACIÓN", 260, 120, t, 0, WHITE)
    place(b, circle_face(CUR["face"], 560), W / 2, 660, scale=eob((t - .1) / .4))
    place(b, WA.resize((130, 130)), W / 2 + 210, 860, scale=eob((t - .4) / .3) * (1 + 0.06 * math.sin(t * 8)))
    headline(b, "642 109 2078", 1010, 200, t, .3, GREEN, 12)
    if t > .8:
        place(b, LOGO, W / 2, 1300, scale=1.3 * eob((t - .8) / .4))

FACE = {"cap": None, "img": None}
def face_frame(T):
    if FACE["cap"] is None:
        FACE["cap"] = cv2.VideoCapture("yo_lips.mp4"); FACE["idx"] = -1
    want = int(round(T * FPS))
    while FACE["idx"] < want:
        ok, f = FACE["cap"].read()
        if not ok: break
        FACE["img"] = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); FACE["idx"] += 1
    return FACE["img"]
def circle_face(img, d, ring=GREEN, cx=575, cy=640, r=470):
    c = img.crop((cx - r, cy - r, cx + r, cy + r)).resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    out = Image.new("RGBA", (d + 28, d + 28), (0, 0, 0, 0)); dd = ImageDraw.Draw(out)
    dd.ellipse((0, 0, d + 27, d + 27), fill=ring); out.paste(c, (14, 14), m)
    return out
SCENES = [s_hook, s_brand, s_refs, s_help, s_citas, s_renew, s_price, s_cta]

def main():
    meta = json.load(open(sys.argv[1]))   # [{"dur":..,"text":..}]
    out = sys.argv[2]; only = [float(x) for x in sys.argv[3:]]  # stills mode
    starts = np.cumsum([0] + [m["dur"] for m in meta])
    total = starts[-1]
    def frame(T):
        i = int(np.searchsorted(starts, T, side="right") - 1); i = min(i, len(meta) - 1)
        t = T - starts[i]; d = meta[i]["dur"]
        b = background(T)
        CUR["face"] = face_frame(T)
        SCENES[i](b, t, d)
        if i != 0 or t > 0.25:
            b.alpha_composite(LOGO.resize((260, 60)), (40, 40))
        if 0 < i < 7:
            bt = clamp(t / .3)
            place(b, circle_face(CUR["face"], 250), W - 170, 1395, scale=eob(bt) if i == 1 else 1)
        if i != 0: caption(b, meta[i].get("cap", meta[i]["text"]), t, d)
        b.alpha_composite(FOOT, (0, H - 230))
        # destello blanco al inicio de cada escena
        if t < 0.12:
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - t / 0.12)))); b.alpha_composite(fl)
        # sacudida en el gancho
        img = b.convert("RGB")
        if i == 0:
            for k in (0, d * .33, d * .66):
                if 0 < t - k < 0.2:
                    s = int(18 * (1 - (t - k) / 0.2)); img = img.transform(img.size, Image.AFFINE, (1, 0, s * ((-1) ** int(t * 60)), 0, 1, s // 2))
        return img
    if only:
        for T in only: frame(T).save(f"{out}_{T:.2f}.jpg", quality=88)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n = int(math.ceil(total * FPS))
    for f in range(n):
        p.stdin.write(frame(f / FPS).tobytes())
        if f % 150 == 0: print(f, "/", n, flush=True)
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    main()
