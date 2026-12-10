# 0009 — Uso do UN Comtrade: só agregados, link de verificação por número

- **Status:** Aceito; item 4 substituído pela [ADR 0014](0014-mirror-data.md) (dados espelho)
- **Data:** 2026-12-09

## Contexto
A política de uso do UN Comtrade restringe a *redistribuição* de registros brutos, mas isenta
aplicações gratuitas de visualização e dados transformados (agregações, indicadores derivados).
Fontes oficiais consultadas em 2026-12-09:
- Re-dissemination of data: https://comtradewiki.azurewebsites.net/?p=893
- Policy on Comtrade Data Use: https://comtradewiki.azurewebsites.net/?p=459
- Subscription plans: https://uncomtrade.org/docs/subscriptions/

Trechos relevantes: "Free visualization and analytics applications are exempt"; "A not-for-profit data
visualization system can present actual figures of UN Comtrade"; transformações aceitas incluem
"geographic, sectoral, or other aggregations" e "market shares, or derived metrics". Citação: "Source: UN Comtrade".

## Decisão
1. O site publica **só agregados e derivados**: total por país (contra o mundo), os 5 maiores parceiros,
   participação mundial, ranking. **Nunca** os registros brutos, nem download em massa.
2. Toda visão com número do Comtrade mostra "Fonte: UN Comtrade" (via `<SourceLink>`).
3. Cada número tem um link **"verificar"**: a consulta da API pública de *preview* do Comtrade
   (sem chave), que retorna exatamente aquele valor. O link é montado a partir do `public_url` do
   manifesto + `reporterCode`.
4. ~~Valores **como reportados pelo país** (sem dados espelho). Países que não reportaram ficam sem cor.~~
   Substituído pela ADR 0014: quem não reportou nada no ano ganha estimativa espelho rotulada "derivado".
5. Comércio organizado **por código HS4** (um produto por código). A commodity só agrupa os códigos.
6. Anos com cobertura abaixo de 90% do melhor ano são marcados como **parciais**. O ano padrão do site
   é o mais recente sem ano parcial em nenhum produto.

## Pendência
- A página do contrato de licença (comtrade.un.org/licenseagreement.html) retornou 404 na consulta.
  Recomenda-se escrever a comtrade@un.org descrevendo o uso, antes de ampliar para HS6 ou dados mensais.

## Consequências
- Volume publicado pequeno (~35 KB por produto/ano), compatível com o site estático.
- Ampliar o escopo (HS6, mensal, mais parceiros) exige reavaliar este ADR.
