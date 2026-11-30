"""Execuções dos testes do sistema no Pi (D42), chamadas pelo orquestrador de `frpi.bench.e1` (mesmo protocolo:
T₀, bits de *throttling* antes e depois, sysmon, manifesto, retomada).

- `modelo: cadastro` (T1): monta a galeria completa pelo cadastro do sistema (12 pessoas do ChokePoint + distratores
  do CelebA, 5 imagens cada) e grava tempos por imagem e por pessoa; a repetição 1 grava a galeria do sistema.
- `modelo: sistema` (T2b): o sistema no modo da configuração ("resposta" ou "vazao"), num trecho em laço com janela por
  tempo, no mesmo formato do E4/E5 (brutos, manifest, trilhas), para a `analysis/video.py` ler sem mudança.
- `modelo: demo` (T3): uma passada do modo da configuração numa sequência inteira, gravando o registro (eventos, caixas,
  trilhas) e os tempos por quadro, para o desenho posterior no notebook.
"""
from __future__ import annotations

import csv
import gzip
import json
import resource
import time
from pathlib import Path

import cv2
import numpy as np

from frpi.config import RAIZ_REPO, caminhos
from frpi.csvio import EscritorDesempenho


def _cfg_sistema(cfg: dict):
    from frpi.sistema import ConfigSistema
    s = cfg.get("sistema", {})
    c = ConfigSistema(**{k: (tuple(v) if k in ("entrada", "entrada_cadastro") else v) for k, v in s.items()})
    c.validar()
    return c


def _modelos(C, arqs) -> dict:
    """{caminho: (caminho, SHA-256 registrado)} para o manifesto conferir os modelos (como no E4/E5)."""
    from frpi.bench import fabrica
    shas = fabrica._shas()
    return {str(a): (str(a), shas.get(str(Path(a).relative_to(C["modelos"])), "")) for a in arqs}


def _rss_mb() -> float:
    return (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss + resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss) / 1024


