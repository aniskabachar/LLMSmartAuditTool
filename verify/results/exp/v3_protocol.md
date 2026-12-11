# Revision 3: pre-declared coordinator variants (written 2026-12-11, before any variant was run)

Goal: address the guide's two acceptance issues — (1) no significant score gain over the best fixed subset
in the main experiment, (2) no gain over the strongest single agent in the live audits — by improving the
method, not by changing the analysis. Everything below was fixed before any variant was trained.

## Variants (rl_tools/experiments.py)
- **PPO-hybrid**: a random-forest router (as SL-single: best single analyser by utility, from PPO's four
  features) chooses the first analyser; PPO, which sees that analyser's findings, decides whether to run more
  and which. Router predictions for the training contracts are out-of-fold (inner 5-fold), so PPO trains on
  the router's realistic mistakes.
- **PPO-ens**: five PPO policies per fold, trained with different seeds; at each step the masked action
  probabilities are averaged (5x the training compute of PPO).
- **PPO-rs** (real + safe data): PPO trained with the 100 DAppSCAN and 50 OpenZeppelin contracts added to every
  training fold (never to a test fold), episodes sampled so that each contract origin is equally frequent, and
  safe contracts scored 1 for an empty report and 0 otherwise. In that run every method, baselines included,
  gets the extra contracts and the safe-contract scoring; plain PPO in that run isolates the effect of the data.

All other settings as in the paper (λ = 0.02, cost = minutes + ktokens, 40,000 steps, 5 folds × 5 repeats,
grouped folds identical to the main experiment).

## Selection (development data only)
On the 269 development contracts (13 analysers), the variant with the highest mean detection score is the
primary variant; ties (within 0.002) go to fewer tokens. All three are reported.

## Confirmation (one run each, results reported whatever they are)
1. Issue 1: the primary variant against the best fixed set, the best single agent (llm_ba_med) and SL-subset-28f
   on the development CV, with the paper's Holm family (all methods of the main experiment plus the variant).
   Because the primary variant is selected on these data, this result is reported together with the held-out
   tests below.
2. Issue 2: all variants trained on the 269 development contracts (PPO-rs: + DAppSCAN/OpenZeppelin) with the 7
   analysers that have stored replies on the 96 live contracts (Slither, llm_ba, llm_ba_med, llm_ba_dasp,
   llm_qwen_ba, llm_qwen_think, llm_qwen_dasp), replayed on those 96 contracts; primary comparison: primary
   variant against always llm_qwen_dasp.
3. Independent set (100 DAppSCAN + 50 safe): PPO-hybrid and PPO-ens (PPO-rs trains on it, so it is excluded).

## Tests
Two-sided project-cluster bootstrap, Holm within each table, as in the paper. Non-inferiority margin δ = 0.03
in score: a method is non-inferior to a comparator if the lower end of the 95% interval of the difference is
above −0.03.
