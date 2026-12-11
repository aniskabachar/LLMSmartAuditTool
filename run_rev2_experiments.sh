#!/usr/bin/env bash
# Revision 2 offline experiments (no API calls): label budget, then the lambda sweep of PPO
# against the supervised routers and the best fixed set under the current (grouped-CV) protocol.
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
LOG=verify/results/rev2_experiments.log
D=datasets/tool_results/agents_live_qwen_tools.json
{
  echo "=== $(date) label budget ==="
  py rl_tools/label_budget.py --repeats 3 --jobs 6
  for L in 0.005 0.01 0.04 0.08; do
    echo "=== $(date) lambda $L ==="
    py rl_tools/experiments.py --data $D --tag lam_$L --lam $L --seeds 3 --jobs 6 \
       --methods PPO,best-fixed,SL-subset,SL-subset-28f
    py rl_tools/analyze.py lam_$L
  done
  echo "=== $(date) done ==="
} >> "$LOG" 2>&1
