# RL coordinator vs the base paper's modes, on the base paper's benchmark

- Contracts: evaluation/benchmark/Labeled/proc_* (102 vulnerable, 10 types; 10 safe) and evaluation/benchmark/cve (13). Built by rl_tools/build_paper_dataset.py.
- Coordinator: deployed setup (13 analysers, PPO, λ = 0.02), trained on 216 contracts: the 269 training contracts minus the 53 that overlap this benchmark. Seeds [0, 1, 2].
- SL-*: supervised (non-RL) routers trained on the same contracts (rl_tools/run.py supervised_routers): random forests that pick one analyser or a set of up to two.
- Every method is scored on the same collected replies (identical requests). 'always llm_ba' is the base paper's BA mode (one broad call).
- Score = 0.6·recall + 0.4·precision (category level), 95% bootstrap CI; last column: coordinator (mean of seeds) minus method, paired bootstrap, one-sided p.

## Paper labelled dataset (102 vulnerable)

| Method | Score [95% CI] | Precision | Recall | LLM tokens / contract | Coordinator minus method |
|---|---|---|---|---|---|
| RL coordinator (mean of seeds) | 0.639 [0.573, 0.705] | 0.452 | 0.765 | 1,600 |  |
| RL coordinator s0 | 0.659 [0.589, 0.726] | 0.457 | 0.794 | 1,790 |  |
| RL coordinator s1 | 0.645 [0.570, 0.715] | 0.466 | 0.765 | 1,638 |  |
| RL coordinator s2 | 0.614 [0.538, 0.688] | 0.431 | 0.735 | 1,373 |  |
| SL-single | 0.615 [0.536, 0.692] | 0.465 | 0.716 | 1,253 | +0.024 [-0.036, +0.083], p=0.217 |
| SL-subset | 0.597 [0.518, 0.673] | 0.435 | 0.706 | 1,508 | +0.042 [-0.018, +0.104], p=0.086 |
| SL-subset-28f | 0.582 [0.503, 0.659] | 0.411 | 0.696 | 1,563 | +0.057 [+0.005, +0.113], p=0.016 |
| base TA mode (n=3) | 0.591 [0.526, 0.656] | 0.332 | 0.765 | 15,086 | +0.048 [+0.001, +0.096], p=0.022 |
| base TA mode, round 1 | 0.588 [0.527, 0.647] | 0.280 | 0.794 | 11,553 | +0.051 [+0.012, +0.089], p=0.005 |
| always llm_ba | 0.650 [0.575, 0.723] | 0.492 | 0.755 | 1,251 | -0.010 [-0.064, +0.042], p=0.649 |
| always spec_0 | 0.539 [0.455, 0.621] | 0.406 | 0.627 | 2,387 | +0.100 [+0.035, +0.167], p=0.001 |
| always spec_1 | 0.456 [0.367, 0.543] | 0.374 | 0.510 | 2,262 | +0.184 [+0.107, +0.263], p=0.000 |
| always spec_2 | 0.241 [0.163, 0.324] | 0.235 | 0.245 | 1,877 | +0.398 [+0.311, +0.485], p=0.000 |
| always spec_3 | 0.337 [0.249, 0.427] | 0.314 | 0.353 | 1,802 | +0.302 [+0.220, +0.388], p=0.000 |
| always spec_4 | 0.384 [0.298, 0.470] | 0.312 | 0.431 | 1,980 | +0.256 [+0.179, +0.337], p=0.000 |
| always spec_5 | 0.045 [0.010, 0.086] | 0.039 | 0.049 | 1,245 | +0.594 [+0.517, +0.669], p=0.000 |
| always llm_ba_med | 0.629 [0.556, 0.700] | 0.439 | 0.755 | 1,846 | +0.011 [-0.048, +0.069], p=0.358 |
| always llm_ba_dasp | 0.619 [0.544, 0.693] | 0.446 | 0.735 | 1,542 | +0.020 [-0.027, +0.070], p=0.207 |
| always llm_qwen_ba | 0.576 [0.493, 0.655] | 0.425 | 0.676 | 1,255 | +0.063 [+0.003, +0.128], p=0.020 |
| always llm_qwen_think | 0.576 [0.493, 0.655] | 0.424 | 0.676 | 1,252 | +0.064 [+0.004, +0.126], p=0.018 |
| always llm_qwen_dasp | 0.634 [0.559, 0.706] | 0.453 | 0.755 | 1,591 | +0.006 [-0.045, +0.058], p=0.415 |
| always slither | 0.375 [0.294, 0.457] | 0.261 | 0.451 | 0 | +0.264 [+0.181, +0.348], p=0.000 |
| all 13 analysers | 0.622 [0.573, 0.666] | 0.232 | 0.882 | 20,290 | +0.017 [-0.028, +0.060], p=0.211 |

