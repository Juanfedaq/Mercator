# Mercator — instruções para o Claude

Atlas visual da economia global (comércio, produção, preços) num mapa-múndi.
Site: https://juanaquino.com.br/mercator · Repo: github.com/Juanfedaq/Mercator

## Regras inegociáveis

1. **Todo número exibido tem proveniência.** Cada registro publicado carrega um `dataset_id`
   que aponta para um manifesto em `data/manifests/`, e a UI mostra o link da fonte e a data de coleta.
   Sem proveniência, o dado não é publicado. Ver [ADR 0003](docs/decisions/0003-provenance-model.md).
2. **Só fontes primárias oficiais** aparecem no site. Fontes derivadas (ex.: BACI) só entram com o rótulo
   explícito "derivado". Ver [ADR 0002](docs/decisions/0002-primary-sources-only.md).
3. **Uma fonte de verdade por conceito.** Fontes → `registry/sources.yaml`. Commodities → `registry/commodities.yaml`.
   Não duplique essas listas em código nem em docs: leia ou gere a partir delas.
4. **Bilíngue desde sempre.** Nenhum texto de UI fica hardcoded: tudo passa pelo i18n (PT e EN juntos).
5. **Segredos só no `.env`.** Nunca leia, imprima ou faça commit de valores do `.env`.

## Onde está cada coisa

- Visão geral e fluxo de dados: [docs/architecture.md](docs/architecture.md)
- Por que as coisas são como são: [docs/decisions/](docs/decisions/) (ADRs)
- Fichas das fontes (limites, armadilhas, licença): [docs/sources/](docs/sources/)
- Termos (HS, M49, FOB/CIF, mirror data…): [docs/glossary.md](docs/glossary.md)
- Fases e próximos passos: [docs/roadmap.md](docs/roadmap.md)
- Atualização automática, calendário das fontes, CI: [docs/operations.md](docs/operations.md)
- Convenções específicas: `apps/web/CLAUDE.md` e `pipeline/CLAUDE.md`

## Como manter a documentação viva

- Decisão de arquitetura nova ou alterada → novo ADR (copie `docs/decisions/0000-template.md`).
  Nunca reescreva um ADR aceito: crie outro que o substitua e marque o antigo como `Substituído por`.
- Fonte nova → use a skill `add-source` (`.claude/skills/add-source/`).
- Mudou um comando, pasta ou fluxo → atualize este arquivo ou o `CLAUDE.md` local no mesmo commit.
- Aprendeu uma armadilha de uma fonte → registre na ficha dela em `docs/sources/`.

## Convenções

- Código, identificadores e mensagens de commit em inglês. Documentação em português.
- Códigos de país: ISO 3166-1 alpha-3 em todo o sistema. M49 só na borda (conectores).
- Produtos: HS 6 dígitos (com a revisão HS registrada). Commodities agregadas: `commodity_id` do registry.
- Valores monetários em USD nominal, salvo indicação explícita no campo `unit`.

## Comandos

Pré-requisitos: Node 24 + pnpm (via corepack), uv (Python 3.13), Google Chrome (verificação visual).

| Comando (na raiz) | O que faz |
|---|---|
| `pnpm install` | instala o site (copia as fronteiras para `apps/web/public/geo/`) |
| `pnpm dev` | site em http://localhost:3000/mercator/ |
| `pnpm typecheck` | checagem de tipos do site |
| `pnpm e2e` | testes de interface (Playwright, desktop + celular) sobre o build e o recorte fixo de `e2e/fixtures/data` |
| `pnpm build` | gera o site estático em `apps/web/.output/public` |
| `pnpm deploy` | build + envio via SSH para a Hostinger |
| `bash scripts/update.sh [--dry-run]` | baixa todas as fontes e publica só se houver dado novo (roda pelo timer mensal) |
| `cd pipeline && uv run mercator fetch comtrade --years 2020-2024` | baixa brutos (pula os já baixados; gasta cota da API) |
| `cd pipeline && uv run mercator fetch wb-pinksheet` | baixa a edição atual do Pink Sheet (mensal) |
| `cd pipeline && uv run mercator fetch faostat` | baixa o bulk QCL da FAOSTAT (anual; pula se a edição não mudou) |
| `cd pipeline && uv run mercator fetch eia` | baixa o bulk INTL da EIA (petróleo; pula se a edição não mudou) |
| `cd pipeline && uv run mercator fetch usgs-mcs` | baixa o data release do Mineral Commodity Summaries (anual, fevereiro) |
| `cd pipeline && uv run mercator fetch ncm` | baixa a NCM vigente (nomes PT dos capítulos HS; pula se o ato não mudou) |
| `cd pipeline && uv run mercator build` | DuckDB → `apps/web/public/data/` (rode antes do build do site). Perfil só com capítulos completos; `MERCATOR_PARTIAL_PROFILE=1` = prévia local |
| `cd pipeline && uv run mercator check` | valida registry e manifestos |
| `cd pipeline && uv run pytest` | testes do pipeline |

**Verificação visual**: depois de mudar a UI, gere o build, sirva-o e rode
`scripts/screenshot.py` (instruções no próprio arquivo). Olhe as imagens antes de dizer que está pronto.
Teste desktop (1440×860) e celular (390×844). Comportamento novo na UI ganha teste em `e2e/` (`pnpm e2e`).
