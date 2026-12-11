"""
rl_tools/experiments.py

Revision experiments (reviewer/guide feedback). One script trains and evaluates every
analyser-selection method on the same folds and stores, for every contract, the analysers each
method ran, so rl_tools/analyze.py can compute every metric afterwards from the same picks.

Methods per fold
  PPO          sequential, cost-aware coordinator (sees findings so far)          [RL]
  PPO-static   same, but blind to findings (one-shot behaviour)                   [RL ablation]
  DQN          sequential coordinator trained with Deep Q-learning                [RL]
  LinUCB       contextual bandit over candidate sets (nothing, singles, pairs)    [bandit]
  LinTS        linear Thompson sampling over the same arms                        [bandit]
  UCB          non-contextual UCB1 over the same arms                             [bandit]
  cost-greedy  forward selection by marginal utility per unit cost                 [heuristic]
  greedy-cheapest, best-fixed, SL-single, SL-subset, SL-subset-28f, random        [as run.py]

Folds are stratified by source and label and GROUPED by project: the four SolidiFI variants
of the same base contract, and near-duplicate contracts (identifier Jaccard >= 0.8), always
fall in the same fold.

Options for ablations and sensitivity analyses: --tools (keep only some analysers), --cost
(both | minutes | ktokens | norm with --w-time/--w-tok), --lam, --cat-repr (flags | count |
coarse), --features, --lr/--gamma/--clip/--ent, --seeds (repeats), --methods.

--test-data: instead of cross-validation, train on all of --data (minus --exclude-overlap
contracts) once per seed and evaluate on the test dataset (external test set).

Run:  py rl_tools/experiments.py --data datasets/tool_results/agents_live_qwen_tools.json --tag main
Out:  verify/results/exp/<tag>/{meta.json, picks.json, curves.json}  (resumable per fold)
"""

from __future__ import annotations
import argparse, itertools, json, random, re, sys, time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np

import rl_tools.run as R

OUT = ROOT / "verify" / "results" / "exp"
COARSE = {"access_control": 0, "other": 0, "front_running": 0,
          "integer_overflow": 1, "timestamp_dependence": 1, "bad_randomness": 1,
          "reentrancy": 2, "unchecked_low_level_calls": 2, "denial_of_service": 2}
ALL_METHODS = ["PPO", "PPO-static", "DQN", "LinUCB", "LinTS", "UCB", "cost-greedy", "greedy-cheapest",
               "best-fixed", "SL-single", "SL-subset", "SL-subset-28f", "random"]
V3_METHODS = ["PPO-hybrid", "PPO-ens", "PPO-rs"]          # pre-declared variants (verify/results/exp/v3_protocol.md)
SAFE_SILENCE = False                                      # --safe-reward silence: safe contract scores 1 if nothing found


# ── data ──────────────────────────────────────────────────────────────────────

def load_items(path: Path, cost="both", w_time=0.5, w_tok=0.5, keep=None):
    d = json.loads(path.read_text(encoding="utf-8"))
    tools = [t for t in d["tools"] if keep is None or t in keep]
    items = []
    for name, c in d["contracts"].items():
        items.append({"name": name, "labels": frozenset(c["labels"]), "origin": c.get("origin", "smartbugs"),
                      "source": c["source"], "x": np.asarray(c["features"], dtype=np.float32),
                      "found": [frozenset(c["tools"][t]["found"]) for t in tools],
                      "sec": np.asarray([c["tools"][t]["seconds"] for t in tools], dtype=np.float32),
                      "tok": np.asarray([c["tools"][t].get("tokens", 0) for t in tools], dtype=np.float32)})
    sec_ref = float(np.mean([s for it in items for s in it["sec"] if s > 0])) or 1.0
    tok_ref = float(np.mean([k for it in items for k in it["tok"] if k > 0])) or 1.0
    for it in items:
        it["cost"] = {"minutes": it["sec"] / 60.0, "ktokens": it["tok"] / 1000.0,
                      "both": it["sec"] / 60.0 + it["tok"] / 1000.0,
                      "norm": w_time * it["sec"] / sec_ref + w_tok * it["tok"] / tok_ref}[cost]
    return d, tools, items, {"sec_ref": sec_ref, "tok_ref": tok_ref}


