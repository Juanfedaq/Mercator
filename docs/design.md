# Design system — Mercator (dark)

Documento vivo. Os valores abaixo são espelhados em `apps/web/app/assets/css/tokens.css`,
e **o CSS é a fonte de verdade**: mudou lá, atualize aqui no mesmo commit.
Decisão de base: [ADR 0008](decisions/0008-app-shell-motion-dark-design.md).

## Princípios
1. **O mapa é o palco.** A interface é fina e translúcida ao redor dele, nunca na frente sem motivo.
2. **Todo número tem fonte.** O link de fonte é parte do componente, não um rodapé.
3. **Movimento explica mudança.** Anima o que mudou (cor, posição, valor), nunca só para enfeitar.
4. **Calmo por padrão, rico sob demanda.** Detalhes aparecem no hover e no clique.

## Superfícies
| Token | Valor | Uso |
|---|---|---|
| `--bg` | `#0a0d13` | fundo da página / oceano |
| `--surface-1` | `#0f131b` | superfície dos gráficos (validada) |
| `--surface-2` | `#151a24` | painéis, cards |
| `--surface-glass` | `rgb(15 19 27 / .72)` + blur 16px | barras flutuantes sobre o mapa |
| `--land` | `#1f2737` | país sem dado |
| `--land-hover` | `#2f3a50` | país sob o cursor |
| `--land-selected` | `#2b3448` | país selecionado (com contorno `--accent`) |
| `--border` | `#252c3a` | divisórias, fronteiras |

## Texto
| Token | Valor |
|---|---|
| `--text-primary` | `#e8ecf3` |
| `--text-secondary` | `#9aa3b5` |
| `--text-muted` | `#6b7488` |

Fontes: **Inter** (UI, com `font-variant-numeric: tabular-nums` em números) e **JetBrains Mono** (códigos HS, ISO).

## Cores de dados (validadas: skill dataviz, superfície `#0f131b`)

As rampas usadas pelo mapa vivem em `apps/web/app/utils/palette.ts` (o JS precisa dos valores).
Classificação do coroplético: **quantis** (6 classes, limites arredondados a 2 algarismos), porque
valores de comércio são muito assimétricos. Mapa e legenda usam os mesmos limites.

- **Categórica** (máx. 3 séries em mapa/dispersão): `#338ced` azul · `#e76624` laranja · `#00a888` água.
  Resultado do validador: todas as checagens passam (pior CVD ΔE 12,8; pior visão normal ΔE 19,4).
- **Sequenciais = do claro ao forte** (pedido do usuário, 2026-12-09). Nas camadas com coroplético (comércio,
  produção), país sem dado ou zero = quase branco (`--land-empty #eef1f5`); pouco = tom leve; muito = cor mais
  forte e escura. A Antártida fica no tom escuro do mapa (nunca tem dado). Na camada de preços o mapa segue escuro.
  Tentativas anteriores, recusadas: "escuro = pouco, claro = muito" (o maior ficava pastel e parecia "menos") e
  "claro e saturado = muito" (ainda confundia). Construção em OKLCH: L ≈ 0,89→0,40, ΔE OKLab ≈ 9–11 entre passos e
  ≈ 9 entre o 1º passo e o branco.
- **Sequencial, comércio**: azul. `#c2dafe → #90bffa → #5f9eef → #3a7bdd → #295abc → #1f3c88`
- **Sequencial, produção**: pêssego → ferrugem. `#f6d5b8 → #f1b285 → #ed8c55 → #db6436 → #b74528 → #882d22`
- **Divergente** (ex.: saldo comercial): azul ↔ vermelho, com ponto médio cinza `#383838`.
- **Status** (reservado, sempre com ícone e rótulo): good `#0aac23` · warning `#fbb315` · serious `#f18a59` · critical `#dc3c3d`.
- **Acento de UI** (seleção, foco, controles ativos): `#f0c674` dourado. Nunca usado como cor de dado.
- **Valor estimado (dados espelho, ADR 0014)**: hachura a 45° sobre a cor do dado, com duas linhas (escura
  `--hatch-dark` + clara `--hatch-light`), porque uma só some num dos extremos da rampa. É codificação secundária
  (textura), não cor nova: a classe do país continua pela cor. Espessura e espaçamento em pixels de tela (multiplicados
  por `unit`), como os arcos. No ranking: "≈"; no painel: selo "Derivado" e nº de parceiros.

## Gráficos de linha (`PriceChart.vue`)
- Linhas de 2px, grade horizontal recessiva (`--border`), eixo Y a partir de zero, um único eixo.
- Até 3 séries, nas cores categóricas 1–3, com **rótulo direto** na ponta da linha (sem legenda separada).
  Rótulos são empurrados para não se sobrepor (mín. 14px).
