#!/usr/bin/env bash
# Day 2: code-embedding features (rl_tools/embed.py). Resumable (per-fold checkpoints).
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
R="py rl_tools/run.py --cost both --steps 40000 --lams 0.02 --sl --jobs 7"
{
  echo "=== $(date) 269 x 13, compact+emb ==="
  $R --data datasets/tool_results/agents_live_qwen_emb_tools.json --features compact+emb
  echo "=== $(date) union 365 x 7, compact ==="
  $R --data datasets/tool_results/union_tools.json --features compact
  echo "=== $(date) union 365 x 7, compact+emb ==="
  $R --data datasets/tool_results/union_emb_tools.json --features compact+emb
  echo "=== $(date) done ==="
} >> verify/results/emb_experiments.log 2>&1