def ident_set(src: str) -> set:
    from verify.real_evaluator import strip_comments
    return set(re.findall(r"[A-Za-z_]\w+", strip_comments((ROOT / src).read_text(encoding="utf-8", errors="replace"))))


def groups(items, thr=0.8) -> list:
    """Project/group id per item: SolidiFI base contract index; near-duplicates (Jaccard >= thr) merged."""
    parent = list(range(len(items)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    sets = [ident_set(it["source"]) for it in items]
    by_sf = {}
    for i, it in enumerate(items):
        m = re.match(r"sf_.*_(\d+)$", it["name"])
        if m:
            by_sf.setdefault(m.group(1), []).append(i)
    for idx in by_sf.values():
        for j in idx[1:]:
            parent[find(j)] = find(idx[0])
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = sets[i], sets[j]
            if a and b and len(a & b) / len(a | b) >= thr:
                parent[find(j)] = find(i)
    return [find(i) for i in range(len(items))]


def group_folds(items, gids, k, seed):
    from sklearn.model_selection import StratifiedGroupKFold
    y = [f"{it['origin']}|{min(it['labels']) if it['labels'] else 'none'}" for it in items]
    sgk = StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=seed)
    return [[int(i) for i in te] for _, te in sgk.split(np.zeros(len(items)), y, gids)]


# ── environment with ablation options ─────────────────────────────────────────

def safe_outcome(it, subset):
    found = frozenset().union(*[it["found"][i] for i in subset]) if subset else frozenset()
    if SAFE_SILENCE and not it["labels"]:
        return (0.0 if found else 1.0), 0.0, 0.0, float(sum(it["cost"][i] for i in subset))
    tp = len(found & it["labels"])
    p = tp / len(found) if found else 0.0
    r = tp / len(it["labels"]) if it["labels"] else 0.0
    return 0.6 * r + 0.4 * p, p, r, float(sum(it["cost"][i] for i in subset))


class Env(R.ToolEnv):
    def __init__(self, items, n_tools, lam, mu, sd, adaptive=True, seed=0, feat_idx=None, cat_repr="flags",
                 probs=None, first=None):
        super().__init__(items, n_tools, lam, mu, sd, adaptive, seed, feat_idx)
        self.cat_repr = cat_repr
        self.probs = probs          # episode sampling probabilities over items (PPO-rs: origin-balanced)
        self.first = first          # name -> analyser run before the policy acts (PPO-hybrid)
        n_cat = {"flags": len(R.TYPES), "count": 1, "coarse": 3}[cat_repr]
        from gymnasium import spaces
        self.observation_space = spaces.Box(-10, 10, (len(self.feat_idx) + n_tools + n_cat + 1,), np.float32)

    def obs(self):
        used = np.zeros(self.T, np.float32)
        used[list(self.used)] = 1.0
        f = frozenset().union(*[self.it["found"][i] for i in self.used]) if (self.adaptive and self.used) else frozenset()
        if self.cat_repr == "flags":
            cat = np.asarray([float(t in f) for t in R.TYPES], np.float32)
        elif self.cat_repr == "count":
            cat = np.asarray([len(f) / 3.0], np.float32)
        else:
            cat = np.zeros(3, np.float32)
            for t in f:
                cat[COARSE.get(t, 0)] = 1.0
        x = np.clip((self.it["x"][self.feat_idx] - self.mu) / self.sd, -10, 10)
        return np.concatenate([x, used, cat, [min(self.minutes / 10.0, 1.0)]]).astype(np.float32)

    def reset(self, *, seed=None, options=None, item=None):
        if item is None and self.probs is not None:
            item = self.items[int(self.rng.choice(len(self.items), p=self.probs))]
        _, info = super().reset(seed=seed, options=options, item=item)
        self.cur = safe_outcome(self.it, [])[0]          # 0, or 1 for a safe contract under SAFE_SILENCE
        if self.first is not None:
            a0 = int(self.first[self.it["name"]])
            self.used = [a0]
            self.cur, _, _, self.minutes = safe_outcome(self.it, self.used)
        return self.obs(), info

    def step(self, a):
        a = int(a)
        self.t += 1
        if a == self.T:
            return self.obs(), 0.0, True, False, {}
        if a in self.used:
            return self.obs(), -self.REPEAT_PENALTY, False, self.t >= 2 * self.T, {}
        self.used.append(a)
        s, _, _, m = safe_outcome(self.it, self.used)
        r = (s - self.cur) - self.lam * float(self.it["cost"][a])
        self.cur, self.minutes = s, m
        return self.obs(), float(r), len(self.used) == self.T, False, {}


def greedy_rollout(model, env, it, dqn=False):
    import torch
    obs, _ = env.reset(item=it)
    for _ in range(env.T + 1):
        with torch.no_grad():
            o, _ = model.policy.obs_to_tensor(obs)
            if dqn:
                v = model.policy.q_net(o)[0].cpu().numpy().astype(float)
            else:
                v = model.policy.get_distribution(o).distribution.probs[0].cpu().numpy().astype(float)
        v[list(env.used)] = -np.inf
        obs, _, done, trunc, _ = env.step(int(np.argmax(v)))
        if done or trunc:
            break
    return list(env.used)


def ensemble_rollout(models, env, it):
    """PPO-ens: average the masked action probabilities of several policies at every step."""
    import torch
    obs, _ = env.reset(item=it)
    for _ in range(env.T + 1):
        ps = []
        with torch.no_grad():
            for model in models:
                o, _ = model.policy.obs_to_tensor(obs)
                ps.append(model.policy.get_distribution(o).distribution.probs[0].cpu().numpy().astype(float))
        v = np.mean(ps, 0)
        v[list(env.used)] = -np.inf
        obs, _, done, trunc, _ = env.step(int(np.argmax(v)))
        if done or trunc:
            break
    return list(env.used)


def first_router(tr, te, lam, T, fidx, seed):
    """PPO-hybrid: random-forest router for the first analyser (label: best single analyser by utility, as
    SL-single). Training contracts get out-of-fold predictions (inner 5-fold), test contracts the prediction
    of the router fitted on the whole training fold."""
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import KFold
    X = np.stack([it["x"][list(fidx)] for it in tr])
    Xt = np.stack([it["x"][list(fidx)] for it in te])
    y = np.array([max(range(T), key=lambda j: utility(it, (j,), lam)) for it in tr])
    mk = lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=seed)
    oof = np.empty(len(tr), dtype=int)
    for a_, b_ in KFold(5, shuffle=True, random_state=seed).split(X):
        oof[b_] = mk().fit(X[a_], y[a_]).predict(X[b_])
    first = {it["name"]: int(k) for it, k in zip(tr, oof)}
    first.update({it["name"]: int(k) for it, k in zip(te, mk().fit(X, y).predict(Xt))})
    return first


