#!/usr/bin/env python3
"""Curva FNIR × FPIR por trilha no vídeo, variando o limiar τ, com os embeddings guardados do T9 (D57).

Uso: PYTHONPATH=src python analysis/tau_video.py results/T9_<data> [--n 50] [--saida analysis/tables_sistema]

Para cada τ de uma grade e cada sorteio de 12 cadastrados (os mesmos 50 de `analysis/sorteios.py`, mais a divisão
original), decide cada trilha anotada pela regra do sistema (template acumulado; identidade de maior cosseno se ≥ τ;
decisão final da trilha). FNIR por trilha = trilhas de cadastrados sem o nome certo no fim / trilhas de cadastrados;
FPIR por trilha = trilhas de desconhecidos aceitas no fim / trilhas de desconhecidos. Soma os 50 sorteios (sem a
divisão original) e grava `tau_video.csv`.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from frpi.config import RAIZ_REPO, caminhos

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reconhecimento import analisar  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema"))
    a = ap.parse_args()
    C = caminhos()
    dados = C["dados"] / "t9"
    cad = np.load(dados / "cadastro_25.npz")
    pessoas = [str(p) for p in cad["pessoas"]]
    T25 = dict(zip(pessoas, cad["templates"]))
    gal = np.load(Path("~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz").expanduser())
    dist = gal["templates"][[str(i).startswith("celeba_") for i in gal["ids"]]]
    gt_dir = C["dados"] / "chokepoint" / "ex" / "groundtruth"
    trilhas = []
    for reg in sorted((a.pasta / "registro").iterdir()):
        tr, _, _, _ = analisar(a.pasta, reg.name, set(), gt_dir)
        z = np.load(dados / f"{reg.name}.npz")
        for t in tr:
            if not t["pessoa"]:
                continue
            m = (z["volta"] == 1) & (z["trilha"] == t["trilha"])
            if m.any():
                acum = np.cumsum(z["emb"][m], axis=0)
                trilhas.append((t["pessoa"], acum[-1] / np.linalg.norm(acum[-1])))  # template final da trilha
    rng = np.random.default_rng(20261201)  # mesma semente e mesma ordem de sorteios de analysis/sorteios.py
    sorteios = [sorted(rng.choice(pessoas, 12, replace=False).tolist()) for _ in range(a.n)]
    taus = np.round(np.arange(0.30, 0.5001, 0.02), 2)
    P = np.stack([t for _, t in trilhas]); quem = [p for p, _ in trilhas]
    tot = {tau: [0, 0, 0, 0] for tau in taus}  # erros cadastrados, cadastrados, aceitos, desconhecidos
    for cad12 in sorteios:
        G = np.vstack([np.stack([T25[p] for p in cad12]), dist])
        S = P @ G.T
        i1 = S.argmax(axis=1); s1 = S[np.arange(len(i1)), i1]
        for tau in taus:
            for k, p in enumerate(quem):
                if p in cad12:
                    tot[tau][1] += 1
                    tot[tau][0] += not (s1[k] >= tau and i1[k] == cad12.index(p))
                else:
                    tot[tau][3] += 1
                    tot[tau][2] += bool(s1[k] >= tau)
    linhas = [{"tau": float(t), "fnir_trilha": v[0] / v[1], "fpir_trilha": v[2] / v[3]} for t, v in tot.items()]
    d = pd.DataFrame(linhas)
    a.saida.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.saida / "tau_video.csv", index=False)
    print(d.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
