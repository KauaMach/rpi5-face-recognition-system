#!/usr/bin/env python3
"""Figuras do texto do sistema (avaliação), a partir só de tabelas e resultados já gravados; sem títulos (a legenda
fica no texto) e sem códigos internos.

Uso: python analysis/figuras_sistema.py [--saida analysis/figures_sistema]
- componentes_e1: p50 por chamada (4 threads) por modelo, motor e precisão (`analysis/tables/tab3_e1.csv`);
- fnir_n: FNIR a FPIR de 1% × tamanho da galeria, MBF e EdgeFace-XS em FP32, 1 e 5 imagens (`tab5_e3.csv`);
- etapas: tempo médio por quadro de cada etapa, sem otimização × O1+O2 (`tab_video_etapas_E5_*.csv`, MBF);
- ablacao: FPS e energia estimada por pessoa em cada nível de otimização (`tab_video_E5_*.csv`, MBF);
- e6_temperatura: temperatura do SoC nas 3 execuções de 30 min (`results/E6_*/sysmon_*.csv` e `execucoes.csv`).
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

PAL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
TINTA, TINTA2, GRADE = "#191919", "#666666", "#d9d9d9"
plt.rcParams.update({"font.size": 9, "figure.dpi": 150, "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.6,
                     "axes.edgecolor": TINTA2, "axes.spines.top": False, "axes.spines.right": False, "text.color": TINTA,
                     "axes.labelcolor": TINTA, "xtick.color": TINTA2, "ytick.color": TINTA2, "legend.frameon": False,
                     "font.family": "DejaVu Sans"})
T = Path("analysis/tables")
NOMES = {"yunet": "YuNet", "scrfd500m": "SCRFD-500M", "mbf": "MBF", "edgeface_xs": "EdgeFace-XS"}


def virgula(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def eixos_com_virgula(fig):
    """Marcas dos eixos lineares no padrão brasileiro: vírgula decimal e ponto de milhar."""
    from matplotlib.ticker import FuncFormatter

    def f(v, _):
        if abs(v - round(v)) < 1e-9:
            return f"{int(round(v)):,}".replace(",", ".")
        return f"{v:.2f}".rstrip("0").replace(".", ",")
    for ax in fig.axes:
        for eixo, escala in ((ax.xaxis, ax.get_xscale()), (ax.yaxis, ax.get_yscale())):
            if escala == "linear" and not isinstance(eixo.get_major_formatter(), type(None)) and \
                    type(eixo.get_major_formatter()).__name__ == "ScalarFormatter":
                eixo.set_major_formatter(FuncFormatter(f))


def salvar(fig, saida: Path, nome: str):
    saida.mkdir(parents=True, exist_ok=True)
    eixos_com_virgula(fig)
    fig.tight_layout()
    fig.savefig(saida / f"{nome}.pdf"); fig.savefig(saida / f"{nome}.png", dpi=200)
    plt.close(fig)


def componentes_e1(saida):
    t = pd.read_csv(T / "tab3_e1.csv")
    t = t[(t["threads"] == 4) & t["entrada"].isin(["640x640", "112x112"]) & (t["modelo"] != "facedetectoryn")]
    variantes = [("ort", "fp32", "ONNX Runtime FP32", PAL[0], ""), ("ort", "int8", "ONNX Runtime INT8", "#9dc3e6", "//"),
                 ("ncnn", "fp32", "NCNN FP32", PAL[1], ""), ("ncnn", "int8", "NCNN INT8", "#f8c4a4", "//")]
    mods = ["yunet", "scrfd500m", "mbf", "edgeface_xs"]
    fig, ax = plt.subplots(figsize=(6.3, 2.9))
    larg = 0.2
    for j, (mo, pr, rot, cor, hach) in enumerate(variantes):
        xs, ys, lo, hi = [], [], [], []
        for i, m in enumerate(mods):
            r = t[(t["modelo"] == m) & (t["motor"] == mo) & (t["precisao"] == pr)]
            if not r.empty:
                xs.append(i + (j - 1.5) * larg); ys.append(float(r["p50_total_ms"].iloc[0]))
                lo.append(ys[-1] - float(r["ic95_lo"].iloc[0])); hi.append(float(r["ic95_hi"].iloc[0]) - ys[-1])
        ax.bar(xs, ys, larg, color=cor, hatch=hach, edgecolor="white", linewidth=0.6, label=rot,
               yerr=[lo, hi], error_kw=dict(ecolor=TINTA2, elinewidth=0.8, capsize=2))
    ax.set_xticks(range(len(mods))); ax.set_xticklabels([NOMES[m] for m in mods])
    ax.set_ylabel("p50 por chamada (ms)"); ax.legend(ncol=4, fontsize=7.5, loc="upper right"); ax.set_ylim(0, 95)
    ax.grid(axis="x", visible=False)
    salvar(fig, saida, "componentes_e1")


def fnir_n(saida):
    t = pd.read_csv(T / "tab5_e3.csv")
    t = t[(t["grupo"] == "todos") & (t["fpir_alvo"] == 0.01) & (t["motor"] == "ort") & (t["precisao"] == "fp32")]
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    for (ext, k), cor, ls, mk in ((("mbf", 1), PAL[0], "-", "o"), (("mbf", 5), PAL[0], "--", "s"),
                                  (("edgeface_xs", 1), PAL[1], "-", "^"), (("edgeface_xs", 5), PAL[1], "--", "v")):
        g = t[(t["extrator"] == ext) & (t["k"] == k)].sort_values("n_galeria")
        ax.errorbar(g["n_galeria"], g["fnir_media"], yerr=g["fnir_desvio"], color=cor, ls=ls, marker=mk, ms=4, capsize=2,
                    label=f"{NOMES[ext]}, {k} " + ("imagem" if k == 1 else "imagens"))
    ax.set_xscale("log"); ax.set_xticks([100, 1000, 5000]); ax.set_xticklabels(["100", "1.000", "5.000"])
    ax.set_xlabel("identidades na galeria (N)"); ax.set_ylabel("FNIR a FPIR de 1%"); ax.legend(fontsize=7.5); ax.set_ylim(0, 0.62)
    salvar(fig, saida, "fnir_n")


def etapas(saida):
    arq = sorted(T.glob("tab_video_etapas_E5_*.csv"))[-1]
    t = pd.read_csv(arq)
    linhas = {"Sem otimização": t[t["config"].str.contains("mbf") & t["config"].str.endswith("_nenhuma")].iloc[0],
              "O1+O2": t[t["config"].str.contains("mbf") & t["config"].str.endswith("_O1O2")].iloc[0]}
    grupos = [("Detecção", ("det_pre", "det_inf", "det_pos"), PAL[0]), ("Extração", ("ext_pre", "ext_inf", "ext_pos"), PAL[1]),
              ("Alinhamento", ("alinh",), PAL[2]), ("Busca", ("busca",), PAL[3]), ("Outras", ("rastreio", "decisao"), "#a6a6a6")]
    fig, ax = plt.subplots(figsize=(6.3, 2.2))
    for y, (rot, r) in enumerate(reversed(list(linhas.items()))):
        x0 = 0.0
        total = sum(float(r[f"{e}_ms_quadro"]) for _, es, _ in grupos for e in es)
        for nome, es, cor in grupos:
            v = sum(float(r[f"{e}_ms_quadro"]) for e in es)
            ax.barh(y, v, left=x0, color=cor, edgecolor="white", linewidth=0.6, label=nome if y == 0 else None, height=0.55)
            if nome == "Detecção":
                ax.text(x0 + v / 2, y, f"{virgula(v)} ms ({v / total:.0%})".replace(".", ","), ha="center", va="center", color="white", fontsize=8)
            x0 += v
        ax.text(x0 + 0.8, y, f"{virgula(total)} ms", va="center", fontsize=8)
    ax.set_yticks([0, 1]); ax.set_yticklabels(list(reversed(list(linhas))))
    ax.set_xlabel("tempo médio por quadro (ms)"); ax.set_xlim(0, 80); ax.legend(ncol=5, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    ax.grid(axis="y", visible=False)
    salvar(fig, saida, "etapas")


def ablacao(saida):
    arq = sorted(T.glob("tab_video_E5_*.csv"))[-1]
    t = pd.read_csv(arq)
    t = t[t["extrator"] == "mbf"].set_index("otimizacoes")
    niveis = ["nenhuma", "O1", "O1+O2", "O1+O2+O3"]
    rot = ["Sem otimização", "O1", "O1+O2", "O1+O2+O3"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.3, 2.5))
    for ax, col, cor, ylab, d in ((a1, "fps", PAL[0], "quadros por segundo", 1), (a2, "j_pessoa", PAL[1], "energia estimada por pessoa (J)", 1)):
        v = [float(t.loc[n, col]) for n in niveis]
        ax.bar(range(4), v, 0.6, color=cor, edgecolor="white")
        for i, x in enumerate(v):
            ax.text(i, x, virgula(x, d), ha="center", va="bottom", fontsize=8)
        ax.set_xticks(range(4)); ax.set_xticklabels(rot, fontsize=7.5); ax.set_ylabel(ylab); ax.set_ylim(0, max(v) * 1.18)
        ax.grid(axis="x", visible=False)
    salvar(fig, saida, "ablacao")


def e6_temperatura(saida):
    d = sorted(Path("results").glob("E6_*"))[-1]
    ex = pd.read_csv(d / "execucoes.csv")
    sm = pd.concat([pd.read_csv(p) for p in sorted(d.glob("sysmon_*.csv"))])
    sm["t"] = pd.to_datetime(sm["timestamp_utc"], utc=True)
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    for k, r in enumerate(ex.itertuples()):
        ini, fim = pd.to_datetime(r.inicio_utc, utc=True), pd.to_datetime(r.fim_utc, utc=True)
        g = sm[(sm["t"] >= ini) & (sm["t"] <= fim)]
        ax.plot((g["t"] - ini).dt.total_seconds() / 60, g["temp_c"].rolling(10, min_periods=1).mean(), color=PAL[k], lw=1.2,
                ls=("-", "--", ":")[k], label=f"execução {k + 1}")
    ax.axhline(80, color=TINTA2, lw=0.8, ls="-."); ax.text(0.5, 80.6, "início da redução de frequência (80 °C)", fontsize=7, color=TINTA2)
    ax.set_xlabel("minutos de carga contínua"); ax.set_ylabel("temperatura do SoC (°C)"); ax.set_ylim(50, 85); ax.set_xlim(0, 30)
    ax.legend(fontsize=7.5, loc="lower right")
    salvar(fig, saida, "e6_temperatura")


def t8_carga(saida):
    """T8 (D50): 30 min contínuos no modo "vazão" com o código do sistema: (a) temperatura do SoC; (b) FPS por janela de 10 s."""
    ds = sorted(Path("results").glob("T8_*"))
    if not ds or not (ds[-1] / "e6_janelas.csv").exists():
        print("sem T8 analisado; rode scripts/analise_e6.py results/T8_<data>")
        return
    d = ds[-1]
    ex = pd.read_csv(d / "execucoes.csv")
    sm = pd.concat([pd.read_csv(p) for p in sorted(d.glob("sysmon_*.csv"))])
    sm["t"] = pd.to_datetime(sm["timestamp_utc"], utc=True)
    jan = pd.read_csv(d / "e6_janelas.csv")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.3, 2.8))
    for k, r in enumerate(ex.itertuples()):
        ini, fim = pd.to_datetime(r.inicio_utc, utc=True), pd.to_datetime(r.fim_utc, utc=True)
        g = sm[(sm["t"] >= ini) & (sm["t"] <= fim)]
        estilo = dict(color=PAL[k], lw=1.1, ls=("-", "--", ":")[k], label=f"execução {k + 1}")
        a1.plot((g["t"] - ini).dt.total_seconds() / 60, g["temp_c"].rolling(10, min_periods=1).mean(), **estilo)
        j = jan[jan["run_id"] == r.run_id]
        a2.plot(j["t_rel_s"] / 60, j["fps"].rolling(6, min_periods=1).mean(), **estilo)
    a1.axhline(80, color=TINTA2, lw=0.8, ls="-."); a1.text(0.5, 81.0, "redução de frequência (80 °C)", fontsize=8.5, color=TINTA2)
    a1.set_xlabel("minutos de carga contínua"); a1.set_ylabel("temperatura (°C)"); a1.set_ylim(50, 85); a1.set_xlim(0, 30)
    a2.set_xlabel("minutos de carga contínua"); a2.set_ylabel("quadros por segundo"); a2.set_ylim(0, 65); a2.set_xlim(0, 30)
    a1.set_title("(a) temperatura do SoC", fontsize=10); a2.set_title("(b) vazão", fontsize=10)
    a2.legend(fontsize=9, loc="lower right")
    salvar(fig, saida, "t8_carga")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=Path, default=Path("analysis/figures_sistema"))
    a = ap.parse_args()
    for f in (componentes_e1, fnir_n, etapas, ablacao, e6_temperatura, t8_carga):
        f(a.saida)
        print("ok", f.__name__)


if __name__ == "__main__":
    main()
