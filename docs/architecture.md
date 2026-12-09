# Arquitetura

## Visão geral

```
 fontes oficiais           pipeline (Python + DuckDB)                    site (Nuxt, estático)
┌──────────────┐   fetch   ┌──────────┐  normalize  ┌───────────┐ publish ┌───────────────────┐
│ UN Comtrade  │──────────▶│ data/raw │────────────▶│ canônicas │────────▶│ public/data/*.json│
│ FAOSTAT      │           │(imutável)│             │ (DuckDB)  │ agrega  │ mapa · painéis    │
│ USGS · EIA   │           └────┬─────┘             └───────────┘         │ links de fonte    │
│ World Bank   │                │ manifesto (hash, url, data)             └─────────┬─────────┘
│ IMF …        │                ▼                                                   │ rsync/ssh
└──────────────┘        data/manifests/*.json  ◀──── dataset_id em cada registro     ▼
                                                                    juanaquino.com.br/mercator
```

## As três camadas de dados

| Camada | Pergunta | Fontes iniciais | Chave de produto |
|---|---|---|---|
| **Comércio** | Quem vende o quê para quem? | UN Comtrade | código HS |
| **Produção** | Quem produz quanto? | FAOSTAT, USGS, EIA | item FAO / mineral USGS / série EIA |
| **Preços** | Quanto custa no mercado mundial? | World Bank Pink Sheet, IMF PCPS | série de preço |

Cada fonte usa sua própria classificação. O **`registry/commodities.yaml`** liga tudo: um
`commodity_id` (ex.: `coffee`) aponta para os códigos HS, o item FAO e a série de preço
correspondentes. É isso que permite mostrar no mesmo painel "o Brasil produz X, exporta Y,
e o preço mundial está em Z".

## Tabelas canônicas (pipeline)

```
trade_flows(year, reporter_iso3, partner_iso3, flow, hs_rev, hs_code,
            value_usd, qty, qty_unit, net_weight_kg, dataset_id)
production (year, country_iso3, commodity_id, source_item, value, unit, dataset_id)
prices     (date, commodity_id, series_id, value, unit, currency, dataset_id)
```

## Proveniência

- `fetch` grava o arquivo bruto intacto em `data/raw/<source>/…` (fora do git) e um **manifesto**
  em `data/manifests/<dataset_id>.json` (no git) com URL ou consulta exata, data de coleta, hash SHA-256 e licença.
- `dataset_id` = `<source>:<slug>:<AAAA-MM-DD>` (ex.: `comtrade:annual-hs2-2023:2026-12-09`).
- Todo registro canônico e todo JSON publicado carrega `dataset_id`. O site resolve o ID para
  nome da fonte, link e data de coleta.
- Detalhes em [ADR 0003](decisions/0003-provenance-model.md).

## Site

```
app/layouts/default.vue   WorldMap (sempre montado) + TopBar + <slot> (o painel da rota)
app/pages/index.vue        sem painel: só o cartão de introdução
app/pages/country/[iso3]   painel do país (AppPanel)
app/pages/methodology.vue  painel de metodologia (AppPanel)
```

- Nuxt 4, gerado estático (`nuxt generate`) com `app.baseURL = '/mercator/'`.
- Mapa: D3-geo, projeção Equal Earth, fronteiras Natural Earth (TopoJSON). Arcos de fluxo com
  deck.gl quando o volume exigir. Ver [ADR 0005](decisions/0005-map-stack.md).
- i18n PT/EN via `@nuxtjs/i18n` (`prefix_except_default`): PT em `/mercator/…`, EN em `/mercator/en/…`.
- Estado da visualização na URL (`?hs=0901&year=2024&country=BRA`), para que tudo seja compartilhável.
- Dados fatiados por camada, produto e ano. O navegador baixa só a fatia necessária.

## Deploy

`nuxt generate` → `tar` via SSH (troca atômica) para o host `cantata` (Hostinger). Ver [ADR 0004](decisions/0004-static-hosting-hostinger.md).
