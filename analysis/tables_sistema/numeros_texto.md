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
| **— T7b: ritmo da câmera (mediana das execuções)** | |
| ritmo_resposta_p1: CPU, potência (W) | 49%, 3,5 |
| ritmo_resposta_p2: CPU, potência (W) | 27%, 3,0 |
| ritmo_resposta_p3: CPU, potência (W) | 22%, 2,9 |
| ritmo_resposta_p6: CPU, potência (W) | 20%, 4,3 |
| ritmo_vazao_p1: CPU, potência (W) | 38%, 3,4 |
| sistema_resposta: CPU, potência (W) | 78%, 5,6 |
| sistema_vazao: CPU, potência (W) | 66%, 5,5 |
| redução de potência: ritmo 30 × sem limite | 36% |
