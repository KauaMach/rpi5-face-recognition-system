#!/usr/bin/env python3
"""Linha de comando do sistema de reconhecimento facial (cadastro, reconhecimento e demonstração).

Exemplos:
  python scripts/sistema.py cadastrar --galeria ~/galeria.npz --id maria --nome "Maria Souza" --dado setor=TI \
      --imagens m1.jpg m2.jpg m3.jpg
  python scripts/sistema.py listar --galeria ~/galeria.npz
  python scripts/sistema.py remover --galeria ~/galeria.npz --id maria
  python scripts/sistema.py reconhecer --galeria ~/galeria.npz --video entrada.mp4 --saida saida/ [--modo vazao]
  python scripts/sistema.py reconhecer --galeria ~/galeria.npz --camera 0 --max-quadros 600 --saida saida/
  python scripts/sistema.py demo --registro saida/ --video entrada.mp4 --saida demo.mp4 [--borrar todos]

A configuração padrão (`configs/sistema.yaml`) é a recomendada pela avaliação. A galeria é um arquivo `.npz` com os
*templates* (dado derivado de rostos: guarde fora do repositório). `reconhecer` grava `eventos.csv`, `caixas.csv` e
`trilhas.csv` na pasta de saída; `demo` desenha a sobreposição a partir desse registro.
"""
import argparse
import sys
from pathlib import Path

import cv2

from frpi.config import RAIZ_REPO
from frpi.sistema import ConfigSistema, Sistema, gravar_csv, gravar_registro
from frpi import vis


def ler_video(caminho, max_quadros=None):
    cap = cv2.VideoCapture(str(caminho))
    quadros = []
    while max_quadros is None or len(quadros) < max_quadros:
        ok, img = cap.read()
        if not ok:
            break
        quadros.append(img)
    cap.release()
    return quadros


def ler_pasta(pasta, max_quadros=None):
    arqs = sorted(p for p in Path(pasta).iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))[:max_quadros]
    return [cv2.imread(str(a)) for a in arqs]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", type=Path, default=RAIZ_REPO / "configs" / "sistema.yaml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cadastrar"); c.add_argument("--galeria", type=Path, required=True); c.add_argument("--id", required=True)
    c.add_argument("--imagens", nargs="+", type=Path, required=True)
    c.add_argument("--nome", help="nome exibido quando a pessoa for reconhecida (padrão: o id)")
    c.add_argument("--dado", action="append", default=[], metavar="CHAVE=VALOR", help="dado extra da pessoa (repetível)")
    li = sub.add_parser("listar"); li.add_argument("--galeria", type=Path, required=True)
    rm = sub.add_parser("remover"); rm.add_argument("--galeria", type=Path, required=True); rm.add_argument("--id", required=True)
    r = sub.add_parser("reconhecer"); r.add_argument("--galeria", type=Path, required=True)
    fonte = r.add_mutually_exclusive_group(required=True)
    fonte.add_argument("--video", type=Path); fonte.add_argument("--quadros", type=Path); fonte.add_argument("--camera", type=int)
    r.add_argument("--modo", choices=["resposta", "vazao"]); r.add_argument("--max-quadros", type=int)
    r.add_argument("--saida", type=Path, required=True)
    d = sub.add_parser("demo"); d.add_argument("--registro", type=Path, required=True)
    fd = d.add_mutually_exclusive_group(required=True)
    fd.add_argument("--video", type=Path); fd.add_argument("--quadros", type=Path)
    d.add_argument("--saida", type=Path, required=True); d.add_argument("--borrar", choices=["todos", "desconhecidos", "nenhum"], default="todos")
    d.add_argument("--fps", type=float, default=30.0)
    a = ap.parse_args()

    cfg = ConfigSistema.de_yaml(a.config) if a.config.exists() else ConfigSistema()
    if a.cmd == "demo":
        caixas, dec = vis.ler_registro(a.registro)
        quadros = ler_video(a.video) if a.video else ler_pasta(a.quadros)
        n = vis.renderizar(enumerate(quadros), caixas, dec, a.saida, fps_video=a.fps, borrar=a.borrar)
        print(f"{a.saida}: {n} quadros")
        return 0
    s = Sistema(cfg)
    if a.cmd != "cadastrar" or a.galeria.exists():
        if a.galeria.exists():
            s.carregar(a.galeria)
    if a.cmd == "cadastrar":
        imgs = [cv2.imread(str(p)) for p in a.imagens]
        dados = dict(x.split("=", 1) for x in a.dado)
        if a.nome:
            dados["nome"] = a.nome
        rel = s.cadastrar(a.id, [im for im in imgs if im is not None], dados or None)
        if not rel.aceito:
            print(f"cadastro recusado: nenhum rosto encontrado em {rel.imagens} imagens", file=sys.stderr)
            return 1
        s.salvar(a.galeria)
        print(f"{a.id}: {rel.usadas} imagens usadas, {rel.falhas} sem rosto; galeria com {len(s)} identidades")
        return 0
    if a.cmd == "listar":
        for i in s.ids:
            d = s.dados(i)
            print(i + (f"\t{d.get('nome', '')}\t" + "; ".join(f"{k}={v}" for k, v in d.items() if k != "nome") if d else ""))
        print(f"{len(s)} identidades", file=sys.stderr)
        return 0
    if a.cmd == "remover":
        if not s.remover(a.id):
            print(f"{a.id} não está na galeria", file=sys.stderr)
            return 1
        s.salvar(a.galeria)
        return 0
    # reconhecer
    if a.camera is not None:
        cap = cv2.VideoCapture(a.camera)
        sessao, eventos, n = s.sessao(), [], 0
        try:
            while a.max_quadros is None or n < a.max_quadros:
                ok, img = cap.read()
                if not ok:
                    break
                for e in sessao.passo(img):
                    eventos.append(e)
                    if e["evento"] in ("decide", "troca"):
                        info = s.dados(e["id"]) if e["id"] != "desconhecido" else {}
                        extra = "; ".join(f"{k}={v}" for k, v in info.items() if k != "nome")
                        print(f"quadro {e['quadro']}: trilha {e['trilha']} → {s.nome(e['id']) if e['id'] != 'desconhecido' else 'desconhecido'}"
                              f" ({e['escore']}){' | ' + extra if extra else ''}", flush=True)
                n += 1
        except KeyboardInterrupt:
            pass
        cap.release()
        gravar_registro(sessao.resultado(), a.saida)
        print(f"{n} quadros; registro em {a.saida}")
        return 0
    quadros = ler_video(a.video, a.max_quadros) if a.video else ler_pasta(a.quadros, a.max_quadros)
    res = s.executar(quadros, modo=a.modo)
    gravar_registro(res, a.saida)
    dec = sum(1 for e in res["eventos"] if e["evento"] == "decide")
    print(f"{len(quadros)} quadros, {dec} trilhas decididas; registro em {a.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