def balanced_probs(tr):
    """PPO-rs: every contract origin equally frequent among training episodes."""
    from collections import Counter
    c = Counter(it["origin"] for it in tr)
    w = np.array([1.0 / c[it["origin"]] for it in tr])
    return w / w.sum()


# ── non-RL selectors ──────────────────────────────────────────────────────────

def utility(it, s, lam):
    o = safe_outcome(it, s)
    return o[0] - lam * o[3]


def candidates(T):
    return [()] + [(i,) for i in range(T)] + list(itertools.combinations(range(T), 2))


def bandits(tr, te, lam, T, fidx, seed, epochs=5, alpha=1.0, v=0.5):
    cands = candidates(T)
    X = np.stack([it["x"][list(fidx)] for it in tr])
    mu, sd = X.mean(0), X.std(0) + 1e-6
    ctx = lambda it: np.append(np.clip((it["x"][list(fidx)] - mu) / sd, -5, 5), 1.0)
    U = np.array([[utility(it, c, lam) for c in cands] for it in tr])
    d, K = len(ctx(tr[0])), len(cands)
    rng = np.random.default_rng(seed)
    out = {}
    for name in ("LinUCB", "LinTS"):
        A = np.stack([np.eye(d)] * K)
        b = np.zeros((K, d))
        for _ in range(epochs):
            for i in rng.permutation(len(tr)):
                x = ctx(tr[i])
                Ainv = np.linalg.inv(A)
                th = np.einsum("kij,kj->ki", Ainv, b)
                if name == "LinUCB":
                    sc = th @ x + alpha * np.sqrt(np.einsum("i,kij,j->k", x, Ainv, x))
                else:                                   # sample every arm's weights at once
                    L = np.linalg.cholesky(Ainv)
                    z = rng.standard_normal((K, d))
                    sc = (th + v * np.einsum("kij,kj->ki", L, z)) @ x
                a = int(np.argmax(sc))
                A[a] += np.outer(x, x)
                b[a] += U[i, a] * x
        th = np.einsum("kij,kj->ki", np.linalg.inv(A), b)
        out[name] = [cands[int(np.argmax(th @ ctx(it)))] for it in te]
    # UCB1, no context
    n, s = np.zeros(K), np.zeros(K)
    t = 0
    for _ in range(epochs):
        for i in rng.permutation(len(tr)):
            t += 1
            sc = np.where(n > 0, s / np.maximum(n, 1) + np.sqrt(2 * np.log(t) / np.maximum(n, 1)), np.inf)
            a = int(np.argmax(sc))
            n[a] += 1
            s[a] += U[i, a]
    best = cands[int(np.argmax(np.where(n > 0, s / np.maximum(n, 1), -np.inf)))]
    out["UCB"] = [best for _ in te]
    return out


