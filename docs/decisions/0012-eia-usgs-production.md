# 0012 — Produção: EIA (petróleo) e USGS MCS (minérios), formato comum por série

- **Status:** Aceito (o ponto "só a edição atual do MCS" foi substituído pelo [ADR 0013](0013-usgs-mcs-history.md))
- **Data:** 2026-12-09
- **Complementa:** [ADR 0011](0011-faostat-production.md) (o formato de saída passa a ser comum a todas as fontes)

## Contexto
Petróleo, minério de ferro e cobre não estão na FAOSTAT. Para eles as referências oficiais são a EIA (energia)
e o USGS (minerais). O cobre tem dois produtos de comércio (minério, HS 2603, e refinado, HS 7403), que
correspondem a duas produções diferentes (mina e refinaria).

## Decisão
- **Petróleo: EIA International Energy Data**, download em lote `INTL.zip` (sem chave), geoset
  `INTL.57-1-TBPD.A` ("Crude oil including lease condensate production", anual, mil barris/dia).
  Publicado em barris/dia, 2000 em diante. País já em ISO3; agregados (WLD, regiões, listas "ARE+BHR+…") ficam
  de fora do mapa, e o WLD é o total mundial. Edição = `last_updated` do `manifest.txt` dos bulks.
  Licença: domínio público (EIA Copyrights and Reuse). Citação: "Source: U.S. Energy Information Administration (mês ano)".
  "Verificar": página do país na EIA (`/international/analysis/country/<ISO3>`).
- **Minério de ferro e cobre: USGS Mineral Commodity Summaries**, data release anual no ScienceBase
  (`MCS<ano>_Commodities_Data.csv`), achado por busca do título "Mineral Commodity Summaries <ano> Data Release".
  Licença CC0. Minério de ferro = "Mine production: Usable ore"; cobre = "Mine production" (→ HS 2603) e
  "Refinery production" (→ HS 7403), em conteúdo de cobre.
  Limites aceitos: **só 2 anos por edição** (o último estimado → flag E), **só os maiores produtores** por nome;
  o resto vem em "Other countries" (publicado em `others`, fora do mapa, e explicado na legenda como
  "não listado individualmente"). O total mundial só existe arredondado ("…, rounded") e é o usado.
  Países vêm por nome; o mapeamento para ISO3 é explícito (`usgs_mcs/publish.py::NAMES`) e nome desconhecido
  derruba o build. "Verificar": DOI do data release.
- **Formato comum** (`pipeline/.../production.py`): `data/production/{id}.json` com `v` (valor), `f` (flags),
  `unit` (`t` ou `bbl/d`), `item.code/name`, `world` oficial e `others` opcional. O registry lista
  séries em `commodities[].production[]`, cada uma com `id`, fonte e, se preciso, `hs` e `name`.
  O site escolhe a série pelo HS do produto selecionado.

## Alternativas consideradas
- **API v2 da EIA**: exige chave e paginação; o bulk é a mesma base, completa.
- **USGS Minerals Yearbook** (séries longas, por país): planilhas por país e por ano, com formatos variáveis.
  Fica para uma fase futura, para dar histórico aos minérios.
- **Somar edições antigas do MCS** para ter mais anos: os formatos dos data releases mudam entre edições,
  e os anos antigos são revisados. Não vale o risco agora.

## Consequências
- Minérios mostram só 2024–2025 (barras e controle segmentado); petróleo e agrícolas, 2000 em diante (scrubber).
- A chave EIA_API_KEY deixa de ser necessária (fica opcional no `.env.example`).
- Atualização: EIA mensal/contínua (`fetch eia`), USGS anual em fevereiro (`fetch usgs-mcs`).
