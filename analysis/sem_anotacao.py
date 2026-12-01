#!/usr/bin/env python3
"""Confere as trilhas sem anotação de identidade que receberam um nome no T4 (pior caso do FPIR por trilha).

Uso: python analysis/sem_anotacao.py results/T4_<data> results/T4c_<data> [--saida analysis/tables_sistema/reconhecimento]

Lê `trilhas.csv` de analysis/reconhecimento.py. Uma trilha sem anotação com nome é "conferida" quando a pessoa do nome
dado aparece anotada no mesmo vídeo a até 90 quadros (3 s) de algum quadro da trilha: a trilha começou antes ou terminou
depois da anotação daquela pessoa. As demais não podem ser conferidas e entram no pior caso como falsos positivos.
Grava `sem_anotacao.csv` e imprime o FPIR por trilha no pior caso, com IC95% exato.
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

import pandas as pd
from scipy.stats import beta

from frpi.config import caminhos
from frpi.io.chokepoint import ler_groundtruth

JANELA = 90  # quadros (3 s a 30 quadros/s)


def cp_hi(k, n, a=0.05):
    return 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))


def quadros_da_trilha(reg: Path, tid: int):
    qs = []
    with open(reg / "caixas.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["volta"] == "1" and int(r["trilha"]) == tid:
                qs.append(int(r["quadro"]))
    return qs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pastas", nargs="+", type=Path)
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema/reconhecimento"))
    a = ap.parse_args()
    t = pd.read_csv(a.saida / "trilhas.csv", dtype={"pessoa": str})
    s = t[(t["tipo"] == "sem_anotacao") & (t["decisao_final"] != "desconhecido")]
    regs = {r.name: r for d in a.pastas for r in (d / "registro").iterdir() if r.is_dir()}
    gt_dir = caminhos()["dados"] / "chokepoint" / "ex" / "groundtruth"
    linhas = []
    for _, r in s.iterrows():
        gt = ler_groundtruth(gt_dir / f"{r['seq']}.xml")
        nums = sorted(gt)
        anot = defaultdict(list)  # pessoa -> índices de quadro anotados
        for i, n in enumerate(nums):
            for o in gt[n]:
                anot[o.pessoa].append(i)
        qs = quadros_da_trilha(regs[r["run"]], int(r["trilha"]))
        alvo = r["decisao_final"].removeprefix("ck_")
        dist = min((abs(q - x) for q in qs for x in anot.get(alvo, [])), default=None)
        n_anot = sum(1 for n in nums if gt[n])
        linhas.append({"run": r["run"], "trilha": r["trilha"], "nome_dado": r["decisao_final"], "quadros_trilha": len(qs),
                       "dist_anotacao_quadros": dist, "conferida": dist is not None and dist <= JANELA,
                       "quadros_anotados_video": n_anot, "quadros_video": len(nums)})
    out = pd.DataFrame(linhas)
    out.to_csv(a.saida / "sem_anotacao.csv", index=False)
    print(out.to_string(index=False))
    nu = int((t["conhecida"] == False).sum())  # noqa: E712
    fp = int((t["tipo"] == "falso_positivo").sum())
    nc = int((~out["conferida"]).sum()) if len(out) else 0
    n_pior = nu + nc
    print(f"\nsem anotação com nome: {len(out)}; conferidas: {len(out) - nc}; não conferíveis: {nc}")
    print(f"FPIR por trilha medido: {fp}/{nu} (IC95% sup. {cp_hi(fp, nu):.4f})")
    print(f"FPIR por trilha, pior caso: {fp + nc}/{n_pior} = {(fp + nc) / n_pior:.4f} (IC95% sup. {cp_hi(fp + nc, n_pior):.4f})")


if __name__ == "__main__":
    main()
