# EIA International Energy Data (`eia`)

> Entrada correspondente: `registry/sources.yaml` → `eia` · Decisão: [ADR 0012](../decisions/0012-eia-usgs-production.md)

## O que é
Base internacional da U.S. Energy Information Administration (agência de estatística do Departamento de
Energia dos EUA): produção, consumo, reservas e comércio de energia por país. Compilada de fontes nacionais,
de organismos (OPEP, IEA) e de estimativas próprias.

## Cobertura
~230 países e territórios · anual, trimestral e mensal · 1973–presente (anual de petróleo até 2025 nesta edição).
No Mercator: anual, 2000 em diante.

## Acesso (conferido em 2026-12-09)
- Manifesto dos bulks: https://www.eia.gov/opendata/bulk/manifest.txt (`dataset.INTL.last_updated` = edição).
- Arquivo: https://www.eia.gov/opendata/bulk/INTL.zip (~25 MB; `INTL.txt` de 130 MB, uma série JSON por linha).
  `https://api.eia.gov/bulk/INTL.zip` redireciona para lá. Sem chave.
- Série usada: geoset `INTL.57-1-TBPD.A` = "Crude oil including lease condensate production", mil barris/dia.
  Cada série: `series_id` (ex.: `INTL.57-1-BRA-TBPD.A`), `geography` (ISO3), `units`, `data: [[ano, valor]]`.

## Licença e citação
Domínio público ("U.S. government publications are in the public domain", https://www.eia.gov/about/copyrights_reuse.php).
Pede citação com data: "Source: U.S. Energy Information Administration (Nov 2026)". Não usar o logo da EIA;
não sugerir endosso. Gerada em `build.py::citation`.

## Como gerar o link público
`public_url` = https://www.eia.gov/international/data/world. Por país:
`https://www.eia.gov/international/analysis/country/<ISO3>` (`/overview/` redireciona para `/analysis/`).

## Armadilhas conhecidas
- A primeira linha de cada geoset é um cabeçalho sem `series_id`/`data`: pule.
- Agregados vêm com `geography` não ISO3: `WLD`, códigos de região e listas como `ARE+BHR+KWT+…`.
  Alguns códigos históricos também (`DEUW`, `USIQ`): filtre por ISO3 válido.
- Valores ausentes como `"NA"` ou `"--"` (string), não `null`.
- Há séries em outras unidades no mesmo geoset-pai (QBTU, MT até 1999): use o geoset da unidade certa.
- "Crude oil including lease condensate" não inclui NGL nem biocombustíveis ("total petroleum and other liquids"
  é outro produto, 53-1).

## Histórico
- 2026-12-09: ficha preenchida; licença, acesso e formato conferidos; conector e publish implementados (petróleo).
