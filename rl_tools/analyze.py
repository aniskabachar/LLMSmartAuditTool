"""
rl_tools/analyze.py

Metrics and statistics for the runs of rl_tools/experiments.py (one folder per --tag).

Per method, from the analysers it ran on each contract:
  category level (9 categories x contracts, micro-averaged): precision, recall, F1, F2, false
  positive rate, false negative rate, Matthews correlation coefficient; detection score and utility
  location level (function-level ground truth, rl_tools/locations.py): precision, recall, F1 of
  (category, function) pairs, and the share of vulnerable contracts with a correctly located finding
  cost: LLM tokens, latency (sum of analyser run times, sequential), tokens and seconds per
  correctly detected vulnerability (category-level true positive)
  safe contracts (when the test set has them): share flagged

Statistics
  95% CIs: bootstrap over project groups (contracts of one project resampled together)
  seed variation: metric per repeat/seed, mean and standard deviation
  PPO vs each method: per-contract difference in score (averaged over repeats), two-sided
  cluster-bootstrap p-value, effect size (mean difference and Cohen's d_z), Holm correction over
  all comparisons of the table.

Run:  py rl_tools/analyze.py <tag> [<tag> ...]      -> verify/results/exp/<tag>/analysis.{md,json}
      py rl_tools/analyze.py --summary <tag> ...    -> one PPO row per tag (ablations, sensitivity)
"""

from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

from rl_tools.experiments import OUT, load_items, groups, safe_outcome
import rl_tools.run as R

NCAT = len(R.TYPES)
B = 2000
ORDER = ["PPO", "PPO-static", "DQN", "LinUCB", "LinTS", "UCB", "cost-greedy", "greedy-cheapest", "best-fixed",
         "SL-single", "SL-subset", "SL-subset-28f", "random", "PPO-hybrid", "PPO-ens", "PPO-rs"]
REF = "PPO"          # reference method of the comparisons (rl_tools/v3_analysis.py sets a variant)
LAST = {}            # per-contract arrays of the last analyse() call, for rl_tools/v3_analysis.py


def load_run(tag):
    d = OUT / tag
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    picks = json.loads((d / "picks.json").read_text(encoding="utf-8"))
    keep = meta["tools_used"]
    data = ROOT / meta["test_data"] if meta.get("test_data") else ROOT / meta["data"]
    _, tools, items, _ = load_items(data, meta["cost"], meta["w_time"], meta["w_tok"], keep)
    if meta.get("test_data"):
        gids = groups(items)
    else:
        g = json.loads((d / "groups.json").read_text(encoding="utf-8"))
        gids = [g[it["name"]] for it in items]
    return meta, picks, tools, items, gids


def per_contract(items, tools, runs, lam, fd=None):
    """runs: list (one per repeat) of {contract index: subset}. Returns dict of arrays [repeat, contract]."""
    nR, N = len(runs), len(items)
    keys = ["tp", "fp", "fn", "tn", "score", "util", "tok", "sec", "flag", "ltp", "lrep", "lgt", "lhit", "has"]
    A = {k: np.full((nR, N), np.nan) for k in keys}
    for r, run in enumerate(runs):
        for i, s in run.items():
            it = items[i]
            F = frozenset().union(*[it["found"][j] for j in s]) if s else frozenset()
            L = it["labels"]
            tp, fp, fn = len(F & L), len(F - L), len(L - F)
            sc, _, _, c = safe_outcome(it, s)
            A["tp"][r, i], A["fp"][r, i], A["fn"][r, i], A["tn"][r, i] = tp, fp, fn, NCAT - len(F | L)
            A["score"][r, i], A["util"][r, i] = sc, sc - lam * c
            A["tok"][r, i] = float(sum(it["tok"][j] for j in s))
            A["sec"][r, i] = float(sum(it["sec"][j] for j in s))
            A["flag"][r, i] = float(bool(F))
            det = fd.get(it["name"]) if fd else None
            if det and L:
                G = {tuple(p) for p in det["gt"]}
                rep = set()
                for j in s:
                    for cat, fns in det["findings"].get(tools[j], []):
                        rep |= {(cat, f) for f in fns} if fns else {(cat, None)}
                A["ltp"][r, i], A["lrep"][r, i], A["lgt"][r, i] = len(rep & G), len(rep), len(G)
                A["lhit"][r, i], A["has"][r, i] = float(bool(rep & G)), 1.0
    return A


