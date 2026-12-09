# UN Comtrade (`comtrade`)

> Entrada correspondente: `registry/sources.yaml` → `comtrade`

## O que é
Base de comércio internacional da Divisão de Estatística da ONU (UNSD). Os dados são reportados
oficialmente por cada país (exportações e importações por parceiro e produto). É a fonte de
referência mundial para fluxos de mercadorias.

## Cobertura
~200 reporters · décadas de histórico · anual e mensal · HS (várias revisões), SITC, BEC.
_Detalhes de cobertura: a verificar._

## Acesso
- Portal: https://comtradeplus.un.org/
- API: https://comtradeapi.un.org/ — chaves `COMTRADE_PRIMARY_KEY` / `COMTRADE_SECONDARY_KEY` no `.env`.
- Limites do plano gratuito (chamadas/dia, registros/chamada): **a verificar na documentação oficial**.
  Bulk download completo é recurso pago.

## Licença e citação
Texto exato de atribuição exigido.

## Como gerar o link público
Como montar a `public_url` do manifesto para que um humano confira o dado (sem chave de API).

## Armadilhas conhecidas
- Exportações de A→B raramente batem com importações de B←A (FOB vs CIF, reexportação, datas, confidencialidade).
- Países reportam com atraso, e o último ano costuma estar incompleto.
- Códigos de país em M49 (não ISO). Há áreas especiais (ex.: "Areas, nes", zonas francas).
- Revisões do HS (H0…H6) mudam códigos ao longo do tempo: guardar `hs_rev`.
- Alguns fluxos são suprimidos por confidencialidade e aparecem em códigos agregados.

## Histórico
- 2026-12-09 — ficha criada (esqueleto; conferir tudo na origem).
