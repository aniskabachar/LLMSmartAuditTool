"""
rl_tools/collect_gptlens.py

A GPTLens-style baseline (Hu et al., "Large Language Model-Powered Smart Contract Vulnerability
Detection: New Perspectives", IEEE TPS-ISA 2023): a two-stage generate-then-discriminate LLM
auditor, as a representative of recent LLM-based detectors that do not use a fixed specialist
pipeline.

  stage 1  AUDITOR  N_AUDITORS independent calls at a higher temperature (diversity); each lists
                    at most TOP_K of the most severe, exploitable vulnerabilities with the
                    function and its reasoning.
  stage 2  CRITIC   one call at low temperature scores every candidate for correctness,
                    severity and profitability (0-9) against the code.
  ranking           candidates with correctness >= KEEP_CORRECTNESS are reported, de-duplicated
                    by (type, function).

Adaptations (stated in the paper): the same backbone as our BA agents (gpt-oss-120b on Groq,
reasoning "low", max 4,000 output tokens) so the comparison is about the method, not the model;
the auditor names a category from the DASP list we score with (GPTLens names vulnerabilities in
free text); prompts are written from the GPTLens description, not copied.

Writes datasets/tool_results/llm_gptlens.json. Resumable call by call; stops cleanly when every
key has hit its daily limit.

Run:  py rl_tools/collect_gptlens.py --data datasets/tool_results/indep_tools.json [--workers N]
"""

from __future__ import annotations
import argparse, json, re, sys, threading, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from verify import mode_evaluator as ME
from verify.real_evaluator import truncate
from rl_tools.collect_llm import DASP_GUIDE

OUT = ROOT / "datasets" / "tool_results" / "llm_gptlens.json"
N_AUDITORS, TOP_K, KEEP_CORRECTNESS = 2, 3, 5
T_AUDITOR, T_CRITIC = 0.7, 0.0
CATS = ["reentrancy", "access_control", "integer_overflow", "unchecked_low_level_calls", "denial_of_service",
        "bad_randomness", "front_running", "timestamp_dependence", "other"]

AUDITOR = f"""You are a smart contract auditor. Find the most severe vulnerabilities in the contract below:
only ones that an attacker could really exploit and profit from. Report at most {TOP_K}, most severe first,
and report none if the contract has no such vulnerability. For each, give the function it is in and your
step-by-step reasoning.

{DASP_GUIDE}Respond ONLY with JSON:
{{"vulnerabilities": [{{"function_name": "...", "type": "one of: {', '.join(CATS)}",
  "vulnerability": "short title", "reason": "step-by-step reasoning"}}]}}"""

CRITIC = """You are a harsh vulnerability critic. The candidate vulnerabilities below were reported by
auditors and are likely to contain mistakes. Check each one against the contract code and score it from
0 (lowest) to 9 (highest) for:
  correctness    is the reasoning right and is the vulnerability really present in that function?
  severity       how much damage it could do
  profitability  how much an attacker could gain
Respond ONLY with JSON:
{"scores": [{"id": <candidate id>, "correctness": n, "severity": n, "profitability": n,
  "criticism": "one or two sentences"}]}"""


def parse_json(raw: str) -> dict:
    raw = (raw or "").strip()
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except Exception:
        return {}


def candidates(rec: dict) -> list[dict]:
    out = []
    for a in rec["auditor"]:
        for v in (parse_json(a["raw"]).get("vulnerabilities") or [])[:TOP_K]:
            if isinstance(v, dict):
                out.append({"id": len(out), "function_name": str(v.get("function_name", ""))[:80],
                            "type": str(v.get("type", "")).strip().lower(),
                            "vulnerability": str(v.get("vulnerability", ""))[:200],
                            "reason": str(v.get("reason", ""))[:1500]})
    return out


def final(rec: dict) -> list[list]:
    """Reported findings [category, function, correctness, severity, profitability], ranked."""
    from rl_tools.build_dataset import LLM_TYPE_MAP
    cand = {c["id"]: c for c in candidates(rec)}
    sc = {s.get("id"): s for s in (parse_json(rec["critic"]["raw"]).get("scores") or []) if isinstance(s, dict)} \
        if rec.get("critic") else {}
    rows, seen = [], set()
    for i, c in cand.items():
        s = sc.get(i) or {}
        try:
            cor, sev, pro = (int(s.get(k, 0)) for k in ("correctness", "severity", "profitability"))
        except (TypeError, ValueError):
            continue
        cat = LLM_TYPE_MAP.get(c["type"], c["type"])
        if cor < KEEP_CORRECTNESS or cat not in CATS or (cat, c["function_name"]) in seen:
            continue
        seen.add((cat, c["function_name"]))
        rows.append([cat, c["function_name"], cor, sev, pro])
    return sorted(rows, key=lambda r: (-r[2], -r[3], -r[4]))


