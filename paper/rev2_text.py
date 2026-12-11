"""Revision-2 text blocks for the H4 draft (used by paper/edit_rev2.py).
Numbers from the stored analyses: verify/results/exp/rev2_utility.json, rev2_lambda.json, rev2_budget.json."""

# ── II.A related work: recent LLM-based detectors (new paragraph after the LLM-auditing paragraph) ──────────
RW_RECENT = (
    "More recent systems improve the analysers themselves. LLM4Vuln separates a model's reasoning about "
    "vulnerabilities from the knowledge, context and prompts it is given, and measures on smart contract audits "
    "how much each of these adds for different models [73]. SmartInv infers contract invariants with a fine-tuned "
    "model that reads the code together with its natural-language context and then checks the invariants with a "
    "verifier, which uncovered functional bugs that rule-based tools miss [74]. Smart-LLaMA continues the "
    "pre-training of an open model on smart contract code and fine-tunes it on labelled vulnerabilities with "
    "explanations, so that one model both detects and explains [75]. These approaches make a single analyser "
    "stronger, at the price of fine-tuning data, a verifier or more calls. Our coordinator is complementary: it "
    "takes the analysers as given and decides which of them are worth running on each contract. Any of these "
    "detectors could join its pool. We compare against a GPTLens-style auditor-critic pipeline directly "
    "(Sections VI-H and VI-J), because it needs no fine-tuning and runs on the same model as our agents.")

TABLE1_ROWS = [
    ["17", "Sun et al. [73]", "Vulnerability reasoning of LLMs",
     "Evaluation framework that decouples reasoning from knowledge, context and prompts", "LLM4Vuln",
     "Shows how much retrieved knowledge and context add for each model",
     "Evaluation framework, not a detector; no cost control"],
    ["18", "Wang et al. [74]", "Functional bugs, invariants",
     "Fine-tuned LLM infers invariants, verifier checks them", "SmartInv",
     "Finds functional bugs that pattern-based tools miss", "Fine-tuning and verification per contract"],
    ["19", "Yu et al. [75]", "Detection with explanations",
     "Continued pre-training + explanation-guided fine-tuning", "Smart-LLaMA",
     "One open model detects and explains", "Needs labelled explanations; fixed single model"],
]

REFS = [
    "[73]  Y. Sun, D. Wu, Y. Xue, H. Liu, W. Ma, L. Zhang, Y. Liu, and Y. Li, “LLM4Vuln: A unified evaluation "
    "framework for decoupling and enhancing LLMs’ vulnerability reasoning,” arXiv preprint arXiv:2401.16185, "
    "2024.",
    "[74]  S. J. Wang, K. Pei, and J. Yang, “SmartInv: Multimodal learning for smart contract invariant "
    "inference,” in Proc. IEEE Symp. Security and Privacy (S&P), 2024.",
    "[75]  L. Yu et al., “Smart-LLaMA: Two-stage post-training of large language models for smart contract "
    "vulnerability detection and explanation,” arXiv preprint arXiv:2411.06221, 2024.",
]


# ── VI.L PPO versus supervised routers ─────────────────────────────────────────────────────────────────────
L_HEAD = "L. Why a sequential policy? The coordinator against the supervised routers"
L_P1 = (
    "The supervised routers matched the coordinator's detection score (Sections VI-B and VI-G), so the choice "
    "of PPO needs a better justification than accuracy. We examined four questions: is the coordinator better on "
    "the objective it optimises, what does each method spend, how do the methods behave as tokens become more "
    "expensive, and how much logged data does each need? Table XXII compares utility (Equation (5)), score and "
    "tokens per contract in paired project-cluster bootstrap tests, with Holm correction over the three "
    "comparisons (SL-subset, SL-subset-28f, best fixed set) in each setting.")
L_P2 = (
    "On utility, the coordinator was significantly better than the best fixed set in all four cross-validated "
    "settings: by +0.035 on the development set (Holm p 0.010), +0.042 with embeddings (0.031), +0.024 on the "
    "union set (0.009) and +0.046 on the union set with embeddings (< 0.001). On detection score alone it beat "
    "the fixed set significantly only in the last setting (+0.038, Holm p 0.001); in the other three the "
    "margin of 0.017 to 0.036 did not survive correction, which is the result reported in Section VI-B. The "
    "advantage over the fixed set is therefore mainly one of spending: 257 to 441 fewer tokens per contract "
    "(9-17%) at an equal or higher score. Against the supervised routers neither utility nor score differed "
    "significantly in any setting. Tokens did. The coordinator used 314 and 304 fewer tokens per contract than "
    "SL-subset and SL-subset-28f on the development set (12%, Holm p < 0.001) and 141 to 197 fewer on the "
    "union sets (7-9%, Holm p ≤ 0.001). Only on the development set with embeddings were tokens level "
    "(+24 and +28). On the external benchmark utility and score did not differ significantly from any of the "
    "three, and tokens went both ways: against the best fixed set the coordinator used 158 more tokens without "
    "embeddings (Holm p 0.039) and 323 fewer with them (Holm p < 0.001).")
