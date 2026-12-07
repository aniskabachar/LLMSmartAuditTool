# emb_unixcoder8

- data: datasets/tool_results/union_emb_unixcoder8_tools.json; features compact+emb; cost both (λ = 0.02); 7 analysers; 365 vulnerable contracts; runs per method: 3

## Category level (micro-averaged over 9 categories × contracts; 95% project-cluster bootstrap CI)

| Method | Score ± seed sd | Precision [CI] | Recall [CI] | F1 [CI] | F2 | FPR | FNR | MCC | Tokens | Latency (s) | Tokens / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PPO | 0.757 ± 0.007 | 0.417 [0.385, 0.447] | 0.905 [0.868, 0.934] | 0.571 [0.538, 0.602] | 0.733 | 0.158 | 0.095 | 0.548 | 2,039 | 4.0 | 2,253 |
| SL-subset-28f | 0.739 ± 0.004 | 0.381 [0.354, 0.407] | 0.896 [0.860, 0.926] | 0.535 [0.504, 0.562] | 0.705 | 0.182 | 0.104 | 0.511 | 2,107 | 5.0 | 2,351 |
| always slither | 0.507 ± 0.000 | 0.252 | 0.685 | 0.369 | 0.510 | 0.254 | 0.315 | 0.295 | 0 | 6.0 | 0 |
| always llm_ba | 0.707 ± 0.000 | 0.406 | 0.844 | 0.549 | 0.694 | 0.154 | 0.156 | 0.514 | 1,802 | 3.1 | 2,136 |
| always llm_ba_med | 0.730 ± 0.000 | 0.376 | 0.907 | 0.532 | 0.707 | 0.188 | 0.093 | 0.510 | 2,554 | 4.7 | 2,817 |
| always llm_ba_dasp | 0.702 ± 0.000 | 0.395 | 0.847 | 0.538 | 0.689 | 0.162 | 0.153 | 0.505 | 2,114 | 2.6 | 2,497 |
| always llm_qwen_ba | 0.595 ± 0.000 | 0.290 | 0.753 | 0.419 | 0.571 | 0.230 | 0.247 | 0.363 | 1,953 | 4.5 | 2,592 |
| always llm_qwen_think | 0.601 ± 0.000 | 0.295 | 0.759 | 0.425 | 0.577 | 0.227 | 0.241 | 0.370 | 1,953 | 6.2 | 2,574 |
| always llm_qwen_dasp | 0.689 ± 0.000 | 0.345 | 0.849 | 0.491 | 0.657 | 0.202 | 0.151 | 0.456 | 2,303 | 3.4 | 2,712 |
| all analysers | 0.678 ± 0.000 | 0.190 [0.180, 0.200] | 0.973 [0.950, 0.989] | 0.317 [0.303, 0.333] | 0.533 | 0.520 | 0.027 | 0.288 | 12,680 | 30.5 | 13,037 |
| oracle | 0.872 ± 0.000 | 0.585 [0.538, 0.636] | 0.973 [0.950, 0.989] | 0.730 [0.692, 0.770] | 0.859 | 0.086 | 0.027 | 0.718 | 1,660 | 3.5 | 1,707 |

## Location level (function-level ground truth)

| Method | Loc. precision | Loc. recall | Loc. F1 [CI] | Vulnerable contracts with a correctly located finding |
|---|---|---|---|---|
| PPO | 0.543 | 0.157 | 0.243 [0.218, 0.271] | 86% |
| SL-subset-28f | 0.489 | 0.171 | 0.254 [0.229, 0.281] | 85% |
| always slither | 0.413 | 0.367 | 0.389 | 68% |
| always llm_ba | 0.487 | 0.113 | 0.184 | 80% |
| always llm_ba_med | 0.472 | 0.122 | 0.194 | 86% |
| always llm_ba_dasp | 0.532 | 0.125 | 0.202 | 81% |
| always llm_qwen_ba | 0.395 | 0.136 | 0.202 | 72% |
| always llm_qwen_think | 0.403 | 0.137 | 0.205 | 70% |
| always llm_qwen_dasp | 0.493 | 0.165 | 0.247 | 79% |
| all analysers | 0.346 | 0.478 | 0.401 [0.387, 0.411] | 97% |
| oracle | 0.640 | 0.168 | 0.266 [0.232, 0.305] | 91% |

## PPO minus method (detection score; two-sided cluster bootstrap; Holm-adjusted)

| Method | Δ score [95% CI] | Cohen's d_z | p | p (Holm) |
|---|---|---|---|---|
| SL-subset-28f | +0.018 [+0.003, +0.033] | +0.12 | 0.017 | 0.034 |
| always slither | +0.250 [+0.207, +0.290] | +0.64 | < 0.001 | < 0.001 |
| always llm_ba | +0.050 [+0.023, +0.077] | +0.20 | < 0.001 | < 0.001 |
| always llm_ba_med | +0.027 [+0.005, +0.047] | +0.12 | 0.020 | 0.034 |
| always llm_ba_dasp | +0.055 [+0.029, +0.081] | +0.21 | < 0.001 | < 0.001 |
| always llm_qwen_ba | +0.161 [+0.121, +0.196] | +0.47 | < 0.001 | < 0.001 |
| always llm_qwen_think | +0.155 [+0.116, +0.186] | +0.46 | < 0.001 | < 0.001 |
| always llm_qwen_dasp | +0.068 [+0.042, +0.093] | +0.26 | < 0.001 | < 0.001 |
| all analysers | +0.079 [+0.048, +0.104] | +0.40 | < 0.001 | < 0.001 |
| oracle | -0.115 [-0.136, -0.096] | -0.68 | < 0.001 | < 0.001 |
