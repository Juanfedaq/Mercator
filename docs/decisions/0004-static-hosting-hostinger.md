# 0004 — Site estático hospedado na Hostinger em /mercator

- **Status:** Aceito
- **Data:** 2026-12-09

## Contexto
Já existe hospedagem na Hostinger (domínio juanaquino.com.br), com acesso SSH configurado
nesta máquina como host `cantata`.

## Decisão
- O site é **100% estático** (`nuxt generate`) e servido em `https://juanaquino.com.br/mercator`.
- `app.baseURL = '/mercator/'`.
- Deploy via `tar` sobre SSH com troca atômica da pasta (sem depender de rsync) (host e caminho remoto vêm do `.env`: `DEPLOY_SSH_HOST`, `DEPLOY_REMOTE_PATH`).

## Alternativas consideradas
- **Servidor Node (SSR/API)**: desnecessário enquanto os dados forem pré-agregados. Pode voltar
  se surgirem consultas livres, sem reescrever o front (Nitro).

## Consequências
- Custo zero adicional e nada de servidor para manter.
- Consultas arbitrárias ficam limitadas às fatias pré-calculadas. O pipeline precisa antecipar as fatias úteis.
