# Números citados no texto

Gerado por `analysis/numeros_texto.py` a partir dos arquivos de resultados.

| Medida | Valor |
|---|---|
| **— Decisão 2 (E5, 5 execuções; referência do E4)** | |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma: FPS | 14,3 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma: p50 (ms) | 76,2 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma: p95 (ms) | 95,9 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma: potência (W) | 6,1 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma: energia por quadro (mJ) | 426 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_nenhuma: J/pessoa | 35,6 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1: FPS | 19,5 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1: p50 (ms) | 62,2 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1: p95 (ms) | 85,1 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1: potência (W) | 6,2 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1: energia por quadro (mJ) | 315 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1: J/pessoa | 27,0 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2: FPS | 48,9 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2: p50 (ms) | 17,5 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2: p95 (ms) | 39,9 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2: potência (W) | 5,6 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2: energia por quadro (mJ) | 114 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2: J/pessoa | 9,8 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3: FPS | 53,6 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3: p50 (ms) | 18,1 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3: p95 (ms) | 82,8 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3: potência (W) | 5,5 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3: energia por quadro (mJ) | 102 |
| scrfd500m_ncnn_int8+mbf_ort_fp32_O1O2O3: J/pessoa | 8,7 |
| scrfd500m_ort_fp32+mbf_ort_fp32: FPS | 12,2 |
| scrfd500m_ort_fp32+mbf_ort_fp32: p50 (ms) | 94,3 |
| scrfd500m_ort_fp32+mbf_ort_fp32: p95 (ms) | 115,2 |
| scrfd500m_ort_fp32+mbf_ort_fp32: potência (W) | 7,5 |
| scrfd500m_ort_fp32+mbf_ort_fp32: energia por quadro (mJ) | 614 |
| scrfd500m_ort_fp32+mbf_ort_fp32: J/pessoa | 52,3 |
| ganho de FPS: referência → componentes | 17,4% |
| ganho de FPS: O1 | 36,4% |
| ganho de FPS: O2 (vezes) | 2,50 |
| ganho de FPS: O3 | 9,6% |
| vazão × referência: FPS (vezes) | 4,39 |
| vazão × referência: energia por quadro (vezes menos) | 6,03 |
| p95 vazão / p95 resposta | 2,08 |
| **— Sistema: T5 (30 execuções por modo)** | |
| sistema_resposta: FPS | 49,3 |
| sistema_resposta: p50 (ms) | 17,2 |
| sistema_resposta: p95 (ms) | 39,9 |
| sistema_resposta: potência (W) | 5,7 |
| sistema_resposta: energia por quadro (mJ) | 116 |
| sistema_resposta: J/pessoa | 9,9 |
| sistema_vazao: FPS | 53,9 |
| sistema_vazao: p50 (ms) | 18,1 |
| sistema_vazao: p95 (ms) | 83,8 |
| sistema_vazao: potência (W) | 5,6 |
| sistema_vazao: energia por quadro (mJ) | 105 |
| sistema_vazao: J/pessoa | 9,0 |
| T5 × E5 (resposta): FPS | 0,9% |
| T5 × E5 (resposta): energia por quadro | 1,3% |
| T5 × E5 (vazao): FPS | 0,6% |
| T5 × E5 (vazao): energia por quadro | 2,9% |
| **— T4: reconhecimento nos vídeos do ChokePoint** | |
| vídeos | 69 |
| trilhas | 1749 |
| trilhas de cadastrados | 538 |
| com o nome certo | 532 (98,9%; IC95% inf. 97,6%) |
| nome errado | 0 |
| trilhas de desconhecidos | 679 |
| desconhecidos aceitos | 0 (IC95% sup. 0,54%) |
| trilhas sem anotação | 532 |
| pessoas cadastradas / desconhecidas distintas | 12 / 17 |
| acerto por trilha, IC95% por pessoa (bootstrap) | 98,0% a 99,6% |
| passagens de cadastrados sem erro | 175 de 180 (97,2%; IC95% inf. 93,6%) |
| passagens de desconhecidos aceitas | 0 de 227 (IC95% sup. 1,6%) |
| sem anotação com nome / conferidas / não conferíveis | 13 / 10 / 3 |
| FPIR por trilha no pior caso | 3/682 = 0,44% (IC95% sup. 1,3%) |
| tempo até o nome (s): p50, p75, p90, p95, máx. | 0,6, 1,6, 2,1, 2,6, 3,6 |
| tempo até o nome < 1 s / < 2 s / ≤ 3 s | 65% / 80% / 98,5% |
| tempo até o nome < 1 s (P1E); p95 | 100%; 0,6 s |
| tempo até o nome < 1 s (P1L); p95 | 85%; 1,1 s |
| tempo até o nome < 1 s (P2E); p95 | 74%; 1,6 s |
| tempo até o nome < 1 s (P2L); p95 | 8%; 3,1 s |
| tempo de uma pessoa em cena, rastreada (s, mediana) | 3,0 |
| tempo em cena depois do nome (s): mín., mediana | 0,01, 1,7 |
| nome antes de a trilha terminar | 100% |
| quadros com o nome certo, rosto < 40 px | 70,2% |
| quadros com o nome certo, rosto 40–60 px | 92,3% |
| quadros com o nome certo, rosto 60–80 px | 97,8% |
| quadros com o nome certo, rosto ≥ 80 px | 100,0% |
| **— T4 sem os 3 vídeos de desenvolvimento (P1E S2–S4 C1)** | |
| vídeos / trilhas | 66 / 1669 |
| cadastrados com o nome certo | 494 de 500 (98,8%; IC95% inf. 97,4%) |
| nome errado | 0 |
| desconhecidos aceitos | 0 de 640 (IC95% sup. 0,57%) |
| **— Pessoa cadastrada por vídeo (independe da fragmentação e da anotação parcial)** | |
| aparições de cadastrados com o nome certo em alguma trilha | 528 de 532 (99,2%) |
| trilhas sem anotação decididas "desconhecido" | 519 |
| **— Desconhecidos por pessoa (nenhum aceito)** | |
| ChokePoint: 17 pessoas, limite superior unilateral de 95% | 16,2% |
| VidTIMIT: 21 pessoas, limite superior unilateral de 95% | 13,3% |
| as duas bases: 38 pessoas, limite superior unilateral de 95% | 7,6% |
| FPS por vídeo no T4: mín., mediana, máx. | 37,4, 53,3, 56,5 |
| **— T7b: ritmo da câmera (mediana das execuções)** | |
| ritmo_resposta_p1: CPU, potência (W) | 49%, 3,55 (3,23–5,67) |
| ritmo_resposta_p2: CPU, potência (W) | 27%, 3,02 (3,00–5,86) |
| ritmo_resposta_p3: CPU, potência (W) | 22%, 2,94 (2,93–3,50) |
| ritmo_resposta_p6: CPU, potência (W) | 20%, 4,32 (2,95–5,03) |
| ritmo_vazao_p1: CPU, potência (W) | 38%, 3,35 (3,05–5,50) |
| sistema_resposta: CPU, potência (W) | 78%, 5,57 (5,31–5,86) |
| sistema_vazao: CPU, potência (W) | 66%, 5,47 (5,19–5,64) |
| redução de potência: ritmo 30 × sem limite | 36% |
| **— Equidade (CelebA, N = 1.000, MBF FP32)** | |
| k=1, global, FNIR: homens × mulheres; diferença (IC95%) | 7,64% × 16,02%; 8,38 p.p. (6,70 a 10,06) |
| k=1, global, FPIR: homens × mulheres; diferença (IC95%) | 0,40% × 1,46%; 1,06 p.p. (0,90 a 1,21) |
| k=1, por grupo, FNIR: homens × mulheres; diferença (IC95%) | 5,95% × 17,17%; 11,22 p.p. (9,58 a 12,86) |
| k=1, por grupo, FPIR: homens × mulheres; diferença (IC95%) | 0,82% × 1,13%; 0,31 p.p. (0,27 a 0,35) |
| k=5, global, FNIR: homens × mulheres; diferença (IC95%) | 2,28% × 5,79%; 3,51 p.p. (2,75 a 4,26) |
| k=5, global, FPIR: homens × mulheres; diferença (IC95%) | 0,42% × 1,44%; 1,01 p.p. (0,85 a 1,18) |
| k=5, por grupo, FNIR: homens × mulheres; diferença (IC95%) | 1,94% × 6,08%; 4,14 p.p. (3,37 a 4,91) |
| k=5, por grupo, FPIR: homens × mulheres; diferença (IC95%) | 0,87% × 1,09%; 0,22 p.p. (0,19 a 0,25) |
| **— T9: 50 sorteios de 12 cadastrados entre 25 (notebook)** | |
| divisão original no notebook: nome certo; desconhecidos aceitos | 531 de 539; 0 de 679 |
| acerto por trilha: mín., mediana, máx. | 98,7%, 99,3%, 100,0% |
| sorteios com nome errado (final; qualquer momento) | 0; 0 de 50 |
| sorteios com algum desconhecido aceito | 23 de 50 |
| desconhecidos aceitos por trilha, somando os sorteios | 0,55% |
| pior sorteio: trilhas aceitas | 16 (2,4%) |
| (sorteio, desconhecido) com alguma trilha aceita | 2,7% |
| pares desconhecido>nome dado | 0012>0026, 0026>0012 |
| **— Limiar τ no vídeo: FNIR; FPIR por trilha, somando os 50 sorteios** | |
| τ = 0,38 | 0,7%; 0,58% |
| τ = 0,44 | 1,7%; 0,06% |
| τ = 0,48 | 3,6%; 0,00% |
| **— Taxa de detecção (Jesorsky ≤ 0,25), 1.000 anotações, FP32 no ONNX Runtime** | |
| yunet | 70,7% |
| yunet_letterbox_l0.9 | 90,4% |
| yunet_letterbox_l0.5 | 95,6% |
| scrfd500m | 99,0% |
| **— Equidade: diferença mulheres − homens, pareada pelos 5 sorteios (limiar global)** | |
| k = 1, FNIR | 8,4 p.p. (IC95% 7,4 a 9,3) |
| k = 1, FPIR | 1,1 p.p. (IC95% 0,8 a 1,3) |
| k = 5, FNIR | 3,5 p.p. (IC95% 2,9 a 4,1) |
| k = 5, FPIR | 1,0 p.p. (IC95% 0,7 a 1,3) |
| **— VidTIMIT: vídeos de cadastrados por sessão (corretos de vídeos)** | |
| sessões posteriores | 132 de 132 |
| mesma sessão do cadastro | 88 de 88 |
| **— T10: câmera CSI real filmando um monitor (mediana de 5 execuções de 70 s)** | |
| FPS; quadros perdidos pela câmera | 30,0; 0 |
| processamento p50; p95 (ms) | 17,7; 68,8 |
| conversão YUV→BGR p50 (ms) | 0,31 |
| quadros acima de 33,3 ms | 11% |
| CPU; potência (W); temperatura máx. (°C) | 62%; 5,04; 65,0 |
| vídeo em memória no mesmo ritmo (T7b): CPU; potência (W) | 49%; 3,55 |
| **— T8: 30 min contínuos (modo vazão)** | |
| r01 | partida 59,5 °C; FPS 2 min 55,0 → 5 min finais 55,1 (0,2%); máx. 71,0 °C; freq. mín. 2.400 MHz; throttling novo False; 5,55 W |
| r02 | partida 56,2 °C; FPS 2 min 54,5 → 5 min finais 54,6 (0,1%); máx. 74,3 °C; freq. mín. 2.400 MHz; throttling novo False; 5,57 W |
| r03 | partida 58,4 °C; FPS 2 min 54,6 → 5 min finais 54,6 (0,1%); máx. 71,6 °C; freq. mín. 2.400 MHz; throttling novo False; 5,56 W |
