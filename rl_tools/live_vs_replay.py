"""
rl_tools/live_vs_replay.py

Separates replay-based from live evaluation for the 96 unseen real-bug contracts
(rl_tools/live_eval.py --tag qwen, coordinator models/coordinator, 13 analysers):

  live    the coordinator called the analysers for real (Slither locally, LLM agents on Groq)
  replay  the same trained coordinator, answered from replies collected earlier for the same
          requests (as in all cross-validation results)
  replay of live choices: the analysers the live coordinator chose, scored on stored replies;
          the gap to live isolates the variation between two calls of the same model

Reports audits completed, failed analyser calls, latency (analyser time and wall-clock time),
tokens, actual monetary cost (free tier) and detection metrics, against the best single analyser.

Run:  py rl_tools/live_vs_replay.py      -> verify/results/audits/live_vs_replay.{md,json}
"""

from __future__ import annotations
import glob, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

TR = ROOT / "datasets" / "tool_results"
AUD = ROOT / "verify" / "results" / "audits"


def main():
    from rl_offline.common import _parse, utf8_console
    from rl_tools.build_dataset import LLM_TYPE_MAP
    from rl_tools.live_eval import held_out
    from rl_tools.audit import coordinate, MODEL_DIR
    from stable_baselines3 import PPO
    utf8_console()
    live = json.loads((AUD / "live_eval_qwen.json").read_text(encoding="utf-8"))
    ho = held_out()
    names = [n for n in ho if n in live]
    meta = json.loads((MODEL_DIR / "meta.json").read_text(encoding="utf-8"))
    model = PPO.load(MODEL_DIR / "model.zip", device="cpu")

    # wall-clock times from the live audit reports of this coordinator
    wall = {}
    for f in glob.glob(str(AUD / "*-2026*.json")):
        r = json.loads(Path(f).read_text(encoding="utf-8"))
        if r.get("coordinator", {}).get("trained_at") == meta["trained_at"]:
            wall[Path(r["contract"]).stem] = r["wall_seconds"]

    qwen = {t: json.loads((TR / f"{t}.json").read_text(encoding="utf-8"))["contracts"]
            for t in ("llm_qwen_ba", "llm_qwen_think", "llm_qwen_dasp")}
    raw = {t: json.loads((TR / f"{t}.json").read_text(encoding="utf-8"))["contracts"]
           for t in ("llm_ba", "llm_ba_med", "llm_ba_dasp")}

    def stored(n, t):
        c = ho[n]["tools"]
        if t in c:
            r = {"categories": c[t]["found"], "seconds": c[t]["seconds"], "tokens": c[t].get("tokens", 0)}
            if t in raw:
                r["split"] = (raw[t][n]["prompt_tokens"], raw[t][n]["completion_tokens"])
            return r
        if t in qwen and n in qwen[t]:
            rr = qwen[t][n]
            a, _ = _parse(rr["raw"])
            cats = sorted({LLM_TYPE_MAP.get(v.type.value, v.type.value) for v in a.vulnerabilities}) if a else []
            return {"categories": cats, "seconds": rr["seconds"], "tokens": rr["prompt_tokens"] + rr["completion_tokens"],
                    "split": (rr["prompt_tokens"], rr["completion_tokens"])}
        return None

    unavailable = 0

    def run_stored(n):
        def run(t):
            nonlocal unavailable
            r = stored(n, t)
            if r is None:
                unavailable += 1
                return {"categories": [], "seconds": 0.0, "tokens": 0}
            return r
        return run

    rows = {"live": [], "replay": [], "replay of live choices": []}
    for t in ("slither", "llm_ba", "llm_ba_med", "llm_ba_dasp", "llm_qwen_ba", "llm_qwen_think", "llm_qwen_dasp"):
        rows[f"always {t}"] = []
    split_in = split_out = 0
    for n in names:
        L = set(ho[n]["labels"])
        lv = live[n]
        rows["live"].append((set(lv["found"]), lv["tokens"], lv["seconds"], wall.get(n), lv["errors"], L))
        feats = np.asarray(ho[n]["features"], dtype=np.float32)
        found, steps = coordinate(meta, model, feats, run_stored(n))
        rows["replay"].append((set(found), sum(s["tokens"] for s in steps), sum(s["seconds"] for s in steps), None, 0, L))
        f2, tok2, sec2 = set(), 0, 0.0
        for t in lv["analysers"]:
            r = stored(n, t)
            if r:
                f2 |= set(r["categories"]); tok2 += r["tokens"]; sec2 += r["seconds"]
                if "split" in r:
                    split_in += r["split"][0]; split_out += r["split"][1]
        rows["replay of live choices"].append((f2, tok2, sec2, None, 0, L))
        for t in [k.removeprefix("always ") for k in rows if k.startswith("always ")]:
            r = stored(n, t)
            rows[f"always {t}"].append((set(r["categories"]), r["tokens"], r["seconds"], None, 0, L))

    def summ(v):
        tp = sum(len(f & L) for f, *_, L in v)
        fp = sum(len(f - L) for f, *_, L in v)
        fn = sum(len(L - f) for f, *_, L in v)
        P, R = tp / (tp + fp) if tp + fp else 0, tp / (tp + fn) if tp + fn else 0
        sc = [0.6 * (len(f & L) / len(L)) + 0.4 * (len(f & L) / len(f) if f else 0) for f, *_, L in v]
        secs = [x[2] for x in v]
        walls = [x[3] for x in v if x[3] is not None]
        return {"score": float(np.mean(sc)), "precision": P, "recall": R, "F1": 2 * P * R / (P + R) if P + R else 0,
                "tokens": float(np.mean([x[1] for x in v])), "total_tokens": int(sum(x[1] for x in v)),
                "analyser_s_mean": float(np.mean(secs)), "analyser_s_p95": float(np.percentile(secs, 95)),
                "wall_s_mean": float(np.mean(walls)) if walls else None,
                "wall_s_p95": float(np.percentile(walls, 95)) if walls else None,
                "failed_calls": int(sum(x[4] for x in v)), "_sc": sc}

    S = {k: summ(v) for k, v in rows.items()}
    ref = np.array(S["live"]["_sc"])
    rng = np.random.default_rng(0)
    for k in S:
        d = ref - np.array(S[k]["_sc"])
        bs = np.array([d[rng.integers(len(d), size=len(d))].mean() for _ in range(10000)])
        S[k]["live_minus"] = (float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)),
                              float(min(1, 2 * min((bs <= 0).mean(), (bs >= 0).mean()))))
    share_out = split_out / (split_in + split_out) if split_in + split_out else 0.3
    md = ["# Live versus replay evaluation (96 unseen real-bug contracts)", "",
          f"- Audits completed: {len(names)} of {len(names)}; failed analyser calls in the live run: "
          f"{S['live']['failed_calls']}; analysers the replayed coordinator chose without a stored reply: {unavailable}.",
          f"- Live LLM tokens: {S['live']['total_tokens']:,} in total ({S['live']['tokens']:,.0f} per contract); "
          f"output tokens are about {100 * share_out:.0f}% of the total (from stored replies of the same analysers).",
          "- Actual monetary cost: US$0 (Groq free tier). Cost at any list price p_in, p_out per million tokens: "
          "tokens × [(1 − s)·p_in + s·p_out] / 10^6, with s the output share above.",
          "- Latency: analyser time is the sum of the analysers' API/run times; wall time is the whole audit, "
          "including feature extraction and the policy.", "",
          "| Evaluation | Score | Precision | Recall | F1 | Tokens / contract | Analyser time mean (p95), s | "
          "Wall time mean (p95), s | Live − this, score [95% CI], p (two-sided) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, r in S.items():
        w = f"{r['wall_s_mean']:.1f} ({r['wall_s_p95']:.1f})" if r["wall_s_mean"] is not None else "–"
        lm = r["live_minus"]
        d = "–" if k == "live" else f"{lm[0]:+.3f} [{lm[1]:+.3f}, {lm[2]:+.3f}], p = {lm[3]:.3f}"
        md.append(f"| {k} | {r['score']:.3f} | {r['precision']:.3f} | {r['recall']:.3f} | {r['F1']:.3f} | "
                  f"{r['tokens']:,.0f} | {r['analyser_s_mean']:.1f} ({r['analyser_s_p95']:.1f}) | {w} | {d} |")
    (AUD / "live_vs_replay.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (AUD / "live_vs_replay.json").write_text(json.dumps({k: {a: b for a, b in v.items() if a != "_sc"} for k, v in S.items()},
                                                        indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
