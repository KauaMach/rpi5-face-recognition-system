#!/usr/bin/env python3
"""T2a (D42): reconhecimento e rejeição por trilha nas sequências de teste do ChokePoint, com o sistema.

Uso (notebook; as decisões não dependem do tempo nem do modo, D35):
  python scripts/t2_acuracia.py --galeria ~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz --saida results/T2a_<data>
         [--sequencias P1E_S2_C1,P1E_S2_C2,...] [--threads 8]
Para cada sequência (padrão: P1E S2–S4 × câmeras C1, C2 e C3), uma passada do sistema (modo "resposta"; τ e K da
configuração, sem ajuste). Por trilha: pessoa (maioria das anotações), conhecida?, decisão final, acerto, trocas de
identidade e quadros até a primeira decisão e até a decisão final. Resumos com IC exato (Clopper–Pearson):
- por câmera e no total, contando trilhas;
- por passagem (pessoa × sessão, juntando as três câmeras): a passagem erra se alguma trilha dela errar, porque as
  câmeras filmam as mesmas passagens e as trilhas delas não são independentes.
Grava trilhas.csv, resumo_camera.csv, resumo_passagem.csv e o manifesto (commit, galeria, configuração).
"""
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.stats import beta

from frpi.config import RAIZ_REPO, caminhos
from frpi.manifest import git_commit
from frpi.pipeline import video
from frpi.sistema import ConfigSistema, Sistema, config_dict, resumo_trilhas


def cp(k: int, n: int, a: float = 0.05):
    if n == 0:
        return float("nan"), float("nan")
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def taxa(erros: int, n: int) -> dict:
    lo, hi = cp(erros, n)
    return {"n": n, "erros": erros, "taxa": round(erros / n, 4) if n else "", "cp95_lo": round(lo, 4), "cp95_hi": round(hi, 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--galeria", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--sequencias", default=",".join(f"P1E_S{s}_C{c}" for c in (1, 2, 3) for s in (2, 3, 4)))
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--config", type=Path, default=RAIZ_REPO / "configs" / "sistema.yaml")
    a = ap.parse_args()
    C = caminhos()
    cfg = ConfigSistema.de_yaml(a.config)
    cfg.threads = a.threads
    s = Sistema(cfg).carregar(Path(str(a.galeria).replace("~", str(Path.home()))))
    conhecidas = set(json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())["conhecidas"])
    ck = C["dados"] / "chokepoint" / "ex"
    linhas = []
    for seq in a.sequencias.split(","):
        quadros, gts, nums = video.carregar_trecho(ck, seq)
        r = s.executar(quadros, modo="resposta", nums=nums, gts=gts)
        avaliacao = {x["tid"]: x for x in video.avaliar_trilhas(r["gt_trilha"], r["decisao"], r["ids"], conhecidas)}
        for t in resumo_trilhas(r):
            av = avaliacao.get(t["trilha"], {})
            conh = av.get("conhecida")
            # erro: conhecida não identificada corretamente; desconhecida aceita como alguém (como no E4/E5)
            erro = (None if not av.get("pessoa") else (not av.get("acerto")) if conh else t["decisao"] not in ("desconhecido", "sem_extracao"))
            linhas.append({"seq": seq, "sessao": int(seq[5]), "camera": seq[-2:], **t,
                           "pessoa": av.get("pessoa", ""), "conhecida": conh if av.get("pessoa") else "", "erro": erro})
        print(f"{seq}: {len(quadros)} quadros, {len(avaliacao)} trilhas", flush=True)
    a.saida.mkdir(parents=True, exist_ok=True)
    with open(a.saida / "trilhas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)

    def resumo(grupo: list[dict], rotulo: dict) -> dict:
        com_gt = [x for x in grupo if x["pessoa"]]
        conh = [x for x in com_gt if x["conhecida"] is True]
        desc = [x for x in com_gt if x["conhecida"] is False]
        fn = taxa(sum(1 for x in conh if x["erro"]), len(conh))
        fp = taxa(sum(1 for x in desc if x["erro"]), len(desc))
        ate = [x["quadros_ate_final"] for x in conh if x["quadros_ate_final"] != ""]
        return {**rotulo, "trilhas": len(grupo), "sem_anotacao": len(grupo) - len(com_gt),
                **{f"fnir_{k}": v for k, v in fn.items()}, **{f"fpir_{k}": v for k, v in fp.items()},
                "trocas": sum(x["trocas"] for x in com_gt), "trilhas_com_troca": sum(1 for x in com_gt if x["trocas"]),
                "quadros_ate_final_p50": float(np.median(ate)) if ate else "", "quadros_ate_final_p95": float(np.percentile(ate, 95)) if ate else "",
                "quadros_ate_final_max": max(ate) if ate else ""}

    por_camera = [resumo([x for x in linhas if x["camera"] == c], {"camera": c}) for c in ("C1", "C2", "C3")]
    por_camera.append(resumo(linhas, {"camera": "todas"}))
    with open(a.saida / "resumo_camera.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(por_camera[0])); w.writeheader(); w.writerows(por_camera)

    passagens: dict[tuple, list] = {}
    for x in linhas:
        if x["pessoa"]:
            passagens.setdefault((x["pessoa"], x["sessao"]), []).append(x)
    conh = [v for (p, _), v in passagens.items() if v[0]["conhecida"] is True]
    desc = [v for (p, _), v in passagens.items() if v[0]["conhecida"] is False]
    pas = {"passagens_conhecidas": len(conh), "passagens_desconhecidas": len(desc),
           **{f"fnir_{k}": v for k, v in taxa(sum(1 for v in conh if any(x["erro"] for x in v)), len(conh)).items()},
           **{f"fpir_{k}": v for k, v in taxa(sum(1 for v in desc if any(x["erro"] for x in v)), len(desc)).items()}}
    with open(a.saida / "resumo_passagem.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pas)); w.writeheader(); w.writerow(pas)
    (a.saida / "manifesto.json").write_text(json.dumps({
        "git_commit": git_commit(), "data_utc": datetime.now(timezone.utc).isoformat(), "galeria": str(a.galeria),
        "identidades": len(s), "sequencias": a.sequencias.split(","), "configuracao": config_dict(cfg)}, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in por_camera:
        print(r)
    print(pas)


if __name__ == "__main__":
    main()
