"""
rl_tools/locations.py

Location-level (function-level) ground truth and findings, for the two-stage evaluation:
  stage 1  category: is the labelled vulnerability category reported?      (as before)
  stage 2  location: is it reported in the function that holds the bug?

Ground truth
  SmartBugs curated and the base paper's labelled files mark each vulnerable line with a
  comment "// <yes> <report> CATEGORY" (original files: datasets/smartbugs_curated_src at
  commit 230e649, evaluation/benchmark/LabeledDataset.csv); the vulnerable line is mapped to
  its enclosing function. SolidiFI injects functions/variables named with a bug-type suffix
  (_re_ent8, _intou12, ...): those are the vulnerable locations. Our copies of the contracts are
  matched to the original files by identifier-set similarity. Contracts without line labels
  (CVE set, some base-paper files) are left out of stage 2.

Findings
  LLM replies give a free-text location (usually "xyz function"); the function names of the
  contract that appear in it (else in the explanation) are taken as the finding's location.
  Slither is rerun with JSON output to record the functions behind each detector result.

Run:  py rl_tools/locations.py gt          -> datasets/tool_results/locations_gt.json
      py rl_tools/locations.py slither     -> datasets/tool_results/slither_locations.json
      py rl_tools/locations.py findings    -> datasets/tool_results/findings_detail.json
"""

from __future__ import annotations
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

TR = ROOT / "datasets" / "tool_results"
DATASETS = ["agents_live_qwen_tools.json", "union_tools.json", "paper_agents_tools.json"]
INDEP = "indep_agents_tools.json"           # revision 2: DAppSCAN + OpenZeppelin test set (added by add_indep)
MARK = {"ACCESS_CONTROL": "access_control", "ARITHMETIC": "integer_overflow", "BAD_RANDOMNESS": "bad_randomness",
        "DENIAL_OF_SERVICE": "denial_of_service", "FRONT_RUNNING": "front_running", "TOD": "front_running",
        "OTHER": "other", "SHORT_ADDRESSES": "other", "REENTRANCY": "reentrancy", "TIME": "timestamp_dependence",
        "TIME_MANIPULATION": "timestamp_dependence", "UNCHECKED_LL_CALLS": "unchecked_low_level_calls",
        "Gasless_Send": "unchecked_low_level_calls", "tx": "access_control", "tx_origin": "access_control",
        "unsafe": "access_control", "unsafe_suicide": "access_control", "suicide": "access_control"}
SUFFIX = {"intou": "integer_overflow", "re_ent": "reentrancy", "tmstmp": "timestamp_dependence",
          "unchk": "unchecked_low_level_calls", "txorigin": "access_control", "tod": "front_running"}
BUG = re.compile(r"\b([A-Za-z0-9_]*?)_(intou|re_ent|tmstmp|unchk|txorigin|tod)(\d+)\b")
HEAD = re.compile(r"\b(?:function\s+(\w+)\s*\(|function\s*\(|constructor\s*\(|fallback\s*\(|receive\s*\(|modifier\s+(\w+))")


def functions(code: str) -> list[tuple[str, int, int]]:
    """(name, first line, last line) of every function/modifier with a body (1-based lines)."""
    out = []
    for m in HEAD.finditer(code):
        txt = m.group(0)
        name = m.group(1) or m.group(2) or ("constructor" if txt.startswith("constructor") else
                                            "fallback" if txt.startswith(("function", "fallback")) else "receive")
        i = m.end()
        depth_paren = 1
        while i < len(code) and depth_paren:            # skip the parameter list
            depth_paren += {"(": 1, ")": -1}.get(code[i], 0)
            i += 1
        j_brace, j_semi = code.find("{", i), code.find(";", i)
        if j_brace < 0 or (0 <= j_semi < j_brace):       # declaration without body
            continue
        depth, k, n = 0, j_brace, len(code)
        while k < n:
            c = code[k]
            if code.startswith("//", k):
                k = code.find("\n", k)
                k = n if k < 0 else k
                continue
            if code.startswith("/*", k):
                k = code.find("*/", k)
                k = n if k < 0 else k + 2
                continue
            if c in "\"'":
                e = k + 1
                while e < n and code[e] != c:
                    e += 2 if code[e] == "\\" else 1
                k = e + 1
                continue
            depth += {"{": 1, "}": -1}.get(c, 0)
            if depth == 0:
                break
            k += 1
        out.append((name, code.count("\n", 0, m.start()) + 1, code.count("\n", 0, k) + 1))
    return out


