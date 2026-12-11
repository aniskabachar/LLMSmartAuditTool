"""Results, discussion and conclusions (revised after the guide's feedback).

Tables are filled from the analysis files of the revision runs (results_data.py), so that every number
in the paper matches verify/results/exp/<tag>/analysis.md. Sections whose runs are not finished yet
print a placeholder line, which must not remain in the final paper (build_paper.py checks this)."""

from results_data import (load, have, res, score, comp, main_rows, cost_rows, loc_rows, ppo_summary_row,
                          live, f3, pv, NAME, category_counts)

PENDING = "[RESULTS PENDING]"

MAIN = ["PPO", "PPO-static", "DQN", "LinUCB", "LinTS", "UCB", "cost-greedy", "greedy-cheapest", "best-fixed",
        "SL-single", "SL-subset", "SL-subset-28f", "random", "always llm_ba", "always llm_ba_med",
        "always llm_qwen_dasp", "always slither", "all analysers", "base TA mode (n = 3)", "base TA mode, round 1",
        "oracle"]
MAIN_HDR = ["Method", "Score ± sd", "Precision [95% CI]", "Recall [95% CI]", "F1 [95% CI]", "F2", "FPR", "FNR",
            "MCC"]
MAIN_W = [1.3, 0.72, 0.85, 0.85, 0.85, 0.42, 0.42, 0.42, 0.44]
COST_HDR = ["Method", "Tokens [95% CI]", "Latency, s [95% CI]", "Tokens / TP", "PPO − method, score [95% CI]",
            "d_z", "p", "p (Holm)"]
COST_W = [1.3, 1.05, 0.85, 0.55, 1.15, 0.42, 0.48, 0.5]


def nt(P):
    return P.n_table + 1


def nf(P):
    return P.n_fig + 1


def results(P, FIG):
    P.heading("6. Results and Discussions")
    P.para("The results are presented in eight parts: the development history of the coordinator, the main "
           "comparison with all baselines at category level, the location-level evaluation, learning dynamics "
           "and variation between runs, cost, ablations and sensitivity, code embeddings, the external test on "
           "the base paper's benchmark, and the live audits. Unless stated otherwise, results are for the "
           "269-contract development set with λ = 0.02; scores are means over contracts and over the five "
           "seeds, ± gives the standard deviation between seeds, intervals are 95% project-cluster bootstrap "
           "intervals, and *p*-values are two-sided, with Holm-adjusted values given where a table makes "
           "several comparisons.")
    development(P)
    main_comparison(P, FIG)
    location(P, FIG)
    dynamics(P, FIG)
    cost(P, FIG)
    ablations(P, FIG)
    embeddings(P, FIG)
    external(P, FIG)
    live_section(P)
    discussion(P)


# 6.1 ─────────────────────────────────────────────────────────────────────────

def development(P):
    P.heading("6.1 Development of the coordinator", 2)
    P.para(f"Table {nt(P)} summarises how the design was reached, under the earlier protocol of three repeats "
           "of stratified five-fold cross-validation (not grouped by project); it is shown as design history, "
           "and all later results use the final protocol. Over eight static tools on the 69 SmartBugs curated "
           "contracts the coordinator lost to the best fixed set of tools: with all 28 contract features it "
           "scored 0.438 against 0.549, and four compact features raised this only to 0.498, which showed that a "
           "policy trained on 55 contracts per fold cannot use 28 inputs. Adding LLM calls as further tools "
           "lifted every method, but the fixed sets still won. The picture changed when the 200 SolidiFI "
           "contracts were added: on 269 contracts the coordinator over four static tools and three LLM calls "
           "scored 0.787 against 0.747 for the best fixed set. In the multi-agent version, an eight-head "
           "self-attention policy over the 28 features (Vaswani et al., 2017) scored below the small MLP (0.749 "
           "against 0.782), and the final pool of Slither, nine base agents and three Qwen agents reached 0.784. "
           "Data volume, more than the size of the network, decided whether a learned coordinator could compete "
           "with a fixed pipeline.")
    P.table(["Contracts", "Analysers", "Policy", "Coordinator", "Best fixed set"],
            [["69 SmartBugs", "8 static tools", "MLP, 28 features", "0.438", "0.549"],
             ["69 SmartBugs", "8 static tools", "MLP, 4 features", "0.498", "0.549"],
             ["69 SmartBugs", "8 static + 3 LLM calls", "MLP, 4 features", "0.692", "0.730"],
             ["269 (69 + 200 SolidiFI)", "4 static + 3 LLM calls", "MLP, 4 features", "0.787", "0.747"],
             ["269", "9 base agents", "8-head attention, 28 features", "0.749", "0.758"],
             ["269", "9 base agents", "MLP, 4 features", "0.782", "0.758"],
             ["269", "Slither + 9 base + 3 Qwen agents", "MLP, 4 features", "0.784", "0.758"]],
            [1.4, 1.8, 1.55, 0.8, 0.82], "Development history of the coordinator (detection score; earlier "
            "protocol: stratified 5-fold CV × 3, not grouped by project)", size=9, align=["l", "l", "l", "c", "c"])


# 6.2 ─────────────────────────────────────────────────────────────────────────

