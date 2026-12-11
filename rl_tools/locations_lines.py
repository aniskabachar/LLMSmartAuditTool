"""
rl_tools/locations_lines.py

Statement-level ("line-level") localisation (revision 2). rl_tools/locations.py scores locations at
function level; this script goes down to the vulnerable statement. Statements, not physical lines,
are the unit because several of our benchmark copies are minified onto one line; for normally
formatted files a statement is a line or a few lines.

Statements: the body of every function/modifier is split at ';', '{' and '}' (outside strings);
each non-empty piece is one statement, identified by (function, index) and its character span.

Ground truth: the vulnerable statements of our copy of each contract
  markers    SmartBugs curated / base-paper labelled files mark the vulnerable statement with
             "// <yes> <report> CATEGORY". Own markers: the statement on the marked line. Copies
             without comments: the original file is found as in locations.py (identifier Jaccard
             >= 0.85) and the marked statement is matched in our copy by its normalised text
             inside the function of the same name.
  dappscan   statements on the line numbers of the audit-report weaknesses (DAppSCAN SWC files).
  SolidiFI's injected bugs are labelled by function, not statement, and are left out.

Statements of a finding
  Slither    statements overlapping the source spans (byte offsets) of the detector result: exact.
  LLM agents no reply gives a line number (the prompt has none). A finding names a function and
             explains the issue, often quoting code; that function's statements are ranked by how
             much of the quoted code and of the identifiers of the explanation they contain, and
             the top K are the finding's statements (ties: earlier statement first).
  Baselines  the first K statements of the function and K random ones (seed 0): what the text
             adds over function-level localisation. "function": every statement of the function.

A labelled statement counts as found by a finding of the same category if the finding's statements
include it (exact) or a neighbouring statement of the same function (tolerant, +-1).

Run:  py rl_tools/locations_lines.py gt        -> datasets/tool_results/lines_gt.json
      py rl_tools/locations_lines.py slither   -> datasets/tool_results/slither_lines.json
      py rl_tools/locations_lines.py findings  -> datasets/tool_results/findings_lines.json
"""

from __future__ import annotations
import json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rl_tools.locations import TR, MARK, BUG, HEAD, idset

DATASETS = ["agents_live_qwen_tools.json", "union_tools.json", "paper_agents_tools.json", "indep_tools.json"]
REPLY = ("llm_ba", "llm_ba_med", "llm_ba_dasp", "llm_qwen_ba", "llm_qwen_think", "llm_qwen_dasp")
K = 3
STOP = set("""function returns return public private internal external view pure payable memory storage calldata
uint uint256 uint8 int int256 address bool bytes bytes32 string mapping require assert if else for while emit
msg sender value this true false the a an of to in is be can and or not it its that by with as on at from
contract modifier event constructor new delete var""".split())


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s)


def mask_comments(code: str) -> str:
    """Comments replaced by spaces (same length, newlines kept), so offsets and lines stay valid."""
    out, i, n = list(code), 0, len(code)
    while i < n:
        c = code[i]
        if c in "\"'":
            j = i + 1
            while j < n and code[j] != c and code[j] != "\n":
                j += 2 if code[j] == "\\" else 1
            i = j + 1
        elif code.startswith("//", i):
            j = code.find("\n", i)
            j = n if j < 0 else j
            out[i:j] = " " * (j - i)
            i = j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out[i:j] = ["\n" if ch == "\n" else " " for ch in code[i:j]]
            i = j
        else:
            i += 1
    return "".join(out)


def statements(code: str) -> list[dict]:
    """[{"fn", "idx", "start", "end", "line", "text"}] for every statement in a function body."""
    m_code = mask_comments(code)
    out = []
    for m in HEAD.finditer(m_code):
        txt = m.group(0)
        name = m.group(1) or m.group(2) or ("constructor" if txt.startswith("constructor") else
                                            "fallback" if txt.startswith(("function", "fallback")) else "receive")
        i, dp = m.end(), 1
        while i < len(m_code) and dp:
            dp += {"(": 1, ")": -1}.get(m_code[i], 0)
            i += 1
        jb, js = m_code.find("{", i), m_code.find(";", i)
        if jb < 0 or (0 <= js < jb):
            continue
        depth, k, n, seg, idx = 0, jb, len(m_code), jb + 1, 0
        while k < n:
            c = m_code[k]
            if c in "\"'":
                e = k + 1
                while e < n and m_code[e] != c:
                    e += 2 if m_code[e] == "\\" else 1
                k = e + 1
                continue
            if c in "{};":
                if k > jb:
                    piece = m_code[seg:k].strip()
                    if piece and depth >= 1:
                        s = seg + (len(m_code[seg:k]) - len(m_code[seg:k].lstrip()))
                        out.append({"fn": name, "idx": idx, "start": s, "end": k,
                                    "line": m_code.count("\n", 0, s) + 1, "text": norm(piece)})
                        idx += 1
                    seg = k + 1
                depth += {"{": 1, "}": -1}.get(c, 0)
                if depth == 0:
                    break
            k += 1
    return out


