# Operação: atualização dos dados, publicação e CI

## Calendário das fontes
| Fonte | Frequência | Quando sai | Comando |
|---|---|---|---|
| World Bank Pink Sheet (preços) | mensal | 2º dia útil do mês | `mercator fetch wb-pinksheet` |
| EIA International (petróleo, gás, carvão) | contínua | várias vezes por mês | `mercator fetch eia` |
| FAOSTAT QCL (agrícolas) | anual | em geral dezembro | `mercator fetch faostat` |
| USGS MCS (minérios, metais) | anual | fevereiro | `mercator fetch usgs-mcs` |
| UN Comtrade (comércio) | contínua por país | relatórios chegam ao longo de ~2 anos | `mercator fetch comtrade --years recent --stale-days 30` |

Todos os conectores **pulam** o download quando a edição não mudou (data de atualização da fonte ou manifesto já existente).
No Comtrade, `--stale-days 30` baixa de novo os **2 anos completos mais recentes** se o manifesto tiver mais de 30 dias,
porque países atrasados ainda estão reportando. Anos mais antigos não mudam.

## Atualização automática
`scripts/update.sh` faz tudo:
1. confere se o SSH funciona sem senha (`BatchMode`), para falhar cedo;
2. roda os `fetch` de todas as fontes;
3. se não surgiu manifesto novo, **para sem publicar**;
4. senão roda `pytest`, `mercator check` e `pnpm typecheck`, publica com `scripts/deploy.sh`
   e faz commit + push **só de `data/manifests/`** ("Data update AAAA-MM-DD").

`bash scripts/update.sh --dry-run` baixa e valida, mas não publica nem faz commit.

Agendamento: timer systemd do **usuário** (sem sudo), todo dia 6 às 10h (depois do Pink Sheet),
com `Persistent=true`: se o PC estiver desligado, roda no próximo login.
- Instalar: `bash scripts/systemd/install.sh`
- Ver próxima execução: `systemctl --user list-timers mercator-update.timer`
- Rodar agora: `systemctl --user start mercator-update.service`
- Logs: `journalctl --user -u mercator-update` e `data/work/logs/update-AAAA-MM-DD.log`
- Desligar: `systemctl --user disable --now mercator-update.timer`

Cota do Comtrade: uma atualização mensal usa ~72 chamadas (18 produtos × 2 anos × 2 fluxos) das 500 diárias.
Quando um ano novo entra na janela "recent", são mais 36.

## Publicação manual
`pnpm deploy` (= `scripts/deploy.sh`): `mercator check` + `mercator build` + `nuxt generate` + envio por SSH com troca
atômica da pasta no servidor. Ver [ADR 0004](decisions/0004-static-hosting-hostinger.md).

## CI (GitHub Actions)
`.github/workflows/ci.yml` roda a cada push e PR: ruff, pytest e `mercator check` no pipeline; `pnpm typecheck` no site.
Não usa segredos nem dados brutos (só os manifestos commitados).

## Capítulos HS2 (carga inicial, dez/2026)
`uv run mercator fetch comtrade --chapters --years 2020-2025 --max-calls 450` baixa os 96 capítulos (01–97, menos 77)
em lotes que respeitam a cota (500/dia), pulando o que já existe. Carga inicial em 3 dias: 10/12 manual; 11 e 12/12
por timers transitórios do systemd (`systemctl --user list-timers | grep chapters`; somem num reboot: se isso
acontecer, rode o comando à mão). Brutos novos do Comtrade são gravados compactados (`.json.gz`).
