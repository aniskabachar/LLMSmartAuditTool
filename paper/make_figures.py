"""
paper/make_figures.py

Figures and equation images for the paper (paper/build_paper.py), all from saved results:
  fig1_framework.png      proposed framework (coordinator loop + offline training)
  fig2_tradeoff.png       copy of verify/results/figures/tradeoff.png (rl_tools/plot_tradeoff.py)
  fig3_paper_benchmark.png score of each method on the base paper's benchmark (115 contracts)
  fig4_per_type.png       detection rate per bug type (paper's labelled dataset)
  fig5_usage.png          analysers the coordinator runs, 4 features vs with embeddings
  fig6_union.png          union set: score by source, 4 features vs embeddings
  eq/eqN.png              equations (matplotlib mathtext)
Run:  py paper/make_figures.py
"""

from __future__ import annotations
import json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "figures"
EQ = OUT / "eq"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"
INK, MUTED, GRID, GREY = "#1f1f1e", "#6b6a64", "#e4e3de", "#b9b8b1"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "mathtext.fontset": "stix"})


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(True, axis="y", color=GRID, lw=0.6, zorder=0)
    ax.set_axisbelow(True)


# ── Figure 1: framework ───────────────────────────────────────────────────────
def fig_framework():
    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=220)
    ax.set_xlim(0, 100); ax.set_ylim(0, 64); ax.axis("off")

    def box(x, y, w, h, text, fc="#ffffff", ec=INK, bold=False, fs=8.2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    fc=fc, ec=ec, lw=1.0))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=INK, wrap=True)

    def arrow(x1, y1, x2, y2, text="", dx=0, dy=1.2, ls="-"):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.0, linestyle=ls, shrinkA=2, shrinkB=2))
        if text:
            ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, text, ha="center", va="bottom", fontsize=7, color=MUTED)

    ax.text(1, 60, "Audit-time loop (one episode per contract)", ha="left", fontsize=9, fontweight="bold")
    box(1, 44, 16, 11, "Smart contract\n(.sol source)", fc="#eef4fc")
    box(22, 44, 20, 11, "Comment stripping;\n28 code features;\nUniXcoder embedding\n→ PCA (16)", fc="#eef4fc")
    box(47, 44, 20, 11, "State $s_t$:\nfeatures, analysers run,\ncategories found,\ncost so far", fc="#eef4fc")
    box(72, 44, 26, 11, "PPO coordinator $\\pi_\\theta(a\\,|\\,s_t)$\nrun analyser $a$ or STOP\n(repeats masked)", fc="#fff3e0", bold=False)
    arrow(17, 49.5, 22, 49.5); arrow(42, 49.5, 47, 49.5); arrow(67, 49.5, 72, 49.5)

    box(56, 21, 42, 16, "Analyser pool (13)\n• Slither 0.11.6 (local, no LLM tokens)\n• 6 base TA specialist agents (gpt-oss-120b)\n"
        "• 3 generalist BA agents (gpt-oss-120b)\n• 3 Qwen 3.8 27B agents (second model family)", fc="#ffffff", fs=7.6)
    arrow(85, 44, 85, 37, "run $a$", dx=4.5, dy=-1.5)
    box(14, 23, 30, 12, "Findings → DASP categories;\nunion $F_t$ updated;\ncost $t/60 + k/1000$", fc="#ffffff")
    arrow(56, 29, 44, 29, "findings", dy=0.6)
    arrow(40, 35, 55, 44, "next state", dx=-6, dy=0.5)
    box(45, 58, 29, 4.5, "Audit report (categories, details, tokens)", fc="#eaf7f1", fs=7.4)
    arrow(85, 55, 74.5, 60.2, "STOP", dx=4, dy=0.2, ls="--")

    ax.plot([1, 99], [17.5, 17.5], color=GRID, lw=1)
    ax.text(50, 14.5, "Offline training (no API calls during learning)", ha="center", fontsize=9, fontweight="bold")
    box(1, 1, 22, 10.5, "Replies collected once\nfor every contract ×\nanalyser (Groq free tier)", fc="#f4f4f2")
    box(27, 1, 22, 10.5, "Replay environment:\nreward $\\Delta$score $-\\,\\lambda\\cdot$cost;\nreturn = utility $U$", fc="#f4f4f2")
    box(53, 1, 20, 10.5, "PPO (SB3), 40k steps;\n5-fold CV × 3 repeats;\npolicy $\\pi_\\theta$ used above", fc="#f4f4f2")
    box(77, 1, 21, 10.5, "Baselines: fixed sets,\nTA/BA modes, supervised\nrouters, oracle", fc="#f4f4f2")
    arrow(23, 6.2, 27, 6.2); arrow(49, 6.2, 53, 6.2); arrow(73, 6.2, 77, 6.2)
    fig.savefig(OUT / "fig1_framework.png", bbox_inches="tight")
    plt.close(fig)


