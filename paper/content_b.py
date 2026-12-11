"""Proposed methodology, mathematical formulation and case implementation (revised)."""

REPO = "https://github.com/aniskabachar/LLMSmartAuditTool"


def methodology(P, FIG):
    P.heading("3. Proposed Methodology")
    P.para("The proposed system places a learned coordinator in front of a hybrid pool of analysers (Figure 1). "
           "The pool contains one static analyser, Slither, which runs locally, uses no tokens and returns rule "
           "matches with their code locations, and twelve LLM agents, which read the comment-free source and "
           "return categories, locations and explanations in a common JSON format. The LLM agents come from two "
           "model families: nine are the base framework's own agents on gpt-oss-120b (six TA specialists and three "
           "BA variants) and three are BA-style agents on Qwen 3.8 27B. Nothing else in the pool is static: the "
           "word hybrid refers to this mix of one rule-based tool and many LLM agents.")
    P.para("For each contract the coordinator first removes comments, because benchmark files often name the bug "
           "in a comment, and computes a description of the contract: four structural features and, in the "
           "embedding variant, K principal components of a code embedding. It then works in a loop. At each step it "
           "looks at the contract description, the analysers already run, the vulnerability categories found so "
           "far and the cost already spent, and either runs one more analyser or stops. Findings of every analyser "
           "are mapped to a common set of nine categories and merged. When the coordinator stops, the merged "
           "findings, each with its category, function location and explanation, form the audit report. The report "
           "is meant for a human auditor, who confirms or rejects each finding.")
    P.para("Training does not call any model. Every analyser was run once on every contract and its reply, run "
           "time and token count were stored. A replay environment answers the coordinator's choices from these "
           "stored replies, so a policy can be trained for tens of thousands of steps at no cost, and every "
           "baseline is scored on exactly the same replies. The same trained policy is used live by the audit "
           "tool, which calls Slither locally and the LLM agents through the inference service; live and replayed "
           "results are reported separately (Section 6.9).")
    P.figure(FIG / "fig1_framework.png", "Proposed framework: audit-time coordination loop over a hybrid pool of "
             "Slither and LLM agents, and offline training on stored replies", width=6.3)
    P.para("Evaluation has two stages. Stage 1 asks whether the report names the labelled vulnerability category "
           "of the contract; this is the measure used by the base framework and by most benchmarks. Stage 2 asks "
           "whether a finding of the right category points to the function that contains the bug, using "
           "function-level labels built from the benchmark files (Section 5.3). Stage 2 is stricter, because a "
           "correct category reported for the wrong function counts as a hit in stage 1 but not in stage 2.")
    P.para("**Algorithm:**")
    P.steps([
        "Step 1: Collect labelled contracts from SmartBugs curated, SolidiFI and the base paper's benchmark; strip "
        "comments, neutralise bug-type names in identifiers, and group contracts by project.",
        "Step 2: Run each analyser once on each contract: Slither locally; six TA specialists, three BA agents and "
        "three Qwen agents through the inference API. Store reply, time and tokens.",
        "Step 3: Map every finding to one of nine categories and to the contract functions it names; score "
        "categories (stage 1) and category-function pairs (stage 2) against the labels.",
        "Step 4: Describe each contract by four structural features and, optionally, K principal components of a "
        "UniXcoder or CodeBERT embedding fitted on training contracts only.",
        "Step 5: Build the replay environment: state, actions (run an analyser or STOP), reward equal to the gain "
        "in score minus λ times the cost.",
        "Step 6: Train the PPO coordinator and every baseline on the training folds of a project-grouped, "
        "stratified five-fold split, repeated with five seeds.",
        "Step 7: Evaluate every method on the held-out folds; compute category and location metrics, cost per "
        "correct detection, project-clustered bootstrap intervals, two-sided paired tests, effect sizes and Holm "
        "correction.",
        "Step 8: Retrain without contracts that overlap the base paper's benchmark, evaluate on that benchmark, "
        "and audit unseen real-bug contracts live.",
    ])