L_P3 = (
    "The reaction to findings shows up on few contracts, but clearly. The coordinator ran a second analyser on "
    "2.5-12.6% of the contracts (8 to 46 contracts per setting). On these escalated contracts it scored higher "
    "than SL-subset-28f on the same contracts in all four cross-validated settings (0.774 against 0.661 on the "
    "development set, 0.626 against 0.515 with embeddings, 0.625 against 0.607 on the union set and 0.745 "
    "against 0.613 with embeddings), whereas on the remaining contracts the two were within 0.02 of each other. "
    "These are contracts on which the first analyser's report suggested that a second opinion was worth its "
    "price, a decision that a router committing before any output cannot make. The subsets are small and the "
    "comparison is descriptive. On the external benchmark the pattern was mixed (0.414 against 0.394 without "
    "embeddings, 0.376 against 0.440 with them), so we do not claim that it transfers.")
L_P4 = (
    "Table XXIII repeats the development-set comparison at five prices λ. The coordinator used the fewest tokens "
    "at every price, from 2,717 against 3,003 and 3,045 for the two routers at λ = 0.005 down to 777 against "
    "935 and 994 at λ = 0.08, and its score stayed within about 0.01 of the routers throughout. Its utility was "
    "the highest at λ ≥ 0.02 and within 0.005 of SL-subset-28f at the two lowest prices, and it was above the "
    "best fixed set at every price (0.640 against 0.561 at λ = 0.08). The more tokens cost, the more the "
    "coordinator's adaptive stopping is worth relative to a router that commits to a set in advance.")
L_P5 = (
    "A natural argument for PPO is that, because it learns from the reward of each step, it could be trained on "
    "audits in which only the chosen analysers were run, whereas a supervised subset router needs every "
    "analyser's reply on every training contract. Table XXIV tests this. During PPO training we recorded which "
    "(contract, analyser) replies the policy had queried, and we trained the routers on random shares of the "
    "training contracts with all of their replies. PPO reached 0.723 after 5,000 steps, by which point it had "
    "already queried 67% of the logged pairs, and its final 0.780 after 20,000 steps (94% of the log). "
    "SL-subset-28f reached 0.740 with 5% of the log and 0.775 with 35%. The supervised routers are thus far more "
    "data-efficient, and the exploration PPO needs in order to learn covers almost the whole log anyway, so the "
    "argument does not hold in our setting.")
L_P6 = (
    "In sum, PPO is not more accurate than a well-specified supervised router, and it needs more logged data. "
    "What the sequential, cost-aware formulation adds is (i) a significant utility gain over the best fixed "
    "configuration in every cross-validated setting, (ii) 7-12% fewer tokens than the routers at an equal score "
    "in three of four settings and the lowest token use at every price λ, and (iii) escalation on the few "
    "contracts where the first findings call for it. A team that has complete logs and cares only about "
    "accuracy can use a supervised router; where the token budget matters, the coordinator is the better choice.")

TABLE22_TITLE = ("Coordinator against the best fixed set and the supervised router SL-subset-28f: paired differences "
                 "(PPO − method) in utility, score and tokens per contract, Holm-adjusted p in parentheses, and "
                 "results on contracts where PPO escalated to a second analyser")
TABLE22_NOTE = ("Utility = score − λ·cost (λ = 0.02). Holm adjustment over SL-subset, SL-subset-28f and best fixed set "
                "within each setting; SL-subset gave the same conclusions as SL-subset-28f. Escalated: contracts on "
                "which PPO ran two or more analysers (share; score of PPO / SL-subset-28f on those contracts). "
                "External: all 125 benchmark contracts, including the 10 safe ones.")
TABLE23_TITLE = ("Development set at five prices λ: detection score / LLM tokens per contract (utility of PPO in "
                 "parentheses; 3 seeds × 5 folds, λ = 0.02: 5 seeds)")
TABLE24_TITLE = ("Logged data needed for training: PPO checkpoints (share of logged contract-analyser replies queried "
                 "during training) against routers trained on a share of the log (development set, 3 seeds × 5 folds)")
TABLE24_NOTE = ("Log share = queried (contract, analyser) pairs over all pairs of the training folds. Routers see all "
                "replies of the training contracts in their share. ± = sd over the 15 runs.")


# ── V.A datasets ──────────────────────────────────────────────────────────────────────────────────────────────
DATA_INDEP = (
    "To answer the question of how the coordinator behaves on contracts from outside these benchmarks, we added an "
    "independent test set of 150 contracts that played no part in training or in any design decision (Table IV). "
    "DAppSCAN-source [32] links each weakness found in a professional audit report of a decentralised "
    "application to its Solidity file and line numbers, labelled with SWC identifiers. We mapped the SWC "
    "identifiers to our nine categories (e.g. SWC-107 to reentrancy, SWC-101 to integer overflow, SWC-104 to "
    "unchecked low-level calls, SWC-113 and SWC-128 to denial of service, SWC-114 to front running, SWC-116 to "
    "timestamp dependence, SWC-120 to bad randomness, and SWC-100, -105, -106, -112 and -115 to access control) "
    "and took 100 vulnerable files, one per audited DApp project, keeping files with rare categories first. "
    "They carry 118 labelled categories, between 10 and 18 contracts for each of the seven common categories. As "
    "verified safe contracts we took 50 randomly chosen contracts of OpenZeppelin Contracts 4.9.6, a widely "
    "used and repeatedly audited library (mocks, interfaces and vendored code excluded), and treat them as "
    "having no known vulnerability in our nine categories. As for the other sets, files longer than 6,000 "
    "characters after comment removal were left out. No test contract overlaps a development contract "
    "(identifier-set Jaccard similarity ≥ 0.8).")
