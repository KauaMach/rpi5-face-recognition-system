#!/usr/bin/env python3
"""Equidade (D47): limiar global × limiar pelo grupo do candidato, no CelebA, com os embeddings do E3.

Uso: python analysis/equidade.py [--emb ~/tcc-dados/emb_celeba/oficial/E3_mbf_ort_fp32.npz] [--saida analysis/tables_sistema]

Mesmo protocolo do E3 (galerias de N = 1.000, 5 sorteios, k = 1 e 5). Duas regras de decisão:
- **global:** um τ para todos, que dá FPIR de 1% no total (como no sistema);
- **por grupo do candidato:** o grupo (rótulo *Male* do CelebA) é o da identidade cadastrada que ficou em 1º lugar na
  busca, dado que o sistema já tem no cadastro; cada grupo tem o seu τ, que dá FPIR de 1% entre as sondas não
  cadastradas cujo candidato é daquele grupo. O sistema não precisa classificar o rosto de quem passa.
FNIR e FPIR por grupo real da sonda (média ± desvio dos 5 sorteios). Grava `equidade.csv` e imprime a tabela.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from frpi.config import RAIZ_REPO, caminhos
from frpi.eval.e3_celeba import male_por_identidade
from frpi.eval.openset import tau_para_fpir
from frpi.gallery import Galeria, template


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb", type=Path, default=Path("~/tcc-dados/emb_celeba/oficial/E3_mbf_ort_fp32.npz"))
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema"))
    a = ap.parse_args()
    o = json.loads((RAIZ_REPO / "configs" / "splits" / "celeba_openset.json").read_text())
    male = male_por_identidade(o, caminhos()["dados"] / "celeba")
    z = np.load(a.emb.expanduser()); E = dict(zip(z["arquivos"].tolist(), z["emb"]))
    imgs, calib = o["imagens"], set(o["calibracao_excluida"])
    linhas = []
    for b in [b for b in o["blocos"] if b["n"] == 1000]:
        gal = set(b["galeria"])
        for k in (1, 5):
            ids = [i for i in b["galeria"] if any(x in E for x in imgs[str(i)][:k])]
            G = Galeria(np.stack([template(np.stack([E[x] for x in imgs[str(i)][:k] if x in E])) for i in ids]), ids)
            pos = {i: n for n, i in enumerate(ids)}
            cad = [(E[x], pos[i], i) for i in ids for x in imgs[str(i)][5:15] if x in E]
            nao = [(E[x], int(s)) for s, v in imgs.items() if int(s) not in gal and int(s) not in calib for x in v[:10] if x in E]
            ic, sc = G.buscar_lote(np.stack([c[0] for c in cad]))
            inn, sn = G.buscar_lote(np.stack([n[0] for n in nao]))
            ok = ic == np.array([c[1] for c in cad])
            g_c = np.array([male[c[2]] for c in cad]); g_n = np.array([male[n[1]] for n in nao])
            cand_c = np.array([male[ids[j]] for j in ic]); cand_n = np.array([male[ids[j]] for j in inn])
            t_glob = tau_para_fpir(sn, 0.01)
            t_g = {g: tau_para_fpir(sn[cand_n == g], 0.01) for g in (True, False)}
            tau_c_grp = np.where(cand_c, t_g[True], t_g[False]); tau_n_grp = np.where(cand_n, t_g[True], t_g[False])
            for regra, tc, tn in (("global", np.full(len(sc), t_glob), np.full(len(sn), t_glob)), ("por grupo", tau_c_grp, tau_n_grp)):
                for nome, mc, mn in (("homens", g_c, g_n), ("mulheres", ~g_c, ~g_n), ("todos", np.ones(len(sc), bool), np.ones(len(sn), bool))):
                    fn = 1 - np.mean(ok[mc] & (sc[mc] >= tc[mc]))
                    fp = np.mean(sn[mn] >= tn[mn])
                    linhas.append({"k": k, "sorteio": b["sorteio"], "regra": regra, "grupo": nome, "fnir": fn, "fpir": fp,
                                   "tau_homens": t_g[True] if regra == "por grupo" else t_glob,
                                   "tau_mulheres": t_g[False] if regra == "por grupo" else t_glob})
    d = pd.DataFrame(linhas)
    r = d.groupby(["k", "regra", "grupo"]).agg(fnir=("fnir", "mean"), fnir_dp=("fnir", "std"), fpir=("fpir", "mean"), fpir_dp=("fpir", "std"),
                                               tau_homens=("tau_homens", "mean"), tau_mulheres=("tau_mulheres", "mean")).reset_index()
    a.saida.mkdir(parents=True, exist_ok=True)
    r.to_csv(a.saida / "equidade.csv", index=False)
    print(r.round(4).to_string(index=False))
    # diferença mulheres − homens pareada por sorteio (mesma galeria e mesmas sondas), IC95% pelo t com n − 1 graus
    from scipy.stats import t as tdist
    w = d[d["grupo"] != "todos"].pivot_table(index=["k", "regra", "sorteio"], columns="grupo", values=["fnir", "fpir"])
    par = []
    for (k, regra), g in w.groupby(level=[0, 1]):
        for m in ("fnir", "fpir"):
            dif = (g[(m, "mulheres")] - g[(m, "homens")]).to_numpy()
            q = tdist.ppf(0.975, len(dif) - 1) * dif.std(ddof=1) / np.sqrt(len(dif))
            par.append({"k": k, "regra": regra, "medida": m, "sorteios": len(dif), "dif_media": dif.mean(), "ic95_lo": dif.mean() - q,
                        "ic95_hi": dif.mean() + q, "dif_min": dif.min(), "dif_max": dif.max()})
    pd.DataFrame(par).to_csv(a.saida / "equidade_pareada.csv", index=False)
    print(pd.DataFrame(par).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
