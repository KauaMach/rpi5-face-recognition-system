#!/usr/bin/env python3
"""Métricas de reconhecimento do sistema em vídeo (D47), a partir do registro gravado no Pi (sem reprocessar).

Uso: python analysis/reconhecimento.py results/T3_<data> results/T4_<data> ... [--saida analysis/tables_sistema/reconhecimento]

Para cada execução com `registro/<run>/` (eventos e caixas) e o `groundtruth` do ChokePoint:
- **Pessoa de cada trilha:** maioria dos quadros em que o centro dos olhos anotados cai dentro da caixa da trilha.
- **Tipo da trilha** (decisão final): pessoa cadastrada → `correto` (nome certo), `nome_errado` (outra pessoa da
  galeria) ou `nao_reconhecido` ("desconhecido"); pessoa fora da galeria → `rejeitado` (certo) ou `falso_positivo`.
- **Por quadro:** em cada quadro em que um rosto anotado aparece numa trilha, a decisão válida naquele quadro: nome
  certo, nome errado, "desconhecido" ou ainda sem decisão. Dá a fração de quadros com o nome certo e o erro por
  tamanho do rosto (largura da caixa em pixels, no quadro de 640×480).
- **Tempo até identificar** (pessoas cadastradas): do quadro em que o rosto aparece até a 1ª decisão com o nome certo,
  numa câmera ao vivo a 30 FPS: (quadros até a decisão) × 33,3 ms + latência medida do quadro da decisão no Pi.
- **Rostos e pessoas por quadro:** caixas por quadro e, dessas, quantas têm decisão com nome.
Grava CSVs e um `reconhecimento.md`. IC de 95% exato (Clopper–Pearson).
"""
import argparse
import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

from frpi.config import RAIZ_REPO, caminhos
from frpi.io.chokepoint import ler_groundtruth

FPS_CAMERA = 30.0
FAIXAS = [(0, 40, "< 40 px"), (40, 60, "40–60 px"), (60, 80, "60–80 px"), (80, 10_000, "≥ 80 px")]