TABLE4_ROWS = [
    ["Independent DAppSCAN", "100 (100 DApps)", "DAppSCAN-source: weaknesses from audit reports, with file and line "
     "(SWC → 9 categories)", "Independent test; function- and statement-level localisation"],
    ["Independent safe", "50", "OpenZeppelin Contracts 4.9.6 (audited library); no known vulnerability",
     "Independent test: false alarms on safe code"],
]
DATA_P84_OLD = ("A bigger independent real-world set would have been preferable, yet labelling it and running all "
                "thirteen analysers over it did not fit a free-tier budget.")
DATA_P84_NEW = ("DAppSCAN, in contrast, ties every weakness to a file and line, which made it usable for the "
                "independent test; 100 vulnerable and 50 safe contracts is what the free-tier budget allowed with "
                "thirteen analysers and two baseline pipelines.")

# ── V.B baselines from the literature (new paragraph after "Naming.") ────────────────────────────────────────
GPTLENS_IMPL = (
    " To compare with an LLM detection approach outside the base framework, we "
    "implemented the auditor-critic pipeline of GPTLens [14] on the same model, gpt-oss-120b with low reasoning "
    "effort. Two auditor calls at temperature 0.7 each report the three most severe vulnerabilities with the "
    "function and a step-by-step reasoning; a critic call at temperature 0 then scores every candidate from 0 to "
    "9 for correctness, severity and profitability, and candidates with correctness of at least 5 are reported. "
    "The code is stripped of comments and truncated exactly as for our agents, and the categories are mapped in "
    "the same way. GPTLens is not part of the coordinator's pool; it is run on every test contract as a "
    "stand-alone method (three calls per contract).")

GPTLENS_IMPL_BODY = GPTLENS_IMPL

# ── V.C collection, location labels ───────────────────────────────────────────────────────────────────────────
COLLECT_INDEP = (
    "The independent test set and the GPTLens baseline were collected later with the same models, prompts and "
    "settings (2,550 calls on the independent set). When the daily limits of our Groq keys were exhausted, 426 "
    "TA-mode calls on gpt-oss-120b (17% of the calls) were served by Cloudflare Workers AI, which hosts the same "
    "open-weight model; all other calls, including every Qwen call, went to Groq. Each stored reply records the "
    "provider that produced it.")
LOC_STMT = (
    "Function-level labels for the DAppSCAN contracts come from the audit-report lines: the functions that "
    "contain them, which gave labels for 99 of the 100 contracts. For a finer check we added statement-level "
    "localisation. Several of our benchmark copies are minified onto a single line, so the unit is the "
    "statement (a piece of a function body ending at ';', '{' or '}') and not the physical line; in normally "
    "formatted code the two nearly coincide. Labelled statements are the statements marked by '<yes> <report>' "
    "comments (in comment-free copies matched by normalised text within the function of the same name) and, for "
    "DAppSCAN, the statements on the audit-report lines. SolidiFI labels functions, not statements, and is left "
    "out. This gave 942 labelled statements in 292 contracts (208 with markers, 84 from DAppSCAN; 16 DAppSCAN "
    "contracts have weaknesses only outside function bodies). No agent reply gives a line number, as the prompt "
    "contains none. We therefore rank the statements of the function a finding names by their overlap with code "
    "quoted in the finding and with the identifiers in its explanation, and take the top three as the finding's "
    "statements; Slither's statements are those overlapping the source ranges it reports. To see what the text of "
    "a finding adds, we compare with the first three statements of the function, three random statements (fixed "
    "seed) and the whole function. A labelled statement counts as found if a finding of the same category "
    "includes it (exact) or its neighbour in the same function (±1).")
PROTO_INDEP = (
    "For the independent test we trained every method on all 269 development contracts (no contract overlaps "
    "the test set) with five seeds, with and without embeddings, and evaluated once on the 150 test contracts. "
    "The policies, the PCA and all settings were fixed before the test set was scored.")


# ── VI overview, VI.H additions ───────────────────────────────────────────────────────────────────────────────
OVERVIEW = (
    "Results are organised as follows: design history of the coordinator (A), the category-level comparison "
    "against all baselines (B), location-level evaluation (C), learning dynamics and run-to-run variation (D), "
    "cost (E), ablations and sensitivity (F), code embeddings (G), the external test on the base paper's "
    "benchmark (H), live audits (I), the independent test on audited DApp contracts and verified safe contracts "
    "(J), statement- and function-level localisation (K), the comparison of the coordinator with the supervised "
    "routers (L), and accuracy against cost across all test sets (M). Unless stated otherwise, results are for "
    "the 269-contract development set with λ = 0.02. Scores are means over contracts and over the five seeds, ± "
    "gives the standard deviation between seeds, and intervals are 95% project-cluster bootstrap intervals. All "
    "p-values are two-sided, and we give Holm-adjusted values wherever a table makes several comparisons.")
