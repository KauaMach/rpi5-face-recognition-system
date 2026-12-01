# Protocolo de medição (PROTOCOLO.md) — CONGELADO (F6-T2, 29/11/2026; D23)

**Estado:** congelado no F6-T2 em 29/11/2026, com os valores do piloto curto (`analysis/piloto.md`; D23, D29). Antes era o rascunho do F0-T4 (28/11/2026). Os valores foram definidos no F6-T1 e congelados no F6-T2, com o commit `F6-T2: protocolo congelado`. Depois do congelamento, qualquer mudança exige registro e aprovação do autor; resultados de antes e de depois da mudança não se misturam (plano, §0, regra 10).

## 1. Condições fixas (RNF5; plano, §3.1 e F1-T2)

- Raspberry Pi 5 de 8 GB, com o mesmo cartão em todo o estudo (D16).
- Sistema em modo console (`multi-user.target`).
- Fonte de 27 W; Active Cooler na condição padrão (a condição sem refrigeração ativa do E6 segue a D8).
- Ethernet, com Wi-Fi e Bluetooth desligados.
- Governador `performance` em todas as políticas da CPU.
- **Nada mais roda no Pi durante uma medição:** sem SSH em laço, `htop`, cópias ou `pip`. O término é conferido no máximo a cada 10 min, pelo arquivo `FIM` (plano, §0, regra 7).
- Medição só com a árvore Git limpa; o manifesto registra o commit (`GIT_COMMIT`).
- Temperatura ambiente anotada no início de cada sessão (obrigatória no E6).

## 2. Parâmetros fixados no piloto (F6-T1)

| Parâmetro | Como fixar (plano, F6-T1) | Valor |
| --- | --- | --- |
| W (aquecimento) | 5 execuções × 1.000 iterações; W = primeira iteração em que a mediana móvel (janela de 20) fica a ±2% da mediana final, mais 50% de folga | **29 iterações** (W da execução = 19 em todas; ⌈1,5 × 19⌉) |
| M (iterações medidas por execução) | menor M que dá IC95% da mediana da execução dentro de ±1% | **200 iterações** (mínimo pela regra: 20; D29) |
| Repetições | fixadas pela D23 para o microbenchmark; vídeo: 5 por nível (E5) e 30 por modo no sistema (T5) | **10** por configuração no microbenchmark (D23) |
| T₀ | temperatura ociosa estável + 5 °C, medida | **63 °C** (ociosa média 57,9 °C no F1-T6 + 5 °C) |
| Espera entre execuções | até a temperatura voltar a T₀ | **até T₀, no máximo 300 s; acima disso a execução roda e fica inválida** |
| Custo do sysmon (P4) | mediana com e sem sysmon; diferença < 1% | **+0,78%** (MBF ORT FP32, 4 threads): ok |
| `allow_spinning` do ONNX Runtime | 0 ou 1: menor p50 com acurácia LFW igual | **1** (p50 16,75 ms contra 17,27 ms com 0) |
| Ativação INT8 do ONNX Runtime | `QUInt8` ou `QInt8`: menor p50 com acurácia LFW igual | **QUInt8** (saídas idênticas às do QInt8 no Pi, I5; D29) |
| Energia estimada (PMIC) | potência ociosa; janela ≥ 60 s; intervalo real de amostragem (I10) | **ociosa 2,699 W (estimada pelo PMIC, F1-T6); janela ≥ 60 s; 1,01 amostra/s** |
| Duração de E1–E6 | estimada com os valores acima, para revisar o cronograma | **E1: 57 configurações × 10 = 570 execuções; cerca de 5 h** |

## 3. Execução

