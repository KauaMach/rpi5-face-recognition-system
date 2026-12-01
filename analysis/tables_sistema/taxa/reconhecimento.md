# Reconhecimento em vídeo (registro do Pi)

## Por cena

| cena | trilhas | sem_anotacao | conhecidas | corretas | nome_errado | nao_reconhecidas | taxa_acerto | acerto_ic95_lo | erro_nome_ic95_hi | desconhecidas | falsos_positivos | fpir | fpir_ic95_hi | quadros_conhecidos | q_nome_certo | q_nome_errado | q_pendente | quadros_desconhecidos | q_desconhecido_aceito | quadros_ate_nome_p50 | quadros_ate_nome_max | t_ate_nome_p50_ms | t_ate_nome_p95_ms | t_ate_nome_max_ms | rostos_por_quadro_media | rostos_por_quadro_max | quadros_com_2mais | identificados_por_quadro_max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1E | 3342 | 733 | 1306 | 1270 | 0 | 36 | 0.9724 | 0.962 | 0.002821 | 1303 | 0 | 0 | 0.002827 | 9554 | 0.9109 | 0 | 0 | 11290 | 0 | 0 | 45 | 0 | 94.31 | 1500 | 0.5601 | 2 | 0.001251 | 1 |
| P1L | 5376 | 1520 | 1926 | 1876 | 0 | 50 | 0.974 | 0.9659 | 0.001913 | 1930 | 0 | 0 | 0.00191 | 16453 | 0.9057 | 0 | 0 | 20271 | 0 | 0 | 90 | 0 | 1000 | 3000 | 0.5375 | 2 | 0.0006918 | 1 |
| P2E | 10304 | 6937 | 1444 | 1289 | 0 | 155 | 0.8927 | 0.8755 | 0.002551 | 1923 | 0 | 0 | 0.001916 | 15128 | 0.9028 | 0 | 0 | 22948 | 0 | 0 | 75 | 0 | 1000 | 2593 | 0.7333 | 2 | 0.05412 | 2 |
| P2L | 7212 | 4346 | 1237 | 1092 | 0 | 145 | 0.8828 | 0.8635 | 0.002978 | 1629 | 0 | 0 | 0.002262 | 16845 | 0.7091 | 0 | 0 | 26229 | 0 | 0 | 105 | 0 | 3000 | 3591 | 0.746 | 3 | 0.03928 | 2 |
| todas | 26234 | 13536 | 5913 | 5527 | 0 | 386 | 0.9347 | 0.9281 | 0.0006237 | 6785 | 0 | 0 | 0.0005435 | 57980 | 0.8487 | 0 | 0 | 80738 | 0 | 0 | 105 | 0 | 1597 | 3591 | 0.6631 | 3 | 0.02821 | 2 |

## Por câmera

| cena | camera | trilhas | sem_anotacao | conhecidas | corretas | nome_errado | nao_reconhecidas | taxa_acerto | acerto_ic95_lo | erro_nome_ic95_hi | desconhecidas | falsos_positivos | fpir | fpir_ic95_hi | quadros_conhecidos | q_nome_certo | q_nome_errado | q_pendente | quadros_desconhecidos | q_desconhecido_aceito | quadros_ate_nome_p50 | quadros_ate_nome_max | t_ate_nome_p50_ms | t_ate_nome_p95_ms | t_ate_nome_max_ms | rostos_por_quadro_media | rostos_por_quadro_max | quadros_com_2mais | identificados_por_quadro_max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1E | C1 | 1156 | 269 | 463 | 435 | 0 | 28 | 0.9395 | 0.9138 | 0.007936 | 424 | 0 | 0 | 0.008662 | 4041 | 0.9107 | 0 | 0 | 4702 | 0 | 0 | 45 | 0 | 245.7 | 1500 | 0.6946 | 2 | 0.0003474 | 1 |
| P1E | C2 | 1000 | 172 | 404 | 402 | 0 | 2 | 0.995 | 0.9822 | 0.009089 | 424 | 0 | 0 | 0.008662 | 3293 | 0.9387 | 0 | 0 | 3833 | 0 | 0 | 30 | 0 | 93.99 | 1000 | 0.5573 | 2 | 0.001807 | 1 |
| P1E | C3 | 1186 | 292 | 439 | 433 | 0 | 6 | 0.9863 | 0.9705 | 0.008368 | 455 | 0 | 0 | 0.008075 | 2220 | 0.8703 | 0 | 0 | 2755 | 0 | 0 | 30 | 0 | 93.1 | 1000 | 0.4283 | 2 | 0.001598 | 1 |
| P1L | C1 | 2153 | 958 | 586 | 576 | 0 | 10 | 0.9829 | 0.9688 | 0.006275 | 609 | 0 | 0 | 0.006039 | 6935 | 0.9813 | 0 | 0 | 8585 | 0 | 0 | 90 | 0 | 1090 | 3000 | 0.8233 | 2 | 0.001746 | 1 |
| P1L | C2 | 1532 | 174 | 692 | 667 | 0 | 25 | 0.9639 | 0.9471 | 0.005317 | 666 | 0 | 0 | 0.005524 | 6116 | 0.8551 | 0 | 0 | 7565 | 0 | 0 | 45 | 0 | 594.9 | 1500 | 0.4913 | 2 | 0.0003294 | 1 |
| P1L | C3 | 1691 | 388 | 648 | 633 | 0 | 15 | 0.9769 | 0.9621 | 0.005677 | 655 | 0 | 0 | 0.005616 | 3402 | 0.8427 | 0 | 0 | 4121 | 0 | 0 | 45 | 0 | 592.4 | 1500 | 0.298 | 1 | 0 | 1 |
| P2E | C1 | 2938 | 2202 | 304 | 273 | 0 | 31 | 0.898 | 0.8584 | 0.01206 | 432 | 0 | 0 | 0.008503 | 4529 | 0.9181 | 0 | 0 | 7175 | 0 | 0 | 75 | 0 | 1500 | 2593 | 0.7785 | 2 | 0.1317 | 2 |
| P2E | C2 | 3683 | 2489 | 521 | 486 | 0 | 35 | 0.9328 | 0.9078 | 0.007055 | 673 | 0 | 0 | 0.005466 | 5934 | 0.9221 | 0 | 0 | 8922 | 0 | 0 | 75 | 0 | 1000 | 2593 | 0.7875 | 1 | 0 | 1 |
| P2E | C3 | 3683 | 2246 | 619 | 530 | 0 | 89 | 0.8562 | 0.8261 | 0.005942 | 818 | 0 | 0 | 0.004499 | 4665 | 0.8635 | 0 | 0 | 6851 | 0 | 0 | 60 | 0 | 1000 | 2090 | 0.6338 | 2 | 0.03063 | 2 |
| P2L | C1 | 2809 | 1836 | 415 | 371 | 0 | 44 | 0.894 | 0.8603 | 0.008849 | 558 | 0 | 0 | 0.006589 | 5667 | 0.7293 | 0 | 0 | 8846 | 0 | 0 | 90 | 0 | 2590 | 3000 | 0.7616 | 3 | 0.06018 | 2 |
| P2L | C2 | 2136 | 1183 | 419 | 377 | 0 | 42 | 0.8998 | 0.8669 | 0.008765 | 534 | 0 | 0 | 0.006884 | 6272 | 0.7229 | 0 | 0 | 9634 | 0 | 0 | 105 | 0 | 3000 | 3591 | 0.7493 | 2 | 0.003608 | 1 |
| P2L | C3 | 2267 | 1327 | 403 | 344 | 0 | 59 | 0.8536 | 0.8153 | 0.009112 | 537 | 0 | 0 | 0.006846 | 4906 | 0.668 | 0 | 0 | 7749 | 0 | 0 | 105 | 0 | 3000 | 3590 | 0.7271 | 2 | 0.05406 | 1 |

