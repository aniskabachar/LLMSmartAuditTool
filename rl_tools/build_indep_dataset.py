"""
rl_tools/build_indep_dataset.py

Independent real-world test set (revision 2), never used for training or model selection:

  DAppSCAN-source   (Zheng et al., IEEE TSE 50(6), 2024; github.com/InPlusLab/DAppSCAN)
                    Solidity files of real DApp projects with weaknesses taken from 608
                    professional audit reports, each with its SWC id, line numbers and
                    (often) function.                                    origin "dappscan"
  OpenZeppelin      Contracts v4.9.6 (audited library, last 4.x patch; every published
                    advisory of the 4.x line is fixed in it): verified-safe contracts with no
                    known vulnerability.                                 origin "oz_safe"

Selection (fixed before any reply was collected, seed 0):
  * DAppSCAN: files whose comment-stripped code fits the 6,000-character prompt (so every
    labelled line is visible to the analysers), not test/mock files, with at least one SWC
    that maps to our categories (SWC_MAP); at most one file per DApp (the one with most
    mapped labels); then 100 files chosen greedily so rare categories are kept.
  * OpenZeppelin: contracts/ except mocks/, interfaces/ and vendor/; files that define a
    contract or library and fit the prompt; 50 drawn at random (seed 0).
  * Files whose normalised code equals a training contract are dropped.

Labels keep the audited line ranges; they are mapped to the enclosing functions for
function-level localisation (rl_tools/locations.py functions()).

--init      writes datasets/tool_results/indep_tools.json
--assemble  after collection, writes datasets/tool_results/indep_agents_tools.json (13 analysers)

Run:  py rl_tools/build_indep_dataset.py --init
      bash run_indep_collection.sh
      py rl_tools/build_indep_dataset.py --assemble
"""

from __future__ import annotations
import argparse, hashlib, json, random, re, sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

TR = ROOT / "datasets" / "tool_results"
DS = ROOT / "datasets" / "dappscan"
OZ = ROOT / "datasets" / "openzeppelin" / "contracts"
OUT = TR / "indep_tools.json"
OUT_AGENTS = TR / "indep_agents_tools.json"
N_DAPP, N_OZ, MAX_CHARS = 100, 50, 6000

SWC_MAP = {      # SWC registry id -> our DASP-based category (as the SmartBugs labels use them)
    "101": "integer_overflow",                      # integer overflow and underflow
    "107": "reentrancy",
    "104": "unchecked_low_level_calls",             # unchecked call return value
    "113": "denial_of_service", "128": "denial_of_service",   # DoS with failed call / block gas limit
    "114": "front_running",                         # transaction order dependence
    "116": "timestamp_dependence",                  # block values as a proxy for time
    "120": "bad_randomness",
    "100": "access_control", "105": "access_control", "106": "access_control",  # default visibility,
    "112": "access_control", "115": "access_control",   # unprotected withdrawal / selfdestruct, delegatecall, tx.origin
    "109": "other", "124": "other", "127": "other",     # uninitialised storage pointer, arbitrary write / jump
}


def parse_lines(s: str) -> list[int]:
    """'L21-23', 'L21 - L23', 'L4, L9', 'L4、5' -> line numbers; 'all contract' -> []."""
    out = []
    for a, b in re.findall(r"L?\s*(\d+)\s*(?:-\s*L?\s*(\d+))?", s):
        a = int(a)
        b = int(b) if b else a
        if b < a:                                   # 'L121-23' style: short upper bound
            b = int(str(a)[: len(str(a)) - len(str(b))] + str(b)) if len(str(b)) < len(str(a)) else a
        out += list(range(a, min(b, a + 200) + 1))
    return sorted(set(out))


def norm_hash(code: str) -> str:
    from verify.real_evaluator import strip_comments
    return hashlib.md5(re.sub(r"\s+", "", strip_comments(code)).encode()).hexdigest()


def training_hashes() -> set:
    hs = set()
    for f in ("combined_tools.json", "union_tools.json", "real_tools.json", "paper_tools.json"):
        p = TR / f
        if p.exists():
            for c in json.loads(p.read_text(encoding="utf-8"))["contracts"].values():
                hs.add(norm_hash((ROOT / c["source"]).read_text(encoding="utf-8", errors="replace")))
    return hs