## Paper CVE dataset (13)

| Method | Score [95% CI] | Precision | Recall | LLM tokens / contract | Coordinator minus method |
|---|---|---|---|---|---|
| RL coordinator (mean of seeds) | 0.566 [0.390, 0.730] | 0.376 | 0.692 | 2,258 |  |
| RL coordinator s0 | 0.556 [0.351, 0.751] | 0.353 | 0.692 | 2,276 |  |
| RL coordinator s1 | 0.628 [0.426, 0.805] | 0.417 | 0.769 | 2,152 |  |
| RL coordinator s2 | 0.513 [0.292, 0.728] | 0.359 | 0.615 | 2,345 |  |
| SL-single | 0.508 [0.287, 0.723] | 0.346 | 0.615 | 1,809 | +0.058 [-0.056, +0.190], p=0.183 |
| SL-subset | 0.538 [0.349, 0.723] | 0.308 | 0.692 | 2,795 | +0.027 [-0.123, +0.179], p=0.356 |
| SL-subset-28f | 0.533 [0.344, 0.713] | 0.295 | 0.692 | 2,978 | +0.032 [-0.121, +0.185], p=0.336 |
| base TA mode (n=3) | 0.588 [0.395, 0.754] | 0.317 | 0.769 | 19,109 | -0.022 [-0.244, +0.174], p=0.566 |
| base TA mode, round 1 | 0.616 [0.448, 0.737] | 0.271 | 0.846 | 14,525 | -0.050 [-0.250, +0.129], p=0.685 |
| always llm_ba | 0.518 [0.292, 0.738] | 0.372 | 0.615 | 1,756 | +0.048 [-0.067, +0.180], p=0.238 |
| always spec_0 | 0.277 [0.062, 0.508] | 0.231 | 0.308 | 2,863 | +0.289 [+0.128, +0.455], p=0.000 |
| always spec_1 | 0.277 [0.062, 0.508] | 0.231 | 0.308 | 2,702 | +0.289 [-0.048, +0.598], p=0.049 |
| always spec_2 | 0.431 [0.185, 0.677] | 0.385 | 0.462 | 2,452 | +0.135 [-0.164, +0.426], p=0.189 |
| always spec_3 | 0.349 [0.118, 0.600] | 0.295 | 0.385 | 2,297 | +0.217 [-0.053, +0.487], p=0.058 |
| always spec_4 | 0.492 [0.231, 0.738] | 0.423 | 0.538 | 2,540 | +0.074 [-0.287, +0.410], p=0.337 |
| always spec_5 | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 1,671 | +0.566 [+0.390, +0.730], p=0.000 |
| always llm_ba_med | 0.538 [0.349, 0.723] | 0.308 | 0.692 | 2,602 | +0.027 [-0.123, +0.179], p=0.356 |
| always llm_ba_dasp | 0.567 [0.354, 0.764] | 0.378 | 0.692 | 2,113 | -0.001 [-0.101, +0.120], p=0.521 |
| always llm_qwen_ba | 0.675 [0.552, 0.750] | 0.304 | 0.923 | 2,395 | -0.110 [-0.293, +0.053], p=0.897 |
| always llm_qwen_think | 0.690 [0.556, 0.785] | 0.340 | 0.923 | 2,098 | -0.124 [-0.303, +0.035], p=0.933 |
| always llm_qwen_dasp | 0.549 [0.336, 0.744] | 0.333 | 0.692 | 2,460 | +0.017 [-0.177, +0.218], p=0.438 |
| always slither | 0.062 [0.000, 0.185] | 0.038 | 0.077 | 0 | +0.504 [+0.287, +0.704], p=0.000 |
| all 13 analysers | 0.690 [0.670, 0.714] | 0.224 | 1.000 | 27,948 | -0.124 [-0.301, +0.043], p=0.924 |

