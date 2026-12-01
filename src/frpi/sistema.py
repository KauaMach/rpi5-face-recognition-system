"""Sistema de reconhecimento facial 1:N em conjunto aberto no Raspberry Pi 5: cadastro, reconhecimento em vídeo e
registro de eventos.

O sistema usa as peças do benchmark, sem reescrever nenhuma: detector e extrator (`bench.fabrica`), alinhamento
(`align`), *template* e busca (`gallery`), rastreador com extração periódica (`track`) e o laço de vídeo com os modos
sequencial e paralelo (`pipeline.video`). A configuração padrão é a recomendada pela avaliação (D41):

- detector SCRFD-500M INT8 no NCNN, entrada 480×384 no reconhecimento (O1) e 640×640 no cadastro;
- extrator MBF FP32 no ONNX Runtime; *template* = média renormalizada de até 5 *embeddings*;
- rastreamento por IoU com extração no nascimento da trilha e a cada K = 15 quadros (O2);
- busca exaustiva por cosseno e limiar τ = 0,381786;
- modo "resposta" (sequencial, O1+O2) ou "vazão" (detecção e extração em processos separados, 3:1; O3).

Eventos por trilha: `nasce` (primeiro quadro), `decide` (primeira decisão), `reconfere` (nova extração, mesma
identidade), `troca` (nova extração, identidade diferente) e `morre` (último quadro em que a trilha foi vista).
"""
from __future__ import annotations

import csv
import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import yaml

from frpi.align import alinhar
from frpi.gallery import DESCONHECIDO, Galeria, template
from frpi.pipeline import video

FORMATO_GALERIA = 1
MODOS = ("resposta", "vazao")


@dataclass
class ConfigSistema:
    detector: str = "scrfd500m"
    motor_det: str = "ncnn"
    prec_det: str = "int8"
    entrada: tuple = (480, 384)
    entrada_cadastro: tuple = (640, 640)
    extrator: str = "mbf"
    motor_ext: str = "ort"
    prec_ext: str = "fp32"
    threads: int = 4
    K: int = 15
    tau: float = 0.381786
    modo: str = "resposta"
    nucleos_det: int = 3
    spinning: int = 1
    k_max: int = 5

    @classmethod
    def de_yaml(cls, caminho) -> "ConfigSistema":
        d = yaml.safe_load(Path(caminho).read_text(encoding="utf-8")) or {}
        for k in ("entrada", "entrada_cadastro"):
            if k in d:
                d[k] = tuple(d[k])
        cfg = cls(**d)
        cfg.validar()
        return cfg

    def validar(self):
        if self.modo not in MODOS:
            raise ValueError(f"modo deve ser um de {MODOS}, não {self.modo!r}")
        if not 1 <= self.nucleos_det <= 3:
            raise ValueError("nucleos_det deve ficar entre 1 e 3 (o Pi 5 tem 4 núcleos)")
        if self.K < 1 or self.k_max < 1:
            raise ValueError("K e k_max devem ser ≥ 1")


def _fabrica(modelo, motor, precisao, threads, entrada=None, spinning=1):
    from frpi.bench import fabrica
    if entrada is None:
        return fabrica.criar(modelo, motor, precisao, threads, spinning=spinning)
    return fabrica.criar(modelo, motor, precisao, threads, entrada=entrada, spinning=spinning)


def maior_rosto(caixas: np.ndarray) -> int:
    """Índice da caixa de maior área (o rosto do cadastro, quando a imagem tem mais de um)."""
    c = np.asarray(caixas, dtype=np.float64).reshape(-1, 4)
    return int(np.argmax((c[:, 2] - c[:, 0]) * (c[:, 3] - c[:, 1])))


