"""
rl_tools/label_budget.py

PPO versus the supervised routers at equal *data-collection* cost (revision 2, "why PPO?").

A supervised subset router learns from complete logs: the reply of every analyser on every
training contract, so its training data cost every analyser's tokens on every contract. PPO
learns from the reward of the analysers it chooses to run: if replies are fetched on demand
(and cached), its training only pays for the (contract, analyser) pairs it actually queried.
This script measures that cost and compares the two at the same cost:

  PPO      trained as in the main experiment (same folds, hyper-parameters, lambda); every
           (contract, analyser) pair it runs during training is recorded. At checkpoints
           (CHECKPOINTS steps) it is evaluated on the test fold, with the share of the full
           log's tokens (and pairs) it has queried so far.
  routers  SL-single, SL-subset, SL-subset-28f and best-fixed trained on complete logs of a
           random FRACTIONS share of the training contracts (their tokens = that share of the
           full log), evaluated on the same test fold.

Same grouped 5-fold CV as rl_tools/experiments.py, REPEATS repeats.

Run:  py rl_tools/label_budget.py [--repeats 3] [--jobs 7]
Out:  verify/results/exp/label_budget/results.json
"""

from __future__ import annotations
import argparse, json, random, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

import rl_tools.run as R
from rl_tools import experiments as E

DATA = ROOT / "datasets" / "tool_results" / "agents_live_qwen_tools.json"
OUT = ROOT / "verify" / "results" / "exp" / "label_budget"
CHECKPOINTS = [1000, 2500, 5000, 10000, 20000, 40000]
FRACTIONS = [0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0]
LAM = 0.02


def score_of(te, picks):
    s = [E.safe_outcome(it, sub)[0] for it, sub in zip(te, picks) if it["labels"]]
    return float(np.mean(s))


def tokens_of(te, picks):
    return float(np.mean([sum(it["tok"][i] for i in sub) for it, sub in zip(te, picks)]))


def _job(job):
    import torch
    from stable_baselines3 import PPO
    from stable_baselines3.common.monitor import Monitor
    torch.set_num_threads(1)
    _, tools, items, _ = E.load_items(DATA)
    T = len(tools)
    test = set(job["test_idx"])
    tr = [items[i] for i in range(len(items)) if i not in test]
    te = [items[i] for i in job["test_idx"]]
    fidx = tuple(R.COMPACT)
    X = np.stack([it["x"] for it in tr])
    mu, sd = X.mean(0), X.std(0) + 1e-6
    seed = job["seed"]
    full_tok = float(sum(it["tok"].sum() for it in tr))
    n_pairs = len(tr) * T
    queried = set()

    class LogEnv(E.Env):
        def step(self, a):
            a_ = int(a)
            if a_ < self.T and a_ not in self.used:
                queried.add((self.it["name"], a_))
            return super().step(a)

    tok_of = {(it["name"], i): float(it["tok"][i]) for it in tr for i in range(T)}
    env = Monitor(LogEnv(tr, T, LAM, mu, sd, adaptive=True, seed=seed, feat_idx=fidx))
    model = PPO("MlpPolicy", env, seed=seed, verbose=0, n_steps=512, batch_size=128, ent_coef=0.02,
                gamma=1.0, learning_rate=3e-4, clip_range=0.2, policy_kwargs={"net_arch": [64, 64]})
    ev = E.Env(tr, T, LAM, mu, sd, adaptive=True, feat_idx=fidx)
    ppo, done_steps = [], 0
    for cp in CHECKPOINTS:
        model.learn(cp - done_steps, reset_num_timesteps=False)
        done_steps = cp
        picks = [E.greedy_rollout(model, ev, it) for it in te]
        ppo.append({"steps": cp, "score": score_of(te, picks), "test_tokens": tokens_of(te, picks),
                    "pair_frac": len(queried) / n_pairs,
                    "tok_frac": sum(tok_of[q] for q in queried) / full_tok})
    routers = []
    rng = random.Random(seed)
    for f in FRACTIONS:
        sub = tr if f >= 1 else rng.sample(tr, max(5, round(f * len(tr))))
        row = {"frac": f, "n_train": len(sub), "tok_frac": float(sum(it["tok"].sum() for it in sub)) / full_tok}
        sl = R.supervised_routers(sub, te, LAM, T, fidx, seed)
        sl["best-fixed"] = [E.best_fixed(sub, LAM, T)] * len(te)
        for k, v in sl.items():
            picks = [list(s) for s in v]
            row[k] = {"score": score_of(te, picks), "test_tokens": tokens_of(te, picks)}
        routers.append(row)
    return {"key": job["key"], "ppo": ppo, "routers": routers}


def main():
    from rl_offline.common import utf8_console
    utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=7)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    out_f = OUT / "results.json"
    done = json.loads(out_f.read_text(encoding="utf-8")) if out_f.exists() else {}
    _, tools, items, _ = E.load_items(DATA)
    gids = E.groups(items)
    jobs = [{"key": f"r{rep}f{f}", "seed": 1000 * rep + f, "test_idx": te}
            for rep in range(a.repeats) for f, te in enumerate(E.group_folds(items, gids, 5, rep))]
    jobs = [j for j in jobs if j["key"] not in done]
    print(f"label budget: {len(jobs)} jobs", flush=True)
    t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for fut in as_completed([pool.submit(_job, j) for j in jobs]):
            r = fut.result()
            done[r["key"]] = r
            tmp = out_f.with_suffix(".tmp")
            tmp.write_text(json.dumps(done, indent=1), encoding="utf-8")
            tmp.replace(out_f)
            print(f"  {r['key']} done ({time.time() - t0:.0f}s): PPO@40k {r['ppo'][-1]}", flush=True)


if __name__ == "__main__":
    main()