def marker_lines(code: str) -> list[tuple[str, int]]:
    """(category, 1-based line of the marked statement) in a file that carries the markers."""
    lines = code.splitlines()
    out = []
    for i, ln in enumerate(lines):
        m = re.search(r"<yes>\s*<report>\s*([A-Za-z_]+)", ln)
        if not m or m.group(1) not in MARK:
            continue
        j = i
        if not ln.split("//")[0].strip():
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].strip().startswith(("//", "/*", "*"))):
                j += 1
        if j < len(lines):
            out.append((MARK[m.group(1)], j + 1))
    return out


def all_datasets():
    for ds in DATASETS:
        p = TR / ds
        if p.exists():
            yield ds, json.loads(p.read_text(encoding="utf-8"))["contracts"]


def on_lines(st, lines):
    lines = set(lines)
    return [s for s in st if s["line"] in lines]


def build_gt():
    from rl_offline.common import utf8_console
    import csv
    utf8_console()
    csv.field_size_limit(10 ** 9)
    pool = {}
    for f in (ROOT / "datasets" / "smartbugs_curated_src").rglob("*.sol"):
        pool[f.as_posix()] = f.read_text(encoding="utf-8", errors="replace")
    for r in csv.DictReader(open(ROOT / "evaluation" / "benchmark" / "LabeledDataset.csv", encoding="utf-8",
                                 errors="replace")):
        if "<yes> <report>" in r["content"]:
            pool["csv/" + r["nameid"]] = r["content"]
    pool_ids = {k: idset(v) for k, v in pool.items()}
    gt = {}
    stats = {"markers-own": 0, "markers-matched": 0, "dappscan": 0, "labels outside functions": 0,
             "unmatched": 0}
    for ds, cs in all_datasets():
        for n, c in cs.items():
            src = c["source"]
            if src in gt or not c.get("labels"):
                continue
            code = (ROOT / src).read_text(encoding="utf-8", errors="replace")
            labels = set(c["labels"])
            st = statements(code)
            rows = set()
            if c.get("origin") == "dappscan":
                kind = "dappscan"
                for p in c["gt_pairs"]:
                    hit = on_lines(st, p["lines"])
                    rows |= {(p["category"], s["fn"], s["idx"]) for s in hit}
                    stats["labels outside functions"] += not hit
            elif BUG.search(code):
                continue                                   # SolidiFI: function-level only
            elif "<yes> <report>" in code:
                kind = "markers-own"
                for cat, ln in marker_lines(code):
                    hit = on_lines(st, [ln])
                    rows |= {(cat, s["fn"], s["idx"]) for s in hit}
                    stats["labels outside functions"] += not hit
            else:
                ids = idset(code)
                if not ids:
                    continue
                best = max(pool_ids, key=lambda k: len(ids & pool_ids[k]) / max(len(ids | pool_ids[k]), 1))
                if len(ids & pool_ids[best]) / max(len(ids | pool_ids[best]), 1) < 0.85:
                    continue
                kind = "markers-matched"
                o_st = statements(pool[best])
                for cat, ln in marker_lines(pool[best]):
                    hit = on_lines(o_st, [ln])
                    if not hit:
                        stats["labels outside functions"] += 1
                        continue
                    for h in hit:
                        m = [s for s in st if s["fn"] == h["fn"] and s["text"] == h["text"]]
                        rows |= {(cat, s["fn"], s["idx"]) for s in m[:1]}
                        stats["unmatched"] += not m
            rows = sorted(r for r in rows if r[0] in labels)
            if rows:
                gt[src] = {"from": kind, "stmts": [list(r) for r in rows]}
                stats[kind] += 1
    (TR / "lines_gt.json").write_text(json.dumps(gt, indent=1), encoding="utf-8")
    print("contracts with statement-level ground truth:", stats)


