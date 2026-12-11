"""Loads the analysis files of the revision runs and formats table rows for the paper."""

from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "verify" / "results" / "exp"
AUD = ROOT / "verify" / "results" / "audits"

NAME = {"PPO": "PPO coordinator", "PPO-static": "PPO-static (no findings in state)", "DQN": "DQN",
        "LinUCB": "LinUCB", "LinTS": "Linear Thompson sampling", "UCB": "UCB1", "cost-greedy": "Cost-sensitive greedy",
        "greedy-cheapest": "Greedy, cheapest first", "best-fixed": "Best fixed set", "SL-single": "SL-single",
        "SL-subset": "SL-subset", "SL-subset-28f": "SL-subset-28f", "random": "Random subset",
        "always llm_ba": "BA mode (llm_ba)", "always llm_ba_med": "llm_ba_med", "always llm_ba_dasp": "llm_ba_dasp",
        "always llm_qwen_ba": "llm_qwen_ba", "always llm_qwen_think": "llm_qwen_think",
        "always llm_qwen_dasp": "llm_qwen_dasp", "always slither": "Slither", "always spec_0": "spec_0",
        "all analysers": "All analysers", "oracle": "Oracle (per contract)",
        "base TA mode (n = 3)": "TA mode (n = 3)", "base TA mode, round 1": "TA mode, round 1"}


def load(tag):
    f = EXP / tag / "analysis.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def have(*tags):
    return all(load(t) for t in tags)


def f3(x):
    return "–" if x is None else f"{x:.3f}"


