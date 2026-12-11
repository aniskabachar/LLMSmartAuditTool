#!/usr/bin/env bash
# Revision 2: collect every analyser's replies on the independent test set
# (rl_tools/build_indep_dataset.py) and the GPTLens-style baseline on it and on the base paper's
# benchmark. Two loops in parallel (gpt-oss and Qwen have separate Groq limits). Each loop reruns
# its steps every hour until every reply is in (daily limits reset), for at most 7 days.
# Resumable: rerun after a shutdown; finished replies are kept.
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
D=datasets/tool_results/indep_tools.json
P=datasets/tool_results/paper_tools.json
LOG=verify/results/indep_collection.log

missing() {   # $1 = reply file stem, $2 = dataset; prints how many contracts still lack a complete reply
  py - "$1" "$2" <<'EOF'
import json, sys
f, d = sys.argv[1], sys.argv[2]
names = json.load(open(d, encoding="utf-8"))["contracts"]
try:
    rep = json.load(open(f"datasets/tool_results/{f}.json", encoding="utf-8"))["contracts"]
except FileNotFoundError:
    rep = {}
def ok(r):
    if f == "llm_ta":      return len(r.get("calls", {})) >= 8
    if f == "llm_gptlens": return bool(r.get("critic"))
    return True
print(sum(1 for n in names if not (n in rep and ok(rep[n]))))
EOF
}

gptoss_loop() {
  for pass in $(seq 1 168); do
    echo "=== $(date) gpt-oss pass $pass ==="
    for v in ba ba_med ba_dasp; do py rl_tools/collect_llm.py --variant $v --data $D; done
    py rl_tools/collect_gptlens.py --data $D
    py rl_tools/collect_gptlens.py --data $P
    py rl_tools/collect_ta.py --data $D
    left=0
    for f in llm_ba llm_ba_med llm_ba_dasp llm_gptlens llm_ta; do left=$((left + $(missing $f $D))); done
    left=$((left + $(missing llm_gptlens $P)))
    echo "=== $(date) gpt-oss: $left replies missing ==="
    [ "$left" -eq 0 ] && break
    sleep 3600
  done
}

qwen_loop() {
  for pass in $(seq 1 168); do
    echo "=== $(date) qwen pass $pass ==="
    for v in qwen_ba qwen_think qwen_dasp; do py rl_tools/collect_llm.py --variant $v --data $D; done
    left=0
    for f in llm_qwen_ba llm_qwen_think llm_qwen_dasp; do left=$((left + $(missing $f $D))); done
    echo "=== $(date) qwen: $left replies missing ==="
    [ "$left" -eq 0 ] && break
    sleep 3600
  done
}

{
  gptoss_loop > verify/results/indep_gptoss.log 2>&1 &
  qwen_loop   > verify/results/indep_qwen.log 2>&1 &
  wait
  echo "=== $(date) all done ==="
} >> "$LOG" 2>&1
