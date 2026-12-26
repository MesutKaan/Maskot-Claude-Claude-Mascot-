#!/bin/sh
# macOS and Linux installer:  bash kur.sh
cd "$(dirname "$0")" || exit 1
if ! python3 -c 'import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
  echo "Python 3.10+ (venv ile) gerekiyor."
  if [ "$(uname)" = "Darwin" ]; then
    echo "https://www.python.org/downloads/ adresinden kurup tekrar deneyin."
    exit 1
  elif command -v apt-get >/dev/null; then
    sudo apt-get update && sudo apt-get install -y python3 python3-venv || exit 1
  else
    echo "Dağıtımınızın paket yöneticisiyle python3 kurun."
    exit 1
  fi
fi
# Libraries Qt and the desktop-app watcher need on Debian and Ubuntu.
if [ "$(uname)" = "Linux" ] && command -v apt-get >/dev/null; then
  echo "Gerekli sistem paketleri kuruluyor (parolanız istenebilir)..."
  sudo apt-get install -y libxcb-cursor0 python3-gi gir1.2-atspi-2.0 ||
    echo "Sistem paketleri kurulamadı; kuruluma devam ediliyor."
fi
exec python3 install.py
