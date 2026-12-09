# 0002 — Somente fontes primárias oficiais no site

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
A credibilidade do projeto depende de cada número ser verificável na origem.

## Decisão
- Só aparecem no site dados de **fontes primárias oficiais**: agências da ONU (UN Comtrade, FAO),
  agências governamentais (USGS, EIA, institutos nacionais de estatística) e organismos
  multilaterais que publicam séries próprias (World Bank, IMF).
- Fontes derivadas ou reconciliadas (ex.: **CEPII BACI**, derivado do Comtrade) ficam fora do MVP.
  Se entrarem um dia, aparecem com o rótulo "dado derivado" e o link da fonte primária subjacente.
- Discrepâncias entre o que o exportador e o importador reportam (*mirror data*) não são
  "corrigidas" em silêncio: o padrão é mostrar o que o país reportou e explicar a diferença na metodologia.

## Alternativas consideradas
- **Usar o BACI como base de comércio**: mais limpo e consistente, mas não é primário. Reavaliar
  se a qualidade do Comtrade bruto se mostrar inviável para a visualização.

## Consequências
- Mais trabalho de limpeza no pipeline.
- Cada fonte precisa de ficha em `docs/sources/` e entrada em `registry/sources.yaml`.