def lista_cadastro(D: Path) -> list[tuple[str, list[Path]]]:
    """(id, imagens) na ordem do cadastro: pessoas do ChokePoint (quadros de `galeria_video_cadastro.csv`) e os
    distratores do CelebA (5 primeiras imagens de cada identidade em `celeba_openset.json`)."""
    sp = RAIZ_REPO / "configs" / "splits"
    ck_cfg = json.loads((sp / "chokepoint.json").read_text())
    o = json.loads((sp / "celeba_openset.json").read_text())
    seq = ck_cfg["sequencia_cadastro"]
    quadros: dict[str, list[Path]] = {}
    with open(RAIZ_REPO / "results" / "galeria_video_cadastro.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["fonte"] == seq:
                quadros.setdefault(r["id"], []).append(D / "chokepoint" / "ex" / "quadros" / seq / f"{int(r['item']):08d}.jpg")
    itens = [(f"ck_{p}", quadros[f"ck_{p}"]) for p in ck_cfg["conhecidas"]]
    raiz_celeba = D / "celeba" / "img_align_celeba"
    k = int(ck_cfg.get("cadastro_k", 5))
    itens += [(f"celeba_{i}", [raiz_celeba / a for a in o["imagens"][str(i)][:k]]) for i in ck_cfg["distratores_celeba"]]
    return itens


def executar_cadastro(cfg: dict, prot: dict, run_id: str, rep: int, saida: Path) -> None:
    from frpi import manifest
    from frpi.bench import fabrica
    from frpi.sistema import Sistema
    C = caminhos()
    D = C["dados"]
    sc = _cfg_sistema(cfg)
    itens = lista_cadastro(D)
    if cfg.get("max_identidades"):
        itens = itens[: int(cfg["max_identidades"])]
    mods = _modelos(C, fabrica.arquivos(sc.detector, sc.motor_det, sc.prec_det, sc.entrada_cadastro)
                    + fabrica.arquivos(sc.extrator, sc.motor_ext, sc.prec_ext))
    man = manifest.coletar(run_id, prot["exp_id"], {"config": cfg, "protocolo": prot, "rep": rep}, mods,
                           splits=[str(RAIZ_REPO / "configs" / "splits" / "chokepoint.json"), str(RAIZ_REPO / "configs" / "splits" / "celeba_openset.json")],
                           condicoes={"cooler": prot.get("cooler", "ativo")}, medicao=prot.get("medicao", True))
    s = Sistema(sc)
    # aquecimento: W cadastros descartados da primeira imagem
    img0 = cv2.imread(str(itens[0][1][0]))
    for _ in range(int(prot.get("W", 29))):
        s.cadastrar("_aquecimento", [img0])
    s.remover("_aquecimento")
    (saida / "cadastro").mkdir(exist_ok=True)
    por_imagem, por_pessoa = [], []
    t_total0 = time.perf_counter_ns()
    t_leitura_total = 0
    for ident, arqs in itens:
        l0 = time.perf_counter_ns()
        imgs = [cv2.imread(str(a)) for a in arqs]
        t_leit = time.perf_counter_ns() - l0
        t_leitura_total += t_leit
        p0 = time.perf_counter_ns()
        rel = s.cadastrar(ident, [im for im in imgs if im is not None])
        t_pessoa = time.perf_counter_ns() - p0
        usadas = {c[0]: c for c in rel.caixas}
        pts = dict(zip([c[0] for c in rel.caixas], rel.pontos))
        for n, t in enumerate(rel.tempos):
            c = usadas.get(n)
            por_imagem.append({"run_id": run_id, "id": ident, "imagem": Path(arqs[n]).name, "ok": t["ok"],
                               **{k: t.get(k, 0) for k in ("det_pre", "det_inf", "det_pos", "alinh", "ext_pre", "ext_inf", "ext_pos")},
                               "n_rostos": c[5] if c else 0, "pontos": " ".join(f"{v:.1f}" for v in pts[n]) if n in pts else ""})
        por_pessoa.append({"run_id": run_id, "id": ident, "imagens": rel.imagens, "usadas": rel.usadas, "falhas": rel.falhas,
                           "aceito": rel.aceito, "t_pessoa_ns": t_pessoa, "t_template_ns": rel.t_template_ns, "t_leitura_ns": t_leit})
    t_total = time.perf_counter_ns() - t_total0
    gal = saida / "cadastro" / f"galeria_{run_id}.npz"
    s.salvar(gal)
    tamanho = gal.stat().st_size
    if rep == 1 and cfg.get("galeria_destino"):
        destino = Path(str(cfg["galeria_destino"]).replace("~", str(Path.home())))
        destino.parent.mkdir(parents=True, exist_ok=True)
        s.salvar(destino)
    gal.unlink()  # a galeria (dado derivado de rostos) não fica na pasta de resultados
    for nome, linhas in (("imagens", por_imagem), ("pessoas", por_pessoa)):
        with gzip.open(saida / "cadastro" / f"{nome}_{run_id}.csv.gz", "wt", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
    man["observacoes"] = {"rss_pico_mb": _rss_mb(), "identidades": len(itens), "cadastradas": len(s),
                         "imagens": len(por_imagem), "falhas_deteccao": sum(1 for x in por_imagem if not x["ok"]),
                         "t_total_s": t_total / 1e9, "t_leitura_total_s": t_leitura_total / 1e9, "tamanho_galeria_bytes": tamanho,
                         "configuracao_sistema": cfg.get("sistema", {})}
    manifest.gravar(man, saida / "manifest")


def _executar_trecho(cfg: dict, prot: dict, run_id: str, rep: int, saida: Path, demo: bool) -> None:
    from frpi import manifest
    from frpi.bench import fabrica
    from frpi.pipeline import video
    from frpi.sistema import Sistema, gravar_registro
    C = caminhos()
    sc = _cfg_sistema(cfg)
    gal_arq = Path(str(cfg["galeria"]).replace("~", str(Path.home())))
    mods = _modelos(C, fabrica.arquivos(sc.detector, sc.motor_det, sc.prec_det, sc.entrada) + fabrica.arquivos(sc.extrator, sc.motor_ext, sc.prec_ext))
    man = manifest.coletar(run_id, prot["exp_id"], {"config": cfg, "protocolo": prot, "rep": rep}, mods,
                           splits=[str(RAIZ_REPO / "configs" / "splits" / "chokepoint.json")],
                           condicoes={"cooler": prot.get("cooler", "ativo")}, medicao=prot.get("medicao", True))
    ck = C["dados"] / "chokepoint" / "ex"
    quadros, gts, nums = video.carregar_trecho(ck, cfg["seq"], cfg.get("n_quadros"))
    passo, ritmo = int(cfg.get("passo", 1)), float(cfg.get("ritmo_hz", 0.0))
    quadros, gts, nums = video.subamostrar(quadros, gts, nums, passo)
    s = Sistema(sc).carregar(gal_arq)
    paralelo = sc.modo == "vazao"
    nd = sc.nucleos_det
    base = {"exp_id": prot["exp_id"], "run_id": run_id, "rep": rep, "modelo": f"{sc.detector}+{sc.extrator}", "extrator": sc.extrator,
            "motor": f"{sc.motor_det}+{sc.motor_ext}", "precisao": f"{sc.prec_det}+{sc.prec_ext}",
            "threads": f"{nd}+{4 - nd}" if paralelo else sc.threads, "entrada": f"{sc.entrada[0]}x{sc.entrada[1]}",
            "n_galeria": len(s), "otimizacoes": cfg.get("otimizacoes", "O1+O2+O3" if paralelo else "O1+O2"), "cooler": prot.get("cooler", "ativo")}
    arq_brutos = saida / "brutos" / f"{run_id}.csv.gz"
    arq_brutos.unlink(missing_ok=True)

    class _Esc:
        def __init__(self):
            self.w = EscritorDesempenho(arq_brutos)

        def linha(self, it, tempos):
            ts = f"{time.time():.6f}"
            for etapa, ns in tempos.items():
                self.w.escrever(**base, iter=it, etapa=etapa, ns=ns, timestamp=ts)

        def fechar(self):
            self.w.fechar()

    if demo:
        r = s.executar(quadros, nums=nums, gts=gts, cria_escritor=_Esc)
    else:
        r = s.executar(quadros, nums=nums, gts=gts, W=int(prot["W"]), duracao_s=float(prot.get("duracao_s", 70)), cria_escritor=_Esc,
                       ritmo_hz=ritmo)
    conhecidas = set(json.loads((RAIZ_REPO / "configs" / "splits" / "chokepoint.json").read_text())["conhecidas"])
    linhas = video.avaliar_trilhas(r["gt_trilha"], r["decisao"], r["ids"], conhecidas)
    (saida / "trilhas").mkdir(exist_ok=True)
    with open(saida / "trilhas" / f"{run_id}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["tid", "quadros", "quadros_com_gt", "pessoa", "conhecida", "decisao", "escore", "acerto"])
        w.writeheader(); w.writerows(linhas)
    if demo:
        gravar_registro(r, saida / "registro" / run_id)
    man["observacoes"] = {"rss_pico_mb": _rss_mb(), "n_quadros_trecho": len(quadros), "quadros_medidos": r["quadros_medidos"],
                         "extracoes_medidas": r["extracoes_medidas"], "rostos_medidos": r["rostos_medidos"],
                         "trilhas_com_decisao": r["trilhas_com_decisao"], "voltas": r["voltas"],
                         "duracao_medida_s": r["duracao_medida_s"], "galeria": str(gal_arq), "tau": sc.tau, "modo": sc.modo,
                         "passo": passo, "ritmo_hz": ritmo,
                         "eventos": len(r["eventos"]), "nums": [int(nums[0]), int(nums[-1])] if demo else None}
    manifest.gravar(man, saida / "manifest")


def executar(cfg: dict, prot: dict, run_id: str, rep: int, saida: Path) -> None:
    if cfg["modelo"] == "cadastro":
        return executar_cadastro(cfg, prot, run_id, rep, saida)
    if cfg["modelo"] == "sistema":
        return _executar_trecho(cfg, prot, run_id, rep, saida, demo=False)
    if cfg["modelo"] == "demo":
        return _executar_trecho(cfg, prot, run_id, rep, saida, demo=True)
    raise ValueError(cfg["modelo"])
