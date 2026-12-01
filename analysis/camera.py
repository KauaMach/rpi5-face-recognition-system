#!/usr/bin/env python3
"""T10 (D56): o sistema com a câmera CSI real, comparado com o vídeo em memória no ritmo da câmera (T7b).

Uso: python analysis/camera.py results/T10_<data> [--t7b results/T7b_<data>] [--saida analysis/tables_sistema]

Por execução: quadros processados e FPS; quadros perdidos pela câmera (lacunas maiores que 1,5 intervalo nos carimbos
do sensor gravados pelo `rpicam-vid`); p50 e p95 do processamento (detecção a decisão), da conversão YUV→BGR e do
quadro sem a espera (conversão + processamento); fração de quadros acima de 33,3 ms; uso médio de CPU dos 4 núcleos,
potência estimada pelo PMIC (média das leituras na janela) e temperatura máxima, como em `analysis/ritmo.py`.
Mediana das execuções. Grava `camera.csv` (por execução) e `camera_resumo.csv`.
"""
import argparse
import glob
import gzip
from pathlib import Path

import numpy as np
import pandas as pd

INTERVALO_MS = 1000 / 30


def sysmon(d: Path) -> pd.DataFrame:
    sm = pd.concat(pd.read_csv(p) for p in glob.glob(str(d / "sysmon_*.csv")))
    sm["t"] = pd.to_datetime(sm["timestamp_utc"], utc=True)
    return sm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--t7b", type=Path, default=Path("results/T7b_20261130"))
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema"))
    a = ap.parse_args()
    d = a.pasta
    e = pd.read_csv(d / "execucoes.csv")
    e = e[e["valida"].astype(str) == "True"]
    sm = sysmon(d)
    cpu = [c for c in sm.columns if c.startswith("cpu_pct")]
    linhas = []
    for r in e.itertuples():
        with gzip.open(d / "brutos" / f"{r.run_id}.csv.gz", "rt") as f:
            b = pd.read_csv(f)
        pts = np.loadtxt(d / "pts" / f"{r.run_id}.txt", comments="#")
        dif = np.diff(pts)
        perdidos = int(np.sum(np.maximum(np.round(dif / INTERVALO_MS) - 1, 0)[dif > 1.5 * INTERVALO_MS]))
        g = sm[(sm["t"] >= pd.to_datetime(r.inicio_utc, utc=True)) & (sm["t"] <= pd.to_datetime(r.fim_utc, utc=True))]
        proc, conv, quad = b["processamento_ns"] / 1e6, b["conversao_ns"] / 1e6, b["quadro_ns"] / 1e6
        linhas.append({"run_id": r.run_id, "quadros": len(b), "fps": len(b) / float(r.duracao_s),
                       "quadros_camera": len(pts), "perdidos_camera": perdidos,
                       "proc_p50_ms": proc.median(), "proc_p95_ms": proc.quantile(0.95), "conv_p50_ms": conv.median(),
                       "quadro_p50_ms": quad.median(), "quadro_p95_ms": quad.quantile(0.95), "frac_acima_33ms": float((quad > INTERVALO_MS).mean()),
                       "cpu_pct": g[cpu].mean().mean(), "pmic_w": g["pmic_w"].mean(), "temp_max_c": g["temp_c"].max(),
                       "freq_min_mhz": g["freq_mhz"].min()})
    x = pd.DataFrame(linhas)
    a.saida.mkdir(parents=True, exist_ok=True)
    x.to_csv(a.saida / "camera.csv", index=False)
    res = x.drop(columns=["run_id"]).median().to_frame("camera_real").T
    res.insert(0, "execucoes", len(x))
    # referência: vídeo em memória no ritmo da câmera (T7b, modo "resposta", 30 quadros/s)
    if a.t7b.exists():
        e7 = pd.read_csv(a.t7b / "execucoes.csv")
        e7 = e7[(e7["valida"].astype(str) == "True") & (e7["config"] == "ritmo_resposta_p1")]
        s7 = sysmon(a.t7b)
        cpu7, w7 = [], []
        for r in e7.itertuples():
            g = s7[(s7["t"] >= pd.to_datetime(r.inicio_utc, utc=True)) & (s7["t"] <= pd.to_datetime(r.fim_utc, utc=True))]
            cpu7.append(g[cpu].mean().mean()); w7.append(g["pmic_w"].mean())
        res.loc["video_em_memoria_T7b", ["execucoes", "cpu_pct", "pmic_w"]] = [len(e7), float(np.median(cpu7)), float(np.median(w7))]
    res.to_csv(a.saida / "camera_resumo.csv")
    pd.set_option("display.width", 200)
    print(x.round(3).to_string(index=False)); print(); print(res.round(3).to_string())


if __name__ == "__main__":
    main()
