#!/usr/bin/env python3
"""Tabelas dos testes do sistema (D42): T1 (cadastro), T2a (reconhecimento por trilha) e T2b (tempo e energia × E5).

Uso: python analysis/sistema.py --t1 results/T1_<data> --t2a results/T2a_<data> --t2b results/T2b_<data>
        [--galeria-sistema ~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz] [--galeria-ref ~/tcc-dados/galerias/mbf_ort_fp32.npz]
        [--saida analysis/tables_sistema]
- T1: por execução válida, p50 e p95 do tempo por imagem (detecção, alinhamento, extração e total) e por pessoa; a
  configuração é a mediana das execuções. Falhas de detecção, cadastros com a pessoa errada no ChokePoint (pontos do
  rosto escolhido contra os olhos anotados, erro de Jesorsky > 0,25), tempo para montar a galeria, tamanho e RSS.
  Com as galerias, o cosseno entre o template do sistema e o da galeria de referência, por identidade.
- T2a: copia os resumos por câmera e por passagem.
- T2b: FPS, p50, p95 e energia estimada por modo (via analysis/video.py) e a diferença para o E5 na mesma configuração.
Grava CSV e um tabelas_sistema.md.
"""
import argparse
import gzip
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from frpi.config import RAIZ_REPO, caminhos
from frpi.io.chokepoint import ler_groundtruth


def md(df: pd.DataFrame, index: bool = True) -> str:
    """Tabela em Markdown sem dependência extra."""
    t = df.reset_index() if index else df
    cab = [str(c) for c in t.columns]
    linhas = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    linhas += ["| " + " | ".join(str(x) for x in r) + " |" for r in t.itertuples(index=False)]
    return "\n".join(linhas)


def validas(d: Path) -> set:
    ex = pd.read_csv(d / "execucoes.csv")
    return set(ex.loc[ex["valida"].astype(str) == "True", "run_id"])


def t1(d: Path, saida: Path, gal_sis: Path | None, gal_ref: Path | None) -> list[str]:
    ok = validas(d)
    img = pd.concat([pd.read_csv(p) for p in sorted((d / "cadastro").glob("imagens_*.csv.gz"))])
    pes = pd.concat([pd.read_csv(p) for p in sorted((d / "cadastro").glob("pessoas_*.csv.gz"))])
    img, pes = img[img["run_id"].isin(ok)], pes[pes["run_id"].isin(ok)]
    img["det_ms"] = (img["det_pre"] + img["det_inf"] + img["det_pos"]) / 1e6
    img["alinh_ms"] = img["alinh"] / 1e6
    img["ext_ms"] = (img["ext_pre"] + img["ext_inf"] + img["ext_pos"]) / 1e6
    img["total_ms"] = img["det_ms"] + img["alinh_ms"] + img["ext_ms"]
    usadas = img[img["ok"].astype(str) == "True"]
    linhas = []
    for col, rot in (("det_ms", "detecção"), ("alinh_ms", "alinhamento"), ("ext_ms", "extração"), ("total_ms", "total por imagem")):
        g = usadas.groupby("run_id")[col]
        linhas.append({"medida": rot, "p50_ms": g.median().median(), "p95_ms": g.quantile(0.95).median()})
    gp = pes.groupby("run_id")["t_pessoa_ns"]
    linhas.append({"medida": "por pessoa (até 5 imagens)", "p50_ms": gp.median().median() / 1e6, "p95_ms": gp.quantile(0.95).median() / 1e6})
    linhas.append({"medida": "template", "p50_ms": pes.groupby("run_id")["t_template_ns"].median().median() / 1e6,
                   "p95_ms": pes.groupby("run_id")["t_template_ns"].quantile(0.95).median() / 1e6})
    tempos = pd.DataFrame(linhas)
    mans = {r: json.loads((d / "manifest" / f"{r}.json").read_text())["observacoes"] for r in sorted(ok)}
    tot = [m["t_total_s"] for m in mans.values()]
    r1 = sorted(ok)[0]
    run1 = img[img["run_id"] == r1]
    falhas = int((run1["ok"].astype(str) != "True").sum())
    pes1 = pes[pes["run_id"] == r1]
    # pessoa errada no cadastro do ChokePoint: pontos escolhidos × olhos anotados
    C = caminhos()
    ck_cfg = json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())
    seq = ck_cfg["sequencia_cadastro"]
    gt = ler_groundtruth(C["dados"] / "chokepoint" / "ex" / "groundtruth" / f"{seq}.xml")
    erradas, avaliadas = 0, 0
    for r in run1[run1["id"].str.startswith("ck_") & (run1["ok"].astype(str) == "True")].itertuples():
        q = int(Path(r.imagem).stem)
        pessoa = r.id[3:]
        anot = [o for o in gt.get(q, []) if o.pessoa == pessoa]
        if not anot or not isinstance(r.pontos, str):
            continue
        p = np.array([float(v) for v in r.pontos.split()]).reshape(5, 2)
        o = anot[0]
        erro = max(np.linalg.norm(p[0] - np.array(o.esq)), np.linalg.norm(p[1] - np.array(o.dir))) / o.dist_olhos
        avaliadas += 1
        erradas += erro > 0.25
    resumo = {"execucoes_validas": len(ok), "identidades": int(len(pes1)), "cadastradas": int((pes1["aceito"].astype(str) == "True").sum()),
              "imagens": int(len(run1)), "falhas_deteccao": falhas, "ck_imagens_avaliadas": avaliadas, "ck_pessoa_errada": int(erradas),
              "t_galeria_s_mediana": float(np.median(tot)), "t_galeria_s_min": float(min(tot)), "t_galeria_s_max": float(max(tot)),
              "t_leitura_s_mediana": float(np.median([m["t_leitura_total_s"] for m in mans.values()])),
              "tamanho_galeria_kb": mans[r1]["tamanho_galeria_bytes"] / 1024, "rss_pico_mb": max(m["rss_pico_mb"] for m in mans.values())}
    if gal_sis and gal_ref and gal_sis.exists() and gal_ref.exists():
        zs, zr = np.load(gal_sis), np.load(gal_ref)
        rs = dict(zip(zr["ids"].tolist(), zr["templates"]))
        cs = [(i, float(np.dot(t, rs[i]))) for i, t in zip(zs["ids"].tolist(), zs["templates"]) if i in rs]
        for pref, rot in (("ck_", "chokepoint"), ("celeba_", "celeba")):
            v = [c for i, c in cs if i.startswith(pref)]
            if v:
                resumo[f"cos_ref_{rot}_mediana"] = float(np.median(v)); resumo[f"cos_ref_{rot}_min"] = float(min(v))
        resumo["identidades_so_no_sistema"] = len(set(zs["ids"].tolist()) - set(rs))
    tempos.to_csv(saida / "t1_tempos.csv", index=False)
    pd.DataFrame([resumo]).to_csv(saida / "t1_resumo.csv", index=False)
    return ["## T1 — cadastro (tempos: mediana das execuções)\n", md(tempos.round(2), index=False), "",
            md(pd.DataFrame([resumo]).T.rename(columns={0: "valor"})), ""]


