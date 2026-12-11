"""Introduction and literature review (revised after the guide's feedback)."""


def introduction(P):
    P.heading("1. Introduction")
    P.para("Smart contracts are programs stored on a blockchain that hold and move digital assets without a "
           "trusted intermediary; Ethereum made them general-purpose and widely used (Buterin, 2014; Wood, 2014). "
           "Because deployed code is hard to change and is open to anyone, a single coding error can be exploited "
           "directly for financial gain, and the history of Ethereum contains many such losses (Atzei et al., "
           "2017; Chen et al., 2020), even though not every vulnerable contract is exploited in practice (Perez and "
           "Livshits, 2021). Classic analysers, from symbolic executors such as Oyente (Luu et al., "
           "2016) to pattern-based tools such as SmartCheck (Tikhomirov et al., 2018) and Slither (Feist et al., "
           "2019), are fast and repeatable, but large evaluations show that they miss many labelled bugs and "
           "raise many false alarms (Durieux et al., 2020; Ghaleb and Pattabiraman, 2020). They also cannot "
           "reason about the intent of the code, which is where many exploitable bugs lie (Zhang et al., 2023).")
    P.para("Large language models (Brown et al., 2020) have therefore been brought into auditing. Early studies "
           "showed that general chat models can recognise common vulnerability types but report many false "
           "positives (David et al., 2023). Later systems combine several model calls, roles or tools: GPTLens "
           "separates an auditor that proposes findings from a critic that ranks them (Hu et al., 2023), GPTScan "
           "lets the model match vulnerability scenarios and then confirms the candidates with static analysis "
           "(Sun et al., 2024), and LLM-SmartAudit organises a team of agents that discuss a contract in two modes "
           "(Wei et al., 2025). In its Broad Analysis (BA) mode the agents review the contract as a whole; in its "
           "Targeted Analysis (TA) mode specialist prompts check about 40 vulnerability scenarios in batches and "
           "are followed by consensus review rounds. This design raises recall, but every contract goes through "
           "the same pipeline. A simple token contract and a complex lending protocol receive the same number of "
           "calls, and the cost grows with the number of agents and rounds.")
    P.para("Whether all of these calls are needed is an empirical question. In our reproduction on open-weight "
           "models, the TA mode used about 21,500 tokens per contract on a 269-contract benchmark and scored lower "
           "than the BA mode, a single call, that used about 2,000 tokens. Additional agents add findings of their own, so "
           "recall rises a little while precision falls a lot. This points to a different design: instead of "
           "running everything, decide for each contract which analysers are worth their cost, look at what they "
           "found, and stop when further calls are unlikely to pay off. That is a sequential decision problem, "
           "and reinforcement learning (RL) is a natural tool for it (Sutton and Barto, 2018).")
    P.para("Cost-aware selection of language models has been studied for general question answering and "
           "reasoning. FrugalGPT sends a query through a cascade of models and stops once a scorer is confident "
           "(Chen et al., 2023); RouteLLM (Ong et al., 2024) and Hybrid LLM (Ding et al., 2024) train a router that "
           "sends each query either to a strong or to a weak model; AutoMix (Aggarwal et al., 2024) and "
           "mixture-of-thought cascades (Yue et al., 2024) escalate when a check on the cheaper model's answer "
           "fails; and RouterBench provides a common benchmark for such routers (Hu et al., 2024). These methods "
           "assume one answer per query and models ordered from weak to strong. Auditing differs in three ways: "
           "the output is a set of vulnerability categories that grows as analysers are added; the analysers are "
           "complementary rather than ordered, since a static tool and an LLM agent are good at different bugs; "
           "and the useful next choice depends on what earlier analysers have already reported. Multi-agent "
           "auditors, for their part, fix the set of agents in advance and do not learn which of them to call.")
    P.para("This study builds and evaluates such a coordinator on top of LLM-SmartAudit. The analyser pool is "
           "hybrid: one static analyser (Slither) and twelve LLM agents from two model families, namely the base "
           "framework's six TA specialists and three BA variants on gpt-oss-120b and three agents on Qwen 3.8 27B. "
           "A Proximal Policy Optimization (PPO) policy (Schulman et al., 2017) sees a description of the contract, "
           "the analysers already run, the categories found so far and the cost spent, and either runs one more "
           "analyser or stops. Its reward is the improvement in detection score minus a price λ on time and "
           "tokens, so the sum of rewards over an audit equals the audit's utility. All analyser replies were "
           "collected once on the free tier of a hosted inference service and replayed during training, so every "
           "method in the study is compared on exactly the same replies. Because these replies come from public "
           "benchmarks of limited size, the study is presented as a controlled evaluation: it isolates the effect "
           "of the coordination policy under fixed analysers and labels, and its conclusions about other contract "
           "populations are qualified accordingly.")
    P.para("**Contributions.** The study makes three contributions.")
    P.steps([
        "C1. Formulation. Analyser selection over a hybrid pool of a static analyser and LLM agents is cast as an "
        "episodic decision process whose undiscounted return equals detection score minus a weighted, "
        "normalised cost of time and tokens. Unlike one-shot routers and weak-to-strong cascades, the policy "
        "reacts to the categories already found and may stop at any point, and a single price λ moves it along "
        "the cost-accuracy curve.",
        "C2. Controlled evaluation protocol. The study removes label leaks found in public benchmarks (comments "
        "that name the bug and identifiers that name the injected bug type), splits folds by project so that "
        "variants of one contract never fall on both sides, removes near-duplicate contracts before testing on an "
        "external benchmark, scores findings at two levels (vulnerability category and function location), and "
        "reports replay-based and live results separately, with project-clustered bootstrap intervals, two-sided "
        "tests, effect sizes and Holm correction.",
        "C3. Empirical comparison. The coordinator is compared with the base framework's BA and TA modes, every "
        "single analyser, the best fixed subset, contextual and non-contextual bandits (LinUCB, linear Thompson "
        "sampling, UCB1), a Deep Q-Network, cost-sensitive greedy selection, three supervised routers and a "
        "per-contract oracle, with ablations of the state, reward, analyser pool and model families, sensitivity "
        "to PPO hyperparameters and cost weights, and a comparison of two code encoders at four embedding sizes. "
        "The results show where learned coordination helps and where it does not."])

    P.para("**Research Objectives:**")
    for ro, t in (("RO1:", "To reproduce the TA and BA modes of the base multi-agent auditor on open-weight models "
                           "and measure their accuracy and token cost on common benchmarks."),
                  ("RO2:", "To formulate analyser selection over a hybrid static-and-LLM pool as a sequential "
                           "decision problem and train a cost-aware PPO coordinator for it."),
                  ("RO3:", "To compare the coordinator with fixed pipelines, bandits, deep Q-learning, supervised "
                           "routers and a per-contract oracle under project-grouped cross-validation, on an external "
                           "benchmark and in live audits, at category and location level."),
                  ("RO4:", "To identify which parts of the design matter, through ablations, sensitivity analyses "
                           "and a comparison of code-embedding representations.")):
        P.para(f"**{ro} {t}**")
    P.para("The rest of the paper is organised as follows. Section 2 reviews the literature, positions the "
           "proposed framework (Table 3) and states the research gaps. Section 3 describes the proposed methodology "
           "and Section 4 its mathematical formulation. Section 5 presents the case implementation: data, "
           "analysers, collection and protocol. Section 6 reports and discusses the results, and Section 7 "
           "concludes with the implications, limitations and directions for future research.")


