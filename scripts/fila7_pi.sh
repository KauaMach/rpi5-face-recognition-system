#!/usr/bin/env bash
# Fila 7 no Pi (30/11/2026; D42): testes do sistema T1 (cadastro) → T2b (tempo e energia nos dois modos) → T3 (registro
# da demonstração). Uma fila por vez (trava global). O código desta pasta tem precedência sobre o instalado (PYTHONPATH).
set -uo pipefail
cd "$(dirname "$0")/.."
DATA=${1:-$(date +%Y%m%d)}
PY=$HOME/tcc/.venv/bin/python
export PYTHONPATH=$PWD/src
F=results/FILA7_$DATA
mkdir -p "$F"
exec 9> "$HOME/tcc_fila.lock"
flock -n 9 || { echo "outra fila segura a trava; saindo $(date -u +%FT%TZ)" >> "$F/recusada.log"; exit 1; }
passo() { local nome=$1; shift; if "$@" >> "$F/fila.log" 2>&1; then echo "$nome: ok $(date -u +%FT%TZ)" >> "$F/fila.log"; else echo "$nome: FALHOU $(date -u +%FT%TZ)" >> "$F/fila.log"; return 1; fi; }
echo "inicio $(date -u +%FT%TZ) commit $(cat GIT_COMMIT) frpi=$($PY -c 'import frpi; print(frpi.__file__)')" > "$F/fila.log"
passo testes "$PY" -m pytest -q tests/unit || { touch "$F/FIM"; exit 1; }
passo T1 "$PY" -m frpi.bench.e1 --config configs/t1_cadastro.yaml --saida "results/T1_$DATA"
passo T2b "$PY" -m frpi.bench.e1 --config configs/t2b_sistema.yaml --saida "results/T2b_$DATA"
passo T3 "$PY" -m frpi.bench.e1 --config configs/t3_demo.yaml --saida "results/T3_$DATA"
touch "$F/FIM"
