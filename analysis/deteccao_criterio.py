#!/usr/bin/env python3
"""Por que o YuNet fica abaixo do SCRFD-500M na taxa de detecção do ChokePoint (D55).

Uso: PYTHONPATH=src python analysis/deteccao_criterio.py [--n 1000] [--threads 4]

Mesmas anotações do `scripts/e2_deteccao.py` (n anotações igualmente espaçadas de P1E_S2–S4_C1) e mesma entrada
640×640. Variantes: o YuNet como no sistema (quadro esticado para 640×640, limiar de escore 0,9); o YuNet com
*letterbox* (proporção mantida, como o SCRFD) e limiar 0,9; o YuNet com *letterbox* e limiar 0,5 (o do SCRFD); e o
SCRFD-500M (letterbox, limiar 0,5). Para cada detector em FP32 no ONNX Runtime, separa os rostos anotados em: achado pelo critério de Jesorsky
(erro relativo dos olhos ≤ 0,25, o usado no texto); caixa certa com os olhos fora do lugar (alguma caixa contém os
dois olhos anotados, mas o erro relativo passa de 0,25); e não detectado (nenhuma caixa contém os dois olhos). Relata
também a distância entre os olhos (px no quadro de 800×600) dos rostos de cada grupo. Grava
`analysis/tables_sistema/deteccao_criterio.csv`. Os quadros são lidos um por vez.
"""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

from frpi.bench import fabrica
from frpi.config import caminhos
from frpi.io.chokepoint import ler_groundtruth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--saida", type=Path, default=Path("analysis/tables_sistema/deteccao_criterio.csv"))
    a = ap.parse_args()
    ck = caminhos()["dados"] / "chokepoint" / "ex"
    anot = []
    for s in (2, 3, 4):
        seq = f"P1E_S{s}_C1"
        for q, lista in sorted(ler_groundtruth(ck / "groundtruth" / f"{seq}.xml").items()):
            for ol in lista:
                anot.append((seq, q, ol))
    anot = anot[:: max(1, len(anot) // a.n)][: a.n]
    porq = {}
    for seq, q, ol in anot:
        porq.setdefault((seq, q), []).append(ol)
    linhas = []
    for nome, modelo, letterbox, limiar in (("yunet", "yunet", False, None), ("yunet_letterbox_l0.9", "yunet", True, 0.9),
                                            ("yunet_letterbox_l0.5", "yunet", True, 0.5), ("scrfd500m", "scrfd500m", False, None)):
        det = fabrica.criar(modelo, "ort", "fp32", a.threads, entrada=(640, 640))
        if limiar is not None:
            det.limiar = limiar
        grupos = {"achado": [], "olhos_fora": [], "nao_detectado": []}
        for (seq, q), ols in porq.items():
            img = cv2.imread(str(ck / "quadros" / seq / f"{q:08d}.jpg"))
            if letterbox:  # proporção mantida: 800×600 → 640×480, completado até 640×640
                esc = 640 / max(img.shape[:2])
                x = np.zeros((640, 640, 3), np.uint8)
                r = cv2.resize(img, (round(img.shape[1] * esc), round(img.shape[0] * esc)))
                x[:r.shape[0], :r.shape[1]] = r
                caixas, _, pontos, _ = det.detectar(x)
                caixas = np.asarray(caixas, float).copy(); pontos = np.asarray(pontos, float) / esc
                if len(caixas):
                    caixas[:, :4] /= esc
            else:
                caixas, _, pontos, _ = det.detectar(img)
            for ol in ols:
                e, d = np.array(ol.esq, float), np.array(ol.dir, float)
                io = float(np.linalg.norm(d - e))
                erro = min((max(np.linalg.norm(p[0] - e), np.linalg.norm(p[1] - d)) / io for p in pontos), default=np.inf)
                dentro = any(c[0] <= min(e[0], d[0]) and max(e[0], d[0]) <= c[2] and c[1] <= min(e[1], d[1]) and max(e[1], d[1]) <= c[3]
                             for c in np.asarray(caixas).reshape(-1, np.asarray(caixas).shape[-1] if len(caixas) else 4))
                g = "achado" if erro <= 0.25 else ("olhos_fora" if dentro else "nao_detectado")
                grupos[g].append(io)
        n = sum(len(v) for v in grupos.values())
        for g, v in grupos.items():
            linhas.append({"detector": nome, "grupo": g, "rostos": len(v), "fracao": round(len(v) / n, 4),
                           "dist_olhos_px_mediana": round(float(np.median(v)), 1) if v else ""})
            print(linhas[-1], flush=True)
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    with open(a.saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)


if __name__ == "__main__":
    main()
