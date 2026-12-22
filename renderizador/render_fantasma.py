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
FONTE_NOME = str(BASE / "assets/fontes/Magicmedieval-pRV1.ttf")  # fonte medieval do Michel, só p/ nome
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"       # corpo limpo (Arial-like)
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
ARTISTA = "Falco"  # ilustração dos panoramas (Flow, por Falco)
LANDS = [("Planície","W"),("Ilha","U"),("Pântano","B"),("Montanha","R"),("Floresta","G")]

def gradient_veil(w, h, top_alpha=185, flip=False):
    veil = Image.new("RGBA", (w, h), (0,0,0,0)); px = veil.load()
    for y in range(h):
        a = int(top_alpha * (1 - y/max(1,h-1)) ** 1.6)
        for x in range(w): px[x,y] = (8,6,4,a)
    return veil if not flip else veil.transpose(Image.FLIP_TOP_BOTTOM)


import unicodedata, math
def draw_nome_medieval(d, xy, texto, fonte, fill, tamanho=56):
    """Desenha o nome na fonte medieval, que NÃO tem acentos nem ç:
    decompõe cada letra (NFD) e desenha o sinal à mão, como vetor."""
    x, y = xy
    sw = max(2, tamanho // 16)
    for ch in texto:
        decomp = unicodedata.normalize("NFD", ch)
        base = decomp[0]; marcas = decomp[1:]
        adv = d.textlength(base, font=fonte) if base != " " else d.textlength(" ", font=fonte)
        if base != " ":
            bbox = d.textbbox((0, 0), base, font=fonte)
            d.text((x, y), base, font=fonte, fill=fill, stroke_width=2, stroke_fill=(0,0,0,180))
            cx = x + adv / 2; topo = y + bbox[1]
            for m in marcas:
                nome_m = unicodedata.name(m, "")
                if "ACUTE" in nome_m:
                    d.line([cx - tamanho*0.10, topo - tamanho*0.06, cx + tamanho*0.12, topo - tamanho*0.24], fill=fill, width=sw)
                elif "GRAVE" in nome_m:
                    d.line([cx + tamanho*0.10, topo - tamanho*0.06, cx - tamanho*0.12, topo - tamanho*0.24], fill=fill, width=sw)
                elif "CIRCUMFLEX" in nome_m:
                    d.line([cx - tamanho*0.16, topo - tamanho*0.10, cx, topo - tamanho*0.26], fill=fill, width=sw)
                    d.line([cx, topo - tamanho*0.26, cx + tamanho*0.16, topo - tamanho*0.10], fill=fill, width=sw)
                elif "TILDE" in nome_m:
                    pts = [(cx - tamanho*0.18 + i * tamanho*0.045, topo - tamanho*0.16 + math.sin(i * 1.6) * tamanho*0.045) for i in range(9)]
                    d.line(pts, fill=fill, width=sw)
                elif "CEDILLA" in nome_m:
                    by = y + bbox[3]
                    d.line([cx, by - tamanho*0.02, cx, by + tamanho*0.10], fill=fill, width=sw)
                    d.line([cx, by + tamanho*0.10, cx - tamanho*0.10, by + tamanho*0.16], fill=fill, width=sw)
        x += adv
    return x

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
        f_nome = ImageFont.truetype(FONTE_NOME, 56)
        f_tipo = ImageFont.truetype(SANS_BOLD, 35); f_regra = ImageFont.truetype(SANS, 35)
        f_rodape = ImageFont.truetype(SANS, 23)
        draw_nome_medieval(d, (42,30), nome, f_nome, (255,252,240,255), 56)
        # regra com símbolos de verdade: [T]: Adicione [mana].  (ícones inline, sem "{T}" escrito)
        discos = BASE / "assets/mana/discos"
        def disco(chave, s=36):
            im = Image.open(discos / f"{chave}.png").convert("RGBA").resize((s, s), Image.LANCZOS)
            return im
        seg_txt = ": Adicione "
        w_txt = d.textlength(seg_txt, font=f_regra); w_fim = d.textlength(".", font=f_regra)
        total = 36 + w_txt + 36 + w_fim
        x = (CARD_W - total) / 2; y_regra = CARD_H - 152
        card.alpha_composite(disco("T"), (int(x), y_regra)); x += 36
        d.text((x, y_regra + 1), seg_txt, font=f_regra, fill=(255,252,240,255), stroke_width=1, stroke_fill=(0,0,0,160)); x += w_txt
        card.alpha_composite(disco(mana), (int(x), y_regra)); x += 36
        d.text((x, y_regra + 1), ".", font=f_regra, fill=(255,252,240,255), stroke_width=1, stroke_fill=(0,0,0,160))
        d = ImageDraw.Draw(card)
        tipo = f"Terreno Básico — {nome}"
        tw = d.textlength(tipo, font=f_tipo); d.text(((CARD_W-tw)/2, CARD_H-102), tipo, font=f_tipo, fill=(235,230,215,255), stroke_width=1, stroke_fill=(0,0,0,160))
        # rodapé: artista à esquerda, marca à direita
        d.text((42, CARD_H-52), f"Artista: {ARTISTA}", font=f_rodape, fill=(255,252,240,215), stroke_width=1, stroke_fill=(0,0,0,150))
        marca = "Aura e Umbra • GRIPHOM"
        tw = d.textlength(marca, font=f_rodape); d.text((CARD_W-42-tw, CARD_H-52), marca, font=f_rodape, fill=(255,252,240,170), stroke_width=1, stroke_fill=(0,0,0,150))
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