def metrics(A, idx=None):
    """Micro-averaged metrics from summed counts (all repeats pooled); idx = contract subset."""
    sl = (slice(None), idx) if idx is not None else (slice(None), slice(None))
    s = {k: np.nansum(v[sl]) for k, v in A.items() if k not in ("score", "util", "tok", "sec", "flag", "lhit", "has")}
    tp, fp, fn, tn = s["tp"], s["fp"], s["fn"], s["tn"]
    P = tp / (tp + fp) if tp + fp else 0.0
    Rc = tp / (tp + fn) if tp + fn else 0.0
    f = lambda b: (1 + b * b) * P * Rc / (b * b * P + Rc) if P + Rc else 0.0
    den = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    out = {"precision": P, "recall": Rc, "F1": f(1), "F2": f(2), "FPR": fp / (fp + tn) if fp + tn else 0.0,
           "FNR": fn / (fn + tp) if fn + tp else 0.0, "MCC": (tp * tn - fp * fn) / den if den else 0.0,
           "score": float(np.nanmean(A["score"][sl])), "utility": float(np.nanmean(A["util"][sl])),
           "tokens": float(np.nanmean(A["tok"][sl])), "latency_s": float(np.nanmean(A["sec"][sl])),
           "tokens_per_TP": float(np.nansum(A["tok"][sl]) / tp) if tp else float("nan"),
           "seconds_per_TP": float(np.nansum(A["sec"][sl]) / tp) if tp else float("nan")}
    if np.nansum(A["has"][sl]):
        ltp, lrep, lgt = s["ltp"], s["lrep"], s["lgt"]
        lp = ltp / lrep if lrep else 0.0
        lr = ltp / lgt if lgt else 0.0
        out.update({"loc_precision": lp, "loc_recall": lr, "loc_F1": 2 * lp * lr / (lp + lr) if lp + lr else 0.0,
                    "loc_detect": float(np.nansum(A["lhit"][sl]) / np.nansum(A["has"][sl]))})
    return out


def cluster_ci(A, gids, contracts, keys, seed=0):
    rng = np.random.default_rng(seed)
    G = {}
    for i in contracts:
        G.setdefault(gids[i], []).append(i)
    glist = list(G.values())
    draws = {k: [] for k in keys}
    for _ in range(B):
        pick = rng.integers(len(glist), size=len(glist))
        idx = [i for g in pick for i in glist[g]]
        m = metrics(A, idx)
        for k in keys:
            draws[k].append(m.get(k, np.nan))
    return {k: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))) for k, v in draws.items()}


def paired_cluster(dvec, gids, contracts, seed=0):
    """Two-sided cluster-bootstrap test of mean(d) = 0; returns mean, CI, p, Cohen's d_z."""
    rng = np.random.default_rng(seed)
    G = {}
    for i in contracts:
        G.setdefault(gids[i], []).append(i)
    glist = list(G.values())
    d = np.array([dvec[i] for i in contracts])
    means = []
    for _ in range(B):
        pick = rng.integers(len(glist), size=len(glist))
        means.append(np.mean([dvec[i] for g in pick for i in glist[g]]))
    means = np.array(means)
    p = min(1.0, 2 * min((means <= 0).mean(), (means >= 0).mean()))
    dz = d.mean() / d.std(ddof=1) if d.std(ddof=1) > 0 else 0.0
    return float(d.mean()), (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))), p, float(dz)


def holm(ps):
    order = np.argsort(ps)
    adj, m, run = np.empty(len(ps)), len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[i]))
        adj[i] = run
    return adj


TA_MODES = (("base TA mode (n = 3)", 3), ("base TA mode, round 1", 1))


GPTLENS = "GPTLens (2 auditors + critic)"


