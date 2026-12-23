#!/usr/bin/env python3
"""
Gera o PNG do ornamento lendário a partir do SVG:
assets/ornamentos/lendario-topo.svg -> lendario-topo.png (1444x240).
Requer cairosvg:  pip install cairosvg
"""
from pathlib import Path
import cairosvg

BASE = Path(__file__).resolve().parent.parent
svg = BASE / "assets/ornamentos/lendario-topo.svg"
out = BASE / "assets/ornamentos/lendario-topo.png"
cairosvg.svg2png(url=str(svg), write_to=str(out), output_width=1444, output_height=240)
print("ok", out)