def t2a(d: Path, saida: Path) -> list[str]:
    cam = pd.read_csv(d / "resumo_camera.csv")
    pas = pd.read_csv(d / "resumo_passagem.csv")
    cam.to_csv(saida / "t2a_camera.csv", index=False)
    pas.to_csv(saida / "t2a_passagem.csv", index=False)
    return ["## T2a — reconhecimento por trilha (por câmera)\n", md(cam, index=False), "",
            "## T2a — por passagem (pessoa × sessão)\n", md(pas, index=False), ""]


def t2b(d: Path, saida: Path) -> list[str]:
    sub = saida / "video_t2b"
    subprocess.run([sys.executable, "analysis/video.py", str(d), "--saida", str(sub)], check=True, stdout=subprocess.DEVNULL)
    t = pd.read_csv(sub / f"tab_video_{d.name}.csv")
    e5 = pd.read_csv(sorted(Path("analysis/tables").glob("tab_video_E5_*.csv"))[-1])
    e5 = e5[e5["extrator"] == "mbf"].set_index("otimizacoes")
    linhas = []
    for r in t.itertuples():
        ref = e5.loc[r.otimizacoes]
        linhas.append({"modo": "vazão" if "O3" in r.otimizacoes else "resposta", "otimizacoes": r.otimizacoes,
                       "fps": r.fps, "fps_e5": ref["fps"], "dif_fps_pct": 100 * (r.fps / ref["fps"] - 1),
                       "p50_ms": r.p50_quadro_ms, "p95_ms": r.p95_quadro_ms, "p95_e5": ref["p95_quadro_ms"],
                       "dif_p95_pct": 100 * (r.p95_quadro_ms / ref["p95_quadro_ms"] - 1),
                       "j_pessoa": r.j_pessoa, "j_pessoa_e5": ref["j_pessoa"], "temp_max_c": r.temp_max_c,
                       "dentro_de_5pct": abs(r.fps / ref["fps"] - 1) <= 0.05 and abs(r.p95_quadro_ms / ref["p95_quadro_ms"] - 1) <= 0.05})
    c = pd.DataFrame(linhas)
    c.to_csv(saida / "t2b_vs_e5.csv", index=False)
    return ["## T2b — sistema × E5 (MBF; mediana de 5 execuções; energia estimada pelo PMIC)\n", md(c.round(2), index=False), ""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--t1", type=Path); ap.add_argument("--t2a", type=Path); ap.add_argument("--t2b", type=Path)
    ap.add_argument("--galeria-sistema", type=Path); ap.add_argument("--galeria-ref", type=Path)
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema"))
    a = ap.parse_args()
    a.saida.mkdir(parents=True, exist_ok=True)
    exp = lambda p: Path(str(p).replace("~", str(Path.home()))) if p else None  # noqa: E731
    blocos = ["# Testes do sistema (T1, T2a, T2b) — energia estimada pelo PMIC\n"]
    if a.t1:
        blocos += t1(a.t1, a.saida, exp(a.galeria_sistema), exp(a.galeria_ref))
    if a.t2a:
        blocos += t2a(a.t2a, a.saida)
    if a.t2b:
        blocos += t2b(a.t2b, a.saida)
    (a.saida / "tabelas_sistema.md").write_text("\n".join(blocos), encoding="utf-8")
    print("\n".join(blocos))


if __name__ == "__main__":
    main()
