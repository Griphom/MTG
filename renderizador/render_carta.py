#!/usr/bin/env python3
"""
Renderizador de cartas v0.2 — Aura e Umbra.
Correções do Michel (23/12/2026) sobre a v0.1:
1) P/T centralizado na placa.
2) Caixa de texto com +10% de transparência e 3 áreas de espaçamento
   dinâmico (habilidades / efeitos / flavour): área ausente cede espaço
   às outras; com as 3 áreas, a fonte cai 1pt.
3) Barras de nome e de tipo um pouco mais largas que a caixa de texto;
   barra de nome com 5% de transparência; carta lendária ganha ornamento
   dourado na barra de nome (moldura dupla, losangos e coroa).
4) Fonte do nome com acentos nativos: Almendra Bold (sem remendo manual).
5) Preto só no rodapé: faixa preta de curva suave que some nos cantos
   (profundidade), sem moldura preta em volta da carta.
Mantido da v0.1: borda/faixa com artista no rodapé, custo em discos,
símbolo do set (Sol da Luz) colorido pela raridade, véu tingido pela
identidade de cor.
Uso: python3 render_carta.py AU-W-004 [--db caminho] [--arte caminho] [--saida pasta] [--foco-y 0.35]
"""
import sys, json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
CARD_W, CARD_H = 750, 1050
FONTE_NOME = str(BASE / "assets/fontes/Almendra-Bold.ttf")
_fonte_dir = Path("/usr/share/fonts/truetype/liberation")
SANS = str(_fonte_dir / "LiberationSans-Regular.ttf")
SANS_BOLD = str(_fonte_dir / "LiberationSans-Bold.ttf")
SANS_ITALIC = str(_fonte_dir / "LiberationSans-Italic.ttf")
DISCOS = BASE / "assets/mana/discos"
VETOR = BASE / "assets/mana/vetor"

CORES = {"W": (240, 236, 205), "U": (30, 110, 175), "B": (70, 58, 66),
         "R": (205, 45, 40), "G": (20, 115, 70)}
RARIDADE_COR = {"C": (246, 246, 240), "I": (150, 165, 178),
                "R": (201, 162, 39), "M": (226, 88, 34), "E": (255, 255, 255)}
REVISAR_TEXTO = []  # ids cuja fonte encostou no piso (revisar redação depois)
OURO = (212, 175, 55)

def disco(chave, s):
    chave = str(chave).upper()
    if chave.isdigit():
        p = DISCOS / f"N{chave}.png"   # genérico em SVG (vetor/generico-N.svg)
        if p.exists():
            return Image.open(p).convert("RGBA").resize((s, s), Image.LANCZOS)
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


# raridade Epica (E): Sol da Luz com degrade prismatico vertical (branco, azul, violeta, vermelho, verde) + nucleo branco
CORES_PRISMA = [(240, 236, 205), (30, 110, 175), (122, 63, 165), (205, 45, 40), (20, 115, 70)]


def sol_prismatico(largura):
    sym = Image.open(VETOR / "W.png").convert("RGBA")
    alt = int(largura * sym.size[1] / sym.size[0])
    sym = sym.resize((largura, alt), Image.LANCZOS)
    grad = Image.new("RGBA", (largura, alt), (0, 0, 0, 0))
    dg = ImageDraw.Draw(grad)
    n = len(CORES_PRISMA)
    for y in range(alt):
        t = y / max(alt - 1, 1) * (n - 1)
        i = min(int(t), n - 2)
        f = t - i
        c0, c1 = CORES_PRISMA[i], CORES_PRISMA[i + 1]
        rgb = tuple(int(c0[k] + (c1[k] - c0[k]) * f) for k in range(3))
        dg.line([(0, y), (largura, y)], fill=rgb + (255,))
    out = Image.new("RGBA", (largura, alt), (0, 0, 0, 0))
    out.paste(grad, (0, 0), sym)
    cx, cy = largura // 2, alt // 2
    brilho = Image.new("RGBA", (largura, alt), (0, 0, 0, 0))
    db = ImageDraw.Draw(brilho)
    raio = max(largura, alt) * 0.38
    for passo in range(12, 0, -1):
        r = raio * passo / 12
        alfa = int(220 * (1 - passo / 12) ** 2) + 20
        db.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, alfa))
    nucleo = Image.composite(brilho, Image.new("RGBA", brilho.size, (0, 0, 0, 0)), out.split()[3])
    out.alpha_composite(nucleo)
    return out

def identidade(carta):
    # Moldura explicita no banco (ex.: artefatos da Power 9 com cor U):
    # sobrepoe a identidade do custo, sem tocar nas outras cartas.
    mold = carta.get('moldura')
    if mold:
        ids = [ch for ch in str(mold).upper() if ch in CORES]
        if ids:
            return ids
    sims = re.findall(r"\{([^}]*)\}", carta.get("custo") or "")
    ids = []
    for s in sims:
        for ch in s.upper():
            if ch in CORES and ch not in ids:
                ids.append(ch)
    return ids

def mistura(ids, escurecer=1.0):
    if not ids:
        return tuple(int(v * escurecer) for v in (150, 135, 115))
    cs = [CORES[i] for i in ids]
    m = tuple(sum(c[k] for c in cs) / len(cs) for k in range(3))
    return tuple(int(v * escurecer) for v in m)

def tinta(ids):
    """Regra do Michel (23/12): 2 cores = degradê entre elas; 3+ cores =
    dourado; 0 cores/incolor = cinza-marrom claro; 1 cor = tom dela."""
    if len(ids) >= 3:
        return (150, 122, 42), (112, 90, 26), (120, 98, 34)
    if len(ids) == 2:
        a = tuple(int(v * 0.48) for v in CORES[ids[0]])
        b = tuple(int(v * 0.48) for v in CORES[ids[1]])
        base = tuple(int((a[k] + b[k]) / 2) for k in range(3))
        return a, b, base
    if len(ids) == 1:
        c = CORES[ids[0]]
        return (tuple(int(v * 0.44) for v in c), tuple(int(v * 0.32) for v in c),
                tuple(int(v * 0.30) for v in c))
    return (122, 110, 94), (96, 86, 72), (104, 94, 80)

def cor_clara(ids, fator=1.0):
    """Tom claro da identidade (ornamento lendário): 3+ cores = dourado;
    2 cores = as duas claras; 1 cor = ela clara; 0 = marrom claro."""
    def clareia(c, f=1.55):
        return tuple(min(255, int(v * f + 28)) for v in c)
    if len(ids) >= 3:
        return clareia((212, 175, 55), 1.15), clareia((212, 175, 55), 0.95)
    if len(ids) == 2:
        return clareia(CORES[ids[0]]), clareia(CORES[ids[1]])
    if len(ids) == 1:
        c = clareia(CORES[ids[0]])
        return c, tuple(int(v * 0.88) for v in c)
    return (206, 196, 180), (178, 168, 150)

