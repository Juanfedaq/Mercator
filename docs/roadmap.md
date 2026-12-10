# Roadmap

## Fase 0: Fundação ✅
- [x] Repositório, CLAUDE.md, ADRs 0001–0007, registro de fontes, fichas-esqueleto
- [x] Scaffold do Nuxt 4 (`apps/web`) com i18n PT/EN e `baseURL /mercator/`
- [x] App de tela única: mapa persistente, painéis, câmera animada, tema escuro (ADR 0008)
- [x] Scaffold do pipeline (`pipeline`) com uv + DuckDB, manifestos e a interface de conector
- [x] JSON Schema do manifesto (`schema/manifest.schema.json`)
- [x] JSON Schema das fatias publicadas (`schema/`: index, trade-slice, production, prices) + checagem de proveniência no build e no `mercator check` — 2026-12-09
- [x] Script de deploy (`scripts/deploy.sh`)
- [x] Configurar o host SSH da Hostinger e colocar a primeira página no ar (2026-12-09)
- [x] CI (GitHub Actions): typecheck, testes, `mercator check`

## Fase 1: MVP: "5 commodities, 3 camadas"
Café, soja, petróleo, minério de ferro e cobre (ver `registry/commodities.yaml`):
- [x] Comércio (Comtrade, anual, HS4, 2020–2024): coroplético de exportadores e importadores
- [x] Dock (produto, fluxo, linha do tempo com ▶) + cartão mundial (total, top 5, legenda)
- [x] Painel do país: valor, ranking, participação, peso, 5 maiores parceiros
- [x] Link "verificar" por número (preview público do Comtrade) e marca de ano parcial
- [x] Produção FAOSTAT (café, soja; 2000→): coroplético laranja, cartão com série mundial, scrubber de anos (ADR 0011)
- [x] Produção EIA (petróleo, 2000→) e USGS MCS (minério de ferro, cobre de mina e refinado; 2 anos) — ADR 0012
- [x] Preços (Pink Sheet, mensal 2010→): cartão com gráfico, variação em 12 meses, média do ano; seção no painel do país
- [x] Painel do país: produção, área colhida, produtividade, flag da FAO e série anual
- [x] Página `/metodologia`: fontes (licença, última coleta, nº de arquivos) e cobertura por commodity geradas do índice; textos explicativos seguem no i18n — 2026-12-09

## Fase 1b: Amplitude de commodities ✅
- [x] 18 commodities em 3 grupos (agricultura, energia, metais), 22 produtos de comércio (HS6 onde o HS4 mistura coisas: gás natural GNL e gasoso; lítio carbonato e óxido/hidróxido)
- [x] Níquel (minério 2604, bruto 7502, preço LME) e lítio (sem preço oficial mensal; produção sem os EUA, sigilosa) — 2026-12-09
- [x] Paleta de busca: produtos agrupados + busca de países, com teclado (`/`, Ctrl+K)

## Operação ✅
- [x] Atualização automática mensal (`scripts/update.sh` + timer systemd), publica só se houver dado novo (docs/operations.md)

## Dívidas conhecidas
- Minérios com 6 anos (MCS2022–2026, ADR 0013). Séries longas: Minerals Yearbook ou BGS (licença a verificar).
- Camada Preços virou painel sobre o mapa (design.md). Ideia futura: marcar no mapa de fundo os mercados de referência (LME, Nova York…).
- Países não são focáveis pelo teclado no mapa; a busca (`/`) é o caminho acessível até eles.
- Escrever a comtrade@un.org descrevendo o uso (ADR 0009: página da licença estava fora do ar).
- Nomes de países: CLDR (`Intl.DisplayNames`, pt-BR/en) com exceções em `countryNames` no i18n. O `i18n-iso-countries`
  ficou só para códigos (ele trocava os dois Congos em PT). A UNSD não publica nomes em português.

## Fase 2: Amplitude
- [ ] Todos os capítulos HS2, depois HS4 (carga dos capítulos em 10–12/12/2026)
- [x] Perfil do país por capítulo HS2 (total, capítulos, parceiros, evolução; nomes PT da NCM) — código pronto em 2026-12-10, publica quando os capítulos completarem
- [ ] Capítulos como produtos do mapa (coroplético por capítulo)
- [x] Arcos de fluxo (SVG, sem deck.gl: 5 arcos não justificam WebGL) — 2026-12-09
- [x] Linha do tempo animada dos arcos (▶ com país aberto: espessuras em transição, câmera estável) — 2026-12-10
- [ ] Busca de produto pela árvore HS
- [x] Dados espelho para quem não reportou (Rússia, Catar…), rotulados "derivado" — 2026-12-10 ([ADR 0014](decisions/0014-mirror-data.md))

## Fase 3: Análises
- [ ] Concentração de mercado, dependência de importação, choques de preço
- [ ] Comparação entre países e anos

## Fase 4: Escala
- [ ] HS6, dados mensais, fontes nacionais (Comex Stat, US Census…)
- [ ] API Nitro se consultas livres se tornarem necessárias