H_GPTLENS = (
    "The GPTLens-style baseline (Section V-B) traded recall for precision. On this benchmark it had the highest "
    "precision (0.463), F1 (0.523) and MCC (0.459) of all methods in Table XVIII and flagged only half of the "
    "safe contracts, but with a recall of 0.600 its score was 0.541, below the coordinator's 0.614 (difference "
    "+0.073 [+0.005, +0.144], p = 0.038, Holm p 0.76), and it used 4,668 tokens per contract, three times as "
    "many as the coordinator. Section VI-J shows the same pattern on the independent set.")
TABLE18_GPTLENS_ROW = ["GPTLens-style (2 auditors + critic)", "0.541", "0.541", "0.463", "0.600", "0.523", "0.459",
                       "4,668", "50%", "+0.073 (0.038)"]
TABLE18_NOTE = ("Precision to safe flagged refer to the run with embeddings. Safe flagged: share of the 10 contracts "
                "without known bugs that received at least one finding. p: two-sided cluster bootstrap, unadjusted; "
                "all Holm-adjusted p ≥ 0.44.")


# ── VI.J independent test ─────────────────────────────────────────────────────────────────────────────────────
J_HEAD = "J. Independent test: audited DApp contracts and verified safe contracts"
J_PARAS = [
    "Table XX reports the independent test: 100 DAppSCAN contracts with weaknesses taken from professional audit "
    "reports, and 50 OpenZeppelin contracts without known vulnerabilities. All methods were trained on the 269 "
    "development contracts and applied once. Scores fell for every method, from about 0.75 on the development "
    "set to 0.43 or less for any method that does not run all analysers. The weaknesses that professional "
    "auditors report are less regular than injected or benchmark bugs: the best single agents, llm_qwen_dasp "
    "(0.377) and llm_ba_med (0.370), recovered about four in ten labelled categories. Slither found almost none "
    "(0.057); it compiled only 20 of the 100 DAppSCAN files, because DApp files import code from their project "
    "and from external packages that is not part of the dataset, and a file that does not compile counts as "
    "analysed without findings (Section V-B).",
    "The coordinator scored 0.372 ± 0.016 with four features and 0.339 ± 0.065 with embeddings. The four-feature "
    "coordinator was level with the best fixed set, which on the development data is the single agent "
    "llm_ba_med (+0.002), with llm_qwen_dasp (−0.005), with LinUCB (−0.008) and with the supervised routers "
    "(+0.023 against SL-subset-28f, +0.052 against SL-subset); none of these differences approached "
    "significance. It was clearly better than the same policy without findings in its state (+0.087, Holm "
    "p < 0.001), than five of the six TA specialists, llm_ba_dasp and Slither. The base TA mode scored higher "
    "(0.430; difference −0.058 [−0.132, +0.009], p = 0.098, Holm p 1.0) with six times the tokens (16,154 "
    "against 2,669 per contract), and running all thirteen analysers reached 0.557 with 22,912 tokens, as on "
    "every other set by buying recall (0.771) with precision (0.202). On these unfamiliar contracts the "
    "coordinator escalated more often than on the development set (1.5 against 1.1 analysers per contract), "
    "mostly to llm_ba_med and llm_ba_dasp, but it never called a Qwen agent. The embeddings did not help here. "
    "Their principal components were fitted on development contracts, and DApp code with its imports, "
    "interfaces and libraries apparently falls outside what they describe; the embedding variant scored lower "
    "and varied four times as much between seeds.",
    "The safe contracts answer a question that the external benchmark, with ten safe contracts, could not. The "
    "coordinator flagged 32% of the 50 OpenZeppelin contracts (0.38 wrong categories per contract; 26% with "
    "embeddings). This is far from the 100% on the base paper's safe contracts (Section VI-H) and in line with "
    "the TA mode (34%), whereas running all analysers flagged 76% and Slither 46%. The single BA prompts "
    "(llm_ba 6%, llm_qwen_dasp 6%) and GPTLens (4%) were much more conservative. So the coordinator does not "
    "flag everything: on mature library code it stays silent on two contracts in three. It is noisier than the "
    "most cautious single prompts because it relies mostly on llm_ba_med, which flagged the same 32%. Training with safe contracts "
    "remains the most direct way to lower this rate.",
    "The GPTLens-style pipeline behaved very differently from all other methods. Its critic discards most "
    "candidates, so it had the highest precision of any method (0.521), the lowest false-alarm rate on safe "
    "contracts (4%) and the highest MCC (0.274, against 0.257 for the coordinator), but a recall of only "
    "0.212. Under the recall-weighted score of Equation (2) the coordinator was ahead by +0.160 (Holm "
    "p < 0.001) while using fewer tokens (2,669 against 3,987); by F1 the two were close (0.364 against 0.301). "
    "GPTLens and the coordinator sit at opposite ends of the precision-recall trade-off, on the base paper's "
    "benchmark as well (Section VI-H). A critic stage of this kind is a natural candidate for the coordinator's "
    "pool, or as a filter on its final report, to cut false alarms where precision matters more than recall.",
]
TABLE20_TITLE = ("Independent test on 100 audited DApp contracts (DAppSCAN) and 50 verified safe contracts "
                 "(OpenZeppelin); all methods trained on the 269 development contracts, 5 seeds")
