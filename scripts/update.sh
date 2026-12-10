#!/usr/bin/env bash
# Atualização automática (roda pelo timer systemd em scripts/systemd/; ver docs/operations.md).
#   1. baixa o que mudou em todas as fontes (cada conector pula edições iguais)
#   2. se não surgiu manifesto novo: para aqui, sem publicar nada
#   3. senão: testes + check + build + deploy, e commit/push SÓ de data/manifests/
# Uso manual: bash scripts/update.sh [--dry-run]   (--dry-run: baixa e valida, não publica nem commita)
set -euo pipefail
cd "$(dirname "$0")/.."
DRY=${1:-}
LOG_DIR=data/work/logs
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/update-$(date +%F).log"
exec > >(tee -a "$LOG") 2>&1
echo "=== $(date -Is) mercator update ${DRY}"

set -a; source .env; set +a
: "${DEPLOY_SSH_HOST:?defina DEPLOY_SSH_HOST no .env}"

# falha cedo se o SSH pedir senha (rodando sem terminal)
if [[ "$DRY" != "--dry-run" ]]; then
  ssh -o BatchMode=yes -o ConnectTimeout=15 "$DEPLOY_SSH_HOST" true || { echo "✗ SSH sem acesso não interativo"; exit 1; }
fi

before=$(ls data/manifests | sort | md5sum)
(
  cd pipeline
  uv run mercator fetch wb-pinksheet
  uv run mercator fetch eia
  uv run mercator fetch faostat
  uv run mercator fetch usgs-mcs
  uv run mercator fetch ncm
  # 5 últimos anos completos; os 2 mais recentes são rebaixados a cada 30 dias (relatórios atrasados)
  uv run mercator fetch comtrade --years recent --stale-days 30
)
after=$(ls data/manifests | sort | md5sum)

if [[ "$before" == "$after" ]]; then
  echo "✓ nada novo nas fontes; nada a publicar"
  exit 0
fi
echo "→ manifestos novos:"
git status --porcelain -- data/manifests | sed 's/^/   /'

(cd pipeline && uv run pytest -q && uv run mercator check)
pnpm typecheck

if [[ "$DRY" == "--dry-run" ]]; then
  (cd pipeline && uv run mercator build)
  echo "✓ dry-run: dados novos validados; nada publicado nem commitado"
  exit 0
fi

bash scripts/deploy.sh
git add -- data/manifests
git commit -m "Data update $(date +%F): new source editions" -- data/manifests
git push origin HEAD
echo "✓ $(date -Is) atualizado e publicado"
