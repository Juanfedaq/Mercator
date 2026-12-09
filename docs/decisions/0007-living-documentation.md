# 0007 — Documentação viva no repositório

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
O projeto deve escalar tanto em código quanto no uso do Claude como colaborador ao longo do tempo.

## Decisão
- Documentação em markdown **dentro do repo**, versionada com o código.
- `CLAUDE.md` raiz curto (regras e mapa), mais `CLAUDE.md` por subprojeto com convenções locais.
- Decisões como **ADRs** imutáveis em `docs/decisions/`.
- Uma **ficha por fonte** em `docs/sources/`.
- **Doc como dado**: `registry/*.yaml` é a fonte única para fontes e commodities. A página pública
  `/metodologia` é gerada dele.
- **Skills** em `.claude/skills/` para tarefas recorrentes (ex.: `add-source`).

## Alternativas consideradas
- **Wiki ou documento externo**: desatualiza, porque não acompanha os commits e o Claude não lê automaticamente.

## Consequências
- Disciplina: mudança de código que altera comportamento documentado inclui a doc no mesmo commit.
