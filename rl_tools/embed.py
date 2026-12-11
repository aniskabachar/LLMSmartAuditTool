"""
rl_tools/embed.py

Code-embedding features for the coordinator: a richer description of each contract than the
28 hand-made ContractAnalyzer features, so the router can tell kinds of contracts apart
(e.g. when a Qwen agent will do better than a gpt-oss one).

1. Embed: UniXcoder (microsoft/unixcoder-base, 125M parameters, runs on the CPU) on the
   contract's code with comments stripped (comments can name the bug in benchmark files).
   Long contracts are split into 510-token windows; the mean-pooled window vectors are
   averaged. Cached in datasets/tool_results/embeddings.json (source path -> 768 floats).
2. Reduce: PCA fitted on the 269 training contracts only (no labels involved), K components.
3. Write *_emb_tools.json copies of the datasets with the K components appended to
   "features" (indices 28 .. 28+K-1); rl_tools/run.py --features compact+emb uses them.

Run:  py rl_tools/embed.py [--k 16]
"""

from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

TR = ROOT / "datasets" / "tool_results"
MODELS = {"unixcoder": "microsoft/unixcoder-base", "codebert": "microsoft/codebert-base"}
CACHE = TR / "embeddings.json"
MODEL = MODELS["unixcoder"]
FIT_ON = "agents_live_qwen_tools.json"                      # PCA fitted on these 269 only
DATASETS = ["agents_live_qwen_tools.json", "union_tools.json", "paper_agents_tools.json", "indep_agents_tools.json"]
N_BASE = 28


def embed_all(sources: list[str], model_key: str = "unixcoder") -> dict[str, list[float]]:
    MODEL = MODELS[model_key]
    CACHE = TR / ("embeddings.json" if model_key == "unixcoder" else f"embeddings_{model_key}.json")
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    todo = [s for s in dict.fromkeys(sources) if s not in cache]
    if not todo:
        return cache
    import torch
    from transformers import AutoModel, AutoTokenizer
    from verify.real_evaluator import strip_comments
    torch.set_num_threads(max(1, torch.get_num_threads()))
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL).eval()
    print(f"Embedding {len(todo)} contracts with {MODEL}", flush=True)
    for k, s in enumerate(todo, 1):
        code = strip_comments((ROOT / s).read_text(encoding="utf-8", errors="replace"))
        ids = tok(code, add_special_tokens=False)["input_ids"]
        wins = [ids[i:i + 510] for i in range(0, max(len(ids), 1), 510)][:16]   # first ~8k tokens
        vecs = []
        with torch.no_grad():
            for w in wins:
                x = torch.tensor([[tok.cls_token_id] + w + [tok.sep_token_id]])
                h = model(input_ids=x).last_hidden_state[0]
                vecs.append(h.mean(0).numpy())
        v = np.mean(vecs, 0)
        cache[s] = [round(float(a), 6) for a in v / (np.linalg.norm(v) + 1e-9)]
        if k % 25 == 0 or k == len(todo):
            CACHE.write_text(json.dumps(cache), encoding="utf-8")
            print(f"  {k}/{len(todo)}", flush=True)
    return cache


def main():
    from rl_offline.common import utf8_console
    utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=16, help="PCA components appended to the features")
    ap.add_argument("--model", choices=list(MODELS), default="unixcoder")
    args = ap.parse_args()
    data = {d: json.loads((TR / d).read_text(encoding="utf-8")) for d in DATASETS}
    emb = embed_all([c["source"] for d in data.values() for c in d["contracts"].values()], args.model)

    from sklearn.decomposition import PCA
    fit = np.array([emb[c["source"]] for c in data[FIT_ON]["contracts"].values()])
    pca = PCA(n_components=args.k, random_state=0).fit(fit)
    print(f"PCA on {len(fit)} training contracts: {args.k} components explain "
          f"{100 * pca.explained_variance_ratio_.sum():.0f}% of the embedding variance")
    for name, d in data.items():
        out = dict(d)
        out["contracts"] = {}
        for n, c in d["contracts"].items():
            z = pca.transform(np.array([emb[c["source"]]]))[0]
            out["contracts"][n] = {**c, "features": list(c["features"][:N_BASE]) + [float(a) for a in z]}
        out["embedding"] = {"model": MODELS[args.model], "pca_k": args.k, "pca_fit_on": FIT_ON,
                            "feature_index": [N_BASE, N_BASE + args.k],
                            "explained_variance": float(pca.explained_variance_ratio_.sum())}
        tag = "_emb" if (args.model, args.k) == ("unixcoder", 16) else f"_emb_{args.model}{args.k}"
        path = TR / name.replace("_tools.json", f"{tag}_tools.json")
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"  -> {path.relative_to(ROOT)} ({len(out['contracts'])} contracts, {N_BASE + args.k} features)")


if __name__ == "__main__":
    main()