## Por passagem

| cena | passagens_conhecidas | erros_conhecidas | erro_ic95_hi | passagens_desconhecidas | erros_desconhecidas | fp_ic95_hi |
|---|---|---|---|---|---|---|
| P1E | 36 | 14 | 0.5654 | 39 | 0 | 0.09025 |
| P1L | 48 | 20 | 0.5679 | 52 | 0 | 0.06848 |
| P2E | 48 | 27 | 0.7052 | 68 | 0 | 0.0528 |
| P2L | 48 | 48 | 1 | 68 | 0 | 0.0528 |
| todas | 180 | 109 | 0.6775 | 227 | 0 | 0.01612 |

## Por tamanho do rosto (quadros de pessoas cadastradas, já decididos)

| faixa | quadros | nome_certo | nome_errado | desconhecido |
|---|---|---|---|---|
| < 40 px | 19408 | 0.671 | 0 | 0.329 |
| 40–60 px | 20419 | 0.9021 | 0 | 0.0979 |
| 60–80 px | 10610 | 0.9694 | 0 | 0.03063 |
| ≥ 80 px | 7543 | 0.9916 | 0 | 0.008352 |

## Execuções

| run | passo | seq | cena | camera | quadros | fps | lat_p50_ms | lat_p95_ms | rss_mb |
|---|---|---|---|---|---|---|---|---|---|
| t4_P1E_S2_C1_r01 | 1 | P1E_S2_C1 | P1E | C1 | 2369 | 54.44 | 17.68 | 85.33 | 4350 |
| t4_P1E_S3_C1_r01 | 1 | P1E_S3_C1 | P1E | C1 | 2468 | 54.15 | 17.78 | 88.78 | 4525 |
| t4_P1E_S4_C1_r01 | 1 | P1E_S4_C1 | P1E | C1 | 2358 | 54.62 | 17.61 | 89.16 | 4332 |
| t4_P1L_S1_C1_r01 | 1 | P1L_S1_C1 | P1L | C1 | 3558 | 54.1 | 17.66 | 89.17 | 6444 |
| t4_P1L_S1_C2_r01 | 1 | P1L_S1_C2 | P1L | C2 | 3558 | 53.91 | 18.1 | 75.06 | 6443 |
| t4_P1L_S1_C3_r01 | 1 | P1L_S1_C3 | P1L | C3 | 3558 | 55.95 | 17.6 | 50.8 | 6439 |
| t4_P1L_S2_C1_r01 | 1 | P1L_S2_C1 | P1L | C1 | 3763 | 53.59 | 17.84 | 89.77 | 6805 |
| t4_P1L_S2_C2_r01 | 1 | P1L_S2_C2 | P1L | C2 | 3763 | 51.75 | 18.83 | 76.47 | 6806 |
| t4_P1L_S2_C3_r01 | 1 | P1L_S2_C3 | P1L | C3 | 3763 | 54.4 | 18.07 | 52.95 | 6802 |
| t4_P1L_S3_C1_r01 | 1 | P1L_S3_C1 | P1L | C1 | 4028 | 44.93 | 21.31 | 102.2 | 7273 |
| t4_P1L_S3_C2_r01 | 1 | P1L_S3_C2 | P1L | C2 | 4028 | 49.76 | 19.78 | 75.57 | 7270 |
| t4_P1L_S3_C3_r01 | 1 | P1L_S3_C3 | P1L | C3 | 4028 | 41.78 | 23.58 | 84.65 | 7269 |
| t4_P1L_S4_C1_r01 | 1 | P1L_S4_C1 | P1L | C1 | 3828 | 50.45 | 18.95 | 94.63 | 6920 |
| t4_P1L_S4_C2_r01 | 1 | P1L_S4_C2 | P1L | C2 | 3828 | 53.47 | 18.18 | 76.24 | 6919 |
| t4_P1L_S4_C3_r01 | 1 | P1L_S4_C3 | P1L | C3 | 3828 | 46.3 | 21.28 | 56.4 | 6915 |
| t4_P2E_S1_C1_1_r01 | 1 | P2E_S1_C1.1 | P2E | C1 | 2166 | 56.49 | 17.49 | 26.81 | 3990 |
| t4_P2E_S1_C1_2_r01 | 1 | P2E_S1_C1.2 | P2E | C1 | 760 | 53.88 | 18.12 | 74.4 | 1516 |
| t4_P2E_S1_C2_1_r01 | 1 | P2E_S1_C2.1 | P2E | C2 | 2166 | 52.93 | 18.12 | 82.64 | 3993 |
| t4_P2E_S1_C2_2_r01 | 1 | P2E_S1_C2.2 | P2E | C2 | 760 | 51.04 | 18.87 | 76.67 | 1517 |
| t4_P2E_S1_C3_1_r01 | 1 | P2E_S1_C3.1 | P2E | C3 | 2166 | 53.79 | 17.7 | 89.65 | 3995 |
| t4_P2E_S1_C3_2_r01 | 1 | P2E_S1_C3.2 | P2E | C3 | 760 | 49.42 | 19.55 | 80.66 | 1516 |
| t4_P2E_S2_C1_1_r01 | 1 | P2E_S2_C1.1 | P2E | C1 | 2178 | 55.08 | 17.57 | 74.3 | 4014 |
| t4_P2E_S2_C1_2_r01 | 1 | P2E_S2_C1.2 | P2E | C1 | 736 | 53.07 | 17.75 | 77.27 | 1473 |
| t4_P2E_S2_C2_1_r01 | 1 | P2E_S2_C2.1 | P2E | C2 | 2178 | 54.07 | 17.62 | 89.41 | 4016 |
| t4_P2E_S2_C2_2_r01 | 1 | P2E_S2_C2.2 | P2E | C2 | 736 | 52.07 | 18.45 | 91.03 | 1474 |
| t4_P2E_S2_C3_1_r01 | 1 | P2E_S2_C3.1 | P2E | C3 | 2178 | 52.7 | 18.19 | 91.32 | 4015 |
| t4_P2E_S2_C3_2_r01 | 1 | P2E_S2_C3.2 | P2E | C3 | 736 | 54.43 | 17.67 | 88.56 | 1473 |
| t4_P2E_S3_C1_1_r01 | 1 | P2E_S3_C1.1 | P2E | C1 | 4138 | 50.24 | 18.48 | 92.76 | 7465 |
| t4_P2E_S3_C1_2_r01 | 1 | P2E_S3_C1.2 | P2E | C1 | 871 | 53.49 | 17.79 | 90.04 | 1712 |
| t4_P2E_S3_C2_1_r01 | 1 | P2E_S3_C2.1 | P2E | C2 | 4138 | 50.25 | 18.87 | 94.86 | 7465 |
| t4_P2E_S3_C2_2_r01 | 1 | P2E_S3_C2.2 | P2E | C2 | 871 | 54.12 | 17.78 | 82.26 | 1711 |
| t4_P2E_S3_C3_1_r01 | 1 | P2E_S3_C3.1 | P2E | C3 | 4138 | 51.07 | 18.74 | 93.66 | 7460 |
| t4_P2E_S3_C3_2_r01 | 1 | P2E_S3_C3.2 | P2E | C3 | 871 | 53.28 | 18.08 | 82.44 | 1710 |
| t4_P2E_S4_C1_1_r01 | 1 | P2E_S4_C1.1 | P2E | C1 | 3951 | 51.38 | 18.3 | 91.85 | 7136 |
| t4_P2E_S4_C1_2_r01 | 1 | P2E_S4_C1.2 | P2E | C1 | 801 | 53.82 | 17.73 | 89.27 | 1589 |
| t4_P2E_S4_C2_1_r01 | 1 | P2E_S4_C2.1 | P2E | C2 | 3951 | 51.86 | 18.31 | 92.17 | 7135 |
| t4_P2E_S4_C2_2_r01 | 1 | P2E_S4_C2.2 | P2E | C2 | 801 | 53.74 | 17.77 | 89.66 | 1589 |
| t4_P2E_S4_C3_1_r01 | 1 | P2E_S4_C3.1 | P2E | C3 | 3951 | 53.83 | 17.8 | 89.97 | 7133 |
| t4_P2E_S4_C3_2_r01 | 1 | P2E_S4_C3.2 | P2E | C3 | 801 | 54.73 | 17.6 | 89.39 | 1587 |
| t4_P2L_S1_C1_1_r01 | 1 | P2L_S1_C1.1 | P2L | C1 | 3991 | 37.36 | 24.87 | 124.6 | 7206 |
| t4_P2L_S1_C1_2_r01 | 1 | P2L_S1_C1.2 | P2L | C1 | 786 | 53.97 | 17.65 | 88.29 | 1562 |
| t4_P2L_S1_C2_1_r01 | 1 | P2L_S1_C2.1 | P2L | C2 | 3991 | 52.41 | 18.27 | 92.42 | 7206 |
| t4_P2L_S1_C2_2_r01 | 1 | P2L_S1_C2.2 | P2L | C2 | 786 | 54.93 | 17.72 | 73.4 | 1561 |
| t4_P2L_S1_C3_1_r01 | 1 | P2L_S1_C3.1 | P2L | C3 | 3991 | 54.99 | 17.63 | 78.45 | 7202 |
| t4_P2L_S1_C3_2_r01 | 1 | P2L_S1_C3.2 | P2L | C3 | 786 | 53.33 | 18.16 | 74.98 | 1561 |
| t4_P2L_S2_C1_1_r01 | 1 | P2L_S2_C1.1 | P2L | C1 | 3677 | 51.9 | 18.31 | 92.67 | 6654 |
| t4_P2L_S2_C1_2_r01 | 1 | P2L_S2_C1.2 | P2L | C1 | 915 | 51.72 | 18.37 | 92.14 | 1789 |
| t4_P2L_S2_C2_1_r01 | 1 | P2L_S2_C2.1 | P2L | C2 | 3677 | 52.22 | 18.39 | 90.35 | 6654 |
| t4_P2L_S2_C2_2_r01 | 1 | P2L_S2_C2.2 | P2L | C2 | 915 | 54.39 | 17.66 | 83.04 | 1789 |
| t4_P2L_S2_C3_1_r01 | 1 | P2L_S2_C3.1 | P2L | C3 | 3677 | 52.38 | 18.34 | 90.38 | 6652 |
| t4_P2L_S2_C3_2_r01 | 1 | P2L_S2_C3.2 | P2L | C3 | 915 | 54.63 | 17.49 | 87.76 | 1789 |
| t4_P2L_S3_C1_1_r01 | 1 | P2L_S3_C1.1 | P2L | C1 | 3868 | 51.47 | 18.84 | 91.64 | 6986 |
| t4_P2L_S3_C1_2_r01 | 1 | P2L_S3_C1.2 | P2L | C1 | 851 | 53.55 | 17.64 | 88.5 | 1676 |
| t4_P2L_S3_C2_1_r01 | 1 | P2L_S3_C2.1 | P2L | C2 | 3868 | 52.66 | 18.21 | 90.99 | 6989 |
| t4_P2L_S3_C2_2_r01 | 1 | P2L_S3_C2.2 | P2L | C2 | 851 | 53.79 | 17.72 | 85.58 | 1676 |
| t4_P2L_S3_C3_1_r01 | 1 | P2L_S3_C3.1 | P2L | C3 | 3868 | 50.95 | 18.39 | 92.76 | 6990 |
| t4_P2L_S3_C3_2_r01 | 1 | P2L_S3_C3.2 | P2L | C3 | 851 | 52.06 | 18.34 | 91.93 | 1676 |
| t4_P2L_S4_C1_1_r01 | 1 | P2L_S4_C1.1 | P2L | C1 | 3906 | 50.49 | 18.92 | 93.02 | 7057 |
| t4_P2L_S4_C1_2_r01 | 1 | P2L_S4_C1.2 | P2L | C1 | 713 | 50.89 | 18.36 | 92.64 | 1434 |
| t4_P2L_S4_C2_1_r01 | 1 | P2L_S4_C2.1 | P2L | C2 | 3906 | 48.25 | 20.03 | 97.55 | 7057 |
| t4_P2L_S4_C2_2_r01 | 1 | P2L_S4_C2.2 | P2L | C2 | 713 | 54.46 | 17.63 | 87.87 | 1433 |
| t4_P2L_S4_C3_1_r01 | 1 | P2L_S4_C3.1 | P2L | C3 | 3906 | 52.8 | 18.22 | 88.8 | 7054 |
| t4_P2L_S4_C3_2_r01 | 1 | P2L_S4_C3.2 | P2L | C3 | 713 | 52.36 | 18.42 | 92.13 | 1433 |
| t4_P1E_S2_C2_r01 | 1 | P1E_S2_C2 | P1E | C2 | 2369 | 53.17 | 18.26 | 75.62 | 4350 |
| t4_P1E_S2_C3_r01 | 1 | P1E_S2_C3 | P1E | C3 | 2369 | 56.04 | 17.45 | 72.25 | 4347 |
| t4_P1E_S3_C2_r01 | 1 | P1E_S3_C2 | P1E | C2 | 2468 | 53.06 | 18.23 | 78.42 | 4524 |
| t4_P1E_S3_C3_r01 | 1 | P1E_S3_C3 | P1E | C3 | 2468 | 55.32 | 17.59 | 72.45 | 4522 |
| t4_P1E_S4_C2_r01 | 1 | P1E_S4_C2 | P1E | C2 | 2358 | 54.73 | 17.7 | 74.72 | 4331 |
| t4_P1E_S4_C3_r01 | 1 | P1E_S4_C3 | P1E | C3 | 2358 | 53.52 | 18.15 | 75.23 | 4329 |
| t7_P1E_S2_C1_p2 | 2 | P1E_S2_C1 | P1E | C1 | 1185 | nan | nan | nan | nan |
| t7_P1E_S2_C1_p3 | 3 | P1E_S2_C1 | P1E | C1 | 790 | nan | nan | nan | nan |
| t7_P1E_S2_C1_p6 | 6 | P1E_S2_C1 | P1E | C1 | 395 | nan | nan | nan | nan |
| t7_P1E_S2_C2_p2 | 2 | P1E_S2_C2 | P1E | C2 | 1185 | nan | nan | nan | nan |
| t7_P1E_S2_C2_p3 | 3 | P1E_S2_C2 | P1E | C2 | 790 | nan | nan | nan | nan |
| t7_P1E_S2_C2_p6 | 6 | P1E_S2_C2 | P1E | C2 | 395 | nan | nan | nan | nan |
| t7_P1E_S2_C3_p2 | 2 | P1E_S2_C3 | P1E | C3 | 1185 | nan | nan | nan | nan |
| t7_P1E_S2_C3_p3 | 3 | P1E_S2_C3 | P1E | C3 | 790 | nan | nan | nan | nan |
| t7_P1E_S2_C3_p6 | 6 | P1E_S2_C3 | P1E | C3 | 395 | nan | nan | nan | nan |
| t7_P1E_S3_C1_p2 | 2 | P1E_S3_C1 | P1E | C1 | 1234 | nan | nan | nan | nan |
| t7_P1E_S3_C1_p3 | 3 | P1E_S3_C1 | P1E | C1 | 823 | nan | nan | nan | nan |
| t7_P1E_S3_C1_p6 | 6 | P1E_S3_C1 | P1E | C1 | 412 | nan | nan | nan | nan |
| t7_P1E_S3_C2_p2 | 2 | P1E_S3_C2 | P1E | C2 | 1234 | nan | nan | nan | nan |
| t7_P1E_S3_C2_p3 | 3 | P1E_S3_C2 | P1E | C2 | 823 | nan | nan | nan | nan |
| t7_P1E_S3_C2_p6 | 6 | P1E_S3_C2 | P1E | C2 | 412 | nan | nan | nan | nan |
| t7_P1E_S3_C3_p2 | 2 | P1E_S3_C3 | P1E | C3 | 1234 | nan | nan | nan | nan |
| t7_P1E_S3_C3_p3 | 3 | P1E_S3_C3 | P1E | C3 | 823 | nan | nan | nan | nan |
| t7_P1E_S3_C3_p6 | 6 | P1E_S3_C3 | P1E | C3 | 412 | nan | nan | nan | nan |
| t7_P1E_S4_C1_p2 | 2 | P1E_S4_C1 | P1E | C1 | 1179 | nan | nan | nan | nan |
| t7_P1E_S4_C1_p3 | 3 | P1E_S4_C1 | P1E | C1 | 786 | nan | nan | nan | nan |
| t7_P1E_S4_C1_p6 | 6 | P1E_S4_C1 | P1E | C1 | 393 | nan | nan | nan | nan |
| t7_P1E_S4_C2_p2 | 2 | P1E_S4_C2 | P1E | C2 | 1179 | nan | nan | nan | nan |
| t7_P1E_S4_C2_p3 | 3 | P1E_S4_C2 | P1E | C2 | 786 | nan | nan | nan | nan |
| t7_P1E_S4_C2_p6 | 6 | P1E_S4_C2 | P1E | C2 | 393 | nan | nan | nan | nan |
| t7_P1E_S4_C3_p2 | 2 | P1E_S4_C3 | P1E | C3 | 1179 | nan | nan | nan | nan |
| t7_P1E_S4_C3_p3 | 3 | P1E_S4_C3 | P1E | C3 | 786 | nan | nan | nan | nan |
| t7_P1E_S4_C3_p6 | 6 | P1E_S4_C3 | P1E | C3 | 393 | nan | nan | nan | nan |
| t7_P1L_S1_C1_p2 | 2 | P1L_S1_C1 | P1L | C1 | 1779 | nan | nan | nan | nan |
| t7_P1L_S1_C1_p3 | 3 | P1L_S1_C1 | P1L | C1 | 1186 | nan | nan | nan | nan |
| t7_P1L_S1_C1_p6 | 6 | P1L_S1_C1 | P1L | C1 | 593 | nan | nan | nan | nan |
| t7_P1L_S1_C2_p2 | 2 | P1L_S1_C2 | P1L | C2 | 1779 | nan | nan | nan | nan |
| t7_P1L_S1_C2_p3 | 3 | P1L_S1_C2 | P1L | C2 | 1186 | nan | nan | nan | nan |
| t7_P1L_S1_C2_p6 | 6 | P1L_S1_C2 | P1L | C2 | 593 | nan | nan | nan | nan |
| t7_P1L_S1_C3_p2 | 2 | P1L_S1_C3 | P1L | C3 | 1779 | nan | nan | nan | nan |
| t7_P1L_S1_C3_p3 | 3 | P1L_S1_C3 | P1L | C3 | 1186 | nan | nan | nan | nan |
| t7_P1L_S1_C3_p6 | 6 | P1L_S1_C3 | P1L | C3 | 593 | nan | nan | nan | nan |
| t7_P1L_S2_C1_p2 | 2 | P1L_S2_C1 | P1L | C1 | 1882 | nan | nan | nan | nan |
| t7_P1L_S2_C1_p3 | 3 | P1L_S2_C1 | P1L | C1 | 1255 | nan | nan | nan | nan |
| t7_P1L_S2_C1_p6 | 6 | P1L_S2_C1 | P1L | C1 | 628 | nan | nan | nan | nan |
| t7_P1L_S2_C2_p2 | 2 | P1L_S2_C2 | P1L | C2 | 1882 | nan | nan | nan | nan |
| t7_P1L_S2_C2_p3 | 3 | P1L_S2_C2 | P1L | C2 | 1255 | nan | nan | nan | nan |
| t7_P1L_S2_C2_p6 | 6 | P1L_S2_C2 | P1L | C2 | 628 | nan | nan | nan | nan |
| t7_P1L_S2_C3_p2 | 2 | P1L_S2_C3 | P1L | C3 | 1882 | nan | nan | nan | nan |
| t7_P1L_S2_C3_p3 | 3 | P1L_S2_C3 | P1L | C3 | 1255 | nan | nan | nan | nan |
| t7_P1L_S2_C3_p6 | 6 | P1L_S2_C3 | P1L | C3 | 628 | nan | nan | nan | nan |
| t7_P1L_S3_C1_p2 | 2 | P1L_S3_C1 | P1L | C1 | 2014 | nan | nan | nan | nan |
| t7_P1L_S3_C1_p3 | 3 | P1L_S3_C1 | P1L | C1 | 1343 | nan | nan | nan | nan |
| t7_P1L_S3_C1_p6 | 6 | P1L_S3_C1 | P1L | C1 | 672 | nan | nan | nan | nan |
| t7_P1L_S3_C2_p2 | 2 | P1L_S3_C2 | P1L | C2 | 2014 | nan | nan | nan | nan |
| t7_P1L_S3_C2_p3 | 3 | P1L_S3_C2 | P1L | C2 | 1343 | nan | nan | nan | nan |
| t7_P1L_S3_C2_p6 | 6 | P1L_S3_C2 | P1L | C2 | 672 | nan | nan | nan | nan |
| t7_P1L_S3_C3_p2 | 2 | P1L_S3_C3 | P1L | C3 | 2014 | nan | nan | nan | nan |
| t7_P1L_S3_C3_p3 | 3 | P1L_S3_C3 | P1L | C3 | 1343 | nan | nan | nan | nan |
| t7_P1L_S3_C3_p6 | 6 | P1L_S3_C3 | P1L | C3 | 672 | nan | nan | nan | nan |
| t7_P1L_S4_C1_p2 | 2 | P1L_S4_C1 | P1L | C1 | 1914 | nan | nan | nan | nan |
| t7_P1L_S4_C1_p3 | 3 | P1L_S4_C1 | P1L | C1 | 1276 | nan | nan | nan | nan |
| t7_P1L_S4_C1_p6 | 6 | P1L_S4_C1 | P1L | C1 | 638 | nan | nan | nan | nan |
| t7_P1L_S4_C2_p2 | 2 | P1L_S4_C2 | P1L | C2 | 1914 | nan | nan | nan | nan |
| t7_P1L_S4_C2_p3 | 3 | P1L_S4_C2 | P1L | C2 | 1276 | nan | nan | nan | nan |
| t7_P1L_S4_C2_p6 | 6 | P1L_S4_C2 | P1L | C2 | 638 | nan | nan | nan | nan |
| t7_P1L_S4_C3_p2 | 2 | P1L_S4_C3 | P1L | C3 | 1914 | nan | nan | nan | nan |
| t7_P1L_S4_C3_p3 | 3 | P1L_S4_C3 | P1L | C3 | 1276 | nan | nan | nan | nan |
| t7_P1L_S4_C3_p6 | 6 | P1L_S4_C3 | P1L | C3 | 638 | nan | nan | nan | nan |
| t7_P2E_S1_C1_1_p2 | 2 | P2E_S1_C1.1 | P2E | C1 | 1083 | nan | nan | nan | nan |
| t7_P2E_S1_C1_1_p3 | 3 | P2E_S1_C1.1 | P2E | C1 | 722 | nan | nan | nan | nan |
| t7_P2E_S1_C1_1_p6 | 6 | P2E_S1_C1.1 | P2E | C1 | 361 | nan | nan | nan | nan |
| t7_P2E_S1_C1_2_p2 | 2 | P2E_S1_C1.2 | P2E | C1 | 380 | nan | nan | nan | nan |
| t7_P2E_S1_C1_2_p3 | 3 | P2E_S1_C1.2 | P2E | C1 | 254 | nan | nan | nan | nan |
| t7_P2E_S1_C1_2_p6 | 6 | P2E_S1_C1.2 | P2E | C1 | 127 | nan | nan | nan | nan |
| t7_P2E_S1_C2_1_p2 | 2 | P2E_S1_C2.1 | P2E | C2 | 1083 | nan | nan | nan | nan |
| t7_P2E_S1_C2_1_p3 | 3 | P2E_S1_C2.1 | P2E | C2 | 722 | nan | nan | nan | nan |
| t7_P2E_S1_C2_1_p6 | 6 | P2E_S1_C2.1 | P2E | C2 | 361 | nan | nan | nan | nan |
| t7_P2E_S1_C2_2_p2 | 2 | P2E_S1_C2.2 | P2E | C2 | 380 | nan | nan | nan | nan |
| t7_P2E_S1_C2_2_p3 | 3 | P2E_S1_C2.2 | P2E | C2 | 254 | nan | nan | nan | nan |
| t7_P2E_S1_C2_2_p6 | 6 | P2E_S1_C2.2 | P2E | C2 | 127 | nan | nan | nan | nan |
| t7_P2E_S1_C3_1_p2 | 2 | P2E_S1_C3.1 | P2E | C3 | 1083 | nan | nan | nan | nan |
| t7_P2E_S1_C3_1_p3 | 3 | P2E_S1_C3.1 | P2E | C3 | 722 | nan | nan | nan | nan |
| t7_P2E_S1_C3_1_p6 | 6 | P2E_S1_C3.1 | P2E | C3 | 361 | nan | nan | nan | nan |
| t7_P2E_S1_C3_2_p2 | 2 | P2E_S1_C3.2 | P2E | C3 | 380 | nan | nan | nan | nan |
| t7_P2E_S1_C3_2_p3 | 3 | P2E_S1_C3.2 | P2E | C3 | 254 | nan | nan | nan | nan |
| t7_P2E_S1_C3_2_p6 | 6 | P2E_S1_C3.2 | P2E | C3 | 127 | nan | nan | nan | nan |
| t7_P2E_S2_C1_1_p2 | 2 | P2E_S2_C1.1 | P2E | C1 | 1089 | nan | nan | nan | nan |
| t7_P2E_S2_C1_1_p3 | 3 | P2E_S2_C1.1 | P2E | C1 | 726 | nan | nan | nan | nan |
| t7_P2E_S2_C1_1_p6 | 6 | P2E_S2_C1.1 | P2E | C1 | 363 | nan | nan | nan | nan |
| t7_P2E_S2_C1_2_p2 | 2 | P2E_S2_C1.2 | P2E | C1 | 368 | nan | nan | nan | nan |
| t7_P2E_S2_C1_2_p3 | 3 | P2E_S2_C1.2 | P2E | C1 | 246 | nan | nan | nan | nan |
| t7_P2E_S2_C1_2_p6 | 6 | P2E_S2_C1.2 | P2E | C1 | 123 | nan | nan | nan | nan |
| t7_P2E_S2_C2_1_p2 | 2 | P2E_S2_C2.1 | P2E | C2 | 1089 | nan | nan | nan | nan |
| t7_P2E_S2_C2_1_p3 | 3 | P2E_S2_C2.1 | P2E | C2 | 726 | nan | nan | nan | nan |
| t7_P2E_S2_C2_1_p6 | 6 | P2E_S2_C2.1 | P2E | C2 | 363 | nan | nan | nan | nan |
| t7_P2E_S2_C2_2_p2 | 2 | P2E_S2_C2.2 | P2E | C2 | 368 | nan | nan | nan | nan |
| t7_P2E_S2_C2_2_p3 | 3 | P2E_S2_C2.2 | P2E | C2 | 246 | nan | nan | nan | nan |
| t7_P2E_S2_C2_2_p6 | 6 | P2E_S2_C2.2 | P2E | C2 | 123 | nan | nan | nan | nan |
| t7_P2E_S2_C3_1_p2 | 2 | P2E_S2_C3.1 | P2E | C3 | 1089 | nan | nan | nan | nan |
| t7_P2E_S2_C3_1_p3 | 3 | P2E_S2_C3.1 | P2E | C3 | 726 | nan | nan | nan | nan |
| t7_P2E_S2_C3_1_p6 | 6 | P2E_S2_C3.1 | P2E | C3 | 363 | nan | nan | nan | nan |
| t7_P2E_S2_C3_2_p2 | 2 | P2E_S2_C3.2 | P2E | C3 | 368 | nan | nan | nan | nan |
| t7_P2E_S2_C3_2_p3 | 3 | P2E_S2_C3.2 | P2E | C3 | 246 | nan | nan | nan | nan |
| t7_P2E_S2_C3_2_p6 | 6 | P2E_S2_C3.2 | P2E | C3 | 123 | nan | nan | nan | nan |
| t7_P2E_S3_C1_1_p2 | 2 | P2E_S3_C1.1 | P2E | C1 | 2069 | nan | nan | nan | nan |
| t7_P2E_S3_C1_1_p3 | 3 | P2E_S3_C1.1 | P2E | C1 | 1380 | nan | nan | nan | nan |
| t7_P2E_S3_C1_1_p6 | 6 | P2E_S3_C1.1 | P2E | C1 | 690 | nan | nan | nan | nan |
| t7_P2E_S3_C1_2_p2 | 2 | P2E_S3_C1.2 | P2E | C1 | 436 | nan | nan | nan | nan |
| t7_P2E_S3_C1_2_p3 | 3 | P2E_S3_C1.2 | P2E | C1 | 291 | nan | nan | nan | nan |
| t7_P2E_S3_C1_2_p6 | 6 | P2E_S3_C1.2 | P2E | C1 | 146 | nan | nan | nan | nan |
| t7_P2E_S3_C2_1_p2 | 2 | P2E_S3_C2.1 | P2E | C2 | 2069 | nan | nan | nan | nan |
| t7_P2E_S3_C2_1_p3 | 3 | P2E_S3_C2.1 | P2E | C2 | 1380 | nan | nan | nan | nan |
| t7_P2E_S3_C2_1_p6 | 6 | P2E_S3_C2.1 | P2E | C2 | 690 | nan | nan | nan | nan |
| t7_P2E_S3_C2_2_p2 | 2 | P2E_S3_C2.2 | P2E | C2 | 436 | nan | nan | nan | nan |
| t7_P2E_S3_C2_2_p3 | 3 | P2E_S3_C2.2 | P2E | C2 | 291 | nan | nan | nan | nan |
| t7_P2E_S3_C2_2_p6 | 6 | P2E_S3_C2.2 | P2E | C2 | 146 | nan | nan | nan | nan |
| t7_P2E_S3_C3_1_p2 | 2 | P2E_S3_C3.1 | P2E | C3 | 2069 | nan | nan | nan | nan |
| t7_P2E_S3_C3_1_p3 | 3 | P2E_S3_C3.1 | P2E | C3 | 1380 | nan | nan | nan | nan |
| t7_P2E_S3_C3_1_p6 | 6 | P2E_S3_C3.1 | P2E | C3 | 690 | nan | nan | nan | nan |
| t7_P2E_S3_C3_2_p2 | 2 | P2E_S3_C3.2 | P2E | C3 | 436 | nan | nan | nan | nan |
| t7_P2E_S3_C3_2_p3 | 3 | P2E_S3_C3.2 | P2E | C3 | 291 | nan | nan | nan | nan |
| t7_P2E_S3_C3_2_p6 | 6 | P2E_S3_C3.2 | P2E | C3 | 146 | nan | nan | nan | nan |
| t7_P2E_S4_C1_1_p2 | 2 | P2E_S4_C1.1 | P2E | C1 | 1976 | nan | nan | nan | nan |
| t7_P2E_S4_C1_1_p3 | 3 | P2E_S4_C1.1 | P2E | C1 | 1317 | nan | nan | nan | nan |
| t7_P2E_S4_C1_1_p6 | 6 | P2E_S4_C1.1 | P2E | C1 | 659 | nan | nan | nan | nan |
| t7_P2E_S4_C1_2_p2 | 2 | P2E_S4_C1.2 | P2E | C1 | 401 | nan | nan | nan | nan |
| t7_P2E_S4_C1_2_p3 | 3 | P2E_S4_C1.2 | P2E | C1 | 267 | nan | nan | nan | nan |
| t7_P2E_S4_C1_2_p6 | 6 | P2E_S4_C1.2 | P2E | C1 | 134 | nan | nan | nan | nan |
| t7_P2E_S4_C2_1_p2 | 2 | P2E_S4_C2.1 | P2E | C2 | 1976 | nan | nan | nan | nan |
| t7_P2E_S4_C2_1_p3 | 3 | P2E_S4_C2.1 | P2E | C2 | 1317 | nan | nan | nan | nan |
| t7_P2E_S4_C2_1_p6 | 6 | P2E_S4_C2.1 | P2E | C2 | 659 | nan | nan | nan | nan |
| t7_P2E_S4_C2_2_p2 | 2 | P2E_S4_C2.2 | P2E | C2 | 401 | nan | nan | nan | nan |
| t7_P2E_S4_C2_2_p3 | 3 | P2E_S4_C2.2 | P2E | C2 | 267 | nan | nan | nan | nan |
| t7_P2E_S4_C2_2_p6 | 6 | P2E_S4_C2.2 | P2E | C2 | 134 | nan | nan | nan | nan |
| t7_P2E_S4_C3_1_p2 | 2 | P2E_S4_C3.1 | P2E | C3 | 1976 | nan | nan | nan | nan |
| t7_P2E_S4_C3_1_p3 | 3 | P2E_S4_C3.1 | P2E | C3 | 1317 | nan | nan | nan | nan |
| t7_P2E_S4_C3_1_p6 | 6 | P2E_S4_C3.1 | P2E | C3 | 659 | nan | nan | nan | nan |
| t7_P2E_S4_C3_2_p2 | 2 | P2E_S4_C3.2 | P2E | C3 | 401 | nan | nan | nan | nan |
| t7_P2E_S4_C3_2_p3 | 3 | P2E_S4_C3.2 | P2E | C3 | 267 | nan | nan | nan | nan |
| t7_P2E_S4_C3_2_p6 | 6 | P2E_S4_C3.2 | P2E | C3 | 134 | nan | nan | nan | nan |
| t7_P2L_S1_C1_1_p2 | 2 | P2L_S1_C1.1 | P2L | C1 | 1996 | nan | nan | nan | nan |
| t7_P2L_S1_C1_1_p3 | 3 | P2L_S1_C1.1 | P2L | C1 | 1331 | nan | nan | nan | nan |
| t7_P2L_S1_C1_1_p6 | 6 | P2L_S1_C1.1 | P2L | C1 | 666 | nan | nan | nan | nan |
| t7_P2L_S1_C1_2_p2 | 2 | P2L_S1_C1.2 | P2L | C1 | 393 | nan | nan | nan | nan |
| t7_P2L_S1_C1_2_p3 | 3 | P2L_S1_C1.2 | P2L | C1 | 262 | nan | nan | nan | nan |
| t7_P2L_S1_C1_2_p6 | 6 | P2L_S1_C1.2 | P2L | C1 | 131 | nan | nan | nan | nan |
| t7_P2L_S1_C2_1_p2 | 2 | P2L_S1_C2.1 | P2L | C2 | 1996 | nan | nan | nan | nan |
| t7_P2L_S1_C2_1_p3 | 3 | P2L_S1_C2.1 | P2L | C2 | 1331 | nan | nan | nan | nan |
| t7_P2L_S1_C2_1_p6 | 6 | P2L_S1_C2.1 | P2L | C2 | 666 | nan | nan | nan | nan |
| t7_P2L_S1_C2_2_p2 | 2 | P2L_S1_C2.2 | P2L | C2 | 393 | nan | nan | nan | nan |
| t7_P2L_S1_C2_2_p3 | 3 | P2L_S1_C2.2 | P2L | C2 | 262 | nan | nan | nan | nan |
| t7_P2L_S1_C2_2_p6 | 6 | P2L_S1_C2.2 | P2L | C2 | 131 | nan | nan | nan | nan |
| t7_P2L_S1_C3_1_p2 | 2 | P2L_S1_C3.1 | P2L | C3 | 1996 | nan | nan | nan | nan |
| t7_P2L_S1_C3_1_p3 | 3 | P2L_S1_C3.1 | P2L | C3 | 1331 | nan | nan | nan | nan |
| t7_P2L_S1_C3_1_p6 | 6 | P2L_S1_C3.1 | P2L | C3 | 666 | nan | nan | nan | nan |
| t7_P2L_S1_C3_2_p2 | 2 | P2L_S1_C3.2 | P2L | C3 | 393 | nan | nan | nan | nan |
| t7_P2L_S1_C3_2_p3 | 3 | P2L_S1_C3.2 | P2L | C3 | 262 | nan | nan | nan | nan |
| t7_P2L_S1_C3_2_p6 | 6 | P2L_S1_C3.2 | P2L | C3 | 131 | nan | nan | nan | nan |
| t7_P2L_S2_C1_1_p2 | 2 | P2L_S2_C1.1 | P2L | C1 | 1839 | nan | nan | nan | nan |
| t7_P2L_S2_C1_1_p3 | 3 | P2L_S2_C1.1 | P2L | C1 | 1226 | nan | nan | nan | nan |
| t7_P2L_S2_C1_1_p6 | 6 | P2L_S2_C1.1 | P2L | C1 | 613 | nan | nan | nan | nan |
| t7_P2L_S2_C1_2_p2 | 2 | P2L_S2_C1.2 | P2L | C1 | 458 | nan | nan | nan | nan |
| t7_P2L_S2_C1_2_p3 | 3 | P2L_S2_C1.2 | P2L | C1 | 305 | nan | nan | nan | nan |
| t7_P2L_S2_C1_2_p6 | 6 | P2L_S2_C1.2 | P2L | C1 | 153 | nan | nan | nan | nan |
| t7_P2L_S2_C2_1_p2 | 2 | P2L_S2_C2.1 | P2L | C2 | 1839 | nan | nan | nan | nan |
| t7_P2L_S2_C2_1_p3 | 3 | P2L_S2_C2.1 | P2L | C2 | 1226 | nan | nan | nan | nan |
| t7_P2L_S2_C2_1_p6 | 6 | P2L_S2_C2.1 | P2L | C2 | 613 | nan | nan | nan | nan |
| t7_P2L_S2_C2_2_p2 | 2 | P2L_S2_C2.2 | P2L | C2 | 458 | nan | nan | nan | nan |
| t7_P2L_S2_C2_2_p3 | 3 | P2L_S2_C2.2 | P2L | C2 | 305 | nan | nan | nan | nan |
| t7_P2L_S2_C2_2_p6 | 6 | P2L_S2_C2.2 | P2L | C2 | 153 | nan | nan | nan | nan |
| t7_P2L_S2_C3_1_p2 | 2 | P2L_S2_C3.1 | P2L | C3 | 1839 | nan | nan | nan | nan |
| t7_P2L_S2_C3_1_p3 | 3 | P2L_S2_C3.1 | P2L | C3 | 1226 | nan | nan | nan | nan |
| t7_P2L_S2_C3_1_p6 | 6 | P2L_S2_C3.1 | P2L | C3 | 613 | nan | nan | nan | nan |
| t7_P2L_S2_C3_2_p2 | 2 | P2L_S2_C3.2 | P2L | C3 | 458 | nan | nan | nan | nan |
| t7_P2L_S2_C3_2_p3 | 3 | P2L_S2_C3.2 | P2L | C3 | 305 | nan | nan | nan | nan |
| t7_P2L_S2_C3_2_p6 | 6 | P2L_S2_C3.2 | P2L | C3 | 153 | nan | nan | nan | nan |
| t7_P2L_S3_C1_1_p2 | 2 | P2L_S3_C1.1 | P2L | C1 | 1934 | nan | nan | nan | nan |
| t7_P2L_S3_C1_1_p3 | 3 | P2L_S3_C1.1 | P2L | C1 | 1290 | nan | nan | nan | nan |
| t7_P2L_S3_C1_1_p6 | 6 | P2L_S3_C1.1 | P2L | C1 | 645 | nan | nan | nan | nan |
| t7_P2L_S3_C1_2_p2 | 2 | P2L_S3_C1.2 | P2L | C1 | 426 | nan | nan | nan | nan |
| t7_P2L_S3_C1_2_p3 | 3 | P2L_S3_C1.2 | P2L | C1 | 284 | nan | nan | nan | nan |
| t7_P2L_S3_C1_2_p6 | 6 | P2L_S3_C1.2 | P2L | C1 | 142 | nan | nan | nan | nan |
| t7_P2L_S3_C2_1_p2 | 2 | P2L_S3_C2.1 | P2L | C2 | 1934 | nan | nan | nan | nan |
| t7_P2L_S3_C2_1_p3 | 3 | P2L_S3_C2.1 | P2L | C2 | 1290 | nan | nan | nan | nan |
| t7_P2L_S3_C2_1_p6 | 6 | P2L_S3_C2.1 | P2L | C2 | 645 | nan | nan | nan | nan |
| t7_P2L_S3_C2_2_p2 | 2 | P2L_S3_C2.2 | P2L | C2 | 426 | nan | nan | nan | nan |
| t7_P2L_S3_C2_2_p3 | 3 | P2L_S3_C2.2 | P2L | C2 | 284 | nan | nan | nan | nan |
| t7_P2L_S3_C2_2_p6 | 6 | P2L_S3_C2.2 | P2L | C2 | 142 | nan | nan | nan | nan |
| t7_P2L_S3_C3_1_p2 | 2 | P2L_S3_C3.1 | P2L | C3 | 1934 | nan | nan | nan | nan |
| t7_P2L_S3_C3_1_p3 | 3 | P2L_S3_C3.1 | P2L | C3 | 1290 | nan | nan | nan | nan |
| t7_P2L_S3_C3_1_p6 | 6 | P2L_S3_C3.1 | P2L | C3 | 645 | nan | nan | nan | nan |
| t7_P2L_S3_C3_2_p2 | 2 | P2L_S3_C3.2 | P2L | C3 | 426 | nan | nan | nan | nan |
| t7_P2L_S3_C3_2_p3 | 3 | P2L_S3_C3.2 | P2L | C3 | 284 | nan | nan | nan | nan |
| t7_P2L_S3_C3_2_p6 | 6 | P2L_S3_C3.2 | P2L | C3 | 142 | nan | nan | nan | nan |
| t7_P2L_S4_C1_1_p2 | 2 | P2L_S4_C1.1 | P2L | C1 | 1953 | nan | nan | nan | nan |
| t7_P2L_S4_C1_1_p3 | 3 | P2L_S4_C1.1 | P2L | C1 | 1302 | nan | nan | nan | nan |
| t7_P2L_S4_C1_1_p6 | 6 | P2L_S4_C1.1 | P2L | C1 | 651 | nan | nan | nan | nan |
| t7_P2L_S4_C1_2_p2 | 2 | P2L_S4_C1.2 | P2L | C1 | 357 | nan | nan | nan | nan |
| t7_P2L_S4_C1_2_p3 | 3 | P2L_S4_C1.2 | P2L | C1 | 238 | nan | nan | nan | nan |
| t7_P2L_S4_C1_2_p6 | 6 | P2L_S4_C1.2 | P2L | C1 | 119 | nan | nan | nan | nan |
| t7_P2L_S4_C2_1_p2 | 2 | P2L_S4_C2.1 | P2L | C2 | 1953 | nan | nan | nan | nan |
| t7_P2L_S4_C2_1_p3 | 3 | P2L_S4_C2.1 | P2L | C2 | 1302 | nan | nan | nan | nan |
| t7_P2L_S4_C2_1_p6 | 6 | P2L_S4_C2.1 | P2L | C2 | 651 | nan | nan | nan | nan |
| t7_P2L_S4_C2_2_p2 | 2 | P2L_S4_C2.2 | P2L | C2 | 357 | nan | nan | nan | nan |
| t7_P2L_S4_C2_2_p3 | 3 | P2L_S4_C2.2 | P2L | C2 | 238 | nan | nan | nan | nan |
| t7_P2L_S4_C2_2_p6 | 6 | P2L_S4_C2.2 | P2L | C2 | 119 | nan | nan | nan | nan |
| t7_P2L_S4_C3_1_p2 | 2 | P2L_S4_C3.1 | P2L | C3 | 1953 | nan | nan | nan | nan |
| t7_P2L_S4_C3_1_p3 | 3 | P2L_S4_C3.1 | P2L | C3 | 1302 | nan | nan | nan | nan |
| t7_P2L_S4_C3_1_p6 | 6 | P2L_S4_C3.1 | P2L | C3 | 651 | nan | nan | nan | nan |
| t7_P2L_S4_C3_2_p2 | 2 | P2L_S4_C3.2 | P2L | C3 | 357 | nan | nan | nan | nan |
| t7_P2L_S4_C3_2_p3 | 3 | P2L_S4_C3.2 | P2L | C3 | 238 | nan | nan | nan | nan |
| t7_P2L_S4_C3_2_p6 | 6 | P2L_S4_C3.2 | P2L | C3 | 119 | nan | nan | nan | nan |