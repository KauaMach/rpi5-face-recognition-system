#!/usr/bin/env python3
"""T10 (D56): o sistema com a câmera CSI do Pi 5 (IMX219) filmando um monitor que toca um vídeo do ChokePoint.

Uso (no Pi):
  PYTHONPATH=src python scripts/t10_camera.py --preview ~/t10_preview.jpg     # um quadro com as caixas (enquadramento)
  PYTHONPATH=src python scripts/t10_camera.py --saida results/T10_<data>      # 5 execuções de 70 s (PROTOCOLO §13)

A câmera é lida pelo `rpicam-vid` (YUV420, 640×480, 30 quadros/s, modo do sensor 1640×1232, campo inteiro) por pipe,
sem `sudo` nem Picamera2. Cada quadro passa pela sessão quadro a quadro do sistema (modo "resposta", o da câmera ao
vivo). Por quadro, grava o tempo de leitura (inclui a espera pelo próximo quadro da câmera), de conversão para BGR e de
processamento (detecção, rastreio, extração, busca e decisão). O `rpicam-vid` grava o carimbo de tempo de cada quadro do
sensor (`--save-pts`), que mostra quadros perdidos. Telemetria a 1 Hz (`frpi.telemetry.sysmon`), registro completo de
cada execução (`registro/<run>/`) e manifesto. Antes de cada execução, espera o SoC cair a T₀ e lê os bits de
throttling antes e depois. O acerto não é medido aqui (a câmera filma uma tela); só o desempenho com a câmera real.
"""
import argparse
import csv
import datetime as dt
import gzip
import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

from frpi.config import RAIZ_REPO
from frpi.manifest import git_commit
from frpi.sistema import ConfigSistema, Sistema, config_dict, gravar_registro
from frpi.telemetry import vcgencmd as vc


def agora():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds")


def abrir_camera(w, h, fps, pts=None):
    cmd = ["rpicam-vid", "-t", "0", "-n", "--codec", "yuv420", "--width", str(w), "--height", str(h),
           "--framerate", str(fps), "--mode", "1640:1232", "--flush", "-o", "-"]
    if pts:
        cmd[1:1] = ["--save-pts", str(pts)]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0), cmd


