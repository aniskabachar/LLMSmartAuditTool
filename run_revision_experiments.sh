#!/usr/bin/env bash
# Revision experiments (guide feedback). Each run resumes from its own checkpoint, so this script
# can simply be started again after a shutdown. Log: verify/results/exp/queue.log
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
TR=datasets/tool_results
E="py rl_tools/experiments.py --jobs ${JOBS:-6}"
PPO_ONLY="--methods PPO --seeds 3"
{
echo "=== $(date) start"
# main comparisons: all methods, 5 seeds (grouped 5-fold CV)
$E --data $TR/agents_live_qwen_tools.json      --tag main269
$E --data $TR/agents_live_qwen_emb_tools.json  --tag main269_emb  --features compact+emb
$E --data $TR/union_tools.json                 --tag union
$E --data $TR/union_emb_tools.json             --tag union_emb    --features compact+emb
# external test set: base paper's benchmark, trained without overlapping contracts
$E --data $TR/agents_live_qwen_emb_tools.json  --tag paper_emb    --features compact+emb \
   --test-data $TR/paper_agents_emb_tools.json --exclude-overlap
$E --data $TR/agents_live_qwen_tools.json      --tag paper        \
   --test-data $TR/paper_agents_tools.json     --exclude-overlap
# ablations (A1 = main269, A2 = main269_emb, A3 = PPO-static, A8 = full pool)
B="--data $TR/agents_live_qwen_emb_tools.json --features compact+emb"
$E $B $PPO_ONLY --tag A4_nocost   --lam 0
$E $B $PPO_ONLY --tag A5_noslither --tools no-slither
$E $B $PPO_ONLY --tag A6_gptoss   --tools gptoss-only
$E $B $PPO_ONLY --tag A7_qwen     --tools qwen-only
$E $B $PPO_ONLY --tag A9_count    --cat-repr count
$E $B $PPO_ONLY --tag A9_coarse   --cat-repr coarse
# PPO hyperparameter sensitivity
$E $B $PPO_ONLY --tag hp_lr1e-4  --lr 1e-4
$E $B $PPO_ONLY --tag hp_lr1e-3  --lr 1e-3
$E $B $PPO_ONLY --tag hp_g0.9    --gamma 0.9
$E $B $PPO_ONLY --tag hp_g0.99   --gamma 0.99
$E $B $PPO_ONLY --tag hp_clip0.1 --clip 0.1
$E $B $PPO_ONLY --tag hp_clip0.3 --clip 0.3
# normalised cost: weight on time vs tokens (lambda 0.05 per average LLM call)
for W in 0 0.25 0.5 0.75 1; do
  $E $B --methods PPO,SL-subset-28f,best-fixed --seeds 3 --tag cost_w$W --cost norm --lam 0.05 \
     --w-time $W --w-tok $(python -c "print(1-$W)")
done
echo "=== $(date) done"
} >> verify/results/exp/queue.log 2>&1