## Labelled + CVE (115)

| Method | Score [95% CI] | Precision | Recall | LLM tokens / contract | Coordinator minus method |
|---|---|---|---|---|---|
| RL coordinator (mean of seeds) | 0.631 [0.569, 0.690] | 0.443 | 0.757 | 1,675 |  |
| RL coordinator s0 | 0.648 [0.582, 0.711] | 0.446 | 0.783 | 1,845 |  |
| RL coordinator s1 | 0.643 [0.574, 0.710] | 0.461 | 0.765 | 1,696 |  |
| RL coordinator s2 | 0.602 [0.530, 0.672] | 0.423 | 0.722 | 1,483 |  |
| SL-single | 0.603 [0.528, 0.676] | 0.451 | 0.704 | 1,316 | +0.028 [-0.024, +0.084], p=0.158 |
| SL-subset | 0.591 [0.518, 0.664] | 0.420 | 0.704 | 1,653 | +0.040 [-0.015, +0.096], p=0.080 |
| SL-subset-28f | 0.577 [0.505, 0.649] | 0.398 | 0.696 | 1,723 | +0.055 [+0.005, +0.105], p=0.016 |
| base TA mode (n=3) | 0.591 [0.528, 0.652] | 0.330 | 0.765 | 15,541 | +0.040 [-0.007, +0.087], p=0.048 |
| base TA mode, round 1 | 0.592 [0.535, 0.645] | 0.279 | 0.800 | 11,889 | +0.040 [-0.001, +0.080], p=0.030 |
| always llm_ba | 0.635 [0.563, 0.706] | 0.478 | 0.739 | 1,308 | -0.004 [-0.053, +0.045], p=0.560 |
| always spec_0 | 0.509 [0.430, 0.588] | 0.387 | 0.591 | 2,440 | +0.122 [+0.061, +0.186], p=0.000 |
| always spec_1 | 0.435 [0.353, 0.519] | 0.358 | 0.487 | 2,312 | +0.196 [+0.120, +0.275], p=0.000 |
| always spec_2 | 0.263 [0.184, 0.343] | 0.252 | 0.270 | 1,942 | +0.369 [+0.283, +0.453], p=0.000 |
| always spec_3 | 0.339 [0.256, 0.424] | 0.312 | 0.357 | 1,858 | +0.293 [+0.213, +0.372], p=0.000 |
| always spec_4 | 0.396 [0.315, 0.478] | 0.325 | 0.443 | 2,044 | +0.235 [+0.155, +0.315], p=0.000 |
| always spec_5 | 0.040 [0.009, 0.077] | 0.035 | 0.043 | 1,293 | +0.591 [+0.519, +0.659], p=0.000 |
| always llm_ba_med | 0.618 [0.551, 0.686] | 0.424 | 0.748 | 1,931 | +0.013 [-0.040, +0.068], p=0.324 |
| always llm_ba_dasp | 0.614 [0.541, 0.683] | 0.438 | 0.730 | 1,607 | +0.018 [-0.026, +0.063], p=0.220 |
| always llm_qwen_ba | 0.587 [0.515, 0.659] | 0.412 | 0.704 | 1,384 | +0.044 [-0.014, +0.103], p=0.066 |
| always llm_qwen_think | 0.589 [0.515, 0.660] | 0.415 | 0.704 | 1,348 | +0.043 [-0.014, +0.102], p=0.070 |
| always llm_qwen_dasp | 0.624 [0.554, 0.692] | 0.439 | 0.748 | 1,689 | +0.007 [-0.042, +0.058], p=0.398 |
| always slither | 0.340 [0.264, 0.418] | 0.236 | 0.409 | 0 | +0.292 [+0.212, +0.370], p=0.000 |
| all 13 analysers | 0.630 [0.587, 0.669] | 0.231 | 0.896 | 21,156 | +0.001 [-0.043, +0.043], p=0.460 |