def enclosing(funcs, line):
    inside = [f for f in funcs if f[1] <= line <= f[2]]
    return min(inside, key=lambda f: f[2] - f[1])[0] if inside else None


def gt_markers(code: str) -> list[list[str]]:
    lines = code.splitlines()
    funcs = functions(code)
    out = []
    for i, ln in enumerate(lines):
        m = re.search(r"<yes>\s*<report>\s*([A-Za-z_]+)", ln)
        if not m or m.group(1) not in MARK:
            continue
        before = ln.split("//")[0].strip()
        j = i
        if not before:                                    # marker on its own line: next code line
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].strip().startswith(("//", "/*", "*"))):
                j += 1
        f = enclosing(funcs, j + 1)
        if f:
            out.append([MARK[m.group(1)], f])
        else:                                             # state variable etc.: name the identifier
            ids = re.findall(r"\b([A-Za-z_]\w*)\s*(?:=|;)", lines[j] if j < len(lines) else "")
            out.append([MARK[m.group(1)], "var:" + (ids[0] if ids else "?")])
    return out


def gt_solidifi(code: str) -> list[list[str]]:
    from verify.real_evaluator import neutralize_identifiers as nz
    out = set()
    funcs = functions(code)
    lines = code.splitlines()
    for name, a, b in funcs:
        body = "\n".join(lines[a - 1:b])
        for m in BUG.finditer(body):
            out.add((SUFFIX[m.group(2)], nz(name)))
    for i, ln in enumerate(lines, 1):                      # injected state variables
        if enclosing(funcs, i) is None:
            for m in BUG.finditer(ln):
                out.add((SUFFIX[m.group(2)], "var:" + nz(m.group(0))))
    return [list(x) for x in sorted(out)]


def idset(code):
    from verify.real_evaluator import strip_comments
    return set(re.findall(r"[A-Za-z_]\w+", strip_comments(code)))


def build_gt():
    from rl_offline.common import utf8_console
    utf8_console()
    csv.field_size_limit(10 ** 9)
    pool = {}
    for f in (ROOT / "datasets" / "smartbugs_curated_src").rglob("*.sol"):
        pool[f"smartbugs-curated/{f.relative_to(ROOT / 'datasets' / 'smartbugs_curated_src').as_posix()}"] = \
            f.read_text(encoding="utf-8", errors="replace")
    for r in csv.DictReader(open(ROOT / "evaluation" / "benchmark" / "LabeledDataset.csv", encoding="utf-8", errors="replace")):
        if "<yes> <report>" in r["content"]:
            pool[f"LabeledDataset.csv/{r['nameid']}"] = r["content"]
    pool_ids = {k: idset(v) for k, v in pool.items()}
    gt, stats = {}, {}
    seen = {}
    for ds in DATASETS:
        for n, c in json.loads((TR / ds).read_text(encoding="utf-8"))["contracts"].items():
            src = c["source"]
            if src in seen:
                gt[src] = seen[src]
                continue
            code = (ROOT / src).read_text(encoding="utf-8", errors="replace")
            labels = set(c["labels"])
            entry = None
            if BUG.search(code):
                entry = {"pairs": gt_solidifi(code), "from": "solidifi-suffix"}
            else:
                ids = idset(code)
                best = max(pool_ids, key=lambda k: len(ids & pool_ids[k]) / max(len(ids | pool_ids[k]), 1)) if ids else None
                sim = len(ids & pool_ids[best]) / max(len(ids | pool_ids[best]), 1) if best else 0
                if "<yes> <report>" in code:
                    entry = {"pairs": gt_markers(code), "from": "own-markers"}
                elif best and sim >= 0.85:
                    entry = {"pairs": gt_markers(pool[best]), "from": best, "similarity": round(sim, 3)}
            if entry:
                entry["pairs"] = [p for p in entry["pairs"] if p[0] in labels]
                if not entry["pairs"]:
                    entry = None
            seen[src] = gt[src] = entry
            o = c.get("origin", "smartbugs")
            stats.setdefault(o, [0, 0])[0 if entry else 1] += 1
    gt = {k: v for k, v in gt.items() if v}
    (TR / "locations_gt.json").write_text(json.dumps(gt, indent=1), encoding="utf-8")
    print("contracts with function-level ground truth [yes, no] by origin:", stats)


