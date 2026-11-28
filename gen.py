"""Genera imagenes de frases estilo papel.
Uso: python3 gen.py posts.json
posts.json = lista de {"file": "img/2026-11-29/josbel_06.jpg", "title": "Buenos días.",
                       "body": "linea 1\nlinea 2\n...", "mark": "Josbel Reacciona"}
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
S = "/usr/share/fonts/truetype/liberation/LiberationSerif-"
BG = (236, 224, 208)


def paper():
    noise = Image.effect_noise((W, H), 18).convert("L").filter(ImageFilter.GaussianBlur(1))
    tex = Image.merge("RGB", [noise.point(lambda v: 236 + (v - 128) * 0.15)] * 3)
    return Image.blend(Image.new("RGB", (W, H), BG), tex, 0.21)


def fit(d, text, path, size, maxw):
    while size > 30:
        f = ImageFont.truetype(path, size)
        if d.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return ImageFont.truetype(path, size)


def make(p):
    img = paper()
    d = ImageDraw.Draw(img)
    lines = p["body"].split("\n")
    ft = fit(d, p["title"], S + "Bold.ttf", 118, W - 140)
    fb = fit(d, max(lines, key=len), S + "Regular.ttf", 66, W - 160)
    fm = ImageFont.truetype(S + "Italic.ttf", 36)
    lh = int(fb.size * 1.27)
    total = ft.size + 50 + lh * len(lines)
    y = (H - total) // 2 - 20
    d.text((W / 2, y), p["title"], font=ft, fill=(20, 18, 16), anchor="mt")
    y += ft.size + 52
    for l in lines:
        d.text((W / 2, y), l, font=fb, fill=(25, 22, 20), anchor="mt")
        y += lh
    d.text((W - 50, H - 60), p["mark"], font=fm, fill=(70, 62, 55), anchor="rs")
    os.makedirs(os.path.dirname(p["file"]) or ".", exist_ok=True)
    img.save(p["file"], quality=92)


if __name__ == "__main__":
    for p in json.load(open(sys.argv[1], encoding="utf-8")):
        make(p)
        print("ok", p["file"])
