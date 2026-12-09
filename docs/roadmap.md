# Roadmap

## Fase 0: Fundação ✅ em andamento
- [x] Repositório, CLAUDE.md, ADRs 0001–0007, registro de fontes, fichas-esqueleto
- [ ] Scaffold do Nuxt 4 (`apps/web`) com i18n PT/EN e `baseURL /mercator/`
- [ ] Scaffold do pipeline (`pipeline`) com uv + DuckDB e a interface de conector
- [ ] JSON Schema do contrato de dados (`schema/`)
- [ ] Script de deploy (rsync → cantata) e primeira página no ar

## Fase 1: MVP: "5 commodities, 3 camadas"
Café, soja, petróleo, minério de ferro e cobre (ver `registry/commodities.yaml`):
- [ ] Comércio (Comtrade, anual, HS4): choropleth de exportadores e importadores
- [ ] Produção (FAOSTAT / USGS / EIA): choropleth de produtores
- [ ] Preços (Pink Sheet): série histórica no painel
- [ ] Painel do país: produz · exporta · para quem
- [ ] Link de fonte + data de coleta em todo número
- [ ] Página `/metodologia` gerada do registry e dos manifestos

## Fase 2: Amplitude
- [ ] Todos os capítulos HS2, depois HS4
- [ ] Arcos de fluxo (deck.gl) e linha do tempo animada
- [ ] Busca de produto pela árvore HS

## Fase 3: Análises
- [ ] Concentração de mercado, dependência de importação, choques de preço
- [ ] Comparação entre países e anos

## Fase 4: Escala
- [ ] HS6, dados mensais, fontes nacionais (Comex Stat, US Census…)
- [ ] API Nitro se consultas livres se tornarem necessárias