# ── Figure 3: paper benchmark ─────────────────────────────────────────────────
def fig_paper_benchmark():
    e = json.loads((ROOT / "verify/results/paper_eval/paper_eval_emb.json").read_text(encoding="utf-8"))["groups"]
    b = json.loads((ROOT / "verify/results/paper_eval/paper_eval.json").read_text(encoding="utf-8"))["groups"]
    g = "Labelled + CVE (115)"
    rows = [("RL coordinator\n(+ embeddings)", e[g]["RL coordinator (mean of seeds)"], BLUE),
            ("RL coordinator\n(4 features)", b[g]["RL coordinator (mean of seeds)"], BLUE),
            ("Supervised router\n(+ embeddings)", e[g]["SL-subset-28f"], ORANGE),
            ("Paper TA mode\n(n = 3)", e[g]["base TA mode (n=3)"], YELLOW),
            ("Paper BA mode\n(1 call)", e[g]["always llm_ba"], YELLOW),
            ("Always\nQwen-DASP", e[g]["always llm_qwen_dasp"], GREY),
            ("All 13\nanalysers", e[g]["all 13 analysers"], GREY),
            ("Always\nSlither", e[g]["always slither"], GREY)]
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=220)
    xs = range(len(rows))
    for i, (lab, r, col) in enumerate(rows):
        ax.bar(i, r["score"], width=0.62, color=col, zorder=3, alpha=0.55 if "(4 features)" in lab else 1)
        ax.errorbar(i, r["score"], yerr=[[r["score"] - r["ci"][0]], [r["ci"][1] - r["score"]]],
                    color=INK, lw=0.8, capsize=2.5, zorder=4)
        ax.text(i, r["ci"][1] + 0.012, f"{r['score']:.3f}\n{r['tokens']:,.0f} tok", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(list(xs)); ax.set_xticklabels([r[0] for r in rows], fontsize=7.5)
    ax.set_ylim(0, 0.9); ax.set_ylabel("Detection score (95% CI)")
    clean(ax)
    fig.tight_layout(); fig.savefig(OUT / "fig3_paper_benchmark.png"); plt.close(fig)


# ── Figure 4: per bug type ────────────────────────────────────────────────────
def fig_per_type():
    md = (ROOT / "verify/results/paper_eval/paper_eval_emb.md").read_text(encoding="utf-8")
    sec = md.split("## Detection rate per bug type")[1].split("##")[0]
    lines = [l for l in sec.splitlines() if l.startswith("|") and not l.startswith("|---")]
    head = [c.strip() for c in lines[0].strip("|").split("|")]
    data = [[c.strip() for c in l.strip("|").split("|")] for l in lines[1:]]
    names = {"TOD": "Transaction order dep.", "arithmetic": "Integer overflow", "bad_randomness": "Bad randomness",
             "gasless_send": "Gasless send", "reentrancy": "Reentrancy", "time_manipulation": "Timestamp dep.",
             "tx_origin": "tx.origin auth.", "unchecked_send": "Unchecked send",
             "unsafe_delegatecall": "Unsafe delegatecall", "unsafe_suicide": "Unprotected selfdestruct"}
    cols = ["RL coordinator\n(+ emb.)", "Paper TA\nmode (n=3)", "Paper BA\nmode", "Always\nQwen-DASP", "All 13\nanalysers"]
    import numpy as np
    M = np.array([[float(c.rstrip("%")) for c in r[2:]] for r in data])
    fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=220)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("b", ["#f4f8fd", "#86b6ef", "#2a78d6", "#104281"])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0f}%", ha="center", va="center", fontsize=8,
                    color="white" if M[i, j] >= 60 else INK)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols, fontsize=8)
    ax.set_yticks(range(len(data))); ax.set_yticklabels([f"{names[r[0]]} (n={r[1]})" for r in data], fontsize=8)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(1, len(cols))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(data))], minor=True)
    ax.grid(which="minor", color="white", lw=2)
    fig.tight_layout(); fig.savefig(OUT / "fig4_per_type.png"); plt.close(fig)


