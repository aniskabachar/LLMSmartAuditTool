# emb_codebert32

- data: datasets/tool_results/union_emb_codebert32_tools.json; features compact+emb; cost both (λ = 0.02); 7 analysers; 365 vulnerable contracts; runs per method: 3

## Category level (micro-averaged over 9 categories × contracts; 95% project-cluster bootstrap CI)

| Method | Score ± seed sd | Precision [CI] | Recall [CI] | F1 [CI] | F2 | FPR | FNR | MCC | Tokens | Latency (s) | Tokens / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PPO | 0.743 ± 0.003 | 0.416 [0.383, 0.447] | 0.887 [0.845, 0.919] | 0.566 [0.531, 0.599] | 0.723 | 0.156 | 0.113 | 0.540 | 2,022 | 4.2 | 2,281 |
| SL-subset-28f | 0.757 ± 0.009 | 0.387 [0.356, 0.419] | 0.918 [0.883, 0.945] | 0.545 [0.510, 0.578] | 0.720 | 0.182 | 0.082 | 0.525 | 2,118 | 4.5 | 2,308 |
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
| PPO | 0.542 | 0.151 | 0.237 [0.210, 0.266] | 85% |
| SL-subset-28f | 0.492 | 0.185 | 0.268 [0.244, 0.294] | 87% |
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
| SL-subset-28f | -0.015 [-0.034, +0.001] | -0.10 | 0.072 | 0.144 |
| always slither | +0.236 [+0.189, +0.277] | +0.61 | < 0.001 | < 0.001 |
| always llm_ba | +0.036 [+0.005, +0.066] | +0.14 | 0.023 | 0.069 |
| always llm_ba_med | +0.012 [-0.012, +0.034] | +0.05 | 0.328 | 0.328 |
| always llm_ba_dasp | +0.041 [+0.013, +0.068] | +0.15 | 0.003 | 0.012 |
| always llm_qwen_ba | +0.147 [+0.107, +0.181] | +0.42 | < 0.001 | < 0.001 |
| always llm_qwen_think | +0.141 [+0.099, +0.174] | +0.40 | < 0.001 | < 0.001 |
| always llm_qwen_dasp | +0.054 [+0.021, +0.081] | +0.19 | 0.002 | 0.010 |
| all analysers | +0.065 [+0.028, +0.096] | +0.30 | 0.001 | 0.006 |
| oracle | -0.129 [-0.155, -0.108] | -0.68 | < 0.001 | < 0.001 |
