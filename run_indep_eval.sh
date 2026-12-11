#!/usr/bin/env bash
# Revision 2: evaluate on the independent test set (100 DAppSCAN + 50 OpenZeppelin contracts).
# Train on the 269 development contracts, test once on the new set (5 seeds), with and without
# code embeddings; then function- and statement-level localisation. Each experiment resumes from
# its own checkpoint, so the script can simply be started again. Log: verify/results/indep_eval.log
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
TR=datasets/tool_results
E="py rl_tools/experiments.py --jobs ${JOBS:-6}"
{
echo "=== $(date) assemble"
py rl_tools/build_indep_dataset.py --assemble || exit 1
py rl_tools/embed.py || exit 1
echo "=== $(date) experiments"
$E --data $TR/agents_live_qwen_tools.json     --tag indep     --test-data $TR/indep_agents_tools.json     --exclude-overlap
$E --data $TR/agents_live_qwen_emb_tools.json --tag indep_emb --test-data $TR/indep_agents_emb_tools.json --exclude-overlap \
   --features compact+emb
echo "=== $(date) localisation"
py rl_tools/locations.py indep
py rl_tools/locations_lines.py findings
py rl_tools/locations_lines.py report > /dev/null
echo "=== $(date) analysis"
py rl_tools/analyze.py indep indep_emb paper paper_emb > /dev/null
echo "=== $(date) done"
} >> verify/results/indep_eval.log 2>&1