- Cada execução roda em processo novo: carrega o modelo, descarta W iterações e mede M iterações sobre `bench_inputs.json`, em ciclo.
- A ordem das execuções é sorteada com semente registrada.
- Antes de cada execução, espera até T₀; o `get_throttled` é lido antes e depois.
- O *runner* retoma de onde parou (não repete `run_id` concluído) e grava `FIM` ao terminar.
- O manifesto registra as variáveis de ambiente e as opções dos motores:
  - `OMP_NUM_THREADS` e `OPENBLAS_NUM_THREADS` (= 1 na busca, F5-T2);
  - ONNX Runtime: `intra_op_num_threads` = n, `inter_op_num_threads` = 1, execução sequencial, otimização de grafo `ORT_ENABLE_ALL`, `allow_spinning` = 1;
  - NCNN: `num_threads` = n, Vulkan desligado, FP16 desligado em todas as condições (armazenamento, aritmética e *packed*), `use_int8_inference` conforme a precisão.

## 4. Descarte

Toda execução descartada fica registrada, com o motivo, em `execucoes.csv`:

- bit atual de *throttling* (bits 0–3) ou bit novo de "ocorreu" (bits 16–19) durante a execução;
- temperatura inicial acima de T₀;
- exceção ou interrupção (refeita no máximo 1 vez, S3);
- atividade de *swap* (C1).

Nenhuma execução sai da análise sem registro. Medianas de execução a mais de 3 MAD da mediana do grupo são sinalizadas e investigadas (plano, §7.6).

## 5. Energia estimada pelo PMIC (D19)

- `pmic_w` = soma de tensão × corrente dos trilhos do `vcgencmd pmic_read_adc`, lida pelo sysmon a cerca de 1 Hz.
- E = Σ P·Δt, por trapézios, com Δt medido; janela ≥ 60 s, com corte de 5 s em cada borda. Energia incremental = E − P ociosa · T.
- Sempre rotulada "estimada pelo PMIC". Serve para comparar configurações entre si, não como consumo absoluto (RC7).
- Potência ociosa medida no início de cada sessão; variação ≤ 5% entre sessões (C4).

## 6. Estatística (plano, §7.3)

- Unidade de análise: a mediana de cada execução.
- IC95% por *bootstrap* percentil, com 10.000 reamostragens e semente registrada.
- Comparações: Mann–Whitney com correção de Holm por família; tamanho de efeito pelo delta de Cliff e pela razão das medianas.
- H1: ANOVA sobre log(mediana da execução), com motor, precisão e interação.
- Acurácia: diferença INT8 − FP32 por *bootstrap* pareado de identidades.

## 7. Regras de decisão (propostas; D10; congelar no F6-T2)

| Hipótese | Sustentada se |
| --- | --- |
| H1 | O η² parcial do motor é maior que o da precisão em todos os modelos (E1). Se não for em todos, relatar por modelo |
| H2 | A redução de latência do extrator fica abaixo de 30% (IC relatado; ganho nulo ou negativo também conta) e a perda de TPIR a FPIR de 1% (N = 10³) fica ≤ 1 p.p. (E1 + E3) |
| H3 | De O1+O2 para O1+O2+O3, o FPS aumenta (Holm, p < 0,05) e o p95 por quadro fica ≤ 1,20 × o de O1+O2 (E5) |
| H5 | N\* > 10⁴, com c medido e tₐ medido (D6 = b). Complemento, sem veredito: em 10⁶, relatar se o filtro compensa com busca exaustiva e com HNSW |
| H7 | Sem refrigeração ativa (D8): bit de *throttling* em todas as repetições e FPS dos 5 min finais menor que o dos 2 min iniciais (IC95% sem sobreposição). Com cooler: sem *throttling* e FPS estável (±5%) |
| Recomendação | Entre as configurações do E5 com O1+O2+O3, a de menor J/pessoa estimado cujo FNIR a FPIR de 1% (E3, N = 10³) fique a até 1 p.p. do melhor; empate decidido pelo maior FPS |

Resultado contrário também é resultado ("não sustentada"); sem dado suficiente, "inconclusiva", com o motivo.

## 8. Testes do sistema (T0–T3), fixados antes de rodar (D41–D43)

O sistema usa a configuração já recomendada: SCRFD-500M INT8 no NCNN (entrada 480×384), MBF FP32 no ONNX Runtime, rastreamento com extração no nascimento da trilha e a cada K = 15 quadros, busca exaustiva por cosseno e τ = 0,381786. τ e K não são ajustados nos testes. Sessão S1 do ChokePoint: só cadastro; S2, S3 e S4 (câmeras C1, C2 e C3): só teste.

