# Vídeo (E4, E5a, E5) — preliminar (D23); energia estimada pelo PMIC (D19)

## T2b_20261130: por configuração (mediana das execuções)

| config | otimizacoes | extrator | execucoes | fps | fps_ic95 | p50_quadro_ms | p50_quadro_ms_ic95 | p95_quadro_ms | p95_quadro_ms_ic95 | p_media_w | p_media_w_ic95 | j_quadro | j_quadro_ic95 | j_identificacao | j_identificacao_ic95 | j_pessoa | j_pessoa_ic95 | temp_max_c | temp_max_c_ic95 | rss_mb | rss_mb_ic95 | ext_inf_ms_extracao | ext_inf_ms_extracao_ic95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sistema_resposta | O1+O2 | mbf | 5 | 50.46 | [50.26; 50.75] | 17.05 | [16.97; 17.15] | 39.04 | [38.43; 39.24] | 5.583 | [5.523; 5.821] | 0.1106 | [0.1092; 0.1158] | 2.171 | [2.147; 2.276] | 9.304 | [9.203; 9.937] | 67.2 | [67.2; 68.3] | 1245 | [1244; 1246] | 18.09 | [17.82; 18.72] |
| sistema_vazao | O1+O2+O3 | mbf | 5 | 55.02 | [54.77; 55.28] | 17.61 | [17.55; 17.73] | 82.75 | [78.61; 83.03] | 5.69 | [5.434; 5.768] | 0.1032 | [0.09825; 0.1048] | 2.096 | [1.991; 2.125] | 8.85 | [8.452; 8.973] | 67.2 | [66.65; 67.75] | 2295 | [2295; 2295] | 70.24 | [69.47; 70.79] |

## T2b_20261130: tempo médio por quadro de cada etapa (ms; mediana das execuções)

| config | det_pre_ms_quadro | det_inf_ms_quadro | det_pos_ms_quadro | rastreio_ms_quadro | alinh_ms_quadro | fila_ms_quadro | ext_pre_ms_quadro | ext_inf_ms_quadro | ext_pos_ms_quadro | busca_ms_quadro | decisao_ms_quadro | soma_etapas_ms_quadro | quadro_medio_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sistema_resposta | 3.35 | 14.96 | 0.206 | 0.061 | 0.019 | 0 | 0.01 | 0.92 | 0.004 | 0.019 | 0 | 19.58 | 19.62 |
| sistema_vazao | 4.066 | 13.62 | 0.201 | 0.066 | 0.019 | 4.34 | 0.012 | 3.459 | 0.01 | 0.045 | 0.001 | 21.53 | 26.09 |
