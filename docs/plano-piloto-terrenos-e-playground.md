# Piloto — Terrenos básicos + renderizador próprio + playground

Registrado 21/12/2026, a partir da direção do Michel.

## Princípios fechados
- Playground = mesa de cozinha confiável, não motor de regras. Sem pilha/stack, prioridade ou rulings automáticos. Regras na cabeça dos jogadores; a mesa só move, vira, marca vida/marcadores, embaralha e não perde carta.
- Proxyshop (fork Griphom/Proxyshop) = referência para aprender a montar cartas. Não é a ferramenta final. Renderizador será nosso, em Python.
- Sem login e sem salvar deck no servidor (direção do playground): deck em JSON no PC do jogador, importa quando quiser; link simples de sala para convidar.

## Por que começar pelos terrenos básicos
- Tipo mais simples: nome, tipo/subtipo, símbolo grande, uma linha só: `{T}: Adicione {X}.`
- Servem para acertar, sem ruído de texto longo: frame borderless, corte da imagem, véu, símbolo de mana em vitral, tipografia, resolução de exportação.
- Os básicos não estão listados como cartas nomeadas na planilha: nascem dos 4 panoramas (4 conjuntos × 5 = 20 básicos: Planície, Ilha, Pântano, Montanha, Floresta, um estilo/artista por panorama).

## Terrenos nomeados já na planilha (aba L) — para depois do piloto
- 10 Portais Rúnicos: Porto das Runas, Castelo da Luz, Monastério da Luz, Capital da Príncia, Castelo Ravengard, Ilha Boreal, Acampamento Nômade, Poço Branco, Rio Escuro, Entreposto Sul.
- 4 Portos lendários: Porto da Prata, Porto Oeste, Porto Armaril, Porto Borália.
- Cânion dos Grifos (+ O Farol do Vazio, na aba B).

## Corte dos panoramas — o problema real do piloto
- Panorama gerado em 4:1; fatiado em 5, cada fatia fica 0,8:1, e a carta é ±5:7 (0,714:1). Ou seja: fatiar não basta, cada fatia ainda pede um reenquadramento.
- Decisão a testar no piloto: corte cego no centro × corte com ponto focal salvo por carta (x/y no JSON da carta), arrastável numa prévia.
- Um panorama inteiro primeiro, 5 cartas, antes de replicar para os outros 3.

## Armazenamento — proposta Drive + Firebase, papéis distintos
- Drive = arquivo-mestre: PNG em alta, fonte da verdade visual, backup.
- Firebase Storage = entrega web: versão comprimida que o Mini Me e o playground carregam rápido.
- A lista de cartas no Mini Me aponta para a versão web; clicar numa carta da lista mostra a carta compilada no placeholder, no lugar do texto atual.

## Ordem sugerida
1. Um panorama → 5 básicos fatiados com ponto focal ajustável.
2. Frame v1 dos básicos (nome, tipo, símbolo em vitral, `{T}: Adicione {X}.`) — comparar variantes numa carta só antes de fechar.
3. Exportar mestres + web, subir Drive + Firebase, ligar a lista do Mini Me.
4. Só então: Portais Rúnicos e Portos lendários. Depois, criaturas.