def main_comparison(P, FIG):
    P.heading("6.2 Main comparison at category level", 2)
    if not have("main269"):
        P.para(PENDING)
        return
    t = "main269"
    ppo, ta, bf, ba = (res(t, m)["all"] for m in ("PPO", "base TA mode (n = 3)", "best-fixed", "always llm_ba"))
    sd = res(t, "PPO")["seed_sd"]["score"]
    c = {m: comp(t, m) for m in load(t)["comparisons"]}
    P.para(f"Table {nt(P)} reports the detection metrics of every method on the 269 contracts and Table {nt(P) + 1} their "
           f"cost and the paired comparisons with the coordinator. The PPO coordinator scored {ppo['score']:.3f} ± {sd:.3f} with "
           f"precision {ppo['precision']:.3f}, recall {ppo['recall']:.3f}, F1 {ppo['F1']:.3f} and MCC "
           f"{ppo['MCC']:.3f}, using {ppo['tokens']:,.0f} tokens and {ppo['latency_s']:.1f} s of analyser time "
           f"per contract. The base framework's full TA mode reached a slightly higher recall ({ta['recall']:.3f}) "
           f"but a much lower precision ({ta['precision']:.3f}), because every specialist adds findings of its "
           f"own, and it spent {ta['tokens']:,.0f} tokens per contract. The coordinator was better than TA by "
           f"{c['base TA mode (n = 3)'][0]:+.3f} (d_z = {c['base TA mode (n = 3)'][3]:.2f}, Holm *p* "
           f"{pv(c['base TA mode (n = 3)'][4])}) with about one ninth of its tokens, and better than the BA mode (llm_ba) by {c['always llm_ba'][0]:+.3f} (Holm *p* {pv(c['always llm_ba'][4])}).")
    P.table(MAIN_HDR, main_rows(t, MAIN), MAIN_W, "Category-level detection results on the development set (269 "
            "contracts, 13 analysers, λ = 0.02; project-grouped 5-fold CV × 5 seeds)", size=7.5,
            align=["l"] + ["c"] * 8, note="Micro-averaged over 9 categories × contracts. Fixed methods have no "
            "seed variation.")
    P.para("Against the stronger baselines the picture is more nuanced. The coordinator was significantly better "
           f"than every bandit (LinUCB {c['LinUCB'][0]:+.3f}, linear Thompson sampling {c['LinTS'][0]:+.3f}, "
           f"UCB1 {c['UCB'][0]:+.3f}; all Holm *p* < 0.001), than cost-sensitive greedy selection "
           f"({c['cost-greedy'][0]:+.3f}) and than the same policy without findings in its state "
           f"(PPO-static, {c['PPO-static'][0]:+.3f}, Holm *p* {pv(c['PPO-static'][4])}). Its lead over the best "
           f"fixed set ({c['best-fixed'][0]:+.3f}, unadjusted *p* = {c['best-fixed'][2]:.3f}) and over the best "
           f"single agent, llm_ba_med ({c['always llm_ba_med'][0]:+.3f}, *p* = {c['always llm_ba_med'][2]:.3f}), "
           f"did not survive the Holm correction, and it tied SL-subset-28f "
           f"({c['SL-subset-28f'][0]:+.3f}, *p* = {c['SL-subset-28f'][2]:.3f}). The effect sizes tell the same "
           "story: small to medium (d_z between 0.2 and 0.5) against the TA mode, the bandits, DQN and "
           "PPO-static, small or negligible against the best single agents, and negligible against the "
           "supervised routers. The Deep Q-Network did not learn to stop "
           "within the same budget of 40,000 steps and ran every analyser on every contract (Section 6.4), so it "
           "coincides with the all-analysers baseline. The per-contract oracle reached "
           f"{res(t, 'oracle')['all']['score']:.3f} at {res(t, 'oracle')['all']['tokens']:,.0f} tokens, which "
           "shows how much better routing is possible in principle with the same analysers.")
    P.table(COST_HDR, cost_rows(t, MAIN), COST_W, "Cost per contract, cost per correct detection and paired "
            "comparison of the coordinator with each method (development set)", size=7.5,
            align=["l"] + ["c"] * 7, note="Latency = sum of analyser run times; TP = correctly detected "
            "vulnerability categories; d_z = Cohen's effect size; p two-sided, project-cluster bootstrap.")
    P.para(f"Figure {nf(P)} places the methods on the cost-accuracy plane. The practical methods form a Pareto "
           "front that runs from the BA mode through the coordinator to the supervised router; every "
           "multi-agent configuration that runs more agents (the TA mode, greedy selection, all analysers) lies "
           "far to the right at a lower score. In practical terms, the coordinator spends "
           f"{ppo['tokens_per_TP']:,.0f} tokens per correctly detected vulnerability against "
           f"{ta['tokens_per_TP']:,.0f} for the TA mode. Running more agents did not mean better audits: each "
           "additional analyser raised recall a little and lowered precision a lot.")
    P.figure(FIG / "fig8_pareto.png", "Detection score against LLM tokens per contract on the development set; "
             "dashed line: Pareto front of the practical methods (Slither alone, 0 tokens and score "
             f"{res(t, 'always slither')['all']['score']:.3f}, is off scale)", width=6.2)


# 6.3 ─────────────────────────────────────────────────────────────────────────

LOC = ["PPO", "PPO-static", "LinUCB", "best-fixed", "SL-subset-28f", "always llm_ba", "always llm_ba_med",
       "always llm_qwen_dasp", "always slither", "base TA mode (n = 3)", "cost-greedy", "all analysers", "oracle"]


def location(P, FIG):
    P.heading("6.3 Location-level evaluation", 2)
    if not have("main269"):
        P.para(PENDING)
        return
    t = "main269"
    a = load(t)["results"]
    ppo, sl, al, ta = (a[m]["all"] for m in ("PPO", "always slither", "all analysers", "base TA mode (n = 3)"))
    P.para(f"Stage 2 asks whether a finding of the right category points to the function that holds the bug "
           f"(Table {nt(P)}). Location recall is low for every method that runs one or two LLM agents (about "
           "0.10 to 0.16), for a reason that lies in the data: a SolidiFI contract carries many injected bugs of "
           "its type, about twenty labelled function locations per contract on average, whereas an LLM agent "
           "usually reports one or two findings per category. Location precision is the more telling measure "
           f"here. The coordinator's findings pointed to a labelled function in {ppo['loc_precision']:.1%} of "
           f"cases, among the highest of all practical methods, and {ppo['loc_detect']:.0%} of vulnerable contracts "
           f"received at least one correctly located finding. Slither and the all-analysers baseline reached "
           f"much higher location recall ({sl['loc_recall']:.3f} and {al['loc_recall']:.3f}) because the "
           "static analyser reports every matching statement, but at lower location precision. The TA mode "
           f"located slightly more bugs than the coordinator (location F1 {ta['loc_F1']:.3f} against "
           f"{ppo['loc_F1']:.3f}) at nine times the tokens. Stage 2 therefore changes the ranking among methods "
           "that run many analysers, but not the conclusion that the coordinator is the most token-efficient: a "
           "human auditor receives few findings, and more than half of them point to the right function.")
    P.table(["Method", "Loc. precision", "Loc. recall", "Loc. F1 [95% CI]", "Contracts with a correct location",
             "Category F1"], loc_rows(t, LOC), [1.9, 0.75, 0.7, 1.15, 1.0, 0.75],
            "Location-level (stage 2) results on the development set: (category, function) pairs", size=9,
            align=["l", "c", "c", "c", "c", "c"], note="Function-level labels exist for all 269 development "
            "contracts. A finding whose location names no function of the contract counts as wrong.")
    P.para(f"Figure {nf(P)} shows, for each labelled category, which categories the coordinator reported. The "
           "diagonal is strong for the four SolidiFI types and for bad randomness and denial of service; the "
           "off-diagonal cells are the false alarms that lower precision. Integer overflow was reported for "
           "between a fifth and a half of contracts labelled with other categories, a known tendency of LLM "
           "auditors on code written for Solidity versions before 0.8, and access control was often reported "
           "for contracts with unchecked low-level calls. Front running, with four contracts, was the hardest "
           "category: it was reported for one in four of them.")
    P.figure(FIG / "fig9_confusion.png", "Categories reported by the coordinator for each labelled category "
             "(share of labelled contracts; a contract can receive several categories, so rows do not sum to one)",
             width=6.2)
    C, ns = category_counts(t)
    tot = [sum(v[i] for v in C.values()) for i in range(4)]
    worst = max(C, key=lambda c: C[c][1])
    P.para(f"Table {nt(P)} gives the same results as true and false positives and negatives for each category, "
           "treating every (contract, category) pair as one binary decision. Missed vulnerabilities were rare: "
           f"over all categories the coordinator had {tot[2]:.0f} false negatives against {tot[0]:.0f} true "
           f"positives per run, but {tot[1]:.0f} false positives. Almost all the false positives came from "
           f"categories that LLM agents report readily without a labelled bug in the contract, led by "
           f"{worst.replace('_', ' ')} ({C[worst][1]:.0f}), denial of service and the residual 'other' "
           "category, whereas reentrancy, timestamp dependence and unchecked calls combined high recall with "
           "precision near or above two thirds. This is where a human reviewer's effort is best spent.")
    rows = []
    for c, (tp, fp, fn, tn) in C.items():
        rows.append([c.replace("_", " "), f"{tp:.1f}", f"{fp:.1f}", f"{fn:.1f}", f"{tn:.1f}",
                     f3(tp / (tp + fp)) if tp + fp else "–", f3(tp / (tp + fn)) if tp + fn else "–",
                     f3(fp / (fp + tn))])
    rows.append(["All categories"] + [f"{x:.1f}" for x in tot] + [f3(tot[0] / (tot[0] + tot[1])),
                                                                   f3(tot[0] / (tot[0] + tot[2])),
                                                                   f3(tot[1] / (tot[1] + tot[3]))])
    P.table(["Category", "TP", "FP", "FN", "TN", "Precision", "Recall", "FPR"], rows,
            [1.9, 0.55, 0.55, 0.55, 0.6, 0.75, 0.65, 0.6],
            f"Confusion counts of the coordinator per category on the development set (269 contracts × 9 "
            f"categories; mean over {ns} seeds)", size=9, align=["l"] + ["c"] * 7,
            note="A (contract, category) pair is a TP if the category is labelled and reported, FP if reported "
            "but not labelled, FN if labelled but not reported, and TN otherwise.")


