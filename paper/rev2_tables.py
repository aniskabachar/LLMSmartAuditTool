"""Rows of the revision-2 tables, built from the stored analysis files (no hand-copied numbers)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "verify" / "results" / "exp"
MINUS = "\u2212"


def j(p):
    return json.loads((EXP / p).read_text(encoding="utf-8"))


def pf(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def sg(x, nd=3):
    s = f"{x:+.{nd}f}"
    return s.replace("-", MINUS)


def tok(x):
    s = f"{x:+,.0f}"
    return s.replace("-", MINUS)


SETTINGS = [("main269", "Development (269)"), ("main269_emb", "Development + emb."), ("union", "Union (365)"),
            ("union_emb", "Union + emb."), ("paper", "External (125)"), ("paper_emb", "External + emb.")]


def table22():
    u = j("rev2_utility.json")
    hdr = ["Setting", "PPO score / tokens", "Δ utility vs best fixed", "Δ score vs best fixed",
           "Δ tokens vs best fixed", "Δ utility vs SL-28f", "Δ score vs SL-28f", "Δ tokens vs SL-28f",
           "Escalated: share (PPO / SL-28f)"]
    rows = []
    for tag, name in SETTINGS:
        v = u[tag]
        b, s = v["best-fixed"], v["SL-subset-28f"]
        e = v["escalated"]
        rows.append([name, f"{v['PPO']['score']:.3f} / {v['PPO']['tok']:,.0f}",
                     f"{sg(b['d_util'][0])} ({pf(b['pholm_util'])})", f"{sg(b['d_score'][0])} ({pf(b['pholm_score'])})",
                     f"{tok(b['d_tok'][0])} ({pf(b['pholm_tok'])})",
                     f"{sg(s['d_util'][0])} ({pf(s['pholm_util'])})", f"{sg(s['d_score'][0])} ({pf(s['pholm_score'])})",
                     f"{tok(s['d_tok'][0])} ({pf(s['pholm_tok'])})",
                     f"{100 * e['share']:.1f}% ({e['PPO_score']:.3f}/{e['SL28f_score']:.3f})"])
    return hdr, rows


def table23():
    l = j("rev2_lambda.json")
    hdr = ["λ", "PPO (utility)", "SL-subset", "SL-subset-28f", "Best fixed set"]
    rows = []
    for lam in sorted(l, key=float):
        r = l[lam]
        c = lambda m: f"{r[m]['score']:.3f} / {r[m]['tokens']:,.0f}"
        rows.append([lam, f"{c('PPO')} ({r['PPO']['utility']:.3f})", c("SL-subset"), c("SL-subset-28f"),
                     c("best-fixed")])
    return hdr, rows


def table24():
    b = j("rev2_budget.json")
    hdr = ["PPO steps", "Log queried", "PPO score ± sd", "Router log share", "SL-subset-28f", "SL-subset",
           "Best fixed set"]
    rt = [r for r in b["routers"] if r["frac"] in (0.05, 0.1, 0.2, 0.35, 0.5, 1.0)]
    rows = []
    for p, r in zip(b["ppo"], rt):
        rows.append([f"{p['steps']:,}", f"{100 * p['pair_frac']:.0f}%", f"{p['score']:.3f} ± {p['score_sd']:.3f}",
                     f"{100 * r['frac']:.0f}%", f"{r['SL-subset-28f']:.3f}", f"{r['SL-subset']:.3f}",
                     f"{r['best-fixed']:.3f}"])
    return hdr, rows


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for f in (table22, table23, table24):
        h, rows = f()
        print(" | ".join(h))
        for r in rows:
            print(" | ".join(r))
        print()


G = "GPTLens (2 auditors + critic)"
T20_ROWS = [("PPO", "PPO coordinator"), ("PPO-static", "PPO-static"), ("LinUCB", "LinUCB"),
            ("best-fixed", "Best fixed set (= llm_ba_med)"), ("SL-subset", "SL-subset"), ("SL-subset-28f", "SL-subset-28f"),
            ("always llm_ba", "BA mode (llm_ba)"), ("always llm_qwen_dasp", "llm_qwen_dasp"),
            ("always slither", "Slither"), ("base TA mode (n = 3)", "TA mode (n = 3)"),
            (G, "GPTLens-style"), ("all analysers", "All analysers")]


def table20(main="indep", other="indep_emb"):
    a, b = j(f"{main}/analysis.json"), j(f"{other}/analysis.json")
    ra, rb, ca = a["results"], b["results"], a["comparisons"]
    hdr = ["Method", "Score, 4 features", "Score, + emb.", "Prec.", "Rec.", "F1", "MCC", "Tokens",
           "Safe flagged (wrong cat.)", "PPO − method (Holm p)"]
    rows = []
    for key, name in T20_ROWS:
        x, y = ra[key], rb[key]
        sd = lambda r: f" ± {r['seed_sd']['score']:.3f}" if r["n_runs"] > 1 else ""
        al = x["all"]
        cmp_ = "–" if key == "PPO" else f"{sg(ca[key][0])} ({pf(ca[key][4])})"
        rows.append([name, f"{al['score']:.3f}{sd(x)}", f"{y['all']['score']:.3f}{sd(y)}", f"{al['precision']:.3f}",
                     f"{al['recall']:.3f}", f"{al['F1']:.3f}", f"{al['MCC']:.3f}", f"{al['tokens']:,.0f}",
                     f"{100 * x['safe_flagged']:.0f}% ({x['safe_categories']:.2f})", cmp_])
    return hdr, rows


T21_ROWS = [("PPO", "PPO coordinator", "PPO"), ("PPO-static", "PPO-static", "PPO-static"),
            ("best-fixed", "Best fixed set (= llm_ba_med)", "best-fixed"), ("SL-subset", "SL-subset", "SL-subset"),
            ("SL-subset-28f", "SL-subset-28f", "SL-subset-28f"), ("LinUCB", "LinUCB", "LinUCB"),
            ("always llm_ba", "BA mode (llm_ba)", "always llm_ba"),
            ("always llm_qwen_dasp", "llm_qwen_dasp", "always llm_qwen_dasp"),
            ("always slither", "Slither", "always slither"), ("always gptlens", "GPTLens-style", G),
            (None, "TA mode (n = 3)", "base TA mode (n = 3)")]


def lines_metrics():
    return j("lines_report.json")["per_method"]


def table21():
    L = lines_metrics()
    fa = j("indep/analysis.json")["results"]
    hdr = ["Method", "Benchmark: statements R / P", "DAppSCAN: statements R / P", "DAppSCAN ±1: R / P",
           "DAppSCAN: contracts hit", "DAppSCAN: function loc. F1"]
    rows = []
    for key, name, fkey in T21_ROWS:
        pb = L["paper"].get(key, {}) if key else {}
        pi = L["indep"].get(key, {}) if key else {}
        rp = lambda d, k: f"{d[k]['recall']:.3f} / {d[k]['precision']:.3f}" if d.get(k) else "–"
        hit = f"{100 * pi['text']['contracts_hit']:.0f}%" if pi.get("text") else "–"
        f = fa.get(fkey, {}).get("all", {}).get("loc_F1")
        rows.append([name, rp(pb, "text"), rp(pi, "text"), rp(pi, "text+-1"), hit,
                     f"{f:.3f}" if f is not None and f == f else "–"])
    return hdr, rows


def k_numbers():
    L = lines_metrics()
    fa = j("indep/analysis.json")["results"]
    p, i = L["paper"], L["indep"]
    return dict(p_ppo_r=p["PPO"]["text"]["recall"], p_ppo_p=p["PPO"]["text"]["precision"],
                p_bf_r=p["best-fixed"]["text"]["recall"], p_bf_p=p["best-fixed"]["text"]["precision"],
                p_sl_r=p["SL-subset"]["text"]["recall"], p_sl_p=p["SL-subset"]["text"]["precision"],
                i_ppo_hit=i["PPO"]["text"]["contracts_hit"], i_lin_hit=i["LinUCB"]["text"]["contracts_hit"],
                i_bf_hit=i["best-fixed"]["text"]["contracts_hit"], i_sl_hit=i["SL-subset-28f"]["text"]["contracts_hit"],
                i_gl_hit=i["always gptlens"]["text"]["contracts_hit"],
                f_ppo=fa["PPO"]["all"]["loc_F1"], f_bf=fa["best-fixed"]["all"]["loc_F1"], f_sl=fa["SL-subset"]["all"]["loc_F1"],
                f_ta=fa["base TA mode (n = 3)"]["all"]["loc_F1"], f_gl=fa[G]["all"]["loc_F1"],
                f_ppo_det=fa["PPO"]["all"]["loc_detect"])
