#!/usr/bin/env bash
# ============================================================
#  AI RPG Engine - iniciar o jogo no Linux
#  Sobe o backend (Flask, porta 5000) e o frontend (Vite, porta 5173) e abre o navegador.
#  O Ollama (porta 11434) roda como serviço do sistema; aqui só conferimos se está no ar.
#  Para encerrar: Ctrl+C neste terminal (fecha os dois de uma vez).
#  Uso:  ./iniciar.sh            (ou ./iniciar.sh --sem-navegador)
# ============================================================
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"

[ -x "$ROOT/backend/.venv/bin/flask" ] || { echo "[ERRO] Backend não instalado. Rode primeiro: ./instalar.sh"; exit 1; }
[ -d "$ROOT/frontend/node_modules" ] || { echo "[ERRO] Frontend não instalado. Rode primeiro: ./instalar.sh"; exit 1; }

if ! curl -s -o /dev/null http://127.0.0.1:11434/; then
  echo "[AVISO] O Ollama não está respondendo. O jogo abre, mas a IA local não vai responder."
  echo "        Para ligar: sudo systemctl start ollama"
fi

# Encerra backend e frontend juntos quando este script terminar (Ctrl+C).
trap 'kill $(jobs -p) 2>/dev/null; exit 0' INT TERM EXIT

(cd "$ROOT/backend" && exec .venv/bin/flask --app app run) &
(cd "$ROOT/frontend" && exec npm run dev -- --strictPort) &

echo "Iniciando... o navegador abre em alguns segundos. Deixe este terminal aberto enquanto joga."
sleep 5
if [ "${1:-}" != "--sem-navegador" ] && command -v xdg-open >/dev/null; then
  xdg-open "http://127.0.0.1:5173/" >/dev/null 2>&1 || true
fi
wait