def desenha_ornamento(card, ids):
    """Ornamento lendário ATRÁS da barra de nome (pedido do Michel, 23/12):
    placa do tamanho das barras, com coroa e ondas no topo e sainha embaixo,
    nas cores da identidade da carta (mono-W branca, Boros degradê W/R,
    3+ dourada), com transparência pra arte aparecer através.
    Desenhado em 2x e reduzido (anti-serrilhado)."""
    import math as _m
    from PIL import ImageFilter, ImageChops
    SS = 2
    LW, LH = CARD_W * SS, 170 * SS
    ca, cb = cor_clara(ids)
    escuro = (110, 85, 24) if len(ids) >= 3 else tuple(int(v * 0.5) for v in mistura(ids, 0.95))
    X0, X1, YT, YB = 14 * SS, 736 * SS, 14 * SS, 96 * SS   # a placa SUBSTITUI a barra: mesmo rodapé (96)
    # silhueta: placa de topo ondulado + coroa, numa máscara
    mask = Image.new("L", (LW, LH), 0)
    mp = mask.load()
    for x in range(X0, X1):
        t = (x - X0) / max(1, (X1 - X0 - 1))
        onda = int((3 + 3 * _m.sin(t * _m.pi * 5)) * SS)
        # arremate das pontas: o topo desce em curva nos cantos (nada de recorte saliente)
        dist_end = min(x - X0, X1 - 1 - x) / SS
        lift = int(((16 - dist_end) ** 2) / 16 * 0.9 * SS) if dist_end < 16 else 0
        for y in range(YT + onda + lift, YB):
            mp[x, y] = 255
    dm = ImageDraw.Draw(mask)
    cx = (X0 + X1) // 2
    dm.polygon([(cx - 26 * SS, YT + 6 * SS), (cx - 26 * SS, YT - 10 * SS), (cx - 13 * SS, YT + 1 * SS),
                (cx, YT - 13 * SS), (cx + 13 * SS, YT + 1 * SS), (cx + 26 * SS, YT - 10 * SS),
                (cx + 26 * SS, YT + 6 * SS)], fill=255)
    dm.rounded_rectangle([X0, YB - 18 * SS, X1, YB], radius=16 * SS, fill=255)
    # corta os cantos inferiores (nada de pontas quadradas sobrando embaixo)
    for bx, sinal in ((X0, 1), (X1, -1)):
        ccx, ccy, rr = bx + sinal * 16 * SS, YB - 16 * SS, 16 * SS
        for x in range(min(bx, ccx) - 1, max(bx, ccx) + 2):
            for y in range(YB - 18 * SS, YB + 1):
                if (x - ccx) ** 2 + (y - ccy) ** 2 > rr ** 2 and ((sinal > 0 and x < ccx) or (sinal < 0 and x > ccx)) and y > ccy:
                    mp[x, y] = 0
    # pontais laterais ornamentais (como a borda de referência): a placa termina em
    # ponta no meio da lateral, não em canto reto
    ym = (YT + YB) // 2 + 4 * SS
    dm.polygon([(X0 + 4 * SS, ym - 20 * SS), (X0 - 10 * SS, ym), (X0 + 4 * SS, ym + 20 * SS)], fill=255)
    dm.polygon([(X1 - 4 * SS, ym - 20 * SS), (X1 + 10 * SS, ym), (X1 - 4 * SS, ym + 20 * SS)], fill=255)
    # drop shadow: silhueta deslocada, borrada e escurecida
    sombra_mask = ImageChops.offset(mask, 4 * SS, 5 * SS).filter(ImageFilter.GaussianBlur(3 * SS))
    preto = Image.new("RGBA", (LW, LH), (0, 0, 0, 255))
    preto.putalpha(sombra_mask.point(lambda v: int(v * 0.55)))
    # placa com degradê da identidade, recortada pela silhueta
    lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    px = lay.load()
    for x in range(X0 - 12 * SS, X1 + 12 * SS):
        t = min(1.0, max(0.0, (x - X0) / max(1, (X1 - X0 - 1))))
        cor = tuple(int(ca[k] + (cb[k] - ca[k]) * t) for k in range(3))
        for y in range(0, YB):
            px[x, y] = cor + (153,)   # alpha das barras (40% opaco): a arte respira igual
    lay.putalpha(ImageChops.multiply(lay.split()[3], mask))
    base = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    base.alpha_composite(preto)
    base.alpha_composite(lay)
    d = ImageDraw.Draw(base)
    # borda externa (tamanho da barra) e interna (levemente menor, dentro da moldura)
    d.rounded_rectangle([X0, YT + 4 * SS, X1, YB], radius=16 * SS, outline=escuro + (255,), width=2 * SS)
    d.rounded_rectangle([X0 + 6 * SS, YT + 10 * SS, X1 - 6 * SS, YB - 6 * SS],
                        radius=12 * SS, outline=escuro + (235,), width=2 * SS)
    meio = tuple(int((ca[k] + cb[k]) / 2) for k in range(3))
    ym = (YT + YB) // 2 + 4 * SS
    d.polygon([(X0 + 4 * SS, ym - 20 * SS), (X0 - 10 * SS, ym), (X0 + 4 * SS, ym + 20 * SS)],
              outline=escuro + (255,), width=2 * SS)
    d.polygon([(X1 - 4 * SS, ym - 20 * SS), (X1 + 10 * SS, ym), (X1 - 4 * SS, ym + 20 * SS)],
              outline=escuro + (255,), width=2 * SS)
    ty = YT + 6 * SS
    d.polygon([(cx - 26 * SS, ty + 2 * SS), (cx - 26 * SS, ty - 16 * SS), (cx - 13 * SS, ty - 5 * SS),
               (cx, ty - 19 * SS), (cx + 13 * SS, ty - 5 * SS), (cx + 26 * SS, ty - 16 * SS),
               (cx + 26 * SS, ty + 2 * SS)], fill=meio + (230,), outline=escuro + (255,))
    base = base.resize((CARD_W, 170), Image.LANCZOS)
    card.alpha_composite(base, (0, 0))