def pv(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def res(tag, m):
    return load(tag)["results"][m]


def score(tag, m="PPO"):
    return res(tag, m)["all"]["score"]


def comp(tag, m):
    """PPO minus method: (diff, (lo, hi), p, d_z, p_holm)."""
    d, ci, p, dz, pa = load(tag)["comparisons"][m]
    return d, ci, p, dz, pa


def main_rows(tag, methods, ci=True):
    """Detection metrics: score ± seed sd, P/R/F1 with cluster CIs, F2, FPR, FNR, MCC."""
    a = load(tag)["results"]
    rows = []
    for m in methods:
        if m not in a:
            continue
        r, c = a[m]["all"], a[m]["ci"]
        sd = a[m]["seed_sd"]["score"]
        cell = lambda k: f"{r[k]:.3f}" + (f" [{c[k][0]:.3f}, {c[k][1]:.3f}]" if ci and c else "")
        rows.append([NAME.get(m, m), f"{r['score']:.3f}" + (f" ± {sd:.3f}" if a[m]["n_runs"] > 1 else ""),
                     cell("precision"), cell("recall"), cell("F1"), f3(r["F2"]), f3(r["FPR"]), f3(r["FNR"]),
                     f3(r["MCC"])])
    return rows


def cost_rows(tag, methods):
    """Cost with cluster CIs, cost per correct detection, and the paired comparison with PPO."""
    A = load(tag)
    a, cm = A["results"], A["comparisons"]
    rows = []
    for m in methods:
        if m not in a:
            continue
        r, c = a[m]["all"], a[m]["ci"]
        ci = lambda k, fmt: (f" [{fmt(c[k][0])}, {fmt(c[k][1])}]" if c else "")
        tok = lambda x: f"{x:,.0f}"
        sec = lambda x: f"{x:.1f}"
        if m in cm:
            d, dci, p, dz, pa = cm[m]
            cmp_ = [f"{d:+.3f} [{dci[0]:+.3f}, {dci[1]:+.3f}]", f"{dz:+.2f}", pv(p), pv(pa)]
        else:
            cmp_ = ["–", "–", "–", "–"]
        rows.append([NAME.get(m, m), tok(r["tokens"]) + ci("tokens", tok), sec(r["latency_s"]) + ci("latency_s", sec),
                     f"{r['tokens_per_TP']:,.0f}"] + cmp_)
    return rows


def comp_rows(tag, methods):
    rows = []
    for m in methods:
        d, ci, p, dz, pa = comp(tag, m)
        rows.append([NAME.get(m, m), f"{d:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]", f"{dz:+.2f}", pv(p), pv(pa)])
    return rows


def loc_rows(tag, methods):
    a = load(tag)["results"]
    rows = []
    for m in methods:
        r = a[m]["all"]
        if "loc_F1" not in r:
            continue
        c = a[m]["ci"].get("loc_F1")
        rows.append([NAME.get(m, m), f3(r["loc_precision"]), f3(r["loc_recall"]),
                     f3(r["loc_F1"]) + (f" [{c[0]:.3f}, {c[1]:.3f}]" if c else ""), f"{100 * r['loc_detect']:.0f}%",
                     f3(r["F1"])])
    return rows


def ppo_summary_row(label, tag, ref_tag=None):
    a = load(tag)
    if not a:
        return None
    r, sd = a["results"]["PPO"]["all"], a["results"]["PPO"]["seed_sd"]
    row = [label, f"{r['score']:.3f} ± {sd['score']:.3f}", f3(r["precision"]), f3(r["recall"]),
           f"{r['F1']:.3f} ± {sd['F1']:.3f}", f"{r['tokens']:,.0f}", f"{r['latency_s']:.1f}", f3(r.get("loc_F1"))]
    return row


def live():
    return json.loads((AUD / "live_vs_replay.json").read_text(encoding="utf-8"))


def key_numbers():
    """Headline numbers shared by the abstracts, the discussion and the conclusions."""
    r = lambda t, m="PPO": load(t)["results"][m]["all"]
    sd = lambda t, m="PPO": load(t)["results"][m]["seed_sd"]["score"]
    L = live()
    k = dict(
        dev=r("main269"), dev_sd=sd("main269"), dev_emb=r("main269_emb"), dev_emb_sd=sd("main269_emb"),
        dev_ta=r("main269", "base TA mode (n = 3)"), dev_bf=r("main269", "best-fixed"),
        dev_sl=r("main269", "SL-subset-28f"), dev_ba=r("main269", "always llm_ba"),
        dev_c={m: comp("main269", m) for m in load("main269")["comparisons"]},
        uni=r("union_emb"), uni_sd=sd("union_emb"), uni_bf=r("union_emb", "best-fixed"),
        uni_c={m: comp("union_emb", m) for m in load("union_emb")["comparisons"]},
        ext=r("paper_emb"), ext_sd=sd("paper_emb"), ext4=r("paper"), ext_ta=r("paper_emb", "base TA mode (n = 3)"),
        ext_ba=r("paper_emb", "always llm_ba"),
        ext_c={m: comp("paper_emb", m) for m in load("paper_emb")["comparisons"]},
        ext4_c={m: comp("paper", m) for m in load("paper")["comparisons"]},
        ext_safe=load("paper_emb")["results"]["PPO"]["safe_flagged"],
        live=L["live"], live_q=L["always llm_qwen_dasp"], live_rp=L["replay"])
    k["tok_ratio"] = k["dev_ta"]["tokens"] / k["dev"]["tokens"]
    k["ext_ratio"] = k["ext_ta"]["tokens"] / k["ext"]["tokens"]
    return k


def category_counts(tag="main269", method="PPO"):
    """Per-category TP / FP / FN / TN of one method, summed over contracts and averaged over seeds
    (each contract is tested once per seed). Returns {category: (tp, fp, fn, tn)} and the number of seeds."""
    import sys
    sys.path.insert(0, str(ROOT))
    from rl_tools.analyze import load_run
    import rl_tools.run as R
    meta, picks, tools, items, gids = load_run(tag)
    cats = list(R.TYPES)
    C = {c: [0, 0, 0, 0] for c in cats}
    seeds = len({k.split("f")[0] for k in picks})
    for v in picks.values():
        for i, s in zip(v["test_idx"], v["picks"][method]):
            it = items[i]
            F = frozenset().union(*[it["found"][j] for j in s]) if s else frozenset()
            for c in cats:
                lab, rep = c in it["labels"], c in F
                C[c][0 if lab and rep else 1 if rep else 2 if lab else 3] += 1
    return {c: tuple(x / seeds for x in v) for c, v in C.items()}, seeds
