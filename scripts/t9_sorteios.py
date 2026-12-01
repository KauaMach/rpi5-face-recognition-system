#!/usr/bin/env python3
"""T9 (D52): sensibilidade do reconhecimento em vídeo a quem é cadastrado, no notebook (as decisões não dependem da
máquina, D35). Uma passada do sistema nos 69 vídeos do T4 guarda os embeddings de cada extração; depois,
`analysis/sorteios.py` decide de novo cada trilha para vários sorteios de 12 cadastrados entre as 25 pessoas da porta 1.

Uso: python scripts/t9_sorteios.py --saida results/T9_<data> [--threads 8]

1. Cadastro das 25 pessoas da porta 1 (as 4 que só aparecem na porta 2 não têm quadros de cadastro e ficam sempre
   desconhecidas) pelo próprio sistema (maior rosto a 640×640), com 5 quadros de P1E_S1_C1: os 12 cadastrados do T1
   usam os mesmos quadros de `results/galeria_video_cadastro.csv`; as outras 13 pessoas seguem a mesma regra (quadros
   com distância entre os olhos ≥ a mediana da pessoa, 5 igualmente espaçados). O rosto escolhido é conferido pelos
   olhos anotados (Jesorsky ≤ 0,25); se não conferir, vai o próximo candidato.
2. Uma passada do sistema (modo "resposta", galeria do T1 com a divisão original) em cada vídeo, com registro (mesmo
   formato do T4) e os embeddings de cada extração em ~/tcc-dados/t9/<run>.npz (fora do Git: dado derivado de rostos).
   Os templates das 25 pessoas vão para ~/tcc-dados/t9/cadastro_25.npz.
"""
import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np

from frpi.align import alinhar
from frpi.config import RAIZ_REPO, caminhos
from frpi.gallery import template
from frpi.io.chokepoint import ler_groundtruth
from frpi.manifest import git_commit
from frpi.pipeline import video
from frpi.sistema import ConfigSistema, Sistema, config_dict, gravar_registro, maior_rosto

REG: list = []  # (volta, trilha, quadro, embedding) de cada extração da passada atual
_orig = video.Decisor.processar


def _processar(self, volta, recortes, quadro=-1):
    n0 = {c: len(v) for c, v in self.embs.items()}
    t = _orig(self, volta, recortes, quadro)
    for (v, tid), lista in self.embs.items():
        for e in lista[n0.get((v, tid), 0):]:
            REG.append((v, tid, quadro, e))
    return t


video.Decisor.processar = _processar


class QuadrosDoDisco:
    """Lista de quadros lida do disco sob demanda (mesma leitura e redução de `video.carregar_trecho`), para não
    manter o vídeo inteiro na memória; o pipeline só usa `len()` e o índice."""

    def __init__(self, pasta: Path, nums: list[int], tam=video.TAM):
        self.pasta, self.nums, self.tam = pasta, list(nums), tam

    def __len__(self):
        return len(self.nums)

    def __getitem__(self, i):
        img = cv2.imread(str(self.pasta / f"{self.nums[i]:08d}.jpg"))
        return cv2.resize(img, self.tam, interpolation=cv2.INTER_AREA)


def trecho_leve(ck: Path, seq: str):
    gt = ler_groundtruth(ck / "groundtruth" / f"{seq}.xml")
    nums = sorted(gt)
    sx, sy = video.TAM[0] / 800.0, video.TAM[1] / 600.0
    gts = [[(o.pessoa, ((o.esq[0] + o.dir[0]) / 2 * sx, (o.esq[1] + o.dir[1]) / 2 * sy)) for o in gt[q]] for q in nums]
    return QuadrosDoDisco(ck / "quadros" / seq, nums), gts, nums


def jesorsky(pts, ol):
    io = ol.dist_olhos
    return max(np.linalg.norm(np.asarray(pts[0]) - np.array(ol.esq)), np.linalg.norm(np.asarray(pts[1]) - np.array(ol.dir))) / io


