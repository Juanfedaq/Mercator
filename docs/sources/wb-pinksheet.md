# World Bank Pink Sheet (`wb-pinksheet`)

> Entrada correspondente: `registry/sources.yaml` → `wb-pinksheet` · Decisão: [ADR 0010](../decisions/0010-pinksheet-prices.md)

## O que é
"World Bank Commodity Price Data (The Pink Sheet)", publicado pelo Prospects Group do Banco Mundial.
Preços mensais nominais em US$ de ~70 commodities, desde 1960, compilados de bolsas e organismos
(LME, OIC, Bloomberg, EIG, OPEP…). É a série de referência que o próprio Banco Mundial publica.

## Cobertura
Mundial (preços de referência) · mensal · 1960–presente (no Mercator: 2010-01 em diante).

## Acesso (conferido em 2026-12-09)
- Página: https://www.worldbank.org/en/research/commodity-markets (tabela "Recent Reports and Data").
- Planilha mensal (edição dez/2026):
  https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx
  O trecho `/doc/<hash>-<id>/` muda entre edições: o conector o descobre na página.
- Sem autenticação. Atualizada no 2º dia útil do mês (próxima: 2027-01-05).

## Formato
Aba "Monthly Prices": linha 4 = "Updated on …", linha 5 = nomes das séries, linha 6 = unidades
(`($/kg)`, `($/mt)`, `($/bbl)`, `($/dmtu)`), dados a partir da linha 7 com período `AAAAMmm` (ex.: `2026M11`).
Valores ausentes como `…`. Aba "Description": definição oficial e fontes de cada série.

## Licença e citação
CC BY 4.0 (catálogo, dataset 0038238). Citar: "World Bank Commodity Price Data (The Pink Sheet)".

## Como gerar o link público
`public_url` = URL da planilha da edição baixada.

## Armadilhas conhecidas
- Os nomes das colunas não coincidem com o início do texto na aba Description
  (ex.: "Crude oil, Brent" vs "Crude oil, UK Brent 38` API"). Mapeamento em `publish.py::DESC_PREFIX`.
- Quebras de série: minério de ferro era contrato anual até nov/2008 (depois spot 62% Fe c.f.r. China);
  soja mudou de referência em jan/2021 (CIF Rotterdam) e em jan/2025 (FOB US Gulf).
- `dmtu` = dry metric ton unit (minério de ferro).
- Existe uma aba "Mismatch Details" na planilha: ainda não analisada.

## Histórico
- 2026-12-09: ficha criada; licença, URL e formato conferidos; conector implementado.
