#!/usr/bin/env python3
"""
Renderizador de cartas (criaturas e demais tipos) v0.1 — Aura e Umbra.
Direção (Michel, 23/12/2026): borderless full-bleed como os terrenos,
mas com a identidade visual de uma carta de Magic de verdade:
- borda preta externa e faixa preta no rodapé com o artista
- barra de nome com custo em discos à direita
- barra de tipo com o símbolo do set (Sol da Luz) colorido pela RARIDADE
- caixa de texto com véu tingido pela identidade de cor da carta
  (ex.: Boros W/R = véu avermelhado; mono-W = véu claro quente)
- placa de poder/resistência no canto inferior direito
Uso: python3 render_carta.py AU-W-004 [--db caminho] [--arte caminho] [--saida pasta] [--foco-y 0.35]
Lê a carta do banco JSON (dados/cartas-db.json) e a arte de arte.arquivo.
"""
import sys, json, re, unicodedata, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = Path(__file__).resolve().parent.parent
CARD_W, CARD_H = 750, 1050
MARGEM = 26                      # borda preta externa
FONTE_NOME = str(BASE / "assets/fontes/Magicmedieval-pRV1.ttf")
_fonte_dir = Path("/usr/share/fonts/truetype/liberation")
SANS = str(_fonte_dir / "LiberationSans-Regular.ttf")
SANS_BOLD = str(_fonte_dir / "LiberationSans-Bold.ttf")
SANS_ITALIC = str(_fonte_dir / "LiberationSans-Italic.ttf")
DISCOS = BASE / "assets/mana/discos"
VETOR = BASE / "assets/mana/vetor"

CORES = {"W": (240, 236, 205), "U": (30, 110, 175), "B": (70, 58, 66),
         "R": (205, 45, 40), "G": (20, 115, 70)}
RARIDADE_COR = {"C": (25, 25, 25), "I": (150, 165, 178),
                "R": (201, 162, 39), "M": (226, 88, 34)}

def draw_nome_medieval(d, xy, texto, fonte, fill, tamanho=50):
    x, y = xy
    sw = max(2, tamanho // 16)
    for ch in texto:
        decomp = unicodedata.normalize("NFD", ch)
        base = decomp[0]; marcas = decomp[1:]
        adv = d.textlength(base, font=fonte)
        if base != " ":
            bbox = d.textbbox((0, 0), base, font=fonte)
            d.text((x, y), base, font=fonte, fill=fill, stroke_width=2, stroke_fill=(0, 0, 0, 190))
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

def disco(chave, s):
    """Disco de mana/custo: colorido do assets, genérico desenhado, T do assets."""
    chave = str(chave).upper()
    p = DISCOS / f"{chave}.png"
    if p.exists():
        return Image.open(p).convert("RGBA").resize((s, s), Image.LANCZOS)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.ellipse([1, 1, s-2, s-2], fill=(198, 194, 185, 255), outline=(40, 38, 34, 255), width=max(2, s//14))
    f = ImageFont.truetype(SANS_BOLD, int(s*0.62))
    tw = dd.textlength(str(chave), font=f)
    dd.text(((s-tw)/2, s*0.14), str(chave), font=f, fill=(25, 23, 20, 255))
    return im

def silhouette(sym_path, rgb, alpha=255):
    sym = Image.open(sym_path).convert("RGBA")
    solid = Image.new("RGBA", sym.size, rgb + (255,))
    out = Image.new("RGBA", sym.size, (0, 0, 0, 0))
    out.paste(solid, (0, 0), sym)
    if alpha < 255:
        out.putalpha(out.split()[3].point(lambda v: int(v * alpha / 255)))
    return out

def identidade(carta):
    sims = re.findall(r"\{([^}]*)\}", carta.get("custo") or "")
    ids = []
    for s in sims:
        for ch in s.upper():
            if ch in CORES and ch not in ids:
                ids.append(ch)
    return ids or ["W"]

def mistura(ids, escurecer=1.0):
    cs = [CORES[i] for i in ids]
    m = tuple(sum(c[k] for c in cs) / len(cs) for k in range(3))
    return tuple(int(v * escurecer) for v in m)

def barra(card, y0, y1, ids, alpha=225):
    """Barra (nome/tipo) com gradiente horizontal tingido pela identidade."""
    x0, x1 = MARGEM + 8, CARD_W - MARGEM - 8
    w, h = x1 - x0, y1 - y0
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = grad.load()
    c_ini = mistura(ids, 0.42); c_fim = mistura(list(reversed(ids)), 0.30)
    for x in range(w):
        t = x / max(1, w - 1)
        cor = tuple(int(c_ini[k] + (c_fim[k] - c_ini[k]) * t) for k in range(3))
        for y in range(h):
            px[x, y] = cor + (alpha,)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w-1, h-1], radius=16, fill=255)
    card.paste(grad, (x0, y0), m)
    d = ImageDraw.Draw(card)
    borda = mistura(ids, 0.95)
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, outline=borda + (255,), width=3)

