#!/usr/bin/env python3
"""
Variante VITRAL (inspo: básicos stained-glass de Dominaria United / DMU, Scryfall).
v0.2 experimental — NÃO substitui a v0.1.
- arte do panorama recebe filtro vitral: cores chapadas (posterize+paleta),
  saturação alta e juntas de chumbo (bordas escuras) por cima
- moldura preta grossa, faixa de nome tingida na cor da mana (texto preto),
  faixa de tipo tingida embaixo — como nos básicos showcase da DMU
- símbolo vetorial grande como motivo central da arte, tingido escuro
  com halo da cor — na DMU o símbolo É o centro do vitral
Uso: python3 render_vitral.py <panorama> <slug-saida>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops

BASE = Path(__file__).resolve().parent.parent
CARD_W, CARD_H = 750, 1050
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
LANDS = [
    ("Planície", "Plains",   "W", (248, 240, 200), (120, 95, 20)),
    ("Ilha",     "Island",   "U", (170, 205, 240), (20, 70, 130)),
    ("Pântano",  "Swamp",    "B", (205, 195, 220), (70, 55, 95)),
    ("Montanha", "Mountain", "R", (245, 185, 165), (150, 45, 25)),
    ("Floresta", "Forest",   "G", (180, 230, 185), (25, 95, 45)),
]

def vitralizar(art):
    """Foto -> vitral: paleta reduzida, cor viva, chumbo nas bordas."""
    base = art.convert("RGB")
    base = ImageEnhance.Color(base).enhance(1.35)
    base = ImageEnhance.Contrast(base).enhance(1.08)
    # cores chapadas
    q = base.quantize(colors=28, method=Image.MEDIANCUT).convert("RGB")
    q = q.filter(ImageFilter.SMOOTH)
    # juntas de chumbo: bordas da imagem quantizada, dilatadas e escuras
    gray = ImageOps.grayscale(base).filter(ImageFilter.GaussianBlur(1.2))
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edges = ImageEnhance.Contrast(edges).enhance(2.2)
    lead = edges.point(lambda v: 255 if v > 42 else 0).filter(ImageFilter.MaxFilter(3))
    dark = Image.new("RGB", base.size, (18, 14, 12))
    q = Image.composite(dark, q, lead.point(lambda v: int(v * 0.82)))
    return q

def faixa(draw, box, cor, raio=14):
    draw.rounded_rectangle(box, radius=raio, fill=cor + (235,), outline=(15, 12, 10, 255), width=3)

def render(panorama_path, slug):
    pano = Image.open(panorama_path).convert("RGB")
    pw, ph = pano.size
    seg_w = pw / 5.0
    crop_w = ph * (CARD_W / CARD_H)
    outdir = BASE / "piloto-terrenos" / slug; outdir.mkdir(parents=True, exist_ok=True)
    symbols = BASE / "assets/mana/vetor"
    cards = []
    for i, (nome, nome_en, mana, cor_faixa, cor_tinta) in enumerate(LANDS):
        x0 = int(seg_w * i + seg_w / 2 - crop_w / 2)
        x0 = max(int(seg_w * i), min(int(seg_w * (i + 1) - crop_w), x0))
        art = pano.crop((x0, 0, int(x0 + crop_w), ph)).resize((CARD_W, CARD_H), Image.LANCZOS)
        art = vitralizar(art).convert("RGBA")
        # símbolo central: halo da cor + silhueta escura
        sym = Image.open(symbols / f"{mana}.png").convert("RGBA")
        alvo = 400; f = alvo / max(sym.size)
        sym = sym.resize((int(sym.size[0] * f), int(sym.size[1] * f)), Image.LANCZOS)
        halo = Image.new("RGBA", art.size, (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        cx, cy = CARD_W // 2, CARD_H // 2 - 30
        hd.ellipse([cx - 265, cy - 265, cx + 265, cy + 265], fill=cor_faixa + (70,))
        halo = halo.filter(ImageFilter.GaussianBlur(60))
        art.alpha_composite(halo)
        sombra = Image.new("RGBA", sym.size, (0, 0, 0, 0))
        sombra.paste(Image.new("RGBA", sym.size, cor_tinta + (255,)), (0, 0), sym)
        art.alpha_composite(sombra, (cx - sym.size[0] // 2 + 5, cy - sym.size[1] // 2 + 6))
        art.alpha_composite(sym, (cx - sym.size[0] // 2, cy - sym.size[1] // 2))
        d = ImageDraw.Draw(art)
        f_nome = ImageFont.truetype(SERIF_BOLD, 46)
        f_tipo = ImageFont.truetype(SERIF_BOLD, 34)
        # faixa de nome (topo) e de tipo (base), tingidas — inspo DMU
        faixa(d, [28, 26, CARD_W - 28, 96], cor_faixa)
        d.text((48, 40), nome, font=f_nome, fill=(18, 14, 10, 255))
        tipo = f"Terreno Básico — {nome}"
        faixa(d, [28, CARD_H - 104, CARD_W - 28, CARD_H - 34], cor_faixa)
        tw = d.textlength(tipo, font=f_tipo)
        d.text(((CARD_W - tw) / 2, CARD_H - 88), tipo, font=f_tipo, fill=(18, 14, 10, 255))
        # moldura preta grossa com canto arredondado
        mask = Image.new("L", (CARD_W, CARD_H), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1], radius=40, fill=255)
        final = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0)); final.paste(art, (0, 0), mask)
        fd = ImageDraw.Draw(final)
        fd.rounded_rectangle([4, 4, CARD_W - 5, CARD_H - 5], radius=38, outline=(8, 8, 8, 255), width=26)
        nome_arq = nome.lower().replace("â", "a").replace("í", "i")
        path = outdir / f"{nome_arq}.png"; final.save(path); cards.append(path)
        print("ok", path)
    tw_ = 300; th_ = int(tw_ * CARD_H / CARD_W)
    sheet = Image.new("RGB", (tw_ * 5 + 24 * 6, th_ + 48), (24, 22, 20))
    for i, p in enumerate(cards):
        t = Image.open(p).convert("RGB").resize((tw_, th_), Image.LANCZOS)
        sheet.paste(t, (24 + i * (tw_ + 24), 24))
    sheet_path = outdir / "folha-contato.jpg"; sheet.save(sheet_path, quality=92)
    print("folha:", sheet_path)

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
