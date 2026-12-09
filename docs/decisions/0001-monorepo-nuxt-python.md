# 0001 — Monorepo com site Nuxt e pipeline Python + DuckDB

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
O projeto tem duas naturezas distintas: processamento pesado de dados (centenas de milhões de
linhas de comércio bilateral) e um site visual e interativo.

## Decisão
- Monorepo único.
- `apps/web`: Nuxt 4 + TypeScript, gerenciado com pnpm.
- `pipeline`: Python + DuckDB, gerenciado com `uv`.
- O contrato entre os dois são arquivos JSON publicados, descritos por JSON Schema em `schema/`.
  Os tipos TS e os modelos Python são gerados ou validados a partir desse schema.

## Alternativas consideradas
- **Tudo em TypeScript** (DuckDB também roda em Node): uma linguagem só, mas o ecossistema de
  dados (pandas/polars, leitura de PDF/Excel de fontes oficiais, SDMX) é muito mais maduro em Python.
- **Repos separados**: dificultaria manter o contrato de dados e a documentação em sincronia.

## Consequências
- Duas toolchains (pnpm e uv), com comandos documentados no `CLAUDE.md`.
- O site nunca consulta dados brutos: só consome agregados pequenos já validados.
