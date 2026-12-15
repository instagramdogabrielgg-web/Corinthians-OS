#!/bin/bash
# Gera a ISO. Rode como root no Debian 13 (trixie).
set -euo pipefail
cd "$(dirname "$0")"
[ "$(id -u)" = 0 ] || { echo "Rode com sudo."; exit 1; }
command -v lb >/dev/null || { apt-get update; apt-get install -y live-build; }
lb clean
lb config \
  --distribution trixie \
  --architectures amd64 \
  --binary-images iso-hybrid \
  --debian-installer live \
  --archive-areas "main contrib non-free-firmware" \
  --iso-volume "CORINTHIANS_OS" \
  --bootappend-live "boot=live components locales=pt_BR.UTF-8 keyboard-layouts=br timezone=America/Sao_Paulo hostname=timao username=fiel"
chmod +x config/hooks/normal/*.hook.chroot config/includes.chroot/usr/local/bin/*
lb build
ls -lh ./*.iso
