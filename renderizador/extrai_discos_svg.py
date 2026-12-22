#!/usr/bin/env python3
"""
Extrai os DISCOS completos (círculo colorido + símbolo) do Mana.svg:
as 5 manas coloridas e o símbolo de virar {T} (seta curva, 1º da fileira especial).
Saída: assets/mana/discos/{W,U,B,R,G,T}.png em 512px, fundo transparente.
Requer: pip install cairosvg pillow
"""
import re
from pathlib import Path
import cairosvg

BASE = Path(__file__).resolve().parent.parent
CENTROS = {"W": (-475, 50), "U": (-370, 50), "B": (-265, 50), "R": (-160, 50), "G": (-55, 50),
           "T": (-895, 365)}

def main():
    src = BASE / "assets/mana/Mana.svg"
    t = src.read_text(encoding="utf-8")
    outdir = BASE / "assets/mana/discos"; outdir.mkdir(parents=True, exist_ok=True)
    for k, (cx, cy) in CENTROS.items():
        s = re.sub(r'viewBox="[^"]+"', f'viewBox="{cx-52} {cy-52} 104 104"', t, count=1)
        s = re.sub(r'width="[^"]+" height="[^"]+"', 'width="512px" height="512px"', s, count=1)
        tmp = outdir / f"_{k}.svg"; tmp.write_text(s, encoding="utf-8")
        cairosvg.svg2png(url=str(tmp), write_to=str(outdir / f"{k}.png"), output_width=512, output_height=512)
        tmp.unlink()
        print(k, "disco ok")

if __name__ == "__main__":
    main()
