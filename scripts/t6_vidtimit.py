#!/usr/bin/env python3
"""T6 (D48): réplica do reconhecimento em vídeo numa base independente, a VidTIMIT (Sanderson e Lovell, 2009;
Zenodo 158963, CC BY-NC-ND 4.0), com o sistema sem nenhum ajuste (τ, K e modelos da configuração).

Uso (notebook; as decisões não dependem da máquina, D35):
  python scripts/t6_vidtimit.py --raiz ~/tcc-dados/vidtimit --galeria-base ~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz \\
         --saida results/T6_<data> [--threads 8]
Protocolo, fixado antes de rodar:
- 43 pessoas; 22 sorteadas como cadastradas (semente 20261130) e 21 como desconhecidas;
- cadastro: 5 quadros igualmente espaçados da frase `sa1` (sessão 1), pelo próprio sistema (maior rosto), com nome;
- galeria: a do sistema (1.012 identidades do T1) + as 22 pessoas da VidTIMIT;
- teste A (`cabeca`): rotação da cabeça nas sessões 2 e 3 (`head2`, `head3`), de frente a perfil (rosto inteiro e parcial);
- teste B (`frases`): as outras frases (todas menos `sa1` e `sa2`), pessoa falando de frente;
- quadros de 512×384 ampliados para 640×480 (mesma proporção do ChokePoint), 25 quadros/s.
Cada vídeo tem uma só pessoa: a trilha principal (a mais longa) é dela. Por vídeo: decisão final da trilha principal
(nome certo, nome errado, não reconhecido; para desconhecidos, rejeitado ou falso positivo) e se alguma trilha do
vídeo recebeu um nome errado; por quadro: fração dos quadros da trilha principal com o nome certo; tempo até o nome
certo em quadros e em ms a 25 quadros/s. IC de 95% exato. Grava videos.csv, resumo.csv e o manifesto.
"""
import argparse
import json
import random
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from scipy.stats import beta

from frpi.config import RAIZ_REPO
from frpi.manifest import git_commit
from frpi.sistema import ConfigSistema, Sistema, config_dict, resumo_trilhas

SEMENTE, N_CONHECIDAS, FPS = 20261130, 22, 25.0


def cp(k, n, a=0.05):
    if n == 0:
        return float("nan"), float("nan")
    return (0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))), (1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k)))


def extrair(raiz: Path) -> Path:
    ex = raiz / "ex"
    for z in sorted(raiz.glob("*.zip")):
        pid = z.stem
        if not (ex / pid / "video").exists():
            with zipfile.ZipFile(z) as f:
                f.extractall(ex, [n for n in f.namelist() if "/video/" in n])
    return ex