@dataclass
class RelatorioCadastro:
    id: str
    imagens: int
    usadas: int
    falhas: int
    aceito: bool
    tempos: list = field(default_factory=list)  # por imagem: det_pre, det_inf, det_pos, alinh, ext_pre, ext_inf, ext_pos (ns)
    caixas: list = field(default_factory=list)  # por imagem usada: (índice da imagem, x1, y1, x2, y2, n_rostos)
    pontos: list = field(default_factory=list)  # por imagem usada: 5 pontos (10 valores)
    t_template_ns: int = 0


class Sistema:
    """Galeria + modelos + execução. `criar_detector` e `criar_extrator` permitem trocar a fábrica (testes)."""

    def __init__(self, cfg: ConfigSistema | None = None, criar_detector=None, criar_extrator=None):
        self.cfg = cfg or ConfigSistema()
        self.cfg.validar()
        self._criar_det = criar_detector or (lambda threads, entrada: _fabrica(self.cfg.detector, self.cfg.motor_det, self.cfg.prec_det, threads, entrada, self.cfg.spinning))
        self._criar_ext = criar_extrator or (lambda threads: _fabrica(self.cfg.extrator, self.cfg.motor_ext, self.cfg.prec_ext, threads, None, self.cfg.spinning))
        self._templates: dict[str, np.ndarray] = {}
        self._k: dict[str, int] = {}
        self._dados: dict[str, dict] = {}
        self._det_cadastro = None
        self._ext_cadastro = None

    # ---------- galeria ----------
    @property
    def ids(self) -> list[str]:
        return list(self._templates)

    def __len__(self) -> int:
        return len(self._templates)

    def matriz(self) -> tuple[np.ndarray, list[str]]:
        ids = self.ids
        if not ids:
            return np.zeros((0, 512), np.float32), []
        return np.stack([self._templates[i] for i in ids]).astype(np.float32), ids

    def galeria(self) -> Galeria:
        T, ids = self.matriz()
        return Galeria(T, ids)

    def definir(self, ident: str, tmpl: np.ndarray, k: int = 0, dados: dict | None = None):
        t = np.asarray(tmpl, np.float32)
        self._templates[str(ident)] = t / np.linalg.norm(t)
        self._k[str(ident)] = int(k)
        if dados:
            self._dados[str(ident)] = {str(a): str(b) for a, b in dados.items()}

    def dados(self, ident: str) -> dict:
        """Dados cadastrados da pessoa (ex.: nome); vazio se não houver."""
        return dict(self._dados.get(str(ident), {}))

    def nome(self, ident: str) -> str:
        """Nome para exibir: o campo `nome` dos dados ou o próprio identificador."""
        return self._dados.get(str(ident), {}).get("nome", str(ident))

    def remover(self, ident: str) -> bool:
        self._k.pop(str(ident), None)
        self._dados.pop(str(ident), None)
        return self._templates.pop(str(ident), None) is not None

    def salvar(self, caminho):
        T, ids = self.matriz()
        caminho = Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        np.savez(caminho, templates=T, ids=np.array(ids), k=np.array([self._k.get(i, 0) for i in ids], np.int32),
                 formato=np.array(FORMATO_GALERIA), extrator=np.array(f"{self.cfg.extrator}_{self.cfg.motor_ext}_{self.cfg.prec_ext}"),
                 dados=np.array(json.dumps({i: self._dados[i] for i in ids if i in self._dados}, ensure_ascii=False)))

    def carregar(self, caminho):
        """Carrega uma galeria `.npz` (do sistema ou do benchmark: `templates` e `ids`; `k` é opcional)."""
        z = np.load(caminho)
        ks = z["k"].tolist() if "k" in z.files else [0] * len(z["ids"])
        dados = json.loads(str(z["dados"])) if "dados" in z.files else {}
        self._templates, self._k, self._dados = {}, {}, {}
        for t, i, k in zip(z["templates"], z["ids"].tolist(), ks):
            self.definir(str(i), t, k, dados.get(str(i)))
        return self

    # ---------- cadastro ----------
    def _modelos_cadastro(self):
        if self._det_cadastro is None:
            self._det_cadastro = self._criar_det(self.cfg.threads, tuple(self.cfg.entrada_cadastro))
            self._ext_cadastro = self._criar_ext(self.cfg.threads)
        return self._det_cadastro, self._ext_cadastro

    def cadastrar(self, ident: str, imagens: list[np.ndarray], dados: dict | None = None) -> RelatorioCadastro:
        """Detecta o maior rosto de cada imagem (até `k_max` imagens usadas), alinha, extrai e grava o *template*.

        Imagem sem rosto conta como falha e é pulada. Sem nenhum *embedding*, o cadastro é recusado e a galeria não
        muda. Um id que já existe é substituído. `dados` (ex.: {"nome": "Maria"}) ficam guardados com o *template*.
        """
        det, ext = self._modelos_cadastro()
        rel = RelatorioCadastro(id=str(ident), imagens=len(imagens), usadas=0, falhas=0, aceito=False)
        embs = []
        for n, img in enumerate(imagens):
            if len(embs) >= self.cfg.k_max:
                break
            caixas, _, pontos, tempos = det.detectar(img)
            t = dict(tempos)
            if len(caixas) == 0:
                rel.falhas += 1
                rel.tempos.append({**t, "alinh": 0, "ext_pre": 0, "ext_inf": 0, "ext_pos": 0, "ok": False})
                continue
            j = maior_rosto(caixas)
            a0 = time.perf_counter_ns()
            rec = alinhar(img, pontos[j])
            t["alinh"] = time.perf_counter_ns() - a0
            e, te = ext.extrair(rec)
            t.update(te)
            t["ok"] = True
            embs.append(e)
            rel.tempos.append(t)
            rel.caixas.append((n, *(float(v) for v in caixas[j][:4]), len(caixas)))
            rel.pontos.append([float(v) for v in np.asarray(pontos[j]).reshape(-1)])
        if embs:
            t0 = time.perf_counter_ns()
            tmpl = template(np.stack(embs))
            rel.t_template_ns = time.perf_counter_ns() - t0
            self.definir(ident, tmpl, len(embs), dados)
            rel.usadas, rel.aceito = len(embs), True
        return rel

    # ---------- reconhecimento ----------
    def executar(self, quadros: list[np.ndarray], modo: str | None = None, *, nums=None, gts=None, W: int = 0,
                 duracao_s: float = 0.0, max_quadros: int | None = None, cria_escritor=None, ritmo_hz: float = 0.0) -> dict:
        """Roda o reconhecimento sobre `quadros` (BGR) e devolve decisões, eventos e caixas por quadro.

        Por padrão, uma passada (W = 0, todos os quadros). Com `duracao_s` > 0 e `max_quadros=None`, repete os quadros
        em laço até completar a janela (medição de tempo, como no E5). `gts` só serve à avaliação (T2a); o sistema não
        usa anotações para decidir. `ritmo_hz` > 0 processa no ritmo de uma câmera (ver `video.rodar`).
        """
        modo = modo or self.cfg.modo
        if modo not in MODOS:
            raise ValueError(f"modo deve ser um de {MODOS}")
        if not len(self):
            raise ValueError("galeria vazia: cadastre alguém ou carregue uma galeria antes de reconhecer")
        paralelo = modo == "vazao"
        nd = self.cfg.nucleos_det
        thr_det, thr_ext = (nd, 4 - nd) if paralelo else (self.cfg.threads, self.cfg.threads)
        T, ids = self.matriz()
        entrada = tuple(self.cfg.entrada)

        def cria_det():
            return self._criar_det(thr_det, entrada)

        def cria_dec():
            return video.Decisor(self._criar_ext(thr_ext), Galeria(T, ids), self.cfg.tau)

        nums = list(nums) if nums is not None else list(range(len(quadros)))
        if max_quadros is None and duracao_s <= 0:
            max_quadros = len(quadros)
        r = video.rodar(cria_det, cria_dec, cria_escritor or _SemEscrita, quadros, gts, nums, duracao_s, W, self.cfg.K,
                        paralelo=paralelo, nucleos_det=list(range(nd)) if paralelo else None,
                        nucleos_ext=list(range(nd, 4)) if paralelo else None, max_quadros=max_quadros, registrar=True,
                        ritmo_hz=ritmo_hz)
        r["eventos"] = eventos(r["caixas"], r["historico"], ids)
        r["ids"] = ids
        r["pessoas"] = {i: self._dados[i] for i in ids if i in self._dados}
        r["modo"] = modo
        return r

    def sessao(self) -> "Sessao":
        """Reconhecimento quadro a quadro (modo "resposta"), para câmera ao vivo."""
        return Sessao(self)