def add_gptlens(items, tools, meta, fd, refs):
    """GPTLens-style baseline (Hu et al., 2023; rl_tools/collect_gptlens.py) as a pseudo-analyser, from the
    stored replies (datasets/tool_results/llm_gptlens.json), when every contract of the set has them."""
    from rl_tools.collect_gptlens import final
    from rl_tools.locations import functions, locate
    from verify.real_evaluator import neutralize_identifiers as nz, strip_comments
    f = ROOT / "datasets" / "tool_results" / "llm_gptlens.json"
    gl = json.loads(f.read_text(encoding="utf-8"))["contracts"] if f.exists() else {}
    if not all(it["name"] in gl and gl[it["name"]].get("critic") for it in items):
        return []
    j = len(tools)
    tools.append(GPTLENS)
    for it in items:
        rec = gl[it["name"]]
        rows = final(rec)
        calls = list(rec["auditor"]) + [rec["critic"]]
        sec = float(sum(c.get("seconds", 0.0) or 0.0 for c in calls))
        tok = float(sum((c.get("prompt_tokens", 0) or 0) + (c.get("completion_tokens", 0) or 0) for c in calls))
        cost = {"both": sec / 60 + tok / 1000, "minutes": sec / 60, "ktokens": tok / 1000,
                "norm": meta["w_time"] * sec / refs["sec_ref"] + meta["w_tok"] * tok / refs["tok_ref"]}[meta["cost"]]
        it["found"].append(frozenset(r[0] for r in rows))
        it["sec"] = np.append(it["sec"], sec)
        it["tok"] = np.append(it["tok"], tok)
        it["cost"] = np.append(it["cost"], cost)
        det = fd.get(it["name"]) if fd else None
        if det is not None:
            code = nz(strip_comments((ROOT / it["source"]).read_text(encoding="utf-8", errors="replace")))
            vocab = {fn[0] for fn in functions(code)} | {p[1] for p in det["gt"] if p[1].startswith("var:")}
            det["findings"][GPTLENS] = [[r[0], locate(str(r[1] or ""), vocab)] for r in rows]
    return [(j, GPTLENS)]


def add_base_modes(items, tools, meta, fd):
    """The base framework's TA mode (six specialists + consensus rounds) as pseudo-analysers, from the
    stored replies (datasets/tool_results/llm_ta.json), when every contract of the set has them.
    Appends to items/tools in place (indices >= the real analysers) and returns [(index, name)]."""
    from rl_offline.common import trajectory
    from rl_tools.paper_eval import TA_MAP
    from rl_tools.locations import functions, locate
    from verify.real_evaluator import neutralize_identifiers as nz, strip_comments
    ta = json.loads((ROOT / "datasets" / "tool_results" / "llm_ta.json").read_text(encoding="utf-8"))["contracts"]
    refs = meta.get("cost_refs", {"sec_ref": 1.0, "tok_ref": 1.0})
    out = add_gptlens(items, tools, meta, fd, refs)
    if not all(it["name"] in ta for it in items):
        return out
    for name, k in TA_MODES:
        j = len(tools)
        tools.append(name)
        for it in items:
            rec = ta[it["name"]]
            r = trajectory(rec, "TA", max_rounds=k)[k - 1]
            vul = r.action.vulnerabilities
            cats = frozenset(TA_MAP.get(v.type.value, v.type.value) for v in vul)
            keys = [f"ta_r1_b{b}" for b in range(6)] + [f"ta_r{m}" for m in range(2, k + 1)]
            sec = float(sum(rec["calls"][key].get("seconds", 0.0) for key in keys if key in rec["calls"]))
            tok = float(r.tokens)
            cost = {"both": sec / 60 + tok / 1000, "minutes": sec / 60, "ktokens": tok / 1000,
                    "norm": meta["w_time"] * sec / refs["sec_ref"] + meta["w_tok"] * tok / refs["tok_ref"]}[meta["cost"]]
            it["found"].append(cats)
            it["sec"] = np.append(it["sec"], sec)
            it["tok"] = np.append(it["tok"], tok)
            it["cost"] = np.append(it["cost"], cost)
            det = fd.get(it["name"]) if fd else None
            if det is not None:
                code = nz(strip_comments((ROOT / it["source"]).read_text(encoding="utf-8", errors="replace")))
                vocab = {f[0] for f in functions(code)} | {p[1] for p in det["gt"] if p[1].startswith("var:")}
                det["findings"][name] = [[TA_MAP.get(v.type.value, v.type.value),
                                          locate(str(v.location or ""), vocab) or
                                          locate(str(v.explanation or "")[:400], vocab)] for v in vul]
        out.append((j, name))
    return out