def literature(P):
    P.heading("2. Literature Review")
    P.para("The literature relevant to this work falls into two parts: methods that detect vulnerabilities in "
           "smart contracts, from rule-based tools to LLM agents, and methods that decide which model or tool "
           "to use under a cost budget, including bandits and reinforcement learning for sequential decisions.")
    P.heading("2.1 Smart contract vulnerability detection: from analysis tools to LLM agents", 2)
    P.para("Static and symbolic analysers were the first line of automated auditing. Oyente executed EVM bytecode "
           "symbolically to find transaction-order dependence, timestamp dependence, mishandled exceptions and "
           "reentrancy (Luu et al., 2016). Securify checked compliance and violation patterns expressed over "
           "facts extracted from the contract (Tsankov et al., 2018), SmartCheck matched patterns over an XML "
           "representation of Solidity code (Tikhomirov et al., 2018), and Slither introduced an intermediate "
           "representation, SlithIR, with a large set of fast detectors (Feist et al., 2019). Tools for specific "
           "bug classes followed, for example Osiris for integer bugs (Torres et al., 2018) and MAIAN for greedy, "
           "prodigal and suicidal contracts (Nikolić et al., 2018). Deeper but slower analyses explore program "
           "behaviour directly: Manticore offers symbolic execution of contracts and binaries (Mossberg et al., "
           "2019), ZEUS translates contracts into a verification language and model-checks safety properties "
           "(Kalra et al., 2018), and ContractFuzzer generates transactions to trigger vulnerable behaviour "
           "(Jiang et al., 2018).")
    P.para("Independent evaluations have tempered expectations of these tools. Durieux et al. (2020) ran nine tools "
           "on an annotated set of 69 vulnerable contracts, later known as SmartBugs curated, and on 47,587 "
           "contracts from the main network, and found that the tools together detected only a minority of the "
           "annotated vulnerabilities; the accompanying SmartBugs framework runs many tools on the same contracts "
           "in a uniform way (Ferreira et al., 2020). Ghaleb and Pattabiraman (2020) injected bugs of known types "
           "into real contracts (SolidiFI) and showed that each tool missed many of them. Zhang et al. (2023) "
           "studied exploitable bugs reported in audit contests and found that most were functional bugs that "
           "cannot be caught by simple, general oracles, and DAppSCAN collected weaknesses from the audit reports "
           "of decentralised application projects and found that tools detect few of them (Zheng et al., 2024). "
           "SmartBugs curated and SolidiFI supply most of the benchmark contracts used in the present study. "
           "Learning-based detectors form a further branch: Zhuang et al. (2020) represented contracts as graphs "
           "of control and data flow and classified them with graph neural networks, and Liu et al. (2023) "
           "combined such networks with expert-written security patterns. These models need large labelled "
           "training sets and are usually trained for one vulnerability type at a time.")
    P.para("LLM-based auditing has moved from single prompts to structured systems that combine several calls "
           "and, often, program analysis. David et al. (2023) asked general chat models to audit contracts and "
           "reported useful recall but many false positives; prompting techniques such as chain-of-thought can "
           "improve such answers (Wei et al., 2022). Hu et al. (2023) proposed a two-stage scheme in which one "
           "model proposes findings and another critiques them. GPTScan uses the model to match code against "
           "scenarios and properties of logic vulnerabilities and to point out the key variables and statements, "
           "which static analysis then checks; this confirmation step removed about two thirds of the false "
           "positives (Sun et al., 2024). PropertyGPT retrieves existing properties to help the model write new "
           "ones, which a formal prover then checks (Liu et al., 2025), and iAudit fine-tunes a detector and a "
           "reasoner and lets ranker and critic agents choose the explanation (Ma et al., 2025). LLM-SmartAudit, "
           "the base of this study, assigns roles to agents that hold a conversation about the contract; it builds "
           "on the ChatDev framework of communicating software agents (Qian et al., 2024), which follows the "
           "role-playing design of CAMEL (Li et al., 2023). Its agents analyse the source code without executing "
           "it, a reliance on static analysis that its authors list among the threats to validity, and it was "
           "compared with Slither, Mythril and other tools on a labelled dataset and on real-world projects with "
           "gpt-3.5-turbo and gpt-4o (Wei et al., 2025). Beyond contracts, LLM agents have been used for "
           "penetration testing (Deng et al., 2024) and to exploit known vulnerabilities of real systems "
           "autonomously (Fang et al., 2024), which shows both what such agents can do and how many calls they "
           "consume. Table 1 summarises representative detection studies.")

    lit1 = [
        ["", "Luu et al., 2016", "EVM bytecode", "Symbolic execution", "Oyente",
         "Detected transaction-order and timestamp dependence, mishandled exceptions, reentrancy",
         "Path explosion; bytecode-level reports are hard to map to source"],
        ["", "Tsankov et al., 2018", "Solidity contracts", "Pattern checking over extracted facts", "Securify",
         "Compliance and violation patterns give sound guarantees for listed properties",
         "Limited to the encoded patterns"],
        ["", "Tikhomirov et al., 2018", "Solidity source", "XPath patterns on an XML form", "SmartCheck",
         "Fast, broad syntactic coverage", "Many false positives; no semantics"],
        ["", "Feist et al., 2019", "Solidity source", "Static analysis on SlithIR", "Slither",
         "Fast detectors used widely in practice", "Rule-based; misses logic bugs"],
        ["", "Durieux et al., 2020", "Tool evaluation", "Empirical study", "Nine tools, SmartBugs",
         "Curated set of 69 labelled contracts; large-scale tool comparison",
         "Tools together miss most labelled bugs"],
        ["", "Ghaleb and Pattabiraman, 2020", "Tool evaluation", "Bug injection", "SolidiFI",
         "Systematic measure of missed injected bugs", "Injected bugs differ from organic ones"],
        ["", "Zhang et al., 2023", "Audit contest bugs", "Empirical study", "Web3Bugs",
         "Most exploitable bugs are functional", "Labels per project, not per file"],
        ["", "Zheng et al., 2024", "DApp projects", "Dataset from audit reports", "DAppSCAN",
         "Large set of real weaknesses with project context", "Many weaknesses outside tool categories"],
        ["", "Zhuang et al., 2020", "Benchmark contracts", "Graph neural network", "Contract graphs + GNN",
         "Learned detector for reentrancy, timestamp and loop bugs", "Needs labelled data per bug type"],
        ["", "Liu et al., 2023", "Benchmark contracts", "GNN + expert patterns", "Hybrid detector",
         "Combines learned features with security patterns", "Patterns written by hand"],
        ["", "David et al., 2023", "Real contracts", "LLM prompting", "General chat LLMs",
         "Early large look at LLMs as auditors", "High false-positive rate"],
        ["", "Hu et al., 2023", "Benchmark contracts", "Two-stage LLM (auditor, critic)", "GPTLens",
         "Critic step reduces false positives", "Several calls for every contract"],
        ["", "Sun et al., 2024", "DeFi projects", "LLM scenario matching + static confirmation", "GPTScan",
         "Static checks of GPT's candidates remove many false positives", "Scenario list written by hand"],
        ["", "Liu et al., 2025", "Contract properties", "LLM property generation + formal prover", "PropertyGPT",
         "Verified properties, helped by retrieval of existing ones", "Needs a prover and compilable code"],
        ["", "Ma et al., 2025", "Labelled functions", "Fine-tuned detector and reasoner + agents", "iAudit",
         "Detection with justifications chosen by ranker and critic agents", "Fine-tuning data; fixed pipeline"],
        ["", "Wei et al., 2025", "Labelled and real-world sets", "Multi-agent conversation (BA, TA)",
         "LLM-SmartAudit", "Role-based agents with targeted scenarios and consensus rounds",
         "Same fixed pipeline and cost for every contract"],
    ]
    for k, row in enumerate(lit1, 1):
        row[0] = str(k)
    P.table(["No.", "Publication", "Focus Area", "Approach", "Tools / Models", "Key Contributions", "Limitations"],
            lit1, [0.4, 0.95, 0.85, 0.85, 0.8, 1.27, 1.15],
            "Literature on smart contract vulnerability detection", size=9,
            align=["c", "l", "l", "l", "l", "l", "l"])

    P.heading("2.2 Cost-aware routing, multi-agent LLM systems and reinforcement learning", 2)
    P.para("A second line of work asks which model to call. The idea of routing each input to a part of a "
           "larger system goes back to mixture-of-experts layers, in which a learned gate sends each input to a "
           "few expert networks (Shazeer et al., 2017), and to bandit algorithms. A multi-armed bandit chooses "
           "one of several actions repeatedly and learns from the reward; UCB1 adds an optimism bonus that shrinks "
           "as an action is tried (Auer et al., 2002), and Thompson sampling draws the action according to the "
           "posterior probability that it is best (Thompson, 1933). Contextual bandits condition the choice on "
           "features of the input, with linear upper confidence bounds (Li et al., 2010; Chu et al., 2011) or "
           "linear Thompson sampling (Agrawal and Goyal, 2013). A bandit makes one choice per input and observes "
           "its reward; it does not plan a sequence of choices.")
    P.para("For language models, FrugalGPT learns a cascade in which cheap models answer first and a scorer "
           "decides when to pass the query to a more expensive one, and reported large cost reductions at similar "
           "accuracy (Chen et al., 2023). RouteLLM trains a router that chooses between a strong and a weak model "
           "from human preference data (Ong et al., 2024), and Hybrid LLM routes queries predicted to be easy to a "
           "small model (Ding et al., 2024). AutoMix lets a small model verify its own answer and routes to a larger "
           "model when the check fails (Aggarwal et al., 2024), and mixture-of-thought cascades escalate when the "
           "weak model's sampled answers disagree (Yue et al., 2024). RouterBench compares such routers on a common "
           "set of tasks and models (Hu et al., 2024). All of these treat models as ordered by strength and the "
           "output as a single answer.")
    P.para("Multi-agent systems move in the opposite direction and spend more calls to gain quality. Multi-agent "
           "debate improves factual accuracy by letting several model instances argue over rounds (Du et al., "
           "2024), and Mixture-of-Agents stacks layers of agents whose outputs are aggregated (Wang et al., 2024). "
           "General frameworks such as MetaGPT (Hong et al., 2024) and AutoGen (Wu et al., 2024) make it easy to "
           "compose many role-playing agents, and ReAct interleaves reasoning with tool calls inside one agent "
           "(Yao et al., 2023). Their cost grows with the number of agents and rounds, which is exactly the "
           "pattern of the TA mode. Toolformer showed that a model can learn when to call external tools (Schick "
           "et al., 2023), but the decision is learned inside the model, not by a separate controller with an "
           "explicit cost.")
    P.para("Reinforcement learning offers a way to learn such a controller over several steps. Deep Q-Networks "
           "learn action values with a neural network, a replay buffer and a target network (Mnih et al., 2015). "
           "PPO optimises a clipped surrogate objective that keeps policy updates small and stable (Schulman et "
           "al., 2017) and is commonly combined with generalised advantage estimation (Schulman et al., 2016); the "
           "Stable-Baselines3 library provides tested implementations of both (Raffin et al., 2021). Following "
           "pre-trained language encoders such as BERT (Devlin et al., 2019), pre-trained code models such as "
           "CodeBERT (Feng et al., 2020), GraphCodeBERT (Guo et al., 2021) and UniXcoder (Guo et al., 2022) map "
           "source code to dense vectors and can give a policy a richer view of the input than hand-made counts. "
           "Table 2 summarises these studies.")
    lit2 = [
        ["", "Chen et al., 2023", "LLM cost", "Cascade with answer scorer", "FrugalGPT",
         "Large cost savings at similar accuracy", "Single-answer tasks; models ordered by strength"],
        ["", "Ong et al., 2024", "LLM routing", "Router trained on preference data", "RouteLLM",
         "Strong/weak routing generalises across model pairs", "Two models; one answer per query"],
        ["", "Ding et al., 2024", "LLM routing", "Query-difficulty router", "Hybrid LLM",
         "Fewer calls to the large model at small quality loss", "Two models; decision before the call"],
        ["", "Aggarwal et al., 2024", "LLM routing", "Self-verification and meta-router", "AutoMix",
         "Escalates only when the small model fails its own check", "Needs a reliable self-check"],
        ["", "Yue et al., 2024", "LLM cascades", "Answer consistency of the weak model", "MoT cascades",
         "Strong-model quality at lower cost on reasoning tasks", "Needs sampled answers to agree"],
        ["", "Hu et al., 2024", "Router evaluation", "Benchmark of model outputs and costs", "RouterBench",
         "Common ground for comparing routers", "Single-answer tasks"],
        ["", "Qian et al., 2024", "Software development", "Role-playing agent chat", "ChatDev",
         "Agents in company roles build software together", "Many calls per task"],
        ["", "Hong et al., 2024", "Software development", "Standard operating procedures for agents", "MetaGPT",
         "Structured hand-offs reduce agent errors", "Fixed workflow per task"],
        ["", "Du et al., 2024", "Reasoning", "Multi-agent debate", "Several LLM instances",
         "Rounds of debate improve factuality", "Cost grows with agents and rounds"],
        ["", "Wang et al., 2024", "Generation quality", "Layered agent aggregation", "Mixture-of-Agents",
         "Combining agents beats single models", "Every query pays for every agent"],
        ["", "Schick et al., 2023", "Tool use", "Self-supervised tool-call learning", "Toolformer",
         "Model learns when to call tools", "No explicit cost model"],
        ["", "Chu et al., 2011", "Bandits", "Linear upper confidence bound", "LinUCB",
         "Regret guarantees for linear contextual bandits", "One action per input; no sequence"],
        ["", "Agrawal and Goyal, 2013", "Bandits", "Posterior sampling, linear payoffs", "Linear Thompson sampling",
         "Simple randomised exploration with guarantees", "One action per input; no sequence"],
        ["", "Mnih et al., 2015", "RL algorithm", "Q-learning with deep networks", "DQN",
         "Learns control from high-dimensional input", "Sensitive to tuning and training budget"],
        ["", "Schulman et al., 2017", "RL algorithm", "Clipped policy gradient", "PPO",
         "Stable on-policy learning", "Sample-hungry without a simulator"],
        ["", "Feng et al., 2020", "Code representation", "Bimodal pre-training", "CodeBERT",
         "Code embeddings for downstream tasks", "Not trained on Solidity specifically"],
        ["", "Guo et al., 2022", "Code representation", "Cross-modal pre-training", "UniXcoder",
         "Strong code embeddings for search and similarity", "Input limited to 512 tokens per window"],
    ]
    for k, row in enumerate(lit2, 1):
        row[0] = str(k)
    P.table(["No.", "Publication", "Focus Area", "Approach", "Method / Tool", "Key Contributions", "Limitations"],
            lit2, [0.4, 0.95, 1.0, 0.9, 0.8, 1.17, 1.05],
            "Literature on cost-aware routing, multi-agent LLM systems, RL and code representation", size=9,
            align=["c", "l", "l", "l", "l", "l", "l"])

    P.para("Table 3 places the proposed framework next to the closest routing methods and multi-agent auditors. "
           "The comparison is by design, not by accuracy, because these systems were evaluated on different tasks "
           "and data.")
    P.table(["System", "Components combined", "How components are chosen", "Uses earlier outputs",
             "Explicit cost", "Output"],
            [["FrugalGPT", "LLMs ordered by price", "Learned cascade with stop scorer", "Score of last answer",
              "Yes (budget)", "One answer"],
             ["RouteLLM, Hybrid LLM", "Strong and weak LLM", "Router before the call", "No",
              "Threshold", "One answer"],
             ["AutoMix, MoT cascades", "Small and large LLM", "Escalate when a check fails",
              "Check of cheaper answer", "Yes", "One answer"],
             ["GPTLens", "LLM auditor and critic", "Fixed two stages", "Critic sees findings", "No",
              "Ranked findings"],
             ["GPTScan", "GPT and static analysis", "Fixed pipeline", "Static checks confirm GPT's candidates",
              "No", "Logic bugs with code locations"],
             ["iAudit", "Fine-tuned models and LLM agents", "Fixed pipeline", "Ranker and critic see reasons",
              "No", "Findings with justifications"],
             ["LLM-SmartAudit", "Role-playing LLM agents", "Fixed per mode (BA or TA)",
              "Review rounds see findings", "No", "Categories with explanations"],
             ["Proposed framework", "Slither and 12 LLM agents from two model families",
              "PPO policy per contract, step by step, may stop", "Categories found so far are in the state",
              "Yes (time and tokens, price λ)", "Categories with function locations"]],
            [1.1, 1.25, 1.25, 1.15, 0.85, 0.87],
            "Position of the proposed framework among routing methods and multi-agent auditors", size=9,
            align=["l"] * 6)

    P.heading("2.3 Research Gaps", 2)
    P.para("Four gaps follow from this review. First, multi-agent LLM auditors run a fixed pipeline for every "
           "contract, so their cost is set by the design rather than by the contract, and it is rarely measured "
           "how much of that cost actually adds detections. Second, cost-aware routing has been developed for "
           "single-answer tasks with models ordered by strength; it has not been studied for security auditing, "
           "where a static analyser and LLM agents are complementary and the output is a set of categories that "
           "grows as analysers are added. Third, comparisons between LLM auditors and alternatives are often made "
           "on different contracts, with different models, or with benchmark files that name the bug in comments, "
           "which inflates LLM results; like-for-like comparisons with paired statistics, location-level scoring "
           "and a separation of offline and live results are rare. Fourth, it is not known whether a sequential "
           "policy is needed at all, or whether a bandit, a supervised router or a fixed subset would do as well, "
           "and whether a coordinator can learn when to switch between model families. This study addresses all "
           "four within a controlled evaluation.")
