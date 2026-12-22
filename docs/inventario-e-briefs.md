# Set de Magic de Aura e Umbra — Moldura Borderless
## Inventário e briefs de arte (documento interno — NÃO publicar)

> **Uso interno.** Nada deste documento vai a público. Nenhum conteúdo do livro 3 (*O Caos em Fúria*) é usado como cena pública aqui; as cenas dos briefs são **propostas de arte**, não cânone — Michel aprova, muda ou veta cada uma antes de qualquer geração.
> Fontes conferidas em 21/12/2026: `falcoia-review/src/data/mtgCardsDatabase.json` (banco de cartas do Mini Me/FalcoIA), `falcoia-review/src/data/universeData.ts` (camada proxy `MTG_CARDS` + `CHARACTERS` com `pdfCardIds`) e `falcoia-review/src/components/CharactersMtgView.tsx` (organização: aba Personagens × aba Banco de Cartas, filtros por cor/raridade/CMC).
> Moldura escolhida por Falco e aprovada por Michel: **Borderless** (a 2ª versão do Alaric na neve). Nenhuma imagem foi gerada neste documento — os briefs são para delegar ao Nanobanana.

---

## 1. Inventário

### 1.1 O banco em números

| Medida | Valor |
|---|---|
| **Total de cartas em `mtgCardsDatabase.json`** | **174** |
| Comuns (C) | 57 |
| Incomuns (I) | 46 |
| Raras (R) | 52 |
| Míticas (M) | 17 |
| Especiais | 2 |
| Cartas com poder/resistência preenchidos | 97 |
| Cartas da camada proxy (`MTG_CARDS` no `universeData.ts`) | 12 (8 de personagem, 1 relíquia, 3 reprints) |
| Personagens cadastrados em `CHARACTERS` (`universeData.ts`) | 8 (Falco, Alaric, Elyria, Cedric, Theon, Zoroar, Ulgaz, Amon) |
| **Personagens com rosto oficial fechado (retratos do Drive, 15/12/2026)** | **21** |
| **Desses 21, com pelo menos uma carta (banco e/ou proxy)** | **16** |
| **Desses 21, ainda sem nenhuma carta** | **5 — Brendon, Hilda, Hugo, Marc, Valkiria** |

Distribuição de cor no banco (campo `COR`): W 49 · B 27 · U 26 · R 17 · G 14 · Terreno 9 · demais combinações multicoloridas/incolores somam 32.

### 1.2 Cruzamento personagem × cartas × rosto

Legenda: **Banco** = `mtgCardsDatabase.json` · **Proxy** = `MTG_CARDS` no `universeData.ts` · **Rosto** = retrato oficial dos 21 (todos os listados têm rosto = sim, por definição desta tabela).