TABLE20_NOTE = ("Prec.: precision; Rec.: recall. Prec. to PPO − method refer to the run with four features (the main configuration); metrics over "
                "the 100 vulnerable contracts. Safe flagged: share of the 50 safe contracts with at least one finding "
                "(wrong categories per safe contract). Holm adjustment over all 29 comparisons with PPO.")


# ── VI.M accuracy and cost across all test sets ───────────────────────────────────────────────────────────────
M_HEAD = "M. Accuracy and cost across all test sets"
M_PARAS = [
    "The coordinator's accuracy gain shrank as the test contracts moved away from the training data, and in the "
    "live audits it stayed below the strongest single agent. Table XXV puts all evaluations side by side. For "
    "each set it gives the coordinator, the single agent that was best on the development data (llm_ba_med), "
    "which is the agent a practitioner would choose in advance, and the single agent that turned out best on that "
    "set, which can only be known afterwards.",
    "Two observations explain most of the pattern. First, the strongest single agent changes from set to set: "
    "llm_ba_med on the development and union sets, llm_ba on the base paper's benchmark, and llm_qwen_dasp in "
    "the live audits and on the independent set. To beat the best agent of every set, a method would have to "
    "know in advance which agent suits a population of contracts. Against the agent that the development data "
    "would have chosen, the coordinator was ahead on the two cross-validated sets (+0.022 on each, p = 0.088 and "
    "p = 0.068), level on the base paper's benchmark (−0.004) and on the independent set (+0.002), and behind in "
    "the live audits (−0.026, p = 0.300). Second, the coordinator learned from data dominated by SolidiFI, on "
    "which the gpt-oss agents are strongest. It hardly ever called a Qwen agent, yet llm_qwen_dasp was the best "
    "analyser on both sets of real-bug contracts (live and independent). Embeddings made it call llm_qwen_dasp "
    "on 26% of the union-set contracts (Section VI-G), but they did not carry over to the DApp contracts "
    "(Section VI-J).",
    "Two further factors contribute. The price on cost makes a second analyser pay for itself only if it is "
    "expected to raise the score by about 0.04 (λ = 0.02 times roughly two cost units for an LLM call of about "
    "2,000 tokens); on unfamiliar contracts the policy seldom had evidence of such a gain and stopped after one "
    "call on most of them. And the external sets are small. The live difference to llm_qwen_dasp (−0.052) has a "
    "95% interval from −0.110 to +0.004, and the independent-set difference to the TA mode one from −0.132 to "
    "+0.009, so differences of a few points cannot be resolved in either direction.",
    "Cost is where the coordinator was consistent, but its savings must be stated against the right "
    "reference. Against the multi-agent TA mode it used 1/9 of the tokens on the development set, 1/10 on the "
    "base paper's benchmark and 1/6 on the independent set, at a score that was higher, level and lower but not "
    "significantly so, respectively. Against a single agent it saved nothing: its token use (1,581 to 2,669 per "
    "contract) is that of one agent call, and on the base paper's benchmark, in the live audits and on the "
    "independent set it used somewhat more tokens than the best single agent of that set, because it sometimes "
    "runs a second or a more expensive analyser. What the coordinator offers is therefore accuracy close to the "
    "fixed multi-agent pipeline, and level with a well-chosen single agent, at the price of about one call, "
    "without having to know beforehand which agent suits the contracts at hand. It does not offer a reliable "
    "accuracy gain over the best single agent of each set, and we do not claim one.",
]
TABLE25_TITLE = ("Coordinator against single agents and the TA mode on every test set: detection score / LLM tokens "
                 "per contract")
TABLE25_NOTE = ("llm_ba_med: best single agent on the development data, i.e. the one a user would pick in advance. "
                "Best on this set: known only after the fact. p: two-sided project-cluster (live: paired) bootstrap, "
                "unadjusted. Coordinator with embeddings on the union set and the benchmark, with four features "
                "otherwise. TA mode was not run in the live audits and not on the union set.")


def table25():
    hdr = ["Test set (contracts)", "Coordinator", "llm_ba_med", "Best single agent on this set", "TA mode",
           "Coord. − llm_ba_med (p)", "Coord. − best on set (p)"]
    m = "\u2212"
    rows = [
        ["Development, CV (269)", "0.780 / 2,354", "0.758 / 2,827", "llm_ba_med: 0.758 / 2,827", "0.698 / 21,528",
         "+0.022 (0.088)", "+0.022 (0.088)"],
        ["Union + emb., CV (365)", "0.753 / 1,969", "0.730 / 2,554", "llm_ba_med: 0.730 / 2,554", "–",
         "+0.022 (0.068)", "+0.022 (0.068)"],
        ["Base paper's benchmark (115 + 10)", "0.614 / 1,581", "0.618 / 1,931", "llm_ba: 0.635 / 1,308",
         "0.591 / 15,541", f"{m}0.004 (0.881)", f"{m}0.021 (0.395)"],
        ["Live audits (96)", "0.626 / 1,812", "0.653 / 1,790", "llm_qwen_dasp: 0.679 / 1,483", "–",
         f"{m}0.026 (0.300)", f"{m}0.052 (0.071)"],
        ["Independent DAppSCAN + safe (100 + 50)", "0.372 / 2,669", "0.370 / 2,122", "llm_qwen_dasp: 0.377 / 1,940",
         "0.430 / 16,154", "+0.002 (0.961)", f"{m}0.005 (0.885)"],
    ]
    return hdr, rows


