"""
paper/make_figures2.py

Figures added after the guide's feedback, drawn from the runs of rl_tools/experiments.py and their
analysis (rl_tools/analyze.py):
  fig7_convergence   PPO training curves (episode return, policy entropy), mean ± sd over runs; DQN return
  fig8_pareto        detection score against LLM tokens per contract, every method; Pareto frontier
  fig9_confusion     labelled category against reported category for the coordinator
  fig10_ablation     ablations and PPO sensitivity (score ± sd over seeds)
  fig11_embedding    UniXcoder vs CodeBERT at K = 8, 16, 32, 64 (score ± sd) and explained variance
Each figure is drawn only when its runs exist. Print figures (light surface), palette from the
dataviz reference instance; at most three categorical hues per chart, other marks neutral grey.

Run:  py paper/make_figures2.py
"""

from __future__ import annotations
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

EXP = ROOT / "verify" / "results" / "exp"
OUT = HERE / "figures"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 10, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.8})


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def analysis(tag):
    f = EXP / tag / "analysis.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


# ── convergence ──────────────────────────────────────────────────────────────

def curves(tag, method):
    c = json.loads((EXP / tag / "curves.json").read_text(encoding="utf-8"))
    grid = np.arange(2000, 40001, 2000)
    rows = {"ep_reward": [], "entropy": []}
    for run in c.values():
        r = run.get(method)
        if not r:
            continue
        t = np.array([x["t"] for x in r])
        for k in rows:
            v = np.array([np.nan if x.get(k) is None else x[k] for x in r], float)
            ok = ~np.isnan(v)
            if ok.sum() > 1:
                rows[k].append(np.interp(grid, t[ok], v[ok], left=np.nan))
    return grid, {k: np.array(v) for k, v in rows.items() if v}


