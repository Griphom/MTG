#!/usr/bin/env python3
"""
Renderizador Griphom — Piloto Terrenos Básicos v0.1
Lê um panorama 4:1, fatia em 5 (W U B R G), reenquadra cada fatia
para carta 5:7 (750x1050) com ponto focal configurável, e compõe
o frame borderless: nome no topo, tipo embaixo, símbolo de mana
em vitral e a linha {T}: Adicione {X}.
Uso: python3 render_terrenos.py <panorama> <slug-saida>
"""
import sys, json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = Path(__file__).resolve().parent.parent
CARD_W, CARD_H = 750, 1050
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

LANDS = [
    # nome, subtipo, mana, cor vitral, cor texto simbolo
    ("Planície",  "Planície", "W", (246, 231, 166)),
    ("Ilha",      "Ilha",     "U", ( 90, 165, 225)),
    ("Pântano",   "Pântano",  "B", ( 150, 135, 165)),
    ("Montanha",  "Montanha", "R", ( 235, 120,  85)),
    ("Floresta",  "Floresta", "G", ( 110, 195, 120)),
]

def extract_symbols():
    """Extrai os 5 símbolos da folha enviada pelo Michel (fundo branco -> alpha).
    Fallback apenas: se as silhuetas vetoriais (assets/mana/vetor/) existirem,
    elas mandam e esta extração é pulada."""
    if (BASE / "assets/mana/vetor/W.png").exists():
        return BASE / "assets/mana"
    src = BASE.parent / "user/media_library/image/image-ead0a4d0.png"
    if not src.exists():
        return BASE / "assets/mana"
    im = Image.open(src).convert("RGB")
    W, H = im.size
    # caixas aproximadas (x0,y0,x1,y1 em fração) por símbolo
    boxes = {
        "W": (0.38, 0.05, 0.60, 0.30),  # sol
        "G": (0.08, 0.30, 0.30, 0.53),  # árvore
        "U": (0.69, 0.30, 0.86, 0.53),  # gota
        "R": (0.18, 0.64, 0.38, 0.89),  # chama
        "B": (0.49, 0.64, 0.70, 0.89),  # caveira
    }
    outdir = BASE / "assets/mana"; outdir.mkdir(parents=True, exist_ok=True)
    for key, (x0, y0, x1, y1) in boxes.items():
        crop = im.crop((int(W*x0), int(H*y0), int(W*x1), int(H*y1))).convert("L")
        # branco -> transparente, preto -> sólido
        alpha = crop.point(lambda v: 255 if v < 160 else 0)
        bbox = alpha.getbbox()
        if bbox: alpha = alpha.crop(bbox)
        sym = Image.new("RGBA", alpha.size, (15, 12, 10, 255))
        sym.putalpha(alpha)
        sym.save(outdir / f"{key}.png")
    return outdir

