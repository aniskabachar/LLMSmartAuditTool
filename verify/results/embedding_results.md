# Code-embedding features: results

UniXcoder (microsoft/unixcoder-base) embeddings of each contract (comments stripped), reduced
to 16 PCA components fitted on the 269 training contracts only (71% of the variance), added
to the 4 compact features PPO sees (`rl_tools/embed.py`, `run.py --features compact+emb`).
Supervised routers (SL-*) get the same features. λ = 0.02, cost = minutes + k tokens.
Score = 0.6·recall + 0.4·precision. p = one-sided paired bootstrap, PPO minus method.

## 1. Cross-validation, 5 folds × 3 repeats

| Dataset | Features | PPO score | PPO utility | Best supervised router (score) | PPO − best SL (utility), p | Best fixed (score) | Oracle (score) |
|---|---|---|---|---|---|---|---|
| 269 × 13 analysers | 4 compact | 0.784 | 0.738 | 0.790 (SL-subset-28f) | +0.003, p = 0.41 (tie) | 0.758 | 0.934 |
| 269 × 13 analysers | 4 + 16 emb | 0.790 | 0.738 | 0.784 (SL-subset-28f) | +0.006, p = 0.27 (tie) | 0.758 | 0.934 |
| 365 union × 7 (both model families) | 4 compact | 0.737 | 0.697 | 0.761 (SL-subset-28f) | −0.019, p = 0.98 (SL better) | 0.726 | 0.872 |
| 365 union × 7 (both model families) | 4 + 16 emb | **0.770** | **0.728** | 0.757 (SL-subset-28f) | **+0.015, p = 0.013** | 0.726 | 0.872 |

Union set, PPO with embeddings vs best fixed: score +0.044 (p < 0.001), utility +0.053 (p < 0.001).
Share of the oracle's utility gain over the best fixed set captured by PPO on the union set:
14% with 4 features, 33% with embeddings.

Union set by source (PPO score, 4 features → with embeddings): paper_labeled 0.520 → 0.574
(always Qwen-DASP 0.608), smartbugs 0.697 → 0.737, smartbugs_curated 0.759 → 0.753,
solidifi 0.792 → 0.827.

Runs: verify/results/tools/20261202-152625 (269, emb), 20261202-153631 (union, compact),
20261202-154536 (union, emb); 269 compact: 20261202-134902.

## 2. Base paper's benchmark (coordinators trained without the 53 overlapping contracts, 3 seeds)

| Method | Labelled (102) | CVE (13) | Labelled + CVE (115) | Tokens / contract (115) |
|---|---|---|---|---|
| RL coordinator, 4 features | 0.633 | 0.489 | 0.617 | 1,959 |
| **RL coordinator, 4 + 16 emb** | **0.639** | **0.566** | **0.631** | **1,675** |
| Supervised router (SL-subset-28f), with emb | 0.582 | 0.533 | 0.577 | 1,723 |
| Paper's TA mode (n = 3) | 0.591 | 0.588 | 0.591 | 15,541 |
| Paper's BA mode (one call) | 0.650 | 0.518 | 0.635 | 1,308 |

With embeddings, on labelled + CVE: coordinator − TA mode +0.040 (p = 0.048); − supervised
router +0.055 (p = 0.016); − BA mode −0.004 (p = 0.56, tie). The coordinators now run Qwen
agents on about 60% of contracts (llm_qwen_* 61%), against 5% without embeddings.
Full tables: verify/results/paper_eval/paper_eval_emb.md (4 features: paper_eval.md).
