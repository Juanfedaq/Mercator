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

_(serão preenchidos conforme o código for criado)_
