#!/usr/bin/env python3
"""T7b (D49): uso de CPU e potência estimada pelo PMIC no ritmo de uma câmera, por taxa, comparados com o sistema
processando o mais rápido possível (T5).

Uso: python analysis/ritmo.py --t7b results/T7b_<data> --t5 results/T5_<data> [--saida analysis/tables_sistema]
Por execução: média do uso de CPU dos 4 núcleos (média de cada intervalo do sysmon, robusta à carga em rajadas) e
potência média estimada pelo PMIC (leitura instantânea a ~1 Hz; com carga em rajadas, varia muito de uma leitura para
outra). Por configuração: mediana e mínimo-máximo das execuções. Grava `ritmo.csv`.
"""
import argparse
import glob
from pathlib import Path

import pandas as pd


def por_execucao(d: Path) -> pd.DataFrame:
    e = pd.read_csv(d / "execucoes.csv")
    e = e[e["valida"].astype(str) == "True"]
    sm = pd.concat(pd.read_csv(p) for p in glob.glob(str(d / "sysmon_*.csv")))
    sm["t"] = pd.to_datetime(sm["timestamp_utc"], utc=True)
    cpu = [c for c in sm.columns if c.startswith("cpu_pct")]
    linhas = []
    for r in e.itertuples():
        g = sm[(sm["t"] >= pd.to_datetime(r.inicio_utc, utc=True)) & (sm["t"] <= pd.to_datetime(r.fim_utc, utc=True))]
        linhas.append({"config": r.config, "run_id": r.run_id, "cpu_pct": g[cpu].mean().mean(), "pmic_w": g["pmic_w"].mean(),
                       "pmic_w_p10": g["pmic_w"].quantile(0.1)})
    return pd.DataFrame(linhas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--t7b", type=Path, required=True)
    ap.add_argument("--t5", type=Path, required=True)
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema"))
    a = ap.parse_args()
    x = pd.concat([por_execucao(a.t7b), por_execucao(a.t5)])
    r = x.groupby("config").agg(execucoes=("run_id", "count"), cpu_pct=("cpu_pct", "median"), cpu_min=("cpu_pct", "min"), cpu_max=("cpu_pct", "max"),
                                pmic_w=("pmic_w", "median"), pmic_w_min=("pmic_w", "min"), pmic_w_max=("pmic_w", "max")).reset_index()
    a.saida.mkdir(parents=True, exist_ok=True)
    r.to_csv(a.saida / "ritmo.csv", index=False)
    print(r.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
