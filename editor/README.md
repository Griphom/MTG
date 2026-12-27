# Bancada do Set — Aura e Umbra

Editor local do Michel pra micro-ajustes nas cartas, sem intermediário.

## Como abrir

```bash
cd /home/griphom/Documentos/lmms/Jogos/MTG/MTG
python3 editor/editor.py
```

Depois abre **http://localhost:8765** no navegador. Pra parar: Ctrl+C no terminal.

## O que faz

- Lista as cartas do `dados/cartas-db.json` com filtro por cor e busca por nome/id.
- Edita nome, custo (o CMC recalcula sozinho), tipo, raridade, cor, P/T, lealdade,
  moldura, palavras-chave, texto, flavour, foco da arte e caixa estendida.
- **Foco com preview do corte**: os sliders X/Y mostram exatamente o recorte que o
  renderizador vai usar (mesma matemática do `render_carta.py`).
- **Importar arte da Downloads**: escolhe o arquivo, ele copia pra
  `assets/artes/<ID>.jpg`, guarda a arte antiga como `reserva-<ID>-<data>.jpg`
  e apaga o arquivo da Downloads (regra: usou, apaga).
- **Salvar** grava no JSON com backup automático em `dados/backups/`
  (`cartas-db-<data-hora>.json`) antes de cada gravação.
- **Regenerar carta** roda o renderizador na hora; **Regenerar folha** renderiza
  todas as cartas do filtro atual e remonta a folha escolhida (layout padrão:
  5 colunas, 312×430 por carta).
- **v1.4**: vincular **frente/verso de cartas dupla-face** (campo "par" no
  formulário; salvar liga os dois lados e desliga o par antigo); botão
  **↻ Buscar de novo na Downloads** (sem F5); folha pode ser **criada com nome
  novo** (ex.: folha-vermelha.jpg) e o resultado avisa quais cartas ficaram sem
  render. Cartas **sem arte** agora renderizam com um fundo-sol provisório
  (renderizador), então carta nova já nasce na folha.

## Fluxo combinado

Michel ajusta e salva na bancada → avisa o Falco → Falco confere o diff e commita.
O editor **não** mexe no git.
