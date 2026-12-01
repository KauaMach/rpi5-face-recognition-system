# rpi5-face-recognition-system

**Sistema de reconhecimento facial 1:N em conjunto aberto no Raspberry Pi 5**: cadastro, reconhecimento e rejeição de desconhecidos em vídeo, com registro de eventos, dois modos de execução e medição de tempo, energia estimada e temperatura.

*English summary: an open-set 1:N face recognition system for the Raspberry Pi 5 (CPU only). It enrolls people from up to five images, recognizes and rejects unknown people in video with IoU tracking and periodic re-identification, logs per-track events, and runs in a "response" mode (sequential) or a "throughput" mode (detection and extraction on separate cores). The repository also keeps the benchmark that chose its components (tag `tcc-v2-benchmark`).*

Código do TCC II (Ciência da Computação, UFPI). O texto do TCC é mantido fora deste repositório. A energia é sempre **estimada pelo PMIC** da placa (não mede a corrente total de entrada) e serve para comparar configurações; as medições foram feitas com ambiente a cerca de 35 °C.

## O sistema

| Etapa | Escolha (avaliada no benchmark) |
| --- | --- |
| Detecção | SCRFD-500M INT8 no NCNN; 480×384 no reconhecimento (O1), 640×640 no cadastro |
| Rastreamento | IoU guloso; extração no nascimento da trilha e a cada 15 quadros (O2) |
| Extração | MBF FP32 no ONNX Runtime; *template* = média renormalizada de até 5 imagens |
| Decisão | busca exaustiva por cosseno; τ = 0,381786 (FPIR de 1% com 1.000 identidades) |
| Modos | `resposta` (sequencial) e `vazao` (detecção e extração em processos separados, 3:1; O3) |

```bash
python scripts/sistema.py cadastrar --galeria g.npz --id maria --imagens m1.jpg m2.jpg m3.jpg
python scripts/sistema.py reconhecer --galeria g.npz --video entrada.mp4 --modo vazao --saida registro/
python scripts/sistema.py demo --registro registro/ --video entrada.mp4 --saida demo.mp4 --borrar todos
```

A configuração fica em `configs/sistema.yaml`; o código em `src/frpi/sistema.py` (cadastro, galeria, execução e eventos) e `src/frpi/vis.py` (sobreposição desenhada depois, a partir do registro). Os testes do sistema (T0 a T3) e seus critérios estão em `docs/PROTOCOLO.md`, seção 8.

## Resultados do sistema no Raspberry Pi 5

Galeria de 1.012 pessoas, τ e K fixos, sem ajuste nos testes (regras em `docs/PROTOCOLO.md`, seções 8–10; energia estimada pelo PMIC):

| Teste | Resultado |
| --- | --- |
| Regressão (T0) | 557 trilhas idênticas às da avaliação, campo a campo |
| Cadastro (T1) | 1.012 pessoas em 7,0 min; 79,5 ms por imagem (p50) |
| Vídeo, 69 vídeos do ChokePoint (T4) | 532 de 538 trilhas de cadastrados com o nome certo; 0 nome errado; 0 de 679 desconhecidos aceitos; nome em 0,6 s (mediana) |
| Outra base, VidTIMIT (T6) | 220 de 220 vídeos de cadastrados com o nome certo; 0 de 210 desconhecidos aceitos |
| Tempo e energia, 30 execuções por modo (T5) | "resposta": 49,3 FPS, p95 39,9 ms; "vazão": 53,9 FPS, p95 83,8 ms; cerca de 9–10 J por pessoa |
| Ritmo de câmera (T7) | a 30 quadros/s: mesmas decisões, CPU 78% → 49%, potência estimada 5,57 → 3,55 W; abaixo de 30, o acerto por trilha cai 5–6 p.p. |
| Carga contínua (T8) | 3 × 30 min no modo "vazão": 54,5–55,1 FPS, máx. 74,3 °C, 2.400 MHz, sem *throttling* |
| Sorteios de cadastrados (T9) | 50 sorteios de 12 entre 25 pessoas: nome errado 0 em todos; 0,55% das trilhas de desconhecidos aceitas, todas de um par de pessoas parecidas |

## O benchmark que escolheu os componentes

### O que o benchmark mede

O *pipeline* tem cinco etapas, e cada uma é cronometrada em separado:

```
imagem/quadro → detecção → alinhamento (112×112) → extração (vetor de 512) → busca 1:N → decisão (limiar τ)
```

| ID | O que mede | Saída |
| --- | --- | --- |
| E1 | Latência por modelo × motor × precisão × *threads* (570 execuções) | `results/E1_20261129` |
| E2 | Acurácia 1:1 no LFW e taxa de detecção (CelebA, ChokePoint) | `results/E2_LFW_20261129`, `results/E2det_*.csv` |
| E3 | FNIR a FPIR de 1% e 0,1% em conjunto aberto (CelebA), por grupo | `results/E3pi_20261129` |
| E4, E4i | *Pipeline* completo sem otimizações (vídeo do ChokePoint e imagens) | `results/E4_*`, `results/E4i_*` |
| E5 | Ablação: nenhuma → O1 (resolução reduzida) → O2 (rastreamento) → O3 (núcleos separados) | `results/E5_*` |
| H5 | Custo do filtro por gênero e ponto de equilíbrio | `results/H5_*` |
| E6 | 30 min contínuos com o Active Cooler (estabilidade térmica) | `results/E6_*` |

