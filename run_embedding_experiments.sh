#!/usr/bin/env bash
# Embedding comparison (guide feedback): UniXcoder vs CodeBERT, PCA 8/16/32/64, on the union set
# (both model families). Resumable. Log: verify/results/exp/emb_queue.log
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
TR=datasets/tool_results
{
echo "=== $(date) embeddings"
for M in unixcoder codebert; do
  for K in 8 16 32 64; do
    if [ "$M$K" != "unixcoder16" ]; then py rl_tools/embed.py --model $M --k $K; fi
  done
done
echo "=== $(date) experiments"
for M in unixcoder codebert; do
  for K in 8 16 32 64; do
    if [ "$M$K" = "unixcoder16" ]; then D=$TR/union_emb_tools.json; else D=$TR/union_emb_${M}${K}_tools.json; fi
    py rl_tools/experiments.py --jobs 3 --data $D --features compact+emb --methods PPO,SL-subset-28f \
       --seeds 3 --tag emb_${M}${K}
  done
done
py rl_tools/experiments.py --jobs 3 --data $TR/union_tools.json --features all --methods PPO,SL-subset-28f \
   --seeds 3 --tag emb_none_all28
echo "=== $(date) done"
} >> verify/results/exp/emb_queue.log 2>&1