def ler_quadro(proc, w, h):
    n = w * h * 3 // 2
    buf = bytearray(n)
    vista, lido = memoryview(buf), 0
    while lido < n:
        k = proc.stdout.readinto(vista[lido:])
        if not k:
            return None
        lido += k
    return np.frombuffer(buf, np.uint8).reshape(h * 3 // 2, w)


def preview(a, s):
    proc, _ = abrir_camera(a.largura, a.altura, a.fps)
    sess, img, melhor, caixas = s.sessao(), None, -1, []
    try:
        for _ in range(300):  # 10 s: guarda o quadro com mais rostos detectados
            yuv = ler_quadro(proc, a.largura, a.altura)
            if yuv is None:
                break
            q = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)
            sess.passo(q)
            if len(sess.caixas) > melhor:
                melhor, img, caixas = len(sess.caixas), q.copy(), list(sess.caixas)
    finally:
        proc.terminate(); proc.wait()
    if img is None:
        print("a câmera não entregou quadros", file=sys.stderr)
        return 1
    for _, _, tid, x1, y1, x2, y2 in caixas:
        cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 200, 0), 2)
        cv2.putText(img, f"#{tid}", (int(x1), max(12, int(y1) - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 0), 1)
    cv2.imwrite(str(Path(a.preview).expanduser()), img)
    print(f"preview: até {melhor} rostos detectados num quadro em 10 s; {a.preview}")
    return 0


def executar(a, s, cfg):
    saida = a.saida
    for sub in ("brutos", "manifest", "registro", "pts"):
        (saida / sub).mkdir(parents=True, exist_ok=True)
    sysmon = subprocess.Popen([sys.executable, "-m", "frpi.telemetry.sysmon", "--saida", str(saida / f"sysmon_{int(time.time())}.csv")])
    ex_arq = saida / "execucoes.csv"
    novo = not ex_arq.exists()
    fe = open(ex_arq, "a", newline="", encoding="utf-8")
    we = csv.DictWriter(fe, fieldnames=["run_id", "inicio_utc", "fim_utc", "temp_inicio_c", "throttled_antes", "throttled_depois",
                                        "quadros", "duracao_s", "valida", "motivo"])
    if novo:
        we.writeheader()
    try:
        for rep in range(1, a.repeticoes + 1):
            run = f"camera_resposta_r{rep:02d}"
            t_ini = time.time(); t0 = vc.ler_temp_c()
            while t0 > a.T0 and time.time() - t_ini < 300:
                time.sleep(2); t0 = vc.ler_temp_c()
            antes = vc.ler_throttled(); ini = agora()
            sess = s.sessao()
            proc, cmd = abrir_camera(a.largura, a.altura, a.fps, saida / "pts" / f"{run}.txt")
            linhas, it, medindo, t_med0 = [], 0, False, None
            try:
                while True:
                    c0 = time.perf_counter_ns()
                    yuv = ler_quadro(proc, a.largura, a.altura)
                    c1 = time.perf_counter_ns()
                    if yuv is None:
                        break
                    img = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR_I420)
                    c2 = time.perf_counter_ns()
                    sess.passo(img)
                    c3 = time.perf_counter_ns()
                    if not medindo and it >= a.W:
                        medindo, t_med0 = True, time.perf_counter()
                    if medindo:
                        linhas.append((it, c1 - c0, c2 - c1, c3 - c2, c3 - c1, time.time()))
                        if time.perf_counter() - t_med0 >= a.duracao:
                            break
                    it += 1
            finally:
                proc.terminate(); proc.wait()
            dur = time.perf_counter() - t_med0 if t_med0 else 0.0
            depois = vc.ler_throttled()
            novos = (depois & ~antes) & vc.MASCARA_OCORREU
            motivos = [m for m, c in (("throttling", depois & vc.MASCARA_ATUAL or novos), ("temp_inicial_acima_de_T0", t0 > a.T0),
                                      ("sem_quadros", not linhas)) if c]
            with gzip.open(saida / "brutos" / f"{run}.csv.gz", "wt", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(["iter", "leitura_ns", "conversao_ns", "processamento_ns", "quadro_ns", "timestamp"])
                w.writerows(linhas)
            r = sess.resultado()
            gravar_registro(r, saida / "registro" / run)
            (saida / "manifest" / f"{run}.json").write_text(json.dumps({
                "git_commit": git_commit(), "run_id": run, "inicio_utc": ini, "fim_utc": agora(), "camera": "IMX219 (CSI)",
                "comando_camera": " ".join(cmd), "sistema": config_dict(cfg), "galeria": str(a.galeria),
                "observacoes": {"quadros_medidos": len(linhas), "duracao_medida_s": dur, "W": a.W}}, ensure_ascii=False, indent=1), encoding="utf-8")
            we.writerow({"run_id": run, "inicio_utc": ini, "fim_utc": agora(), "temp_inicio_c": f"{t0:.2f}", "throttled_antes": hex(antes),
                         "throttled_depois": hex(depois), "quadros": len(linhas), "duracao_s": f"{dur:.2f}", "valida": not motivos,
                         "motivo": ";".join(motivos)})
            fe.flush()
            print(f"{run}: {len(linhas)} quadros em {dur:.1f} s ({len(linhas) / dur if dur else 0:.1f} FPS); válida={not motivos}", flush=True)
    finally:
        fe.close()
        sysmon.terminate(); sysmon.wait()
    (saida / "FIM").touch()
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--preview", help="grava um quadro com as caixas e sai")
    ap.add_argument("--repeticoes", type=int, default=5)
    ap.add_argument("--duracao", type=float, default=70.0)
    ap.add_argument("--W", type=int, default=29)
    ap.add_argument("--T0", type=float, default=63.0)
    ap.add_argument("--largura", type=int, default=640)
    ap.add_argument("--altura", type=int, default=480)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--galeria", type=Path, default=Path("~/tcc-dados/galerias/sistema_mbf_ort_fp32.npz").expanduser())
    a = ap.parse_args()
    cfg = ConfigSistema.de_yaml(RAIZ_REPO / "configs" / "sistema.yaml")
    s = Sistema(cfg).carregar(a.galeria)
    if a.preview:
        return preview(a, s)
    if not a.saida:
        ap.error("--saida ou --preview")
    return executar(a, s, cfg)


if __name__ == "__main__":
    sys.exit(main())
