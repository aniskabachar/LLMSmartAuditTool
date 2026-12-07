# emb_unixcoder64

- data: datasets/tool_results/union_emb_unixcoder64_tools.json; features compact+emb; cost both (λ = 0.02); 7 analysers; 365 vulnerable contracts; runs per method: 3

## Category level (micro-averaged over 9 categories × contracts; 95% project-cluster bootstrap CI)

| Method | Score ± seed sd | Precision [CI] | Recall [CI] | F1 [CI] | F2 | FPR | FNR | MCC | Tokens | Latency (s) | Tokens / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PPO | 0.731 ± 0.004 | 0.413 [0.381, 0.446] | 0.873 [0.833, 0.905] | 0.561 [0.526, 0.594] | 0.714 | 0.155 | 0.127 | 0.532 | 1,976 | 3.9 | 2,263 |
| SL-subset-28f | 0.750 ± 0.006 | 0.397 [0.363, 0.431] | 0.900 [0.864, 0.929] | 0.551 [0.514, 0.586] | 0.718 | 0.171 | 0.100 | 0.528 | 2,128 | 4.9 | 2,365 |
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
| PPO | 0.541 | 0.145 | 0.228 [0.201, 0.257] | 82% |
| SL-subset-28f | 0.516 | 0.161 | 0.245 [0.220, 0.273] | 85% |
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
| SL-subset-28f | -0.018 [-0.038, +0.000] | -0.11 | 0.051 | 0.176 |
| always slither | +0.224 [+0.181, +0.264] | +0.59 | < 0.001 | < 0.001 |
| always llm_ba | +0.025 [-0.005, +0.053] | +0.10 | 0.112 | 0.224 |
| always llm_ba_med | +0.001 [-0.025, +0.023] | +0.00 | 0.943 | 0.943 |
| always llm_ba_dasp | +0.029 [+0.000, +0.056] | +0.10 | 0.044 | 0.176 |
| always llm_qwen_ba | +0.136 [+0.092, +0.173] | +0.37 | < 0.001 | < 0.001 |
| always llm_qwen_think | +0.130 [+0.086, +0.164] | +0.36 | < 0.001 | < 0.001 |
| always llm_qwen_dasp | +0.042 [+0.010, +0.071] | +0.15 | 0.013 | 0.065 |
| all analysers | +0.054 [+0.017, +0.084] | +0.24 | 0.005 | 0.030 |
| oracle | -0.141 [-0.168, -0.118] | -0.71 | < 0.001 | < 0.001 |