def barra(card, y0, y1, ids, alpha=242, lendaria=False, x0=14, x1=CARD_W-14):
    w, h = x1 - x0, y1 - y0
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = grad.load()
    c_ini, c_fim, _ = tinta(ids)
    for x in range(w):
        t = x / max(1, w - 1)
        cor = tuple(int(c_ini[k] + (c_fim[k] - c_ini[k]) * t) for k in range(3))
        for y in range(h):
            px[x, y] = cor + (alpha,)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w-1, h-1], radius=16, fill=255)
    # paste com máscara IGNORA o alpha da origem (bug clássico do PIL):
    # compor o alpha no próprio gradiente e usar alpha_composite.
    from PIL import ImageChops
    grad.putalpha(ImageChops.multiply(grad.split()[3], m))
    card.alpha_composite(grad, (x0, y0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, outline=mistura(ids, 0.95) + (255,), width=3)
    if lendaria:
        # moldura dupla + losangos laterais na cor clara da identidade
        # (o ornamento maior vai atrás da barra, via desenha_ornamento).
        ca, cb = cor_clara(ids)
        meio = tuple(int((ca[k] + cb[k]) / 2) for k in range(3))
        d.rounded_rectangle([x0+5, y0+5, x1-5, y1-5], radius=12, outline=meio + (255,), width=2)
        cy = (y0 + y1) // 2
        for cx in (x0 + 20, x1 - 20):
            r = 7
            d.polygon([(cx, cy-r), (cx+r, cy), (cx, cy+r), (cx-r, cy)], fill=meio + (255,))

def tokenizar(texto):
    partes = re.split(r"(\{[^}]*\})", texto or "")
    toks = []
    prof = 0  # profundidade de parênteses: trecho entre parênteses = texto de lembrete
    for p in partes:
        if p.startswith("{") and p.endswith("}"):
            toks.append(("sym", p[1:-1], prof > 0))
        else:
            for w in p.split(" "):
                if w:
                    rem = prof > 0 or w.startswith("(")
                    toks.append(("txt", w, rem))
                    prof = max(0, prof + w.count("(") - w.count(")"))
    return toks

def quebrar(d, paragrafos, f, largura_max, ds, f_rem=None, ds_rem=None):
    """Retorna lista de linhas; cada linha é lista de tokens (tipo, valor, largura, lembrete); None = quebra de parágrafo."""
    if f_rem is None:
        f_rem = f
    if ds_rem is None:
        ds_rem = ds
    linhas = []
    for pi, par in enumerate(paragrafos):
        linha = []; lw = 0
        for tipo, val, rem in tokenizar(par):
            fu = f_rem if rem else f
            w = (ds_rem if rem else ds) if tipo == "sym" else d.textlength(val, font=fu)
            esp = 0 if lw == 0 else d.textlength(" ", font=fu)
            if lw > 0 and lw + esp + w > largura_max:
                linhas.append(linha); linha = []; lw = 0; esp = 0
            linha.append((tipo, val, w, rem)); lw += esp + w
        if linha:
            linhas.append(linha)
        if pi < len(paragrafos) - 1:
            linhas.append(None)
    return linhas

def desenha_linhas(card, d, linhas, f, x0, y, largura_espaco, alt_linha, ds, f_rem=None, ds_rem=None):
    # Texto de lembrete (entre parênteses): itálico 2pt menor, na mesma linha —
    # pedido do Michel, 28/12: não confundir explicação de regra com o texto da carta.
    if f_rem is None:
        f_rem = f
    if ds_rem is None:
        ds_rem = ds
    for item in linhas:
        if item is None:
            y += 0; continue
        x = x0
        anterior = None
        for tipo, val, w, rem in item:
            fu = f_rem if rem else f
            dsu = ds_rem if rem else ds
            dy = 2 if rem else 0
            esp = d.textlength(" ", font=fu)
            if tipo == "sym":
                if x > x0:
                    x += esp
                card.alpha_composite(disco(val, dsu), (int(x), int(y + (alt_linha - dsu) / 2 - 3 + dy)))
                x += dsu
            else:
                if x > x0 and not (anterior == "sym" and val.strip(".,;:!?") == "" and val):
                    x += esp
                d.text((x, y + dy), val, font=fu, fill=(250, 248, 240, 255), stroke_width=2, stroke_fill=(0, 0, 0, 200))
                x += w
            anterior = tipo
        y += alt_linha
    return y

def caixa_texto(card, carta, x0, y0, x1, y1, ids, estendida=False):
    # véu com degradê horizontal (mesma tinta das barras) e 45% de
    # transparência (pedido do Michel, 23/12: alpha ~140)
    veil = Image.new("RGBA", (x1-x0, y1-y0), (0, 0, 0, 0))
    px = veil.load()
    # degrau de opacidade por carta (campo "caixa" na Bancada): normal ~140,
    # reforcada ~193, solida ~236 — legibilidade sobre artes claras/vitrais
    alfa_base = {"normal": 132, "reforcada": 185, "solida": 228}.get(
        str(carta.get("caixa") or "normal").lower(), 132)
    if carta.get("caixa_alpha") is not None:
        try:  # opacidade manual 0-100 da Bancada vence o degrau
            alfa_base = max(0, min(239, int(round(float(carta["caixa_alpha"]) * 2.55)) - 8))
        except (TypeError, ValueError):
            pass
    c_ini, c_fim, _ = tinta(ids)
    if len(ids) >= 3:
        # dourado do veu desce pra bronze: branco sobre dourado vivo nao tem
        # contraste nem opaco (diagnostico do Michel, 28/12). Barras intactas.
        c_ini = tuple(int(v * 0.55) for v in c_ini)
        c_fim = tuple(int(v * 0.55) for v in c_fim)
    for xx in range(x1-x0):
        t = xx / max(1, (x1-x0)-1)
        cor = tuple(int(c_ini[k] + (c_fim[k] - c_ini[k]) * t) for k in range(3))
        for yy in range(y1-y0):
            px[xx, yy] = cor + (int(alfa_base + 16 * (yy / max(1, (y1-y0)-1))),)
    m = Image.new("L", veil.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, veil.size[0]-1, veil.size[1]-1], radius=14, fill=255)
    from PIL import ImageChops
    veil.putalpha(ImageChops.multiply(veil.split()[3], m))
    card.alpha_composite(veil, (x0, y0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=mistura(ids, 0.9) + (255,), width=2)

    kw = (carta.get("palavras_chave") or "").strip()
    texto = (carta.get("texto") or "").strip()
    flavor = (carta.get("flavor") or "").strip()
    n_areas = sum(1 for a in (kw, texto, flavor) if a)
    # Extended box: keep the P/T corner clear, like the planeswalker box
    # reserves the loyalty-shield corner (plate starts at y=902).
    reserva_pt = (y1 - 940) if (estendida and carta.get("poder") is not None) else 0

    coube = False
    for tam in range(31, 18, -1):
        t_eff = tam - 1 if n_areas == 3 else tam   # 3 áreas: fonte -1pt
        f = ImageFont.truetype(SANS, t_eff)
        f_fl = ImageFont.truetype(SANS_ITALIC, t_eff - 2)
        f_rem = f_fl
        ds = int(t_eff * 0.92)
        ds_rem = int((t_eff - 2) * 0.92)
        alt = t_eff + 9
        largura_max = (x1 - x0) - 36
        linhas_kw = quebrar(d, [kw], f, largura_max, ds, f_rem, ds_rem) if kw else []
        linhas_tx = quebrar(d, texto.split("\n"), f, largura_max, ds, f_rem, ds_rem) if texto else []
        if estendida and None in linhas_tx:
            linhas_tx.remove(None)  # compact top: no gap between the first two text paragraphs
        linhas_fl = quebrar(d, flavor.split(chr(10)), f_fl, largura_max, ds) if flavor else []
        def altura(linhas, a):
            return sum(a if l is not None else 0 for l in linhas)
        total = altura(linhas_kw, alt) + altura(linhas_tx, alt) + altura(linhas_fl, alt - 2)
        if kw and texto and not estendida:
            total += 12
        if flavor and (kw or texto):
            total += 12
        if total <= (y1 - y0) - 26 - reserva_pt:
            coube = True
            break
    if not coube:
        REVISAR_TEXTO.append(carta["id"])
        print(f"REVISAR_TEXTO {carta['id']} (fonte no piso de 19)")
    # Conteúdo em bloco CENTRALIZADO na vertical (pedido do Michel, 27/12):
    # habilidades, efeitos e flavour descem juntos pro meio da caixa —
    # carta de uma linha lê no meio, não no topo.
    y = y0 + max(13, ((y1 - y0) - total) / 2)
    if linhas_kw:
        y = desenha_linhas(card, d, linhas_kw, f, x0 + 18, y, d.textlength(" ", font=f), alt, ds, f_rem, ds_rem)
        if linhas_tx and not estendida:
            y += 12
    if linhas_tx:
        y = desenha_linhas(card, d, linhas_tx, f, x0 + 18, y, d.textlength(" ", font=f), alt, ds, f_rem, ds_rem)
    if linhas_fl and not linhas_kw and not linhas_tx:
        # vanilla: flavour sozinho, itálico e CENTRALIZADO na caixa
        h_fl = sum((alt - 2) if l is not None else 0 for l in linhas_fl)
        y_fl = y0 + ((y1 - y0) - h_fl) / 2
        esp = d.textlength(" ", font=f_fl)
        for item in linhas_fl:
            if item is None:
                y_fl += 0; continue
            lw = sum(w for _, _, w, _r in item) + esp * (len(item) - 1)
            x = x0 + ((x1 - x0) - lw) / 2
            for tipo, val, w, _rem in item:
                if tipo == "sym":
                    card.alpha_composite(disco(val, ds), (int(x), int(y_fl + (alt - 2 - ds) / 2 - 3)))
                    x += ds + esp
                else:
                    d.text((x, y_fl), val, font=f_fl, fill=(250, 248, 240, 255),
                           stroke_width=1, stroke_fill=(0, 0, 0, 120))
                    x += w + esp
            y_fl += alt - 2
    elif linhas_fl:
        if kw or texto:
            y += 12
        desenha_linhas(card, d, linhas_fl, f_fl, x0 + 18, y, d.textlength(" ", font=f_fl), alt - 2, ds)


def desenha_escudo(d, x, y, w, h, fill, outline, largura=2):
    pts = [(x, y + 5), (x + w, y + 5), (x + w, y + h - 14), (x + w // 2, y + h), (x, y + h - 14)]
    d.polygon(pts, fill=fill + (255,))
    d.line(pts + [pts[0]], fill=outline + (255,), width=largura, joint='curve')
def caixa_planeswalker(card, carta, x0, y0, x1, y1, ids):
    escurecer = 0.85  # fator do escudo de lealdade (mesmo padrao da faixa_rodape)
    d = ImageDraw.Draw(card)
    claro = cor_clara(ids, 1.0)[0]
    fundo = tuple(min(255, int(v * 0.45 + 140)) for v in claro)
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=fundo + (255,), outline=mistura(ids, 0.9) + (255,), width=2)
    texto = (carta.get('texto') or '').strip()
    habs_raw = [h.strip() for h in texto.split('|') if h.strip()] or [texto]
    habs = []
    for hab in habs_raw:
        m = re.match(r'^\(([^)]+)\)\s*(.*)$', hab, re.S)
        habs.append((m.group(1), m.group(2)) if m else ('', hab))
    n = len(habs)
    xt = x0 + 14 + 64 + 12
    larg = x1 - 12 - xt
    pad, gap = 10, 8
    # Reserva o canto inferior direito para o escudo de lealdade:
    # o texto termina antes dele (escudo em y=934..996).
    reserva_lealdade = 62 if carta.get("lealdade") is not None else 0
    altura_util = (y1 - y0) - reserva_lealdade
    tam = 19
    escolha = None
    for t in range(27, 18, -1):
        f_t = ImageFont.truetype(SANS, t)
        ds_t = int(t * 0.92)
        lins = [quebrar(d, [corpo], f_t, larg, ds_t) for _, corpo in habs]
        total = sum(len(l) * (t + 5) + 6 for l in lins) + (n - 1) * gap + 2 * pad
        if total <= altura_util:
            tam = t
            escolha = (f_t, ds_t, lins)
            break
    if escolha is None:
        f_t = ImageFont.truetype(SANS, tam)
        ds_t = int(tam * 0.92)
        escolha = (f_t, ds_t, [quebrar(d, [corpo], f_t, larg, ds_t) for _, corpo in habs])
    f, ds, lins = escolha
    alt_linha = tam + 5
    # Distribui o respiro que sobrou entre as faixas, sem invadir a reserva.
    sobra = altura_util - (sum(len(l) * alt_linha + 6 for l in lins) + (n - 1) * gap + 2 * pad)
    if sobra > 0 and n > 1:
        gap = gap + sobra // (n - 1)
    y = y0 + pad
    for i, (custo, corpo) in enumerate(habs):
        linhas = lins[i]
        alt_faixa = len(linhas) * alt_linha + 6
        if i % 2 == 0:
            d.rounded_rectangle([x0 + 6, y, x1 - 6, y + alt_faixa], radius=10, fill=tuple(min(255, v + 10) for v in fundo) + (255,))
        else:
            d.rounded_rectangle([x0 + 6, y, x1 - 6, y + alt_faixa], radius=10, fill=tuple(max(0, v - 12) for v in fundo) + (255,))
        sw, sh = 64, min(48, alt_faixa - 4)
        sx, sy = x0 + 14, y + (alt_faixa - sh) // 2
        desenha_escudo(d, sx, sy, sw, sh, mistura(ids, escurecer), (245, 242, 235), 2)
        tam_c = 30
        f_c = ImageFont.truetype(SANS_BOLD, tam_c)
        while d.textlength(custo, font=f_c) > sw - 10 and tam_c > 18:
            tam_c -= 2
            f_c = ImageFont.truetype(SANS_BOLD, tam_c)
        bb = d.textbbox((0, 0), custo, font=f_c)
        d.text((sx + (sw - (bb[2] - bb[0])) / 2 - bb[0], sy + (sh - 8 - (bb[3] - bb[1])) / 2 - bb[1]), custo, font=f_c, fill=(245, 242, 235, 255))
        desenha_linhas(card, d, linhas, f, xt, y + 3, d.textlength(' ', font=f), alt_linha, ds)
        y += alt_faixa + gap
def faixa_rodape(card, ids=None, escurecer=0.85):
    if ids is None:
        ids = identidade(card)
    """Preto só no rodapé: curva suave (roundness menor) que some nos
    cantos; desenhada em 2x e reduzida pra borda sair sem serrilhado."""
    S = 2
    band = Image.new("RGBA", (CARD_W*S, CARD_H*S), (0, 0, 0, 0))
    px = band.load()
    for x in range(CARD_W*S):
        t = (2 * x / (CARD_W*S)) - 1
        topo = int((1000 + 16 * (t ** 2)) * S)
        for y in range(topo, CARD_H*S):
            px[x, y] = (5, 5, 5, 238)
    band = band.resize((CARD_W, CARD_H), Image.LANCZOS)
    card.alpha_composite(band)

def parse_capitulos(texto):
    # Quebra o texto de Saga em capitulos: "I - ... II - ..." -> [(numeral, texto), ...].
    texto = (texto or "").strip()
    padrao = re.compile(r"\b([IVXLCDM]+)\s*-\s*")
    partes = padrao.split(texto)
    caps = []
    for i in range(1, len(partes) - 1, 2):
        num = partes[i].strip()
        txt = partes[i + 1].strip()
        if num and txt:
            caps.append((num, txt))
    return caps


def caixa_saga(card, carta, ids):
    # Coluna de capítulos da moldura de Saga (esquerda, ~45% da largura).
    # A arte (fundo da carta) fica em destaque na metade direita; a coluna
    # é o mesmo véu translúcido da caixa de texto. No topo, o lembrete de
    # Saga gerado a partir do número de capítulos; abaixo, cada capítulo
    # com o numeral num losango à esquerda e divisórias entre as seções.
    caps = parse_capitulos(carta.get("texto") or "")
    if not caps:
        return
    x0, x1, y0, y1 = 14, 348, 106, 936
    ultimo = caps[-1][0]
    lembrete = (f"(Conforme esta Saga entra e após sua etapa de compra, "
                f"adicione um marcador de conhecimento. Sacrifique após o {ultimo}.)")
    # véu translúcido no padrão da caixa de texto (degradê horizontal, 45%)
    veil = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    px = veil.load()
    c_ini, c_fim, _ = tinta(ids)
    for xx in range(x1 - x0):
        t = xx / max(1, (x1 - x0) - 1)
        cor = tuple(int(c_ini[k] + (c_fim[k] - c_ini[k]) * t) for k in range(3))
        for yy in range(y1 - y0):
            px[xx, yy] = cor + (int(132 + 16 * (yy / max(1, (y1 - y0) - 1))),)
    m = Image.new("L", veil.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, veil.size[0] - 1, veil.size[1] - 1], radius=14, fill=255)
    from PIL import ImageChops
    veil.putalpha(ImageChops.multiply(veil.split()[3], m))
    card.alpha_composite(veil, (x0, y0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=mistura(ids, 0.9) + (255,), width=2)
    pad = 18
    larg_txt = x1 - x0 - 2 * pad
    larg_cap = larg_txt - 56
    # auto-fit: maior fonte que caiba na coluna, piso de legibilidade 19
    coube = False
    for t in range(30, 18, -1):
        f = ImageFont.truetype(SANS, t)
        t_it = max(17, t - 6)
        f_it = ImageFont.truetype(SANS_ITALIC, t_it)
        ds = int(t * 0.92)
        alt = t + 9
        alt_it = t_it + 8
        linhas_lem = quebrar(d, [lembrete], f_it, larg_txt, ds)
        h_lem = sum((alt_it if l is not None else 10) for l in linhas_lem)
        linhas_caps = []
        total = 14 + h_lem + 22
        for j, (_, txt) in enumerate(caps):
            linhas = quebrar(d, [txt], f, larg_cap, ds)
            linhas_caps.append(linhas)
            total += sum((alt if l is not None else 10) for l in linhas)
            if j < len(caps) - 1:
                total += 22
        total += 14
        if total <= (y1 - y0) - 12:
            coube = True
            break
    if not coube:
        cid = carta.get("id")
        REVISAR_TEXTO.append(cid)
        print(f"REVISAR_TEXTO {cid} (fonte da Saga no piso de 19)")
    # sobra vertical: distribuída nos intervalos entre as seções
    n_gap = len(caps)
    sobra = max(0, (y1 - y0) - 12 - total)
    extra = sobra // n_gap if n_gap else 0
    # desenha: lembrete, divisória, capítulos com marcador e divisórias
    y = y0 + 14
    y = desenha_linhas(card, d, linhas_lem, f_it, x0 + pad, y, d.textlength(" ", font=f_it), alt_it, ds)
    y += 10
    d.line([(x0 + pad, y), (x1 - pad, y)], fill=mistura(ids, 0.9) + (255,), width=2)
    y += 10 + extra
    clara = cor_clara(ids)[0]
    for idx, (num, txt) in enumerate(caps):
        linhas = linhas_caps[idx]
        # marcador: losango com o numeral, à esquerda da seção
        cxm, cym = x0 + pad + 24, y + alt // 2
        r = 24
        d.polygon([(cxm, cym - r), (cxm + r, cym), (cxm, cym + r), (cxm - r, cym)],
                  fill=clara + (255,), outline=mistura(ids, 0.95) + (255,))
        f_num = ImageFont.truetype(SANS_BOLD, 17)
        d.text((cxm, cym), num, font=f_num, anchor="mm", fill=(25, 23, 20, 255))
        y = desenha_linhas(card, d, linhas, f, x0 + pad + 56, y, d.textlength(" ", font=f), alt, ds)
        if idx < len(caps) - 1:
            y += 10
            d.line([(x0 + pad, y), (x1 - pad, y)], fill=mistura(ids, 0.9) + (255,), width=2)
            y += 10 + extra


TIPOS_BASICOS = {"Planície": "W", "Ilha": "U", "Pântano": "B", "Montanha": "R", "Floresta": "G"}


def letras_basicas(carta):
    # letras de mana dos tipos basicos presentes na linha de tipo, na ordem
    tipo = carta.get("tipo") or ""
    return [letra for nome, letra in sorted(TIPOS_BASICOS.items(),
            key=lambda kv: tipo.find(kv[0])) if nome in tipo]


def render_terreno(carta, arte_path, saida):
    # Terreno sem texto (basicos e duais): frame proprio — nome em cima,
    # barra de tipo embaixo como nas Sagas, arte cheia e o(s) simbolo(s)
    # fantasma de mana dos tipos basicos sobre a arte (sacada do Michel,
    # 27/12: um no meio pros simples, dois lado a lado nas duais).
    ids = identidade(carta)
    card = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 255))
    art = Image.open(arte_path).convert("RGB")
    esc = max(CARD_W / art.size[0], CARD_H / art.size[1])
    art = art.resize((int(art.size[0]*esc + 0.5), int(art.size[1]*esc + 0.5)), Image.LANCZOS)
    fx = (carta.get("arte", {}).get("foco") or {}).get("x", 0.5)
    fy = (carta.get("arte", {}).get("foco") or {}).get("y", 0.5)
    cx = int(art.size[0] * fx - CARD_W/2); cy = int(art.size[1] * fy - CARD_H/2)
    cx = max(0, min(art.size[0]-CARD_W, cx)); cy = max(0, min(art.size[1]-CARD_H, cy))
    card.paste(art.crop((cx, cy, cx+CARD_W, cy+CARD_H)), (0, 0))
    # simbolos fantasma sobre a arte — normalizados pela ALTURA, nao pela
    # largura: os glifos tem proporcoes diferentes na fonte (a gota e alta
    # e estreita, o sol e redondo); por largura a gota estourava nas duais
    # (Michel mostrou na Tundra, 27/12). Escala individual por simbolo,
    # ajustavel na Bancada: arte.fantasma e arte.fantasma2.
    letras = letras_basicas(carta)
    esc1 = (carta.get("arte", {}).get("fantasma") or 1.0)
    esc2 = (carta.get("arte", {}).get("fantasma2") or 1.0)
    if len(letras) == 1:
        alvos = [(375, 500, 460, esc1)]
    else:
        alvos = [(252, 500, 360, esc1), (498, 500, 360, esc2)][:len(letras)]
    for letra, (gx, gy, alt, esc) in zip(letras, alvos):
        glifo0 = silhouette(VETOR / f"{letra}.png", (12, 10, 8), 118)
        f = (alt * esc) / glifo0.size[1]
        tam = (max(1, int(glifo0.size[0] * f)), max(1, int(glifo0.size[1] * f)))
        halo = silhouette(VETOR / f"{letra}.png", (255, 250, 230), 55)
        halo = halo.resize((tam[0] + 16, tam[1] + 16), Image.LANCZOS)
        card.alpha_composite(halo, (gx - halo.size[0]//2, gy - halo.size[1]//2 + 4))
        glifo = glifo0.resize(tam, Image.LANCZOS)
        card.alpha_composite(glifo, (gx - glifo.size[0]//2, gy - glifo.size[1]//2))
    # barra de nome (sem custo: terreno nao se conjura) — translucida e
    # nas cores que o terreno GERA (os tipos basicos), como as caixas das
    # outras cartas; a identidade pelo custo viria vazia (Michel, 27/12)
    ids_terra = letras_basicas(carta)
    barra(card, 20, 84, ids_terra, alpha=150)
    d = ImageDraw.Draw(card)
    tam = 40
    f_nome = ImageFont.truetype(FONTE_NOME, tam)
    while d.textlength(carta["nome"], font=f_nome) > 640 and tam > 24:
        tam -= 2; f_nome = ImageFont.truetype(FONTE_NOME, tam)
    d.text((36, 52), carta["nome"], font=f_nome, anchor="lm",
           fill=(255, 252, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 190))
    # barra de tipo embaixo, como nas Sagas, com o sol da raridade
    barra(card, 946, 990, ids_terra, alpha=150)
    d = ImageDraw.Draw(card)
    f_tipo = ImageFont.truetype(SANS_BOLD, 28)
    d.text((36, 968), carta.get("tipo") or "", font=f_tipo, anchor="lm",
           fill=(255, 252, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 170))
    rar = (carta.get("raridade") or "C").upper()
    sol = sol_prismatico(44) if rar == "E" else silhouette(VETOR / "W.png", RARIDADE_COR.get(rar, (25, 25, 25)))
    ss = 36; sol = sol.resize((ss, int(ss * sol.size[1] / sol.size[0])), Image.LANCZOS)
    sombra = silhouette(VETOR / "W.png", (0, 0, 0)); sombra = sombra.resize(sol.size, Image.LANCZOS)
    # sol CENTRADO na vertical da barra (946-990, centro 968) — Michel
    # notou o desvio em 27/12
    sol_y = 968 - sol.size[1] // 2
    card.alpha_composite(sombra, (CARD_W - 36 - sol.size[0] + 2, sol_y + 2))
    card.alpha_composite(sol, (CARD_W - 36 - sol.size[0], sol_y))
    faixa_rodape(card, ids_terra, 0.36)
    mask = Image.new("L", (CARD_W, CARD_H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, CARD_W-1, CARD_H-1], radius=36, fill=255)
    final = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    final.paste(card, (0, 0), mask)
    saida.parent.mkdir(parents=True, exist_ok=True)
    final.save(saida)
    print("ok", saida)


def render_batalha(carta, arte_path, saida):
    # Batalha (Cerco): canvas horizontal 1050x750, na linguagem do frame v2.
    # Nome no topo, tipo e caixa a esquerda, escudo de defesa no canto
    # inferior direito. A carta entra em jogo virada 90 graus.
    W, H = 1050, 750
    ids = identidade(carta)
    card = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    art = Image.open(arte_path).convert("RGB")
    esc = max(W / art.size[0], H / art.size[1])
    art = art.resize((int(art.size[0]*esc + 0.5), int(art.size[1]*esc + 0.5)), Image.LANCZOS)
    fx = (carta.get("arte", {}).get("foco") or {}).get("x", 0.5)
    fy = (carta.get("arte", {}).get("foco") or {}).get("y", 0.5)
    cx = int(art.size[0] * fx - W/2); cy = int(art.size[1] * fy - H/2)
    cx = max(0, min(art.size[0]-W, cx)); cy = max(0, min(art.size[1]-H, cy))
    card.paste(art.crop((cx, cy, cx+W, cy+H)), (0, 0))
    # faixa preta do rodape (creditos), como no frame vertical
    card.alpha_composite(Image.new("RGBA", (W, 44), (5, 5, 5, 225)), (0, 706))
    c_ini, c_fim, _ = tinta(ids)

    def faixa(x0, y0, x1, y1, alpha=153):
        lay = Image.new("RGBA", (x1-x0, y1-y0), (0, 0, 0, 0))
        px = lay.load()
        for xx in range(x1-x0):
            t = xx / max(1, (x1-x0)-1)
            cor = tuple(int(c_ini[k] + (c_fim[k] - c_ini[k]) * t) for k in range(3))
            for yy in range(y1-y0):
                px[xx, yy] = cor + (alpha,)
        m = Image.new("L", lay.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, lay.size[0]-1, lay.size[1]-1], radius=14, fill=255)
        from PIL import ImageChops
        lay.putalpha(ImageChops.multiply(lay.split()[3], m))
        card.alpha_composite(lay, (x0, y0))
        dd = ImageDraw.Draw(card)
        dd.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=mistura(ids, 0.9) + (255,), width=2)

    d = ImageDraw.Draw(card)
    # barra de nome + custo
    faixa(24, 24, W-24, 88)
    custo = re.findall(r"\{([^}]*)\}", carta.get("custo") or "")
    ds = 42
    x_custo = (W - 24 - 16 - len(custo)*ds - (len(custo)-1)*5) if custo else W - 40
    xc = x_custo
    for s in custo:
        card.alpha_composite(disco(s, ds), (int(xc), 35)); xc += ds + 5
    tam = 44
    f_nome = ImageFont.truetype(FONTE_NOME, tam)
    while d.textlength(carta["nome"], font=f_nome) > (x_custo - 60) and tam > 26:
        tam -= 2; f_nome = ImageFont.truetype(FONTE_NOME, tam)
    d.text((40, 56), carta["nome"], font=f_nome, anchor="lm",
           fill=(255, 252, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 190))
    # barra de tipo + sol da raridade
    faixa(24, 452, 1026, 508)
    d = ImageDraw.Draw(card)
    f_tipo = ImageFont.truetype(SANS_BOLD, 30)
    d.text((40, 480), carta.get("tipo") or "", font=f_tipo, anchor="lm",
           fill=(255, 252, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 170))
    rar = (carta.get("raridade") or "C").upper()
    sol = sol_prismatico(44) if rar == "E" else silhouette(VETOR / "W.png", RARIDADE_COR.get(rar, (25, 25, 25)))
    ss = 40; sol = sol.resize((ss, int(ss * sol.size[1] / sol.size[0])), Image.LANCZOS)
    sombra = silhouette(VETOR / "W.png", (0, 0, 0)); sombra = sombra.resize(sol.size, Image.LANCZOS)
    card.alpha_composite(sombra, (1026 - 16 - sol.size[0] + 2, 462))
    card.alpha_composite(sol, (1026 - 16 - sol.size[0], 460))
    # caixa de texto: a mesma do frame v2 (auto-fit, piso 19, bloco centrado),
    # em largura total — o escudo de defesa entra DEPOIS, pendurado sobre a
    # quina inferior direita da caixa, como na Invasion of Alara (pedido do
    # Michel em 27/12: "a caixa pode avancar ate acima do marcador de hits")
    caixa_texto(card, carta, 24, 520, 1026, 700, ids)
    # escudo de defesa no canto inferior direito
    defesa = str(carta.get("defesa")) if carta.get("defesa") is not None else "?"
    desenha_escudo(d, W - 24 - 110, 622, 110, 76, mistura(ids, 0.9), cor_clara(ids, 1.2)[0], 3)
    f_def = ImageFont.truetype(SANS_BOLD, 48)
    bb = d.textbbox((0, 0), defesa, font=f_def)
    d.text((W - 24 - 110 + (110 - (bb[2]-bb[0]))/2 - bb[0], 622 + (66 - (bb[3]-bb[1]))/2 - bb[1]),
           defesa, font=f_def, fill=(245, 242, 235, 255))
    # creditos no rodape
    d = ImageDraw.Draw(card)
    f_rod = ImageFont.truetype(SANS, 22)
    artista = carta.get("artista") or "Falco"
    d.text((28, 716), f"Artista: {artista}", font=f_rod, fill=(235, 232, 222, 235))
    marca = f"{carta['id']} • Aura e Umbra • PT"
    tw = d.textlength(marca, font=f_rod)
    d.text((W - 24 - 110 - 18 - tw, 716), marca, font=f_rod, fill=(235, 232, 222, 200))
    # cantos arredondados finais
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W-1, H-1], radius=36, fill=255)
    final = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    final.paste(card, (0, 0), mask)
    saida.parent.mkdir(parents=True, exist_ok=True)
    final.save(saida)
    print("ok", saida)