| Teste | Onde | O que mede | Critério |
| --- | --- | --- | --- |
| T0 regressão | notebook | o código refatorado reproduz os `trilhas_*.csv` de `results/E4acc_20261129/` | igualdade exata |
| T1 cadastro | Pi, 5 repetições, sequencial, 4 threads, T₀ = 63 °C | tempo por imagem e por pessoa (p50, p95, por etapa), falhas de detecção, cadastros com a pessoa errada (conferidos depois pelos olhos anotados), tempo para montar a galeria (12 pessoas do ChokePoint + 1.000 do CelebA, 5 imagens cada), tamanho do arquivo, RSS, cosseno com a galeria de referência | descritivo |
| T2a reconhecimento | notebook | por trilha: FNIR, FPIR e trocas de identidade (IC exato de Clopper–Pearson), por câmera e por passagem; quadros até a primeira decisão e até a decisão final | descritivo; erros são resultado |
| T2b tempo e energia | Pi, 5 repetições de 70 s, W = 29, T₀ = 63 °C | FPS, p50 e p95 por quadro e energia estimada nos modos "resposta" (O1+O2) e "vazão" (O1+O2+O3, 3:1) | a até 5% do E5 |
| T3 demonstração | Pi (registro) + notebook (desenho) | uma passada do modo "vazão" em P1E_S3_C1 com caixas, trilhas, decisões e tempos | material publicado com rostos borrados; vídeo fora do Git |

Descarte: o mesmo da seção 4.

## 9. Testes ampliados (T4–T6), fixados antes de rodar (D46–D48)

Mesmo sistema e mesmos parâmetros da seção 8 (τ = 0,381786, K = 15), sem ajuste. A hipótese térmica sem refrigeração ativa (H7 nesta numeração) sai do escopo: exige intervenção física na placa e fica como trabalho futuro.

| Teste | Onde | O que mede | Critério |
| --- | --- | --- | --- |
| T4 vídeo ampliado | Pi, modo "vazão", uma passada por vídeo com registro, T₀ = 63 °C | todos os vídeos anotados do ChokePoint fora do cadastro: P1E S2–S4, P1L S1–S4 (outro sentido), P2E e P2L S1–S4 (outra porta), câmeras C1–C3; galeria do T1. Por trilha: nome certo, nome errado, cadastrado não reconhecido, desconhecido aceito (IC exato), por cena, câmera e passagem; por quadro: fração com o nome certo e erro por largura do rosto; tempo até o nome certo numa câmera de 30 quadros/s (quadros × 33,3 ms + latência medida do quadro); rostos e pessoas identificadas por quadro; FPS e latência por vídeo | descritivo; erros são resultado |
| T5 repetição estendida | Pi, como o T2b, 30 repetições por modo | FPS, p50, p95 e energia estimada nos dois modos, com IC95% | descritivo; a até 5% do T2b |
| T6 réplica em outra base | notebook (as decisões não dependem da máquina) | VidTIMIT (43 pessoas, Zenodo 158963): 22 cadastradas (semente 20261130) com 5 quadros da frase `sa1`, galeria do T1 + 22; teste na rotação da cabeça das sessões 2 e 3 (rosto de frente a perfil) e nas frases restantes; por vídeo e por quadro, como no T4 | descritivo |
| Equidade | notebook | CelebA, N = 1.000, k = 1 e 5: FNIR e FPIR por gênero com limiar global × limiar pelo grupo da identidade candidata | descritivo |

## 10. Taxa de processamento (T7), fixada antes de rodar (D49)

Uma câmera entrega no máximo 30 quadros/s; o sistema processa mais que isso (seção 9), e uma pessoa fica de 1 a 3 s diante da câmera. O T7 mede quanto acerto e quanta energia custam processar menos quadros (1 de cada p: 30, 15, 10 e 5 quadros/s), com o mesmo sistema (τ, K = 15 quadros processados, galeria do T1).