# 6.4 ─────────────────────────────────────────────────────────────────────────

def dynamics(P, FIG):
    P.heading("6.4 Learning dynamics and variation between runs", 2)
    if not have("main269"):
        P.para(PENDING)
        return
    t = "main269"
    a = load(t)["results"]
    s = a["PPO"]["seed_sd"]
    P.para(f"Figure {nf(P)} shows the training curves of the 25 PPO runs of the main comparison. The mean "
           "episode return, which equals the utility of the audit, rose quickly over the first 10,000 steps and "
           "levelled off after about 25,000, and the spread between runs stayed narrow. The policy entropy fell "
           "steadily from 2.6 nats, close to a uniform choice among 14 actions, to about 0.45 nats, so the "
           "policies became nearly deterministic without collapsing early; the entropy bonus kept exploration "
           "alive through most of training. Between seeds, the coordinator's score varied with a standard "
           f"deviation of {s['score']:.3f} and its F1 with {s['F1']:.3f}, smaller than the differences to "
           "the bandits, the TA mode or PPO-static, but of the same order as the difference to the supervised "
           "routers. The DQN return, by contrast, stayed between 0.14 and 0.27 throughout training: with the "
           "same 40,000 steps the action values never learned that stopping is worth more than another "
           "analyser, and at test time the greedy DQN policy ran all thirteen. A longer budget or reward "
           "shaping might help DQN; under equal budgets, the on-policy PPO was the more reliable learner here.")
    P.figure(FIG / "fig7_convergence.png", "Training curves on the development set: (a) mean episode return of "
             "PPO and DQN, (b) PPO policy entropy (mean ± sd over 25 runs)", width=6.2)


# 6.5 ─────────────────────────────────────────────────────────────────────────

WEIGHTS = [0, 0.25, 0.5, 0.75, 1]


def cost(P, FIG):
    P.heading("6.5 Cost-accuracy trade-off and cost weights", 2)
    P.para("The price λ sets how much accuracy the coordinator gives up for lower cost. Training one policy per "
           f"value of λ traces the curve in Figure {nf(P)}. As λ rose from 0 to 0.3 the coordinator moved from "
           "about 2,800 to about 200 tokens per contract. At λ = 0.08 it scored 0.709 with 720 tokens, about "
           "thirty times fewer than the full TA mode. The fixed sets jump from LLM agents straight to Slither "
           "alone (0.486) once tokens become expensive, while the learned methods degrade smoothly by running an "
           "LLM agent only on the contracts where it pays off. This sweep used the earlier protocol (one to "
           "three repeats of stratified cross-validation).")
    P.figure(FIG / "fig2_tradeoff.png", "Detection score against LLM tokens per contract for the coordinator, "
             "the supervised router and the best fixed set at seven values of λ (earlier protocol)", width=6.0)
    tags = [f"cost_w{w}" for w in WEIGHTS]
    rows = []
    for w, tg in zip(WEIGHTS, tags):
        a = load(tg)
        if not a:
            continue
        r = a["results"]
        rows.append([f"{w:g}", f"{1 - w:g}", f"{r['PPO']['all']['score']:.3f} ± {r['PPO']['seed_sd']['score']:.3f}",
                     f"{r['PPO']['all']['tokens']:,.0f}", f"{r['PPO']['all']['latency_s']:.1f}",
                     f"{r['SL-subset-28f']['all']['score']:.3f}", f"{r['best-fixed']['all']['score']:.3f}",
                     f"{r['best-fixed']['all']['tokens']:,.0f}"])
    if len(rows) < len(WEIGHTS):
        P.para(PENDING + " cost-weight sensitivity")
        return
    P.para(COST_TEXT(P, tags))
    P.table(["w_t (time)", "w_k (tokens)", "PPO score ± sd", "PPO tokens", "PPO latency (s)", "SL-subset-28f",
             "Best fixed", "Best fixed tokens"], rows, [0.7, 0.75, 1.05, 0.75, 0.8, 0.8, 0.7, 0.85],
            "Sensitivity to the weights of the normalised cost (Equation 4; λ = 0.05; 3 seeds)", size=9,
            align=["c"] * 8)


def COST_TEXT(P, tags):
    r = {w: load(t)["results"] for w, t in zip(WEIGHTS, tags)}
    pp = [r[w]["PPO"]["all"]["score"] for w in WEIGHTS]
    bf = [r[w]["best-fixed"]["all"]["score"] for w in WEIGHTS]
    sl = [r[w]["SL-subset-28f"]["all"]["score"] for w in WEIGHTS]
    lat = [r[w]["PPO"]["all"]["latency_s"] for w in WEIGHTS]
    tok = [r[w]["PPO"]["all"]["tokens"] for w in WEIGHTS]
    return (f"Table {nt(P)} replaces the raw cost by the normalised cost of Equation (4), in which analyser time "
            "and tokens are each divided by their mean over the analysers, and varies the weight w_t on time "
            "(w_k = 1 − w_t on tokens) at λ = 0.05. The coordinator's score stayed between "
            f"{min(pp):.3f} and {max(pp):.3f} for every weighting, and it moved along the trade-off in the "
            f"expected direction: as time became more expensive its analyser time fell from {lat[0]:.1f} s to "
            f"{lat[-1]:.1f} s per contract, while its tokens rose from {tok[0]:,.0f} to {tok[-1]:,.0f}, because "
            "the fastest analysers are not the ones that use the fewest tokens. The supervised router was "
            f"just as stable ({min(sl):.3f}–{max(sl):.3f}). The best fixed set, in contrast, fell from "
            f"{bf[0]:.3f} to {bf[-1]:.3f}: when the fixed set is chosen for the lowest time, it must give up the "
            "slow but accurate agents on every contract, whereas the adaptive methods give them up only where "
            "they are not needed. The conclusions of the paper therefore do not depend on how time and tokens "
            "are weighted.")


# 6.6 ─────────────────────────────────────────────────────────────────────────

ABL = [("A1", "Full coordinator, 4 features", "main269"), ("A2", "A1 + 16 UniXcoder components", "main269_emb"),
       ("A4", "No cost in the reward (λ = 0)", "A4_nocost"), ("A5", "Without Slither", "A5_noslither"),
       ("A6", "gpt-oss agents only (9, no Slither)", "A6_gptoss"), ("A7", "Qwen agents only (3, no Slither)", "A7_qwen"),
       ("A9a", "Category count instead of flags", "A9_count"), ("A9b", "Three coarse category groups", "A9_coarse")]
HP = [("Learning rate 1 × 10⁻⁴", "hp_lr1e-4"), ("Learning rate 1 × 10⁻³", "hp_lr1e-3"), ("γ = 0.9", "hp_g0.9"),
      ("γ = 0.99", "hp_g0.99"), ("Clip ε = 0.1", "hp_clip0.1"), ("Clip ε = 0.3", "hp_clip0.3")]
SUM_HDR = ["Run", "Score ± sd", "Precision", "Recall", "F1 ± sd", "Tokens", "Latency (s)", "Loc. F1"]
SUM_W = [2.2, 0.85, 0.65, 0.55, 0.85, 0.55, 0.65, 0.55]
DSUM_W = [1.6, 0.85, 0.5, 0.72, 0.72, 0.72, 0.72, 0.6, 0.72]
DSUM_HDR = ["Run", "Score ± sd", "Δ score", "Precision (Δ)", "Recall (Δ)", "F1 (Δ)", "Tokens (Δ)", "Latency, s (Δ)",
            "Loc. F1 (Δ)"]


