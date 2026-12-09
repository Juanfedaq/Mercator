#!/usr/bin/env bash
# Instala o timer de atualização como serviço do USUÁRIO (sem sudo).
# Desinstalar: systemctl --user disable --now mercator-update.timer
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
dest="$HOME/.config/systemd/user"
mkdir -p "$dest"
sed "s|%h/Projetos/Economy|$repo|" "$here/mercator-update.service" > "$dest/mercator-update.service"
cp "$here/mercator-update.timer" "$dest/"
systemctl --user daemon-reload
systemctl --user enable --now mercator-update.timer
systemctl --user list-timers mercator-update.timer --no-pager
