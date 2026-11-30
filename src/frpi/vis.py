"""Sobreposição visual do sistema, desenhada **depois** da execução, a partir do registro (eventos e caixas).

Desenhar durante a medição mudaria o tempo, e no modo "vazão" a decisão chega com atraso; por isso o desenho usa o
registro gravado pela execução (no Pi) e os quadros originais (no notebook). Em cada quadro, cada trilha aparece com
a última decisão tomada até aquele quadro: caixa verde (pessoa cadastrada) ou vermelha (desconhecido), cinza antes
da primeira decisão, com o número da trilha e o escore. `borrar` anonimiza os rostos: "todos", "desconhecidos" ou
"nenhum" (padrão "todos" para material publicado).
"""
from __future__ import annotations

import csv
from pathlib import Path

import cv2
import numpy as np

VERDE, VERMELHO, CINZA, BRANCO, PRETO = (40, 170, 40), (40, 40, 220), (150, 150, 150), (255, 255, 255), (0, 0, 0)


def ler_registro(pasta) -> tuple[dict, dict]:
    """(caixas por quadro: q → [(trilha, x1, y1, x2, y2)], decisões por trilha: tid → [(q, id, escore)]) da volta 1."""
    pasta = Path(pasta)
    caixas: dict[int, list] = {}
    with open(pasta / "caixas.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["volta"] == "1":
                caixas.setdefault(int(r["quadro"]), []).append((int(r["trilha"]), *(float(r[k]) for k in ("x1", "y1", "x2", "y2"))))
    dec: dict[int, list] = {}
    with open(pasta / "eventos.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["volta"] == "1" and r["evento"] in ("decide", "reconfere", "troca"):
                dec.setdefault(int(r["trilha"]), []).append((int(r["quadro"]), r["id"], float(r["escore"])))
    for v in dec.values():
        v.sort()
    nomes = ler_pessoas(pasta)
    if nomes:
        dec = {t: [(q, nomes.get(i, i), e) for q, i, e in v] for t, v in dec.items()}
    return caixas, dec


def ler_pessoas(pasta) -> dict:
    """id → nome, de `pessoas.csv` (se existir)."""
    arq = Path(pasta) / "pessoas.csv"
    if not arq.exists():
        return {}
    with open(arq, encoding="utf-8") as f:
        return {r["id"]: r["nome"] for r in csv.DictReader(f) if r["nome"] and r["nome"] != r["id"]}


def decisao_em(dec: dict, tid: int, q: int):
    """Última decisão da trilha até o quadro q (ou None)."""
    ult = None
    for qd, ident, esc in dec.get(tid, []):
        if qd > q:
            break
        ult = (ident, esc)
    return ult


def anonimizar(img: np.ndarray, x1, y1, x2, y2, margem: float = 0.15) -> None:
    """Mosaico sobre o rosto (com margem), no lugar."""
    h, w = img.shape[:2]
    mx, my = (x2 - x1) * margem, (y2 - y1) * margem
    a, b = max(0, int(x1 - mx)), max(0, int(y1 - my))
    c, d = min(w, int(x2 + mx)), min(h, int(y2 + my))
    if c - a < 2 or d - b < 2:
        return
    roi = img[b:d, a:c]
    peq = cv2.resize(roi, (max(1, (c - a) // 12), max(1, (d - b) // 12)), interpolation=cv2.INTER_LINEAR)
    img[b:d, a:c] = cv2.resize(peq, (c - a, d - b), interpolation=cv2.INTER_NEAREST)


def _rotulo(img, texto, x, y, cor):
    fonte, esc, esp = cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
    (tw, th), base = cv2.getTextSize(texto, fonte, esc, esp)
    y0 = max(th + 4, int(y))
    x = max(0, min(int(x), img.shape[1] - tw - 5))  # o rótulo inteiro fica dentro do quadro
    cv2.rectangle(img, (int(x), y0 - th - 4), (int(x) + tw + 4, y0 + base - 2), cor, -1)
    cv2.putText(img, texto, (int(x) + 2, y0 - 2), fonte, esc, BRANCO, esp, cv2.LINE_AA)


def nome_exibicao(ident: str) -> str:
    if ident == "desconhecido":
        return "desconhecido"
    return f"pessoa {ident[3:]}" if ident.startswith("ck_") else ident


def desenhar(img: np.ndarray, q: int, caixas: dict, dec: dict, borrar: str = "todos", painel: str | None = None) -> np.ndarray:
    out = img.copy()
    itens = caixas.get(q, [])
    for tid, x1, y1, x2, y2 in itens:
        d = decisao_em(dec, tid, q)
        conhecido = d is not None and d[0] != "desconhecido"
        if borrar == "todos" or (borrar == "desconhecidos" and not conhecido):
            anonimizar(out, x1, y1, x2, y2)
    for tid, x1, y1, x2, y2 in itens:
        d = decisao_em(dec, tid, q)
        cor = CINZA if d is None else (VERMELHO if d[0] == "desconhecido" else VERDE)
        cv2.rectangle(out, (int(x1), int(y1)), (int(x2), int(y2)), cor, 2)
        texto = f"#{tid}: aguardando" if d is None else f"#{tid}: {nome_exibicao(d[0])} ({d[1]:.2f})".replace(".", ",")
        _rotulo(out, texto, x1, y1 - 2, cor)
    if painel:
        _rotulo(out, painel, 6, 22, PRETO)
    return out


def tempos_por_quadro(arq_brutos) -> dict[int, dict]:
    """Do CSV de tempos de uma passada (uma linha por etapa e iteração): it → {etapa: ms}."""
    import gzip
    abrir = gzip.open if str(arq_brutos).endswith(".gz") else open
    t: dict[int, dict] = {}
    with abrir(arq_brutos, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t.setdefault(int(r["iter"]), {})[r["etapa"]] = int(r["ns"]) / 1e6
    return t


def renderizar(quadros, caixas: dict, dec: dict, saida, fps_video: float = 30.0, borrar: str = "todos",
               tempos: dict | None = None, fps_medido: float | None = None, quadros_png: dict | None = None) -> int:
    """Escreve o vídeo (mp4v) com a sobreposição; `quadros` é um iterável de (q, imagem). `quadros_png`: q → caminho
    de PNG a gravar também. Devolve o número de quadros escritos."""
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    vw, n = None, 0
    for q, img in quadros:
        painel = None
        if tempos and q in tempos:
            t = tempos[q]
            det = sum(t.get(k, 0) for k in ("det_pre", "det_inf", "det_pos"))
            ext = sum(t.get(k, 0) for k in ("ext_pre", "ext_inf", "ext_pos"))
            painel = f"Pi 5{f' | {fps_medido:.1f} FPS' if fps_medido else ''} | quadro {t.get('quadro', 0):.0f} ms | det {det:.0f} ms | ext {ext:.0f} ms"
        out = desenhar(img, q, caixas, dec, borrar, painel)
        if vw is None:
            h, w = out.shape[:2]
            vw = cv2.VideoWriter(str(saida), cv2.VideoWriter_fourcc(*"mp4v"), fps_video, (w, h))
        vw.write(out)
        n += 1
        if quadros_png and q in quadros_png:
            cv2.imwrite(str(quadros_png[q]), out)
    if vw is not None:
        vw.release()
    return n