def main():
    from rl_offline.common import utf8_console
    from rl_offline.llm import GroqBackend, KeyPool, load_keys, DailyLimitReached, CallFailed, AccessDenied
    utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    ME.MODEL, ME.REASONING_EFFORT = "openai/gpt-oss-120b", "low"
    contracts = json.loads((ROOT / args.data).read_text(encoding="utf-8"))["contracts"]
    names = list(contracts)[: args.limit] if args.limit else list(contracts)
    settings = {"model": ME.MODEL, "reasoning_effort": ME.REASONING_EFFORT, "max_tokens": ME.MAX_TOKENS,
                "n_auditors": N_AUDITORS, "top_k": TOP_K, "t_auditor": T_AUDITOR, "t_critic": T_CRITIC,
                "keep_correctness": KEEP_CORRECTNESS}
    done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {**settings, "contracts": {}}
    if any(done.get(k) != v for k, v in settings.items()):
        raise SystemExit(f"{OUT} was made with other settings; move it away first.")
    lock = threading.Lock()

    def save():
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(done, indent=1), encoding="utf-8")
        for attempt in range(30):                        # OneDrive may hold the file while syncing
            try:
                tmp.replace(OUT)
                return
            except PermissionError:
                time.sleep(2)
        tmp.replace(OUT)

    def code_of(n):
        return truncate((ROOT / contracts[n]["source"]).read_text(encoding="utf-8", errors="replace"),
                        ME.MAX_CODE_CHARS)

    def run_phase(phase, todo, temperature):
        ME.TEMPERATURE = temperature                     # one phase at a time: no other caller
        pool = KeyPool(load_keys())
        pool.free = [e for e in pool.free if e[1] != "nvidia"]   # NVIDIA retired gpt-oss-120b
        queue = list(todo)

        def worker():
            b = GroqBackend(pool=pool)
            while True:
                with lock:
                    if not queue:
                        return
                    n = queue.pop(0)
                    rec = done["contracts"].setdefault(n, {"auditor": [], "critic": None})
                try:
                    if phase == "auditor":
                        while len(rec["auditor"]) < N_AUDITORS:
                            out = b.call(AUDITOR, f"Contract to audit:\n\n{code_of(n)}")
                            out["at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                            with lock:
                                rec["auditor"].append(out)
                                save()
                    else:
                        cand = [{k: c[k] for k in ("id", "function_name", "type", "vulnerability", "reason")}
                                for c in candidates(rec)]
                        if cand:
                            out = b.call(CRITIC, f"Contract:\n\n{code_of(n)}\n\nCandidate vulnerabilities:\n"
                                                 f"{json.dumps(cand, indent=1)}")
                        else:                            # nothing to criticise: no call, no cost
                            out = {"raw": '{"scores": []}', "prompt_tokens": 0, "completion_tokens": 0,
                                   "seconds": 0.0, "finish_reason": "skipped"}
                        out["at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                        with lock:
                            rec["critic"] = out
                            rec["final"] = final(rec)
                            save()
                except (DailyLimitReached, AccessDenied, RuntimeError) as e:
                    print(f"{n}: stopping worker ({type(e).__name__}: {str(e)[:120]})", flush=True)
                    return
                except CallFailed as e:
                    print(f"{n}: failed ({str(e)[:120]}) - rerun later", flush=True)
                    continue
                print(f"[{phase}] {n} done", flush=True)

        ths = [threading.Thread(target=worker) for _ in range(min(args.workers, len(pool.free), len(queue) or 1))]
        [t.start() for t in ths]
        [t.join() for t in ths]

    run_phase("auditor", [n for n in names if len(done["contracts"].get(n, {}).get("auditor", [])) < N_AUDITORS],
              T_AUDITOR)
    run_phase("critic", [n for n in names if len(done["contracts"].get(n, {}).get("auditor", [])) >= N_AUDITORS
                         and not done["contracts"][n].get("critic")], T_CRITIC)
    ok = sum(1 for n in names if done["contracts"].get(n, {}).get("critic"))
    print(f"GPTLens: {ok}/{len(names)} contracts complete -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
