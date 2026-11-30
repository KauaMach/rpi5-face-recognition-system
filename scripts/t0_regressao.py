#!/usr/bin/env python3
"""T0 (D42): o código do sistema reproduz exatamente a acurácia por trilha publicada no v2 (`results/E4acc_20261129`).

Uso (notebook): python scripts/t0_regressao.py [--ref results/E4acc_20261129] [--saida results/T0_<data>]
Para cada linha do `resumo.csv` de referência, roda `scripts/acuracia_video.py` com a mesma configuração, entrada, K
e τ, e compara o `trilhas_<rotulo>.csv` novo com o publicado (igualdade exata, campo a campo). Grava `t0.csv` com o
resultado de cada rótulo e sai com código 1 se algum diferir.
"""
import argparse
import csv
import subprocess
import sys
from datetime import date
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--ref", type=Path, default=Path("results/E4acc_20261129"))
ap.add_argument("--saida", type=Path, default=Path(f"results/T0_{date.today():%Y%m%d}"))
a = ap.parse_args()
a.saida.mkdir(parents=True, exist_ok=True)
ref = {r["rotulo"]: r for r in csv.DictReader(open(a.ref / "resumo.csv", encoding="utf-8"))}
linhas, falhas = [], 0
for rot, r in ref.items():
    cmd = [sys.executable, "scripts/acuracia_video.py", "--config", r["config"], "--entrada", r["entrada"], "--K", r["K"],
           "--tau", r["tau"], "--saida", str(a.saida / "acuracia"), "--rotulo", rot]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    novo = list(csv.DictReader(open(a.saida / "acuracia" / f"trilhas_{rot}.csv", encoding="utf-8")))
    antigo = list(csv.DictReader(open(a.ref / f"trilhas_{rot}.csv", encoding="utf-8")))
    igual = novo == antigo
    falhas += not igual
    linhas.append({"rotulo": rot, "trilhas_ref": len(antigo), "trilhas_novo": len(novo), "identico": igual})
    print(rot, "idêntico" if igual else "DIFERENTE", flush=True)
with open(a.saida / "t0.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
sys.exit(1 if falhas else 0)