def stained_glass(size, base_color, seed=7):
    """Círculo de vitral: cacos em tons da cor base, juntas escuras."""
    rnd = random.Random(seed)
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = s // 2
    # fundo
    d.ellipse([0, 0, s-1, s-1], fill=base_color + (255,))
    # cacos: setores a partir do centro com variação de brilho
    n = 9
    for i in range(n):
        a0 = (360 / n) * i + rnd.uniform(-8, 8)
        a1 = (360 / n) * (i + 1) + rnd.uniform(-8, 8)
        f = rnd.uniform(0.78, 1.18)
        col = tuple(max(0, min(255, int(c * f))) for c in base_color) + (255,)
        d.pieslice([-s*0.05, -s*0.05, s*1.05, s*1.05], a0, a1, fill=col)
    # um anel de junta, discreto
    rr = s*0.36
    d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], outline=(30, 25, 20, 90), width=max(2, s//110))
    # juntas radiais
    for i in range(n):
        a = math.radians((360 / n) * i)
        d.line([cx, cy, cx + math.cos(a)*s*0.55, cy + math.sin(a)*s*0.55], fill=(30, 25, 20, 90), width=max(2, s//90))
    # máscara circular + borda
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, s-1, s-1], fill=255)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0)); out.paste(img, (0, 0), mask)
    ImageDraw.Draw(out).ellipse([2, 2, s-3, s-3], outline=(25, 20, 15, 255), width=max(4, s//45))
    return out

def gradient_veil(w, h, top_alpha=185, flip=False):
    veil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = veil.load()
    for y in range(h):
        t = y / max(1, h - 1)
        a = int(top_alpha * (1 - t) ** 1.6)
        for x in range(w):
            px[x, y] = (8, 6, 4, a)
    return veil if not flip else veil.transpose(Image.FLIP_TOP_BOTTOM)

def render(panorama_path, slug, focals):
    pano = Image.open(panorama_path).convert("RGB")
    pw, ph = pano.size
    seg_w = pw / 5.0
    # largura da fatia reenquadrada p/ 5:7 na altura cheia
    crop_w = ph * (CARD_W / CARD_H)
    outdir = BASE / "piloto-terrenos" / slug; outdir.mkdir(parents=True, exist_ok=True)
    symbols = BASE / "assets/mana"
    cards = []
    for i, (nome, subtipo, mana, cor) in enumerate(LANDS):
        focal = focals[i] if i < len(focals) else 0.5
        seg_center = seg_w * i + seg_w / 2
        x0 = int(max(seg_w * i, min(seg_w * (i + 1) - crop_w, seg_center + (focal - 0.5) * seg_w - crop_w / 2)))
        art = pano.crop((x0, 0, int(x0 + crop_w), ph)).resize((CARD_W, CARD_H), Image.LANCZOS)
        card = art.convert("RGBA")
        # véus topo e base
        card.alpha_composite(gradient_veil(CARD_W, 190), (0, 0))
        card.alpha_composite(gradient_veil(CARD_W, 300, top_alpha=200, flip=True), (0, CARD_H - 300))
        d = ImageDraw.Draw(card)
        f_nome = ImageFont.truetype(SERIF_BOLD, 54)
        f_tipo = ImageFont.truetype(SERIF, 36)
        f_regra = ImageFont.truetype(SERIF, 34)
        # nome
        d.text((42, 34), nome, font=f_nome, fill=(255, 252, 240, 255),
               stroke_width=2, stroke_fill=(0, 0, 0, 180))
        # símbolo em vitral, centro-baixo
        S = 300
        glass = stained_glass(S, cor, seed=hash(mana) % 999)
        _vetor = symbols / "vetor" / f"{mana}.png"
        sym = Image.open(_vetor if _vetor.exists() else symbols / f"{mana}.png").convert("RGBA")
        _alvo = int(S*0.66); _f = _alvo / max(sym.size)
        sym = sym.resize((max(1,int(sym.size[0]*_f)), max(1,int(sym.size[1]*_f))), Image.LANCZOS)
        card.alpha_composite(glass, ((CARD_W - S)//2, CARD_H - 470))
        card.alpha_composite(sym, ((CARD_W - sym.size[0])//2, CARD_H - 470 + (S - sym.size[1])//2))
        # regra
        regra = f"{{T}}: Adicione {{{mana}}}."
        tw = d.textlength(regra, font=f_regra)
        d.text(((CARD_W - tw)/2, CARD_H - 138), regra, font=f_regra, fill=(255, 252, 240, 255),
               stroke_width=1, stroke_fill=(0, 0, 0, 160))
        # linha de tipo
        tipo = f"Terreno Básico — {subtipo}"
        tw = d.textlength(tipo, font=f_tipo)
        d.text(((CARD_W - tw)/2, CARD_H - 82), tipo, font=f_tipo, fill=(235, 230, 215, 255),
               stroke_width=1, stroke_fill=(0, 0, 0, 160))
        # borda fina + cantos arredondados
        mask = Image.new("L", (CARD_W, CARD_H), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, CARD_W-1, CARD_H-1], radius=36, fill=255)
        final = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0)); final.paste(card, (0, 0), mask)
        ImageDraw.Draw(final).rounded_rectangle([3, 3, CARD_W-4, CARD_H-4], radius=34, outline=(12, 10, 8, 255), width=6)
        nome_arq = nome.lower().replace("â", "a").replace("í", "i")
        path = outdir / f"{nome_arq}.png"; final.save(path)
        cards.append(path)
        print("ok", path)
    # folha de contato
    thumb_w = 300; thumb_h = int(thumb_w * CARD_H / CARD_W)
    sheet = Image.new("RGB", (thumb_w * 5 + 24 * 6, thumb_h + 48), (24, 22, 20))
    for i, p in enumerate(cards):
        t = Image.open(p).convert("RGB").resize((thumb_w, thumb_h), Image.LANCZOS)
        sheet.paste(t, (24 + i * (thumb_w + 24), 24))
    sheet_path = outdir / "folha-contato.jpg"; sheet.save(sheet_path, quality=92)
    print("folha:", sheet_path)

if __name__ == "__main__":
    extract_symbols()
    pano = sys.argv[1]; slug = sys.argv[2]
    focals = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0.5]*5
    render(pano, slug, focals)