def cadastro_25(s: Sistema, ck: Path, seq: str, conhecidas: list[str]) -> dict:
    gt = ler_groundtruth(ck / "groundtruth" / f"{seq}.xml")
    usados = {}
    with open(RAIZ_REPO / "results" / "galeria_video_cadastro.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["fonte"] == seq:
                usados.setdefault(r["id"].removeprefix("ck_"), []).append(int(r["item"]))
    pessoas = sorted({o.pessoa for v in gt.values() for o in v})
    det, ext = s._modelos_cadastro()
    tmpl, info = {}, {}
    for p in pessoas:
        anot = {q: o for q, lista in gt.items() for o in lista if o.pessoa == p}
        if p in conhecidas:
            ordem = usados[p] + [q for q in sorted(anot) if q not in usados[p]]
        else:
            med = float(np.median([o.dist_olhos for o in anot.values()]))
            cand = [q for q in sorted(anot) if anot[q].dist_olhos >= med]
            alvo = [cand[int(round(v))] for v in np.linspace(0, len(cand) - 1, 5)]
            ordem = alvo + [q for q in cand if q not in alvo]
        embs, quadros = [], []
        for q in ordem:
            if len(embs) == 5:
                break
            img = cv2.imread(str(ck / "quadros" / seq / f"{q:08d}.jpg"))
            caixas, _, pontos, _ = det.detectar(img)
            if len(caixas) == 0:
                continue
            j = maior_rosto(caixas)  # como o sistema
            if jesorsky(pontos[j], anot[q]) > 0.25:
                continue
            embs.append(ext.extrair(alinhar(img, pontos[j]))[0]); quadros.append(q)
        tmpl[p] = template(np.stack(embs))
        info[p] = quadros
    return tmpl, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--galeria", type=Path, default=Path("~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz"))
    ap.add_argument("--reverso", action="store_true", help="percorre os vídeos do fim para o começo (2º processo em paralelo)")
    a = ap.parse_args()
    C = caminhos()
    ck = C["dados"] / "chokepoint" / "ex"
    ck_cfg = json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())
    cfg = ConfigSistema.de_yaml(RAIZ_REPO / "configs" / "sistema.yaml"); cfg.threads = a.threads
    s = Sistema(cfg).carregar(a.galeria.expanduser())
    dest = C["dados"] / "t9"; dest.mkdir(parents=True, exist_ok=True)
    a.saida.mkdir(parents=True, exist_ok=True)
    if not (dest / "cadastro_25.npz").exists():
        tmpl, info = cadastro_25(s, ck, ck_cfg["sequencia_cadastro"], ck_cfg["conhecidas"])
        ps = sorted(tmpl)
        np.savez(dest / "cadastro_25.npz", templates=np.stack([tmpl[p] for p in ps]).astype(np.float32), pessoas=np.array(ps))
        (a.saida / "cadastro_25.json").write_text(json.dumps({"pessoas": ps, "quadros": info}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("cadastro:", {p: len(info[p]) for p in ps}, flush=True)
    seqs = sorted(p.stem for p in (ck / "groundtruth").glob("*.xml") if not p.stem.startswith("P1E_S1") and "_S5" not in p.stem)
    if a.reverso:
        seqs = seqs[::-1]
    for seq in seqs:
        run = f"t9_{seq.replace('.', '_')}"
        if (a.saida / "manifest" / f"{run}.json").exists():
            continue
        quadros, gts, nums = trecho_leve(ck, seq)
        REG.clear()
        r = s.executar(quadros, modo="resposta", nums=nums, gts=gts)
        gravar_registro(r, a.saida / "registro" / run)
        np.savez(dest / f"{run}.npz", volta=np.array([x[0] for x in REG]), trilha=np.array([x[1] for x in REG]),
                 quadro=np.array([x[2] for x in REG]), emb=np.stack([x[3] for x in REG]).astype(np.float32) if REG else np.zeros((0, 512), np.float32))
        (a.saida / "manifest").mkdir(parents=True, exist_ok=True)
        (a.saida / "manifest" / f"{run}.json").write_text(json.dumps({
            "git_commit": git_commit(), "configuracao": {"config": {"seq": seq, "passo": 1}, "sistema": config_dict(cfg)},
            "observacoes": {"quadros_medidos": len(quadros), "extracoes": len(REG), "duracao_medida_s": 0, "rss_pico_mb": None}},
            ensure_ascii=False), encoding="utf-8")
        print(seq, len(REG), flush=True)


if __name__ == "__main__":
    main()