def delta_row(label, r, ref):
    """PPO summary with the change against a reference run in parentheses."""
    a, sd = r["all"], r["seed_sd"]
    def cell(key, fmt, d_fmt, extra=""):
        v = fmt(a[key]) + extra
        if ref is None or a.get(key) is None or ref["all"].get(key) is None:
            return v
        return f"{v} ({d_fmt(a[key] - ref['all'][key])})"
    f3_ = lambda x: f"{x:.3f}"
    m = lambda t: t.replace("-", "−")                 # true minus sign: Word does not break after it
    d3 = lambda x: m(f"{x:+.3f}")
    sc = f"{a['score']:.3f} ± {sd['score']:.3f}"
    dsc = "–" if ref is None else d3(a["score"] - ref["all"]["score"])
    return [label, sc, dsc, cell("precision", f3_, d3), cell("recall", f3_, d3), cell("F1", f3_, d3),
            cell("tokens", lambda x: f"{x:,.0f}", lambda x: m(f"{x:+,.0f}")),
            cell("latency_s", lambda x: f"{x:.1f}", lambda x: "0.0" if abs(x) < 0.05 else m(f"{x:+.1f}")), cell("loc_F1", f3_, d3)]


def ablations(P, FIG):
    P.heading("6.6 Ablations and hyperparameter sensitivity", 2)
    if not have(*[t for *_, t in ABL]):
        P.para(PENDING + " ablations")
        return
    ref = res("main269_emb", "PPO")
    rows = []
    for k, lab, t in ABL:
        rows.append(delta_row(f"{k}: {lab}", res(t, "PPO"), None if t == "main269_emb" else
                              (res("main269_emb", "PPO") if t != "main269" else ref)))
    rows.insert(2, delta_row("A3: No findings in the state (PPO-static)", res("main269", "PPO-static"),
                             res("main269", "PPO")))
    rows.append(["A8: Full 13-analyser pool", "= A2", "", "", "", "", "", "", ""])
    P.para(ABL_TEXT(P))
    P.table(DSUM_HDR, rows, DSUM_W, "Ablations of the coordinator on the development set: value (change against "
            "the reference A2; A3 against A1)", size=8, align=["l"] + ["c"] * 8,
            note="A1 and A3 with 5 seeds, others with 3; A4–A9 built on A2. Tokens and latency per contract.")
    P.figure(FIG / "fig10_ablation.png", "Detection score of the coordinator under each ablation and "
             "hyperparameter setting (± sd over seeds; dashed line: reference A2)", width=6.2)
    if have(*[t for _, t in HP]):
        P.para(HP_TEXT(P))
        P.table(DSUM_HDR, [delta_row(l, res(t, "PPO"), ref) for l, t in HP], DSUM_W, "Sensitivity of the "
                "coordinator to PPO hyperparameters: value (change against the reference A2: learning rate "
                "3 × 10⁻⁴, γ = 1, ε = 0.2; 3 seeds)", size=8, align=["l"] + ["c"] * 8)
    else:
        P.para(PENDING + " hyperparameters")


def ABL_TEXT(P):
    s = {t: score(t) for *_, t in ABL}
    sd = lambda t: res(t, "PPO")["seed_sd"]["score"]
    tk = lambda t: res(t, "PPO")["all"]["tokens"]
    c = comp("main269", "PPO-static")
    return (f"Table {nt(P)} and Figure {nf(P)} remove or change one part of the coordinator at a time. A1 and A3 "
            "come from the main comparison with five seeds; the other runs build on A2, the coordinator with code "
            "embeddings, with three seeds each. Differences smaller than about one seed standard deviation "
            "(0.01–0.02) are not interpreted. Three results stand out. First, the findings of the analysers "
            "already run are the part of the state that matters most: without them (A3, PPO-static) the score "
            f"fell by {c[0]:.3f} (Holm *p* {pv(c[4])}), so the coordinator does adapt its later choices to "
            "what earlier analysers reported. Second, the model family matters more than any other component: "
            f"with only the three Qwen agents (A7) the score dropped to {s['A7_qwen']:.3f}, whereas the nine "
            f"gpt-oss agents alone (A6) reached {s['A6_gptoss']:.3f}, close to the full pool. Removing Slither "
            f"(A5, {s['A5_noslither']:.3f}) changed little on these contracts, where the coordinator chose it "
            "rarely and the LLM agents already cover most categories it reports. Third, removing the cost from the reward (A4, λ = 0) "
            f"raised the score only to {s['A4_nocost']:.3f} ± {sd('A4_nocost'):.3f} while increasing the "
            f"tokens from {tk('main269_emb'):,.0f} to {tk('A4_nocost'):,.0f} per contract and the variation "
            "between seeds; the cost term thus buys efficiency and stability at almost no loss of accuracy. "
            f"Representing the findings by their count ({s['A9_count']:.3f}) or by three coarse groups "
            f"({s['A9_coarse']:.3f}) instead of nine flags made no clear difference, and the embeddings (A2 "
            f"against A1, {s['main269_emb']:.3f} against {s['main269']:.3f}) gave a small gain on this set; "
            "Section 6.7 shows where they matter more. A8, the full 13-analyser pool, is A2 itself.")


def HP_TEXT(P):
    hs = [score(t) for _, t in HP]
    return (f"Table {nt(P)} varies the three main PPO hyperparameters one at a time around the reference A2 "
            f"({score('main269_emb'):.3f}). All settings scored between {min(hs):.3f} and {max(hs):.3f}. The "
            "discount factor and the clipping range made no difference beyond seed variation, which is expected: "
            "an episode lasts at most a few steps, so discounting changes little, and the clipped objective is "
            "insensitive to ε in this range. The learning rate mattered slightly: both a ten times smaller and "
            "a three times larger rate lowered the score by about 0.014, probably because the smaller rate "
            "does not converge within 40,000 steps and the larger one settles too early on a coarser policy. The default "
            "3×10^{-4} of Stable-Baselines3 (Raffin et al., 2021) is therefore a reasonable choice, and the "
            "results do not depend on careful tuning.")


# 6.7 ─────────────────────────────────────────────────────────────────────────

UNI = ["PPO", "PPO-static", "SL-subset-28f", "LinUCB", "best-fixed", "always llm_ba", "always llm_ba_med",
       "always llm_qwen_dasp", "all analysers", "oracle"]
ORIG = [("solidifi", "SolidiFI (injected)"), ("smartbugs", "SmartBugs curated, development"),
        ("smartbugs_curated", "SmartBugs curated, unseen"), ("paper_labeled", "Base paper labelled, unseen")]
EMB_TR = "datasets/tool_results"


def _ev(m, k):
    import json
    from results_data import ROOT
    f = ROOT / EMB_TR / ("union_emb_tools.json" if (m, k) == ("unixcoder", 16) else f"union_emb_{m}{k}_tools.json")
    return json.loads(f.read_text(encoding="utf-8"))["embedding"]["explained_variance"]


