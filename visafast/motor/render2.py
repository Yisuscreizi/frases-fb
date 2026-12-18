import sys, math, json, subprocess
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import W, H, FPS, anton, mont, eob, eoc, clamp, place, pill, stamp, headline, card, text_img, check_icon, YEL, WHITE, RED, GREEN, NAVY

U = os.environ.get("VF_EVID", os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidencias")) + "/"
HEADER = (110, 85, 600, 200)   # nombre + foto de perfil (siempre difuminado)
EXTRA = {"2da23566": [(80, 360, 500, 400)]}  # nada extra por ahora salvo cecy no necesita
import os
def chat(name, crop=None):
    p = U + name + "-image.jpg"
    if not os.path.exists(p): p = U + name + "-image.png"
    im = Image.open(p).convert("RGB")
    k = im.width / 738; hb = tuple(int(v * k) for v in HEADER)
    im.paste(im.crop(hb).filter(ImageFilter.GaussianBlur(22 * k)), hb[:2])
    if im.width != 738: im = im.resize((738, int(im.height * 738 / im.width)), Image.LANCZOS)
    if crop: im = im.crop(crop)
    return im
_cards = {}
def C(name, w=600, crop=None):
    k = (name, w, crop)
    if k not in _cards: _cards[k] = card(chat(name, crop), w)
    return _cards[k]

def bubble(txt, size=78, bg=WHITE, fg=NAVY):
    f = anton(size); lines = txt.split("\n")
    ws = [f.getlength(l) for l in lines]; lh = size * 1.2
    w, h = int(max(ws) + 90), int(lh * len(lines) + 60)
    im = Image.new("RGBA", (w + 20, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 16, w + 10, h + 16), 40, fill=(0, 0, 0, 120))
    d.rounded_rectangle((10, 6, w + 10, h + 6), 40, fill=bg)
    d.polygon([(70, h + 4), (130, h + 4), (60, h + 50)], fill=bg)
    for i, l in enumerate(lines):
        d.text((10 + (w - ws[i]) / 2, 6 + 30 + i * lh - size * 0.12), l, font=f, fill=fg)
    return im

# ---------- tipos de escena ----------
def sc_hook(b, t, d, s):
    imgs = s["imgs"]; n = len(imgs)
    pos = [(300, 1000, -7), (780, 1020, 6), (540, 1060, -2), (540, 1000, 3)]
    for i, nm in enumerate(imgs):
        k = d * 0.12 + i * (d * 0.75 / n); lt = (t - k) / 0.22
        if lt > 0:
            x, y, r = pos[i % 4]
            place(b, C(nm, 470), x, y + 60, scale=1.5 - 0.5 * eoc(lt), rot=r)
    headline(b, s["h"][0], 200, s.get("hs", 130), t, 0, YEL)
    if len(s["h"]) > 1: headline(b, s["h"][1], 360, s.get("hs", 130), t, .1, WHITE)

def sc_chat(b, t, d, s):
    sc = 1.0 + 0.07 * t / d
    cx = s.get("cx", 540); cy = s.get("cy", 930)
    place(b, C(s["img"], s.get("w", 640), tuple(s["crop"]) if s.get("crop") else None), cx, cy - 40 * t / d,
          scale=sc * eoc(t / .3) if t < .3 else sc, rot=s.get("rot", -2))
    if s.get("h"): headline(b, s["h"][0], 190, s.get("hs", 120), t, 0, YEL)
    if s.get("h") and len(s["h"]) > 1: headline(b, s["h"][1], 340, s.get("hs", 120), t, .1, WHITE)
    if s.get("pill"):
        place(b, pill(s["pill"], anton(64), s.get("pc", GREEN)), 540, s.get("py", 1420), scale=eob((t - .25) / .3))

def sc_question(b, t, d, s):
    if s.get("img"):
        place(b, C(s["img"], 760, tuple(s["crop"])), 540, 1080, scale=eoc(t / .35), rot=-1)
    place(b, bubble(s["q"], s.get("qs", 84)), 540, s.get("qy", 380), scale=eob(t / .35), rot=-2)
    if s.get("tag"): place(b, pill(s["tag"], mont(44, 900), RED), 540, 140, scale=eob((t - .1) / .3))

def sc_grid(b, t, d, s):
    imgs = s["imgs"]
    for i, nm in enumerate(imgs):
        lt = (t - i * .12) / .35
        if lt <= 0: continue
        x = 200 + (i % 4) * 227; y = 1040 + (i // 4) * 120 + (30 if i % 2 else 0)
        place(b, C(nm, 380), x, y + 200 * (1 - eoc(lt)), scale=.62, rot=(-6, 4, -3, 7)[i % 4])
    n = int(1500 * eoc(t / (d * .6)))
    headline(b, f"+{n:,}", 250, 220, t, 0, YEL, 12)
    headline(b, "REFERENCIAS", 450, 120, t, .15, WHITE)

def sc_check(b, t, d, s):
    headline(b, s["h"][0], 240, 130, t, 0, WHITE)
    headline(b, s["h"][1], 390, 140, t, .1, YEL)
    for i, lb in enumerate(s["items"]):
        lt = (t - d * (0.15 + 0.2 * i)) / 0.3
        if lt <= 0: continue
        c = Image.new("RGBA", (900, 190), (0, 0, 0, 0)); dd = ImageDraw.Draw(c)
        dd.rounded_rectangle((0, 14, 899, 189), 40, fill=(0, 0, 0, 120)); dd.rounded_rectangle((0, 0, 899, 175), 40, fill=WHITE)
        c.alpha_composite(check_icon(120), (30, 28)); f = anton(88 if len(lb) < 14 else 74)
        dd.text((180, 88 - f.size * .62), lb, font=f, fill=NAVY)
        place(b, c, 540 + 700 * (1 - eoc(lt)), 680 + i * 220)

def sc_price(b, t, d, s): R.s_price(b, t, d)

def sc_stamp(b, t, d, s):
    place(b, C(s["img"], 760, tuple(s["crop"]) if s.get("crop") else None), 540, 960, scale=1 + .05 * t / d, rot=-2)
    headline(b, s["h"][0], 220, 140, t, 0, YEL)
    lt = (t - .3) / .25
    if lt > 0: place(b, stamp("APROBADA", GREEN, 130), 540, 1000, scale=1.8 - .8 * eoc(lt), rot=-10, alpha=clamp(lt * 3))

def sc_cta(b, t, d, s):
    headline(b, s.get("top", "ESCRÍBENOS"), 260, 130, t, 0, WHITE)
    place(b, R.WA_BIG, 540, 660, scale=eob((t - .1) / .4) * (1 + .06 * math.sin(t * 8)))
    headline(b, "642 109 2078", 1010, 200, t, .3, GREEN, 12)
    if t > .8: place(b, R.LOGO, 540, 1300, scale=1.3 * eob((t - .8) / .4))

TYPES = dict(hook=sc_hook, chat=sc_chat, question=sc_question, grid=sc_grid, check=sc_check, price=sc_price, stamp=sc_stamp, cta=sc_cta)

def main():
    meta = json.load(open(sys.argv[1])); out = sys.argv[2]; only = [float(x) for x in sys.argv[3:]]
    starts = np.cumsum([0] + [m["dur"] for m in meta])
    def frame(T):
        i = min(int(np.searchsorted(starts, T, side="right") - 1), len(meta) - 1)
        t = T - starts[i]; d = meta[i]["dur"]; s = meta[i]
        if i == 0: t = t + 0.7  # el video arranca ya con el gancho en pantalla (buena portada)
        b = R.background(T)
        TYPES[s["type"]](b, t, d, s)
        if i or t > .25: b.alpha_composite(R.LOGO.resize((260, 60)), (40, 40))
        if s.get("cap", None) != "": R.caption(b, s.get("cap", s["text"]), t, d)
        b.alpha_composite(R.FOOT, (0, H - 230))
        if i > 0 and t < .1: b.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - t / .1)))))
        return b.convert("RGB")
    if only:
        for T in only: frame(T).save(f"{out}_{T:.2f}.jpg", quality=85)
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(int(math.ceil(starts[-1] * FPS))): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__": main()