def fig_convergence(tag="main269"):
    if not (EXP / tag / "curves.json").exists():
        return
    g, ppo = curves(tag, "PPO")
    _, dqn = curves(tag, "DQN")
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    ax = axes[0]
    for data, col, name in ((ppo, BLUE, "PPO"), (dqn, ORANGE, "DQN")):
        if "ep_reward" not in data:
            continue
        m, s = np.nanmean(data["ep_reward"], 0), np.nanstd(data["ep_reward"], 0)
        ax.fill_between(g / 1000, m - s, m + s, color=col, alpha=0.18, linewidth=0)
        ax.plot(g / 1000, m, color=col, linewidth=2)
        ax.text(g[-1] / 1000 + 0.6, m[-1], name, color=INK, va="center", fontsize=9)
    ax.set_xlabel("Training steps (thousands)")
    ax.set_ylabel("Mean episode return (= utility)")
    ax.set_title("(a) Return during training", fontsize=10, color=INK)
    ax.set_xlim(0, 45)
    clean(ax)
    ax = axes[1]
    if "entropy" in ppo:
        m, s = np.nanmean(ppo["entropy"], 0), np.nanstd(ppo["entropy"], 0)
        ax.fill_between(g / 1000, m - s, m + s, color=BLUE, alpha=0.18, linewidth=0)
        ax.plot(g / 1000, m, color=BLUE, linewidth=2)
    ax.set_xlabel("Training steps (thousands)")
    ax.set_ylabel("Policy entropy (nats)")
    ax.set_title("(b) PPO policy entropy", fontsize=10, color=INK)
    clean(ax)
    n = len(ppo.get("ep_reward", []))
    fig.text(0.5, -0.02, f"Mean ± one standard deviation over {n} PPO runs (5 folds × 5 seeds)",
             ha="center", fontsize=8.5, color=INK2)
    fig.tight_layout()
    fig.savefig(OUT / "fig7_convergence.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ── Pareto ───────────────────────────────────────────────────────────────────

SHORT = {"base TA mode (n = 3)": "TA mode", "base TA mode, round 1": "TA round 1", "all analysers": "All 13",
         "always llm_ba": "BA mode (llm_ba)", "always llm_ba_med": "llm_ba_med", "always llm_ba_dasp": "llm_ba_dasp",
         "always llm_qwen_dasp": "llm_qwen_dasp", "always llm_qwen_ba": "llm_qwen_ba", "always llm_qwen_think": "llm_qwen_think",
         "always slither": "Slither", "always spec_0": "spec_0", "SL-subset-28f": "SL-subset-28f",
         "greedy-cheapest": "Greedy cheapest", "cost-greedy": "Cost-greedy", "best-fixed": "Best fixed"}


def fig_pareto(tag="main269"):
    a = analysis(tag)
    if not a:
        return
    R = a["results"]
    show = {"PPO": (-8, 7), "SL-subset-28f": (8, 5), "best-fixed": (8, 4), "LinUCB": (8, -4),
            "always llm_ba": (-8, -2), "always llm_qwen_dasp": (8, -2), "LinTS": (8, -3),
            "UCB": (8, 2), "PPO-static": (-8, 2), "SL-single": (-8, -2), "cost-greedy": (-8, -2),
            "greedy-cheapest": (0, 9), "base TA mode (n = 3)": (0, 9), "base TA mode, round 1": (0, -10),
            "DQN": (0, -10)}
    pts = {m: (R[m]["all"]["tokens"], R[m]["all"]["score"]) for m in show if m in R}   # oracle drawn as a note
    fig, ax = plt.subplots(figsize=(7.0, 3.9))
    front = []                                   # non-dominated practical methods (oracle excluded)
    for m, (t, s) in sorted(pts.items(), key=lambda kv: (kv[1][0], -kv[1][1])):
        if not front or s > front[-1][2]:
            front.append((m, t, s))
    ax.plot([t for _, t, _ in front], [s for *_, s in front], color=GREY, linewidth=1.2, linestyle="--", zorder=1)
    names = {"DQN": "DQN = all 13 analysers", "PPO-static": "PPO-static", "UCB": "UCB1"}
    for m, (t, s) in pts.items():
        col = BLUE if m == "PPO" else (ORANGE if m.startswith("base TA") else GREY)
        ax.scatter(t, s, s=60 if m == "PPO" else 30, color=col, edgecolor="white", linewidth=1.5, zorder=3)
        dx, dy = show[m]
        ax.annotate(names.get(m, SHORT.get(m, m)), (t, s), textcoords="offset points", xytext=(dx, dy),
                    fontsize=8, color=INK, ha="center" if dx == 0 else ("left" if dx > 0 else "right"),
                    va="center")
    if "oracle" in R:
        o = R["oracle"]["all"]
        ax.annotate(f"per-contract oracle: {o['score']:.3f} at {o['tokens']:,.0f} tokens (off scale)",
                    xy=(o["tokens"], 0.80), xytext=(o["tokens"], 0.789), fontsize=8, color=INK2,
                    va="center", ha="left", arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.8, relpos=(0, 0.5)), annotation_clip=False)
    ax.set_xscale("log")
    ax.set_xlim(1300, 45000)
    ax.set_ylim(0.665, 0.80)
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
    ax.xaxis.set_major_locator(FixedLocator([1500, 2000, 3000, 5000, 10000, 20000, 30000]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlabel("LLM tokens per contract (log scale)")
    ax.set_ylabel("Detection score")
    clean(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig8_pareto.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ── confusion ────────────────────────────────────────────────────────────────

def fig_confusion(tag="main269", method="PPO"):
    from rl_tools.analyze import load_run
    import rl_tools.run as R
    if not (EXP / tag / "picks.json").exists():
        return
    meta, picks, tools, items, gids = load_run(tag)
    cats = list(R.TYPES)
    M = np.zeros((len(cats), len(cats) + 1))           # rows: labelled; cols: reported (+ "none")
    nrow = np.zeros(len(cats))
    for k, v in picks.items():
        for i, s in zip(v["test_idx"], v["picks"][method]):
            it = items[i]
            F = frozenset().union(*[it["found"][j] for j in s]) if s else frozenset()
            for l in it["labels"]:
                r = cats.index(l)
                nrow[r] += 1
                for f in F:
                    M[r, cats.index(f)] += 1
                if not F:
                    M[r, -1] += 1
    keep = nrow > 0
    share = M[keep] / nrow[keep, None]
    names = [c.replace("_", " ") for c in cats]
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    im = ax.imshow(share, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_yticks(range(keep.sum()))
    ax.set_yticklabels([f"{n} ({int(c / len(set(k.split('f')[0] for k in picks)))})"
                        for n, c in zip(np.array(names)[keep], nrow[keep])], fontsize=8)
    ax.set_xticks(range(len(cats) + 1))
    ax.set_xticklabels(names + ["nothing reported"], rotation=35, ha="right", fontsize=8)
    for r in range(share.shape[0]):
        for c in range(share.shape[1]):
            if share[r, c] >= 0.05:
                ax.text(c, r, f"{share[r, c]:.2f}", ha="center", va="center", fontsize=7,
                        color="white" if share[r, c] > 0.55 else INK)
    ax.set_ylabel("Labelled category (contracts)")
    ax.set_xlabel("Category reported by the coordinator")
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("Share of labelled contracts", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "fig9_confusion.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ── ablations and sensitivity ────────────────────────────────────────────────

ABL = [("A1: full (4 features)", "main269"), ("A2: + embeddings (reference)", "main269_emb"),
       ("A4: no cost (λ = 0)", "A4_nocost"), ("A5: without Slither", "A5_noslither"),
       ("A6: gpt-oss agents only (no Slither)", "A6_gptoss"), ("A7: Qwen agents only (no Slither)", "A7_qwen"),
       ("A9: category count in state", "A9_count"), ("A9: coarse categories in state", "A9_coarse"),
       ("lr 1e-4", "hp_lr1e-4"), ("lr 1e-3", "hp_lr1e-3"), ("γ 0.9", "hp_g0.9"), ("γ 0.99", "hp_g0.99"),
       ("clip 0.1", "hp_clip0.1"), ("clip 0.3", "hp_clip0.3")]


def fig_ablation():
    rows = []
    for lab, tag in ABL:
        a = analysis(tag)
        if a and "PPO" in a["results"]:
            r = a["results"]["PPO"]
            rows.append((lab, r["all"]["score"], r["seed_sd"]["score"], r["all"]["tokens"]))
    if "main269" in [t for _, t in ABL] and analysis("main269"):
        st = analysis("main269")["results"].get("PPO-static")
        if st:
            rows.insert(2, ("A3: no findings in state (PPO-static)", st["all"]["score"], st["seed_sd"]["score"],
                            st["all"]["tokens"]))
    if len(rows) < 4:
        return
    ref = next((s for l, s, *_ in rows if l.startswith("A2")), rows[0][1])
    fig, ax = plt.subplots(figsize=(7.0, 0.28 * len(rows) + 0.9))
    y = np.arange(len(rows))[::-1]
    for yy, (lab, s, sd, tok) in zip(y, rows):
        col = BLUE if lab.startswith("A2") else GREY
        ax.barh(yy, s, height=0.6, color=col, edgecolor="white", linewidth=2)
        ax.errorbar(s, yy, xerr=sd, color=INK, capsize=2, linewidth=0.8)
        ax.text(s + sd + 0.004, yy, f"{s:.3f}  ({tok:,.0f} tokens)", va="center", fontsize=8, color=INK)
    ax.axvline(ref, color=BLUE, linewidth=0.8, linestyle="--")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8.5)
    ax.set_xlim(min(r[1] for r in rows) - 0.06, max(r[1] + r[2] for r in rows) + 0.09)
    ax.set_xlabel("Detection score of the PPO coordinator (± sd over seeds)")
    clean(ax)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig10_ablation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ── embeddings ───────────────────────────────────────────────────────────────

def fig_embedding():
    TR = ROOT / "datasets" / "tool_results"
    ks = [8, 16, 32, 64]
    data = {}
    for m, col in (("unixcoder", BLUE), ("codebert", ORANGE)):
        pts = []
        for k in ks:
            a = analysis(f"emb_{m}{k}")
            f = TR / ("union_emb_tools.json" if (m, k) == ("unixcoder", 16) else f"union_emb_{m}{k}_tools.json")
            if not a or not f.exists():
                continue
            ev = json.loads(f.read_text(encoding="utf-8"))["embedding"]["explained_variance"]
            r = a["results"]["PPO"]
            pts.append((k, r["all"]["score"], r["seed_sd"]["score"], ev))
        if pts:
            data[m] = (col, pts)
    if not data:
        return
    base = analysis("emb_none_all28")
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for m, (col, pts) in data.items():
        k, s, sd, ev = map(np.array, zip(*pts))
        axes[0].errorbar(k * (1.03 if m == "codebert" else 0.97), s, yerr=sd, color=col, linewidth=2, marker="o",
                         markersize=5, capsize=2, label="UniXcoder" if m == "unixcoder" else "CodeBERT")
        axes[1].plot(k, 100 * ev, color=col, linewidth=2, marker="o", markersize=5)
        axes[1].text(k[-1] * 1.12, 100 * ev[-1], "UniXcoder" if m == "unixcoder" else "CodeBERT", va="center",
                     fontsize=9)
    for tg, lab, va in (("union", "no embedding, 4 features", "bottom"), ("emb_none_all28", "no embedding, 28 features", "top")):
        bb = analysis(tg)
        if bb:
            b = bb["results"]["PPO"]["all"]["score"]
            axes[0].axhline(b, color=GREY, linestyle="--", linewidth=1)
            axes[0].text(6.2, b + (0.0008 if va == "bottom" else -0.0008), lab, fontsize=7.5, color=INK2, va=va,
                         ha="left")
    axes[0].legend(fontsize=8, frameon=False, loc="upper right")
    axes[0].set_ylim(0.712, 0.775)
    for ax, yl, t in ((axes[0], "PPO detection score (± sd)", "(a) Coordinator score, union set"),
                      (axes[1], "Variance explained (%)", "(b) PCA fitted on the 269 development contracts")):
        ax.set_xscale("log", base=2)
        ax.set_xticks(ks)
        ax.set_xticklabels([str(k) for k in ks])
        ax.set_xlim(6, 120)
        ax.set_xlabel("Embedding components K")
        ax.set_ylabel(yl)
        ax.set_title(t, fontsize=10, color=INK)
        clean(ax)
    fig.tight_layout()
    fig.savefig(OUT / "fig11_embedding.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ── external test: per type and analyser usage ───────────────────────────────

TYPE_NAME = {"TOD": "Front running (TOD)", "arithmetic": "Arithmetic", "bad_randomness": "Bad randomness",
             "cve": "Real-world CVE", "gasless_send": "Gasless send", "reentrancy": "Reentrancy",
             "time_manipulation": "Time manipulation", "tx_origin": "tx.origin", "unchecked_send": "Unchecked send",
             "unsafe_delegatecall": "Unsafe delegatecall", "unsafe_suicide": "Unsafe selfdestruct"}


def fig_external(tag="paper_emb"):
    a = analysis(tag)
    if not a:
        return
    pt = a["breakdown"]["per_type"]
    meth = (("PPO", BLUE, "PPO coordinator"), ("base TA mode (n = 3)", ORANGE, "TA mode"),
            ("always llm_ba", AQUA, "BA mode (llm_ba)"))
    types = sorted(pt, key=lambda k: pt[k]["PPO"])
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.9), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axes[0]
    y = np.arange(len(types))
    h = 0.26
    for j, (m, col, lab) in enumerate(meth):
        ax.barh(y + (1 - j) * h, [pt[t][m] for t in types], height=h, color=col, edgecolor="white",
                linewidth=0.6, label=lab)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{TYPE_NAME.get(t, t)} ({pt[t]['n']})" for t in types], fontsize=8)
    ax.set_xlim(0, 1.02)
    ax.set_xlabel("Share of contracts detected")
    ax.set_title("(a) Detection rate by type", fontsize=10, color=INK)
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    clean(ax)
    ax.grid(axis="y", visible=False)
    ax = axes[1]
    runs = (("main269", GREY, "Development, 4 features"), ("main269_emb", BLUE, "Development, + embeddings"),
            (tag, ORANGE, "External test, + embeddings"))
    U = {t: analysis(t)["breakdown"]["usage"]["PPO"]["per_tool"] for t, *_ in runs if analysis(t)}
    tools = ["slither", "spec_0", "llm_ba", "llm_ba_med", "llm_ba_dasp", "llm_qwen_ba", "llm_qwen_think",
             "llm_qwen_dasp"]
    tools = [t for t in tools if any(u.get(t, 0) >= 0.02 for u in U.values())]
    y = np.arange(len(tools))[::-1]
    for j, (t, col, lab) in enumerate(runs):
        if t in U:
            ax.barh(y + (1 - j) * h, [100 * U[t].get(k, 0) for k in tools], height=h, color=col,
                    edgecolor="white", linewidth=0.6, label=lab)
    ax.set_yticks(y)
    ax.set_yticklabels(tools, fontsize=8)
    ax.set_xlabel("Contracts on which the analyser was run (%)")
    ax.set_xlim(0, 60)
    ax.set_title("(b) Analysers chosen by the coordinator", fontsize=10, color=INK)
    ax.legend(fontsize=7.5, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.33))
    clean(ax)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig12_external.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for f in (fig_convergence, fig_pareto, fig_confusion, fig_ablation, fig_embedding, fig_external):
        f()
        print("done", f.__name__)