def render(carta, arte_path, saida, foco_y=None):
    ids = identidade(carta)
    card = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 255))
    art = Image.open(arte_path).convert("RGB")
    iw, ih = CARD_W, CARD_H
    esc = max(iw / art.size[0], ih / art.size[1])
    art = art.resize((int(art.size[0]*esc + 0.5), int(art.size[1]*esc + 0.5)), Image.LANCZOS)
    fx = (carta.get("arte", {}).get("foco") or {}).get("x", 0.5)
    fy = foco_y if foco_y is not None else (carta.get("arte", {}).get("foco") or {}).get("y", 0.38)
    cx = int(art.size[0] * fx - iw/2); cy = int(art.size[1] * fy - ih/2)
    cx = max(0, min(art.size[0]-iw, cx)); cy = max(0, min(art.size[1]-ih, cy))
    card.paste(art.crop((cx, cy, cx+iw, cy+ih)), (0, 0))
    tipo_raw = carta.get("tipo") or ""
    eh_saga = "Saga" in tipo_raw and bool(parse_capitulos(carta.get("texto") or ""))
    lendaria = "Lendár" in tipo_raw and not eh_saga
    # 26/12/2026 (Michel): SEM placa ornamentada nas lendárias — todas as cartas
    # usam a mesma barra de nome limpa do frame borderless. A função
    # desenha_ornamento fica no arquivo, desligada, pra se um dia quiserem voltar.
    # barra de nome (mais larga que a caixa) + custo — barras sempre 5% menos
    # transparentes que a caixa (caixa 45% -> barras 40%, alpha 153).
    # Lendária: NÃO há barra — a placa do ornamento a substitui (nome/custo vão sobre ela).
    barra(card, 30, 96, ids, alpha=153)
    d = ImageDraw.Draw(card)
    custo = re.findall(r"\{([^}]*)\}", carta.get("custo") or "")
    ds = 42
    x_custo = CARD_W - 14 - 16 - len(custo)*ds - (len(custo)-1)*5
    xc = x_custo
    for s in custo:
        card.alpha_composite(disco(s, ds), (int(xc), 42)); xc += ds + 5
    tam = 46
    f_nome = ImageFont.truetype(FONTE_NOME, tam)
    while d.textlength(carta["nome"], font=f_nome) > (x_custo - 60) and tam > 28:
        tam -= 2; f_nome = ImageFont.truetype(FONTE_NOME, tam)
    x_nome = 36
    # anchor "lm": centro vertical real da fonte no meio da barra (63)
    d.text((x_nome, 63), carta["nome"], font=f_nome, anchor="lm",
           fill=(255, 252, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 190))
    # barra de tipo + símbolo do set por raridade — 40% de transparência
    eh_pw = (carta.get("tipo") or "").startswith("Planeswalker")
    caixa_estendida = bool(carta.get("caixa_estendida"))  # reusable mode: tall text box, like the planeswalker's
    caixa_alta = eh_pw or caixa_estendida
    # Saga: linha de tipo na base (a coluna de capítulos e a arte vão até ela)
    if eh_saga:
        y_tb0, y_tb1, y_tt, y_sol = 946, 990, 968, 946
    else:
        y_tb0, y_tb1 = (470, 534) if caixa_alta else (579, 633)
        y_tt = 502 if caixa_alta else 606
        y_sol = 481 if caixa_alta else 585
    barra(card, y_tb0, y_tb1, ids, alpha=153)
    d = ImageDraw.Draw(card)
    f_tipo = ImageFont.truetype(SANS_BOLD, 31)
    tipo_txt = (f"Criatura — {tipo_raw}" if carta.get("poder") is not None and "Criatura" not in tipo_raw else tipo_raw)
    d.text((36, y_tt), tipo_txt, font=f_tipo, anchor="lm",
           fill=(255, 252, 240, 255), stroke_width=1, stroke_fill=(0, 0, 0, 170))
    rar = (carta.get("raridade") or "C").upper()
    sol = sol_prismatico(44) if rar == "E" else silhouette(VETOR / "W.png", RARIDADE_COR.get(rar, (25, 25, 25)))
    ss = 44; sol = sol.resize((ss, int(ss * sol.size[1] / sol.size[0])), Image.LANCZOS)
    sombra = silhouette(VETOR / "W.png", (0, 0, 0)); sombra = sombra.resize(sol.size, Image.LANCZOS)
    card.alpha_composite(sombra, (CARD_W - 36 - sol.size[0] + 2, y_sol + 2))
    card.alpha_composite(sol, (CARD_W - 36 - sol.size[0], y_sol))
    # caixa de texto (mais estreita que as barras) — Saga usa a coluna de capítulos
    if eh_saga:
        caixa_saga(card, carta, ids)
    elif (carta.get("tipo") or "").startswith("Planeswalker"):
        caixa_planeswalker(card, carta, 26, 542, CARD_W - 26, 968, ids)
    elif caixa_estendida:
        caixa_texto(card, carta, 26, 542, CARD_W - 26, 968, ids, estendida=True)
    else:
        caixa_texto(card, carta, 26, 646, CARD_W - 26, 968, ids)
    d = ImageDraw.Draw(card)
    # placa P/T centralizada
    if (carta.get("tipo") or "").startswith("Planeswalker") and carta.get("lealdade") is not None:
        desenha_escudo(d, CARD_W - 20 - 92, 934, 92, 62, mistura(ids, 0.9), cor_clara(ids, 1.2)[0], 3)
        f_leal = ImageFont.truetype(SANS_BOLD, 44)
        lv = str(carta["lealdade"])
        bb = d.textbbox((0, 0), lv, font=f_leal)
        d.text((CARD_W - 20 - 92 + (92 - (bb[2] - bb[0])) / 2 - bb[0], 934 + (56 - (bb[3] - bb[1])) / 2 - bb[1]), lv, font=f_leal, fill=(245, 242, 235, 255))
    elif carta.get("poder") is not None:
        pt = f"{carta['poder']}/{carta['resistencia']}"
        f_pt = ImageFont.truetype(SANS_BOLD, 40)
        bbox = d.textbbox((0, 0), pt, font=f_pt)
        tw = bbox[2] - bbox[0]; th = bbox[3] - bbox[1]
        x1p, y0p, y1p = CARD_W - 20, 940, 996
        x0p = x1p - tw - 40
        if len(ids) >= 3:
            # placa padronizada no dourado (regra 3+ cores), nao na media das
            # cores — Bant caia num verdinho (Michel, 28/12)
            _ouro = tinta(ids)[2]
            _fill = tuple(int(v * 0.55) for v in _ouro) + (255,)
            _out = tuple(int(v * 0.95) for v in _ouro) + (255,)
        else:
            _fill = mistura(ids, 0.35) + (255,)
            _out = mistura(ids, 0.95) + (255,)
        d.rounded_rectangle([x0p, y0p, x1p, y1p], radius=12,
                            fill=_fill, outline=_out, width=3)
        d.text(((x0p + x1p)/2 - tw/2 - bbox[0], (y0p + y1p)/2 - th/2 - bbox[1]), pt,
               font=f_pt, fill=(255, 252, 240, 255))
    # rodapé preto curvo + créditos
    faixa_rodape(card, identidade(carta))
    d = ImageDraw.Draw(card)
    f_rod = ImageFont.truetype(SANS, 22)
    artista = carta.get("artista") or "Falco"
    d.text((30, 1016), f"Artista: {artista}", font=f_rod, fill=(235, 232, 222, 235))
    marca = f"{carta['id']} • Aura e Umbra • PT"
    tw = d.textlength(marca, font=f_rod)
    d.text((CARD_W - 30 - tw, 1016), marca, font=f_rod, fill=(235, 232, 222, 200))
    # cantos arredondados finais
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
    arq_arte = opt.get("arte") or (carta.get("arte") or {}).get("arquivo")
    arte = (BASE / arq_arte) if arq_arte else None
    if arte is None or not arte.exists():
        # Carta sem arte ainda: fundo escuro com o sol do set, pra carta
        # existir no render e na folha ate a arte chegar (Bancada v1.4).
        ph = Path("/tmp/au-sem-arte.jpg")
        if not ph.exists():
            im = Image.new("RGB", (1200, 1200), (26, 24, 30))
            dd = ImageDraw.Draw(im)
            dd.ellipse([350, 350, 850, 850], outline=(196, 120, 60), width=26)
            dd.ellipse([520, 520, 680, 680], fill=(196, 120, 60))
            im.save(ph, quality=92)
        arte = ph
    saida = Path(opt.get("saida", BASE / "cartas-geradas")) / f"{cid}.png"
    if (carta.get("tipo") or "").startswith("Batalha"):
        render_batalha(carta, arte, saida)
    elif (carta.get("tipo") or "").startswith("Terreno") and not (carta.get("texto") or "").strip() and letras_basicas(carta):
        render_terreno(carta, arte, saida)
    else:
        render(carta, arte, saida, float(opt["foco-y"]) if "foco-y" in opt else None)
