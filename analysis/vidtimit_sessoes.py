#!/usr/bin/env python3
"""T6 (VidTIMIT) separado por sessão de gravação (D57).

Uso: PYTHONPATH=src python analysis/vidtimit_sessoes.py results/T6_<data> [--saida analysis/tables_sistema]

Regra da base (página oficial da VidTIMIT): das 10 frases de cada pessoa, ordenadas pelo nome do arquivo, as 6
primeiras são da sessão 1, as 2 seguintes da sessão 2 e as 2 últimas da sessão 3; a rotação da cabeça `head2` é da
sessão 2 e `head3`, da sessão 3. O cadastro usa a frase `sa1` (sessão 1). Grava `vidtimit_sessoes.csv`.
"""
import argparse
from pathlib import Path

import pandas as pd

from frpi.config import caminhos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema"))
    a = ap.parse_args()
    d = pd.read_csv(a.pasta / "videos.csv")
    raiz = caminhos()["dados"] / "vidtimit"
    sessao = {}
    for p in d["pessoa"].unique():
        pastas = [x for x in raiz.rglob(p) if x.is_dir() and (x / "video").is_dir()]
        frases = sorted(f.name for f in (pastas[0] / "video").iterdir() if f.is_dir() and not f.name.startswith("head"))
        for i, f in enumerate(frases):
            sessao[(p, f)] = 1 if i < 6 else (2 if i < 8 else 3)
        sessao[(p, "head2")], sessao[(p, "head3")] = 2, 3
    d["sessao"] = [sessao[(p, v)] for p, v in zip(d["pessoa"], d["video"])]
    d["mesma_sessao_do_cadastro"] = d["sessao"] == 1
    r = d.groupby(["mesma_sessao_do_cadastro", "conhecida"]).agg(videos=("video", "count"),
                                                                 corretos=("tipo", lambda s: int((s == "correto").sum())),
                                                                 aceitos=("tipo", lambda s: int((s == "falso_positivo").sum()))).reset_index()
    a.saida.mkdir(parents=True, exist_ok=True)
    r.to_csv(a.saida / "vidtimit_sessoes.csv", index=False)
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