| # | Personagem | Cartas no Banco (nome · custo · tipo · P/R) | Carta Proxy | Situação |
|---|---|---|---|---|
| 1 | **Alaric** | — nenhuma pelo nome no banco — | Alaric, Herdeiro da Chama · {1}{W}{R} · Criatura Lendária — Humano Cavaleiro Guardião · 3/3 | Tem proxy + as 6 versões avulsas de **Alaric Smidson** enviadas por Michel (fora do banco; ver 1.3) |
| 2 | **Amon** | Amon, O ceifador sinistro · {1}{B}{B} · Criatura — Espectro Bruxo Zumbi · 1/3 · I — Amon Lotherin, o guerreiro decaído · {2}{W}{B} · Criatura — Paladino · 3/3 · R | Amon, Sussurro do Vazio · {2}{U}{B} · Criatura Lendária — Espírito Cultista do Vazio · 3/4 | Relacionadas no banco: O Grimório de Amon ({2}{B}, Artefato Lendário, R) e Cultista de Amon ({1}{B}, 2/2, I) |
| 3 | **André** | André, o Leal · {3}{G}{G} · Criatura Lendária — Cavaleiro Nômade · 3/5 · R | — | 1 carta |
| 4 | **Antônio** | Antônio, Fiel escudeiro · {3}{G} · Criatura Lendária — Cavaleiro Nômade · 4/4 · R | — | 1 carta |
| 5 | **Aziel** | Aziel, o último dos dragões · {4}{B}{R} · Criatura Lendária — Dragão · 6/7 · R — Dracolich Aziel, a ruína da Príncia · {3}{U}{B}{R} · Criatura Lendária — Dragão Zumbi · 6/6 · M | — | Relacionada: O Filactério de Aziel ({3}, Artefato Lendário, R) |
| 6 | **Brendon** | — | — | **Sem carta. Brief cria a primeira.** |
| 7 | **Cedric** | Cedric Falcamar · {3}{W}{W} · Criatura Lendária — Heladrin Paladino Aliado · 4/4 · R | Cedric, Lâmina do Exílio · {2}{R}{W} · Criatura Lendária — Humano Guerreiro · 4/3 | Banco e proxy divergem em custo/P/R — decidir qual é a carta-alvo da arte antes de gerar |
| 8 | **Elyria** | Elyria, Noviça da Luz · {W}{W} · Clérigo Aliado · 1/2 · I — Elyria Falcamar · {3}{W}{W} · Criatura Lendária — Heladrin Clérigo Aliado · 4/4 · M — Elyria, O Avatar da Luz · {5}{W}{W}{W} · Criatura Lendária — Anjo Clérigo · 9/9 · M — Elyria, O Avatar do Vazio · verso transformada · Criatura Lendária — Zumbi Clérigo · */* · Especial | Elyria Falcamar, Auri Heleonor · {2}{W}{W} · Criatura Lendária — Humana Clériga Guardiã · 2/4 | Personagem com mais cartas do set: 4 no banco + 1 proxy |
| 9 | **Falco** | Falco · {3}{U}{W} · Criatura Lendária — Grifo Aliado · 3/4 · R — Falco, o defensor da Príncia · {3}{W}{U}{G} · Criatura Lendária — Grifo Aliado · 5/5 · M | Falco, Defensor da Príncia · {2}{W}{U} · Criatura Lendária — Grifo Guardião · 4/4 | Três versões, três P/R — a arte serve a qualquer uma; a moldura é a mesma |
| 10 | **Gael** | Gael, o sábio heremita · {4}{G} · Criatura Lendária — Nômade Aliado · 1/5 · R | — | 1 carta |
| 11 | **Heleonor** | Heleonora, a renegada · {6} · Criatura Lendária — Cidadão Ladino · 3/3 · R | — | Atenção à grafia: no banco é **Heleonora**; no retrato, **Heleonor**. Não confundir com *Auri Heleonor*, que é o **alias da Elyria** |
| 12 | **Hilda** | — | — | **Sem carta. Brief cria a primeira.** Referências: retrato oficial + modelo 3D Hero Forge (ver 1.4) |
| 13 | **Hugo** | — | — | **Sem carta. Brief cria a primeira.** |
| 14 | **Íria** | Íria Smidson · {3}{W}{W} · Criatura Lendária — Clérigo Aliado · 4/4 · R — Íria, a inquisidora da Luz · verso (sem custo) · Criatura Lendária — Clérigo · 5/4 · R — Íria, a energia radiante · {7}{W}{W}{W} · Criatura Lendária — Heladrin Clérigo · 3/4 · M | — | 3 cartas (uma é verso de transformação) |
| 15 | **Luiz** | Luiz, o Regenerado · {2}{U}{G} · Criatura — Cidadão Ladino · 3/4 · R — Luiz, Ladrão e Assassino · {2}{B}{G} · Criatura — Cidadão Ladino · 3/3 · I | — | Duas faces do mesmo personagem: regenerado × ladrão |
| 16 | **Marc** | — | — | **Sem carta. Brief cria a primeira.** |
| 17 | **Octavius** | Octavius, o Guerreiro da Luz · {3}{W}{W} · Criatura Lendária — Paladino Aliado · 2/3 · R | — | 1 carta |
| 18 | **Valkiria** | — | — | **Sem carta. Brief cria a primeira.** |
| 19 | **Xander** | Xander, o Criador · {5}{R} · Criatura Lendária — Nephilim Elemental · X/X · M | — | Relacionada: Zekko, o preferido de Xander ({2}{R}{R}, 1/2, R) |
| 20 | **Zoroar** | — nenhuma pelo nome no banco — | Zoroar, Viajante das Eras · {1}{U}{R} · Criatura Lendária — Humano Mago Cronomante · 2/3 | Só proxy — carta-alvo bem definida |
| 21 | **Theon** | Theon, Acólito da Luz · {1}{W} · Clérigo Aliado · 2/1 · I | Theon, Baluarte da Príncia · {2}{G}{W} · Criatura Lendária — Humano Soldado Guardião · 3/5 | Banco e proxy são personagens-cartas bem diferentes (acólito jovem × baluarte) — decidir a fase antes de gerar. Theon = Althar Arkanis |

**Fora do cruzamento, de propósito:** Ulgaz tem carta no banco (Ulgaz, o necromante · {7}{B}{B}{B} · 10/10 · M) e proxy (Ulgaz, Arauto do Eclipse), mas **não tem retrato oficial** — fica fora desta leva de briefs, que é só para rostos fechados.

### 1.3 As versões avulsas do Alaric (enviadas por Michel em 21/12/2026, fora do banco)

São a origem da escolha da moldura — ficam registradas como referência de processo, não como cartas do banco:

| Versão | Custo | Tipo | P/R | Observação |
|---|---|---|---|---|
| Alaric Smidson (Normal · OGL) | {1}{W}{R} | Criatura Lendária — Cavaleiro Aliado | 1/3 | A "aprazível": correta, legível, arte presa na janela |
| **Alaric Smidson (Borderless · OGL)** | {1}{W}{R} | Criatura Lendária — Cavaleiro Aliado | 1/3 | **Moldura escolhida.** Arte vaza até a borda e invade a caixa de texto |
| Alaric Smidson (fotorrealista, moldura antiga) | {1} + 2 híbridos W/R | Criatura Lendária — Cavaleiro Aliado | 1/3 | Crédito "Michel Souza"; rosto cai no vale estranho foto/boneco |
| Alaric Smidson (MTGCardsmith C001) | {1} + 2 híbridos W/R | Criatura Lendária — Cavaleiro Aliado | 1/3 | Mesma foto, acabamento mais limpo, barra de colecionador |
| Alaric Smidson (chuva, MTGcardBuilder 001) | {1}{W}{W} | Criatura Lendária — Heladrin — Aliado | 1/3 | **A arte mais bela do lote** (ajoelhado na chuva, fósforo aceso, juramento da Guarda Real no flavor) — referência de *tom*, não de moldura |
| Alaric Smidson (chuva, variante de símbolo) | {1}{W}{W} | Criatura Lendária — Heladrin — Aliado | 1/3 | Mesma arte, outro símbolo de edição |

> Divergência a resolver com Michel antes da arte final do Alaric: o banco não tem Alaric; a proxy diz {1}{W}{R} 3/3 Herdeiro da Chama; as avulsas dizem 1/3 Cavaleiro Aliado (Boros) ou 1/3 Heladrin (mono-W). O brief abaixo mira a **versão Smidson Boros 1/3**, que é a da moldura escolhida.

### 1.4 Referência extra registrada — Hilda no Hero Forge

- **Hilda — modelo 3D no Hero Forge, config 529766598:** https://www.heroforge.com/load_config=529766598/
- Uso: referência de **corpo, pose e roupa** da Hilda, complementar ao retrato oficial (que manda no **rosto**).
- Hierarquia de referência da Hilda: 1º retrato oficial (identidade/rosto) → 2º Hero Forge config 529766598 (silhueta, postura, vestimenta) → 3º liberdade do artista dentro do brief.

---

## 2. Regras da moldura Borderless (valem para as 21 cartas)

1. **A arte é a moldura.** Imagem sangra até as quatro bordas, sem janela interna. No site, clicar na carta abre a imagem correspondente em tela cheia — a arte precisa nascer já pensando nesse formato vertical e nesse sangramento.
2. **Véu gradiente adaptativo na caixa de texto.** A caixa de regras é um véu translúcido sobre a arte, e a opacidade dele **varia carta a carta**: escurece o quanto a arte daquela carta exigir (arte clara/neve pede véu mais forte; arte escura, véu leve). Nem um tom a mais, nem um a menos. A "perna fantasma" da versão-teste do Alaric é o defeito que esta regra existe para matar.
3. **As cores variam por identidade da carta.** Título, linha de tipo, P/R e filetes seguem a identidade de mana da carta (Boros = branco/vermelho, Dimir = azul/preto etc.), nunca uma cor única do set.
4. **Legibilidade é inegociável.** Nome, custo, tipo, texto e P/R leem-se de primeira, em qualquer arte. Isso não é "aprazível" — é respeito com quem joga/lê.
5. **A liberdade mora na imagem, não na tipografia.** Estilo, composição, feiura, exagero, erro bonito: tudo permitido **dentro da arte**. Fora dela, a estrutura é estável.
6. **Um artista por carta.** Nenhum estilo se repete nos 21 briefs. Set de Magic de verdade é ópera com vários cantores, não coral afinado numa nota só.
7. **Régua de julgamento de toda entrega do Nanobanana:** pode ser **belo**, pode ser **feio-belo**; **não pode ser insípido nem só aprazível** — exceto as cartas marcadas de propósito como **pausa contemplativa** (no máximo 2 no set inteiro; neste plano: Antônio e Gael).

---

## 3. Briefs — um por personagem com rosto (21)

> Formato de cada brief: **carta-alvo · cena · estilo/artista · paleta · tom · preservar do rosto · liberdade de errar**.
> "Preservar" é sempre sobre o **retrato oficial** daquele personagem: geometria do rosto, olhar, idade aparente e identidade — o Nanobanana não troca a pessoa, troca o mundo em volta dela.

### 3.1 Alaric — a âncora
- **Carta-alvo:** Alaric Smidson (versão borderless, {1}{W}{R}, Cavaleiro Aliado, 1/3) — a que originou a moldura.
- **Cena:** não é a pose heroica com a espada flamejante. É o **instante antes**: ajoelhado na chuva, no acampamento enlameado, acendendo um fósforo que não quer acender — a chama pequena contra a floresta inteira molhada. A espada está embainhada, fora de cena. É o Alaric da arte da chuva, agora em gravura.
- **Estilo/artista:** **gravura em preto e branco tipo Gustave Doré** — hachura densa, céu pesado, luz rasgando a chuva. É o estilo-benchmark do set (o que Michel e Falco escolheram juntos, às cegas, no chat da beleza).
- **Paleta:** preto, branco e cinzas de tinta. Zero cor. O véu da caixa de texto pode ser o mais leve do set — a arte já é escura embaixo.
- **Tom:** **belo** — a nota contemplativa alta do set, sem ser pausa: há tensão (o fósforo pode apagar).
- **Preservar do rosto:** o rosto jovem do retrato, o olhar para cima/fora de quadro, a expressão de quem escuta antes de agir. Nada de envelhecer ou endurecer o Alaric.
- **Liberdade de errar/inventar:** a floresta, as barracas, as figuras ao fundo, a quantidade de chuva. Pode exagerar a hachura até quase abstração nas bordas. Erro bem-vindo: fósforo grande demais, como uma tocha em miniatura.

### 3.2 Amon — o feio-belo da leva
- **Carta-alvo:** Amon, O ceifador sinistro ({1}{B}{B}, Espectro Bruxo Zumbi, 1/3) — com leitura cruzada de Amon Lotherin, o guerreiro decaído: a arte deve deixar ver que **já foi um paladino**.
- **Cena:** o momento da queda, sem batalha: Amon sozinho, de joelhos entre velas apagadas, segurando o próprio grimório aberto no colo como quem segura um bicho morto. A sombra dele na parede **não combina** com a postura — a sombra está de pé.
- **Estilo/artista:** **óleo barroco tenebrista, escola de Caravaggio** — um único foco de luz brutal, fundo devorado pelo preto, carne pintada como carne.
- **Paleta:** preto betume, ocre, vermelho-seco de sangue velho. Nenhum roxo "mágico".
- **Tom:** **feio-belo** — a carta que o set usa para provar que a régua não é enfeite. Desconforto é o objetivo; repulsa gratuita, não.
- **Preservar do rosto:** o rosto do retrato reconhecível **sob** a corrupção — mesma estrutura, mesma pessoa. A queda só funciona se for ele.
- **Liberdade de errar/inventar:** anatomia levemente errada nas mãos (dedos demais na sombra), velas derretidas como arquitetura, o grimório sem texto legível. Erro bem-vindo: a sombra projetada com vida própria.

### 3.3 André, o Leal — xilogravura de cordel
- **Carta-alvo:** André, o Leal ({3}{G}{G}, Cavaleiro Nômade, 3/5).
- **Cena:** André segurando a rédea de **dois** cavalos ao mesmo tempo na beira de uma estrada de terra, olhando para trás — ele está esperando alguém que ficou para trás, e não vai embora sem essa pessoa. Lealdade como espera, não como discurso.
- **Estilo/artista:** **xilogravura brasileira de literatura de cordel** (linhagem de J. Borges) — corte bruto, preto chapado, composição frontal e narrativa.
- **Paleta:** preto sobre papel cru, com **uma** cor chapada: verde-musgo. Só.
- **Tom:** **belo** — beleza de madeira cortada à faca, sem polimento.
- **Preservar do rosto:** rosto do retrato traduzido para o corte da xilogravura sem virar caricatura: manter proporções e o olhar.
- **Liberdade de errar/inventar:** cavalos estilizados quase heráldicos, sol enorme, estrada em espiral. Erro bem-vindo: perspectiva ingênua, tamanho das figuras pela importância e não pela ótica.

### 3.4 Antônio, Fiel escudeiro — PAUSA CONTEMPLATIVA Nº 1
- **Carta-alvo:** Antônio, Fiel escudeiro ({3}{G}, Cavaleiro Nômade, 4/4).
- **Cena:** Antônio sentado numa pedra ao entardecer, **limpando a espada de outra pessoa** com um pano, o escudo encostado na perna. Nenhum inimigo, nenhum céu dramático. Só o trabalho quieto de quem serve.
- **Estilo/artista:** **têmpera sobre madeira, ícone bizantino com folha de ouro fosca** — frontalidade serena, sem perspectiva forçada.
- **Paleta:** dourado envelhecido, verde-sálvia, marrom de terra. Luz sem fonte: tudo aceso por igual, como num ícone.
- **Tom:** **aprazível de propósito — pausa contemplativa nº 1 de 2.** É a respiração do set. Aqui, e só aqui (e no Gael), "agradável" é a intenção declarada.
- **Preservar do rosto:** serenidade do retrato; o ícone pode simplificar os traços, mas o olhar tem que continuar sendo o dele.
- **Liberdade de errar/inventar:** auréola discreta formada por folhas em vez de ouro liso; mãos grandes demais, como nos ícones antigos. Erro bem-vindo: nenhuma sombra projetada — o mundo plano do ícone manda.

### 3.5 Aziel, o último dos dragões — o sublime
- **Carta-alvo:** Aziel, o último dos dragões ({4}{B}{R}, Dragão, 6/7) — a versão **viva**; o Dracolich fica para uma segunda arte, se houver.
- **Cena:** Aziel **pousado**, não atacando: uma asa cobrindo uma aldeia inteira da chuva como um telhado, a cabeça baixa na altura dos telhados, um olho aberto do tamanho de uma janela. Escala é a cena: ele é paisagem.
- **Estilo/artista:** **pintura romântica do sublime** (Turner / Caspar David Friedrich) — atmosfera engolindo as formas, luz de tempestade.
- **Paleta:** cinza-chumbo, âmbar de relâmpago distante, vermelho-ferrugem nas escamas só onde a luz bate.
- **Tom:** **belo** — belo de dar vertigem, não de enfeitar.
- **Preservar do rosto:** Aziel não tem "rosto de retrato" humano — preservar o **desenho de cabeça do retrato oficial** (chifres, focinho, olho) para ele ser reconhecível nas duas formas (vivo e dracolich).
- **Liberdade de errar/inventar:** anatomia da asa fundindo com as nuvens; aldeia em miniatura quase abstrata. Erro bem-vindo: chuva caindo **para cima** nas bordas da pintura, como em Turner tardio.

### 3.6 Brendon — cel anime anos 90 (carta a criar)
- **Carta-alvo:** **nenhuma ainda** — este brief cria a primeira carta do Brendon. Custo/tipo/P/R em aberto: a arte vem primeiro, a mecânica se decide depois, com Michel.
- **Cena:** Brendon **correndo contra o vento** numa ponte de corda sobre um cânion, rindo, segurando o chapéu/capuz com uma mão e uma carta/mensagem na outra — ele está levando uma notícia boa e não cabe em si. Movimento é a cena.
- **Estilo/artista:** **cel anime anos 90** — traço de tinta, cor chapada pintada à mão, céu de celulóide com nuvens redondas, grão de filme.
- **Paleta:** azul-céu saturado, vermelho do casaco/elemento de destaque, verdes de pintura de fundo (background art) mais escuros que o personagem.
- **Tom:** **belo** — energia e juventude, o set também precisa de ar nos pulmões.
- **Preservar do rosto:** rosto do retrato traduzido para o traço anime **sem** virar personagem genérico de anime: manter formato do rosto, cabelo e olhar do retrato.
- **Liberdade de errar/inventar:** linhas de velocidade, poeira em espiral, ponte balançando além da física. Erro bem-vindo: proporções levemente elásticas na corrida (smear frame).

### 3.7 Cedric — aquarela suja
- **Carta-alvo:** Cedric Falcamar ({3}{W}{W}, Heladrin Paladino Aliado, 4/4) — decidir com Michel entre esta e a proxy Lâmina do Exílio antes da geração final.
- **Cena:** Cedric **de costas para o espectador**, diante de uma porta de pedra entreaberta (Ravengard), a mão na maçaneta, parado há tempo demais. Não vemos o rosto inteiro — só o perfil quando ele quase desiste e olha para trás. O exílio é uma porta que ele mesmo tem que abrir.
- **Estilo/artista:** **aquarela e aguada de nanquim** — pigmento sangrando na água, bordas perdidas, papel aparente.
- **Paleta:** sépia, cinza-azulado de pedra molhada, um único ponto de vermelho gasto (o brasão/a capa). Quase monocromático, mas respirando.
- **Tom:** **feio-belo** — a aquarela vai borrar onde um óleo "acertaria"; o borrão é a memória do personagem.
- **Preservar do rosto:** no meio-perfil final, o rosto tem que ser o do retrato — estrutura e cansaço. Nada de Cedric rejuvenescido.
- **Liberdade de errar/inventar:** a porta pode ser grande demais para a parede; a água pode comer metade do cenário. Erro bem-vindo: gotejamento real de pigmento atravessando a cena.

### 3.8 Elyria — vitral
- **Carta-alvo:** Elyria Falcamar ({3}{W}{W}, Heladrin Clérigo Aliado, 4/4 · M) — a forma plena; Noviça e Avatar ganham artes próprias depois, se o set pedir.
- **Cena:** Elyria **atrás de um vitral por dentro da igreja** — nós a vemos através do vidro colorido, e a luz que passa por ela é a que ilumina a cena. Ela está com as mãos sobre o peito de alguém deitado (fora de quadro, só a mão do ferido segurando o pulso dela aparece). O milagre visto de fora, filtrado.
- **Estilo/artista:** **vitral medieval com chumbo (grisaille + vidro colorido)** — contornos de chumbo grossos, cor-luz, zero perspectiva realista.
- **Paleta:** branco-prata da grisaille, dourado, e **um** azul profundo. O vermelho fica proibido nesta carta — a Luz dela não é fogo.
- **Tom:** **belo** — a carta mais luminosa do set; o véu da caixa de texto precisará ser o mais forte de todos (arte claríssima), e isso já está previsto na regra da moldura.
- **Preservar do rosto:** o rosto do retrato reconhecível **através** da segmentação do chumbo — os pedaços de vidro não podem fatiar os olhos.
- **Liberdade de errar/inventar:** o chumbo desenha coisas que não existem na cena (asas sugeridas, raios); vidro com bolhas e falhas. Erro bem-vindo: um painel do vitral trocado por vidro transparente comum — a "falha" por onde entra luz de verdade.

### 3.9 Falco — placa ornitológica vitoriana
- **Carta-alvo:** Falco, o defensor da Príncia ({3}{W}{U}{G}, Grifo Aliado, 5/5 · M) — a maior das três versões.
- **Cena:** Falco **pousado num penhasco de Alta Montanha ao amanhecer**, uma pata sobre uma pedra de marco de fronteira, olhando para o mesmo ponto há horas. Não é voo nem ataque: é **vigia**. Abaixo, minúscula, a Príncia acorda.
- **Estilo/artista:** **ilustração ornitológica vitoriana colorida à mão** (placas de história natural, linhagem de Audubon/Gould) — precisão de pena por pena, pose de espécime nobre, fundo de paisagem em aquarela leve.
- **Paleta:** cores de placa antiga: papel marfim, dourado das penas, azul-desbotado do céu, verde-cinza da montanha. Leve amarelecimento de página velha nas bordas.
- **Tom:** **belo** — beleza de museu de história natural, com a estranheza fria de quem foi catalogado.
- **Preservar do rosto:** Falco é um grifo — preservar o **desenho de cabeça/bico/olho do retrato oficial** e a crista; ele é o símbolo do site e não pode virar "grifo genérico".
- **Liberdade de errar/inventar:** escala deliberadamente errada (Falco grande demais para o penhasco, como nas placas antigas); uma pena solta flutuando fora da "moldura natural". Erro bem-vindo: legenda científica falsa em latim riscada no canto da arte — some sob o véu, mas deve estar lá.

### 3.10 Gael, o sábio heremita — PAUSA CONTEMPLATIVA Nº 2
- **Carta-alvo:** Gael, o sábio heremita ({4}{G}, Nômade Aliado, 1/5).
- **Cena:** Gael **regando uma única muda** no meio de uma clareira enorme, com um regador velho. Só isso. A muda é pequena, ele é velho, a floresta inteira espera. Sabedoria como cuidado repetido.
- **Estilo/artista:** **óleo impressionista plein air** (Monet tardio / Pissarro) — pincelada visível, luz de fim de tarde, nada desenhado com contorno.
- **Paleta:** verdes em camadas, luz dourada quebrada em manchas, sombra violeta clara. Nenhuma cor pura.
- **Tom:** **aprazível de propósito — pausa contemplativa nº 2 de 2.** Fecha a cota de pausas do set: depois desta, nenhuma outra carta pode se esconder no "agradável".
- **Preservar do rosto:** o rosto do retrato dissolvido na pincelada **sem sumir** — quem conhece o retrato reconhece o Gael a dois metros da carta.
- **Liberdade de errar/inventar:** a clareira pode virar quase abstração de manchas; o regador pode brilhar mais que o personagem. Erro bem-vindo: nenhuma linha reta na imagem inteira.

---

### 3.11 Heleonor(a), a renegada — fotomontagem
- **Carta-alvo:** Heleonora, a renegada ({6}, Cidadão Ladino, 3/3) — grafia do banco; o retrato é "Heleonor".
- **Cena:** Heleonor **contando fichas de tesouro** numa mesa de taverna vista de cima, e cada ficha reflete um rosto diferente dela (a carta tem cinco habilidades, uma de cada cor — a arte mostra as cinco Heleonores). Ela olha para a câmera: foi pega, e não se importa.
- **Estilo/artista:** **fotomontagem/colagem dadaísta** (linhagem de Hannah Höch) — recortes de foto, papel de jornal, tesoura visível, escalas incompatíveis.
- **Paleta:** sépia de foto velha + recortes nas **cinco cores de mana**, pequenos e afiados, como confete cortado.
- **Tom:** **feio-belo** — colagem é feia por construção e bela por inteligência. É a carta mais "errada" do set, de propósito.
- **Preservar do rosto:** o rosto do retrato aparece **inteiro e fotográfico** no centro (é o único recorte não distorcido); as reflexões/fichas podem deformá-lo.
- **Liberdade de errar/inventar:** mãos recortadas de outras fotos, texto de jornal inventado e ilegível, costura aparente. Erro bem-vindo: um olho trocado por um recorte de moeda.

### 3.12 Hilda — art déco de Lempicka (PRIMEIRA LEVA, obrigatória)
- **Carta-alvo:** **nenhuma ainda** — este brief cria a primeira carta da Hilda. Custo/tipo/P/R em aberto; a arte manda, a mecânica se constrói sobre ela depois, com Michel.
- **Referências (hierarquia fixa):** 1º **retrato oficial** (rosto/identidade) → 2º **Hero Forge config 529766598** (corpo, pose, roupa — https://www.heroforge.com/load_config=529766598/) → 3º liberdade do brief.
- **Cena (anti-pin-up, por escrito):** Hilda **sentada à cabeceira de uma mesa de negociação** — não em pé posando. À volta, homens armados de pé, esperando a decisão **dela**. Ela está no meio de uma frase, uma mão espalmada sobre um mapa/contrato, a outra segurando uma taça **intocada**: ela não bebe enquanto negocia. O corpo está na cena como presença e poder estão — quem olha para a carta olha primeiro para o **olhar** dela, que encara o espectador como a próxima pessoa a ser avaliada. Nada de pose de calendário, nada de roupa desenhada para a câmera: a roupa é a do modelo do Hero Forge, roupa de quem trabalha e manda.
- **Estilo/artista:** **óleo art déco de Tamara de Lempicka** — volumes esculturais, pele de porcelana fria, geometria de máquina, elegância perigosa. Lempicka pintava mulheres que **decidem**; é o antídoto exato contra a pin-up genérica.
- **Paleta:** verde-esmeralda profundo, dourado frio, preto, e a pele em marfim azulado. Vermelho só num detalhe pequeno (um anel, um selo de cera) — o perigo mora no detalhe.
- **Tom:** **belo** — belo cortante, de superfície polida e intenção afiada. Se a entrega voltar "moça bonita de fantasia", **devolve-se o trabalho**: o brief pede a mulher mais perigosa da sala, e a sala sabe disso.
- **Preservar do rosto:** o rosto do retrato oficial sem retoque de "embelezamento": mesmos traços, mesma expressão-base; o estilo déco pode geometrizar, não pode trocar a pessoa. Corpo/pose/roupa seguem o Hero Forge, não a imaginação do gerador.
- **Liberdade de errar/inventar:** o cenário déco pode anacronizar (arcos, metal cromado, sombras geométricas) — Mércia não tem art déco, e é exatamente esse atrito que faz a carta. Erro bem-vindo: sombras dos homens ao redor desenhadas como arquitetura, maiores que eles.

### 3.13 Hugo — fotografia pintada à mão (carta a criar)
- **Carta-alvo:** **nenhuma ainda** — brief cria a primeira carta do Hugo.
- **Cena:** um **retrato de estúdio antigo**: Hugo sentado, de três quartos, diante de um fundo pintado de paisagem que claramente é um pano — a borda do pano aparece no canto. Ele segura algo pequeno que a foto não revela direito (fica entre os dedos, na sombra). A cena é a pose; a história é o que ele esconde.
- **Estilo/artista:** **fotografia de estúdio anos 1940 colorizada/pintada à mão** — preto e branco sob camadas imperfeitas de cor aplicada a pincel, como faziam os fotógrafos lambe-lambe e os estúdios de interior.
- **Paleta:** base cinza-prata fotográfica; cor só onde a "mão do colorista" passou: rosto levemente rosado demais, um azul impossível no fundo, um dourado errado num detalhe.
- **Tom:** **feio-belo** — a cor errada sobre a foto certa é a assinatura. Nostalgia com defeito.
- **Preservar do rosto:** o rosto do retrato é a **fotografia** — fidelidade fotográfica total; a pintura por cima não pode redesenhá-lo.
- **Liberdade de errar/inventar:** colorização vazando das bordas (cor no lugar errado), fundo-pano com paisagem de outro lugar. Erro bem-vindo: um objeto da cena esquecido em preto e branco.

### 3.14 Íria — simbolismo de Moreau
- **Carta-alvo:** Íria Smidson ({3}{W}{W}, Clérigo Aliado, 4/4) — a forma-base; a Inquisidora é verso e a Energia Radiante é o teto mítico, ambos para artes futuras.
- **Cena:** Íria **de perfil, costurando luz**: sentada diante de um tear/tecido escuro, ela puxa um fio dourado que, ao sair do tecido, vira luz de verdade e ilumina o rosto dela por baixo. Inquisição aqui é trabalho manual e paciente — ela examina fio por fio.
- **Estilo/artista:** **pintura simbolista de Gustave Moreau** — superfície joalheira, detalhe obsessivo, ouro e pedraria pintados até o excesso.
- **Paleta:** índigo profundo, ouro velho, branco de marfim; a luz do fio é o único branco puro da carta.
- **Tom:** **belo** — belo excessivo, quase sufocante de detalhe. O set precisa de uma carta que peque por excesso de ornamento, e é esta.
- **Preservar do rosto:** o perfil tem que ser o do retrato — queixo, nariz e olhar baixo reconhecíveis mesmo cercados de joalheria pintada.
- **Liberdade de errar/inventar:** o tecido pode conter cenas inteiras bordadas em miniatura (ilegíveis); joias flutuam. Erro bem-vindo: detalhe demais a ponto de a composição quase ruir — parar um passo antes.

### 3.15 Luiz — nanquim noir de HQ
- **Carta-alvo:** Luiz, Ladrão e Assassino ({2}{B}{G}, Cidadão Ladino, 3/3) — a face sombria primeiro; o Regenerado ganha a segunda arte como contraponto.
- **Cena:** Luiz **no meio de um beco entre duas luzes**: metade do corpo na luz de uma porta (onde ele é um cidadão comum, chapéu na mão), metade na sombra (onde a mão livre segura a faca baixa, sem pose). Ele está **atravessando** de um lado para o outro — a carta é o passo no meio.
- **Estilo/artista:** **nanquim de HQ noir europeia** — preto sólido, hachura de pincel seco, sem meios-tons fotográficos; a cor entra só como duas manchas chapadas (verde de um lado, preto do outro).
- **Paleta:** preto, branco de papel, verde-garrafa. Nada mais.
- **Tom:** **feio-belo** — o preto come metade do personagem, e é isso que conta quem ele é.
- **Preservar do rosto:** o rosto fica **na luz** e é o do retrato, sem deformação; a sombra pode deformar o corpo, nunca a cara.
- **Liberdade de errar/inventar:** o beco pode ser desenhado em perspectiva errada, expressionista; reflexos não batem. Erro bem-vindo: a sombra de Luiz desenhada meio passo **atrás** dele, como se não acompanhasse.

### 3.16 Marc — carvão e sanguínea (carta a criar)
- **Carta-alvo:** **nenhuma ainda** — brief cria a primeira carta do Marc.
- **Cena:** Marc **desenhado enquanto trabalha**: meio corpo inclinado sobre uma mesa de mapas/ferramentas (o ofício fica em aberto, a postura não), a mão suja de carvão segurando o próprio pulso para firmar o traço. É um estudo de ateliê que virou carta: vemos o personagem e o ato de fazê-lo ao mesmo tempo.
- **Estilo/artista:** **desenho renascentista de ateliê — carvão e sanguínea (giz vermelho) sobre papel kraft**, linhagem dos estudos de Leonardo/Michelangelo: anatomia estudada, partes inacabadas, anotações na margem.
- **Paleta:** papel kraft quente, preto de carvão, vermelho-sanguínea. Nenhuma outra cor — a carta é um desenho, não uma pintura.
- **Tom:** **belo** — beleza de estudo: o inacabado como verdade. Uma das cartas mais quietas do set sem ser pausa (há trabalho acontecendo).
- **Preservar do rosto:** o rosto é a parte **mais acabada** do desenho — é o do retrato, com estudo de luz e sombra completo. O resto pode dissolver em esboço; o rosto, não.
- **Liberdade de errar/inventar:** membros duplicados em estudos de posição (dois braços esboçados, um só "vale"), margens com medidas e rabiscos ilegíveis. Erro bem-vindo: um pedaço inteiro da cena apenas sugerido em três linhas.

### 3.17 Octavius, o Guerreiro da Luz — afresco romano
- **Carta-alvo:** Octavius, o Guerreiro da Luz ({3}{W}{W}, Paladino Aliado, 2/3).
- **Cena:** Octavius **plantando o estandarte** no alto de uma muralha recém-reconquistada, com dois clérigos minúsculos (as fichas 1/1 que a carta cria) segurando a base do mastro. Ele não olha para o inimigo: olha para a cidade atrás dele, conferindo se valeu a pena.
- **Estilo/artista:** **afresco mural de técnica romana/pompeiana** — pigmento sobre cal, craquelê de parede, figuras solenes de perfil e três quartos, arquitetura pintada como cenário de teatro.
- **Paleta:** ocre, vermelho-pompeiano, azul-cinza de céu de parede velha, branco de cal. Cores com idade: tudo levemente comido pelo tempo.
- **Tom:** **belo** — solenidade antiga. A carta mais "monumento" do set.
- **Preservar do rosto:** rosto do retrato em registro de afresco (simplificado pela técnica, não pela identidade): traços-chave intactos.
- **Liberdade de errar/inventar:** rachaduras do afresco atravessando partes não-essenciais; um pedaço da parede "perdido" (cal caída) onde haveria cenário. Erro bem-vindo: a rachadura passa **ao lado** do rosto de Octavius, nunca sobre ele — o tempo poupou o homem.

### 3.18 Valkiria — tapeçaria bordada (carta a criar)
- **Carta-alvo:** **nenhuma ainda** — brief cria a primeira carta da Valkiria.
- **Cena:** Valkiria **atravessando um campo de batalha já terminado**, a cavalo a passo, escolhendo: ela está parada diante de um guerreiro caído, decidindo — a mão estendida não tocou ainda. Não é a batalha; é o julgamento depois dela.
- **Estilo/artista:** **tapeçaria bordada medieval** (linhagem da Tapeçaria de Bayeux) — fio sobre linho, figuras planas costuradas, texto bordado na margem, fauna decorativa nas bordas.
- **Paleta:** lã tingida: vermelho-alaranjado, azul-acinzentado, verde-sálvia, amarelo-palha, sobre linho cru.
- **Tom:** **belo** — beleza têxtil, feita ponto a ponto; a violência toda já passou, e o fio a transformou em memória.
- **Preservar do rosto:** em tapeçaria o rosto é mínimo — preservar **o essencial do retrato** (formato, cabelo, olhar de perfil/três quartos) em linguagem de bordado, sem virar "donzela genérica".
- **Liberdade de errar/inventar:** proporções medievais (cavalo pequeno, pessoas grandes), pássaros decorativos na margem comentando a cena. Erro bem-vindo: a inscrição bordada com uma palavra inventada em latim de tapeçaria.

### 3.19 Xander, o Criador — arte visionária de rock progressivo
- **Carta-alvo:** Xander, o Criador ({5}{R}, Nephilim Elemental, X/X · M).
- **Cena:** Xander **de costas, pequeno, diante da própria criação**: uma paisagem de elementais nascendo do terreno — pedra virando gente de pedra, rio virando gente de água — e a silhueta dele mal cabe no canto inferior. O Criador é o menor elemento da própria carta; a criação é o monstro.
- **Estilo/artista:** **pintura visionária de capa de rock progressivo anos 70** (linhagem de Roger Dean) — arquiteturas orgânicas impossíveis, gradientes de aerógrafo, mundos flutuantes.
- **Paleta:** laranja de pôr-do-sol eterno, turquesa impossível, magenta de aerógrafo. Saturação sem vergonha.
- **Tom:** **belo** — belo lisérgico e grandioso; o set precisa de uma carta que estoure a escala de cor, e é esta.
- **Preservar do rosto:** Xander aparece pequeno e de costas — preservar a **silhueta e os elementos do retrato** (cabelo, porte, adereço) para a leitura "é ele" vir da postura, não do close. (Se Michel preferir o rosto visível, a alternativa aprovada é meio-perfil olhando a criação — decidir antes de delegar.)
- **Liberdade de errar/inventar:** física abolida: rios sobem, ilhas flutuam, elementais nascem em estágios simultâneos. Erro bem-vindo: horizonte duplicado, dois sóis de tamanhos diferentes.

### 3.20 Zoroar, Viajante das Eras — surrealismo
- **Carta-alvo:** Zoroar, Viajante das Eras (proxy, {1}{U}{R}, Mago Cronomante, 2/3) — sem carta no banco; a proxy é a alvo.
- **Cena:** Zoroar **sentado entre dois relógios de estação que discordam**, um em cada lado da plataforma, com uma mala em cada mão — e os dois Zoroares de reflexo (um mais jovem, um mais velho) esperando em plataformas diferentes ao fundo. Ele sorri para a câmera: sabe qual trem não vai chegar.
- **Estilo/artista:** **pintura surrealista clássica** (Magritte na lógica, Dalí na matéria) — técnica acadêmica impecável a serviço do impossível: céu diurno com postes acesos, objetos certos no lugar errado.
- **Paleta:** azul-céu de dia claro, verde-maçã, marrom de mala de couro, branco de nuvem pintada. Cores "corretas" demais — o errado é a lógica.
- **Tom:** **belo** — o belo do paradoxo limpo. Nada de relógio derretendo como clichê direto: a referência é o método, não o cartaz.
- **Preservar do rosto:** o rosto do retrato com fidelidade quase fotográfica (o surrealismo exige a âncora real): é ele, é o olhar dele, é o sorriso dele.
- **Liberdade de errar/inventar:** os reflexos podem ter idades diferentes; a mala pode projetar sombra de ampulheta. Erro bem-vindo: um dos relógios marca uma hora que não existe (13h), desenhada com total naturalidade.

### 3.21 Theon — relevo em pedra
- **Carta-alvo:** decidir a fase com Michel antes de gerar: **Theon, Acólito da Luz** ({1}{W}, Clérigo Aliado, 2/1, banco) × **Theon, Baluarte da Príncia** ({2}{G}{W}, Soldado Guardião, 3/5, proxy). Este brief mira o **Baluarte** (a fase que sustenta uma arte-relevo); o Acólito ganha arte própria se a leva 2 pedir.
- **Cena:** Theon como **friso de muralha**: ele segura, sozinho, uma viga/portão enquanto outros passam por baixo — o corpo é arquitetura, a muralha continua nele. Em relevo, a metáfora vira literal: ele é parte da parede da Príncia.
- **Estilo/artista:** **baixo-relevo em pedra esculpida, friso clássico** — fotografia de escultura com luz rasante, pedra calcária com musgo nas frestas.
- **Paleta:** pedra em tons de areia e cinza, musgo verde nas sombras, e luz dourada rasante de fim de tarde como única "cor quente".
- **Tom:** **feio-belo** — pedra lascada, nariz do relevo gasto pelos séculos (menos o dele: ver liberdade). O peso é a beleza.
- **Preservar do rosto:** o rosto do retrato **esculpido por último e sem desgaste**: num friso gasto inteiro, o rosto de Theon está intacto — é o ponto focal e a assinatura da peça.
- **Liberdade de errar/inventar:** figuras secundárias do friso desgastadas até virarem sugestão; inscrições em relevo ilegíveis. Erro bem-vindo: uma lasca de pedra caída justamente onde ficaria a "moldura" do friso — a borderless começa aí.

---

## 4. Ordem sugerida — Primeira leva (6 cartas)

Critério da leva: provar a moldura em **todas as direções ao mesmo tempo** — paletas diferentes, tons diferentes da régua, um não-humano, uma carta criada do zero — para o set nascer com cara de set, não de série.

| Ordem | Carta | Por quê nesta leva |
|---|---|---|
| 1 | **Hilda** (brief 3.12) | Obrigatória e estratégica: é a carta sem banco nenhum, com duas referências fortes (retrato + Hero Forge 529766598) e o brief mais arriscado (anti-pin-up, Lempicka). Se a régua segura a Hilda, segura qualquer uma. |
| 2 | **Alaric** (brief 3.1) | A âncora: protagonista, moldura nasceu dele, e a gravura P&B tipo Doré é o benchmark de tom que Michel já aprovou às cegas. Abre o set com a nota mais alta e mais quieta. |
| 3 | **Elyria** (brief 3.8) | O contraponto luminoso do Alaric: vitral claríssimo testa o **véu adaptativo no extremo oposto** (arte mais clara do set). Se a legibilidade sobrevive ao vitral, sobrevive a tudo. |
| 4 | **Amon** (brief 3.2) | O polo da sombra e o **feio-belo** declarado: óleo tenebrista prova que o set não é uma coleção de pôsteres bonitos. Sem o Amon na leva 1, a régua belo/feio é só discurso. |
| 5 | **Falco** (brief 3.9) | O único não-humano da leva e o símbolo do site: testa a moldura com criatura, pena e paisagem — e é a carta que o visitante do griphom.com reconhece primeiro. |
| 6 | **Zoroar** (brief 3.20) | Fecha a leva abrindo o tempo: surrealismo limpo, paleta Izzet (U/R) que nenhuma outra carta da leva tem, e uma carta que hoje só existe como proxy — a arte puxa o banco para cima. |

**Paletas da leva 1:** déco esmeralda/preto (Hilda) · P&B (Alaric) · vitral branco/azul/ouro (Elyria) · tenebrismo preto/ocre (Amon) · placa marfim/dourado (Falco) · surrealismo azul-dia (Zoroar). Nenhuma conversa com a outra — é assim que um set de Magic se apresenta.

**Leva 2 (sugestão, sem brief novo — já estão neste documento):** Cedric (aquarela suja), Luiz (nanquim noir), Íria (simbolismo), Aziel (sublime), Heleonor (fotomontagem), Xander (visionário) — a leva do meio, quando a moldura já estiver provada.

**Pausas contemplativas:** Antônio (3.4) e Gael (3.10) ficam **fora das levas de impacto** de propósito — entram quando o set já tiver barulho suficiente para o silêncio deles ser ouvido.

---

## 5. Pendências para Michel (não bloqueiam os briefs)

1. **Alaric:** qual é a carta canônica — Smidson Boros 1/3 (avulsas), Herdeiro da Chama 3/3 (proxy) ou Heladrin mono-W 1/3 (versões da chuva)?
2. **Cedric:** Falcamar {3}{W}{W} 4/4 (banco) × Lâmina do Exílio {2}{R}{W} 4/3 (proxy).
3. **Theon:** Acólito {1}{W} 2/1 (banco) × Baluarte {2}{G}{W} 3/5 (proxy) — o brief mira o Baluarte.
4. **Heleonor × Heleonora:** unificar a grafia (retrato × banco) antes de a carta ir para o site.
5. **Cartas a criar (Brendon, Hilda, Hugo, Marc, Valkiria):** custo/tipo/P/R definidos **depois** da arte aprovada — a imagem nasce primeiro, a mecânica serve a ela.
6. **Xander:** rosto de costas/pequeno (brief atual) × meio-perfil visível — decidir antes de delegar.

*Fim do documento interno. Nenhuma imagem gerada, nenhum repositório alterado.*

---

## Correção — 21/12/2026, 00:15 (cartas HML fora do Mini Me)

Michel enviou 3 cartas Borderless da série HML que NÃO estavam no banco do Mini Me — o inventário acima precisa desta correção:
- **Alaric, o aprendiz** — {W}{R}, Aprendiz Aliado, Suporte 1, Ímpeto, Treinamento, 1/2, arte óleo/floresta.
- **Brendon, líder dos aspirantes** — {1}{W}, Aprendiz Aliado, Suporte 1, Vigilância, Valente (texto cita "Brendon Thal"), 1/2. **Brendon TEM carta** — sai da lista dos 5 sem carta.
- **Marc, leal companheiro** — {1}{W}, Aprendiz Aliado, Suporte 1, Iniciativa, {1}{T}: Vidência 1, 2/1. **Marc TEM carta** — sai da lista dos 5 sem carta.

Sem carta (corrigido): **Hilda, Hugo, Valkiria** (3, não 5).
Observação de direção de arte: as 3 HML compartilham o mesmo estilo óleo/floresta ensolarada e o mesmo ciclo (Aprendiz Aliado) — coerência de ciclo dentro do set, distinta da variedade entre ciclos/personagens principais. Moldura Borderless confirmada também por Michel ("eu também prefiro borderless").

---

## Correção 2 — 21/12/2026, 00:19: A FONTE DA VERDADE É A PLANILHA

Michel esclareceu: o JSON/PDF do Mini Me foi uma transformação feita no alpha a partir da planilha original dele, `Os Guardiões da Luz_MTG.xlsx`, onde ele desenhou TODAS as cartas. A transformação PERDEU cartas. Números conferidos na planilha (abas por cor: W 59, U 40, B 40, R 29, G 33, L 16, C 0, Ciclos 24):

- **Total real: 241 cartas** (não 174 do JSON — 67 cartas se perderam na conversão).
- **TODOS os 21 personagens com rosto têm carta na planilha** (a lista de "sem carta" está cancelada): Alaric 3, Amon 6, André 1, Antônio 1, Aziel 3, Brendon 1, Cedric 1, Elyria 4, Falco 2, Gael 1, Heleonora 1 (grafia "Heleonora, a renegada", em Ciclos), Hilda 1, Hugo 1, Íria 3, Luiz 3, Marc 1, Octavius 1, Valkyria 2, Xander 2, Zoroar 6, Theon 1.
- **Alaric Smidson EXISTE** — é a primeira linha da aba W (M, {1}{W}{R}, 1/3, o texto das 6 versões avulsas). O JSON o tinha perdido/manglado.
- **Hilda canônica:** "Hilda, a rainha das runas" — R, {3}{R}{R}, 3/4, Criatura Lendária Heladrin Mago Rúnico, Parceira de Hugo, o guardião de Alta Montanha; ao entrar desvira até 2 terrenos/artefatos; {1}{R} sacrificando artefato busca um Portal Rúnico. O brief dela deve partir DISSO (runas, portais, magia vermelha, parceria com Hugo), não de cena inventada de negociação.
- **Hugo canônico:** "Hugo, o Guardião de Alta Montanha" — {2}{W}{R}, 2/4, Golpe Duplo, Parceiro de Hilda; ganha vida por Portais Rúnicos.
- Regra daqui pra frente: divergência planilha × JSON/proxy = **a planilha vence**.
