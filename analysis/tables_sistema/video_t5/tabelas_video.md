# Vídeo (E4, E5a, E5) — preliminar (D23); energia estimada pelo PMIC (D19)

## T5_20261130: por configuração (mediana das execuções)

| config | otimizacoes | extrator | execucoes | fps | fps_ic95 | p50_quadro_ms | p50_quadro_ms_ic95 | p95_quadro_ms | p95_quadro_ms_ic95 | p_media_w | p_media_w_ic95 | j_quadro | j_quadro_ic95 | j_identificacao | j_identificacao_ic95 | j_pessoa | j_pessoa_ic95 | temp_max_c | temp_max_c_ic95 | rss_mb | rss_mb_ic95 | ext_inf_ms_extracao | ext_inf_ms_extracao_ic95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sistema_resposta | O1+O2 | mbf | 30 | 49.32 | [49.1; 49.56] | 17.2 | [17.15; 17.35] | 39.88 | [39.49; 39.95] | 5.709 | [5.653; 5.778] | 0.116 | [0.1147; 0.1181] | 2.286 | [2.259; 2.321] | 9.944 | [9.822; 10.15] | 74.9 | [74.9; 75.45] | 1245 | [1245; 1245] | 18.41 | [18.19; 18.49] |
| sistema_vazao | O1+O2+O3 | mbf | 30 | 53.89 | [52.98; 54.38] | 18.06 | [17.74; 18.21] | 83.8 | [82.71; 84.5] | 5.646 | [5.568; 5.666] | 0.1046 | [0.1038; 0.1061] | 2.122 | [2.102; 2.152] | 9.049 | [8.954; 9.139] | 73.25 | [72.7; 73.8] | 2295 | [2295; 2296] | 71.72 | [71.17; 72.32] |

## T5_20261130: tempo médio por quadro de cada etapa (ms; mediana das execuções)

| config | det_pre_ms_quadro | det_inf_ms_quadro | det_pos_ms_quadro | rastreio_ms_quadro | alinh_ms_quadro | fila_ms_quadro | ext_pre_ms_quadro | ext_inf_ms_quadro | ext_pos_ms_quadro | busca_ms_quadro | decisao_ms_quadro | soma_etapas_ms_quadro | quadro_medio_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sistema_resposta | 3.382 | 15.4 | 0.21 | 0.062 | 0.019 | 0 | 0.01 | 0.933 | 0.004 | 0.019 | 0 | 20.04 | 20.08 |
| sistema_vazao | 4.139 | 13.95 | 0.203 | 0.067 | 0.019 | 4.404 | 0.012 | 3.536 | 0.009 | 0.044 | 0.001 | 21.95 | 26.58 |
