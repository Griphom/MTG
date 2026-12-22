#!/usr/bin/env python3
"""
Extrai as silhuetas W/U/B/R/G do Mana.svg (folha vetorial completa).
Recorta cada símbolo pelo centro do seu círculo na folha, rasteriza
em 512px com CairoSVG e fica só com o traço escuro (o resto vira alpha).
Requer: pip install cairosvg pillow
Uso: python3 extrai_simbolos_svg.py [caminho-do-Mana.svg]
Saída: assets/mana/vetor/{W,U,B,R,G}.svg e .png
"""
import io, re, sys
from pathlib import Path
import cairosvg
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
CENTROS = {"W": (-475, 50), "U": (-370, 50), "B": (-265, 50), "R": (-160, 50), "G": (-55, 50)}

def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "assets/mana/Mana.svg"
    t = src.read_text(encoding="utf-8")
    outdir = BASE / "assets/mana/vetor"; outdir.mkdir(parents=True, exist_ok=True)
    for k, (cx, cy) in CENTROS.items():
        s = re.sub(r'viewBox="[^"]+"', f'viewBox="{cx-52} {cy-52} 104 104"', t, count=1)
        s = re.sub(r'width="[^"]+" height="[^"]+"', 'width="512px" height="512px"', s, count=1)
        svg_path = outdir / f"{k}.svg"; svg_path.write_text(s, encoding="utf-8")
        png = cairosvg.svg2png(url=str(svg_path), output_width=512, output_height=512)
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        px = im.load()
        for y in range(im.size[1]):
            for x in range(im.size[0]):
                r, g, b, a = px[x, y]
                lum = 0.299 * r + 0.587 * g + 0.114 * b
                px[x, y] = (12, 10, 8, 255) if (a > 40 and lum < 70) else (0, 0, 0, 0)
        bbox = im.getbbox()
        if bbox: im = im.crop(bbox)
        im.save(outdir / f"{k}.png")
        print(k, "ok", im.size)

if __name__ == "__main__":
    main()