def slither_lines_one(src: str) -> dict:
    import os, subprocess
    from rl_tools.run_slither import VENV
    from rl_tools.solc_version import pick_solc
    sol = ROOT / src
    env = dict(os.environ, SOLC_VERSION=pick_solc(sol.read_text(encoding="utf-8", errors="replace")),
               PATH=str(VENV) + os.pathsep + os.environ.get("PATH", ""))
    try:
        from rl_tools.run_slither import slither_cwd
        cwd, target = slither_cwd(sol)
        p = subprocess.run([str(VENV / "slither.exe"), target, "--json", "-", "--disable-color",
                        "--compile-force-framework", "solc"],   # project configs (hardhat, foundry) need tools we do not run
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
                           cwd=cwd, timeout=600)
        d = json.loads(p.stdout)
    except Exception:
        return {"ok": False, "results": []}
    res = []
    for det in ((d.get("results") or {}).get("detectors") or []):
        spans, fn_spans = [], []
        for el in det.get("elements", []):
            sm = el.get("source_mapping") or {}
            if Path(sm.get("filename_absolute") or "").name != sol.name or sm.get("start") is None:
                continue
            (fn_spans if el.get("type") in ("function", "contract") else spans).append(
                [int(sm["start"]), int(sm["start"]) + int(sm["length"])])
        res.append([det["check"], spans or fn_spans])
    return {"ok": bool(d.get("success")), "results": res}