def embeddings(P, FIG):
    P.heading("6.7 Code embeddings, model families and contract origin", 2)
    if not have("union", "union_emb", "emb_none_all28", *[f"emb_{m}{k}" for m in ("unixcoder", "codebert")
                                                          for k in (8, 16, 32, 64)]):
        P.para(PENDING + " embeddings")
        return
    u, e = load("union")["results"], load("union_emb")["results"]
    c = {m: comp("union_emb", m) for m in load("union_emb")["comparisons"]}
    c0 = {m: comp("union", m) for m in load("union")["comparisons"]}
    P.para("The live audits (Section 6.9) showed that a coordinator with four features rarely chose the Qwen "
           "agents, although llm_qwen_dasp was the best single analyser on real bugs. This section asks whether a "
           "summary of the code itself helps the coordinator decide when a second model family is worth "
           "calling. The union set of 365 contracts was used, so that real bugs appear in every training fold, "
           "with a pool of Slither, the three gpt-oss BA agents and the three Qwen agents (the TA specialists "
           "have no replies for the 96 unseen contracts). Each contract, with comments removed, was embedded with UniXcoder (Guo et al., "
           "2022) or CodeBERT (Feng et al., 2020) by splitting the code into windows of 510 tokens, "
           "mean-pooling the final hidden states of each window and averaging the windows, and the vectors were reduced by principal component analysis to K components (Equations 13 "
           "and 14). The PCA was fitted on the 269 development contracts without labels; it therefore sees the "
           "code, but never the labels, of contracts that later fall into test folds of the union set.")
    P.para(f"Table {nt(P)} compares the methods on the union set with and without 16 UniXcoder components. "
           f"Without embeddings the coordinator scored {u['PPO']['all']['score']:.3f} ± "
           f"{u['PPO']['seed_sd']['score']:.3f} and was not significantly better than the best fixed set "
           f"({c0['best-fixed'][0]:+.3f}, Holm *p* {pv(c0['best-fixed'][4])}) or the BA mode "
           f"({c0['always llm_ba'][0]:+.3f}, Holm *p* {pv(c0['always llm_ba'][4])}). With the embeddings it rose "
           f"to {e['PPO']['all']['score']:.3f} ± {e['PPO']['seed_sd']['score']:.3f} at "
           f"{e['PPO']['all']['tokens']:,.0f} tokens per contract, and then it was significantly better than "
           f"the best fixed set ({c['best-fixed'][0]:+.3f} [{c['best-fixed'][1][0]:+.3f}, "
           f"{c['best-fixed'][1][1]:+.3f}], Holm *p* {pv(c['best-fixed'][4])}), than the BA mode "
           f"({c['always llm_ba'][0]:+.3f}, Holm *p* {pv(c['always llm_ba'][4])}) and than always running "
           f"llm_qwen_dasp ({c['always llm_qwen_dasp'][0]:+.3f}, Holm *p* {pv(c['always llm_qwen_dasp'][4])}). It "
           f"still tied SL-subset-28f ({c['SL-subset-28f'][0]:+.3f}, Holm *p* "
           f"{pv(c['SL-subset-28f'][4])}) and was not significantly ahead of LinUCB after correction "
           f"({c['LinUCB'][0]:+.3f}, Holm *p* {pv(c['LinUCB'][4])}). The embeddings changed what the coordinator "
           f"chose: it ran llm_qwen_dasp on {100 * load('union_emb')['breakdown']['usage']['PPO']['per_tool']['llm_qwen_dasp']:.0f}% "
           f"of the contracts instead of {100 * load('union')['breakdown']['usage']['PPO']['per_tool']['llm_qwen_dasp']:.0f}%.")
    rows = []
    for m in UNI:
        if m not in e:
            continue
        cm = c.get(m)
        rows.append([NAME.get(m, m), f"{u[m]['all']['score']:.3f}", f"{e[m]['all']['score']:.3f}"
                     + (f" ± {e[m]['seed_sd']['score']:.3f}" if e[m]["n_runs"] > 1 else ""),
                     f"{e[m]['all']['F1']:.3f}", f"{e[m]['all']['MCC']:.3f}", f"{e[m]['all']['tokens']:,.0f}",
                     "–" if not cm else f"{cm[0]:+.3f} [{cm[1][0]:+.3f}, {cm[1][1]:+.3f}]",
                     "–" if not cm else pv(cm[4])])
    P.table(["Method", "Score, 4 features", "Score, + UniXcoder K = 16", "F1", "MCC", "Tokens",
             "PPO − method [95% CI]", "p (Holm)"], rows, [1.75, 0.7, 1.0, 0.45, 0.45, 0.55, 1.15, 0.6],
            "Union set (365 contracts, 7 analysers; project-grouped 5-fold CV × 5 seeds) without and with code "
            "embeddings", size=8.5, align=["l"] + ["c"] * 7,
            note="F1, MCC, tokens and the comparison refer to the run with embeddings. Fixed methods do not use "
            "features, so their scores are the same in both runs.")
    ks = [8, 16, 32, 64]
    erows = []
    for m, lab in (("unixcoder", "UniXcoder"), ("codebert", "CodeBERT")):
        for k in ks:
            r = load(f"emb_{m}{k}")["results"]
            erows.append([lab, str(k), f"{100 * _ev(m, k):.0f}%",
                          f"{r['PPO']['all']['score']:.3f} ± {r['PPO']['seed_sd']['score']:.3f}",
                          f"{r['PPO']['all']['tokens']:,.0f}",
                          f"{r['SL-subset-28f']['all']['score']:.3f} ± {r['SL-subset-28f']['seed_sd']['score']:.3f}"])
    n28 = load("emb_none_all28")["results"]
    erows.append(["None (28 features)", "–", "–", f"{n28['PPO']['all']['score']:.3f} ± "
                  f"{n28['PPO']['seed_sd']['score']:.3f}", f"{n28['PPO']['all']['tokens']:,.0f}",
                  f"{n28['SL-subset-28f']['all']['score']:.3f} ± {n28['SL-subset-28f']['seed_sd']['score']:.3f}"])
    best = max(((m, k, score(f"emb_{m}{k}")) for m in ("unixcoder", "codebert") for k in ks), key=lambda x: x[2])
    sl = {(m, k): score(f"emb_{m}{k}", "SL-subset-28f") for m in ("unixcoder", "codebert") for k in ks}
    P.para(f"Table {nt(P)} and Figure {nf(P)} compare the two encoders at K = 8, 16, 32 and 64 (three seeds "
           "each). CodeBERT's embeddings are dominated by a few directions: eight components already explain "
           f"{100 * _ev('codebert', 8):.0f}% of their variance, against {100 * _ev('unixcoder', 8):.0f}% for "
           "UniXcoder, whose contrastive pre-training spreads the variance more evenly. For the coordinator the "
           "two encoders performed alike; the best setting was "
           f"{'UniXcoder' if best[0] == 'unixcoder' else 'CodeBERT'} with K = {best[1]} ({best[2]:.3f}), and "
           "every embedding setting except UniXcoder at K = 64 scored above the coordinator without embeddings "
           f"({u['PPO']['all']['score']:.3f}). The coordinator did best with few components and lost accuracy "
           "as K grew, whereas the supervised router, a random forest that selects among its inputs, gained "
           f"slightly ({sl[('unixcoder', 8)]:.3f} at K = 8 against {sl[('unixcoder', 32)]:.3f} at K = 32 for "
           "UniXcoder). A small policy network trained on fewer than 300 contracts per fold cannot use a large "
           "state, which repeats the lesson of the development history in Section 6.1; the same holds for the "
           f"28 hand-crafted features, with which the coordinator scored only {n28['PPO']['all']['score']:.3f}. "
           "A short code summary of 8 to 16 components is the useful middle ground.")
    P.table(["Encoder", "K", "Variance explained", "PPO score ± sd", "PPO tokens", "SL-subset-28f score ± sd"],
            erows, [1.4, 0.4, 0.9, 1.05, 0.8, 1.35], "Encoder and number of PCA components on the union set "
            "(3 seeds × 5 folds; PCA fitted on the 269 development contracts)", size=9, align=["l"] + ["c"] * 5)
    P.figure(FIG / "fig11_embedding.png", "Code embeddings on the union set: (a) coordinator score against the "
             "number of PCA components for UniXcoder and CodeBERT (dashed: coordinator without embeddings), "
             "(b) share of embedding variance kept", width=6.2)
    bo = load("union_emb")["breakdown"]["by_origin"]
    P.para(f"Table {nt(P)} splits the union-set results by the repository a contract comes from, which shows how "
           "well one trained coordinator serves contracts from different sources. The coordinator's gain "
           f"came mostly from SolidiFI ({bo['solidifi']['PPO']['score']:.3f} against "
           f"{bo['solidifi']['best-fixed']['score']:.3f} for the best fixed set), where the injected bug types "
           "are regular enough for the policy to learn which agent finds them. On the 43 real contracts from the "
           f"base paper's labelled set it scored {bo['paper_labeled']['PPO']['score']:.3f}, above the best fixed "
           f"set ({bo['paper_labeled']['best-fixed']['score']:.3f}) but below always running llm_qwen_dasp "
           f"({bo['paper_labeled']['always llm_qwen_dasp']['score']:.3f}); on the SmartBugs contracts it was "
           "level with the fixed methods. Real bugs from a source with few training contracts thus remain the "
           "hardest case, and the wide gap to the oracle on every source shows that the routing decision itself, "
           "not the analysers, limits the score.")
    orow = []
    for o, lab in ORIG:
        v = bo[o]
        orow.append([lab, str(v["n"])] + [f"{v[m]['score']:.3f}" for m in ("PPO", "SL-subset-28f", "best-fixed",
                                                                             "always llm_ba", "always llm_qwen_dasp",
                                                                             "oracle")])
    P.table(["Origin", "n", "PPO", "SL-subset-28f", "Best fixed", "llm_ba", "llm_qwen_dasp", "Oracle"], orow,
            [1.95, 0.35, 0.55, 0.85, 0.65, 0.55, 0.85, 0.55], "Detection score by contract origin on the union "
            "set with embeddings (project-grouped CV; scores of adaptive methods averaged over 5 seeds)", size=9,
            align=["l"] + ["c"] * 7)


