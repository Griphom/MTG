# MTG — Aura e Umbra (set personalizado)

Set de Magic: The Gathering criado por **Michel Souza (GRIPHOM)**, com artes geradas no Google Flow e um renderizador próprio em Python — sem Proxyshop (ele é só referência de estudo; o fork está em Griphom/Proxyshop).

Objetivo final: **jogar**. Um playground simples, estilo mesa de cozinha — sem motor de regras, sem pilha automática, sem login. Deck em JSON no PC do jogador, link de sala, e a gente joga como se estivesse pessoalmente na mesa.

## Estado (21/12/2026)

- Fase de criação de artes concluída: **303 keepers** no projeto "MTG" do Flow (ver `docs/relatorio-noite-21-12.md`).
- **Piloto de terrenos básicos pronto e aprovado (v0.3 "fantasma")**: 1 panorama colorido fatiado em 5 terrenos (Planície, Ilha, Pântano, Montanha, Floresta), frame borderless e `{T}: Adicione {X}.`
- **Direção de arte dos básicos fechada pelo Michel**: nada de medalhão opaco sobre a arte — o símbolo de mana entra como **silhueta-fantasma** (branco transparente + sombra suave), só a presença dele sobre a pintura. Inspo estudada: básicos de vitral da DMU (Scryfall) — dela ficaram as faixas tingidas como referência, mas a arte do panorama manda.
- **Tipografia fechada**: nome da carta na fonte medieval enviada pelo Michel (`assets/fontes/Magicmedieval-pRV1.ttf`; ela não tem acentos nem ç — o renderizador decompõe cada letra e desenha o sinal à mão). Corpo da carta em sans limpa (Liberation Sans, métrica Arial: regular/negrito/itálico, sem frescura).
- **Texto de regras com símbolos de verdade**: nada de `{T}` escrito — a linha de regra usa os discos do `Mana.svg` (virar + mana colorida) inline. Rodapé de toda carta: `Artista: Falco` + marca GRIPHOM.
- Símbolos de mana agora são **vetoriais**: extraídos do `assets/mana/Mana.svg` (folha completa, fork em gist do Griphom) por `renderizador/extrai_simbolos_svg.py`.

## Como rodar o piloto na sua máquina

```bash
pip install pillow cairosvg
# 1) (opcional) regenerar as silhuetas dos símbolos a partir do SVG
python renderizador/extrai_simbolos_svg.py
# 2) renderizar os 5 terrenos a partir de um panorama 4:1
python renderizador/render_fantasma.py <caminho-do-panorama.jpg> panorama-1-fantasma  # direção aprovada
# (render_terrenos.py = v0.1 medalhão em vitral; render_vitral.py = experimento DMU, arquivado)
```

Saída em `piloto-terrenos/panorama-1-colorido/`: 5 PNGs 750×1050 + `folha-contato.jpg`.

Os panoramas (JPG) e as cartas renderizadas (PNG) são binários e entram no repo por upload direto no GitHub — as artes-fonte vivem no Flow/Drive do projeto.

## Estrutura

- `renderizador/` — o gerador de cartas (nosso, em Python/Pillow)
- `assets/mana/` — `Mana.svg` (folha vetorial) e `vetor/` (símbolos W/U/B/R/G recortados)
- `dados/cartas-planilha.json` — as cartas da planilha `Os Guardiões da Luz_MTG.xlsx` (a planilha é a fonte da verdade: 241 cartas)
- `docs/` — filas de artes, prompts por leva, briefs, referências e o plano do playground

## Princípios do projeto

- Mesa confiável, não motor de regras: as regras estão na cabeça dos jogadores.
- Belo ou feio-belo, nunca insípido.
- Um passo de cada vez — o que importa é a jornada.