def build_slither():
    from concurrent.futures import ThreadPoolExecutor
    from rl_offline.common import utf8_console
    utf8_console()
    gt = json.loads((TR / "lines_gt.json").read_text(encoding="utf-8"))
    out_f = TR / "slither_lines.json"
    done = json.loads(out_f.read_text(encoding="utf-8")) if out_f.exists() else {}
    srcs = sorted(set(gt) - set(done))
    print(f"Slither with source spans: {len(srcs)} contracts", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        for k, (s, r) in enumerate(zip(srcs, ex.map(slither_lines_one, srcs)), 1):
            done[s] = r
            if k % 20 == 0 or k == len(srcs):
                out_f.write_text(json.dumps(done), encoding="utf-8")
                print(f"  {k}/{len(srcs)}", flush=True)


def rank(stmts, text) -> list[dict]:
    """Statements ranked by overlap with the code quoted in, and the identifiers of, a finding."""
    quoted = [norm(q) for pair in re.findall(r"`([^`]{2,160})`|'([^'\n]{3,160})'", text) for q in pair if q]
    ids = {w for w in re.findall(r"[A-Za-z_]\w+", text) if w.lower() not in STOP and len(w) > 2}
    scored = []
    for s in stmts:
        body = s["text"]
        sc = sum(3.0 + min(len(q), 40) / 20 for q in quoted if q and (q in body or (len(body) > 6 and body in q)))
        sc += sum(1.0 for w in set(re.findall(r"[A-Za-z_]\w+", body)) if w in ids)
        scored.append((-sc, s["idx"], s))
    scored.sort(key=lambda x: (x[0], x[1]))
    return [s for _, _, s in scored]


def build_findings():
    from rl_offline.common import _parse, utf8_console
    from rl_tools.build_dataset import CATEGORY_MAP, LLM_TYPE_MAP, load_mapping
    from rl_tools.locations import locate
    from rl_tools.collect_gptlens import candidates
    utf8_console()
    gt = json.loads((TR / "lines_gt.json").read_text(encoding="utf-8"))
    sl_f = TR / "slither_lines.json"
    sl = json.loads(sl_f.read_text(encoding="utf-8")) if sl_f.exists() else {}
    mapping = load_mapping(ROOT / "datasets" / "smartbugs_meta")
    reply = {f: json.loads((TR / f"{f}.json").read_text(encoding="utf-8"))["contracts"] for f in REPLY}
    ta = json.loads((TR / "llm_ta.json").read_text(encoding="utf-8"))["contracts"]
    gl_f = TR / "llm_gptlens.json"
    gl = json.loads(gl_f.read_text(encoding="utf-8"))["contracts"] if gl_f.exists() else {}
    rnd = random.Random(0)
    out = {}
    for ds, cs in all_datasets():
        for n, c in cs.items():
            if c["source"] not in gt or n in out:
                continue
            code = (ROOT / c["source"]).read_text(encoding="utf-8", errors="replace")
            st = statements(code)
            by_fn = {}
            for s in st:
                by_fn.setdefault(s["fn"], []).append(s)
            vocab = set(by_fn)

            def sel(fns, text):
                r = {"text": [], "first": [], "random": [], "function": []}
                for f in fns:
                    body = by_fn.get(f, [])
                    if not body:
                        continue
                    r["text"] += [[f, s["idx"]] for s in rank(body, text)[:K]]
                    r["first"] += [[f, s["idx"]] for s in body[:K]]
                    r["random"] += [[f, s["idx"]] for s in rnd.sample(body, min(K, len(body)))]
                    r["function"] += [[f, s["idx"]] for s in body]
                return r

            def llm(raw):
                a, _ = _parse(raw)
                fs = []
                for v in (a.vulnerabilities if a else []):
                    cat = LLM_TYPE_MAP.get(v.type.value, v.type.value)
                    fns = locate(str(v.location or ""), vocab) or locate(str(v.explanation or "")[:400], vocab)
                    fs.append([cat, fns, sel(fns, f"{v.location or ''} {v.explanation or ''}")])
                return fs
            det = {}
            tools = list(c.get("tools") or []) or [f"spec_{i}" for i in range(6)] + list(REPLY) + ["slither"]
            for t in tools:
                key = f"ta_r1_b{t.split('_')[1]}" if t.startswith("spec_") else None
                if key and n in ta and key in ta[n].get("calls", {}):
                    det[t] = llm(ta[n]["calls"][key]["raw"])
                elif t in reply and n in reply[t]:
                    det[t] = llm(reply[t][n]["raw"])
                elif t == "slither" and c["source"] in sl:
                    b = code.encode("utf-8")
                    fs = []
                    for chk, spans in sl[c["source"]]["results"]:
                        cat = CATEGORY_MAP.get(mapping.get(("slither", chk.strip().lower())))
                        if not cat:
                            continue
                        ch = [(len(b[:s].decode("utf-8", "replace")), len(b[:e].decode("utf-8", "replace")))
                              for s, e in spans]
                        hit = [s for s in st if any(s["start"] < e and s["end"] > a_ for a_, e in ch)]
                        fns = sorted({s["fn"] for s in hit})
                        exact = [[s["fn"], s["idx"]] for s in hit]
                        fs.append([cat, fns, {"text": exact, "first": exact, "random": exact,
                                              "function": [[f, s["idx"]] for f in fns for s in by_fn[f]]}])
                    det[t] = fs
            if n in gl and gl[n].get("final") is not None:
                cand = {}
                for cnd in candidates(gl[n]):
                    cand.setdefault((cnd["type"], cnd["function_name"]), cnd)
                fs = []
                for cat, fn, *_ in gl[n]["final"]:
                    cnd = cand.get((cat, fn), {})
                    fns = locate(fn, vocab)
                    fs.append([cat, fns, sel(fns, f"{fn} {cnd.get('vulnerability', '')} {cnd.get('reason', '')}")])
                det["gptlens"] = fs
            out[n] = {"source": c["source"], "gt": gt[c["source"]]["stmts"], "from": gt[c["source"]]["from"],
                      "findings": det}
    (TR / "findings_lines.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"statement-level findings for {len(out)} contracts")


def hits(gt_rows, findings, mode="text", tol=0):
    """(labelled statements found, labelled statements, statements reported) for a set of findings."""
    G = {(g[0], g[1], g[2]) for g in gt_rows}
    found, reported = set(), 0
    for cat, _, S in findings:
        ss = S[mode]
        reported += len(ss)
        for g in G:
            if g[0] == cat and any(f == g[1] and abs(i - g[2]) <= tol for f, i in ss):
                found.add(g)
    return len(found), len(G), reported


def _agg(rows):
    f, g, r, c, n = (sum(x[i] for x in rows) for i in range(5))
    return {"recall": f / g if g else 0.0, "precision": f / r if r else 0.0, "found": f, "labelled": g,
            "reported": r, "contracts_hit": c / n if n else 0.0, "contracts": n}


def report():
    """Statement-level localisation tables -> verify/results/exp/lines_report.json (+ .md).
    Per analyser: recall/precision of labelled statements for the text ranking (exact, +-1) and the
    first-K / random-K / whole-function baselines, split by ground-truth source (markers, dappscan).
    Per method: the union of the findings of the analysers each method ran (picks of a run), per seed."""
    import numpy as np
    from rl_offline.common import utf8_console
    utf8_console()
    fl = json.loads((TR / "findings_lines.json").read_text(encoding="utf-8"))
    src_of = lambda e: "dappscan" if e["from"] == "dappscan" else "markers"
    modes = [("text", 0), ("text", 1), ("first", 0), ("random", 0), ("function", 0)]
    per_tool = {}
    for n, e in fl.items():
        if not e["gt"]:
            continue
        for t, fs in e["findings"].items():
            for m, tol in modes:
                f, g, r = hits(e["gt"], fs, m, tol)
                per_tool.setdefault(src_of(e), {}).setdefault(t, {}).setdefault(f"{m}{'+-1' if tol else ''}", [])                     .append((f, g, r, int(f > 0), 1))
    tools_out = {s: {t: {k: _agg(v) for k, v in d.items()} for t, d in ts.items()} for s, ts in per_tool.items()}
    # per method, from the picks of experiment runs
    from rl_tools.analyze import load_run
    methods_out = {}
    for tag in ("main269", "paper", "indep"):
        try:
            meta, picks, tools, items, _ = load_run(tag)
        except FileNotFoundError:
            continue
        res = {}
        keys = sorted(picks)
        names = [m for m in ("PPO", "PPO-static", "SL-subset", "SL-subset-28f", "best-fixed", "LinUCB")
                 if m in picks[keys[0]]["picks"]]
        for m in names:
            for mode, tol in (("text", 0), ("text", 1), ("function", 0)):
                per_seed = {}
                for k in keys:
                    seed = k.split("f")[0] if not k.startswith("seed") else k
                    for i, sub in zip(picks[k]["test_idx"] if picks[k]["test_idx"] is not None
                                      else range(len(items)), picks[k]["picks"][m]):
                        e = fl.get(items[i]["name"])
                        if not e or not e["gt"]:
                            continue
                        fs = [x for j in sub for x in e["findings"].get(tools[j], [])]
                        f, g, r = hits(e["gt"], fs, mode, tol)
                        per_seed.setdefault(seed, []).append((f, g, r, int(f > 0), 1))
                aggs = [_agg(v) for v in per_seed.values()]
                res.setdefault(m, {})[f"{mode}{'+-1' if tol else ''}"] = {
                    k: float(np.mean([a[k] for a in aggs])) for k in aggs[0]} if aggs else {}
        for fixed in ("llm_ba", "llm_ba_med", "llm_qwen_dasp", "slither", "gptlens"):
            rows = {}
            for it in items:
                e = fl.get(it["name"])
                if not e or not e["gt"] or fixed not in e["findings"]:
                    continue
                for mode, tol in (("text", 0), ("text", 1), ("function", 0)):
                    f, g, r = hits(e["gt"], e["findings"][fixed], mode, tol)
                    rows.setdefault(f"{mode}{'+-1' if tol else ''}", []).append((f, g, r, int(f > 0), 1))
            if rows:
                res[f"always {fixed}"] = {k: _agg(v) for k, v in rows.items()}
        methods_out[tag] = res
    out = {"K": K, "per_tool": tools_out, "per_method": methods_out}
    (ROOT / "verify" / "results" / "exp" / "lines_report.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    md = []
    for s, ts in tools_out.items():
        md += [f"## {s}: per analyser (recall / precision of labelled statements)", "",
               "| Analyser | n | text top-3 | text +-1 | first-3 | random-3 | whole function |", "|---|---|---|---|---|---|---|"]
        for t, d in sorted(ts.items()):
            cell = lambda k: f"{d[k]['recall']:.3f} / {d[k]['precision']:.3f}" if k in d else "-"
            md.append(f"| {t} | {d['text']['contracts']} | {cell('text')} | {cell('text+-1')} | {cell('first')} | "
                      f"{cell('random')} | {cell('function')} |")
        md.append("")
    for tag, res in methods_out.items():
        md += [f"## {tag}: per method", "", "| Method | text top-3 R / P | text +-1 R / P | whole function R / P | "
               "contracts hit (text) |", "|---|---|---|---|---|"]
        for m, d in res.items():
            c = lambda k: f"{d[k]['recall']:.3f} / {d[k]['precision']:.3f}" if d.get(k) else "-"
            md.append(f"| {m} | {c('text')} | {c('text+-1')} | {c('function')} | "
                      f"{d['text']['contracts_hit']:.2f} |" if d.get("text") else f"| {m} | - | - | - | - |")
        md.append("")
    (ROOT / "verify" / "results" / "exp" / "lines_report.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    {"gt": build_gt, "slither": build_slither, "findings": build_findings, "report": report}[sys.argv[1]]()