# ── VI.K localisation ────────────────────────────────────────────────────────────────────────────────────────
K_HEAD = "K. Statement- and function-level localisation"
K_P1 = (
    "Table XXI goes below the function, to the vulnerable statement (Section V-C). On the 208 benchmark contracts "
    "with '<yes> <report>' markers, which label 1.5 statements per contract on average, the three statements that "
    "the text of a finding points to contained the labelled statement for 63-65% of the labels with the three "
    "gpt-oss BA agents (llm_ba 0.651, llm_ba_med 0.648, llm_ba_dasp 0.629) and for 46-58% with the Qwen agents. "
    "This is 0.08 to 0.10 more than taking the first three statements of the same function (0.53-0.57 for the "
    "BA agents) and 0.11 to 0.14 more than three random ones (0.50-0.54), and within 0.04 to 0.08 of reporting "
    "the whole function "
    "(0.68-0.73), at twice the precision (0.15-0.16 against 0.08). The text of a finding therefore narrows the "
    "location well beyond its function. Slither, whose results carry exact source ranges, found 32% of the "
    "labelled statements (40% within one statement), at a precision of 0.06.")
K_P2 = (
    "The DAppSCAN contracts are much harder to localise. Their audit-report labels often cover a whole block, "
    "7.5 statements per contract on average, so three statements per finding can recover only a small share of "
    "them, and the share of contracts in which at least one labelled statement was found is the more telling "
    "measure. The best agents recovered 10-11% of the labelled statements exactly and 19-21% within one "
    "statement (llm_ba_med 0.112 and 0.206, llm_qwen_dasp 0.104 and 0.185), against 33% for the whole "
    "function; here the text added little over the first or random three statements (0.094 and 0.105 for "
    "llm_ba_med). GPTLens again had by far the highest precision (0.341 exactly, 0.607 within one statement) "
    "at a recall of 0.073. Slither found almost nothing (0.013), since most DAppSCAN files did not compile.")
K_P3_TEMPLATE = (
    "Per method, the picture follows the category level. On the base paper's benchmark the coordinator found "
    "{p_ppo_r:.3f} of the labelled statements (precision {p_ppo_p:.3f}), close to the best fixed set "
    "({p_bf_r:.3f}, {p_bf_p:.3f}) and to SL-subset ({p_sl_r:.3f}, {p_sl_p:.3f}). On the DAppSCAN contracts it "
    "found at least one labelled statement in {i_ppo_hit:.0%} of the contracts, the highest share together with "
    "LinUCB ({i_lin_hit:.0%}), against {i_bf_hit:.0%} for the best fixed set, {i_sl_hit:.0%} for SL-subset-28f and "
    "{i_gl_hit:.0%} for GPTLens. At function level on DAppSCAN (labels for 99 contracts), the coordinator's "
    "location F1 was {f_ppo:.3f}, against {f_bf:.3f} for the best fixed set, {f_sl:.3f} for SL-subset, {f_ta:.3f} "
    "for the TA mode and {f_gl:.3f} for GPTLens, all within a few points of each other, and {f_ppo_det:.0%} of the "
    "vulnerable contracts received a finding in a labelled function. In short, a finding of the coordinator usually names the right function on benchmark contracts "
    "and often the right statement, whereas on real audit findings it points an auditor to the right function "
    "in about a third of the contracts, and statement-level localisation remains an open problem for every "
    "method we tested.")
TABLE21_TITLE = ("Localisation per method: labelled statements found by the three statements each finding points to "
                 "(recall / precision), on marker-labelled benchmark contracts and on DAppSCAN, and function-level "
                 "F1 on DAppSCAN")
TABLE21_NOTE = ("Benchmark: the base paper's contracts with statement markers; DAppSCAN: 84 contracts whose labelled lines "
                "fall inside functions (function level: 99). Contracts hit: share with at least one labelled "
                "statement found (exact). ±1: a neighbouring statement also counts. –: not evaluated at statement level. "
                "Coordinator with four features.")


# ── abstract ─────────────────────────────────────────────────────────────────────────────────────────────────
ABSTRACT = (
    "Multi-agent large language model (LLM) auditors such as LLM-SmartAudit push every smart contract through "
    "the same agents and review rounds, so their cost is set by the design rather than by the contract. We present "
    "a cost-aware coordinator, trained with Proximal Policy Optimization (PPO), that decides for each contract "
    "which of 13 analysers to run next and when to stop. The pool holds the Slither static analyser, the base "
    "framework's six targeted specialists and three broad-analysis agents on gpt-oss-120b, and three agents on "
    "Qwen 3.8 27B; the reward is the gain in detection score minus a price on time and tokens. Every analyser "
    "reply was collected once and replayed, so all methods are compared on identical outputs (project-grouped "
    "cross-validation, five seeds, clustered bootstrap intervals, Holm-corrected two-sided tests). On 269 "
    "SmartBugs and SolidiFI contracts the coordinator scored 0.780 against 0.698 for the base Targeted Analysis "
    "mode (Holm p < 0.001) with 1/9 of its tokens. Its score margin over the best fixed subset was not "
    "significant, but on the utility it optimises it beat that subset in all four cross-validated settings "
    "(e.g. +0.035, Holm p 0.010) with 9-17% fewer tokens. A supervised router matched its score and needed far "
    "less logged data, while the coordinator used 7-12% fewer tokens in three of four settings and the fewest at "
    "every cost price. On an independent test with 100 audited DApp contracts (DAppSCAN) and 50 verified safe "
    "OpenZeppelin contracts, all methods scored much lower; the coordinator (0.372) was level with the best "
    "single agents, below Targeted Analysis (0.430, not significant) at 1/6 of its tokens, and flagged 32% of "
    "the safe contracts. A GPTLens-style pipeline was more precise but found far fewer vulnerabilities. In live "
    "audits the coordinator did not beat the strongest single agent. What it offers is accuracy close to a "
    "multi-agent pipeline, and level with a well-chosen single agent, at about the price of one LLM call; it is "
    "meant to support human auditors.")

