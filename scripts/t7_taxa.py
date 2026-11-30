#!/usr/bin/env python3
"""T7a (D49): acerto do sistema com menos quadros por segundo (câmera mais lenta), no notebook (as decisões não
dependem da máquina, D35). O passo 1 (30 quadros/s) é o T4, medido no Pi.

Uso: python scripts/t7_taxa.py --saida results/T7a_<data> [--passos 2,3,6] [--threads 8]
Para cada vídeo anotado do ChokePoint fora do cadastro e cada passo p, processa 1 de cada p quadros (30/p quadros/s),
com o mesmo sistema (τ, K = 15 quadros processados, galeria do T1), e grava o registro no mesmo formato do T4
(`registro/<run>/`, `manifest/<run>.json`), para `analysis/reconhecimento.py`.
"""
import argparse
import json
from pathlib import Path

from frpi.config import RAIZ_REPO, caminhos
from frpi.manifest import git_commit
from frpi.pipeline import video
from frpi.sistema import ConfigSistema, Sistema, config_dict, gravar_registro


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--passos", default="2,3,6")
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--galeria", type=Path, default=Path("~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz"))
    ap.add_argument("--reverso", action="store_true", help="percorre os vídeos do fim para o começo (2º processo em paralelo)")
    a = ap.parse_args()
    ck = caminhos()["dados"] / "chokepoint" / "ex"
    seqs = sorted(p.stem for p in (ck / "groundtruth").glob("*.xml") if not p.stem.startswith("P1E_S1") and "_S5" not in p.stem)
    if a.reverso:
        seqs = seqs[::-1]
    cfg = ConfigSistema.de_yaml(RAIZ_REPO / "configs" / "sistema.yaml"); cfg.threads = a.threads
    s = Sistema(cfg).carregar(a.galeria.expanduser())
    for seq in seqs:
        quadros, gts, nums = video.carregar_trecho(ck, seq)
        for p in (int(x) for x in a.passos.split(",")):
            run = f"t7_{seq.replace('.', '_')}_p{p}"
            if (a.saida / "manifest" / f"{run}.json").exists():
                continue
            q, g, n = video.subamostrar(quadros, gts, nums, p)
            r = s.executar(q, modo="resposta", nums=n, gts=g)
            gravar_registro(r, a.saida / "registro" / run)
            (a.saida / "manifest").mkdir(parents=True, exist_ok=True)
            (a.saida / "manifest" / f"{run}.json").write_text(json.dumps({
                "git_commit": git_commit(), "configuracao": {"config": {"seq": seq, "passo": p}, "sistema": config_dict(cfg)},
                "observacoes": {"quadros_medidos": len(q), "duracao_medida_s": 0, "rss_pico_mb": None}}, ensure_ascii=False), encoding="utf-8")
        print(seq, flush=True)


if __name__ == "__main__":
    main()