class _SemEscrita:
    def linha(self, it, tempos):
        pass

    def fechar(self):
        pass


class Sessao:
    """Processamento sequencial, um quadro por vez: `passo(img)` devolve os eventos novos daquele quadro."""

    def __init__(self, sistema: Sistema):
        s = sistema
        T, ids = s.matriz()
        self.ids = ids
        self.lado = video.Detectando(s._criar_det(s.cfg.threads, tuple(s.cfg.entrada)), s.cfg.K, registrar=True)
        self.dec = video.Decisor(s._criar_ext(s.cfg.threads), Galeria(T, ids), s.cfg.tau)
        self.q = 0
        self._vistas: dict[int, int] = {}
        self._ultima: dict[int, int] = {}
        self._todas: list[tuple] = []
        self._dados = {i: s._dados[i] for i in ids if i in s._dados}

    def passo(self, img: np.ndarray) -> list[dict]:
        self.lado.caixas = []
        _, recortes, _ = self.lado.processar(self.q, img, None, False)
        self.dec.processar(1, recortes, self.q)
        self.caixas = list(self.lado.caixas)
        self._todas.extend(self.caixas)
        novos = []
        for _, q, tid, *_ in self.caixas:
            if tid not in self._vistas:
                novos.append({"quadro": q, "trilha": tid, "evento": "nasce", "id": "", "escore": ""})
            self._vistas[tid] = q
        for tid, _ in recortes:
            q, ident, esc, _ = self.dec.historico[(1, tid)][-1]
            nome = _nome(ident, self.ids)
            anterior = self._ultima.get(tid)
            ev = "decide" if anterior is None else ("reconfere" if anterior == ident else "troca")
            self._ultima[tid] = ident
            novos.append({"quadro": q, "trilha": tid, "evento": ev, "id": nome, "escore": round(esc, 6)})
        self.q += 1
        return novos

    def resultado(self) -> dict:
        """Registro da sessão no mesmo formato de `Sistema.executar` (para `gravar_registro`)."""
        return {"ids": self.ids, "caixas": list(self._todas), "historico": dict(self.dec.historico),
                "eventos": eventos(self._todas, self.dec.historico, self.ids), "pessoas": dict(self._dados)}


