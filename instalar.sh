#!/usr/bin/env bash
# ============================================================
#  AI RPG Engine - instalação no Linux (rode uma vez, ou após atualizar)
#  Cria o ambiente do backend, instala as bibliotecas do frontend e o .env.
#  Uso:  ./instalar.sh
# ============================================================
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"

command -v python3 >/dev/null || { echo "[ERRO] Python 3.12+ não encontrado (Arch: sudo pacman -S python)."; exit 1; }
command -v npm >/dev/null || { echo "[ERRO] Node.js não encontrado (Arch: sudo pacman -S nodejs npm)."; exit 1; }

echo "[1/3] Backend: ambiente virtual e bibliotecas..."
cd "$ROOT/backend"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --quiet -e ".[dev]"

echo "[2/3] Frontend: bibliotecas..."
cd "$ROOT/frontend"
npm install --no-fund --no-audit

echo "[3/3] Configuração..."
if [ ! -f "$ROOT/.env" ]; then
  cp "$ROOT/.env.example" "$ROOT/.env"
  echo "Arquivo .env criado a partir do .env.example."
else
  echo "Arquivo .env já existe; nada alterado."
fi

if ! command -v ollama >/dev/null; then
  echo "[AVISO] Ollama não instalado. No Arch: sudo pacman -S ollama ollama-vulkan && sudo systemctl enable --now ollama"
fi
echo
echo "Instalação concluída. Para jogar: ./iniciar.sh"
