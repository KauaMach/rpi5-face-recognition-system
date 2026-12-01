#!/usr/bin/env python3
"""T3 (D42): desenha a demonstração a partir do registro gravado no Pi (sem reprocessar as decisões).

Uso (notebook): python scripts/t3_render.py --t3 results/T3_<data> --saida ~/tcc-demo [--borrar todos] [--segundos 45]
Lê o registro (`registro/<run>/eventos.csv` e `caixas.csv`), os tempos por quadro (`brutos/<run>.csv.gz`) e o FPS da
passada (manifesto); carrega os mesmos quadros da sequência (`video.carregar_trecho`, mesma ordem) e grava:
- `demo.mp4`: o trecho com mais decisões (janela de `--segundos`), com a sobreposição;
- `quadro_antes_troca.png`, `quadro_depois_troca.png` e `quadro_desconhecido.png` (sem troca: `quadro_conhecido.png`);
- `quadros_demo.png`: os quadros lado a lado (para o texto e os slides).
Vídeo e quadros ficam fora do repositório (têm rostos); o padrão borra todos os rostos.
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from frpi import vis
from frpi.config import caminhos
from frpi.pipeline import video


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--t3", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--borrar", choices=["todos", "desconhecidos", "nenhum"], default="todos")
    ap.add_argument("--segundos", type=float, default=45.0)
    ap.add_argument("--inicio", type=int, help="primeiro quadro do trecho (substitui a janela com mais decisões)")
    ap.add_argument("--fim", type=int, help="quadro final (exclusivo) do trecho, com --inicio")
    ap.add_argument("--nome", default="demo.mp4", help="nome do vídeo de saída")
    a = ap.parse_args()
    saida = Path(str(a.saida).replace("~", str(Path.home())))
    saida.mkdir(parents=True, exist_ok=True)
    run = sorted((a.t3 / "registro").iterdir())[0].name
    man = json.loads((a.t3 / "manifest" / f"{run}.json").read_text())
    cfg, obs = man["configuracao"]["config"], man["observacoes"]
    fps_medido = obs["quadros_medidos"] / obs["duracao_medida_s"]
    caixas, dec = vis.ler_registro(a.t3 / "registro" / run)
    tempos = vis.tempos_por_quadro(a.t3 / "brutos" / f"{run}.csv.gz")
    quadros, _, nums = video.carregar_trecho(caminhos()["dados"] / "chokepoint" / "ex", cfg["seq"], cfg.get("n_quadros"))
    # janela com mais decisões
    n_jan = int(a.segundos * 30)
    marcas = np.zeros(len(quadros))
    for v in dec.values():
        for q, _, _ in v:
            marcas[q] += 1
    soma = np.convolve(marcas, np.ones(n_jan), mode="valid") if len(quadros) > n_jan else np.array([marcas.sum()])
    ini = int(np.argmax(soma))
    fim = min(len(quadros), ini + n_jan)
    if a.inicio is not None:
        ini, fim = a.inicio, min(len(quadros), a.fim or a.inicio + n_jan)
    # quadros de exemplo: uma troca (antes e depois: a decisão é revista enquanto o rosto cresce) e um desconhecido;
    # sem troca, um conhecido no lugar do par
    ev = {"antes_troca": None, "depois_troca": None, "conhecido": None, "desconhecido": None}
    for tid, v in dec.items():
        for k, (q, ident, _) in enumerate(v):
            if ident != "desconhecido" and ev["conhecido"] is None and k >= 1:
                ev["conhecido"] = q + 3
            if ident == "desconhecido" and ev["desconhecido"] is None and len(v) >= 2 and all(x[1] == "desconhecido" for x in v):
                ev["desconhecido"] = q + 3
            if k >= 1 and ident != v[k - 1][1] and ev["antes_troca"] is None:
                ev["antes_troca"], ev["depois_troca"] = q - 1, q + 1
    ordem = ("antes_troca", "depois_troca", "desconhecido") if ev["antes_troca"] is not None else ("conhecido", "desconhecido")
    pngs = {ev[k]: saida / f"quadro_{k}.png" for k in ordem if ev[k] is not None and ev[k] < len(quadros)}
    n = vis.renderizar(((q, quadros[q]) for q in range(ini, fim)), caixas, dec, saida / a.nome, fps_video=30.0,
                       borrar=a.borrar, tempos=tempos, fps_medido=fps_medido)
    for q, arq in pngs.items():
        img = vis.desenhar(quadros[q], q, caixas, dec, a.borrar, None)
        cv2.imwrite(str(arq), img)
    imgs = [cv2.imread(str(saida / f"quadro_{k}.png")) for k in ordem if (saida / f"quadro_{k}.png").exists()]
    if imgs:
        cv2.imwrite(str(saida / "quadros_demo.png"), np.hstack(imgs))
    print(f"{a.nome}: {n} quadros ({ini}–{fim}); exemplos: {ev}; FPS da passada no Pi: {fps_medido:.1f}")


if __name__ == "__main__":
    main()