# ── Slither with locations ────────────────────────────────────────────────────

def slither_one(src: str) -> dict:
    import os, subprocess, time
    from rl_tools.run_slither import VENV, slither_cwd
    from rl_tools.solc_version import pick_solc
    sol = ROOT / src
    env = dict(os.environ, SOLC_VERSION=pick_solc(sol.read_text(encoding="utf-8", errors="replace")),
               PATH=str(VENV) + os.pathsep + os.environ.get("PATH", ""))
    cwd, target = slither_cwd(sol)           # nearest contracts/ folder, so project-relative imports resolve
    p = subprocess.run([str(VENV / "slither.exe"), target, "--json", "-", "--disable-color",
                        "--compile-force-framework", "solc"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env, cwd=cwd, timeout=600)
    try:
        d = json.loads(p.stdout)
    except Exception:
        return {"ok": False, "results": []}
    res = []
    for det in ((d.get("results") or {}).get("detectors") or []):
        fns = set()
        for el in det.get("elements", []):
            if el.get("type") == "function":
                fns.add(el.get("name"))
            par = (el.get("type_specific_fields") or {}).get("parent") or {}
            if par.get("type") == "function":
                fns.add(par.get("name"))
        res.append([det["check"], sorted(f for f in fns if f)])
    return {"ok": bool(d.get("success")), "results": res}


def build_slither():
    from concurrent.futures import ThreadPoolExecutor
    from rl_offline.common import utf8_console
    utf8_console()
    out_f = TR / "slither_locations.json"
    done = json.loads(out_f.read_text(encoding="utf-8")) if out_f.exists() else {}
    srcs = sorted({c["source"] for ds in DATASETS
                   for c in json.loads((TR / ds).read_text(encoding="utf-8"))["contracts"].values()} - set(done))
    print(f"Slither with locations: {len(srcs)} contracts to run", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        for k, (s, r) in enumerate(zip(srcs, ex.map(slither_one, srcs)), 1):
            done[s] = r
            if k % 20 == 0 or k == len(srcs):
                out_f.write_text(json.dumps(done), encoding="utf-8")
                print(f"  {k}/{len(srcs)}", flush=True)


# ── findings with locations, per contract and analyser ───────────────────────

def locate(text: str, vocab: set) -> list:
    hits = [v for v in vocab if re.search(rf"(?<![\w.]){re.escape(v.removeprefix('var:'))}(?!\w)", text)]
    return sorted(hits)


def build_findings():
    from rl_offline.common import _parse, utf8_console
    from rl_tools.build_dataset import CATEGORY_MAP, LLM_TYPE_MAP, load_mapping
    from verify.real_evaluator import neutralize_identifiers as nz, strip_comments
    utf8_console()
    gt = json.loads((TR / "locations_gt.json").read_text(encoding="utf-8"))
    sl = json.loads((TR / "slither_locations.json").read_text(encoding="utf-8"))
    mapping = load_mapping(ROOT / "datasets" / "smartbugs_meta")
    reply = {f: json.loads((TR / f"{f}.json").read_text(encoding="utf-8"))["contracts"]
             for f in ("llm_ba", "llm_ba_med", "llm_ba_dasp", "llm_qwen_ba", "llm_qwen_think", "llm_qwen_dasp")}
    ta = json.loads((TR / "llm_ta.json").read_text(encoding="utf-8"))["contracts"]
    out = {}
    for ds in DATASETS:
        for n, c in json.loads((TR / ds).read_text(encoding="utf-8"))["contracts"].items():
            if c["source"] not in gt or n in out:
                continue
            code = nz(strip_comments((ROOT / c["source"]).read_text(encoding="utf-8", errors="replace")))
            vocab = {f[0] for f in functions(code)} | {p[1] for p in gt[c["source"]]["pairs"] if p[1].startswith("var:")}
            det = {}

            def llm(raw):
                a, _ = _parse(raw)
                fs = []
                for v in (a.vulnerabilities if a else []):
                    cat = LLM_TYPE_MAP.get(v.type.value, v.type.value)
                    loc = locate(str(v.location or ""), vocab) or locate(str(v.explanation or "")[:400], vocab)
                    fs.append([cat, loc])
                return fs
            for t in c["tools"]:
                if t.startswith("spec_") and n in ta:
                    det[t] = llm(ta[n]["calls"][f"ta_r1_b{t.split('_')[1]}"]["raw"])
                elif t in reply and n in reply[t]:
                    det[t] = llm(reply[t][n]["raw"])
                elif t == "slither" and c["source"] in sl:
                    fs = []
                    for chk, fns in sl[c["source"]]["results"]:
                        cat = CATEGORY_MAP.get(mapping.get(("slither", chk.strip().lower())))
                        if cat:
                            fs.append([cat, sorted({nz(f) for f in fns} & vocab)])
                    det[t] = fs
            out[n] = {"source": c["source"], "gt": gt[c["source"]]["pairs"], "findings": det}
    (TR / "findings_detail.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"findings with locations for {len(out)} contracts")


def add_indep():
    """Revision 2: function-level ground truth of the DAppSCAN contracts (audit-report labels, functions
    from build_indep_dataset.py) and Slither function locations for the whole independent set, merged
    into locations_gt.json / slither_locations.json; then findings_detail.json is rebuilt with it."""
    from concurrent.futures import ThreadPoolExecutor
    from rl_offline.common import utf8_console
    from verify.real_evaluator import neutralize_identifiers as nz
    utf8_console()
    global DATASETS
    raw = json.loads((TR / "indep_tools.json").read_text(encoding="utf-8"))["contracts"]
    gt_f, sl_f = TR / "locations_gt.json", TR / "slither_locations.json"
    gt = json.loads(gt_f.read_text(encoding="utf-8"))
    n = 0
    for c in raw.values():
        pairs = sorted({(p["category"], nz(f)) for p in c.get("gt_pairs", []) for f in p.get("functions", [])})
        if c["origin"] == "dappscan" and pairs:
            gt[c["source"]] = {"pairs": [list(p) for p in pairs], "from": "dappscan-audit-report"}
            n += 1
    gt_f.write_text(json.dumps(gt, indent=1), encoding="utf-8")
    print(f"function-level ground truth added for {n} DAppSCAN contracts")
    done = json.loads(sl_f.read_text(encoding="utf-8")) if sl_f.exists() else {}
    srcs = sorted({c["source"] for c in raw.values()} - set(done))
    print(f"Slither with locations: {len(srcs)} contracts to run", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        for k, (s, r) in enumerate(zip(srcs, ex.map(slither_one, srcs)), 1):
            done[s] = r
            if k % 20 == 0 or k == len(srcs):
                sl_f.write_text(json.dumps(done), encoding="utf-8")
                print(f"  {k}/{len(srcs)}", flush=True)
    print("Slither compiled:", sum(1 for c in raw.values() if done.get(c["source"], {}).get("ok")), "/", len(raw))
    DATASETS = DATASETS + [INDEP]
    build_findings()


if __name__ == "__main__":
    {"gt": build_gt, "slither": build_slither, "findings": build_findings, "indep": add_indep}[sys.argv[1]]()
