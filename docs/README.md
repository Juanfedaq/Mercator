# Documentação do Mercator

Esta pasta é a **documentação viva** do projeto. Ela é versionada junto com o código, e toda
mudança relevante de código vem acompanhada da mudança de doc correspondente no mesmo commit.

| Documento | Para quê |
|---|---|
| [architecture.md](architecture.md) | Como as peças se encaixam, do download ao mapa |
| [roadmap.md](roadmap.md) | Fases, MVP e próximos passos |
| [glossary.md](glossary.md) | Vocabulário de comércio internacional e de dados |
| [decisions/](decisions/) | ADRs: registro de cada decisão e do porquê |
| [sources/](sources/) | Uma ficha por fonte de dados |

## O que é "documentação viva" aqui

1. **Doc como dado**: as listas canônicas (fontes, commodities) vivem em `registry/*.yaml`.
   Pipeline, site e a página pública `/metodologia` são gerados a partir delas.
2. **ADRs**: decisões não se perdem em conversas. Cada uma vira um arquivo curto e imutável.
3. **Skills do Claude** (`.claude/skills/`): tarefas recorrentes viram receitas reproduzíveis.
4. **Checagens no CI** (planejado): fonte sem ficha, dado sem manifesto ou chave i18n faltando quebram o build.