def formulation(P, EQ):
    P.heading("4. Mathematical Formulation")
    P.para("This section defines the scoring of an audit, the cost, the decision process solved by the "
           "coordinator, the learning algorithm, the contract representation, the baselines, the evaluation "
           "metrics and the statistics used to compare methods. Symbols are defined where they first appear.")
    P.para("**4.1 Detection score:** Let *L* be the set of vulnerability categories labelled for a contract and *F* "
           "the set of categories reported by an audit. Precision *P* and recall *R* are computed on categories, "
           "Equation (1), and combined into the detection score *s* of Equation (2). The larger weight on recall "
           "reflects that a missed vulnerability costs more than a false alarm; the same score is used for every "
           "method in the study.")
    P.equation(EQ / "eq1.png", 1)
    P.equation(EQ / "eq2.png", 2)
    P.para("**4.2 Cost and utility:** Running analyser *i* takes *t*_{i} seconds and *k*_{i} LLM tokens. The main "
           "cost, Equation (3), counts one minute and one thousand tokens as one unit each; Slither, which uses no "
           "tokens and runs in seconds, is almost free. Because minutes and tokens have different scales, a "
           "normalised cost is also used, Equation (4): each term is divided by its mean over all analyser runs "
           "of the training data (*t̄* and *k̄*), and the weights *w*_{t} and *w*_{k} set the relative importance "
           "of latency and tokens. An LLM call of average length and duration then costs about one unit whatever "
           "the weights, and the weight sensitivity analysis of Section 6.5 varies *w*_{t} from 0 to 1. The "
           "utility of running a set *S* of analysers is the score of their merged findings minus λ times their "
           "total cost, Equation (5), where λ is the price of one cost unit in score points (λ = 0.02 for the main "
           "cost and 0.05 for the normalised cost unless stated otherwise).")
    P.equation(EQ / "eq3.png", 3)
    P.equation(EQ / "eq4.png", 4)
    P.equation(EQ / "eq5.png", 5)
    P.para("**4.3 Sequential decision process:** An audit is one episode. The state at step *t*, Equation (6), "
           "joins the standardised contract features *x̃* (mean *μ* and standard deviation *σ* from the training "
           "fold, clipped to ±10), a binary vector **u**_{t} marking the analysers already run, a binary vector "
           "**f**_{t} of the nine categories found so far, and the cost *C*_{t} spent so far, scaled and capped at "
           "one. There are *A* + 1 actions: run one of the *A* analysers, or STOP. The reward of running analyser "
           "*a*_{t} is the change in score minus its priced cost, Equation (7), where *F*_{t} is the union of "
           "findings after step *t*. Choosing an analyser that was already run gives a penalty of 0.01 and changes "
           "nothing; at evaluation such choices are masked. With no discounting (γ = 1) the rewards telescope, so "
           "the return of an episode equals the utility of the analysers chosen, Equation (8). Maximising expected "
           "return is therefore the same as maximising expected utility.")
    P.equation(EQ / "eq6.png", 6)
    P.equation(EQ / "eq7.png", 7)
    P.equation(EQ / "eq8.png", 8)
    P.para("**4.4 Proximal Policy Optimization:** The coordinator is a stochastic policy π_{θ} with parameters θ, "
           "trained with PPO (Schulman et al., 2017). With the probability ratio ρ_{t} of Equation (9), PPO "
           "maximises the clipped surrogate of Equation (10), which prevents a single update from moving the "
           "policy too far; ε is the clip range and *Â*_{t} the advantage estimate. Advantages are estimated with "
           "generalised advantage estimation, Equation (11), from the value function *V* and the temporal "
           "difference δ_{t} (Schulman et al., 2016). The full objective, Equation (12), adds a value loss with "
           "weight *c*_{1} = 0.5 and an entropy bonus ℋ with weight *c*_{2} = 0.02 that keeps exploration alive. "
           "Defaults are γ = 1, λ_{GAE} = 0.95 and ε = 0.2; Section 6.6 varies the learning rate, γ and ε.")
    P.equation(EQ / "eq9.png", 9)
    P.equation(EQ / "eq10.png", 10)
    P.equation(EQ / "eq11.png", 11)
    P.equation(EQ / "eq12.png", 12)
    P.para("**4.5 Contract representation:** The base framework's feature extractor gives 28 values per contract, "
           "such as lines of code, number of functions and external calls, use of delegatecall or assembly, and "
           "cyclomatic complexity. Early experiments showed that the policy overfits all 28 on a few hundred "
           "contracts, so four compact features are used: lines of code, external calls, whether the contract "
           "handles ether, and cyclomatic complexity. To give the coordinator a richer view, each contract is also "
           "embedded with a pre-trained code encoder, UniXcoder (Guo et al., 2022) or CodeBERT (Feng et al., 2020). "
           "The comment-free source is split into *W* windows of up to 510 tokens; the *n*_{w} hidden states "
           "**h**_{w,j} of each window are averaged, the window vectors are averaged, and the result is normalised "
           "to unit length, Equation (13). Principal component analysis (Jolliffe and Cadima, 2016), fitted on "
           "the training contracts only, keeps *K* components, Equation (14), where **ē** is the training mean "
           "and *W*_{K} holds the first *K* principal directions; *K* = 16 is the default and 8, 32 and 64 are "
           "compared in Section 6.7.")
    P.equation(EQ / "eq13.png", 13)
    P.equation(EQ / "eq14.png", 14)
    P.para("**4.6 Baselines:** Every baseline is trained on the same folds and scored on the same replies. The "
           "bandit baselines choose one candidate set *S* from the family 𝒞 that contains the empty set, every "
           "single analyser and every pair (92 arms for 13 analysers), and learn from the utility of the chosen "
           "set. LinUCB (Li et al., 2010; Chu et al., 2011) keeps for each arm a ridge-regression estimate "
           "θ̂_{S} from the matrix *A*_{S} and vector *b*_{S} of the contexts it has seen, and picks the arm with "
           "the highest upper confidence bound, Equation (15), with α = 1. Linear Thompson sampling (Agrawal and "
           "Goyal, 2013) samples the weights from a Gaussian around θ̂_{S} with scale *v* = 0.5 and picks the best "
           "sample, Equation (16). UCB1 (Auer et al., 2002) ignores the context and learns one best arm. Each bandit "
           "makes five passes over the training contracts in random order and is then applied greedily to the test "
           "contracts. The Deep Q-Network (Mnih et al., 2015) learns action values *Q*_{φ} on the same "
           "sequential environment as PPO, with the target of Equation (17) computed by a periodically copied "
           "network *Q*_{φ̄}, a replay buffer and ε-greedy exploration. Cost-sensitive greedy selection adds, on "
           "the training folds, the analyser with the largest gain in mean utility per unit of mean cost *c̄*_{i} "
           "while the gain is positive, Equation (18), and runs the resulting set on every test contract.")
    P.equation(EQ / "eq15.png", 15)
    P.equation(EQ / "eq16.png", 16)
    P.equation(EQ / "eq17.png", 17)
    P.equation(EQ / "eq18.png", 18)
    P.para("Three supervised routers based on random forests (Breiman, 2001) test whether a sequential policy is "
           "needed at all. SL-single classifies each contract into its best single analyser by utility. SL-subset "
           "regresses the utility of every candidate set in 𝒞 with *B* trees *T*_{b} and runs the set with the "
           "highest prediction, Equation (19); SL-subset-28f is the same router given all 28 features (and the "
           "embedding components, when present). These routers and the bandits decide once, before any finding "
           "is seen, whereas the coordinator can react to findings; PPO-static is the coordinator with the "
           "category vector **f**_{t} removed from its state. The best fixed set is the subset with the highest "
           "mean training utility, found by exhaustive search over all 8,192 subsets. The oracle picks, for each "
           "test contract separately, the subset with the highest utility, Equation (20); it cannot be achieved "
           "in practice but bounds what any selector could reach with these analysers, and *G* is the share of "
           "the oracle's gain over the best fixed set that a method captures.")
    P.equation(EQ / "eq19.png", 19)
    P.equation(EQ / "eq20.png", 20)
    P.para("**4.7 Evaluation metrics:** In stage 1 each contract contributes nine binary decisions, one per "
           "category, counted as true or false positives and negatives (*TP*, *FP*, *TN*, *FN*) and summed over "
           "contracts (micro-averaging). Besides precision and recall, Equation (21) gives the F_{β} measure "
           "(β = 1 for F1, β = 2 for F2, which weights recall more), the false positive rate and the false "
           "negative rate, and Equation (22) the Matthews correlation coefficient, which stays informative when "
           "positives are rare. In stage 2, the labelled pairs *G* of category and function are compared with the "
           "pairs *Ĝ* reported by the analysers that were run, Equation (23); a finding whose location names no "
           "function of the contract counts as reported but wrong. Cost is reported as LLM tokens, latency (the "
           "sum of the analysers' run times, as in a sequential audit) and, for efficiency, tokens κ and seconds τ "
           "per correctly detected vulnerability, Equation (24), where *k*_{n}(*S*_{n}) and *t*_{n}(*S*_{n}) are "
           "the tokens and seconds spent on contract *n*. Monetary cost was zero on the free tier; Section 6.9 "
           "converts tokens into cost at any list price.")
    P.equation(EQ / "eq21.png", 21)
    P.equation(EQ / "eq22.png", 22)
    P.equation(EQ / "eq23.png", 23)
    P.equation(EQ / "eq24.png", 24)
    P.para("**4.8 Statistics:** Contracts of one project are not independent: SolidiFI injects different bugs into "
           "the same base contract, and some benchmark files are near-copies of each other. Confidence intervals "
           "are therefore computed with a cluster bootstrap that resamples whole projects, with *B* = 2,000 "
           "resamples (Field and Welsh, 2007; Efron and Tibshirani, 1993). Two methods are compared on the "
           "per-contract difference *d*_{n} in detection score, averaged over seeds. The two-sided *p*-value, "
           "Equation (25), is twice the smaller share of resampled mean differences *d̄*^{(b)} on either side of "
           "zero, and the effect size is Cohen's *d*_{z}, the mean difference divided by its standard deviation "
           "*s*_{d} (Cohen, 1988); values near 0.2, 0.5 and 0.8 are conventionally called small, medium and large. "
           "Because each results table makes *m* comparisons with PPO, the *p*-values are adjusted with Holm's "
           "step-down procedure, Equation (26), where *p*_{(1)} ≤ … ≤ *p*_{(m)} are the ordered values (Holm, "
           "1979). Variation between training runs is reported as the standard deviation over the five seeds.")
    P.equation(EQ / "eq25.png", 25)
    P.equation(EQ / "eq26.png", 26)


