# FAOSTAT (`faostat`)

> Entrada correspondente: `registry/sources.yaml` → `faostat` · Decisão: [ADR 0011](../decisions/0011-faostat-production.md)

## O que é
Base estatística da Organização das Nações Unidas para Alimentação e Agricultura (FAO). O domínio QCL
("Production: Crops and livestock products") traz produção, área colhida e produtividade por país e ano,
compiladas a partir de questionários oficiais dos países e completadas por estimativas da FAO.

## Cobertura
~245 países e territórios (mais agregados regionais) · anual · 1961–2024 (edição de 2025-12-31).
No Mercator: 2000 em diante. Itens pela classificação da FAO (com código CPC ao lado).

## Acesso (conferido em 2026-12-09)
- Catálogo: https://bulks-faostat.fao.org/production/datasets_E.json (campo `DateUpdate` = edição; `FileLocation` = zip).
- Zip do QCL: https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip
  (~34 MB; CSV de 545 MB, 4,2 mi de linhas). Sem autenticação.
- Conteúdo do zip: `..._All_Data_(Normalized).csv`, `AreaCodes.csv`, `ItemCodes.csv`, `Elements.csv`, `Flags.csv`.
- Colunas: `Area Code, Area Code (M49), Area, Item Code, Item Code (CPC), Item, Element Code, Element,
  Year Code, Year, Unit, Value, Flag, Note`.

## Licença e citação
CC BY 4.0 (FAO Statistical Database Terms of Use, https://www.fao.org/contact-us/terms/db-terms-of-use/en/,
FAOSTAT listado no Anexo 1). Formato obrigatório:
`FAO. [ano da última atualização]. [Base: Dataset]. Accessed on [DD Month YYYY]. [URL] Licence: CC-BY-4.0.`
Gerado em `build.py::citation`. Proibido sugerir endosso da FAO ou usar os dados para promover empresas.

## Como gerar o link público
`public_url` do manifesto = https://www.fao.org/faostat/en/#data/QCL. Por país:
`https://www.fao.org/faostat/en/#country/<Area Code da FAO>` (campo `ac` no JSON publicado).

## Armadilhas conhecidas
- O M49 vem com apóstrofo na frente (`'076`), assim como o CPC: remova antes de converter.
- "China" (351, M49 159) = continental + Hong Kong + Macau + Taiwan. Use "China, mainland" (41, M49 156)
  para não contar duas vezes.
- Agregados (Area Code ≥ 5000) estão no mesmo arquivo: World, continentes e grupos como "NFIDCs".
- Elementos repetem o nome com códigos diferentes (ex.: "Production" = 5510 em t, 5513, 5322/5323 para animais).
  Filtre pelo código, nunca pelo nome.
- Valores 0 com flag `I` (imputado) aparecem em anos sem produção real (ex.: Taiwan antes de 2015).
  Para o mapa, 0 conta como "sem produção".
- O nome do item no CSV é "Coffee, green"; no `ItemCodes.csv` aparece "Coffee; green".
- A unidade de produtividade (5412) é kg/ha nesta edição (antes era hg/ha). Confira a coluna `Unit` a cada edição.

## Histórico
- 2026-12-09: ficha preenchida; licença, acesso e formato conferidos; conector e publish implementados (café, soja).