def _nome(ident: int, ids: list[str]) -> str:
    return "desconhecido" if ident == DESCONHECIDO else ids[ident]


def eventos(caixas: list[tuple], historico: dict, ids: list[str]) -> list[dict]:
    """Eventos por trilha, a partir das caixas por quadro e do histórico de decisões (ordenados por quadro)."""
    vistas: dict[tuple[int, int], list[int]] = {}
    for volta, q, tid, *_ in caixas:
        vistas.setdefault((volta, tid), []).append(q)
    ordem = {"nasce": 0, "decide": 1, "reconfere": 2, "troca": 3, "morre": 4}
    ev = []
    for (volta, tid), qs in vistas.items():
        ev.append({"volta": volta, "quadro": min(qs), "trilha": tid, "evento": "nasce", "id": "", "escore": "", "t_ns": ""})
        ev.append({"volta": volta, "quadro": max(qs), "trilha": tid, "evento": "morre", "id": "", "escore": "", "t_ns": ""})
    for (volta, tid), hist in historico.items():
        anterior = None
        for q, ident, esc, t_ns in hist:
            tipo = "decide" if anterior is None else ("reconfere" if ident == anterior else "troca")
            ev.append({"volta": volta, "quadro": q, "trilha": tid, "evento": tipo, "id": _nome(ident, ids),
                       "escore": round(float(esc), 6), "t_ns": t_ns})
            anterior = ident
    ev.sort(key=lambda e: (e["volta"], e["quadro"], e["trilha"], ordem[e["evento"]]))
    return ev


