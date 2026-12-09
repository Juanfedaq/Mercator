# USGS Mineral Commodity Summaries (`usgs-mcs`)

> Entrada correspondente: `registry/sources.yaml` → `usgs-mcs` · Decisão: [ADR 0012](../decisions/0012-eia-usgs-production.md)

## O que é
Publicação anual do National Minerals Information Center do U.S. Geological Survey: estatísticas dos EUA e
produção mundial por país de ~90 minerais não combustíveis. Fonte oficial do governo dos EUA, usada como
referência mundial para minerais.

## Cobertura
Maiores produtores de cada mineral (o resto em "Other countries") · anual · **só os 2 anos mais recentes por
edição** (MCS2026: 2024 e 2025, este estimado).

## Acesso (conferido em 2026-12-09)
- Item do ScienceBase da edição: busca por título exato "Mineral Commodity Summaries <ano> Data Release"
  em https://www.sciencebase.gov/catalog/items?q=...&format=json (MCS2026: item `696a75d5d4be0228872d3bf8`).
- Arquivo: `MCS<ano>_Commodities_Data.csv` (~3 MB), listado em `files[]` do item. Sem autenticação.
- Colunas: `MCS chapter, Section, Commodity, Country, Statistics, Statistics_detail, Unit, Year, Value, Notes,
  Is critical mineral 2025, Other notes`.
- Séries usadas (`Commodity` / `Statistics_detail`): Iron Ore / "Mine production: Usable ore";
  Copper / "Mine production"; Copper / "Refinery production". Unidade: thousand metric tons.

## Licença e citação
CC0 1.0 (campo `rights` do item). Citação do próprio item (gravada no manifesto e mostrada na metodologia):
"National Minerals Information Center, 2026, U.S. Geological Survey Mineral Commodity Summaries 2026 Data
Release: U.S. Geological Survey data release, https://doi.org/10.5066/P1WKQ63T."

## Como gerar o link público
`public_url` = DOI do data release (extraído da citação). Não há página por país.

## Armadilhas conhecidas
- Codificação **cp1252**, não UTF-8 (ex.: "Salient Statistics—United States" com travessão).
- Cada valor aparece duas vezes: exato (`Statistics_detail`) e arredondado (`…, rounded` / `…: rounded`).
  O **World total só existe na versão arredondada**.
- `Notes` começa com "Estimated." nos estimados (o ano mais recente inteiro).
- `Value` com vírgula de milhar ("5,510"); sigilosos como "W"; há `Year` = "2021–24" em outras seções.
- Países por nome: "Congo (Kinshasa)", "Korea, Republic of", "Russia", "Iran", "Turkey", "Burma"…
  Mapeamento em `usgs_mcs/publish.py::NAMES`; nome novo derruba o build de propósito.
- O ID do item no ScienceBase muda a cada edição (publicada em fevereiro).

## Histórico
- 2026-12-09: ficha preenchida; licença, acesso e formato conferidos; conector e publish implementados
  (minério de ferro, cobre de mina e refinado).
