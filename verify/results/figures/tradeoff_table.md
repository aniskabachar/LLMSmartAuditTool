# Cost vs accuracy (source: verify\results\tools\20261202-134902)

| Method | λ | LLM tokens / contract | Score |
|---|---|---|---|
| PPO | 0.3 | 209 | 0.562 |
| PPO | 0.15 | 672 | 0.689 |
| PPO | 0.08 | 720 | 0.709 |
| PPO | 0.04 | 1,889 | 0.734 |
| PPO | 0.02 | 2,291 | 0.784 |
| PPO | 0.01 | 2,429 | 0.773 |
| PPO | 0 | 2,821 | 0.769 |
| SL-subset-28f | 0.3 | 341 | 0.617 |
| SL-subset-28f | 0.15 | 677 | 0.708 |
| SL-subset-28f | 0.08 | 954 | 0.720 |
| SL-subset-28f | 0.04 | 2,152 | 0.771 |
| SL-subset-28f | 0.02 | 2,687 | 0.790 |
| SL-subset-28f | 0.01 | 2,869 | 0.786 |
| SL-subset-28f | 0 | 3,168 | 0.788 |
| best-fixed | 0.15 | 0 | 0.486 |
| best-fixed | 0.3 | 0 | 0.486 |
| best-fixed | 0.08 | 2,021 | 0.726 |
| best-fixed | 0.04 | 2,350 | 0.728 |
| best-fixed | 0.01 | 2,827 | 0.758 |
| best-fixed | 0.02 | 2,827 | 0.758 |
| best-fixed | 0 | 3,453 | 0.743 |
| paper TA mode (n=3) | 0.02 | 21,528 | 0.698 |
| paper TA, round 1 | 0.02 | 15,686 | 0.681 |
| paper BA mode | 0.02 | 2,021 | 0.726 |