## Detection rate per bug type (labelled dataset: share of contracts whose bug category was reported)

| Paper type | n | RL coordinator (mean of seeds) | base TA mode (n=3) | always llm_ba | always llm_qwen_dasp | all 13 analysers |
|---|---|---|---|---|---|---|
| TOD | 10 | 10% | 0% | 0% | 10% | 20% |
| arithmetic | 10 | 90% | 90% | 100% | 90% | 100% |
| bad_randomness | 10 | 80% | 80% | 90% | 90% | 100% |
| gasless_send | 11 | 52% | 55% | 27% | 64% | 82% |
| reentrancy | 10 | 100% | 100% | 100% | 100% | 100% |
| time_manipulation | 10 | 83% | 90% | 90% | 40% | 100% |
| tx_origin | 10 | 100% | 100% | 100% | 100% | 100% |
| unchecked_send | 10 | 90% | 100% | 100% | 100% | 100% |
| unsafe_delegatecall | 10 | 70% | 80% | 70% | 80% | 80% |
| unsafe_suicide | 11 | 91% | 73% | 82% | 82% | 100% |

## Safe contracts (10, no known bug): false alarms

| Method | Contracts flagged | Categories reported / contract | LLM tokens / contract |
|---|---|---|---|
| RL coordinator (mean of seeds) | 100% | 1.70 | 1,869 |
| RL coordinator s0 | 100% | 1.90 | 1,974 |
| RL coordinator s1 | 100% | 2.00 | 1,598 |
| RL coordinator s2 | 100% | 1.20 | 2,034 |
| SL-single | 100% | 1.60 | 1,253 |
| SL-subset | 70% | 0.90 | 1,912 |
| SL-subset-28f | 70% | 0.90 | 1,779 |
| base TA mode (n=3) | 100% | 2.40 | 14,574 |
| base TA mode, round 1 | 90% | 2.40 | 11,376 |
| always llm_ba | 80% | 0.90 | 1,191 |
| always spec_0 | 70% | 0.70 | 2,300 |
| always spec_1 | 50% | 0.70 | 2,200 |
| always spec_2 | 40% | 0.40 | 1,866 |
| always spec_3 | 30% | 0.40 | 1,779 |
| always spec_4 | 80% | 0.90 | 1,996 |
| always spec_5 | 30% | 0.30 | 1,235 |
| always llm_ba_med | 90% | 1.40 | 1,829 |
| always llm_ba_dasp | 70% | 0.90 | 1,450 |
| always llm_qwen_ba | 100% | 2.00 | 1,637 |
| always llm_qwen_think | 100% | 1.70 | 1,265 |
| always llm_qwen_dasp | 80% | 2.20 | 2,051 |
| always slither | 60% | 0.70 | 0 |
| all 13 analysers | 100% | 5.20 | 20,799 |

Analysers the coordinators ran (% of contracts, all seeds): llm_ba_dasp 27%, llm_qwen_dasp 27%, llm_qwen_think 20%, llm_qwen_ba 14%, spec_0 11%, llm_ba_med 9%, slither 5%, llm_ba 1%, spec_3 0%