def cost_greedy(tr, lam, T):
    """Forward selection: add the analyser with the largest marginal training utility per unit of
    mean cost, while the marginal utility is positive."""
    S = []
    base = np.mean([utility(it, S, lam) for it in tr])
    mean_cost = np.array([np.mean([it["cost"][i] for it in tr]) for i in range(T)]) + 1e-3
    while True:
        gains = {i: np.mean([utility(it, S + [i], lam) for it in tr]) - base for i in range(T) if i not in S}
        if not gains or max(gains.values()) <= 0:
            return tuple(S)
        i = max((g / mean_cost[i], i) for i, g in gains.items() if g > 0)[1]
        S.append(i)
        base += gains[i]


def best_fixed(tr, lam, T):
    if T <= 13:
        subs = R.all_subsets(T)
    else:
        subs = candidates(T)
    return max(subs, key=lambda s: np.mean([utility(it, s, lam) for it in tr]))


# ── one training job (a fold, or a seed for --test-data) ─────────────────────

def _job(job: dict) -> dict:
    import torch
    from stable_baselines3 import PPO, DQN
    from stable_baselines3.common.callbacks import BaseCallback
    from stable_baselines3.common.monitor import Monitor
    torch.set_num_threads(1)
    a = job["args"]
    global SAFE_SILENCE
    SAFE_SILENCE = a.get("safe_reward") == "silence"
    if SAFE_SILENCE:                                    # supervised routers score with rl_tools.run.outcome
        R.outcome = safe_outcome
    _, tools, items, _ = load_items(Path(a["data"]), a["cost"], a["w_time"], a["w_tok"], a["keep"])
    T = len(tools)
    extra = []
    if a.get("extra_train"):
        _, tools_x, extra, _ = load_items(Path(a["extra_train"]), a["cost"], a["w_time"], a["w_tok"], a["keep"])
        assert tools_x == tools, "extra training data must have the same analysers in the same order"
    if a.get("test_data"):
        _, _, test_items, _ = load_items(Path(a["test_data"]), a["cost"], a["w_time"], a["w_tok"], a["keep"])
        tr = [it for it in items if it["name"] not in set(a["exclude"])]
        te_idx = list(range(len(test_items)))
        te = test_items
    else:
        test = set(job["test_idx"])
        tr = [items[i] for i in range(len(items)) if i not in test]
        te_idx = job["test_idx"]
        te = [items[i] for i in te_idx]
    tr = tr + extra                                     # --extra-train: added to every training set, never tested
    D = len(items[0]["x"])
    fidx = {"compact": tuple(R.COMPACT), "all": tuple(range(D)), "compact+emb": tuple(R.COMPACT) + tuple(range(28, D)),
            "emb": tuple(range(28, D))}[a["features"]]
    X = np.stack([it["x"] for it in tr])
    mu, sd = X.mean(0), X.std(0) + 1e-6
    lam, seed = a["lam"], job["seed"]
    picks, curves = {}, {}

    class Curve(BaseCallback):
        def __init__(self):
            super().__init__()
            self.rows = []

        def _on_step(self):
            return True

        def _on_rollout_end(self):
            if self.rows and self.num_timesteps - self.rows[-1]["t"] < 500:   # DQN: one row per ~500 steps
                return
            v = dict(self.model.logger.name_to_value)
            ep = [e["r"] for e in self.model.ep_info_buffer] if self.model.ep_info_buffer else []
            self.rows.append({"t": int(self.num_timesteps), "ep_reward": float(np.mean(ep)) if ep else None,
                              "entropy": -float(v["train/entropy_loss"]) if "train/entropy_loss" in v else None,
                              "kl": float(v.get("train/approx_kl", np.nan)) if "train/approx_kl" in v else None,
                              "clip_frac": float(v["train/clip_fraction"]) if "train/clip_fraction" in v else None,
                              "value_loss": float(v["train/value_loss"]) if "train/value_loss" in v else None})

    for m in a["methods"]:
        if m in ("PPO", "PPO-static"):
            env = Monitor(Env(tr, T, lam, mu, sd, adaptive=(m == "PPO"), seed=seed, feat_idx=fidx, cat_repr=a["cat_repr"]))
            model = PPO("MlpPolicy", env, seed=seed, verbose=0, n_steps=512, batch_size=128, ent_coef=a["ent"],
                        gamma=a["gamma"], learning_rate=a["lr"], clip_range=a["clip"],
                        policy_kwargs={"net_arch": [64, 64]})
            cb = Curve()
            model.learn(a["steps"], callback=cb)
            if m == "PPO":
                curves[m] = cb.rows
            ev = Env(tr, T, lam, mu, sd, adaptive=(m == "PPO"), feat_idx=fidx, cat_repr=a["cat_repr"])
            picks[m] = [greedy_rollout(model, ev, it) for it in te]
        elif m in ("PPO-hybrid", "PPO-rs", "PPO-ens"):
            kw = {}
            if m == "PPO-hybrid":
                kw["first"] = first_router(tr, te, lam, T, fidx, seed)
            if m == "PPO-rs":
                kw["probs"] = balanced_probs(tr)
            models = []
            for k in range(5 if m == "PPO-ens" else 1):
                env = Monitor(Env(tr, T, lam, mu, sd, adaptive=True, seed=seed + 100_000 * k, feat_idx=fidx,
                                  cat_repr=a["cat_repr"], **kw))
                model = PPO("MlpPolicy", env, seed=seed + 100_000 * k, verbose=0, n_steps=512, batch_size=128,
                            ent_coef=a["ent"], gamma=a["gamma"], learning_rate=a["lr"], clip_range=a["clip"],
                            policy_kwargs={"net_arch": [64, 64]})
                model.learn(a["steps"])
                models.append(model)
            ev = Env(tr, T, lam, mu, sd, adaptive=True, feat_idx=fidx, cat_repr=a["cat_repr"],
                     first=kw.get("first"))
            picks[m] = [ensemble_rollout(models, ev, it) if m == "PPO-ens" else greedy_rollout(models[0], ev, it)
                        for it in te]
        elif m == "DQN":
            env = Monitor(Env(tr, T, lam, mu, sd, adaptive=True, seed=seed, feat_idx=fidx, cat_repr=a["cat_repr"]))
            model = DQN("MlpPolicy", env, seed=seed, verbose=0, learning_rate=1e-3, buffer_size=50_000,
                        learning_starts=1000, batch_size=64, gamma=0.99, train_freq=4, target_update_interval=500,
                        exploration_fraction=0.4, exploration_final_eps=0.05, policy_kwargs={"net_arch": [64, 64]})
            cb = Curve()
            model.learn(a["steps"], callback=cb)
            curves[m] = cb.rows
            ev = Env(tr, T, lam, mu, sd, adaptive=True, feat_idx=fidx, cat_repr=a["cat_repr"])
            picks[m] = [greedy_rollout(model, ev, it, dqn=True) for it in te]
    if {"LinUCB", "LinTS", "UCB"} & set(a["methods"]):
        for k, v in bandits(tr, te, lam, T, fidx, seed).items():
            if k in a["methods"]:
                picks[k] = [list(s) for s in v]
    if "cost-greedy" in a["methods"]:
        s = cost_greedy(tr, lam, T)
        picks["cost-greedy"] = [list(s) for _ in te]
    if "greedy-cheapest" in a["methods"]:
        s = R.greedy_cheapest(tr, lam, T) if a["cost"] == "both" else cost_greedy(tr, lam, T)
        picks["greedy-cheapest"] = [list(s) for _ in te]
    if "best-fixed" in a["methods"]:
        s = best_fixed(tr, lam, T)
        picks["best-fixed"] = [list(s) for _ in te]
    if {"SL-single", "SL-subset", "SL-subset-28f"} & set(a["methods"]):
        sl = R.supervised_routers(tr, te, lam, T, fidx, seed)
        for k, v in sl.items():
            if k in a["methods"]:
                picks[k] = [list(s) for s in v]
    if "random" in a["methods"]:
        rng = random.Random(seed)
        picks["random"] = [rng.sample(range(T), rng.randint(1, T)) for _ in te]
    return {"key": job["key"], "test_idx": te_idx, "picks": {m: [[int(x) for x in s] for s in v] for m, v in picks.items()},
            "curves": curves}