# 6.8 ─────────────────────────────────────────────────────────────────────────

EXT = ["PPO", "PPO-static", "LinUCB", "best-fixed", "SL-subset-28f", "always llm_ba", "always llm_ba_med",
       "always llm_qwen_dasp", "base TA mode (n = 3)", "base TA mode, round 1", "all analysers"]


def external(P, FIG):
    P.heading("6.8 External test on the base paper's benchmark", 2)
    if not have("paper", "paper_emb"):
        P.para(PENDING + " external test")
        return
    a, b = load("paper")["results"], load("paper_emb")["results"]
    ca = {m: comp("paper", m) for m in load("paper")["comparisons"]}
    cb = {m: comp("paper_emb", m) for m in load("paper_emb")["comparisons"]}
    ta, pp, ba = b["base TA mode (n = 3)"]["all"], b["PPO"]["all"], b["always llm_ba"]["all"]
    P.para("The external test asks whether a coordinator trained on SmartBugs and SolidiFI transfers to the "
           "benchmark on which the base paper reported its results, which it never saw during training. "
           "Every method was trained on the 216 development contracts that do not overlap the benchmark and "
           "evaluated on its 115 vulnerable contracts (102 labelled and 13 CVE) and its 10 contracts without "
           "known bugs; the five seeds give five independently trained policies. The full pool of 13 analysers "
           "and λ = 0.02 were used. Table "
           f"{nt(P)} reports the results for the coordinator with four features and with embeddings.")
    P.para(f"**On the external benchmark the coordinator matched, but did not significantly beat, the base "
           f"framework.** With embeddings it scored {pp['score']:.3f} ± {b['PPO']['seed_sd']['score']:.3f} "
           f"against {ta['score']:.3f} for the TA mode (difference {cb['base TA mode (n = 3)'][0]:+.3f} "
           f"[{cb['base TA mode (n = 3)'][1][0]:+.3f}, {cb['base TA mode (n = 3)'][1][1]:+.3f}], *p* = "
           f"{cb['base TA mode (n = 3)'][2]:.3f}), and without embeddings {a['PPO']['all']['score']:.3f} (*p* = "
           f"{ca['base TA mode (n = 3)'][2]:.3f}). It did so with {pp['tokens']:,.0f} instead of "
           f"{ta['tokens']:,.0f} tokens per contract, about one tenth, and with a higher precision "
           f"({pp['precision']:.3f} against {ta['precision']:.3f}), F1 ({pp['F1']:.3f} against {ta['F1']:.3f}) "
           f"and MCC ({pp['MCC']:.3f} against {ta['MCC']:.3f}). The BA mode (llm_ba) scored {ba['score']:.3f}, "
           f"numerically above the coordinator (difference {cb['always llm_ba'][0]:+.3f}, *p* = "
           f"{cb['always llm_ba'][2]:.3f}), and no difference between the coordinator and any practical method "
           "was significant after the Holm correction. An earlier version of this study, with three seeds and "
           "one-sided tests, reported a significant win over the TA mode here; under the stricter protocol "
           "that claim does not hold, and the honest summary is equal accuracy at a much lower cost.")
    rows = []
    for m in EXT:
        if m not in b:
            continue
        x, y = a[m], b[m]
        rows.append([NAME.get(m, m), f"{x['all']['score']:.3f}" + (f" ± {x['seed_sd']['score']:.3f}"
                                                                   if x["n_runs"] > 1 else ""),
                     f"{y['all']['score']:.3f}" + (f" ± {y['seed_sd']['score']:.3f}" if y["n_runs"] > 1 else ""),
                     f3(y["all"]["precision"]), f3(y["all"]["recall"]), f3(y["all"]["F1"]), f3(y["all"]["MCC"]),
                     f"{y['all']['tokens']:,.0f}", f"{100 * y.get('safe_flagged', 0):.0f}%",
                     "–" if m not in cb else f"{cb[m][0]:+.3f} ({cb[m][2]:.3f})"])
    P.table(["Method", "Score, 4 features", "Score, + embeddings", "Precision", "Recall", "F1", "MCC", "Tokens",
             "Safe flagged", "PPO − method (p)"], rows, [1.45, 0.75, 0.8, 0.6, 0.5, 0.42, 0.45, 0.55, 0.55, 0.9],
            "External test on the base paper's benchmark (115 vulnerable + 10 safe contracts; trained on 216 "
            "non-overlapping development contracts; 5 seeds)", size=8,
            align=["l"] + ["c"] * 9, note="Precision to safe flagged refer to the run with embeddings. Safe "
            "flagged: share of the 10 contracts without known bugs that received at least one finding. p: "
            "two-sided cluster bootstrap, unadjusted; all Holm-adjusted p ≥ 0.44.")
    pt = load("paper_emb")["breakdown"]["per_type"]
    P.para(f"Figure {nf(P)}a breaks the detection rate down by vulnerability type. All methods found every "
           "reentrancy and tx.origin contract, the coordinator found more unsafe selfdestruct contracts than "
           f"the TA mode ({pt['unsafe_suicide']['PPO']:.2f} against {pt['unsafe_suicide']['base TA mode (n = 3)']:.2f}), "
           "and the TA mode was ahead on unchecked send, time manipulation and unsafe delegatecall, where its "
           "six specialists add recall. Front running stayed almost undetected by every method. Figure "
           f"{nf(P)}b shows that the coordinator adapted its choices to the new benchmark: it ran llm_qwen_dasp, "
           "llm_qwen_think and llm_ba_dasp far more often than on the development set and rarely llm_ba. The main weakness is false alarms. The coordinator reported at least one vulnerability on "
           f"{100 * b['PPO']['safe_flagged']:.0f}% of the ten safe contracts, with "
           f"{b['PPO']['safe_categories']:.1f} wrong categories each, like the TA mode "
           f"({100 * b['base TA mode (n = 3)']['safe_flagged']:.0f}%, "
           f"{b['base TA mode (n = 3)']['safe_categories']:.1f}) and unlike the BA mode "
           f"({100 * b['always llm_ba']['safe_flagged']:.0f}%, {b['always llm_ba']['safe_categories']:.1f}). The "
           "development set contains no safe contracts, so the policy never learned that stopping without a "
           "finding can be right; adding safe contracts to training is the obvious remedy.")
    P.figure(FIG / "fig12_external.png", "External test: (a) share of contracts of each type detected by the "
             "coordinator (with embeddings), the TA mode and the BA mode; (b) share of contracts on which the "
             "coordinator ran each analyser, on the development set and on the external benchmark", width=6.4)


