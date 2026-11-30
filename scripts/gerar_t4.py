#!/usr/bin/env python3
"""Gera configs/t4_video.yaml (D47): uma passada do modo "vazão" com registro em cada vídeo anotado do ChokePoint fora
do cadastro (P1E S2–S4, P1L S1–S4, P2E e P2L S1–S4; câmeras C1–C3; partes .1 e .2 do portal 2). S5 não tem anotação."""
from pathlib import Path

import yaml

from frpi.config import RAIZ_REPO, caminhos

gt = caminhos()["dados"] / "chokepoint" / "ex" / "groundtruth"
seqs = sorted(p.stem for p in gt.glob("*.xml") if not p.stem.startswith("P1E_S1") and "_S5" not in p.stem)
cfg = {"protocolo": {"exp_id": "T4", "repeticoes": 1, "semente": 20261130, "W": 0, "T0_c": 63.0, "espera_max_s": 300,
                     "spinning": 1, "cooler": "ativo"},
       "configuracoes": [{"id": "t4_" + s.replace(".", "_"), "modelo": "demo", "extrator": "mbf", "otimizacoes": "O1+O2+O3",
                          "galeria": "~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz", "seq": s, "sistema": {"modo": "vazao"}}
                         for s in seqs]}
cab = "# Gerado por scripts/gerar_t4.py. T4 (D47): python -m frpi.bench.e1 --config configs/t4_video.yaml --saida results/T4_<data>\n"
(RAIZ_REPO / "configs" / "t4_video.yaml").write_text(cab + yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
print(len(seqs), "vídeos")
