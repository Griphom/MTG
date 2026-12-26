"""Wallpapers a partir da arte keeper da AU-W-001 (Alaric).
Uso: python3 gerar_wallpapers.py <arte.jpg> <pasta-saida>
Gera: desktop 1920x1080 e celular 1080x1920, limpos e com marca."""
import sys
from PIL import Image, ImageDraw, ImageFont

ARTE, SAIDA = sys.argv[1], sys.argv[2]
SLUG = sys.argv[3] if len(sys.argv) > 3 else "alaric"
import os
os.makedirs(SAIDA, exist_ok=True)
art = Image.open(ARTE).convert("RGB")
W, H = art.size

def crop_ratio(larg, alt, foco_y=0.30):
    esc = max(larg / W, alt / H)
    nw, nh = int(W * esc + 0.5), int(H * esc + 0.5)
    im = art.resize((nw, nh), Image.LANCZOS)
    x = (nw - larg) // 2
    y = int((nh - alt) * foco_y)
    return im.crop((x, y, x + larg, y + alt))

def marca(im, titulo_f, sub_f):
    im = im.copy()
    w, h = im.size
    faixa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fp = faixa.load()
    for yy in range(h - 260, h):
        a = int(170 * (yy - (h - 260)) / 260)
        for xx in range(0, w, 4):
            for dx in range(4):
                fp[xx + dx, yy] = (0, 0, 0, a)
    im.paste(Image.alpha_composite(im.convert("RGBA"), faixa).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(im)
    t = "AURA E UMBRA"
    tw = d.textlength(t, font=titulo_f)
    d.text(((w - tw) / 2, h - 150), t, font=titulo_f, fill=(245, 238, 220))
    s = "Michel Souza • GRIPHOM"
    sw = d.textlength(s, font=sub_f)
    d.text(((w - sw) / 2, h - 78), s, font=sub_f, fill=(210, 200, 180))
    return im

FONTE = os.path.join(os.path.dirname(__file__), "..", "assets", "fontes", "Almendra-Bold.ttf")
desk = crop_ratio(1920, 1080, foco_y=0.16)
desk.save(f"{SAIDA}/wallpaper-{SLUG}-desktop.jpg", quality=92)
cel = crop_ratio(1080, 1920, foco_y=0.30)
cel.save(f"{SAIDA}/wallpaper-{SLUG}-celular.jpg", quality=92)
fd = ImageFont.truetype(FONTE, 64); fs = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 30)
marca(desk, fd, fs).save(f"{SAIDA}/wallpaper-{SLUG}-desktop-marca.jpg", quality=92)
fm = ImageFont.truetype(FONTE, 54); fsm = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 26)
marca(cel, fm, fsm).save(f"{SAIDA}/wallpaper-{SLUG}-celular-marca.jpg", quality=92)
print("wallpapers ok")