Resumo dos resultados e vereditos das hipóteses: `docs/HIPOTESES.md`. Limitações: `docs/LIMITACOES.md`. Protocolo congelado antes das medições: `docs/PROTOCOLO.md`.

**Configuração recomendada pela regra do protocolo:** SCRFD-500M em INT8 no NCNN (entrada 480×384) + MBF em FP32 no ONNX Runtime, com rastreamento (extração a cada 15 quadros) e detecção e extração em processos separados (3 e 1 núcleos): 53,6 FPS e 8,7 J estimados por pessoa no vídeo do ChokePoint.

## Estrutura

```
src/frpi/        pacote Python: detecção, alinhamento, extração, galeria e busca, rastreamento,
                 pipelines (sequencial, vídeo e paralelo), runners, avaliação, telemetria e leitores de dados
scripts/         medições no Pi (filas e orquestração), preparação de dados e modelos, quantização,
                 checagens (I1…I11) e utilitários de acesso ao Pi
configs/         um YAML por experimento, SHA-256 dos modelos e splits (só IDs e nomes de arquivo)
data/            índices e somas de verificação das bases; sem dados (ver data/README.md)
analysis/        geração das tabelas e figuras (em cor; versão em preto e branco em figures_cinza/) e verificação dos resultados a partir dos CSV
results/         CSV brutos, manifestos de cada execução e relatórios de teste
tests/           testes unitários e de integração
docs/            protocolo, ambiente, limitações, veredito das hipóteses e guia de reprodução
```

**Regra do projeto:** todo número do TCC sai de um script deste repositório e de um CSV em `results/`. CSV bruto nunca é editado à mão. Os nomes das colunas e dos arquivos de resultado estão em português.

Os códigos `Dxx` citados em comentários e documentos referem-se ao registro de decisões do estudo, que não faz parte deste repositório.

## Como executar o benchmark no Raspberry Pi 5

Passo a passo completo em [`docs/REPRODUCAO.md`](docs/REPRODUCAO.md). Resumo:

**1. Ambiente (notebook e Pi; Python 3.13).**

```bash
uv venv --python 3.13 --seed .venv
.venv/bin/pip install --no-deps -r requirements-dev.txt    # no Pi: requirements-pi.txt
.venv/bin/pip install --no-deps -e .
.venv/bin/pytest -q tests/unit
cp configs/caminhos.exemplo.yaml configs/caminhos.yaml     # ajuste os caminhos de dados e modelos
cp configs/ssh_pi5.exemplo.conf configs/ssh_pi5.conf       # acesso ao Pi por chave SSH
```

O `--no-deps` instala exatamente os pacotes travados nos arquivos `requirements-*.txt`.

**2. Pi.** Raspberry Pi 5 de 8 GB com Active Cooler e fonte oficial de 25 W. Aplique a configuração fixa (governador `performance`, Wi-Fi e Bluetooth desligados, modo console) com `scripts/pi_config_f1t2.sh`; os detalhes estão em `docs/AMBIENTE.md`.

**3. Dados e modelos** (fora do repositório). Baixe CelebA, LFW e ChokePoint conforme `data/README.md` e os modelos conforme `configs/modelos.yaml`. Cada modelo tem o SHA-256 conferido a cada carga. Os INT8 são gerados por `scripts/quantize_ort.py` e `scripts/quantize_ncnn.sh`.

**4. Enviar o código ao Pi e medir.** O `scripts/sync_pi.sh` exige a árvore Git limpa, grava o commit em `GIT_COMMIT` e envia ao Pi só os arquivos versionados necessários à medição. Depois, no Pi, dentro da pasta sincronizada, rode uma fila (nada mais deve rodar no Pi durante a medição):

```bash
scripts/sync_pi.sh
ssh pi5 'cd ~/tcc/experimentos && setsid nohup scripts/fila_pi.sh 20261129 > ~/fila.out 2>&1 < /dev/null &'   # E1
# ou um experimento isolado:
~/tcc/.venv/bin/python -m frpi.bench.e1 --config configs/e1.yaml --saida results/E1_<data>
```

As outras filas (`scripts/fila3_pi.sh`, `fila3b`, `fila4a`, `fila4b`, `fila6`) fazem o E2, o O1, o vídeo (E4, E5), o E4i e o E6.

**5. Análise (notebook).**

```bash
python analysis/gerar_tudo.py --e1 results/E1_<data> --e3 results/E3pi_<data> ...
python analysis/figures.py --tabelas analysis/tables --e3 results/E3pi_<data>             # figuras em cor -> analysis/figures/
python analysis/figures.py --tabelas analysis/tables --e3 results/E3pi_<data> --estilo cinza   # versão em preto e branco -> analysis/figures_cinza/
python analysis/verificar_resultados.py --data <data>
```

## Licenças e dados

- Código: MIT (`LICENSE`). A licença não muda as dos modelos nem as das bases.
- Modelos: YuNet (OpenCV Zoo), SCRFD-500M e MBF (InsightFace, `buffalo_sc`), EdgeFace-XS (repositório oficial) e `genderage` (InsightFace, `buffalo_s`); origens em `configs/modelos.yaml`.
- Bases: CelebA, LFW e ChokePoint, cada uma com seus termos de uso. Nenhuma imagem de pessoa está neste repositório.
