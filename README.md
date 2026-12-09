# Mercator

**PT** — Atlas visual da economia global: comércio, produção e preços de commodities e produtos num mapa-múndi interativo. Cada número exibido tem link para a sua fonte primária oficial.

**EN** — A visual atlas of the global economy: trade, production and prices of commodities and products on an interactive world map. Every number shown links to its primary official source.

> *Mercator*, em latim, significa "comerciante". / *Mercator* is Latin for "merchant".

🌐 https://juanaquino.com.br/mercator

## Estrutura / Layout

| Pasta | Conteúdo |
|---|---|
| `apps/web/` | Site Nuxt (mapa, páginas, i18n PT/EN) |
| `pipeline/` | ETL em Python + DuckDB: baixa, normaliza, agrega, publica |
| `registry/` | Registros canônicos: fontes, commodities, países |
| `data/` | Brutos (fora do git) e manifestos de proveniência (no git) |
| `docs/` | Documentação viva: arquitetura, decisões (ADRs), fichas de fontes |

Comece por [`docs/README.md`](docs/README.md).
