"""
rl_tools/plot_tradeoff.py

Cost-accuracy figure for the paper: detection score vs LLM tokens per contract, from a λ
sweep of rl_tools/run.py (--lams ... --sl) on the 13-analyser dataset.

  PPO coordinator, supervised router (SL-subset-28f), best fixed set: one point per λ
  single analysers, all 13 analysers, oracle: at the main λ
  base paper's TA mode (n=3, round 1) and BA mode: rl_tools/score_ta.py on the same contracts

Run:  py rl_tools/plot_tradeoff.py [--run verify/results/tools/<ts>] [--ta <ta_comparison.json>]
Out:  verify/results/figures/tradeoff.{png,pdf} and tradeoff_table.md
"""

from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# validated categorical slots (dataviz default palette, light); identity also by marker + label
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"


def latest_sweep() -> Path:
    runs = sorted((ROOT / "verify" / "results" / "tools").glob("2*/results.json"))
    for r in reversed(runs):
        m = json.loads(r.read_text(encoding="utf-8"))["metadata"]
        if len(m["lams"]) > 3 and Path(m["data"]).name == "agents_live_qwen_tools.json":
            return r.parent
    raise SystemExit("no λ sweep on agents_live_qwen_tools.json found")


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=None)
    ap.add_argument("--ta", default="verify/results/tools/20261121-172401/ta_comparison.json")
    args = ap.parse_args()
    run = Path(args.run) if args.run else latest_sweep()
    d = json.loads((run / "results.json").read_text(encoding="utf-8"))
    meta, res = d["metadata"], d["results"]
    lams = sorted(meta["lams"])
    main = res[str(meta["main_lam"])] if str(meta["main_lam"]) in res else res[f"{meta['main_lam']:g}"]
    ta = json.loads((ROOT / args.ta).read_text(encoding="utf-8"))["methods"]
    get = lambda lam: res.get(str(lam)) or res[f"{lam:g}"]

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED, "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=200)
    ax.grid(True, color=GRID, lw=0.6, zorder=0)
    ax.set_xscale("log")

    # single analysers (context, recessive)
    X0 = 120                                   # where 0-LLM-token runs (Slither only) are drawn
    YMIN = 0.45
    hidden = [t for t in meta["tools"] if main[t]["score"][0] < YMIN]
    for t in meta["tools"]:
        r = main[t]
        if r["score"][0] >= YMIN:
            ax.scatter(max(r["llm_tokens"], X0), r["score"][0], s=14, color="#b9b8b1", zorder=2, lw=0)
    ax.scatter([], [], s=14, color="#b9b8b1", label="single analyser (always)")

    curves = [("PPO", "RL coordinator (PPO), λ sweep", BLUE, "o"),
              ("SL-subset-28f", "supervised router (random forest)", ORANGE, "s"),
              ("best-fixed", "best fixed set", AQUA, "^")]
    rows = []
    for m, label, col, mk in curves:
        pts = [(max(get(l)[m]["llm_tokens"], X0), get(l)[m]["score"][0], l) for l in lams if m in get(l)]
        pts.sort()
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=2 if m != "best-fixed" else 1.2,
                ls="-" if m != "best-fixed" else ":", zorder=3)
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=36, color=col, marker=mk, zorder=4,
                   edgecolor="white", linewidth=1.5, label=label)
        rows += [(m, l, get(l)[m]["llm_tokens"], y) for x, y, l in pts]
    for l in (0.3, 0.08, 0.02):
        if any(abs(l - x) < 1e-9 for x in lams):
            x, y = get(l)["PPO"]["llm_tokens"], get(l)["PPO"]["score"][0]
            ax.annotate(f"λ={l:g}", (x, y), xytext=(-7, 5), textcoords="offset points", fontsize=7, color=BLUE, ha="right",
                        bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none", "alpha": 0.85}, zorder=6)
    ax.annotate("Slither only\n(0 LLM tokens)", (X0, 0.486), xytext=(4, 4), textcoords="offset points",
                fontsize=7, color=MUTED)

    base = [("TA@3 (base TA mode, n=3)", "paper TA mode (n=3)"), ("TA@1 (base TA mode, round 1)", "paper TA, round 1"),
            ("BA@1 (base BA mode, 1 call)", "paper BA mode")]
    offs = {"paper TA mode (n=3)": (0, 9, "center"), "paper TA, round 1": (4, -15, "right"),
            "paper BA mode": (10, -4, "left")}
    for k, label in base:
        r = ta[k]
        ax.scatter(r["tokens"], r["score"][0], s=60, marker="D", color=YELLOW, edgecolor=INK, lw=0.8, zorder=5)
        dx, dy, ha = offs[label]
        ax.annotate(label, (r["tokens"], r["score"][0]), xytext=(dx, dy), textcoords="offset points",
                    fontsize=7.5, color=INK, ha=ha)
        rows.append((label, meta["main_lam"], r["tokens"], r["score"][0]))
    ax.scatter([], [], s=60, marker="D", color=YELLOW, edgecolor=INK, lw=0.8, label="base paper modes")
    r = main["all tools"]
    ax.scatter(r["llm_tokens"], r["score"][0], s=50, marker="X", color=INK, zorder=5)
    ax.annotate("all 13\nanalysers", (r["llm_tokens"], r["score"][0]), xytext=(-2, -22),
                textcoords="offset points", fontsize=7.5, color=INK, ha="left")
    r = main["oracle"]
    ax.axhline(r["score"][0], color=MUTED, lw=1, ls="--", zorder=1)
    ax.annotate(f"oracle (perfect per-contract choice, λ={meta['main_lam']:g}): {r['score'][0]:.3f}",
                (X0, r["score"][0]), xytext=(0, 4), textcoords="offset points",
                fontsize=7.5, color=MUTED)

    ax.set_xlim(X0 * 0.8, 45000)
    ax.set_ylim(YMIN, 0.97)
    if hidden:
        ax.text(0.99, 0.01, f"not shown (score < {YMIN}): {', '.join(hidden)}", transform=ax.transAxes,
                fontsize=6.5, color=MUTED, ha="right", va="bottom")
    ax.set_xlabel("LLM tokens per contract (log scale)")
    ax.set_ylabel("Detection score (0.6·recall + 0.4·precision)")
    ax.set_title(f"Cost vs accuracy on {meta['n_contracts']} contracts, {len(meta['tools'])} analysers "
                 f"(5-fold CV)", fontsize=9.5, color=INK, loc="left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=7.5, loc="lower right", bbox_to_anchor=(1.0, 0.05))
    out = ROOT / "verify" / "results" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out / "tradeoff.png")
    fig.savefig(out / "tradeoff.pdf")
    md = [f"# Cost vs accuracy (source: {run.relative_to(ROOT)})", "",
          "| Method | λ | LLM tokens / contract | Score |", "|---|---|---|---|"]
    md += [f"| {m} | {l:g} | {x:,.0f} | {y:.3f} |" for m, l, x, y in rows]
    (out / "tradeoff_table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Saved {out.relative_to(ROOT)}/tradeoff.png, .pdf, tradeoff_table.md")


if __name__ == "__main__":
    main()
