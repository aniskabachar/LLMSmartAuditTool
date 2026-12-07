# emb_codebert16

- data: datasets/tool_results/union_emb_codebert16_tools.json; features compact+emb; cost both (λ = 0.02); 7 analysers; 365 vulnerable contracts; runs per method: 3

## Category level (micro-averaged over 9 categories × contracts; 95% project-cluster bootstrap CI)

| Method | Score ± seed sd | Precision [CI] | Recall [CI] | F1 [CI] | F2 | FPR | FNR | MCC | Tokens | Latency (s) | Tokens / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PPO | 0.754 ± 0.015 | 0.419 [0.386, 0.452] | 0.895 [0.854, 0.928] | 0.571 [0.535, 0.606] | 0.729 | 0.155 | 0.105 | 0.547 | 2,044 | 4.2 | 2,284 |
| SL-subset-28f | 0.753 ± 0.006 | 0.385 [0.354, 0.417] | 0.911 [0.875, 0.939] | 0.542 [0.506, 0.575] | 0.716 | 0.182 | 0.089 | 0.521 | 2,179 | 4.7 | 2,393 |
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
| PPO | 0.548 | 0.147 | 0.232 [0.204, 0.264] | 85% |
| SL-subset-28f | 0.502 | 0.175 | 0.260 [0.232, 0.290] | 86% |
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
| SL-subset-28f | +0.001 [-0.019, +0.020] | +0.01 | 0.931 | 0.931 |
| always slither | +0.247 [+0.204, +0.287] | +0.65 | < 0.001 | < 0.001 |
| always llm_ba | +0.047 [+0.019, +0.075] | +0.19 | 0.001 | 0.003 |
| always llm_ba_med | +0.023 [-0.002, +0.046] | +0.10 | 0.061 | 0.122 |
| always llm_ba_dasp | +0.052 [+0.027, +0.076] | +0.20 | < 0.001 | < 0.001 |
| always llm_qwen_ba | +0.158 [+0.115, +0.194] | +0.45 | < 0.001 | < 0.001 |
| always llm_qwen_think | +0.152 [+0.109, +0.185] | +0.43 | < 0.001 | < 0.001 |
| always llm_qwen_dasp | +0.065 [+0.033, +0.092] | +0.22 | < 0.001 | < 0.001 |
| all analysers | +0.076 [+0.038, +0.105] | +0.35 | < 0.001 | < 0.001 |
| oracle | -0.118 [-0.144, -0.098] | -0.64 | < 0.001 | < 0.001 |