# ── discussion ───────────────────────────────────────────────────────────────────────────────────────────────
DISC_INTERP = (
    " A few findings held in every setting. Running more agents did not buy accuracy efficiently: each additional "
    "LLM agent adds a few correct categories and many wrong ones, so the full TA mode, greedy selection and the "
    "all-analysers pipeline end up with high recall, low precision and a position far to the right of the "
    "cost-accuracy front. A learned coordinator keeps most of the accuracy of the multi-agent pipeline while "
    "removing most of its cost. On the development set it was more accurate than the TA mode (+0.081, Holm "
    "p < 0.001) with 1/9 of its tokens, on the base paper's benchmark as accurate with 1/10, and on the "
    "independent DApp set within 0.06 of it (not significant) with 1/6. Its gain over a well-chosen fixed "
    "configuration is small. On utility, the quantity it optimises, it beat the best fixed set significantly in "
    "every cross-validated setting (Section VI-L); on detection score alone only on the union set with "
    "embeddings. On the external benchmark, in the live audits and on the independent set, a single agent did "
    "as well or better (Table XXV). We therefore describe the coordinator's benefit in terms of cost and of "
    "robustness across sources, not of a large accuracy gain over the best single agent.")
DISC_RL = (
    " For accuracy alone, no. The supervised router tied the coordinator on every set, and it reached that "
    "accuracy with a small fraction of the logged data that PPO needed (Table XXIV), so PPO has no advantage in "
    "data efficiency either. When complete logs are available and only accuracy matters, predicting the best "
    "subset directly is simpler and works as well. The sequential formulation still earns its place for three "
    "reasons that we could measure (Section VI-L). It was better than the bandits and than the same policy "
    "without findings in its state, so the reaction to findings matters. It escalated to a second analyser on "
    "the few contracts where the first report called for it, and there it scored clearly higher than the "
    "router. And it reached the same score with 7-12% fewer tokens in three of four cross-validated settings, "
    "with the fewest tokens at every price λ. Its explicit cost term also lets a single price move the policy "
    "along the trade-off (Section VI-E). Among the learning methods PPO was the more reliable; under the same "
    "budget, DQN never learned to stop.")
DISC_PRACTICAL = (
    " On the development set the coordinator spent 2,541 tokens per correctly detected vulnerability, against "
    "22,981 for the TA mode, and ran about one analyser per contract (1.5 on the unfamiliar DApp contracts). For "
    "an audit team this means accuracy close to a multi-round, multi-agent audit for roughly the price and "
    "latency of one LLM call, without deciding in advance which agent suits its contracts. With a location "
    "precision of 0.545 on the development set, a reviewer following its findings usually lands on the right "
    "function, and on benchmark contracts the statements its findings point to often contain the bug (Section "
    "VI-K). Category precision, however, was 0.434 on the development set, 0.349 on the base paper's benchmark "
    "and 0.325 on the DApp contracts, it flagged 32% of the verified safe contracts, and on real audit findings "
    "it recovered about four in ten labelled categories, like the best single agents. The tool is a way to "
    "prioritise and narrow a human audit, which it does not replace: an auditor still has to confirm each "
    "finding, and an empty report is no proof of safety.")
DISC_THREATS = (
    " Since every method is compared on one fixed set of stored replies and labels, the comparison of "
    "coordination methods is exact, while the absolute scores say only a limited amount about contracts in "
    "general. SolidiFI supplies most of the training data, and its injected bugs follow more regular patterns "
    "than real ones; the independent DApp set shows how much lower all scores are on weaknesses found by "
    "professional auditors. With 115 vulnerable and 10 safe contracts the external benchmark yields wide "
    "confidence intervals, and so do the 100 DApp contracts; differences of a few points would pass unnoticed. "
    "Slither compiled only 20 of the 100 DApp files because project imports are not part of the dataset, which "
    "understates what it would find in a full project build. The base framework's modes ran on open-weight "
    "models here, not on the commercial models used originally, so its absolute scores differ from the "
    "published values. Some TA-mode calls on the independent set were served by a second provider hosting the "
    "same open-weight model, which may differ slightly in its inference stack. LLM replies vary from call to "
    "call; the live-versus-replay comparison (Section VI-I) bounds this effect but cannot remove it. The labels "
    "come from benchmarks and audit reports and may contain errors; DAppSCAN labels mark line ranges that can be "
    "wider than the faulty statement, and the statement-level localisation of LLM findings relies on a "
    "text-matching heuristic, since no agent reports line numbers. Treating OpenZeppelin contracts as safe means "
    "that they have no known vulnerability in our nine categories, not that they are free of bugs. The GPTLens "
    "baseline is our re-implementation on the same model, not the original system. Finally, the PCA of the code "
    "embeddings was fitted (without labels) on contracts that later appear in test folds of the union set, and "
    "the DQN baseline might have learned to stop with a larger budget or with reward shaping.")