def analyse(tag, fd):
    meta, picks, tools, items, gids = load_run(tag)
    lam, N = meta["lam"], len(items)
    keys = sorted(picks)
    methods = [m for m in ORDER if m in picks[keys[0]]["picks"]]
    runs = {m: [] for m in methods}
    rep_of = lambda k: k.split("f")[0] if not k.startswith("seed") else k
    reps = sorted({rep_of(k) for k in keys})
    for m in methods:
        for rp in reps:
            run = {}
            for k in keys:
                if rep_of(k) == rp:
                    for i, s in zip(picks[k]["test_idx"], picks[k]["picks"][m]):
                        run[i] = s
            runs[m].append(run)
    T = len(tools)
    for j, t in enumerate(tools):                       # fixed baselines
        runs[f"always {t}"] = [{i: [j] for i in range(N)}]
    runs["all analysers"] = [{i: list(range(T)) for i in range(N)}]
    subs = R.all_subsets(T) if T <= 13 else []
    if subs and all(it["labels"] for it in items):
        runs["oracle"] = [{i: list(max(subs, key=lambda s: safe_outcome(it, s)[0] - lam * safe_outcome(it, s)[3]))
                           for i, it in enumerate(items)}]
    for j, name in add_base_modes(items, tools, meta, fd):   # pseudo-analysers appended after index T
        runs[name] = [{i: [j] for i in range(N)}]
    A = {m: per_contract(items, tools, rr, lam, fd) for m, rr in runs.items()}
    vul = [i for i, it in enumerate(items) if it["labels"]]
    safe = [i for i, it in enumerate(items) if not it["labels"]]
    res = {}
    ci_keys = ["precision", "recall", "F1", "score", "tokens", "latency_s", "loc_F1"]
    for m, a in A.items():
        r = {"all": metrics(a, vul)}
        r["ci"] = cluster_ci(a, gids, vul, ci_keys) if not m.startswith("always ") else {}
        per_rep = [metrics({k: v[[x]] for k, v in a.items()}, vul) for x in range(a["tp"].shape[0])]
        r["seed_sd"] = {k: float(np.std([p[k] for p in per_rep], ddof=1)) if len(per_rep) > 1 else 0.0
                        for k in ("score", "F1", "precision", "recall", "tokens")}
        r["n_runs"] = len(per_rep)
        if safe:
            r["safe_flagged"] = float(np.nanmean(a["flag"][:, safe]))
            r["safe_categories"] = float(np.nanmean(a["fp"][:, safe]))
        res[m] = r
    # PPO vs each method
    comps = {}
    LAST.clear()
    LAST.update(A=A, gids=gids, vul=vul, safe=safe, items=items)
    if REF in A:
        ref = np.nanmean(A[REF]["score"], 0)
        names = [m for m in A if m != REF]
        raw = []
        for m in names:
            d = ref - np.nanmean(A[m]["score"], 0)
            comps[m] = paired_cluster(d, gids, vul)
            raw.append(comps[m][2])
        for m, p_adj in zip(names, holm(np.array(raw))):
            comps[m] = comps[m] + (float(p_adj),)
    meta["breakdown"] = breakdown(meta, items, tools, T, runs, A, vul)
    return meta, tools[:T], res, comps, len(vul), len(safe)


KEY_METHODS = ["PPO", "PPO-static", "SL-subset-28f", "best-fixed", "LinUCB", "base TA mode (n = 3)", GPTLENS, "always llm_ba",
               "always llm_ba_med", "always llm_qwen_dasp", "always slither", "all analysers", "oracle"]


def breakdown(meta, items, tools, T, runs, A, vul):
    """Score by contract source, detection rate by base-paper bug type, and analyser usage of the learned
    methods (share of contracts on which each analyser was run, over all repeats)."""
    data = json.loads((ROOT / (meta.get("test_data") or meta["data"])).read_text(encoding="utf-8"))["contracts"]
    out = {"by_origin": {}, "per_type": {}, "usage": {}}
    origins = sorted({it["origin"] for i, it in enumerate(items) if i in set(vul)})
    for o in origins:
        idx = [i for i in vul if items[i]["origin"] == o]
        out["by_origin"][o] = {"n": len(idx), **{m: {"score": float(np.nanmean(A[m]["score"][:, idx])),
                                                     "tokens": float(np.nanmean(A[m]["tok"][:, idx]))}
                                                 for m in KEY_METHODS if m in A}}
    types = {}
    for i in vul:
        t = data[items[i]["name"]].get("paper_type")
        if t:
            types.setdefault(t, []).append(i)
    for t, idx in sorted(types.items()):
        out["per_type"][t] = {"n": len(idx), **{m: float(np.nanmean((A[m]["tp"][:, idx] > 0).astype(float)))
                                                for m in KEY_METHODS if m in A}}
    for m in ("PPO", "PPO-static", "SL-subset-28f", "LinUCB"):
        if m in runs:
            cnt, tot = np.zeros(T), 0
            for run in runs[m]:
                for i, s in run.items():
                    tot += 1
                    for j in s:
                        if j < T:
                            cnt[j] += 1
            out["usage"][m] = {"per_tool": {tools[j]: float(cnt[j] / tot) for j in range(T)},
                               "mean_analysers": float(cnt.sum() / tot)}
    return out


def fmt(x, nd=3):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{nd}f}"