# 6.9 ─────────────────────────────────────────────────────────────────────────

LIVE = [("live", "Coordinator, live"), ("replay", "Same coordinator, replayed"),
        ("replay of live choices", "Live choices, stored replies"), ("always llm_qwen_dasp", "Always llm_qwen_dasp"),
        ("always llm_ba", "Always llm_ba (BA mode)"), ("always llm_ba_med", "Always llm_ba_med"),
        ("always llm_ba_dasp", "Always llm_ba_dasp"), ("always llm_qwen_think", "Always llm_qwen_think"),
        ("always llm_qwen_ba", "Always llm_qwen_ba"), ("always slither", "Always Slither")]


def live_section(P):
    P.heading("6.9 Live versus replay evaluation", 2)
    L = live()
    lv, rp, q = L["live"], L["replay"], L["always llm_qwen_dasp"]
    P.para(f"**In live audits of unseen contracts the coordinator did not beat the best single agent.** The "
           f"trained coordinator was packaged as an audit tool and run live on the 96 real-bug contracts that "
           f"were never used in training. It scored {lv['score']:.3f}, against {q['score']:.3f} for always "
           f"running llm_qwen_dasp (live − llm_qwen_dasp: {q['live_minus'][0]:+.3f} [{q['live_minus'][1]:+.3f}, "
           f"{q['live_minus'][2]:+.3f}], *p* = {q['live_minus'][3]:.3f}) and {L['always llm_ba']['score']:.3f} "
           "for the BA mode (llm_ba). This coordinator used four features and rarely chose llm_qwen_dasp, which on "
           "these real-bug contracts was the strongest analyser; Section 6.7 addresses this weakness with "
           "code embeddings.")
    P.para(f"Table {nt(P)} separates the live result from replay. All 96 audits completed, with no failed "
           f"analyser call. Replaying the same coordinator on the stored replies gave {rp['score']:.3f}, "
           f"statistically indistinguishable from live (difference {rp['live_minus'][0]:+.3f}, *p* = "
           f"{rp['live_minus'][3]:.3f}), and scoring the analysers the live coordinator chose on their stored "
           f"replies gave {L['replay of live choices']['score']:.3f}; the gap between two calls of the same model "
           "is therefore small compared with the differences between methods, which supports the replay-based "
           f"results of the other sections. Live audits used {lv['total_tokens']:,} LLM tokens in total "
           f"({lv['tokens']:,.0f} per contract). Analyser time was {lv['analyser_s_mean']:.1f} s per contract "
           f"live (95th percentile {lv['analyser_s_p95']:.1f} s) against {rp['analyser_s_mean']:.1f} s in the "
           f"stored replies; both were measured on the same shared free service, whose response times vary with "
           f"load, so live latency should be read as indicative. The whole audit, "
           f"including feature extraction and the policy, took {lv['wall_s_mean']:.1f} s on average. The actual "
           "monetary cost was zero on the free tier. At list prices *p*_{in} and *p*_{out} per million input "
           "and output tokens, the cost of the live run is tokens × [(1 − *s*)·*p*_{in} + *s*·*p*_{out}] / 10^{6}, "
           "with *s* ≈ 0.51 the share of output tokens measured on the same analysers.")
    rows = []
    for k, lab in LIVE:
        r = L[k]
        lm = r["live_minus"]
        rows.append([lab, f"{r['score']:.3f}", f"{r['precision']:.3f}", f"{r['recall']:.3f}", f"{r['F1']:.3f}",
                     f"{r['tokens']:,.0f}", f"{r['analyser_s_mean']:.1f} ({r['analyser_s_p95']:.1f})",
                     "–" if k == "live" else f"{lm[0]:+.3f} ({lm[3]:.3f})"])
    P.table(["Evaluation", "Score", "Precision", "Recall", "F1", "Tokens", "Analyser s, mean (p95)",
             "Live − this (p)"], rows, [1.75, 0.5, 0.65, 0.55, 0.45, 0.55, 1.0, 0.9],
            "Live and replayed results on 96 unseen real-bug contracts (96 of 96 audits completed; 0 failed "
            "calls; monetary cost US$0)", size=9, align=["l"] + ["c"] * 7,
            note="p: two-sided paired bootstrap over contracts.")


# 6.10 ────────────────────────────────────────────────────────────────────────

def discussion(P):
    from results_data import key_numbers
    k = key_numbers()
    c, cu, ce = k["dev_c"], k["uni_c"], k["ext_c"]
    P.heading("6.10 Discussion", 2)
    P.para("**What the results mean.** Three findings hold in every setting. First, running more agents does "
           "not make an audit more accurate. Each additional LLM agent adds a few correct categories and many "
           "wrong ones, so the full TA mode, greedy selection and the all-analysers pipeline all have high recall "
           "and low precision, and they lie far to the right of the cost-accuracy front. Second, a learned "
           "coordinator keeps the accuracy of the multi-agent pipeline and removes most of its cost. On the "
           f"development set it was more accurate than the TA mode ({c['base TA mode (n = 3)'][0]:+.3f}, Holm "
           f"*p* {pv(c['base TA mode (n = 3)'][4])}) with 1/{k['tok_ratio']:.0f} of its tokens, and on the base "
           f"paper's benchmark it was as accurate with 1/{k['ext_ratio']:.0f} of the tokens. Third, the gain over "
           "a well-chosen fixed configuration is small. On the development set the coordinator's lead over the "
           "best fixed set and the best single agent was not significant after correction, on the union set "
           f"with embeddings it was ({cu['best-fixed'][0]:+.3f}, Holm *p* {pv(cu['best-fixed'][4])}), and on "
           "the external benchmark and in live audits a single agent did as well or better. The benefit of the "
           "coordinator is therefore mainly one of cost and of robustness across sources, not a large gain in "
           "accuracy over the best single agent.")
    P.para("**Is reinforcement learning needed?** The supervised router trained on the same logged replies tied "
           f"the coordinator on the development set ({c['SL-subset-28f'][0]:+.3f}) and on the union set "
           f"({cu['SL-subset-28f'][0]:+.3f}). Where the logged replies of every analyser on every training "
           "contract are available, predicting the best subset directly is a simpler and equally good "
           "solution, and this paper does not claim otherwise. Reinforcement learning earned its place in three "
           "ways. It was clearly better than the bandits, which choose without seeing the contract's findings, "
           "and than the same policy without findings in its state, so the sequential, findings-aware "
           "formulation of contribution C1 is what matters, not the learning algorithm alone. Its reward makes "
           "the cost explicit, so one price λ, or the weights of the normalised cost, move it along the "
           "trade-off without new labels (Section 6.5). And because it learns from the reward of each step, it can in principle be trained on "
           "audits in which only the chosen analysers were run, whereas a supervised subset router needs the "
           "reply of every analyser on every training contract; this study trained both on complete logs and "
           "did not test that setting. "
           "Among the learning methods, PPO was the more reliable: DQN, under the same budget, never learned "
           "to stop.")
    P.para("**Practical significance.** On the development set the coordinator spent "
           f"{k['dev']['tokens_per_TP']:,.0f} tokens per correctly detected vulnerability against "
           f"{k['dev_ta']['tokens_per_TP']:,.0f} for the TA mode, and on average it ran about one analyser per "
           "contract. For an audit team this means the accuracy of a multi-round multi-agent audit at roughly "
           "the price and latency of one LLM call. More than half of its findings pointed to a labelled function "
           f"(location precision {k['dev']['loc_precision']:.3f}), so a reviewer starts from the right place in "
           f"most cases. Its precision, however, was {k['dev']['precision']:.3f} on the development set and "
           f"{k['ext']['precision']:.3f} on the external benchmark, and it flagged "
           f"{100 * k['ext_safe']:.0f}% of the safe contracts. The tool is therefore an assistant that ranks "
           "and focuses a human audit, not a replacement for it: every finding must be checked by an auditor, "
           "and a clean report does not prove a contract safe.")
    P.para("**Threats to validity.** The evaluation is a controlled one: all methods are compared on the same "
           "stored replies and labels, which makes the comparison between coordination methods exact but "
           "limits what the absolute scores say about contracts in general. Most training contracts come from "
           "SolidiFI, whose injected bugs are more regular than real ones, and the external benchmark has only "
           "115 vulnerable and 10 safe contracts, so its confidence intervals are wide and a difference of a few "
           "points cannot be detected. The base framework's modes were reproduced on open-weight models rather "
           "than the commercial models of the original study, so its absolute scores differ from those "
           "published. LLM replies vary between calls; the live-versus-replay comparison (Section 6.9) bounds "
           "this effect, but does not remove it. Labels come from the benchmarks and may contain errors, and "
           "location labels exist only where the benchmark marks the faulty line or names the injected bug. "
           "Finally, the PCA of the code embeddings was fitted, without labels, on contracts that later "
           "appear in test folds of the union set, and the DQN baseline might have learned to stop with a "
           "larger budget or reward shaping.")