def tokenizar(texto):
    partes = re.split(r"(\{[^}]*\})", texto or "")
    toks = []
    for p in partes:
        if p.startswith("{") and p.endswith("}"):
            toks.append(("sym", p[1:-1]))
        else:
            for w in p.split(" "):
                if w:
                    toks.append(("txt", w))
    return toks

def desenha_texto(card, carta, x0, y0, x1, y1, ids):
    """Texto de regras com símbolos inline; encolhe a fonte até caber."""
    veil = Image.new("RGBA", (x1-x0, y1-y0), (0, 0, 0, 0))
    px = veil.load()
    base = mistura(ids, 0.30)
    for yy in range(y1-y0):
        t = yy / max(1, (y1-y0)-1)
        a = int(198 + 34 * t)
        for xx in range(x1-x0):
            px[xx, yy] = base + (a,)
    m = Image.new("L", veil.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, veil.size[0]-1, veil.size[1]-1], radius=14, fill=255)
    card.paste(veil, (x0, y0), m)
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=mistura(ids, 0.9) + (255,), width=2)

    paragrafos = []
    kw = (carta.get("palavras_chave") or "").strip()
    if kw:
        paragrafos.append(kw)
    if carta.get("texto"):
        paragrafos.append(carta["texto"].strip())
    flavor = (carta.get("flavor") or "").strip()

    for tam in (31, 29, 27, 25, 23):
        f = ImageFont.truetype(SANS, tam)
        f_fl = ImageFont.truetype(SANS_ITALIC, tam - 2)
        ds = int(tam * 0.92)  # tamanho do disco inline
        linhas = []           # (lista de (tipo, valor, largura), altura)
        largura_max = (x1 - x0) - 36
        for pi, par in enumerate(paragrafos):
            linha = []; lw = 0
            for tipo, val in tokenizar(par):
                w = ds if tipo == "sym" else d.textlength(val, font=f)
                esp = 0 if lw == 0 else d.textlength(" ", font=f)
                if lw > 0 and lw + esp + w > largura_max:
                    linhas.append(linha); linha = []; lw = 0; esp = 0
                linha.append((tipo, val, w)); lw += esp + w
            if linha:
                linhas.append(linha)
            linhas.append(None)  # quebra de parágrafo
        if linhas and linhas[-1] is None:
            linhas.pop()
        alt_linha = tam + 9
        total = len([l for l in linhas if l is not None]) * alt_linha + len([l for l in linhas if l is None]) * 12
        if flavor:
            total += 14 + (tam - 2) + 8
        if total <= (y1 - y0) - 28:
            break
    y = y0 + 15
    for item in linhas:
        if item is None:
            y += 12; continue
        x = x0 + 18
        for tipo, val, w in item:
            if tipo == "sym":
                card.alpha_composite(disco(val, ds), (int(x), int(y + (alt_linha - ds) / 2 - 3)))
                x += ds
            else:
                if x > x0 + 18:
                    x += d.textlength(" ", font=f)
                d.text((x, y), val, font=f, fill=(250, 248, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 120))
                x += w
        y += alt_linha
    if flavor:
        y += 12
        d.text((x0 + 18, y), flavor, font=f_fl, fill=(238, 234, 220, 235))