def quadros(pasta: Path) -> list[np.ndarray]:
    return [cv2.resize(cv2.imread(str(p)), (640, 480), interpolation=cv2.INTER_LINEAR)
            for p in sorted(pasta.iterdir()) if p.is_file()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raiz", type=Path, default=Path("~/tcc-dados/vidtimit"))
    ap.add_argument("--galeria-base", type=Path, default=Path("~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz"))
    ap.add_argument("--galeria-saida", type=Path, default=Path("~/tcc-dados/galerias/sistema_vidtimit.npz"))
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--threads", type=int, default=8)
    a = ap.parse_args()
    ex = extrair(a.raiz.expanduser())
    pessoas = sorted(p.name for p in ex.iterdir() if (p / "video").is_dir())
    conhecidas = sorted(random.Random(SEMENTE).sample(pessoas, N_CONHECIDAS))
    cfg = ConfigSistema.de_yaml(RAIZ_REPO / "configs" / "sistema.yaml")
    cfg.threads = a.threads
    s = Sistema(cfg).carregar(a.galeria_base.expanduser())
    n_base = len(s)
    cad = []
    for p in conhecidas:
        fr = quadros(ex / p / "video" / "sa1")
        idx = np.linspace(0, len(fr) - 1, 5).round().astype(int)
        rel = s.cadastrar(f"vt_{p}", [fr[i] for i in idx], {"nome": f"VidTIMIT {p}"})
        cad.append({"pessoa": p, "usadas": rel.usadas, "falhas": rel.falhas, "aceito": rel.aceito})
    s.salvar(a.galeria_saida.expanduser())
    print(f"galeria: {n_base} + {sum(c['aceito'] for c in cad)} = {len(s)} identidades", flush=True)
    linhas = []
    for p in pessoas:
        conh = p in conhecidas
        clipes = [("cabeca", c) for c in ("head2", "head3")]
        clipes += [("frases", c.name) for c in sorted((ex / p / "video").iterdir()) if c.is_dir() and c.name not in ("head", "head2", "head3", "sa1", "sa2")]
        for conjunto, clip in clipes:
            fr = quadros(ex / p / "video" / clip)
            r = s.executar(fr, modo="resposta")
            tr = resumo_trilhas(r)
            vistas = {}
            for _, q, tid, *_ in r["caixas"]:
                vistas.setdefault(tid, []).append(q)
            certo = f"vt_{p}"
            if tr:
                princ = max(tr, key=lambda t: t["quadros"])
                final = princ["decisao"]
                dec = sorted((e["quadro"], e["id"]) for e in r["eventos"] if e["trilha"] == princ["trilha"] and e["evento"] in ("decide", "reconfere", "troca"))
                qs = vistas[princ["trilha"]]
                certos = sum(1 for q in qs if (lambda d: d is not None and d == certo)(next((i for qd, i in reversed(dec) if qd <= q), None)))
                q1 = next((qd for qd, i in dec if i == certo), None)
                ate = (q1 - princ["nascimento"]) if q1 is not None else ""
            else:
                final, qs, certos, ate = "sem_rosto", [], 0, ""
            outros_nomes = {e["id"] for e in r["eventos"] if e["evento"] in ("decide", "reconfere", "troca")} - {"desconhecido", certo}
            if conh:
                tipo = "correto" if final == certo else ("nao_reconhecido" if final in ("desconhecido", "sem_extracao", "sem_rosto") else "nome_errado")
            else:
                tipo = "rejeitado" if final in ("desconhecido", "sem_extracao", "sem_rosto") else "falso_positivo"
            linhas.append({"pessoa": p, "conhecida": conh, "conjunto": conjunto, "video": clip, "quadros": len(fr), "trilhas": len(tr),
                           "decisao_final": final, "tipo": tipo, "algum_nome_errado": bool(outros_nomes),
                           "quadros_trilha": len(qs), "frac_quadros_nome_certo": round(certos / len(qs), 4) if qs and conh else "",
                           "quadros_ate_nome": ate, "ms_ate_nome": round(ate * 1000 / FPS, 1) if ate != "" else ""})
        print(f"{p} ({'cadastrada' if conh else 'desconhecida'}): {len(clipes)} vídeos", flush=True)
    a.saida.mkdir(parents=True, exist_ok=True)
    v = pd.DataFrame(linhas)
    v.to_csv(a.saida / "videos.csv", index=False)
    res = []
    for c in ("cabeca", "frases", "todos"):
        g = v if c == "todos" else v[v["conjunto"] == c]
        k, u = g[g["conhecida"]], g[~g["conhecida"]]
        nc, ne, nn, fp = int((k["tipo"] == "correto").sum()), int((k["tipo"] == "nome_errado").sum()), int((k["tipo"] == "nao_reconhecido").sum()), int((u["tipo"] == "falso_positivo").sum())
        ate = pd.to_numeric(k["ms_ate_nome"], errors="coerce").dropna()
        fq = pd.to_numeric(k["frac_quadros_nome_certo"], errors="coerce").dropna()
        res.append({"conjunto": c, "videos_conhecidos": len(k), "corretos": nc, "acerto": nc / len(k), "acerto_ic95_lo": cp(nc, len(k))[0],
                    "nome_errado": ne, "nome_errado_ic95_hi": cp(ne, len(k))[1], "nao_reconhecidos": nn,
                    "videos_desconhecidos": len(u), "falsos_positivos": fp, "fpir": fp / len(u), "fpir_ic95_hi": cp(fp, len(u))[1],
                    "videos_com_algum_nome_errado": int(g["algum_nome_errado"].sum()),
                    "frac_quadros_nome_certo_media": float(fq.mean()), "ms_ate_nome_p50": float(ate.median()) if len(ate) else np.nan,
                    "ms_ate_nome_p95": float(ate.quantile(0.95)) if len(ate) else np.nan})
    pd.DataFrame(res).to_csv(a.saida / "resumo.csv", index=False)
    pd.DataFrame(cad).to_csv(a.saida / "cadastro.csv", index=False)
    (a.saida / "manifesto.json").write_text(json.dumps({
        "git_commit": git_commit(), "data_utc": datetime.now(timezone.utc).isoformat(), "base": "VidTIMIT (Zenodo 158963)",
        "semente": SEMENTE, "conhecidas": conhecidas, "desconhecidas": [p for p in pessoas if p not in conhecidas],
        "galeria_base": str(a.galeria_base), "identidades": len(s), "configuracao": config_dict(cfg)}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(pd.DataFrame(res).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
