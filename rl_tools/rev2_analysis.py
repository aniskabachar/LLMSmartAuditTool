"""
rl_tools/rev2_analysis.py

Analyses for revision 2 (guide's second round), from runs that already exist plus the new ones:

  utility     PPO versus the supervised routers and the best fixed set on the objective PPO is
              trained for, utility = score - lambda * cost, besides the detection score; paired,
              project-cluster bootstrap over contracts (seed-averaged), two-sided, Holm over the
              comparisons of one setting. Also tokens and where PPO escalates (2+ analysers).
  budget      label-budget experiment (rl_tools/label_budget.py): PPO's share of the full log queried
              during training against the routers trained on part of the log.
  lambda      lambda sweep: score and tokens of PPO, SL-subset(-28f) and best fixed per lambda.

Run:  py rl_tools/rev2_analysis.py utility|budget|lambda
Out:  verify/results/exp/rev2_<name>.json
"""

from __future__ import annotations
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

from rl_tools.analyze import load_run, per_contract

EXP = ROOT / "verify" / "results" / "exp"
SETTINGS = ["main269", "main269_emb", "union", "union_emb", "paper", "paper_emb"]
REFS = ["SL-subset", "SL-subset-28f", "best-fixed"]


def runs_of(meta, picks, items, m):
    if meta.get("test_data"):
        return [dict(zip(range(len(items)), [tuple(s) for s in v["picks"][m]]))
                for k, v in sorted(picks.items()) if m in v["picks"]]
    byrep = {}
    for k, v in sorted(picks.items()):
        if m in v["picks"]:
            byrep.setdefault(k.split("f")[0], {}).update(dict(zip(v["test_idx"], [tuple(s) for s in v["picks"][m]])))
    return list(byrep.values())


def cluster_boot(d, gids, n=10000, seed=0):
    """Mean, 95% CI and two-sided p of a paired difference, resampling project clusters."""
    ok = ~np.isnan(d)
    d, g = d[ok], np.asarray(gids)[ok]
    ug = np.unique(g)
    sums = np.array([d[g == u].sum() for u in ug])
    cnts = np.array([(g == u).sum() for u in ug])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(ug), (n, len(ug)))
    bs = sums[idx].sum(1) / cnts[idx].sum(1)
    p = 2 * min((bs <= 0).mean(), (bs >= 0).mean())
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), float(min(p, 1.0))


def holm(ps):
    order = np.argsort(ps)
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def utility():
    out = {}
    for tag in SETTINGS:
        if not (EXP / tag / "picks.json").exists():
            continue
        meta, picks, tools, items, gids = load_run(tag)
        A = {m: per_contract(items, tools, runs_of(meta, picks, items, m), meta["lam"]) for m in ["PPO"] + REFS}
        mean = {m: {k: np.nanmean(A[m][k], 0) for k in ("score", "util", "tok")} for m in A}
        row = {"n": len(items), "lam": meta["lam"],
               "PPO": {k: float(np.nanmean(v)) for k, v in mean["PPO"].items()}}
        for key in ("util", "score", "tok"):
            res = {m: cluster_boot(mean["PPO"][key] - mean[m][key], gids) for m in REFS}
            adj = holm([res[m][3] for m in REFS])
            for m, pa in zip(REFS, adj):
                row.setdefault(m, {k: float(np.nanmean(v)) for k, v in mean[m].items()})
                row[m][f"d_{key}"] = res[m][:3]
                row[m][f"p_{key}"] = res[m][3]
                row[m][f"pholm_{key}"] = pa
        # where PPO escalates: contracts on which it ran 2+ analysers in most repeats
        R = runs_of(meta, picks, items, "PPO")
        esc = np.array([np.mean([len(r.get(i, ())) >= 2 for r in R]) >= 0.5 for i in range(len(items))])
        sl = mean["SL-subset-28f"]
        row["escalated"] = {"share": float(esc.mean()),
                            "PPO_score": float(np.nanmean(mean["PPO"]["score"][esc])) if esc.any() else None,
                            "SL28f_score": float(np.nanmean(sl["score"][esc])) if esc.any() else None,
                            "PPO_score_rest": float(np.nanmean(mean["PPO"]["score"][~esc])),
                            "SL28f_score_rest": float(np.nanmean(sl["score"][~esc]))}
        out[tag] = row
        print(tag, json.dumps({m: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row[m].items()
                                   if k.startswith(("d_util", "pholm_util", "d_score", "pholm_score", "d_tok"))}
                               for m in REFS}), "\n   escalated:", row["escalated"])
    (EXP / "rev2_utility.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


def budget():
    r = json.loads((EXP / "label_budget" / "results.json").read_text(encoding="utf-8"))
    keys = sorted(r)
    ppo = {}
    for k in keys:
        for row in r[k]["ppo"]:
            ppo.setdefault(row["steps"], []).append(row)
    rout = {}
    for k in keys:
        for row in r[k]["routers"]:
            rout.setdefault(row["frac"], []).append(row)
    out = {"n_jobs": len(keys),
           "ppo": [{"steps": s, **{f: float(np.mean([x[f] for x in v])) for f in ("score", "tok_frac", "pair_frac",
                                                                                 "test_tokens")},
                    "score_sd": float(np.std([x["score"] for x in v]))} for s, v in sorted(ppo.items())],
           "routers": [{"frac": f, "tok_frac": float(np.mean([x["tok_frac"] for x in v])),
                        **{m: float(np.mean([x[m]["score"] for x in v])) for m in
                           ("SL-single", "SL-subset", "SL-subset-28f", "best-fixed")}}
                       for f, v in sorted(rout.items())]}
    (EXP / "rev2_budget.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def lam():
    out = {}
    tags = [("0.02", "main269")] + [(l, f"lam_{l}") for l in ("0.005", "0.01", "0.04", "0.08")]
    for l, tag in tags:
        f = EXP / tag / "analysis.json"
        if not f.exists():
            continue
        a = json.loads(f.read_text(encoding="utf-8"))["results"]
        out[l] = {m: {"score": a[m]["all"]["score"], "tokens": a[m]["all"]["tokens"],
                      "utility": a[m]["all"]["utility"], "sd": a[m].get("seed_sd")}
                  for m in ("PPO", "SL-subset", "SL-subset-28f", "best-fixed") if m in a}
    (EXP / "rev2_lambda.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"utility": utility, "budget": budget, "lambda": lam}[sys.argv[1]]()
