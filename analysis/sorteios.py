#!/usr/bin/env python3
"""T9 (D52): decide de novo cada trilha do vídeo para vários sorteios de quem é cadastrado (PROTOCOLO §12).

Uso: python analysis/sorteios.py results/T9_<data> [--n 50] [--saida analysis/tables_sistema]

Para cada sorteio de 12 cadastrados entre as 25 pessoas da porta 1 (semente 20261201; o sorteio 0 é a divisão
original), a galeria tem os 12 sorteados (templates de ~/tcc-dados/t9/cadastro_25.npz) e os 1.000 distratores do T1.
Cada trilha usa os embeddings gravados na passada do T9: a cada extração, o template da trilha é a média
renormalizada dos embeddings até ali, e a decisão é a identidade de maior cosseno se ele for ≥ τ. Mede, por sorteio:
acerto por trilha de cadastrados (decisão final), trilhas de cadastrados com nome errado e trilhas de desconhecidos
aceitas, na decisão final e em qualquer momento da trilha. A pessoa de cada trilha vem dos olhos anotados, como no T4.
Grava `sorteios.csv` (um sorteio por linha) e imprime o resumo (mínimo, mediana e máximo).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from frpi.config import RAIZ_REPO, caminhos
from frpi.sistema import ConfigSistema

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
    tau = ConfigSistema.de_yaml(RAIZ_REPO / "configs" / "sistema.yaml").tau
    gt_dir = C["dados"] / "chokepoint" / "ex" / "groundtruth"
    original = json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())["conhecidas"]

    # trilhas anotadas e a sequência de embeddings de cada uma (1ª volta)
    trilhas = []  # (pessoa, matriz de templates acumulados normalizados, uma linha por extração)
    for reg in sorted((a.pasta / "registro").iterdir()):
        tr, _, _, _ = analisar(a.pasta, reg.name, set(), gt_dir)
        z = np.load(dados / f"{reg.name}.npz")
        for t in tr:
            if not t["pessoa"]:
                continue
            m = (z["volta"] == 1) & (z["trilha"] == t["trilha"])
            if not m.any():
                continue
            E = z["emb"][m]
            acum = np.cumsum(E, axis=0)
            acum /= np.linalg.norm(acum, axis=1, keepdims=True)
            trilhas.append((t["pessoa"], acum))
    print(f"trilhas anotadas com extração: {len(trilhas)}; pessoas distintas: {len({p for p, _ in trilhas})}", flush=True)

    rng = np.random.default_rng(20261201)
    sorteios = [sorted(original)] + [sorted(rng.choice(pessoas, 12, replace=False).tolist()) for _ in range(a.n)]
    linhas = []
    for j, cad12 in enumerate(sorteios):
        G = np.vstack([np.stack([T25[p] for p in cad12]), dist])  # índices 0–11: cadastrados
        conh = set(cad12)
        nk = ok = errado_final = errado_qq = nu = aceito_final = aceito_qq = 0
        aceitos, desc_pessoas = set(), set()
        for p, acum in trilhas:
            s = acum @ G.T
            i1 = s.argmax(axis=1)
            s1 = s[np.arange(len(i1)), i1]
            dec = np.where(s1 >= tau, i1, -1)  # -1: desconhecido
            if p in conh:
                alvo = cad12.index(p)
                nk += 1
                ok += dec[-1] == alvo
                errado_final += dec[-1] not in (alvo, -1)
                errado_qq += bool(np.any((dec != alvo) & (dec != -1)))
            else:
                nu += 1
                desc_pessoas.add(p)
                if dec[-1] != -1:
                    aceitos.add(f"{p}>{cad12[dec[-1]] if dec[-1] < 12 else 'celeba'}")
                aceito_final += dec[-1] != -1
                aceito_qq += bool(np.any(dec != -1))
        linhas.append({"sorteio": j, "original": j == 0, "cadastrados": " ".join(cad12), "trilhas_cadastrados": nk,
                       "nome_certo": ok, "acerto": ok / nk, "nome_errado_final": errado_final, "nome_errado_qualquer": errado_qq,
                       "trilhas_desconhecidos": nu, "aceitos_final": aceito_final, "aceitos_qualquer": aceito_qq,
                       "pessoas_desconhecidas": len(desc_pessoas), "pessoas_aceitas": len({a.split(">")[0] for a in aceitos}),
                       "aceitos_como": " ".join(sorted(aceitos))})
    d = pd.DataFrame(linhas)
    a.saida.mkdir(parents=True, exist_ok=True)
    d.to_csv(a.saida / "sorteios.csv", index=False)
    print(d.iloc[[0]].to_string(index=False))
    r = d[~d["original"]]
    for c in ("acerto", "nome_errado_final", "nome_errado_qualquer", "aceitos_final", "aceitos_qualquer", "trilhas_desconhecidos"):
        print(f"{c}: mín. {r[c].min():.4g}; mediana {r[c].median():.4g}; máx. {r[c].max():.4g}")
    fpir = r["aceitos_final"].sum() / r["trilhas_desconhecidos"].sum()
    fpp = r["pessoas_aceitas"].sum() / r["pessoas_desconhecidas"].sum()
    print(f"FPIR por trilha, somando os sorteios: {fpir:.4f}; fração de (sorteio, desconhecido) com alguma trilha aceita: {fpp:.4f}")
    print(f"sorteios com algum nome errado (final): {(r['nome_errado_final'] > 0).sum()} de {len(r)}; "
          f"com algum desconhecido aceito (final): {(r['aceitos_final'] > 0).sum()} de {len(r)}")


if __name__ == "__main__":
    main()