# ── conclusions ─────────────────────────────────────────────────────────────────────────────────────────────
CONC_RO3 = (
    "RO3. Under project-grouped cross-validation the coordinator scored 0.780. This is significantly above the TA "
    "mode (Holm p < 0.001) at 1/9 of its tokens, and above every bandit, DQN and greedy baseline. On score it was "
    "not significantly above the best fixed set or the best single agent, but on utility it was significantly "
    "above the best fixed set in all four cross-validated settings, with 9-17% fewer tokens. It was level with "
    "the supervised routers on score and used 7-12% fewer tokens than them in three of four settings, while the "
    "routers needed far less logged data. On the base paper's benchmark it matched the TA mode (0.614 against "
    "0.591, p = 0.35) using 1/10 of the tokens. On 100 independent DApp contracts it scored 0.372, level with "
    "the best single agents and below the TA mode (0.430, p = 0.098) at 1/6 of its tokens, and it flagged 32% of "
    "50 verified safe contracts. A GPTLens-style pipeline was more precise but found far fewer vulnerabilities. "
    "In live audits of 96 unseen contracts the coordinator scored 0.626, in line with replay, but it did not beat "
    "always running llm_qwen_dasp (0.679).")
CONC_WHEN = (
    " Contracts differ, and that is why adaptive coordination is useful for security auditing. Some "
    "vulnerability types are found by almost every agent and others only by a few (Section VI-H), yet a fixed "
    "pipeline pays for every agent on every contract. The PPO coordinator outperformed the fixed pipelines when "
    "its training data contained many contracts like the test contracts (SolidiFI), when the pool offered "
    "genuinely different analysers (two model families), and when its state described the code as well as the "
    "findings (code embeddings on the union set). Where test contracts came from a source with little training "
    "data (the base paper's benchmark, the live audits, the DApp contracts), it did not, and one well-chosen "
    "agent matched it; which agent that was, however, changed from set to set. Supervised routing kept pace "
    "because, given every analyser's reply on every training contract, subset choice reduces to standard "
    "prediction. What the sequential policy adds is its reaction to findings, lower token use at the same score "
    "and an explicit, tunable price on cost.")
CONC_DEPLOY = (
    " The cost savings did, measured against the multi-agent pipeline. In the live audits the coordinator "
    "completed all 96 audits with 0 failed analyser calls and used 1,812 LLM tokens and 13.1 s per contract, of "
    "the same order as a single agent and about one tenth of what the TA mode used on the benchmarks, at zero "
    "monetary cost on the free tier. It did not save tokens against a single agent, and its accuracy did not "
    "exceed that of the best single agent: live, it scored 0.626 against 0.679 for llm_qwen_dasp. What we have "
    "demonstrated for deployment is accuracy close to the multi-agent pipeline at the cost of a single agent. "
    "Higher accuracy than the best single agent we have not shown.")
CONC_PROD = (
    " Quite a lot, in our view. The coordinator should be trained with verified safe contracts, so that it "
    "learns when to report nothing; on our safe test contracts it still flagged one in three. Training and "
    "validation on a larger collection of professionally audited projects, with compilable project builds and "
    "more than the nine vulnerability types used here, are needed, and statement-level localisation should be "
    "checked against expert annotations rather than our text-matching heuristic. Models, prices and latencies "
    "of LLM services shift over time, which calls for monitoring and periodic retraining of the policy. Human "
    "review of every finding remains mandatory. In such a setting the coordinator is useful as a low-cost "
    "assistant for steering an auditor's attention, not as a substitute for the audit itself: precision is "
    "moderate, safe contracts still draw false alarms, and a clean report proves nothing about safety.")
CONC_NEXT = (
    "Next steps include training with safe and real-world audited contracts, so that the policy learns to report "
    "nothing and to call the second model family where it helps; a critic stage such as that of GPTLens, as an "
    "analyser or as a filter on the final report; localisation as part of the reward; and coordinators that also "
    "pick model size and reasoning effort per call. Because the code, stored analyser replies and analysis "
    "scripts are in the project repository, all numbers reported here can be regenerated without any new LLM "
    "calls.")
CODE_OLD = "the function-level location labels,"
CODE_NEW = ("the function- and statement-level location labels, the file lists and labels of the independent "
            "DAppSCAN and OpenZeppelin test contracts, the stored replies of the GPTLens-style baseline,")


# ── typography: number ranges take an en dash ("9-17%" -> "9–17%") ──────────────────────────────────────────
import re as _re
_RANGE = _re.compile(r"(?<=\d)-(?=\d)")


def _dash(x):
    if isinstance(x, str):
        return _RANGE.sub("\u2013", x)
    if isinstance(x, list):
        return [_dash(y) for y in x]
    return x


for _k, _v in list(globals().items()):
    if _k.isupper() and isinstance(_v, (str, list)):
        globals()[_k] = _dash(_v)