# ── Figure 5: analyser usage ──────────────────────────────────────────────────
def fig_usage():
    def usage(md):
        line = [l for l in md.splitlines() if l.startswith("Analysers the coordinators ran")][0]
        return {k: float(v) for k, v in re.findall(r"(\w+) (\d+)%", line.split(":", 1)[1])}
    b = usage((ROOT / "verify/results/paper_eval/paper_eval.md").read_text(encoding="utf-8"))
    e = usage((ROOT / "verify/results/paper_eval/paper_eval_emb.md").read_text(encoding="utf-8"))
    tools = ["llm_ba", "llm_ba_med", "llm_ba_dasp", "spec_0", "llm_qwen_ba", "llm_qwen_think",
             "llm_qwen_dasp", "slither"]
    labels = ["BA (low)", "BA (medium)", "BA-DASP", "Specialist 0", "Qwen BA", "Qwen think",
              "Qwen DASP", "Slither"]
    fig, ax = plt.subplots(figsize=(7.0, 3.2), dpi=220)
    import numpy as np
    x = np.arange(len(tools)); w = 0.38
    ax.bar(x - w / 2 - 0.01, [b.get(t, 0) for t in tools], w, color=GREY, label="4 code features", zorder=3)
    ax.bar(x + w / 2 + 0.01, [e.get(t, 0) for t in tools], w, color=BLUE, label="4 features + 16 embedding components", zorder=3)
    for i, t in enumerate(tools):
        for dx, v in ((-w / 2, b.get(t, 0)), (w / 2, e.get(t, 0))):
            if v:
                ax.text(i + dx, v + 1, f"{v:.0f}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7.8)
    ax.set_ylabel("Contracts on which the\nanalyser was run (%)")
    ax.axvspan(3.5, 6.5, color="#fdf0e8", zorder=0)
    ax.text(5, 56, "Qwen family", ha="center", fontsize=8, color=MUTED)
    ax.set_ylim(0, 60); clean(ax)
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(); fig.savefig(OUT / "fig5_usage.png"); plt.close(fig)


# ── Figure 6: union set by source ─────────────────────────────────────────────
def fig_union():
    base = json.loads((ROOT / "verify/results/tools/20261202-153631/results.json").read_text(encoding="utf-8"))["by_origin"]
    emb = json.loads((ROOT / "verify/results/tools/20261202-154536/results.json").read_text(encoding="utf-8"))["by_origin"]
    srcs = ["paper_labeled", "smartbugs", "smartbugs_curated", "solidifi"]
    names = ["Paper labelled\n(n=43)", "SmartBugs curated,\nfirst set (n=69)", "SmartBugs curated,\nadded set (n=53)", "SolidiFI\n(n=200)"]
    series = [("PPO, 4 features", base, "PPO", GREY), ("PPO, + embeddings", emb, "PPO", BLUE),
              ("Best fixed set", base, "best-fixed", AQUA), ("Always Qwen-DASP", base, "llm_qwen_dasp", ORANGE)]
    import numpy as np
    x = np.arange(len(srcs)); w = 0.2
    fig, ax = plt.subplots(figsize=(7.0, 3.3), dpi=220)
    for k, (lab, d, m, col) in enumerate(series):
        v = [d[s]["methods"][m]["score"][0] for s in srcs]
        ax.bar(x + (k - 1.5) * (w + 0.015), v, w, color=col, label=lab, zorder=3)
    ax.set_xticks(x); ax.set_xticklabels(names, fontsize=8)
    ax.set_ylim(0.4, 0.9); ax.set_ylabel("Detection score")
    clean(ax); ax.legend(frameon=False, fontsize=7.5, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout(); fig.savefig(OUT / "fig6_union.png"); plt.close(fig)


# ── equations ─────────────────────────────────────────────────────────────────
EQS = {
    1: r"$P=\dfrac{|F\cap L|}{|F|},\qquad R=\dfrac{|F\cap L|}{|L|}$",
    2: r"$s(F,L)=0.6\,R+0.4\,P$",
    3: r"$c_i=\dfrac{t_i}{60}+\dfrac{k_i}{1000}$",
    4: r"$\tilde{c}_i=w_t\,\dfrac{t_i}{\bar{t}}+w_k\,\dfrac{k_i}{\bar{k}},\qquad w_t+w_k=1$",
    5: r"$U(S)=s\left(\bigcup_{i\in S}F_i,\;L\right)-\lambda\sum_{i\in S}c_i$",
    6: r"$\mathbf{s}_t=\left[\tilde{x},\;\mathbf{u}_t,\;\mathbf{f}_t,\;\min(C_t/10,\,1)\right],\qquad \tilde{x}=\mathrm{clip}\left(\dfrac{x-\mu}{\sigma},-10,10\right)$",
    7: r"$r_t=s(F_t,L)-s(F_{t-1},L)-\lambda\,c_{a_t}$",
    8: r"$\sum_{t=1}^{T}r_t=s(F_T,L)-\lambda\sum_{t=1}^{T}c_{a_t}=U(S_T)\qquad(\gamma=1,\;F_0=\varnothing)$",
    9: r"$\rho_t(\theta)=\dfrac{\pi_\theta(a_t\,|\,\mathbf{s}_t)}{\pi_{\theta_{old}}(a_t\,|\,\mathbf{s}_t)}$",
    10: r"$L^{CLIP}(\theta)=\mathbb{E}_t\left[\min\left(\rho_t(\theta)\hat{A}_t,\;\mathrm{clip}(\rho_t(\theta),1-\epsilon,1+\epsilon)\hat{A}_t\right)\right]$",
    11: r"$\hat{A}_t=\sum_{l\geq0}(\gamma\lambda_{GAE})^{l}\,\delta_{t+l},\qquad \delta_t=r_t+\gamma V(\mathbf{s}_{t+1})-V(\mathbf{s}_t)$",
    12: r"$L(\theta)=L^{CLIP}(\theta)-c_1\,\mathbb{E}_t\left[(V_\theta(\mathbf{s}_t)-\hat{R}_t)^2\right]+c_2\,\mathbb{E}_t\left[\mathcal{H}(\pi_\theta(\cdot\,|\,\mathbf{s}_t))\right]$",
    13: r"$\mathbf{e}=\dfrac{\bar{\mathbf{h}}}{\|\bar{\mathbf{h}}\|},\qquad \bar{\mathbf{h}}=\dfrac{1}{W}\sum_{w=1}^{W}\dfrac{1}{n_w}\sum_{j=1}^{n_w}\mathbf{h}_{w,j}$",
    14: r"$\mathbf{z}=W_K^{\top}(\mathbf{e}-\bar{\mathbf{e}}),\qquad W_K\in\mathbb{R}^{768\times K},\;K\in\{8,16,32,64\}$",
    15: r"$S_{\mathrm{UCB}}(x)=\arg\max_{S\in\mathcal{C}}\left[\hat{\theta}_S^{\top}x+\alpha\sqrt{x^{\top}A_S^{-1}x}\right],\qquad \hat{\theta}_S=A_S^{-1}b_S$",
    16: r"$S_{\mathrm{TS}}(x)=\arg\max_{S\in\mathcal{C}}\;\tilde{\theta}_S^{\top}x,\qquad \tilde{\theta}_S\sim\mathcal{N}\left(\hat{\theta}_S,\;v^{2}A_S^{-1}\right)$",
    17: r"$y_t=r_t+\gamma\,\max_{a'}Q_{\bar{\phi}}(\mathbf{s}_{t+1},a'),\qquad L(\phi)=\mathbb{E}\left[\left(y_t-Q_\phi(\mathbf{s}_t,a_t)\right)^2\right]$",
    18: r"$i^{*}=\arg\max_{i\notin S}\dfrac{\bar{U}(S\cup\{i\})-\bar{U}(S)}{\bar{c}_i}\quad\mathrm{while}\quad\bar{U}(S\cup\{i^{*}\})>\bar{U}(S)$",
    19: r"$\hat{S}(x)=\arg\max_{S\in\mathcal{C}}\;\dfrac{1}{B}\sum_{b=1}^{B}T_b^{S}(x),\qquad \mathcal{C}=\{\varnothing\}\cup\{\{i\}\}\cup\{\{i,j\}\}$",
    20: r"$U^{*}=\dfrac{1}{N}\sum_{n=1}^{N}\max_{S\subseteq\{1..A\}}U_n(S),\qquad G=\dfrac{\bar{U}_{\mathrm{PPO}}-\bar{U}_{\mathrm{fixed}}}{U^{*}-\bar{U}_{\mathrm{fixed}}}$",
    21: r"$F_\beta=\dfrac{(1+\beta^2)\,PR}{\beta^2P+R},\qquad \mathrm{FPR}=\dfrac{FP}{FP+TN},\qquad \mathrm{FNR}=\dfrac{FN}{FN+TP}$",
    22: r"$\mathrm{MCC}=\dfrac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$",
    23: r"$P_{loc}=\dfrac{|\hat{G}\cap G|}{|\hat{G}|},\qquad R_{loc}=\dfrac{|\hat{G}\cap G|}{|G|},\qquad G,\hat{G}\subseteq\{(\mathrm{category},\mathrm{function})\}$",
    24: r"$\kappa=\dfrac{\sum_n k_n(S_n)}{\sum_n TP_n},\qquad \tau=\dfrac{\sum_n t_n(S_n)}{\sum_n TP_n}$",
    25: r"$p=2\min\left(\dfrac{1}{B}\sum_{b}\mathbf{1}[\bar{d}^{(b)}\leq0],\;\dfrac{1}{B}\sum_{b}\mathbf{1}[\bar{d}^{(b)}\geq0]\right),\qquad d_z=\dfrac{\bar{d}}{s_d}$",
    26: r"$\tilde{p}_{(j)}=\max_{l\leq j}\;\min\left(1,\;(m-l+1)\,p_{(l)}\right)$",
}


# IEEE two-column version: 10 pt, long equations split over two lines so they fit one column
EQS_IEEE = {**EQS,
    6: r"$\mathbf{s}_t=\left[\tilde{x},\;\mathbf{u}_t,\;\mathbf{f}_t,\;\min(C_t/10,\,1)\right]$" "\n"
       r"$\tilde{x}=\mathrm{clip}\left((x-\mu)/\sigma,\,-10,\,10\right)$",
    8: r"$\sum_{t=1}^{T}r_t=s(F_T,L)-\lambda\sum_{t=1}^{T}c_{a_t}$" "\n"
       r"$\qquad\;\;=U(S_T)\qquad(\gamma=1,\;F_0=\varnothing)$",
    10: r"$L^{CLIP}(\theta)=\mathbb{E}_t\left[\min\left(\rho_t(\theta)\hat{A}_t,\right.\right.$" "\n"
        r"$\qquad\left.\left.\mathrm{clip}(\rho_t(\theta),1-\epsilon,1+\epsilon)\hat{A}_t\right)\right]$",
    11: r"$\hat{A}_t=\sum_{l\geq0}(\gamma\lambda_{GAE})^{l}\,\delta_{t+l}$" "\n"
        r"$\delta_t=r_t+\gamma V(\mathbf{s}_{t+1})-V(\mathbf{s}_t)$",
    12: r"$L(\theta)=L^{CLIP}(\theta)-c_1\,\mathbb{E}_t\left[(V_\theta(\mathbf{s}_t)-\hat{R}_t)^2\right]$" "\n"
        r"$\qquad\quad+\,c_2\,\mathbb{E}_t\left[\mathcal{H}(\pi_\theta(\cdot\,|\,\mathbf{s}_t))\right]$",
    13: r"$\bar{\mathbf{h}}=\dfrac{1}{W}\sum_{w=1}^{W}\dfrac{1}{n_w}\sum_{j=1}^{n_w}\mathbf{h}_{w,j}$" "\n"
        r"$\mathbf{e}=\bar{\mathbf{h}}\,/\,\|\bar{\mathbf{h}}\|$",
    14: r"$\mathbf{z}=W_K^{\top}(\mathbf{e}-\bar{\mathbf{e}})$" "\n"
        r"$W_K\in\mathbb{R}^{768\times K},\;K\in\{8,16,32,64\}$",
    15: r"$S_{\mathrm{UCB}}(x)=\arg\max_{S\in\mathcal{C}}\left[\hat{\theta}_S^{\top}x+\alpha\sqrt{x^{\top}A_S^{-1}x}\right]$" "\n"
        r"$\hat{\theta}_S=A_S^{-1}b_S$",
    16: r"$S_{\mathrm{TS}}(x)=\arg\max_{S\in\mathcal{C}}\;\tilde{\theta}_S^{\top}x$" "\n"
        r"$\tilde{\theta}_S\sim\mathcal{N}\left(\hat{\theta}_S,\;v^{2}A_S^{-1}\right)$",
    17: r"$y_t=r_t+\gamma\,\max_{a'}Q_{\bar{\phi}}(\mathbf{s}_{t+1},a')$" "\n"
        r"$L(\phi)=\mathbb{E}\left[\left(y_t-Q_\phi(\mathbf{s}_t,a_t)\right)^2\right]$",
    18: r"$i^{*}=\arg\max_{i\notin S}\dfrac{\bar{U}(S\cup\{i\})-\bar{U}(S)}{\bar{c}_i}$" "\n"
        r"$\mathrm{while}\;\;\bar{U}(S\cup\{i^{*}\})>\bar{U}(S)$",
    19: r"$\hat{S}(x)=\arg\max_{S\in\mathcal{C}}\;\dfrac{1}{B}\sum_{b=1}^{B}T_b^{S}(x)$" "\n"
        r"$\mathcal{C}=\{\varnothing\}\cup\{\{i\}\}\cup\{\{i,j\}\}$",
    20: r"$U^{*}=\dfrac{1}{N}\sum_{n=1}^{N}\max_{S\subseteq\{1..A\}}U_n(S)$" "\n"
        r"$G=\dfrac{\bar{U}_{\mathrm{PPO}}-\bar{U}_{\mathrm{fixed}}}{U^{*}-\bar{U}_{\mathrm{fixed}}}$",
    21: r"$F_\beta=\dfrac{(1+\beta^2)\,PR}{\beta^2P+R}$" "\n"
        r"$\mathrm{FPR}=\dfrac{FP}{FP+TN},\qquad \mathrm{FNR}=\dfrac{FN}{FN+TP}$",
    22: r"$\mathrm{MCC}=\dfrac{TP\cdot TN-FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$",
    23: r"$P_{loc}=\dfrac{|\hat{G}\cap G|}{|\hat{G}|},\qquad R_{loc}=\dfrac{|\hat{G}\cap G|}{|G|}$" "\n"
        r"$G,\hat{G}\subseteq\{(\mathrm{category},\mathrm{function})\}$",
    25: r"$p=2\min\left(\dfrac{1}{B}\sum_{b}\mathbf{1}[\bar{d}^{(b)}\leq0],\;\dfrac{1}{B}\sum_{b}\mathbf{1}[\bar{d}^{(b)}\geq0]\right)$" "\n"
        r"$d_z=\bar{d}\,/\,s_d$",
}


def equations():
    for folder, eqs, size in ((EQ, EQS, 12), (OUT / "eq_ieee", EQS_IEEE, 10)):
        folder.mkdir(parents=True, exist_ok=True)
        for k, tex in eqs.items():
            fig = plt.figure(figsize=(0.01, 0.01), dpi=300)
            fig.text(0, 0, tex, fontsize=size, color="black", linespacing=1.6)
            fig.savefig(folder / f"eq{k}.png", bbox_inches="tight", pad_inches=0.03, transparent=True)
            plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig_framework()
    shutil.copy(ROOT / "verify/results/figures/tradeoff.png", OUT / "fig2_tradeoff.png")
    fig_paper_benchmark(); fig_per_type(); fig_usage(); fig_union(); equations()
    print("figures ->", OUT.relative_to(ROOT))