def conclusions(P):
    from results_data import key_numbers
    k = key_numbers()
    c, cu, ce = k["dev_c"], k["uni_c"], k["ext_c"]
    P.heading("7. Conclusions")
    P.para("This study asked whether a learned, cost-aware coordinator can replace the fixed pipeline of a "
           "multi-agent LLM auditor. Over a hybrid pool of Slither and twelve LLM agents from two model "
           "families, a PPO coordinator decides for each contract which analyser to run next and when to stop. "
           "The answers to the research objectives are as follows.")
    P.steps([
        "RO1. The TA and BA modes of LLM-SmartAudit were reproduced on gpt-oss-120b. On the development set "
        f"the TA mode scored {k['dev_ta']['score']:.3f} with {k['dev_ta']['tokens']:,.0f} tokens per contract and "
        f"the BA mode (llm_ba) {k['dev_ba']['score']:.3f} with {k['dev_ba']['tokens']:,.0f}: the extra agents and "
        "rounds of the TA mode raised recall but lowered precision more.",
        "RO2. Analyser selection was formulated as an episodic decision process whose return equals detection "
        "score minus a weighted cost of time and tokens, and a PPO coordinator was trained for it. It "
        f"converged within 40,000 steps, varied little between seeds (sd {k['dev_sd']:.3f}) and was insensitive "
        "to γ, the clipping range and the cost weights.",
        f"RO3. Under project-grouped cross-validation the coordinator scored {k['dev']['score']:.3f}, "
        f"significantly above the TA mode (Holm *p* {pv(c['base TA mode (n = 3)'][4])}) at 1/{k['tok_ratio']:.0f} "
        "of its tokens and above every bandit, DQN and greedy baseline, but not significantly above the best "
        "fixed set or the best single agent, and level with a supervised router. On the 365-contract union set "
        f"with code embeddings it was significantly above the best fixed set (Holm *p* "
        f"{pv(cu['best-fixed'][4])}). On the base paper's benchmark it matched the TA mode "
        f"({k['ext']['score']:.3f} against {k['ext_ta']['score']:.3f}, *p* = {ce['base TA mode (n = 3)'][2]:.2f}) "
        f"with 1/{k['ext_ratio']:.0f} of the tokens. In live audits of 96 unseen contracts it scored "
        f"{k['live']['score']:.3f}, the same as in replay, but it did not beat always running llm_qwen_dasp "
        f"({k['live_q']['score']:.3f}).",
        "RO4. The findings in the state, the gpt-oss model family and the cost term matter most; Slither, the "
        "form of the category features and the PPO hyperparameters matter little. Code embeddings with 8 to 16 "
        "components helped the coordinator use the second model family, while larger embeddings and 28 "
        "hand-crafted features hurt it; UniXcoder and CodeBERT performed alike."])
    L = live()
    P.para("**When adaptive coordination helps.** Adaptive coordination is useful for security auditing because "
           "contracts differ: some vulnerability types are found by almost every agent, while others are found by "
           "only some of them (Section 6.8), and a fixed pipeline pays for every agent on every contract. "
           "The PPO coordinator outperformed the fixed pipelines when its training data contained many contracts "
           "like the test contracts (SolidiFI), when the pool offered genuinely different analysers (two model "
           "families), and when its state described the code as well as the findings (code embeddings). It did "
           "not when the test contracts came from a source with few training examples, as on the base paper's "
           "benchmark and in the live audits, where a single well-chosen agent was as good. Supervised routing "
           "achieved comparable results because, with the reply of every analyser on every training contract "
           "available, choosing a subset becomes an ordinary prediction problem that a random forest solves well; "
           "the advantage of the sequential policy lies in reacting to findings and in an explicit, adjustable "
           "price on cost.")
    P.para("**Whether the savings carry over to deployment.** In the live audits the cost savings held: the "
           f"coordinator completed all 96 audits with {L['live']['failed_calls']} failed analyser calls, used "
           f"{L['live']['tokens']:,.0f} LLM tokens and {L['live']['wall_s_mean']:.1f} s per contract, of the same order "
           "as a single agent and about one tenth of what the TA mode used on the benchmarks, at zero monetary cost "
           "on the free tier. The accuracy gain over the best single agent did not carry over: live, the "
           f"coordinator scored {L['live']['score']:.3f} against {L['always llm_qwen_dasp']['score']:.3f} for "
           "llm_qwen_dasp. The demonstrated deployment benefit is therefore lower cost at the accuracy of the "
           "multi-agent pipeline, not higher accuracy than the best agent.")
    P.para("**What production use would require.** Before the coordinator can support production audits, it "
           "would need training data that includes verified safe contracts, so that it learns when to report "
           "nothing; validation on a larger, independent set of professionally audited projects with more "
           "vulnerability types than the nine used here; function- and line-level reporting checked against "
           "expert annotations; monitoring of the LLM services, whose models, prices and latency change over time, "
           "with periodic retraining; and a workflow in which every finding is reviewed by a human auditor. "
           "Within that workflow the coordinator is best used as an intelligent auditing assistant that directs "
           "an auditor's attention at low cost, not as a replacement for a human audit: its precision is moderate, "
           "it raised false alarms on almost every safe contract, and a clean report does not prove a contract "
           "safe.")
    P.para("Future work should add safe and real-world contracts to training so that the policy learns when to "
           "report nothing, evaluate the coordinator on a larger independent collection of audited projects, "
           "include function-level localisation in the reward, and study coordinators that also choose the "
           "model size and reasoning effort of each call. The code, the stored analyser replies and the "
           "analysis scripts are available in the project repository, so that every number in this paper can "
           "be reproduced without new LLM calls.")