def dappscan_candidates():
    from verify.real_evaluator import strip_comments
    from rl_tools.locations import functions, enclosing
    best = {}
    for f in sorted((DS / "DAppSCAN-source" / "SWCsource").rglob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        src = DS / j["filePath"]
        low = src.as_posix().lower()
        if not src.exists() or "/test" in low or "mock" in low:
            continue
        code = src.read_text(encoding="utf-8", errors="replace")
        if len(strip_comments(code)) > MAX_CHARS:
            continue
        funcs = functions(code)
        pairs = []                                  # [category, function, lines]
        for s in j["SWCs"]:
            m = re.match(r"SWC-(\d+)", s["category"])
            cat = SWC_MAP.get(m.group(1)) if m else None
            if not cat:
                continue
            lines = parse_lines(s["lineNumber"])
            fns = {fn for ln in lines if (fn := enclosing(funcs, ln))}
            if s.get("function") and s["function"] != "N/A":
                fns.add(s["function"].split("(")[0].strip())
            pairs.append({"category": cat, "swc": m.group(1), "lines": lines, "functions": sorted(fns)})
        if not pairs:
            continue
        dapp = j["filePath"].split("/")[2]
        cand = {"src": src, "pairs": pairs, "dapp": dapp, "labels": sorted({p["category"] for p in pairs})}
        if dapp not in best or len(cand["labels"]) > len(best[dapp]["labels"]):
            best[dapp] = cand
    return list(best.values())


def pick_dappscan(cands, train_h):
    cands = [c for c in cands if norm_hash(c["src"].read_text(encoding="utf-8", errors="replace")) not in train_h]
    random.Random(0).shuffle(cands)
    chosen, count = [], Counter()
    while len(chosen) < N_DAPP and cands:
        # take the candidate whose rarest label is least represented so far
        c = min(cands, key=lambda c: min(count[l] for l in c["labels"]))
        cands.remove(c)
        chosen.append(c)
        count.update(c["labels"])
    return chosen


def pick_oz(train_h):
    from verify.real_evaluator import strip_comments
    files = []
    for p in sorted(OZ.rglob("*.sol")):
        rel = p.relative_to(OZ).as_posix()
        if rel.split("/")[0] in ("mocks", "interfaces", "vendor") or "/interfaces/" in rel:
            continue
        code = strip_comments(p.read_text(encoding="utf-8", errors="replace"))
        if len(code) > MAX_CHARS or not re.search(r"^\s*(abstract\s+)?(contract|library)\s", code, re.M):
            continue
        if norm_hash(code) in train_h:
            continue
        files.append(p)
    random.Random(0).shuffle(files)
    return sorted(files[:N_OZ])


def init():
    from rl_offline.common import _features, utf8_console
    utf8_console()
    train_h = training_hashes()
    contracts = {}
    for c in pick_dappscan(dappscan_candidates(), train_h):
        name = "indep__dapp__" + re.sub(r"\W+", "_", f"{c['dapp']}__{c['src'].stem}")[:90]
        contracts[name] = {"labels": c["labels"], "source": c["src"].relative_to(ROOT).as_posix(),
                           "origin": "dappscan", "dapp": c["dapp"], "gt_pairs": c["pairs"],
                           "features": [float(x) for x in _features(c["src"])]}
    for p in pick_oz(train_h):
        name = "indep__oz__" + re.sub(r"\W+", "_", p.relative_to(OZ).with_suffix("").as_posix())
        contracts[name] = {"labels": [], "source": p.relative_to(ROOT).as_posix(), "origin": "oz_safe",
                           "gt_pairs": [], "features": [float(x) for x in _features(p)]}
    cats = Counter(l for c in contracts.values() for l in c["labels"])
    OUT.write_text(json.dumps({
        "source": "DAppSCAN-source (audit-report labels, line level) + OpenZeppelin Contracts v4.9.6 (safe)",
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "n_contracts": len(contracts), "origins": dict(Counter(c["origin"] for c in contracts.values())),
        "categories": dict(cats), "contracts": contracts}, indent=1), encoding="utf-8")
    print(f"Wrote {len(contracts)} contracts {dict(Counter(c['origin'] for c in contracts.values()))} "
          f"-> {OUT.relative_to(ROOT)}\n  categories: {dict(cats)}")


def assemble():
    """Same 13 analysers as build_paper_dataset.assemble (reuses it with other files)."""
    from rl_tools import build_paper_dataset as P
    P.OUT, P.OUT_AGENTS = OUT, OUT_AGENTS
    P.assemble()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--init", action="store_true")
    g.add_argument("--assemble", action="store_true")
    a = ap.parse_args()
    init() if a.init else assemble()
