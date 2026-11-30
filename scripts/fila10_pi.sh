#!/usr/bin/env bash
# Fila 10 no Pi (30/11/2026; D49): complemento do T4 (P1E S2–S4, câmeras C2 e C3) → T7b (ritmo de câmera). Trava
# global; uma fila por vez. O código desta pasta tem precedência sobre o instalado (PYTHONPATH).
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
export PYTHONPATH=$PWD/src
F=results/FILA10_$DATA
mkdir -p "$F"
exec 9> "$HOME/tcc_fila.lock"
flock -n 9 || { echo "outra fila segura a trava; saindo $(date -u +%FT%TZ)" >> "$F/recusada.log"; exit 1; }
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; return 1; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT) frpi=$($PY -c 'import frpi; print(frpi.__file__)')" > "$F/fila.log"
passo testes "$PY" -m pytest -q tests/unit || { touch "$F/FIM"; exit 1; }
passo T4c "$PY" -m frpi.bench.e1 --config configs/t4c_video.yaml --saida "results/T4c_$DATA"
passo T7b "$PY" -m frpi.bench.e1 --config configs/t7_ritmo.yaml --saida "results/T7b_$DATA"
touch "$F/FIM"
