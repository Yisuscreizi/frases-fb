import sys, json, re, math, random, subprocess, unicodedata, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
PAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pad.wav')
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'


def font(size, w='Black'):
    f = ImageFont.truetype(MONT, size)
    f.set_variation_by_name(w)
    return f


def norm(w):
    w = re.sub(r'[^\w]', '', w.lower())
    return ''.join(c for c in unicodedata.normalize('NFD', w) if unicodedata.category(c) != 'Mn')


# ---------- emoji / imágenes RGBA ----------
_ecache = {}
def emoji_img(e, size):
    k = (e, size)
    if k in _ecache: return _ecache[k]
    f = ImageFont.truetype(EMO, 109)
    im = Image.new('RGBA', (300, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((10, 10), e, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    s = size / max(im.size)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    _ecache[k] = im
    return im


def text_with_emoji(d, base, xy, txt, fnt, fill):
    # dibuja texto; los emojis al inicio se pintan aparte
    x, y = xy
    parts = txt.split(' ', 1)
    if parts and not re.search(r'[\w¿¡]', parts[0]) and len(parts) > 1:
        em = emoji_img(parts[0], int(fnt.size * 1.05))
        base.alpha_composite(em, (int(x), int(y + fnt.size * 0.1)))
        x += em.width + 14
        txt = parts[1]
    d.text((x, y), txt, font=fnt, fill=fill)


def wrap(txt, fnt, maxw):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if fnt.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def rgba_to_layers(im):
    a = np.asarray(im).astype(np.float32)
    rgb = a[..., :3][..., ::-1]
    al = a[..., 3:4] / 255.0
    pre = (rgb * al).astype(np.uint8)
    inv = ((1 - al) * 255).astype(np.uint8)
    return pre, np.repeat(inv, 3, axis=2)


def blend(frame, layer, x, y):
    pre, inv = layer
    h, w = pre.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    roi = frame[y0:y1, x0:x1]
    p = pre[y0 - y:y1 - y, x0 - x:x1 - x]
    i = inv[y0 - y:y1 - y, x0 - x:x1 - x]
    frame[y0:y1, x0:x1] = cv2.add(cv2.multiply(roi, i, scale=1 / 255.0), p)


def blend_scaled(frame, im, cx, cy, s, alpha=1.0):
    if s <= 0.02 or alpha <= 0.01: return
    w, h = max(1, int(im.width * s)), max(1, int(im.height * s))
    a = np.asarray(im)
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR)
    if alpha < 1: a = a.copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
    blend(frame, rgba_to_layers(Image.fromarray(a, 'RGBA')), int(cx - w / 2), int(cy - h / 2))


# ---------- fondo ----------
def make_bg(cfg, seed):
    rnd = np.random.RandomState(seed)
    BW, BH = 1240, 2240
    c1, c2, acc = [np.array(c[::-1], np.float32) for c in (cfg['c1'], cfg['c2'], cfg['acc'])]
    t = np.linspace(0, 1, BH)[:, None, None]
    bg = (c1 * (1 - t) + c2 * t) * np.ones((BH, BW, 3), np.float32)
    bg = (c1 * 0.5 + bg * 0.5)
    # manchas de color (a 1/4)
    small = np.zeros((BH // 4, BW // 4, 3), np.float32)
    for _ in range(6):
        cx, cy, r = rnd.randint(0, BW // 4), rnd.randint(0, BH // 4), rnd.randint(40, 120)
        col = acc if rnd.rand() < .5 else c2 * 1.6
        cv2.circle(small, (cx, cy), r, col.tolist(), -1, cv2.LINE_AA)
    small = cv2.GaussianBlur(small, (0, 0), 35)
    bg += cv2.resize(small, (BW, BH)) * 0.35
    if cfg['bg'] == 'stars':
        for _ in range(1400):
            x, y = rnd.randint(0, BW), rnd.randint(0, BH)
            b = rnd.rand() ** 3 * 255
            r = 1 if rnd.rand() < .9 else 2
            cv2.circle(bg, (x, y), r, (b, b, b * 1.0), -1, cv2.LINE_AA)
    elif cfg['bg'] == 'news':
        ov = bg.copy()
        for i in range(-BH, BW, 110):
            cv2.line(ov, (i, BH), (i + BH, 0), (255, 255, 255), 3, cv2.LINE_AA)
        bg = bg * 0.93 + ov * 0.07
    else:
        for _ in range(40):
            x, y, r = rnd.randint(0, BW), rnd.randint(0, BH), rnd.randint(10, 50)
            ov = bg.copy(); cv2.circle(ov, (x, y), r, (acc * 0.6).tolist(), -1, cv2.LINE_AA)
            bg = bg * 0.92 + ov * 0.08
    # viñeta
    yy, xx = np.mgrid[0:BH, 0:BW]
    d = np.sqrt(((xx - BW / 2) / BW) ** 2 + ((yy - BH / 2) / BH) ** 2)
    bg *= np.clip(1.15 - d * 1.1, 0.35, 1)[..., None]
    return np.clip(bg, 0, 255).astype(np.uint8)


# ---------- alineación de palabras con el audio ----------
def speech_regions(wav, dur):
    out = subprocess.run(['ffmpeg', '-i', wav, '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]
    se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
    sil = list(zip(ss, se + [dur] * (len(ss) - len(se))))
    regs, cur = [], 0.0
    for a, b in sil:
        if a > cur + 0.05: regs.append((cur, a))
        cur = b
    if cur < dur - 0.05: regs.append((cur, dur))
    return regs


def align(words, regs):
    wts = [len(w) + 2.5 + (4 if re.search(r'[\.\!\?]$', w) else (2 if w.endswith(',') else 0)) for w in words]
    tot = sum(wts); speech = sum(b - a for a, b in regs)

    def tmap(f):  # fracción de habla -> tiempo real
        s = f * speech
        for a, b in regs:
            if s <= b - a: return a + s
            s -= b - a
        return regs[-1][1]
    times, acc = [], 0
    for w in wts:
        st = tmap(acc / tot); acc += w; en = tmap(acc / tot)
        times.append((st, en))
    return times


def groups(words):
    gs, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) >= 3 or re.search(r'[\.\,\!\?\:]$', w) or (len(cur) >= 2 and len(''.join(words[j] for j in cur)) > 16):
            gs.append(cur); cur = []
    if cur: gs.append(cur)
    return gs


def sub_img(words, active, acc, fnt):
    txt = [re.sub(r'[\.\,\:]$', '', w).upper() for w in words]
    sp = fnt.getlength(' ')
    ws = [fnt.getlength(t) for t in txt]
    tw = sum(ws) + sp * (len(txt) - 1)
    pad = 30
    im = Image.new('RGBA', (int(tw + pad * 2), int(fnt.size * 1.5 + pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    for i, t in enumerate(txt):
        col = acc if i == active else (255, 255, 255)
        d.text((x, pad // 2), t, font=fnt, fill=col + (255,), stroke_width=9, stroke_fill=(0, 0, 0, 255))
        x += ws[i] + sp
    if im.width > 1020:
        k = 1020 / im.width
        im = im.resize((1020, int(im.height * k)), Image.LANCZOS)
    return im


def pill(txt, fnt, bg, fg, padx=34, pady=18, rad=26):
    has_e = not re.search(r'[\w¿¡]', txt.split(' ')[0])
    tw = fnt.getlength(txt.split(' ', 1)[1] if has_e else txt) + (fnt.size * 1.05 + 14 if has_e else 0)
    im = Image.new('RGBA', (int(tw + padx * 2), int(fnt.size * 1.25 + pady * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), rad, fill=bg)
    text_with_emoji(d, im, (padx, pady - fnt.size * 0.08), txt, fnt, fg)
    return im


def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def back(x):
    x = min(1, max(0, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def render(idx, wav, out, thumb):
    v = json.load(open(PROY, encoding='utf-8'))[idx - 1]
    slug, title, text = v['slug'], v['titulo'], v['guion']
    cfg = v
    acc = tuple(cfg['acc'])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav],
                               capture_output=True, text=True).stdout)
    words = text.split()
    regs = speech_regions(wav, dur)
    times = align(words, regs)
    nw = [norm(w) for w in words]
    # segmentos visuales
    segs, pos = [], 0
    seg_esc = []
    for item in cfg['seg']:
        trig, e, c = item[0], item[1], item[2]
        seg_esc.append(item[3] if len(item) > 3 else None)
        if trig:
            k = nw.index(norm(trig), pos); pos = k + 1; st = times[k][0]
        else:
            st = 0.0
        segs.append((st, e, c))
    # escenas 3D por segmento (se renderizan de 2 en 2)
    here_ = os.path.dirname(os.path.abspath(__file__))
    esc_img = [None] * len(segs)
    jobs = []
    for i, ej in enumerate(seg_esc):
        if ej:
            ej = dict(ej); ej.setdefault('samples', 14); ej.setdefault('seed', i + 1)
            if ej.get('preset', 'calle') in ('calle', 'carretera'):
                ej.setdefault('cam', [7.5, -9.5, 4.2]); ej.setdefault('mira', [-0.4, -1.8, -0.1])
            pth = os.path.splitext(out)[0] + f'_seg{i:02d}.png'
            jobs.append((i, pth, ej))
    for a in range(0, len(jobs), 2):
        procs = [(i, pth, subprocess.Popen([sys.executable, os.path.join(here_, 'escena3d.py'), json.dumps(ej), pth],
                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)) for i, pth, ej in jobs[a:a + 2]]
        for i, pth, p in procs:
            p.wait()
            im = cv2.imread(pth)
            if im is not None:
                esc_img[i] = cv2.resize(im, (int(W * 1.1), int(H * 1.1)), interpolation=cv2.INTER_AREA)
    seg_end = [segs[i + 1][0] if i + 1 < len(segs) else dur + 0.6 for i in range(len(segs))]
    yy = np.linspace(0, 1, H)[:, None]
    shade = np.clip(1 - 0.55 * np.clip((0.3 - yy) / 0.3, 0, 1) - 0.6 * np.clip((yy - 0.55) / 0.3, 0, 1), 0.3, 1)
    shade = np.repeat((shade * 255).astype(np.uint8)[:, :, None], W, axis=1).repeat(3, axis=2)

    def escena_frame(i, t):
        img = esc_img[i]; d0 = max(0.5, seg_end[i] - segs[i][0])
        p = min(1, max(0, (t - segs[i][0]) / d0))
        k = 1.0 - 0.09 * p
        bw, bh = img.shape[1], img.shape[0]
        cw, ch = int(bw * k / 1.1 * 1.0), int(bh * k / 1.1)
        cw, ch = max(W // 2, int(W * k * 1.0)), max(H // 2, int(H * k))
        x0 = (bw - cw) // 2 + int((i % 2 * 2 - 1) * 20 * p); y0 = (bh - ch) // 2
        crop = img[y0:y0 + ch, x0:x0 + cw]
        return cv2.resize(crop, (W, H), interpolation=cv2.INTER_LINEAR)
    bg = make_bg(cfg, idx)
    cover = None
    if v.get('portada'):
        pv = v['portada']
        here = os.path.dirname(os.path.abspath(__file__))
        esc = os.path.splitext(thumb)[0] + '_escena.png'
        ej = dict(pv.get('escena', {})); ej.setdefault('samples', 20)
        subprocess.run([sys.executable, os.path.join(here, 'escena3d.py'), json.dumps(ej), esc], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sys.path.insert(0, here)
        from portada import portada
        portada(esc, thumb, pv['kicker'], pv['linea1'], pv['linea2'], pv['franja'], pv.get('marca', 'lalo tv'))
        cover = cv2.imread(thumb)
    NCOV = int(0.5 * FPS) if cover is not None else 0
    # capa superior fija
    top = Image.new('RGBA', (W, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(top)
    tag = pill(cfg['tag'], font(44), acc + (255,), (15, 15, 15, 255))
    top.alpha_composite(tag, ((W - tag.width) // 2, 120))
    tf = font(78)
    lines = wrap(title.upper(), tf, 960)
    y = 120 + tag.height + 30
    for ln in lines:
        lw = tf.getlength(ln)
        d.text(((W - lw) / 2, y), ln, font=tf, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
        y += 92
    top_l = rgba_to_layers(top)
    # imágenes de segmento
    cf = font(62)
    seg_imgs = []
    for st, e, c in segs:
        em = emoji_img(e, 380)
        glow = Image.new('RGBA', (620, 620), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((60, 60, 560, 560), fill=acc + (120,))
        glow = glow.filter(ImageFilter.GaussianBlur(60))
        glow.alpha_composite(em, ((620 - em.width) // 2, (620 - em.height) // 2))
        seg_imgs.append((glow, pill(c, cf, (255, 255, 255, 240), (15, 15, 15, 255))))
    # subtítulos
    sf = font(96)
    gs = groups(words)
    gimgs = []
    for g in gs:
        ws = [words[j] for j in g]
        gimgs.append([(times[g[a]][0], sub_img(ws, a, acc, sf)) for a in range(len(g))])
    gstart = [times[g[0]][0] for g in gs]
    # partículas
    rnd = random.Random(idx)
    parts = [[rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 4), rnd.uniform(15, 60)] for _ in range(45)]
    pcol = tuple(int(v) for v in acc[::-1])

    nfr = int(math.ceil((dur + 0.6) * FPS)) + NCOV
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-i', PAD,
                           '-filter_complex', '[1:a]volume=1.0,adelay=' + str(int(NCOV * 1000 / FPS)) + ':all=1,apad=pad_dur=0.6[v];[2:a]volume=0.10[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]',
                           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out],
                          stdin=subprocess.PIPE)
    lay_cache = {}
    for fi in range(nfr):
        if fi < NCOV:
            ff.stdin.write(cover.tobytes()); continue
        t = (fi - NCOV) / FPS
        ox = int(80 + 70 * math.sin(t * 0.21))
        oy = int(160 + 150 * math.sin(t * 0.13 + 1))
        si = max(i for i, s_ in enumerate(segs) if s_[0] <= t + 1e-6)
        if esc_img[si] is not None:
            frame = escena_frame(si, t)
            lt0 = t - segs[si][0]
            if lt0 < 0.3 and si > 0 and esc_img[si - 1] is not None:
                frame = cv2.addWeighted(escena_frame(si - 1, t), 1 - lt0 / 0.3, frame, lt0 / 0.3, 0)
            frame = cv2.multiply(frame, shade, scale=1 / 255.0)
            con_esc = True
        else:
            frame = bg[oy:oy + H, ox:ox + W].copy(); con_esc = False
        for p in (parts if not con_esc else []):
            p[1] -= p[3] / FPS
            if p[1] < -10: p[1] = H + 10; p[0] = rnd.uniform(0, W)
            cv2.circle(frame, (int(p[0] + 12 * math.sin(t + p[3])), int(p[1])), int(p[2]), pcol, -1, cv2.LINE_AA)
        blend(frame, top_l, 0, 0)
        # segmento actual
        si = max(i for i, s in enumerate(segs) if s[0] <= t + 1e-6)
        lt = t - segs[si][0]
        glow, cp = seg_imgs[si]
        s = 0.55 + 0.45 * back(lt / 0.45)
        s *= 1 + 0.03 * math.sin(t * 2.2)
        if not con_esc:
            blend_scaled(frame, glow, W / 2, 880 + 14 * math.sin(t * 1.7), s)
        cs = back((lt - 0.12) / 0.4)
        if cs > 0:
            key = ('c', si)
            if key not in lay_cache: lay_cache[key] = rgba_to_layers(cp)
            if cs >= 0.999:
                blend(frame, lay_cache[key], (W - cp.width) // 2, 1150)
            else:
                blend_scaled(frame, cp, W / 2, 1150 + cp.height / 2, cs)
        # subtítulo
        gi = max([i for i, g in enumerate(gstart) if g <= t + 0.05] or [0])
        ims = gimgs[gi]
        ai = max([a for a, (st, _) in enumerate(ims) if st <= t + 0.05] or [0])
        im = ims[ai][1]
        gl = t - gstart[gi]
        if gl < 0.12:
            blend_scaled(frame, im, W / 2, 1480, 0.85 + 0.15 * ease(gl / 0.12))
        else:
            key = ('s', gi, ai)
            if key not in lay_cache: lay_cache[key] = rgba_to_layers(im)
            blend(frame, lay_cache[key], (W - im.width) // 2, int(1480 - im.height / 2))
        # barra de progreso
        cv2.rectangle(frame, (60, 1800), (W - 60, 1812), (60, 60, 60), -1)
        cv2.rectangle(frame, (60, 1800), (60 + int((W - 120) * min(1, t / dur)), 1812), pcol, -1)
        ff.stdin.write(frame.tobytes())
        if fi == int(nfr * 0.08) and thumb:
            pass
    ff.stdin.close(); ff.wait()
    # miniatura
    if thumb and cover is None:
        th = bg[160:160 + H, 80:80 + W].copy()
        tim = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(tim)
        tg = pill(cfg['tag'], font(52), acc + (255,), (15, 15, 15, 255))
        bf = font(120)
        ls = wrap(title.upper(), bf, 980)
        ytxt_end = 200 + tg.height + 40 + 138 * len(ls)
        gs_ = max(560, min(900, 1820 - ytxt_end))
        g0 = seg_imgs[0][0].resize((gs_, gs_), Image.LANCZOS)
        tim.alpha_composite(g0, ((W - gs_) // 2, max(820, ytxt_end - 40)))
        tim.alpha_composite(tg, ((W - tg.width) // 2, 180))
        y = 200 + tg.height + 40
        for i, ln in enumerate(ls):
            lw = bf.getlength(ln)
            dd.text(((W - lw) / 2, y), ln, font=bf, fill=(acc if i == len(ls) - 1 else (255, 255, 255)) + (255,),
                    stroke_width=10, stroke_fill=(0, 0, 0, 255))
            y += 138
        blend(th, rgba_to_layers(tim), 0, 0)
        cv2.imwrite(thumb, th, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return dur


if __name__ == '__main__':
    # uso: python3 render.py proyecto.json N voz.wav salida.mp4 miniatura.jpg
    PROY = sys.argv[1]
    render(int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5])
