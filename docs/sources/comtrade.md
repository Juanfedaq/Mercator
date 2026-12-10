# UN Comtrade (`comtrade`)

> Entrada correspondente: `registry/sources.yaml` → `comtrade`

## O que é
Base de comércio internacional da Divisão de Estatística da ONU (UNSD). Os dados são reportados
oficialmente por cada país (exportações e importações por parceiro e produto). É a fonte de
referência mundial para fluxos de mercadorias.

## Cobertura
~200 reporters · anual e mensal · HS (revisões H0–H6), SITC, BEC.
No Mercator: anual, HS4, 2020–2024 (2024 ainda parcial em 2026-12; ver `coverage` em `data/index.json`).

## Acesso (conferido em 2026-12-09)
- API de dados: `GET https://comtradeapi.un.org/data/v1/get/C/A/HS?cmdCode=…&flowCode=X|M&period=AAAA&partner2Code=0&customsCode=C00&motCode=0`
  com header `Ocp-Apim-Subscription-Key` (`COMTRADE_PRIMARY_KEY` / `COMTRADE_SECONDARY_KEY`).
  Sem `reporterCode` e `partnerCode`: todos × todos.
- Plano gratuito: 500 chamadas/dia, até 100 mil registros por chamada
  ([Subscription plans](https://uncomtrade.org/docs/subscriptions/)). Limite de taxa não confirmado: usamos 1 chamada a cada 1,2 s.
- Preview público (sem chave): `https://comtradeapi.un.org/public/v1/preview/C/A/HS?…` (até 500 registros,
  1 período). Usado como link "verificar".
- Referências públicas: `/files/v1/app/reference/{Reporters,partnerAreas,HS}.json`.

## Licença e citação
"Source: UN Comtrade". Visualização gratuita com agregados/derivados é isenta. Ver
[ADR 0009](../decisions/0009-comtrade-usage.md) e
[Re-dissemination of data](https://comtradewiki.azurewebsites.net/?p=893).

## Como gerar o link público
`public_url` do manifesto = preview com `partnerCode=0` (todos os reporters). No site, + `&reporterCode=<M49>`
retorna o número exato de um país.

## Armadilhas conhecidas
- Exportações de A→B raramente batem com importações de B←A (FOB vs CIF, reexportação, datas, confidencialidade).
- Países reportam com atraso: o último ano fica incompleto por ~2 anos.
- Códigos de país em **M49**, não ISO numérico (EUA = 842, França = 251, Índia = 699). Converter com `Reporters.json`.
- Áreas especiais: "USA" inclui Porto Rico e Ilhas Virgens; "France" inclui Mônaco; Taiwan = "Other Asia, nes"
  (490, ISO3 `S19`, marcado como grupo). Parceiros "Areas, nes" (`_X`), "Free Zones" (`X2`).
  O site traduz esses códigos não-ISO em `countryNames` do i18n (PT/EN); o rótulo da fonte fica como fallback.
  Código novo aparecendo em `labels` → acrescentar a tradução lá.
- Sem `partner2Code=0&customsCode=C00&motCode=0`, a resposta traz desdobramentos e a soma duplica.
- Campos `*Desc` e `*ISO` vêm `null` na API de dados: usar as tabelas de referência.
- `netWgt` pode ser 0/nulo (tratado como sem peso).
- Revisões do HS mudam códigos ao longo do tempo: guardamos `hs_rev` (ex.: H6).
- **Dados espelho** (ADR 0014): o mesmo país tem códigos diferentes como reporter e como parceiro (Suíça 757/756,
  EUA 842/841, Índia 699/356, França 251/250). Comparar "quem reportou" sempre por **ISO3**, nunca pelo código.
  Rússia não reporta desde 2022; o ano mais recente tem ~40 reporters a menos, então a estimativa ali fica baixa.

## Histórico
- 2026-12-09: ficha criada; acesso, limites e licença conferidos; conector implementado.
