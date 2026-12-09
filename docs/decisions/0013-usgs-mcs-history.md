# 0013 — Histórico dos minérios: juntar edições do MCS (2022–atual)

- **Status:** Aceito
- **Data:** 2026-12-09
- **Substitui em parte:** [ADR 0012](0012-eia-usgs-production.md) (alternativa "somar edições antigas do MCS", antes recusada)

## Contexto
Cada edição do USGS Mineral Commodity Summaries traz só 2 anos. Com uma edição, os minérios tinham 2024–2025,
contra 2000 em diante nas fontes agrícolas e de energia.

## Decisão
- Baixar também as edições **MCS2022 a MCS(atual−1)**, que são imutáveis (baixadas uma vez):
  - MCS2022–2024: um data release por mineral, arquivo `mcs<ano>-<abrev>_world.csv`;
  - MCS2025: arquivo mundial consolidado `MCS2025_World_Data.csv` (slug `mcs2025-world`, compartilhado).
  MCS2020/2021 não têm data release por mineral no ScienceBase.
- Formato "largo" (`Prod_kt_2021`, `Prod_kt_est_2022`, `PROD_2023`, `PROD_EST_ 2024`). A série é achada pelo
  campo `Type` contendo `legacy_type` do registry (o texto muda entre edições), e o mineral pela coluna `COMMODITY`
  quando existe (`chapter` no registry).
- **Cada ano vem da edição mais recente que o traz** (o 1º ano de uma edição é revisado; o 2º, estimado → flag E).
- **Proveniência por ano**: o JSON ganha `ds[]` (dataset_id de cada ano), e o link de fonte do site segue o ano
  selecionado. Todos os manifestos usados entram no índice.
- Nomes de países: limpeza de qualificadores (`"United States (includes Puerto Rico)"`), mas o mapa explícito de
  nomes é consultado ANTES da limpeza (`"Congo (Kinshasa)"` ≠ `"Congo"`).

## Alternativas consideradas
- **Minerals Yearbook** (volume I, tabelas por mineral com 5 anos): daria séries mais longas, mas as planilhas
  variam muito e saem com ~2 anos de atraso. Fica para uma fase futura.
- **BGS World Mineral Statistics**: fonte oficial britânica com séries longas; licença a verificar.

## Consequências
- Minérios passam a 2020–2025 (6 anos). Ainda mais curtos que os agrícolas.
- Revisões entre edições aparecem como quebras (ex.: China, minério de ferro 2022: estimado em 380 Mt no MCS2023,
  revisado para 272 Mt no MCS2024). Mostramos o número da edição mais recente, com o link para ela.
- Uma edição nova por ano (fevereiro) empurra a anterior para "antiga": `fetch usgs-mcs` cuida das duas.