| Teste | Onde | O que mede | Critério |
| --- | --- | --- | --- |
| T7a acerto × taxa | notebook | os vídeos do T4 com p = 2, 3 e 6 (p = 1 é o próprio T4): nome certo, nome errado, desconhecido aceito, quadros com o nome certo e tempo até o nome certo (quadros da câmera × 33,3 ms), nos vídeos presentes em todas as taxas | descritivo |
| T7b energia × taxa | Pi, 5 execuções de 70 s, W = 29, T₀ = 63 °C | o sistema no ritmo da câmera (espera ociosa até o próximo quadro chegar): modo "resposta" a 30, 15, 10 e 5 quadros/s e modo "vazão" a 30; potência média e energia estimadas pelo PMIC, por segundo e por pessoa, e p95 por quadro | taxa recomendada: a menor cujo acerto por trilha (T7a) não caia em relação a 30 quadros/s e cujo tempo até o nome (p95) fique abaixo de 1 s |

## 11. Estabilidade térmica do sistema (T8), fixada antes de rodar (D50)

O E6 (30 min, ventoinha) rodou com o executor de *benchmark* anterior ao sistema. O T8 repete a carga contínua com o código do sistema, no mesmo ambiente do T5, para que a estabilidade e a vazão sejam comparáveis entre si.

| Teste | Onde | O que mede | Critério |
| --- | --- | --- | --- |
| T8 carga contínua | Pi, modo "vazão" (o de maior carga), 3 execuções de 30 min, partida pelo platô ocioso (D38), ventoinha | FPS por janela de 10 s, temperatura máxima, frequência mínima, bits de *throttling*, CPU por núcleo e potência estimada pelo PMIC | estável: sem *throttling* novo e FPS dos 5 min finais a ±5% dos 2 min iniciais; FPS dos 2 min iniciais a até 5% do T5 |

## 12. Sensibilidade a quem é cadastrado (T9), fixada antes da análise (D52)

As 25 pessoas da porta 1 foram divididas uma vez só (12 cadastradas e 13 desconhecidas). O T9 mede quanto o resultado do vídeo depende dessa divisão, sem rodar os modelos de novo para cada divisão.

| Teste | Onde | O que mede | Critério |
| --- | --- | --- | --- |
| T9 sorteios | notebook (as decisões não dependem da máquina) | cadastro das 25 pessoas pelo próprio sistema (5 quadros de P1E_S1_C1; os 12 do T1 com os mesmos quadros); uma passada nos 69 vídeos guardando os embeddings de cada extração; para 50 sorteios (semente 20261201) de 12 cadastrados entre as 25, galeria = 12 sorteados + os 1.000 distratores do T1, τ = 0,381786, K = 15. Por sorteio: acerto por trilha de cadastrados, trilhas com nome errado e trilhas de desconhecidos aceitas, na decisão final e em qualquer momento da trilha | descritivo (mínimo, mediana e máximo entre os sorteios); a divisão original tem de reproduzir o T4 |

## 13. Câmera real (T10), fixada antes de rodar (D56)

Os testes anteriores usam quadros já decodificados na memória. O T10 mede o sistema com a câmera CSI do Pi 5 (IMX219, Camera Module v2), lida pelo `rpicam-vid` (YUV420, 640×480, 30 quadros/s, campo inteiro do sensor), filmando um monitor que toca, em repetição, o trecho de 1.200 quadros de P1E_S2_C1 (o mesmo do T5 e do T7b). Sem pessoas reais diante da câmera.

| Teste | Onde | O que mede | Critério |
| --- | --- | --- | --- |
| T10 câmera real | Pi, modo "resposta" (sessão quadro a quadro), 5 execuções de 70 s, W = 29, T₀ = 63 °C, ventoinha | FPS processado, quadros perdidos pela câmera (carimbos do `rpicam-vid`), tempo por quadro de leitura, conversão e processamento (p50, p95), fração de quadros acima de 33,3 ms, CPU, potência estimada pelo PMIC e temperatura | o sistema acompanha a câmera (RNF2) se processar em média 30 quadros/s ± 5% sem perder quadros por atraso; compara-se com o T7b (vídeo em memória, no ritmo de 30 quadros/s). O acerto não é medido (a câmera filma uma tela) |
