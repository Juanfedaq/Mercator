# 0011 — Produção: FAOSTAT (bulk QCL, CC BY 4.0)

- **Status:** Aceito (formato de saída generalizado no [ADR 0012](0012-eia-usgs-production.md))
- **Data:** 2026-12-09

## Contexto
A camada de produção precisa de quantidades produzidas por país, comparáveis entre países e ao longo do tempo.
Para produtos agrícolas (café, soja), a referência oficial é a FAO.

## Decisão
- Fonte: **FAOSTAT, domínio QCL** ("Production: Crops and livestock products"), arquivo
  "All Data (Normalized)" do download em lote (`bulks-faostat.fao.org`). Sem chave de API.
  A edição é identificada pelo `DateUpdate` do catálogo oficial (`datasets_E.json`): se não mudou, nada é baixado.
- Licença: **CC BY 4.0** (FAO Statistical Database Terms of Use, https://www.fao.org/contact-us/terms/db-terms-of-use/en/).
  A citação segue o formato exigido pela FAO (§3) e é **gerada pelo pipeline** (`build.py::citation`),
  aparecendo na metodologia.
- Itens no `registry/commodities.yaml` (`production.faostat.item`): café verde (656) e soja (236).
- Elementos publicados: Production (5510, t), Area harvested (5312, ha) e Yield (5412, kg/ha), todos da FAO
  (nada calculado por nós). A flag de cada ano (A oficial, E estimado, I imputado, X externo) vai junto e
  aparece no painel do país quando não é oficial.
- Período: **2000 em diante**, porque o mapa tem fronteiras atuais. Entidades sem ISO3 atual (URSS, Sudão antigo…)
  são ignoradas e listadas no log do `build`.
- O total mundial é o agregado oficial da FAO (área 5000), não a soma dos países. Agregados regionais
  (≥ 5000) e a "China" agregada (351) não entram no mapa; China continental (41) vira CHN e Taiwan (214), TWN.
- M49 → ISO3 via `pycountry` (o M49 de país coincide com o ISO 3166-1 numérico).
- Link "verificar": página do país no FAOSTAT (`#country/<código FAO>`). O FAOSTAT não tem link profundo
  por consulta.
- Visual: rampa sequencial **laranja** (cor da série 2), linha do tempo com scrubber (25 anos não cabem em botões)
  e gráfico de barras anual (`YearBars.vue`) no cartão e no painel do país.

## Alternativas consideradas
- **API do FAOSTAT** (`faostatservices.fao.org`): exige cadastro/token desde 2024 e tem limites; o bulk é a mesma
  publicação, completo e versionado pela data de atualização.
- **USDA PSD**: tem café e soja, mas é estimativa do governo dos EUA. A FAO é o organismo multilateral de referência.

## Consequências
- O zip tem ~34 MB (545 MB descompactado). O CSV é extraído uma vez por edição em `data/work/faostat/`.
- Minérios e petróleo não estão na FAOSTAT: virão da USGS e da EIA (próximos ADRs). Até lá, o site
  mostra "em breve" para essas commodities.
- Atualização anual (a FAO publica uma vez por ano, em geral em dezembro):
  `uv run mercator fetch faostat && uv run mercator build && pnpm deploy`.
