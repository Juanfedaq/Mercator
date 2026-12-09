# 0010 — Preços: World Bank Pink Sheet (mensal, CC BY 4.0)

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
A camada de preços precisa de uma série internacional de referência para cada commodity do registry.

## Decisão
- Fonte: **World Bank Commodity Price Data (The Pink Sheet)**, planilha `CMO-Historical-Data-Monthly.xlsx`,
  aba "Monthly Prices", dólares correntes.
- Licença: **CC BY 4.0**, conforme o catálogo do Banco Mundial ("Commodity Prices – History and
  Projections", https://datacatalog.worldbank.org/search/dataset/0038238), cuja descrição corresponde a
  esses arquivos (atualização no 2º dia útil do mês). Publicar as séries completas é permitido, com atribuição.
- A URL do arquivo muda a cada edição: o conector a descobre na página oficial
  (https://www.worldbank.org/en/research/commodity-markets). `--url` é o plano B.
- Séries usadas (nomes exatos das colunas, em `registry/commodities.yaml`): Coffee, Arabica · Coffee, Robusta ·
  Soybeans · Crude oil, Brent · Crude oil, WTI · Iron ore, cfr spot · Copper.
- Publicamos a partir de **2010-01**, porque há quebras de série antigas (minério de ferro: contrato → spot em dez/2008).
  Quebras dentro do período (soja em 2021 e 2025) são explicadas na metodologia e na definição oficial,
  exibida no cartão.
- O preço é **mundial**: na camada Preços o mapa fica neutro, e o painel do país mostra a mesma referência
  com essa nota explícita.
- O link "verificar" aponta para a própria planilha oficial (não há link por célula).

## Alternativas consideradas
- **IMF Primary Commodity Prices**: cobertura parecida. Fica como segunda fonte, para conferência cruzada.

## Consequências
- Atualizar todo mês: `uv run mercator fetch wb-pinksheet && uv run mercator build && pnpm deploy`.
