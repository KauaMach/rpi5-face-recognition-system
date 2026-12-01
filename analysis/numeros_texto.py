#!/usr/bin/env python3
"""Gera, a partir dos arquivos de resultados, os números citados no texto (uma fonte única para conferência).

Uso: PYTHONPATH=src python analysis/numeros_texto.py [--saida analysis/tables_sistema/numeros_texto.md]

Lê as tabelas já geradas por analysis/gerar_tudo.py, analysis/sistema.py, analysis/reconhecimento.py, analysis/ritmo.py,
analysis/sem_anotacao.py e scripts/analise_e6.py (T8). Regra de arredondamento do texto: FPS, ms, W e s com uma casa
decimal; energia por quadro em mJ inteiros; J por pessoa com uma casa; taxas em % com uma casa; FNIR com três casas.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

from frpi.config import caminhos
from frpi.io.chokepoint import ler_groundtruth

R = Path("results")
T = Path("analysis/tables")
TS = Path("analysis/tables_sistema")
REC = TS / "reconhecimento"
DEV = {"P1E_S2_C1", "P1E_S3_C1", "P1E_S4_C1"}  # vídeos usados nas escolhas de detector, O1, K e otimizações


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def pct(x, c=1):
    return f"{100 * x:.{c}f}".replace(".", ",") + "%"


def num(x, c=1):
    return f"{x:,.{c}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def video(linhas, tab, cfg):
    d = pd.read_csv(tab).set_index("config").loc[cfg]
    for nome, rot in [("fps", "FPS"), ("p50_quadro_ms", "p50 (ms)"), ("p95_quadro_ms", "p95 (ms)"), ("p_media_w", "potência (W)")]:
        linhas.append((f"{cfg}: {rot}", num(d[nome])))
    linhas.append((f"{cfg}: energia por quadro (mJ)", num(1000 * d["j_quadro"], 0)))
    linhas.append((f"{cfg}: J/pessoa", num(d["j_pessoa"])))
    return d


def tempos_em_cena(t):
    regs = {r.name: r for d in sorted(R.glob("T4*_2026*")) for r in (d / "registro").iterdir() if r.is_dir()}
    fim = {}
    for run in t["run"].unique():
        with open(regs[run] / "caixas.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["volta"] == "1":
                    fim[(run, int(r["trilha"]))] = int(r["quadro"])
    t = t.copy()
    t["q_fim"] = [fim[(a, b)] for a, b in zip(t["run"], t["trilha"])]
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=Path, default=TS / "numeros_texto.md")
    a = ap.parse_args()
    L = []

    # Decisão 2 (E4, E5) e referência
    L.append(("— Decisão 2 (E5, 5 execuções; referência do E4)", ""))
    base = "scrfd500m_ncnn_int8+mbf_ort_fp32"
    e5 = {o: video(L, T / "tab_video_E5_20261129.csv", f"{base}_{o}") for o in ("nenhuma", "O1", "O1O2", "O1O2O3")}
    ref = video(L, T / "tab_video_E4_20261129.csv", "scrfd500m_ort_fp32+mbf_ort_fp32")
    L.append(("ganho de FPS: referência → componentes", pct(e5["nenhuma"]["fps"] / ref["fps"] - 1)))
    L.append(("ganho de FPS: O1", pct(e5["O1"]["fps"] / e5["nenhuma"]["fps"] - 1)))
    L.append(("ganho de FPS: O2 (vezes)", num(e5["O1O2"]["fps"] / e5["O1"]["fps"], 2)))
    L.append(("ganho de FPS: O3", pct(e5["O1O2O3"]["fps"] / e5["O1O2"]["fps"] - 1)))
    L.append(("vazão × referência: FPS (vezes)", num(e5["O1O2O3"]["fps"] / ref["fps"], 2)))
    L.append(("vazão × referência: energia por quadro (vezes menos)", num(ref["j_quadro"] / e5["O1O2O3"]["j_quadro"], 2)))
    L.append(("p95 vazão / p95 resposta", num(e5["O1O2O3"]["p95_quadro_ms"] / e5["O1O2"]["p95_quadro_ms"], 2)))

    # Sistema: T5 e comparação com o E5 (modo gráfico × console)
    L.append(("— Sistema: T5 (30 execuções por modo)", ""))
    t5 = {m: video(L, TS / "video_t5" / "tab_video_T5_20261130.csv", f"sistema_{m}") for m in ("resposta", "vazao")}
    for m, o in (("resposta", "O1O2"), ("vazao", "O1O2O3")):
        L.append((f"T5 × E5 ({m}): FPS", pct(t5[m]["fps"] / e5[o]["fps"] - 1)))
        L.append((f"T5 × E5 ({m}): energia por quadro", pct(t5[m]["j_quadro"] / e5[o]["j_quadro"] - 1)))

    # T4: reconhecimento em vídeo
    L.append(("— T4: reconhecimento nos vídeos do ChokePoint", ""))
    t = pd.read_csv(REC / "trilhas.csv", dtype={"pessoa": str})
    t = t[t["passo"] == 1]
    k, u = t[t["conhecida"] == True], t[t["conhecida"] == False]  # noqa: E712
    nc, nk = int((k["tipo"] == "correto").sum()), len(k)
    L += [("vídeos", str(t["seq"].nunique())), ("trilhas", str(len(t))), ("trilhas de cadastrados", str(nk)),
          ("com o nome certo", f"{nc} ({pct(nc / nk)}; IC95% inf. {pct(cp(nc, nk)[0])})"),
          ("nome errado", str(int((k["tipo"] == "nome_errado").sum()))),
          ("trilhas de desconhecidos", str(len(u))), ("desconhecidos aceitos", f"{int((u['tipo'] == 'falso_positivo').sum())} (IC95% sup. {pct(cp(0, len(u))[1], 2)})"),
          ("trilhas sem anotação", str(int((t["tipo"] == "sem_anotacao").sum()))),
          ("pessoas cadastradas / desconhecidas distintas", f"{k['pessoa'].nunique()} / {u['pessoa'].nunique()}")]
    rng = np.random.default_rng(20261201)
    ids = k["pessoa"].unique()
    g = {p: (k[k["pessoa"] == p]["tipo"] == "correto").to_numpy() for p in ids}
    bs = [np.concatenate([g[p] for p in rng.choice(ids, len(ids))]).mean() for _ in range(10000)]
    L.append(("acerto por trilha, IC95% por pessoa (bootstrap)", f"{pct(np.percentile(bs, 2.5))} a {pct(np.percentile(bs, 97.5))}"))
    pk = k.groupby(["pessoa", "cena", "sessao"])["tipo"].apply(lambda s: (s == "correto").all())
    pu = u.groupby(["pessoa", "cena", "sessao"])["tipo"].apply(lambda s: (s == "rejeitado").all())
    L.append(("passagens de cadastrados sem erro", f"{int(pk.sum())} de {len(pk)} ({pct(pk.mean())}; IC95% inf. {pct(cp(int(pk.sum()), len(pk))[0])})"))
    L.append(("passagens de desconhecidos aceitas", f"{int((~pu).sum())} de {len(pu)} (IC95% sup. {pct(cp(int((~pu).sum()), len(pu))[1])})"))
    sa = REC / "sem_anotacao.csv"
    if sa.exists():
        s = pd.read_csv(sa)
        nn = int((~s["conferida"]).sum())
        L.append(("sem anotação com nome / conferidas / não conferíveis", f"{len(s)} / {len(s) - nn} / {nn}"))
        L.append(("FPIR por trilha no pior caso", f"{nn}/{len(u) + nn} = {pct(nn / (len(u) + nn), 2)} (IC95% sup. {pct(cp(nn, len(u) + nn)[1])})"))
    c = k[k["tipo"] == "correto"]
    tt = c["t_ate_nome_ms"].to_numpy(float) / 1000
    L.append(("tempo até o nome (s): p50, p75, p90, p95, máx.", ", ".join(num(v) for v in np.percentile(tt, [50, 75, 90, 95, 100]))))
    L.append(("tempo até o nome < 1 s / < 2 s / ≤ 3 s", f"{pct((tt < 1).mean(), 0)} / {pct((tt < 2).mean(), 0)} / {pct((tt <= 3).mean(), 1)}"))
    for cena, gg in c.groupby("cena"):
        x = gg["t_ate_nome_ms"].to_numpy(float) / 1000
        L.append((f"tempo até o nome < 1 s ({cena}); p95", f"{pct((x < 1).mean(), 0)}; {num(np.percentile(x, 95))} s"))
    tc = tempos_em_cena(t)
    a_ = tc[tc["pessoa"].notna()]
    span = a_.groupby(["run", "pessoa"]).agg(i=("q_nasce", "min"), f=("q_fim", "max"))
    L.append(("tempo de uma pessoa em cena, rastreada (s, mediana)", num(((span["f"] - span["i"] + 1) / 30).median())))
    cc = tc[tc["tipo"] == "correto"]
    resta = (cc["q_fim"] - cc["q_nasce"] + 1) / 30 - cc["t_ate_nome_ms"] / 1000
    L.append(("tempo em cena depois do nome (s): mín., mediana", f"{num(resta.min(), 2)}, {num(resta.median())}"))
    L.append(("nome antes de a trilha terminar", pct((resta > 0).mean(), 0)))
    pq = pd.read_csv(REC / "por_tamanho.csv") if (REC / "por_tamanho.csv").exists() else None
    if pq is not None:
        for _, r in pq.iterrows():
            L.append((f"quadros com o nome certo, rosto {r.iloc[0]}", pct(float(r["nome_certo"]))))


    # Desenvolvimento × teste: as escolhas de detector, O1, K e otimizações usaram P1E S2–S4 da câmera C1
    L.append(("— T4 sem os 3 vídeos de desenvolvimento (P1E S2–S4 C1)", ""))
    ho = t[~t["seq"].isin(DEV)]
    hk, hu = ho[ho["conhecida"] == True], ho[ho["conhecida"] == False]  # noqa: E712
    hc = int((hk["tipo"] == "correto").sum())
    L += [("vídeos / trilhas", f"{ho['seq'].nunique()} / {len(ho)}"),
          ("cadastrados com o nome certo", f"{hc} de {len(hk)} ({pct(hc / len(hk))}; IC95% inf. {pct(cp(hc, len(hk))[0])})"),
          ("nome errado", str(int((hk["tipo"] == "nome_errado").sum()))),
          ("desconhecidos aceitos", f"{int((hu['tipo'] == 'falso_positivo').sum())} de {len(hu)} (IC95% sup. {pct(cp(0, len(hu))[1], 2)})")]

    # Pessoa por vídeo: a pessoa cadastrada anotada no vídeo recebeu o nome certo em alguma trilha? (robusto a fragmentos)
    L.append(("— Pessoa cadastrada por vídeo (independe da fragmentação e da anotação parcial)", ""))
    conh = set(json.loads(Path("configs/splits/chokepoint.json").read_text())["conhecidas"])
    gd = caminhos()["dados"] / "chokepoint" / "ex" / "groundtruth"
    pv = []
    for seq, g in t.groupby("seq"):
        gt = ler_groundtruth(gd / f"{seq}.xml")
        nomes = set(g["decisao_final"])
        for p_ in {o.pessoa for v in gt.values() for o in v} & conh:
            pv.append(f"ck_{p_}" in nomes)
    L.append(("aparições de cadastrados com o nome certo em alguma trilha", f"{sum(pv)} de {len(pv)} ({pct(sum(pv) / len(pv))})"))
    nr = t[(t["tipo"] == "sem_anotacao") & (t["decisao_final"] == "desconhecido")]
    L.append(("trilhas sem anotação decididas \"desconhecido\"", str(len(nr))))

    # Limites por pessoa para desconhecidos (unilateral de 95%: 1 − 0,05^(1/n))
    L.append(("— Desconhecidos por pessoa (nenhum aceito)", ""))
    for rot, n_ in (("ChokePoint", int(u["pessoa"].nunique())), ("VidTIMIT", 21), ("as duas bases", int(u["pessoa"].nunique()) + 21)):
        L.append((f"{rot}: {n_} pessoas, limite superior unilateral de 95%", pct(1 - 0.05 ** (1 / n_))))

    # FPS por vídeo no T4
    ex = pd.read_csv(REC / "execucoes.csv")
    ex = ex[ex["passo"] == 1]
    L.append(("FPS por vídeo no T4: mín., mediana, máx.", ", ".join(num(v) for v in (ex["fps"].min(), ex["fps"].median(), ex["fps"].max()))))

    # T7b: ritmo
    L.append(("— T7b: ritmo da câmera (mediana das execuções)", ""))
    ri = pd.read_csv(TS / "ritmo.csv").set_index("config")
    for cfg in ri.index:
        L.append((f"{cfg}: CPU, potência (W)", f"{num(ri.loc[cfg, 'cpu_pct'], 0)}%, {num(ri.loc[cfg, 'pmic_w'], 2)} ({num(ri.loc[cfg, 'pmic_w_min'], 2)}–{num(ri.loc[cfg, 'pmic_w_max'], 2)})"))
    L.append(("redução de potência: ritmo 30 × sem limite", pct(1 - ri.loc["ritmo_resposta_p1", "pmic_w"] / ri.loc["sistema_resposta", "pmic_w"], 0)))


    # Equidade no ponto de operação (k = 5, limiar global), média ± desvio de 5 sorteios; IC95% da diferença por t de Welch
    from scipy.stats import t as tdist
    L.append(("— Equidade (CelebA, N = 1.000, MBF FP32)", ""))
    eqd = pd.read_csv(TS / "equidade.csv")
    for k_ in (1, 5):
        for regra in ("global", "por grupo"):
            e = eqd[(eqd["k"] == k_) & (eqd["regra"] == regra)].set_index("grupo")
            for m in ("fnir", "fpir"):
                h, w = e.loc["homens"], e.loc["mulheres"]
                dif = w[m] - h[m]
                se = np.sqrt(h[f"{m}_dp"] ** 2 / 5 + w[f"{m}_dp"] ** 2 / 5)
                q = tdist.ppf(0.975, 8)
                L.append((f"k={k_}, {regra}, {m.upper()}: homens × mulheres; diferença (IC95%)",
                          f"{pct(h[m], 2)} × {pct(w[m], 2)}; {num(100 * dif, 2)} p.p. ({num(100 * (dif - q * se), 2)} a {num(100 * (dif + q * se), 2)})"))


    # T9: sorteios de quem é cadastrado (analysis/sorteios.py)
    so = TS / "sorteios.csv"
    if so.exists():
        d = pd.read_csv(so)
        o, r = d[d["original"]].iloc[0], d[~d["original"]]
        L.append((f"— T9: {len(r)} sorteios de 12 cadastrados entre 25 (notebook)", ""))
        L.append(("divisão original no notebook: nome certo; desconhecidos aceitos", f"{int(o['nome_certo'])} de {int(o['trilhas_cadastrados'])}; {int(o['aceitos_final'])} de {int(o['trilhas_desconhecidos'])}"))
        L.append(("acerto por trilha: mín., mediana, máx.", f"{pct(r['acerto'].min())}, {pct(r['acerto'].median())}, {pct(r['acerto'].max())}"))
        L.append(("sorteios com nome errado (final; qualquer momento)", f"{int((r['nome_errado_final'] > 0).sum())}; {int((r['nome_errado_qualquer'] > 0).sum())} de {len(r)}"))
        L.append(("sorteios com algum desconhecido aceito", f"{int((r['aceitos_final'] > 0).sum())} de {len(r)}"))
        L.append(("desconhecidos aceitos por trilha, somando os sorteios", pct(r["aceitos_final"].sum() / r["trilhas_desconhecidos"].sum(), 2)))
        L.append(("pior sorteio: trilhas aceitas", f"{int(r['aceitos_final'].max())} ({pct(r['aceitos_final'].max() / r.loc[r['aceitos_final'].idxmax(), 'trilhas_desconhecidos'])})"))
        L.append(("(sorteio, desconhecido) com alguma trilha aceita", pct(r["pessoas_aceitas"].sum() / r["pessoas_desconhecidas"].sum())))
        pares = sorted({x for v in r["aceitos_como"].dropna() for x in str(v).split()})
        L.append(("pares desconhecido>nome dado", ", ".join(pares)))

    # limiar no vídeo, sobre as trilhas e os sorteios do T9 (analysis/tau_video.py)
    tv = TS / "tau_video.csv"
    if tv.exists():
        L.append(("— Limiar τ no vídeo: FNIR; FPIR por trilha, somando os 50 sorteios", ""))
        for _, r in pd.read_csv(tv).iterrows():
            if round(r["tau"], 2) in (0.38, 0.44, 0.48):
                L.append((f"τ = {num(r['tau'], 2)}", f"{pct(r['fnir_trilha'])}; {pct(r['fpir_trilha'], 2)}"))

    # YuNet × SCRFD-500M com a mesma preparação (analysis/deteccao_criterio.py)
    dc = TS / "deteccao_criterio.csv"
    if dc.exists():
        d = pd.read_csv(dc)
        L.append(("— Taxa de detecção (Jesorsky ≤ 0,25), 1.000 anotações, FP32 no ONNX Runtime", ""))
        for _, r in d[d["grupo"] == "achado"].iterrows():
            L.append((r["detector"], pct(r["fracao"])))

    # equidade pareada pelos sorteios (analysis/equidade.py)
    ep = TS / "equidade_pareada.csv"
    if ep.exists():
        L.append(("— Equidade: diferença mulheres − homens, pareada pelos 5 sorteios (limiar global)", ""))
        for _, r in pd.read_csv(ep).query("regra == 'global'").iterrows():
            L.append((f"k = {int(r['k'])}, {r['medida'].upper()}", f"{num(100 * r['dif_media'])} p.p. (IC95% {num(100 * r['ic95_lo'])} a {num(100 * r['ic95_hi'])})"))

    # VidTIMIT por sessão (analysis/vidtimit_sessoes.py)
    vs = TS / "vidtimit_sessoes.csv"
    if vs.exists():
        L.append(("— VidTIMIT: vídeos de cadastrados por sessão (corretos de vídeos)", ""))
        for _, r in pd.read_csv(vs).query("conhecida").iterrows():
            L.append(("mesma sessão do cadastro" if r["mesma_sessao_do_cadastro"] else "sessões posteriores", f"{int(r['corretos'])} de {int(r['videos'])}"))


    # T10: câmera real (analysis/camera.py)
    cr = TS / "camera_resumo.csv"
    if cr.exists():
        c = pd.read_csv(cr, index_col=0)
        k, v7 = c.loc["camera_real"], c.loc["video_em_memoria_T7b"] if "video_em_memoria_T7b" in c.index else None
        L.append(("— T10: câmera CSI real filmando um monitor (mediana de 5 execuções de 70 s)", ""))
        L += [("FPS; quadros perdidos pela câmera", f"{num(k['fps'])}; {int(k['perdidos_camera'])}"),
              ("processamento p50; p95 (ms)", f"{num(k['proc_p50_ms'])}; {num(k['proc_p95_ms'])}"),
              ("conversão YUV→BGR p50 (ms)", num(k["conv_p50_ms"], 2)),
              ("quadros acima de 33,3 ms", pct(k["frac_acima_33ms"], 0)),
              ("CPU; potência (W); temperatura máx. (°C)", f"{num(k['cpu_pct'], 0)}%; {num(k['pmic_w'], 2)}; {num(k['temp_max_c'])}")]
        if v7 is not None:
            L.append(("vídeo em memória no mesmo ritmo (T7b): CPU; potência (W)", f"{num(v7['cpu_pct'], 0)}%; {num(v7['pmic_w'], 2)}"))

    # T8: estabilidade térmica
    t8 = sorted(R.glob("T8_*"))
    if t8 and (t8[-1] / "e6_resumo.csv").exists():
        L.append(("— T8: 30 min contínuos (modo vazão)", ""))
        r8 = pd.read_csv(t8[-1] / "e6_resumo.csv")
        for _, r in r8.iterrows():
            L.append((r["run_id"][-3:], f"partida {num(r['temp_partida_c'])} °C; FPS 2 min {num(r['fps_2min_iniciais'])} → 5 min finais "
                                        f"{num(r['fps_5min_finais'])} ({num(r['variacao_pct'])}%); máx. {num(r['temp_max_c'])} °C; "
                                        f"freq. mín. {num(r['freq_min_mhz'], 0)} MHz; throttling novo {r['throttling_novo']}; {num(r['p_media_w'], 2)} W"))

    linhas = ["# Números citados no texto", "", "Gerado por `analysis/numeros_texto.py` a partir dos arquivos de resultados.", "",
              "| Medida | Valor |", "|---|---|"]
    for m, v in L:
        linhas.append(f"| **{m}** | |" if m.startswith("—") else f"| {m} | {v} |")
    a.saida.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
