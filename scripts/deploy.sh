#!/usr/bin/env bash
# Deploy estático para a Hostinger (ADR 0004). Uso: pnpm deploy
set -euo pipefail
cd "$(dirname "$0")/.."

[[ -f .env ]] || { echo "✗ .env não encontrado (copie de .env.example)"; exit 1; }
set -a; source .env; set +a
: "${DEPLOY_SSH_HOST:?defina DEPLOY_SSH_HOST no .env}"
: "${DEPLOY_REMOTE_PATH:?defina DEPLOY_REMOTE_PATH no .env}"
# Caminho remoto relativo ao home do servidor. O `source` acima já expande "~/" para o
# home LOCAL, então removemos os dois prefixos: "~/x" ou "$HOME/x" viram "x".
REMOTE="${DEPLOY_REMOTE_PATH#"$HOME"/}"
REMOTE="${REMOTE#\~/}"

echo "→ dados (pipeline)"
(cd pipeline && uv run mercator check && uv run mercator build)
[[ -f apps/web/public/data/index.json ]] || { echo "✗ apps/web/public/data/index.json não foi gerado"; exit 1; }

echo "→ build estático"
pnpm --filter web generate

echo "→ testes de interface (e2e)"
pnpm e2e --reporter=line

echo "→ enviando para $DEPLOY_SSH_HOST:$REMOTE (troca atômica)"
# tar via ssh (sem depender de rsync): extrai numa pasta temporária e só então troca pela atual.
tar -C apps/web/.output/public -czf - . | ssh "$DEPLOY_SSH_HOST" "set -e
  rm -rf '$REMOTE.new' '$REMOTE.old'
  mkdir -p '$REMOTE.new'
  tar -xzf - -C '$REMOTE.new'
  if [ -d '$REMOTE' ]; then mv '$REMOTE' '$REMOTE.old'; fi
  mv '$REMOTE.new' '$REMOTE'
  rm -rf '$REMOTE.old'"

echo "✓ publicado em https://juanaquino.com.br/mercator/"
