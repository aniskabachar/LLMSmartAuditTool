# A7_qwen

- data: datasets/tool_results/agents_live_qwen_emb_tools.json; features compact+emb; cost both (λ = 0.02); 3 analysers; 269 vulnerable contracts; runs per method: 3

## Category level (micro-averaged over 9 categories × contracts; 95% project-cluster bootstrap CI)

| Method | Score ± seed sd | Precision [CI] | Recall [CI] | F1 [CI] | F2 | FPR | FNR | MCC | Tokens | Latency (s) | Tokens / TP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PPO | 0.679 ± 0.011 | 0.344 [0.310, 0.376] | 0.830 [0.782, 0.872] | 0.487 [0.447, 0.523] | 0.647 | 0.198 | 0.170 | 0.449 | 2,452 | 3.7 | 2,953 |
| always llm_qwen_ba | 0.602 ± 0.000 | 0.290 | 0.762 | 0.421 | 0.575 | 0.233 | 0.238 | 0.366 | 2,232 | 3.5 | 2,929 |
| always llm_qwen_think | 0.600 ± 0.000 | 0.295 | 0.755 | 0.424 | 0.575 | 0.226 | 0.245 | 0.368 | 2,231 | 5.3 | 2,956 |
| always llm_qwen_dasp | 0.693 ± 0.000 | 0.346 | 0.848 | 0.491 | 0.657 | 0.200 | 0.152 | 0.457 | 2,596 | 3.6 | 3,063 |
| all analysers | 0.653 ± 0.000 | 0.243 [0.224, 0.264] | 0.874 [0.834, 0.913] | 0.380 [0.354, 0.408] | 0.575 | 0.341 | 0.126 | 0.342 | 7,059 | 12.4 | 8,080 |
| oracle | 0.729 ± 0.000 | 0.462 [0.433, 0.493] | 0.874 [0.834, 0.913] | 0.604 [0.576, 0.633] | 0.741 | 0.127 | 0.126 | 0.576 | 2,049 | 2.3 | 2,345 |
| base TA mode (n = 3) | 0.698 ± 0.000 | 0.281 [0.260, 0.305] | 0.937 [0.896, 0.967] | 0.432 [0.405, 0.461] | 0.638 | 0.300 | 0.063 | 0.414 | 21,528 | 18.5 | 22,981 |
| base TA mode, round 1 | 0.681 ± 0.000 | 0.239 [0.224, 0.255] | 0.948 [0.920, 0.973] | 0.381 [0.362, 0.402] | 0.594 | 0.378 | 0.052 | 0.361 | 15,686 | 12.9 | 16,547 |

## Location level (function-level ground truth)

| Method | Loc. precision | Loc. recall | Loc. F1 [CI] | Vulnerable contracts with a correctly located finding |
|---|---|---|---|---|
| PPO | 0.521 | 0.157 | 0.241 [0.211, 0.272] | 80% |
| always llm_qwen_ba | 0.422 | 0.131 | 0.200 | 74% |
| always llm_qwen_think | 0.429 | 0.132 | 0.202 | 72% |
| always llm_qwen_dasp | 0.526 | 0.158 | 0.243 | 81% |
| all analysers | 0.387 | 0.194 | 0.259 [0.232, 0.286] | 86% |
| oracle | 0.613 | 0.157 | 0.250 [0.221, 0.280] | 84% |
| base TA mode (n = 3) | 0.383 | 0.153 | 0.218 [0.194, 0.246] | 89% |
| base TA mode, round 1 | 0.274 | 0.150 | 0.194 [0.172, 0.215] | 88% |

## PPO minus method (detection score; two-sided cluster bootstrap; Holm-adjusted)

| Method | Δ score [95% CI] | Cohen's d_z | p | p (Holm) |
|---|---|---|---|---|
| always llm_qwen_ba | +0.077 [+0.035, +0.114] | +0.30 | < 0.001 | < 0.001 |
| always llm_qwen_think | +0.079 [+0.042, +0.111] | +0.32 | < 0.001 | < 0.001 |
| always llm_qwen_dasp | -0.014 [-0.035, +0.003] | -0.10 | 0.123 | 0.369 |
| all analysers | +0.026 [-0.003, +0.048] | +0.16 | 0.072 | 0.288 |
| oracle | -0.050 [-0.075, -0.032] | -0.33 | < 0.001 | < 0.001 |
| base TA mode (n = 3) | -0.019 [-0.063, +0.020] | -0.06 | 0.319 | 0.638 |
| base TA mode, round 1 | -0.001 [-0.047, +0.036] | -0.00 | 0.922 | 0.922 |