def write(tag, meta, tools, res, comps, nv, ns):
    loc = any("loc_F1" in r["all"] for r in res.values())
    md = [f"# {tag}", "", f"- data: {meta.get('test_data') or meta['data']}; features {meta['features']}; "
          f"cost {meta['cost']} (λ = {meta['lam']}); {len(tools)} analysers; {nv} vulnerable"
          + (f" + {ns} safe" if ns else "") + " contracts; runs per method: " + str(res.get('PPO', {}).get('n_runs', '?')), "",
          "## Category level (micro-averaged over 9 categories × contracts; 95% project-cluster bootstrap CI)", "",
          "| Method | Score ± seed sd | Precision [CI] | Recall [CI] | F1 [CI] | F2 | FPR | FNR | MCC | Tokens | "
          "Latency (s) | Tokens / TP |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ci = lambda r, k: f" [{fmt(r['ci'][k][0])}, {fmt(r['ci'][k][1])}]" if r["ci"] else ""
    for m, r in res.items():
        a = r["all"]
        md.append(f"| {m} | {fmt(a['score'])} ± {fmt(r['seed_sd']['score'])} | {fmt(a['precision'])}{ci(r, 'precision')} | "
                  f"{fmt(a['recall'])}{ci(r, 'recall')} | {fmt(a['F1'])}{ci(r, 'F1')} | {fmt(a['F2'])} | {fmt(a['FPR'])} | "
                  f"{fmt(a['FNR'])} | {fmt(a['MCC'])} | {a['tokens']:,.0f} | {a['latency_s']:.1f} | {a['tokens_per_TP']:,.0f} |")
    if loc:
        md += ["", "## Location level (function-level ground truth)", "",
               "| Method | Loc. precision | Loc. recall | Loc. F1 [CI] | Vulnerable contracts with a correctly located finding |",
               "|---|---|---|---|---|"]
        for m, r in res.items():
            a = r["all"]
            if "loc_F1" in a:
                md.append(f"| {m} | {fmt(a['loc_precision'])} | {fmt(a['loc_recall'])} | {fmt(a['loc_F1'])}{ci(r, 'loc_F1')} | "
                          f"{100 * a['loc_detect']:.0f}% |")
    if ns:
        md += ["", "## Safe contracts", "", "| Method | Flagged | False categories / contract |", "|---|---|---|"]
        for m, r in res.items():
            md.append(f"| {m} | {100 * r['safe_flagged']:.0f}% | {r['safe_categories']:.2f} |")
    if comps:
        md += ["", "## PPO minus method (detection score; two-sided cluster bootstrap; Holm-adjusted)", "",
               "| Method | Δ score [95% CI] | Cohen's d_z | p | p (Holm) |", "|---|---|---|---|---|"]
        for m, (d, c, p, dz, pa) in comps.items():
            pf = lambda x: "< 0.001" if x < 0.001 else f"{x:.3f}"
            md.append(f"| {m} | {d:+.3f} [{c[0]:+.3f}, {c[1]:+.3f}] | {dz:+.2f} | {pf(p)} | {pf(pa)} |")
    out = OUT / tag
    (out / "analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "analysis.json").write_text(json.dumps({"results": res, "comparisons": {m: list(v) for m, v in comps.items()},
                                                   "breakdown": meta.get("breakdown", {})},
                                                  indent=1, default=float), encoding="utf-8")
    return md


def main():
    from rl_offline.common import utf8_console
    utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="+")
    ap.add_argument("--summary", action="store_true", help="one PPO row per tag")
    args = ap.parse_args()
    fdf = ROOT / "datasets" / "tool_results" / "findings_detail.json"
    fd = json.loads(fdf.read_text(encoding="utf-8")) if fdf.exists() else None
    rows = []
    for tag in args.tags:
        meta, tools, res, comps, nv, ns = analyse(tag, fd)
        md = write(tag, meta, tools, res, comps, nv, ns)
        if not args.summary:
            print("\n".join(md))
        a, sd = res["PPO"]["all"], res["PPO"]["seed_sd"]
        rows.append(f"| {tag} | {fmt(a['score'])} ± {fmt(sd['score'])} | {fmt(a['precision'])} | {fmt(a['recall'])} | "
                    f"{fmt(a['F1'])} ± {fmt(sd['F1'])} | {a['tokens']:,.0f} | {a['latency_s']:.1f} | "
                    f"{fmt(a.get('loc_F1'))} |")
    if args.summary:
        md = ["| Run | PPO score ± sd | Precision | Recall | F1 ± sd | Tokens | Latency (s) | Loc. F1 |",
              "|---|---|---|---|---|---|---|---|"] + rows
        (OUT / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print("\n".join(md))


if __name__ == "__main__":
    main()
