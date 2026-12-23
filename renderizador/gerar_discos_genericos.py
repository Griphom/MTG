#!/usr/bin/env python3
"""
Gera os discos de mana genérica (0-9) a partir dos SVGs em
assets/mana/vetor/generico-N.svg -> assets/mana/discos/NN.png (240px).
Requer cairosvg:  pip install cairosvg
Os genéricos antigos eram desenhados em Pillow na hora e serrilhavam;
os SVGs igualam a qualidade dos discos de cor extraídos do Mana.svg.
"""
from pathlib import Path
import cairosvg

BASE = Path(__file__).resolve().parent.parent
VETOR = BASE / "assets/mana/vetor"
DISCOS = BASE / "assets/mana/discos"

for n in range(10):
    svg = VETOR / f"generico-{n}.svg"
    out = DISCOS / f"N{n}.png"
    cairosvg.svg2png(url=str(svg), write_to=str(out), output_width=240, output_height=240)
    print("ok", out)

# X (custos variáveis, ex.: {X}{W}) — o renderizador procura discos/X.png
cairosvg.svg2png(url=str(VETOR / "generico-X.svg"), write_to=str(DISCOS / "X.png"), output_width=240, output_height=240)
print("ok", DISCOS / "X.png")