def main():
    from rl_offline.common import utf8_console
    utf8_console()
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--test-data", default=None)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--features", default="compact", choices=("compact", "all", "compact+emb", "emb"))
    ap.add_argument("--tools", default=None, help="comma-separated analysers to keep, or a preset: "
                    "no-slither | gptoss-only | qwen-only")
    ap.add_argument("--cost", default="both", choices=("both", "minutes", "ktokens", "norm"))
    ap.add_argument("--w-time", type=float, default=0.5)
    ap.add_argument("--w-tok", type=float, default=0.5)
    ap.add_argument("--lam", type=float, default=0.02)
    ap.add_argument("--cat-repr", default="flags", choices=("flags", "count", "coarse"))
    ap.add_argument("--methods", default=",".join(ALL_METHODS))
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seeds", type=int, default=5, help="repeats of grouped CV (each with its own seeds)")
    ap.add_argument("--steps", type=int, default=40_000)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--gamma", type=float, default=1.0)
    ap.add_argument("--clip", type=float, default=0.2)
    ap.add_argument("--ent", type=float, default=0.02)
    ap.add_argument("--exclude-overlap", action="store_true",
                    help="with --test-data: leave out training contracts that overlap the test set")
    ap.add_argument("--extra-train", default=None, help="dataset added to every training set (never tested)")
    ap.add_argument("--safe-reward", default=None, choices=(None, "silence"))
    ap.add_argument("--jobs", type=int, default=7)
    args = ap.parse_args()

    data = ROOT / args.data
    full = json.loads(data.read_text(encoding="utf-8"))
    keep = None
    if args.tools:
        t = full["tools"]
        keep = {"no-slither": [x for x in t if x != "slither"],
                "gptoss-only": [x for x in t if x.startswith("spec_") or x in ("llm_ba", "llm_ba_med", "llm_ba_dasp")],
                "qwen-only": [x for x in t if x.startswith("llm_qwen")]}.get(args.tools, args.tools.split(","))
    _, tools, items, refs = load_items(data, args.cost, args.w_time, args.w_tok, keep)
    out = OUT / args.tag
    out.mkdir(parents=True, exist_ok=True)
    cfg = {k: v for k, v in vars(args).items() if k != "jobs"}
    cfg.update({"tools_used": tools, "n": len(items), "cost_refs": refs, "env": "v3-grouped"})
    meta_f, picks_f, curves_f = out / "meta.json", out / "picks.json", out / "curves.json"
    if meta_f.exists():
        old = json.loads(meta_f.read_text(encoding="utf-8"))
        if {k: old.get(k) for k in cfg} != cfg:
            raise SystemExit(f"{out} holds another configuration; use a new --tag")
    meta_f.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    done = json.loads(picks_f.read_text(encoding="utf-8")) if picks_f.exists() else {}
    curves = json.loads(curves_f.read_text(encoding="utf-8")) if curves_f.exists() else {}

    a = {"data": str(data), "test_data": str(ROOT / args.test_data) if args.test_data else None,
         "cost": args.cost, "w_time": args.w_time, "w_tok": args.w_tok, "keep": keep, "lam": args.lam,
         "cat_repr": args.cat_repr, "methods": args.methods.split(","), "steps": args.steps, "lr": args.lr,
         "gamma": args.gamma, "clip": args.clip, "ent": args.ent, "features": args.features, "exclude": [],
         "extra_train": str(ROOT / args.extra_train) if args.extra_train else None, "safe_reward": args.safe_reward}
    jobs = []
    if args.test_data:
        if args.exclude_overlap:
            from rl_tools.paper_eval import overlap
            test = json.loads((ROOT / args.test_data).read_text(encoding="utf-8"))["contracts"]
            a["exclude"] = sorted(overlap(full["contracts"], test))
        for s in range(args.seeds):
            jobs.append({"key": f"seed{s}", "seed": s, "test_idx": None, "args": a})
    else:
        gids = groups(items)
        (out / "groups.json").write_text(json.dumps({it["name"]: int(g) for it, g in zip(items, gids)}), encoding="utf-8")
        for rep in range(args.seeds):
            for f, te in enumerate(group_folds(items, gids, args.folds, rep)):
                jobs.append({"key": f"r{rep}f{f}", "seed": 1000 * rep + f, "test_idx": te, "args": a})
    jobs = [j for j in jobs if j["key"] not in done]
    print(f"[{args.tag}] {len(items)} contracts x {len(tools)} analysers; {len(jobs)} jobs to run", flush=True)
    t0 = time.time()
    from concurrent.futures import ProcessPoolExecutor, as_completed
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futs = [pool.submit(_job, j) for j in jobs]
        for fut in as_completed(futs):
            r = fut.result()
            done[r["key"]] = {"test_idx": r["test_idx"], "picks": r["picks"]}
            curves[r["key"]] = r["curves"]
            for f_, obj in ((picks_f, done), (curves_f, curves)):
                tmp = f_.with_suffix(".tmp")
                tmp.write_text(json.dumps(obj), encoding="utf-8")
                for attempt in range(30):          # Windows: a reader or OneDrive sync can lock the file briefly
                    try:
                        tmp.replace(f_)
                        break
                    except PermissionError:
                        if attempt == 29:
                            raise
                        time.sleep(1)
            print(f"  {r['key']} done ({time.time() - t0:.0f}s)", flush=True)
    print(f"[{args.tag}] finished: {len(done)} jobs -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