def implementation(P):
    P.heading("5. Case Implementation")
    P.para("The coordinator was built on the open-source code of LLM-SmartAudit and kept the base framework's "
           "prompts unchanged, so that its TA and BA modes could be reproduced exactly. Because the original study "
           "used commercial models (gpt-3.5-turbo and gpt-4o), both modes were re-run here on open-weight models "
           "served by Groq's free tier: gpt-oss-120b (OpenAI, 2025) for the base agents and Qwen 3.8 27B, a member "
           "of the Qwen3 family (Yang et al., 2025), as a second model family. The whole study was carried out "
           "without paid services.")
    P.heading("5.1 Datasets", 2)
    P.para("Six contract sets were used (Table 4). SmartBugs curated provides 69 real contracts with labelled "
           "vulnerabilities (Durieux et al., 2020). SolidiFI provides contracts with injected bugs; 50 contracts "
           "were taken for each of four bug types (integer overflow, reentrancy, timestamp dependence and "
           "unhandled exceptions), so that the set of available tool outputs cannot reveal the label (Ghaleb and "
           "Pattabiraman, 2020). Together they form the 269-contract development set. Because SolidiFI injects "
           "bugs of each type into the same base contracts, the 200 SolidiFI files come from a much smaller number "
           "of projects; grouping them with near-duplicate files (identifier-set Jaccard similarity of at least "
           "0.8) gives 95 project groups. A real-bug set of 165 contracts combines further SmartBugs curated "
           "contracts with the contracts of the base paper's labelled dataset; the 96 of these not among the 269 "
           "serve as an unseen live test. The union set (365 contracts, 156 groups) merges the development set "
           "with the 96, so that real bugs appear in every training fold. Finally, the base paper's own benchmark "
           "was rebuilt from its repository: the labelled dataset of 112 contracts (102 vulnerable, about ten per "
           "type, and ten without known bugs) and its 13 CVE contracts, whose categories were taken from the "
           "official CVE descriptions.")
    P.table(["Set", "Contracts (groups)", "Source and labels", "Used for"],
            [["Development set", "269 (95)", "69 SmartBugs curated + 200 SolidiFI (4 types × 50)",
              "Cross-validation of all methods, ablations, sensitivity"],
             ["Real-bug set", "165", "87 SmartBugs curated + 78 from the base paper's labelled set",
              "Source of the unseen live test"],
             ["Unseen live test", "96", "Real-bug set minus the development set", "Live end-to-end audits"],
             ["Union set", "365 (156)", "Development set + unseen live test",
              "Model-family selection, embedding comparison"],
             ["Base paper labelled", "112", "102 vulnerable (10 types) + 10 safe", "External test"],
             ["Base paper CVE", "13", "CVE contracts; category from CVE text", "External test"]],
            [1.35, 0.95, 2.4, 1.57], "Contract sets used in this study", size=10,
            align=["l", "c", "l", "l"])
    P.para("The base paper also describes 96 Code4rena files and 102 real-world projects (about 6,450 files). "
           "Their bugs are listed per audit contest rather than per file, most of them are functional bugs outside "
           "the ten labelled types, and the base study judged them by hand; they cannot be scored automatically "
           "per contract and were not used. A larger independent real-world collection could not be labelled and "
           "audited with all thirteen analysers within the free-tier budget of this study. The evaluation is "
           "therefore a controlled one: all methods see the same analysers, replies and labels, which makes the "
           "comparison between coordination methods exact, but the absolute scores describe these benchmarks "
           "rather than contracts in general.")

    P.heading("5.2 Analysers and agents", 2)
    P.para("Thirteen analysers form the pool (Table 5). Slither 0.11.6 runs locally with the compiler version "
           "chosen from the contract's pragma; contracts that fail to compile count as analysed with no findings, "
           "which is what a user would receive. Its detector names are mapped to categories with the SmartBugs "
           "mapping. The six TA specialists are the round-one prompts of the base TA mode; each covers a batch of "
           "scenarios, led respectively by integer overflow (with reentrancy, unchecked calls, transaction order, "
           "timestamp, randomness and tx.origin), unprotected selfdestruct, uninitialised return values, "
           "centralisation risk, signature verification, and denial of service. The three BA agents use the base "
           "BA prompt with low reasoning effort, with medium reasoning effort, and with short definitions of the "
           "DASP categories added (NCC Group, 2018). The three Qwen agents repeat the BA and DASP prompts with "
           "thinking off and on. Findings of tx.origin misuse and unprotected selfdestruct are counted as access "
           "control, as in the SmartBugs taxonomy.")
    P.table(["Analyser", "Model ID (Groq) or tool", "Configuration", "Mean LLM tokens per contract*"],
            [["slither", "Slither 0.11.6 (local)", "All detectors, mapped to categories", "0"],
             ["spec_0 … spec_5", "openai/gpt-oss-120b", "Reasoning effort low; base TA round-one batches",
              "1,966–3,165"],
             ["llm_ba", "openai/gpt-oss-120b", "Reasoning effort low; base BA prompt", "2,021"],
             ["llm_ba_med", "openai/gpt-oss-120b", "Reasoning effort medium; base BA prompt", "2,827"],
             ["llm_ba_dasp", "openai/gpt-oss-120b", "Reasoning effort low; BA prompt + DASP definitions", "2,342"],
             ["llm_qwen_ba", "qwen/qwen3.8-27b", "Thinking off (reasoning effort none); base BA prompt", "2,232"],
             ["llm_qwen_think", "qwen/qwen3.8-27b", "Thinking on (model default); base BA prompt", "2,231"],
             ["llm_qwen_dasp", "qwen/qwen3.8-27b", "Thinking off; BA prompt + DASP definitions", "2,596"]],
            [1.2, 1.55, 2.25, 1.27], "Hybrid analyser pool of the coordinator: one static analyser and twelve "
            "LLM agents", size=10, align=["l", "l", "l", "c"],
            note="*On the 269-contract development set. All LLM calls: temperature 0.1, at most 4,000 output "
                 "tokens, base framework's JSON reply format, code truncated to 6,000 characters after comment "
                 "removal.")
    P.para("**Naming.** The rest of the paper uses the following names consistently. *Analysers* are named by "
           "their identifiers in Table 5 (slither, spec_0 to spec_5, llm_ba, llm_ba_med, llm_ba_dasp, llm_qwen_ba, "
           "llm_qwen_think and llm_qwen_dasp). The *BA mode* is the base framework's broad-analysis mode, which is "
           "one llm_ba call; the *TA mode* is its targeted-analysis mode, the six specialists followed by review "
           "rounds, reported with three rounds (TA mode, n = 3) and after the first round only (TA mode, round "
           "1). The *PPO coordinator* is the proposed method and *PPO-static* the same policy without findings "
           "in its state. *SL-single*, *SL-subset* and *SL-subset-28f* are the supervised routers of Section 4.6, "
           "the *best fixed set* is the subset of analysers with the highest training utility, run on every "
           "contract, and the *oracle* is the best subset chosen per contract with knowledge of the labels.")

    P.heading("5.3 Data collection, leakage control and location labels", 2)
    P.para("Calls were spread over several free API keys, each worker resumed from a file of finished replies, "
           "and runs stopped cleanly at the provider's daily limits. An earlier limit of 1,000 output tokens left "
           "43% of replies empty because the model spent its budget on hidden reasoning; raising it to 4,000 "
           "removed the problem. In total the base TA mode (six specialists and two review rounds) was collected "
           "for 394 contracts, and every single-call agent for 490 contracts; when two contracts produced an "
           "identical request, the stored reply was reused.")
    P.para("Particular care was taken to keep labels out of the inputs. Ninety-six of 477 benchmark files named "
           "their bug in a comment (for example \"<yes> <report> REENTRANCY\"), which inflated LLM results in "
           "early runs; all comments are removed before any model call and before embedding. SolidiFI names its "
           "injected functions and variables with bug-type suffixes (for example _re_ent or _intou); these were "
           "replaced by neutral names, leaving no bug name in any of the 200 files. Cross-validation folds are "
           "formed by project group, so that two variants of one base contract are never split between training "
           "and test. For the external test on the base paper's benchmark, 53 development contracts whose "
           "identifier sets overlap a benchmark contract with Jaccard similarity of at least 0.8 were removed from "
           "training. The principal components of the embeddings were fitted on development contracts only. One "
           "caveat remains: the choice of embedding settings was informed by the union set, which contains 43 "
           "contracts of the base paper's labelled dataset, so the external test is independent of the trained "
           "policies but not entirely of the design decisions.")
    P.para("Function-level labels for stage 2 were built from the benchmark files themselves. SmartBugs curated "
           "and the base paper's labelled files mark each vulnerable line with a comment of the form \"<yes> "
           "<report> CATEGORY\" in their original versions (SmartBugs curated at commit 230e649); each marked line "
           "was mapped to its enclosing function. In SolidiFI files, the functions and state variables that carry "
           "an injected bug are those with a bug-type suffix, recorded before the names were neutralised. Our "
           "comment-free copies were matched to the original files by identifier-set similarity. This gave "
           "location labels for 448 of the 473 vulnerable contracts used in the study; the CVE contracts and a few "
           "base-paper files without markers are left out of stage 2. For LLM findings, the functions of the "
           "contract that are named in the finding's location field (or, failing that, in its explanation) are "
           "taken as its location; Slither was rerun with JSON output to record the functions behind each "
           "detector result.")

    P.heading("5.4 Training and evaluation protocol", 2)
    P.para("Table 6 lists the settings. All cross-validation results use five folds, grouped by project and "
           "stratified by source and label, repeated with five seeds that change both the split and the "
           "initialisation; every contract is scored by policies that never saw it or any contract of its "
           "project, and each main result averages 25 trained policies. Ablation, sensitivity and embedding runs "
           "use three seeds. For the external test, five coordinators with different seeds were trained on the "
           "216 non-overlapping development contracts. Folds were trained in parallel processes with fixed seeds, "
           "and each finished fold was saved so that interrupted runs could resume.")
    P.table(["Component", "Setting"],
            [["Policy network", "MLP, two hidden layers of 64 units (PPO and DQN)"],
             ["PPO", "40,000 steps per fold; n_steps 512; batch 128; 10 epochs; learning rate 3 × 10⁻⁴; "
                     "clip ε 0.2; γ 1.0; GAE λ 0.95; value coefficient 0.5; entropy coefficient 0.02"],
             ["DQN", "40,000 steps; learning rate 10⁻³; buffer 50,000; learning starts 1,000; batch 64; "
                     "γ 0.99; target update every 500 steps; ε from 1 to 0.05 over 40% of training"],
             ["Bandits", "92 arms (empty set, singles, pairs); 5 passes; LinUCB α = 1; LinTS v = 0.5"],
             ["Cost price λ", "0.02 per (minute + 1,000 tokens); 0.05 per normalised unit; sweep 0 to 0.3"],
             ["State", "4 features (+K embedding components) + 13 used flags + 9 category flags + cost"],
             ["Embedding", "microsoft/unixcoder-base or microsoft/codebert-base; 510-token windows (up to 16); mean "
                           "pooling; PCA to K = 8, 16, 32 or 64 fitted on training contracts"],
             ["Supervised routers", "Random forests with 300 trees; minimum leaf size 2 (classifier) or 3 "
                                    "(regressor)"],
             ["Validation", "5-fold project-grouped stratified CV × 5 seeds (3 for ablations); cluster bootstrap "
                            "with 2,000 resamples; two-sided tests; Holm correction"],
             ["Software", "Python 3, Stable-Baselines3 2.9 (Raffin et al., 2021), PyTorch 2.11 (Paszke et al., "
                          "2019), scikit-learn 1.8 (Pedregosa et al., 2011), Transformers 5.14"]],
            [1.6, 4.67], "Training and evaluation settings", size=10, align=["l", "l"])
    P.para(f"**Code and data availability.** The following are available at {REPO}: the code of the coordinator "
           "and of every baseline; the prompts of all twelve LLM agents (the base framework's BA and TA prompts "
           "unchanged, and the DASP-augmented and Qwen variants); the replay datasets with every stored analyser "
           "reply and its token count and run time; the function-level location labels; the project groups and "
           "the exact fold assignment of every run (the test contracts of each fold and seed); the analysis "
           "scripts with their outputs; and the scripts that produce every table and figure of this paper. "
           "Model identifiers and inference settings are those of Tables 5 and 6. API keys are not included, "
           "and the benchmark contracts come from their original public sources (SmartBugs curated as a pinned "
           "Git submodule), under the licences of those sources.")