def render(carta, arte_path, saida, foco_y=None):
    ids = identidade(carta)
    card = Image.new("RGBA", (CARD_W, CARD_H), (8, 8, 8, 255))
    # arte full-bleed dentro da borda preta
    art = Image.open(arte_path).convert("RGB")
    iw, ih = CARD_W - 2*MARGEM, 958 - MARGEM
    esc = max(iw / art.size[0], ih / art.size[1])
    art = art.resize((int(art.size[0]*esc + 0.5), int(art.size[1]*esc + 0.5)), Image.LANCZOS)
    fx = (carta.get("arte", {}).get("foco") or {}).get("x", 0.5)
    fy = foco_y if foco_y is not None else (carta.get("arte", {}).get("foco") or {}).get("y", 0.38)
    cx = int(art.size[0] * fx - iw/2); cy = int(art.size[1] * fy - ih/2)
    cx = max(0, min(art.size[0]-iw, cx)); cy = max(0, min(art.size[1]-ih, cy))
    card.paste(art.crop((cx, cy, cx+iw, cy+ih)), (MARGEM, MARGEM))
    d = ImageDraw.Draw(card)
    # barra de nome + custo
    barra(card, 40, 108, ids)
    d = ImageDraw.Draw(card)
    custo = re.findall(r"\{([^}]*)\}", carta.get("custo") or "")
    ds = 42
    x_custo = CARD_W - MARGEM - 26 - len(custo)*ds - (len(custo)-1)*5
    xc = x_custo
    for s in custo:
        card.alpha_composite(disco(s, ds), (int(xc), 53)); xc += ds + 5
    f_nome = ImageFont.truetype(FONTE_NOME, 47)
    nome = carta["nome"]
    while draw_nome_medieval(ImageDraw.Draw(Image.new("RGBA", (10, 10))), (0, 0), nome, f_nome, (0, 0, 0, 0), 47) > (x_custo - 70) and f_nome.size > 30:
        f_nome = ImageFont.truetype(FONTE_NOME, f_nome.size - 3)
    draw_nome_medieval(d, (MARGEM + 28, 52), nome, f_nome, (255, 252, 240, 255), f_nome.size)
    # barra de tipo + símbolo do set (Sol da Luz, cor = raridade)
    barra(card, 640, 704, ids)
    d = ImageDraw.Draw(card)
    f_tipo = ImageFont.truetype(SANS_BOLD, 32)
    tipo = carta.get("tipo") or ""
    tipo_txt = (f"Criatura — {tipo}" if carta.get("poder") is not None and "Criatura" not in tipo else tipo)
    d.text((MARGEM + 28, 655), tipo_txt, font=f_tipo, fill=(255, 252, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 170))
    rar = (carta.get("raridade") or "C").upper()
    sol = silhouette(VETOR / "W.png", RARIDADE_COR.get(rar, (25, 25, 25)))
    ss = 46; sol = sol.resize((ss, int(ss * sol.size[1] / sol.size[0])), Image.LANCZOS)
    sombra = silhouette(VETOR / "W.png", (0, 0, 0)); sombra = sombra.resize(sol.size, Image.LANCZOS)
    card.alpha_composite(sombra, (CARD_W - MARGEM - 30 - sol.size[0] + 2, 649 + 2))
    card.alpha_composite(sol, (CARD_W - MARGEM - 30 - sol.size[0], 649))
    # caixa de texto
    desenha_texto(card, carta, MARGEM + 8, 712, CARD_W - MARGEM - 8, 946, ids)
    d = ImageDraw.Draw(card)
    # placa P/T
    if carta.get("poder") is not None:
        pt = f"{carta['poder']}/{carta['resistencia']}"
        f_pt = ImageFont.truetype(SANS_BOLD, 42)
        tw = d.textlength(pt, font=f_pt)
        x0p, y0p = CARD_W - MARGEM - 30 - tw - 36, 906
        d.rounded_rectangle([x0p, y0p, CARD_W - MARGEM - 6, 962], radius=12,
                            fill=mistura(ids, 0.35) + (255,), outline=mistura(ids, 0.95) + (255,), width=3)
        d.text((x0p + 18, y0p + 5), pt, font=f_pt, fill=(255, 252, 240, 255))
    # rodapé sobre a faixa preta: artista à esquerda, id/marca à direita
    f_rod = ImageFont.truetype(SANS, 22)
    artista = carta.get("artista") or "Falco"
    d.text((MARGEM + 4, 996), f"Artista: {artista}", font=f_rod, fill=(235, 232, 222, 235))
    marca = f"{carta['id']} • Aura e Umbra • PT"
    tw = d.textlength(marca, font=f_rod)
    d.text((CARD_W - MARGEM - 4 - tw, 996), marca, font=f_rod, fill=(235, 232, 222, 200))
    # contorno final arredondado
    mask = Image.new("L", (CARD_W, CARD_H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, CARD_W-1, CARD_H-1], radius=36, fill=255)
    final = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    final.paste(card, (0, 0), mask)
    saida.parent.mkdir(parents=True, exist_ok=True)
    final.save(saida)
    print("ok", saida)

if __name__ == "__main__":
    args = sys.argv[1:]
    cid = args[0]
    opt = {}
    i = 1
    while i < len(args):
        if args[i].startswith("--"):
            opt[args[i][2:]] = args[i+1]; i += 2
        else:
            i += 1
    db_path = Path(opt.get("db", BASE / "dados" / "cartas-db.json"))
    d = json.load(open(db_path))
    cartas = d["cartas"] if isinstance(d, dict) else d
    carta = next(c for c in cartas if c["id"] == cid)
    arte = Path(opt.get("arte") or (BASE / carta["arte"]["arquivo"]))
    saida = Path(opt.get("saida", BASE / "cartas-geradas")) / f"{cid}.png"
    render(carta, arte, saida, float(opt["foco-y"]) if "foco-y" in opt else None)