- Ano selecionado: faixa branca a 6% com borda superior em `--accent`.
- Hover: mira tracejada, pontos nas séries e tooltip com mês, valor e unidade.
- Entrada: a linha "se desenha" (stroke-dashoffset, 1,1 s). Desligado com reduced-motion.

## Barras anuais (`YearBars.vue`)
- Uma barra por ano, topo arredondado de 4px, 2px de respiro, barras na série 2 a 45% e o ano selecionado em `--accent`.
- A coluna inteira é o alvo (botão): hover/foco mostra ano e valor no cabeçalho; clique escolhe o ano.
- Entrada: as barras crescem da base em cascata (12 ms por barra).

## Paleta de busca (`SearchPalette.vue`)
- Um só lugar para escolher produto e achar país. Abre pelo botão de produto do dock, por "Buscar" na barra,
  ou pelo teclado (`/` ou Ctrl/⌘+K).
- Sem texto: produtos em chips, agrupados por `group` do registry (Agricultura, Energia, Metais).
  Com texto: produtos (nome PT/EN, HS, descrição oficial) e até 8 países (nome sem acento ou ISO3).
- Teclado: ↑↓ move o destaque (lista única), Enter escolhe, Esc fecha. O país abre o painel; o produto troca na URL.
- Entrada: fade do fundo + painel desce 8px com leve escala (`--dur-base`).

## Linha do tempo
- Até 8 anos: controle segmentado com indicador deslizante (comércio).
- Mais que isso: scrubber (`input type=range`) com o ano em destaque e marcas a cada 5 anos (produção).
- ▶ avança 1 ano a cada 1,6 s (segmentado) ou 0,65 s (scrubber).

## Movimento
| Token | Valor | Uso |
|---|---|---|
| `--dur-fast` | 120ms | hover, foco |
| `--dur-base` | 280ms | painéis, tooltips, troca de conteúdo |
| `--dur-slow` | 600ms | recolorir mapa, zoom, contagem de números |
| `--ease-out` | `cubic-bezier(.2,.8,.2,1)` | entradas |
| `--ease-in-out` | `cubic-bezier(.65,0,.35,1)` | movimentos de câmera |

Com `prefers-reduced-motion: reduce`, as durações caem para ~1ms (fade apenas).

## Layout (app de tela única)
```
┌───────────────────────────────────────────────────────────┐
│ ◉ Mercator   [Comércio|Produção|Preços]  🔍 produto  PT/EN│  barra de vidro
│                                                ┌────────┐ │
│                 MAPA (Equal Earth)             │ painel │ │  painel desliza
│                 sempre montado                 │ país / │ │  da direita
│                                                │ produto│ │
│ ┌cartão────┐                                   └────────┘ │
│ │total, top5, legenda, fonte│                             │
│      [produtos…] [Exp|Imp] ▶ [2020 … 2023 2024*]          │  dock inferior
└───────────────────────────────────────────────────────────┘
```

## Interações
- **Hover em país**: clareia e ganha contorno dourado (120 ms); tooltip segue o cursor com
  nome, valor e fonte.
- **Clique**: câmera suave até o país (600 ms) e o painel desliza.
- **Esc** fecha o painel. Foco preso no painel aberto. Navegação completa por teclado.
- **Troca de ano/produto**: o mapa recolore interpolando; os números contam até o novo valor.

## Desempenho do mapa

Medido com Playwright e CPU 4× mais lenta (`Emulation.setCPUThrottlingRate`), quadros > 50 ms em 2 s de interação:

| Situação | Antes (2026-12-09) | Depois |
|---|---|---|
| Passar o mouse pelo mapa | 7 quadros longos (até 83 ms) | 0 |
| Trocar de ano | 4 (até 100 ms) | 1 (≈ 80 ms: leitura do JSON do ano) |
| Câmera (selecionar país) | 0 | 0 |

O que pesava e as regras que ficaram:
- **Geometria**: 1:50m completo = 1,5 MB de texto nos `<path>`. Agora `scripts/copy-geo.mjs` simplifica
  (topojson-simplify, ~35% dos pontos) e o `geoPath` usa `.digits(1)`: 0,4 MB. Nada de geometria mais detalhada
  sem medir de novo.
- **Nunca `filter` em `.country`** (o `brightness` do hover repintava o país inteiro; Rússia e Canadá são enormes).
  Hover = contorno desenhado por cima (halo escuro + traço claro), visível em país claro e escuro.
