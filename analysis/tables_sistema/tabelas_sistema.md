# Testes do sistema (T1, T2a, T2b) — energia estimada pelo PMIC

## T1 — cadastro (tempos: mediana das execuções)

| medida | p50_ms | p95_ms |
|---|---|---|
| detecção | 60.43 | 73.91 |
| alinhamento | 0.39 | 0.46 |
| extração | 17.17 | 27.11 |
| total por imagem | 79.5 | 97.33 |
| por pessoa (até 5 imagens) | 404.04 | 452.08 |
| template | 0.11 | 0.11 |

| index | valor |
|---|---|
| execucoes_validas | 5.0 |
| identidades | 1012.0 |
| cadastradas | 1012.0 |
| imagens | 5060.0 |
| falhas_deteccao | 5.0 |
| ck_imagens_avaliadas | 60.0 |
| ck_pessoa_errada | 0.0 |
| t_galeria_s_mediana | 418.493999461 |
| t_galeria_s_min | 414.361359937 |
| t_galeria_s_max | 419.788137508 |
| t_leitura_s_mediana | 1.914838401 |
| tamanho_galeria_kb | 2076.654296875 |
| rss_pico_mb | 239.3125 |
| cos_ref_chokepoint_mediana | 0.9840522408485413 |
| cos_ref_chokepoint_min | 0.9612954258918762 |
| cos_ref_celeba_mediana | 0.9841261804103851 |
| cos_ref_celeba_min | 0.7655962705612183 |
| identidades_so_no_sistema | 2.0 |

## T2b — sistema × E5 (MBF; mediana de 5 execuções; energia estimada pelo PMIC)

| modo | otimizacoes | fps | fps_e5 | dif_fps_pct | p50_ms | p95_ms | p95_e5 | dif_p95_pct | j_pessoa | j_pessoa_e5 | temp_max_c | dentro_de_5pct |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| resposta | O1+O2 | 50.46 | 48.89 | 3.23 | 17.05 | 39.04 | 39.86 | -2.05 | 9.3 | 9.76 | 67.2 | True |
| vazão | O1+O2+O3 | 55.02 | 53.59 | 2.68 | 17.61 | 82.75 | 82.77 | -0.02 | 8.85 | 8.69 | 67.2 | True |
