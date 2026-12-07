# Live versus replay evaluation (96 unseen real-bug contracts)

- Audits completed: 96 of 96; failed analyser calls in the live run: 0; analysers the replayed coordinator chose without a stored reply: 0.
- Live LLM tokens: 173,935 in total (1,812 per contract); output tokens are about 51% of the total (from stored replies of the same analysers).
- Actual monetary cost: US$0 (Groq free tier). Cost at any list price p_in, p_out per million tokens: tokens × [(1 − s)·p_in + s·p_out] / 10^6, with s the output share above.
- Latency: analyser time is the sum of the analysers' API/run times; wall time is the whole audit, including feature extraction and the policy.

| Evaluation | Score | Precision | Recall | F1 | Tokens / contract | Analyser time mean (p95), s | Wall time mean (p95), s | Live − this, score [95% CI], p (two-sided) |
|---|---|---|---|---|---|---|---|---|
| live | 0.626 | 0.300 | 0.802 | 0.436 | 1,812 | 8.7 (20.8) | 13.1 (22.6) | – |
| replay | 0.633 | 0.305 | 0.812 | 0.443 | 1,810 | 4.3 (10.0) | – | -0.007 [-0.063, +0.049], p = 0.812 |
| replay of live choices | 0.618 | 0.303 | 0.792 | 0.438 | 1,782 | 4.2 (9.1) | – | +0.008 [-0.046, +0.064], p = 0.778 |
| always slither | 0.567 | 0.345 | 0.719 | 0.466 | 0 | 6.7 (8.6) | – | +0.059 [-0.018, +0.138], p = 0.137 |
| always llm_ba | 0.653 | 0.360 | 0.802 | 0.497 | 1,190 | 4.3 (11.8) | – | -0.027 [-0.076, +0.023], p = 0.282 |
| always llm_ba_med | 0.653 | 0.320 | 0.833 | 0.462 | 1,790 | 4.3 (8.8) | – | -0.026 [-0.078, +0.021], p = 0.300 |
| always llm_ba_dasp | 0.630 | 0.328 | 0.792 | 0.463 | 1,474 | 2.5 (8.3) | – | -0.003 [-0.062, +0.059], p = 0.896 |
| always llm_qwen_ba | 0.576 | 0.289 | 0.729 | 0.414 | 1,170 | 7.4 (29.4) | – | +0.050 [-0.027, +0.126], p = 0.205 |
| always llm_qwen_think | 0.604 | 0.296 | 0.771 | 0.428 | 1,177 | 8.6 (36.6) | – | +0.022 [-0.045, +0.090], p = 0.515 |
| always llm_qwen_dasp | 0.679 | 0.342 | 0.854 | 0.488 | 1,483 | 3.0 (10.2) | – | -0.052 [-0.110, +0.004], p = 0.071 |