def cp(k, n, a=0.05):
    if n == 0:
        return float("nan"), float("nan")
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def ler_run(d: Path, run: str):
    reg = d / "registro" / run
    caixas = defaultdict(list)  # q -> [(tid, x1, y1, x2, y2)]
    with open(reg / "caixas.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["volta"] == "1":
                caixas[int(r["quadro"])].append((int(r["trilha"]), *(float(r[k]) for k in ("x1", "y1", "x2", "y2"))))
    dec = defaultdict(list)  # tid -> [(q, id)]
    with open(reg / "eventos.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["volta"] == "1" and r["evento"] in ("decide", "reconfere", "troca"):
                dec[int(r["trilha"])].append((int(r["quadro"]), r["id"]))
    for v in dec.values():
        v.sort()
    lat = {}
    arq = d / "brutos" / f"{run}.csv.gz"
    if arq.exists():  # sem brutos (execução no notebook): tempo até o nome sem a latência do quadro
        with gzip.open(arq, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["etapa"] == "quadro":
                    lat[int(r["iter"])] = int(r["ns"]) / 1e6
    man = json.loads((d / "manifest" / f"{run}.json").read_text())
    return caixas, dec, lat, man


def decisao_em(v, q):
    ult = None
    for qd, i in v:
        if qd > q:
            break
        ult = i
    return ult


def analisar(d: Path, run: str, conhecidas: set, gt_dir: Path):
    caixas, dec, lat, man = ler_run(d, run)
    cfg = man["configuracao"]["config"]
    seq = cfg["seq"]
    gt = ler_groundtruth(gt_dir / f"{seq}.xml")
    nums = sorted(gt)[: cfg.get("n_quadros")] if cfg.get("n_quadros") else sorted(gt)
    passo = int(cfg.get("passo", 1))
    nums = nums[::passo]
    sx, sy = 640 / 800.0, 480 / 600.0
    cena, sessao, camera = seq[:3], seq[4:6], seq[7:9]  # câmera C1–C3 (sem a parte .1/.2 do portal 2)
    votos = defaultdict(Counter)
    quadro_pessoa = {}  # (q, tid) -> pessoa
    larg = defaultdict(list)
    for q, itens in caixas.items():
        olhos = [(o.pessoa, ((o.esq[0] + o.dir[0]) / 2 * sx, (o.esq[1] + o.dir[1]) / 2 * sy)) for o in gt.get(nums[q], [])] if q < len(nums) else []
        for tid, x1, y1, x2, y2 in itens:
            larg[tid].append(x2 - x1)
            for p, (cx, cy) in olhos:
                if x1 <= cx <= x2 and y1 <= cy <= y2:
                    votos[tid][p] += 1
                    quadro_pessoa[(q, tid)] = (p, x2 - x1)
                    break
    nasc = {}
    for q in sorted(caixas):
        for tid, *_ in caixas[q]:
            nasc.setdefault(tid, q)
    trilhas = []
    for tid, q0 in sorted(nasc.items()):
        pessoa = votos[tid].most_common(1)[0][0] if votos[tid] else ""
        conh = pessoa in conhecidas if pessoa else None
        v = dec.get(tid, [])
        final = v[-1][1] if v else "sem_decisao"
        if not pessoa:
            tipo = "sem_anotacao"
        elif conh:
            tipo = "correto" if final == f"ck_{pessoa}" else ("nao_reconhecido" if final in ("desconhecido", "sem_decisao") else "nome_errado")
        else:
            tipo = "rejeitado" if final in ("desconhecido", "sem_decisao") else "falso_positivo"
        q1 = next((q for q, i in v if conh and i == f"ck_{pessoa}"), None)
        t_ms = (q1 - q0) * passo * 1000 / FPS_CAMERA + lat.get(q1, 0.0) if q1 is not None else float("nan")
        trilhas.append({"run": run, "passo": passo, "seq": seq, "cena": cena, "sessao": sessao, "camera": camera, "trilha": tid, "pessoa": pessoa,
                        "conhecida": conh, "decisao_final": final, "tipo": tipo, "decisoes": len(v),
                        "trocas": sum(1 for a, b in zip(v, v[1:]) if a[1] != b[1]), "q_nasce": q0,
                        "quadros_ate_nome": (q1 - q0) * passo if q1 is not None else "", "t_ate_nome_ms": round(t_ms, 1) if q1 is not None else "",
                        "largura_mediana_px": round(float(np.median(larg[tid])), 1)})
    # por quadro
    quadros = []
    for (q, tid), (p, w) in quadro_pessoa.items():
        i = decisao_em(dec.get(tid, []), q)
        conh = p in conhecidas
        if i is None:
            est = "pendente"
        elif conh:
            est = "nome_certo" if i == f"ck_{p}" else ("desconhecido" if i == "desconhecido" else "nome_errado")
        else:
            est = "rejeitado" if i == "desconhecido" else "aceito"
        quadros.append({"passo": passo, "seq": seq, "cena": cena, "quadro": q, "trilha": tid, "pessoa": p, "conhecida": conh, "largura_px": w, "estado": est})
    # rostos e pessoas por quadro
    por_quadro = []
    for q in range(len(nums)):
        itens = caixas.get(q, [])
        ident = sum(1 for tid, *_ in itens if (decisao_em(dec.get(tid, []), q) or "desconhecido") != "desconhecido")
        por_quadro.append({"passo": passo, "seq": seq, "cena": cena, "quadro": q, "rostos": len(itens), "identificados": ident})
    obs = man["observacoes"]
    exec_ = {"run": run, "passo": passo, "seq": seq, "cena": cena, "camera": camera, "quadros": obs["quadros_medidos"],
             "fps": obs["quadros_medidos"] / obs["duracao_medida_s"] if obs.get("duracao_medida_s") else float("nan"),
             "lat_p50_ms": float(np.median(list(lat.values()))) if lat else float("nan"),
             "lat_p95_ms": float(np.percentile(list(lat.values()), 95)) if lat else float("nan"), "rss_mb": obs.get("rss_pico_mb")}
    return trilhas, quadros, por_quadro, exec_


def resumo(tr: pd.DataFrame, qd: pd.DataFrame, pq: pd.DataFrame, rotulo: dict) -> dict:
    k = tr[tr["conhecida"] == True]  # noqa: E712
    u = tr[tr["conhecida"] == False]  # noqa: E712
    nk, nu = len(k), len(u)
    c = int((k["tipo"] == "correto").sum()); e = int((k["tipo"] == "nome_errado").sum()); nr = int((k["tipo"] == "nao_reconhecido").sum())
    fp = int((u["tipo"] == "falso_positivo").sum())
    kq = qd[qd["conhecida"] == True]  # noqa: E712
    uq = qd[qd["conhecida"] == False]  # noqa: E712
    t = pd.to_numeric(k["t_ate_nome_ms"], errors="coerce").dropna()
    dq = pd.to_numeric(k["quadros_ate_nome"], errors="coerce").dropna()
    return {**rotulo, "trilhas": len(tr), "sem_anotacao": int((tr["tipo"] == "sem_anotacao").sum()),
            "conhecidas": nk, "corretas": c, "nome_errado": e, "nao_reconhecidas": nr,
            "taxa_acerto": c / nk if nk else np.nan, "acerto_ic95_lo": cp(c, nk)[0] if nk else np.nan,
            "erro_nome_ic95_hi": cp(e, nk)[1] if nk else np.nan,
            "desconhecidas": nu, "falsos_positivos": fp, "fpir": fp / nu if nu else np.nan, "fpir_ic95_hi": cp(fp, nu)[1] if nu else np.nan,
            "quadros_conhecidos": len(kq), "q_nome_certo": (kq["estado"] == "nome_certo").mean() if len(kq) else np.nan,
            "q_nome_errado": (kq["estado"] == "nome_errado").mean() if len(kq) else np.nan,
            "q_pendente": (kq["estado"] == "pendente").mean() if len(kq) else np.nan,
            "quadros_desconhecidos": len(uq), "q_desconhecido_aceito": (uq["estado"] == "aceito").mean() if len(uq) else np.nan,
            "quadros_ate_nome_p50": float(dq.median()) if len(dq) else np.nan, "quadros_ate_nome_max": float(dq.max()) if len(dq) else np.nan,
            "t_ate_nome_p50_ms": float(t.median()) if len(t) else np.nan, "t_ate_nome_p95_ms": float(t.quantile(0.95)) if len(t) else np.nan,
            "t_ate_nome_max_ms": float(t.max()) if len(t) else np.nan,
            "rostos_por_quadro_media": pq["rostos"].mean(), "rostos_por_quadro_max": int(pq["rostos"].max()),
            "quadros_com_2mais": float((pq["rostos"] >= 2).mean()), "identificados_por_quadro_max": int(pq["identificados"].max())}


def md(df: pd.DataFrame) -> str:
    cab = [str(c) for c in df.columns]
    return "\n".join(["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] +
                     ["| " + " | ".join(f"{x:.4g}" if isinstance(x, float) else str(x) for x in r) + " |" for r in df.itertuples(index=False)])


NOMES_CENA = {"P1E": "porta 1, entrada", "P1L": "porta 1, saída", "P2E": "porta 2, entrada", "P2L": "porta 2, saída"}


def figuras(tr: pd.DataFrame, tam: pd.DataFrame, saida: Path):
    """tempo_identificar (distribuição acumulada do tempo até o nome certo, por cena) e por_tamanho (estado dos quadros
    de pessoas cadastradas por largura do rosto). Sem título (a legenda fica no texto)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.color": "#d9d9d9", "axes.spines.top": False,
                         "axes.spines.right": False, "legend.frameon": False, "font.family": "DejaVu Sans"})
    pal, estilos = ["#257de0", "#f47230", "#00b894", "#f2a600"], ["-", "--", "-.", ":"]
    saida.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    for k, c in enumerate(sorted(tr["cena"].unique())):
        t = np.sort(pd.to_numeric(tr[(tr["cena"] == c) & (tr["tipo"] == "correto")]["t_ate_nome_ms"], errors="coerce").dropna().values) / 1000
        if len(t):
            ax.step(t, np.arange(1, len(t) + 1) / len(t), where="post", color=pal[k % 4], ls=estilos[k % 4], lw=1.4,
                    label=f"{NOMES_CENA.get(c, c)} ({len(t)})")
    ax.set_xlabel("tempo até a identificação correta (s, câmera a 30 quadros/s)"); ax.set_ylabel("fração das trilhas reconhecidas")
    ax.set_xlim(left=0); ax.set_ylim(0, 1.02); ax.legend(fontsize=7.5, loc="lower right")
    from figuras_sistema import eixos_com_virgula
    eixos_com_virgula(fig)
    fig.tight_layout(); fig.savefig(saida / "tempo_identificar.pdf"); fig.savefig(saida / "tempo_identificar.png", dpi=200); plt.close(fig)
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    x = np.arange(len(tam)); base = np.zeros(len(tam))
    for col, rot, cor, hach in (("nome_certo", "nome correto", "#257de0", ""), ("desconhecido", "\"desconhecido\"", "#bdbdbd", "//"),
                                ("nome_errado", "nome errado", "#f47230", "xx")):
        val = tam[col].fillna(0).values * 100
        ax.bar(x, val, 0.6, bottom=base, color=cor, hatch=hach, edgecolor="white", label=rot); base += val
    for i, n in enumerate(tam["quadros"]):
        ax.text(i, 101, f"{n:,}".replace(",", "."), ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels(tam["faixa"]); ax.set_xlabel("largura do rosto no quadro de 640×480")
    ax.set_ylabel("% dos quadros"); ax.set_ylim(0, 112); ax.legend(fontsize=7.5, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    ax.grid(axis="x", visible=False)
    eixos_com_virgula(fig)
    fig.tight_layout(); fig.savefig(saida / "por_tamanho.pdf"); fig.savefig(saida / "por_tamanho.png", dpi=200); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pastas", nargs="+", type=Path)
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema/reconhecimento"))
    ap.add_argument("--figuras", type=Path, help="pasta das figuras (ex.: analysis/figures_sistema)")
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    conhecidas = set(json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())["conhecidas"])
    gt_dir = caminhos()["dados"] / "chokepoint" / "ex" / "groundtruth"
    T, Q, P, E = [], [], [], []
    for d in a.pastas:
        for reg in sorted((d / "registro").iterdir()):
            t, q, p, e = analisar(d, reg.name, conhecidas, gt_dir)
            T += t; Q += q; P += p; E.append(e)
            print(f"{reg.name} ({e['seq']}): {len(t)} trilhas, {e['fps']:.1f} FPS", flush=True)
    tr, qd, pq, ex = pd.DataFrame(T), pd.DataFrame(Q), pd.DataFrame(P), pd.DataFrame(E)
    tr.to_csv(a.saida / "trilhas.csv", index=False)
    ex.to_csv(a.saida / "execucoes.csv", index=False)
    pq.to_csv(a.saida / "por_quadro.csv.gz", index=False)
    linhas = [resumo(tr[tr["cena"] == c], qd[qd["cena"] == c], pq[pq["cena"] == c], {"cena": c}) for c in sorted(tr["cena"].unique())]
    linhas.append(resumo(tr, qd, pq, {"cena": "todas"}))
    res = pd.DataFrame(linhas)
    res.to_csv(a.saida / "resumo_cena.csv", index=False)
    if tr["passo"].nunique() > 1:  # T7: uma linha por taxa (30/passo quadros/s), só nos vídeos presentes em todas
        comuns = set.intersection(*[set(pq[pq["passo"] == k]["seq"]) for k in pq["passo"].unique()])
        f = lambda df: df[df["seq"].isin(comuns)]  # noqa: E731
        trc, qdc, pqc = f(tr), f(qd), f(pq)
        rp = pd.DataFrame([{**resumo(trc[trc["passo"] == k], qdc[qdc["passo"] == k], pqc[pqc["passo"] == k], {"passo": k, "videos": len(comuns)}),
                            "quadros_por_s": 30 / k, "quadros_processados": int((pqc["passo"] == k).sum())}
                           for k in sorted(tr["passo"].unique())])
        rp.to_csv(a.saida / "resumo_passo.csv", index=False)
        print(md(rp))
    cam = pd.DataFrame([resumo(tr[(tr["cena"] == c) & (tr["camera"] == k)], qd[(qd["cena"] == c) & qd["seq"].str.contains(f"_{k}")],
                               pq[(pq["cena"] == c) & pq["seq"].str.contains(f"_{k}")], {"cena": c, "camera": k})
                        for c in sorted(tr["cena"].unique()) for k in sorted(tr["camera"].unique())
                        if len(tr[(tr["cena"] == c) & (tr["camera"] == k)])])
    cam.to_csv(a.saida / "resumo_camera.csv", index=False)
    kq = qd[qd["conhecida"] == True].copy()  # noqa: E712
    tam = []
    for lo, hi, rot in FAIXAS:
        g = kq[(kq["largura_px"] >= lo) & (kq["largura_px"] < hi) & (kq["estado"] != "pendente")]
        tam.append({"faixa": rot, "quadros": len(g), "nome_certo": (g["estado"] == "nome_certo").mean() if len(g) else np.nan,
                    "nome_errado": (g["estado"] == "nome_errado").mean() if len(g) else np.nan,
                    "desconhecido": (g["estado"] == "desconhecido").mean() if len(g) else np.nan})
    tam = pd.DataFrame(tam)
    tam.to_csv(a.saida / "por_tamanho.csv", index=False)
    if a.figuras:
        figuras(tr, tam, a.figuras)
    # passagens: pessoa × cena × sessão (as câmeras filmam a mesma passagem)
    pas = []
    for (c, s, p), g in tr[tr["pessoa"] != ""].groupby(["cena", "sessao", "pessoa"]):
        conh = bool(g["conhecida"].iloc[0])
        ok = (g["tipo"] == "correto").all() if conh else (g["tipo"] == "rejeitado").all()
        pas.append({"cena": c, "sessao": s, "pessoa": p, "conhecida": conh, "ok": ok})
    pas = pd.DataFrame(pas)
    pres = []
    for c in list(sorted(pas["cena"].unique())) + ["todas"]:
        g = pas if c == "todas" else pas[pas["cena"] == c]
        k, u = g[g["conhecida"]], g[~g["conhecida"]]
        pres.append({"cena": c, "passagens_conhecidas": len(k), "erros_conhecidas": int((~k["ok"]).sum()), "erro_ic95_hi": cp(int((~k["ok"]).sum()), len(k))[1],
                     "passagens_desconhecidas": len(u), "erros_desconhecidas": int((~u["ok"]).sum()), "fp_ic95_hi": cp(int((~u["ok"]).sum()), len(u))[1]})
    pres = pd.DataFrame(pres)
    pres.to_csv(a.saida / "resumo_passagem.csv", index=False)
    (a.saida / "reconhecimento.md").write_text("\n\n".join([
        "# Reconhecimento em vídeo (registro do Pi)", "## Por cena", md(res), "## Por câmera", md(cam), "## Por passagem", md(pres),
        "## Por tamanho do rosto (quadros de pessoas cadastradas, já decididos)", md(tam), "## Execuções", md(ex)]), encoding="utf-8")
    print(md(res)); print(md(pres)); print(md(tam))


if __name__ == "__main__":
    main()