- O `backdrop-filter` dos painéis foi medido e não pesa aqui.
- **Duas camadas SVG** (WorldMap.vue): países embaixo; contornos de hover/seleção e arcos numa `<svg class="overlay">`
  por cima, com `will-change: transform`. Mudar o hover não repinta os 241 países.
- **Nada de `opacity` nem `filter` por país**: o escurecimento dos não selecionados usa `fill-opacity`; o brilho da
  seleção é um traço largo translúcido (não `drop-shadow`).
- **Painel grande sem `backdrop-filter`** (fundo 94% opaco): com o painel aberto, o desfoque dessa área dobrava
  as travadas. O vidro fica para barra, dock e tooltip, que são pequenos.
- Com CPU normal: 60 fps em hover, câmera e troca de ano, com painel e arcos abertos (2026-12-09).

## Arcos de fluxo
- Comércio, país aberto: arcos até os 5 maiores parceiros do fluxo atual (exportação sai do país, importação
  chega). Espessura ∝ √(valor/maior), 1,25–4,5 px; traço claro com halo escuro (legível no branco e no azul).
- Curva quadrática no plano do mapa (não grande círculo: não quebra no antimeridiano), "para cima".
- Âncora = centróide do maior polígono do país; a câmera enquadra país + parceiros.
- O desenho anima da origem ao destino (a direção do fluxo é o próprio traço). Sem `vector-effect` nos arcos:
  com `non-scaling-stroke` o Chrome picota o tracejado da animação no zoom; a espessura em px é convertida
  para unidades do mapa. `prefers-reduced-motion`: arcos aparecem prontos.
- Linha do tempo (▶) com país aberto: cada arco tem chave própria (origem>destino). Parceiro que continua só muda
  de espessura (transição `--dur-slow`); parceiro novo se desenha; o que sai some. A câmera só se move se algum
  ponto ficar fora do enquadramento de DESTINO (não do atual, que pode estar no meio da animação).

## Perfil do país (`CountryProfile.vue`, 2026-12-10)
É um cartão no painel do país, logo abaixo do comércio do produto: **tudo** o que o país exporta ou importa no ano da URL.

- Fluxo próprio (segmentado Exportações/Importações), que escreve `?flow` na URL, como o dock.
- Total com a posição no mundo e barras anuais (`YearBars` com `--bar-color: var(--series-1)`, azul do comércio;
  clicar escolhe o ano).
- Os 8 maiores capítulos: código em mono, nome oficial cortado com reticências (o nome completo fica no `title`) e
  participação no total. Depois, "+ N capítulos · valor".
- Os 5 maiores parceiros, somando todos os capítulos.
- Estimativa espelho: selo "Derivado" e nota com o nº de parceiros (ADR 0014).
- Fonte: o link "verificar" abre o maior capítulo; em PT, uma segunda linha cita a NCM (nomes).

## Camada Preços = painel (2026-12-10)
O preço de referência é mundial (Pink Sheet): escolher um país no mapa não muda nada. Por isso, na camada Preços:
- o mapa vira fundo (sem hover, clique nem tooltip; países a 55%) e o `PricesDashboard` cobre a área do mapa;
- destaque à esquerda (commodity do `?hs`, gráfico com até 3 séries, último valor, 12 meses, média do último ano
  completo) e grade com todas as commodities com preço (valor, variação, minigráfico); clicar numa ficha a destaca;
- filtros na URL: `?group=` (agricultura/energia/metais) e `?range=` (1y, 5y padrão, all);
- o dock sai de cena (o painel tem os próprios controles); entrar em Preços com um país aberto volta à visão
  mundial. Os preços seguem no painel do país, pelas outras camadas.
- Minigráficos são resumo dentro de um botão (o número está em texto ao lado); o gráfico de destaque tem hover.

## Câmera manual (2026-12-10)
- Roda do mouse/trackpad = zoom no ponto do cursor; arrastar = mover; celular: pinça e arrasto com um dedo.
  Botões + / − / ⟲ no canto (só ≥ 1100px; no celular e tablet disputariam espaço com o dock).
- Zoom máximo: `W/40` (~25 unidades de largura: Cingapura, Malta, Caribe ficam clicáveis). O centro não sai do mundo.
- Arrasto com mais de 5 px não vira clique. Selecionar país, abrir painel ou mudar arcos volta ao enquadramento
  automático; depois de mexer à mão, redimensionar (barra do navegador no celular) não rouba a câmera.
- Enquadramento do mundo corta abaixo de 60°S (Antártida nunca tem dado): mapa maior.
- Celular revisado em 390×844 e 360×740: anos do dock encolhem para caber; abaixo de 380 px a barra do topo aperta.
