#!/usr/bin/env bash
# Deploy estático para a Hostinger (ADR 0004). Uso: pnpm deploy  [--dry-run]
set -euo pipefail
cd "$(dirname "$0")/.."

[[ -f .env ]] || { echo "✗ .env não encontrado (copie de .env.example)"; exit 1; }
set -a; source .env; set +a
: "${DEPLOY_SSH_HOST:?defina DEPLOY_SSH_HOST no .env}"
: "${DEPLOY_REMOTE_PATH:?defina DEPLOY_REMOTE_PATH no .env}"

echo "→ build estático"
pnpm --filter web generate

echo "→ rsync para $DEPLOY_SSH_HOST:$DEPLOY_REMOTE_PATH"
ssh "$DEPLOY_SSH_HOST" "mkdir -p '$DEPLOY_REMOTE_PATH'"
rsync -az --delete --human-readable --info=stats1 "$@" \
  apps/web/.output/public/ "$DEPLOY_SSH_HOST:$DEPLOY_REMOTE_PATH/"

echo "✓ publicado em https://juanaquino.com.br/mercator/"