def resumo_trilhas(r: dict) -> list[dict]:
    """Uma linha por trilha da 1ª volta: nascimento, último quadro, decisões, trocas, decisão final e quadros até a
    primeira decisão e até a decisão final (a partir da qual a identidade não muda mais)."""
    ids = r["ids"]
    vistas: dict[int, list[int]] = {}
    for volta, q, tid, *_ in r["caixas"]:
        if volta == 1:
            vistas.setdefault(tid, []).append(q)
    linhas = []
    for tid, qs in sorted(vistas.items()):
        hist = r["historico"].get((1, tid), [])
        nasc = min(qs)
        if hist:
            finais = [h[1] for h in hist]
            trocas = sum(1 for a, b in zip(finais, finais[1:]) if a != b)
            k = len(hist) - 1
            while k > 0 and hist[k - 1][1] == hist[-1][1]:
                k -= 1
            linhas.append({"trilha": tid, "nascimento": nasc, "ultimo": max(qs), "quadros": len(qs), "decisoes": len(hist),
                           "trocas": trocas, "decisao": _nome(hist[-1][1], ids), "escore": round(hist[-1][2], 6),
                           "quadros_ate_1a": hist[0][0] - nasc, "quadros_ate_final": hist[k][0] - nasc})
        else:
            linhas.append({"trilha": tid, "nascimento": nasc, "ultimo": max(qs), "quadros": len(qs), "decisoes": 0,
                           "trocas": 0, "decisao": "sem_extracao", "escore": "", "quadros_ate_1a": "", "quadros_ate_final": ""})
    return linhas


def gravar_csv(linhas: list[dict], caminho, campos: list[str] | None = None):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    campos = campos or (list(linhas[0]) if linhas else [])
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(linhas)


def gravar_registro(r: dict, pasta) -> None:
    """Grava `eventos.csv`, `caixas.csv`, `trilhas.csv` e `pessoas.csv` (nome e dados de quem foi identificado) de uma
    execução, sem imagens."""
    pasta = Path(pasta)
    gravar_csv(r["eventos"], pasta / "eventos.csv", ["volta", "quadro", "trilha", "evento", "id", "escore", "t_ns"])
    gravar_csv([dict(zip(("volta", "quadro", "trilha", "x1", "y1", "x2", "y2"), (c[0], c[1], c[2], *(round(v, 1) for v in c[3:]))))
                for c in r["caixas"]], pasta / "caixas.csv", ["volta", "quadro", "trilha", "x1", "y1", "x2", "y2"])
    gravar_csv(resumo_trilhas(r), pasta / "trilhas.csv")
    vistos = sorted({e["id"] for e in r["eventos"] if e["id"] not in ("", "desconhecido")})
    pessoas = r.get("pessoas", {})
    gravar_csv([{"id": i, "nome": pessoas.get(i, {}).get("nome", i), "dados": json.dumps(pessoas.get(i, {}), ensure_ascii=False)}
                for i in vistos], pasta / "pessoas.csv", ["id", "nome", "dados"])


def config_dict(cfg: ConfigSistema) -> dict:
    d = asdict(cfg)
    d["entrada"], d["entrada_cadastro"] = list(cfg.entrada), list(cfg.entrada_cadastro)
    return d
