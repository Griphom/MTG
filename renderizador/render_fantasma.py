#!/usr/bin/env python3
"""
Variante FANTASMA v0.3 — direção do Michel (21/12/2026):
a arte do panorama manda; o símbolo NÃO ganha medalhão opaco.
Ele entra como silhueta-fantasma sobre a arte: sombra suave +
símbolo branco transparente (marca d'água), só o contorno presente.
Base: frame da v0.1 (nome no topo, {T} e tipo na base, véus leves).
Uso: python3 render_fantasma.py <panorama> <slug-saida> [alpha 0-255]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = Path(__file__).resolve().parent.parent
CARD_W, CARD_H = 750, 1050
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
LANDS = [("Planície","W"),("Ilha","U"),("Pântano","B"),("Montanha","R"),("Floresta","G")]

def gradient_veil(w, h, top_alpha=185, flip=False):
    veil = Image.new("RGBA", (w, h), (0,0,0,0)); px = veil.load()
    for y in range(h):
        a = int(top_alpha * (1 - y/max(1,h-1)) ** 1.6)
        for x in range(w): px[x,y] = (8,6,4,a)
    return veil if not flip else veil.transpose(Image.FLIP_TOP_BOTTOM)

def silhouette(sym_path, rgb, alpha):
    sym = Image.open(sym_path).convert("RGBA")
    solid = Image.new("RGBA", sym.size, rgb + (255,))
    out = Image.new("RGBA", sym.size, (0,0,0,0))
    out.paste(solid, (0,0), sym)
    a = out.split()[3].point(lambda v: int(v * alpha/255))
    out.putalpha(a)
    return out

def render(panorama_path, slug, alpha=64):
    pano = Image.open(panorama_path).convert("RGB")
    pw, ph = pano.size; seg_w = pw/5.0; crop_w = ph * (CARD_W/CARD_H)
    outdir = BASE/"piloto-terrenos"/slug; outdir.mkdir(parents=True, exist_ok=True)
    symbols = BASE/"assets/mana/vetor"
    cards=[]
    for i,(nome,mana) in enumerate(LANDS):
        x0 = int(seg_w*i + seg_w/2 - crop_w/2)
        x0 = max(int(seg_w*i), min(int(seg_w*(i+1)-crop_w), x0))
        card = pano.crop((x0,0,int(x0+crop_w),ph)).resize((CARD_W,CARD_H), Image.LANCZOS).convert("RGBA")
        # --- símbolo fantasma: sombra + branco transparente ---
        S = 380
        branco = silhouette(symbols/f"{mana}.png", (255,255,255), alpha)
        f = S/max(branco.size); branco = branco.resize((int(branco.size[0]*f), int(branco.size[1]*f)), Image.LANCZOS)
        sombra = silhouette(symbols/f"{mana}.png", (0,0,0), 110)
        sombra = sombra.resize(branco.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
        cx, cy = CARD_W//2, CARD_H-430
        card.alpha_composite(sombra, (cx-branco.size[0]//2+7, cy-branco.size[1]//2+9))
        card.alpha_composite(branco, (cx-branco.size[0]//2, cy-branco.size[1]//2))
        # --- véus e textos (frame v0.1) ---
        card.alpha_composite(gradient_veil(CARD_W,190), (0,0))
        card.alpha_composite(gradient_veil(CARD_W,300, top_alpha=200, flip=True), (0, CARD_H-300))
        d = ImageDraw.Draw(card)
        f_nome = ImageFont.truetype(SERIF_BOLD, 54); f_tipo = ImageFont.truetype(SERIF, 36); f_regra = ImageFont.truetype(SERIF, 34)
        d.text((42,34), nome, font=f_nome, fill=(255,252,240,255), stroke_width=2, stroke_fill=(0,0,0,180))
        regra = f"{{T}}: Adicione {{{mana}}}."
        tw = d.textlength(regra, font=f_regra); d.text(((CARD_W-tw)/2, CARD_H-138), regra, font=f_regra, fill=(255,252,240,255), stroke_width=1, stroke_fill=(0,0,0,160))
        tipo = f"Terreno Básico — {nome}"
        tw = d.textlength(tipo, font=f_tipo); d.text(((CARD_W-tw)/2, CARD_H-82), tipo, font=f_tipo, fill=(235,230,215,255), stroke_width=1, stroke_fill=(0,0,0,160))
        mask = Image.new("L",(CARD_W,CARD_H),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,CARD_W-1,CARD_H-1], radius=36, fill=255)
        final = Image.new("RGBA",(CARD_W,CARD_H),(0,0,0,0)); final.paste(card,(0,0),mask)
        ImageDraw.Draw(final).rounded_rectangle([3,3,CARD_W-4,CARD_H-4], radius=34, outline=(12,10,8,255), width=6)
        nome_arq = nome.lower().replace("â","a").replace("í","i")
        path = outdir/f"{nome_arq}.png"; final.save(path); cards.append(path); print("ok", path)
    tw_=300; th_=int(tw_*CARD_H/CARD_W)
    sheet = Image.new("RGB",(tw_*5+24*6, th_+48),(24,22,20))
    for i,p in enumerate(cards):
        t = Image.open(p).convert("RGB").resize((tw_,th_), Image.LANCZOS); sheet.paste(t,(24+i*(tw_+24),24))
    sp = outdir/"folha-contato.jpg"; sheet.save(sp, quality=92); print("folha:", sp)

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 64)
