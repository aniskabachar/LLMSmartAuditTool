"""Front matter, introduction and literature review."""

from content_a2 import introduction, literature  # noqa: F401
from results_data import key_numbers, pv

TITLE = ("Adaptive Cost-Aware Reinforcement Learning for Coordinating LLM Agents and Static Analysis in "
         "Smart Contract Vulnerability Detection")


def front(P):
    P.title(TITLE)
    P.para("Aniska Bachar, Dr. Shiwani Gupta, Mrs. Seema Nagrani", align="center", space_after=0)
    P.para("Department of Artificial Intelligence and Machine Learning, Thakur College of Engineering and "
           "Technology, Mumbai, India", align="center", size=11, space_after=0)
    P.para("Corresponding author: Aniska Bachar", align="center", size=11, space_after=10)

    P.para("**Abstract**")
    P.labelled("Purpose:",
               "Multi-agent large language model (LLM) auditors such as LLM-SmartAudit find smart contract "
               "vulnerabilities by sending every contract through the same fixed set of agents and review rounds. "
               "This is expensive, and much of the spending adds little to what one well-chosen agent would have "
               "found. This study asks whether a learned coordinator can decide, contract by contract, which "
               "analysers to run and when to stop, so that detection quality is kept while the number of LLM "
               "tokens falls sharply.")
    k = key_numbers()
    c, cu, ce = k["dev_c"], k["uni_c"], k["ext_c"]
    P.labelled("Design / Methodology / Approach:",
               "Analyser selection was framed as an episodic decision process and solved with Proximal Policy "
               "Optimization (PPO). The coordinator chooses among 13 analysers: the Slither static analyser, the "
               "six targeted specialist agents and three broad-analysis agents of the base framework (run on "
               "gpt-oss-120b), and three agents on a second model family (Qwen 3.8 27B). Its reward is the gain "
               "in detection score minus a normalised price on time and tokens. Replies of every analyser were "
               "collected once and replayed, so all methods are compared on identical outputs. The coordinator was "
               "compared with the base framework's modes, every single analyser, the best fixed subset, three "
               "bandits, a Deep Q-Network, cost-sensitive greedy selection, supervised routers and a per-contract "
               "oracle, using project-grouped five-fold cross-validation with five seeds, project-clustered "
               "bootstrap intervals, two-sided tests with Holm correction, and evaluation at category and "
               "function-location level. It was further tested on a 365-contract set, on the base paper's own "
               "benchmark with overlapping training contracts removed, and in live audits of 96 unseen contracts.")
    P.labelled("Findings:",
               f"On 269 development contracts the coordinator scored {k['dev']['score']:.3f} ± {k['dev_sd']:.3f}, "
               f"above the base Targeted Analysis mode ({k['dev_ta']['score']:.3f}; Holm p "
               f"{pv(c['base TA mode (n = 3)'][4])}) with 1/{k['tok_ratio']:.0f} of its tokens, and above all "
               "bandit, DQN and greedy baselines. Its lead over the best fixed subset and the best single agent was "
               "not significant after correction, and it tied a supervised router. With code embeddings on the "
               f"365-contract set it significantly beat the best fixed subset ({k['uni']['score']:.3f} against "
               f"{k['uni_bf']['score']:.3f}; Holm p {pv(cu['best-fixed'][4])}). On the base paper's benchmark it "
               f"matched Targeted Analysis ({k['ext']['score']:.3f} against {k['ext_ta']['score']:.3f}; p = "
               f"{ce['base TA mode (n = 3)'][2]:.2f}) at {k['ext']['tokens']:,.0f} instead of "
               f"{k['ext_ta']['tokens']:,.0f} tokens per contract. Live, it did not beat the best single agent "
               f"({k['live']['score']:.3f} against {k['live_q']['score']:.3f}).")
    P.labelled("Practical Implications:",
               "Audit teams can obtain the accuracy of a multi-round multi-agent audit for about the cost of one "
               "LLM call per contract and set the cost-accuracy balance with one price parameter. Because precision "
               "is moderate and safe contracts are often flagged, the tool should assist, not replace, a human "
               "auditor.")
    P.labelled("Originality/Value:",
               "Unlike one-shot LLM routers and cascades, the coordinator chooses analysers sequentially from the "
               "findings so far over a hybrid static-and-LLM pool, and it is evaluated against a published "
               "multi-agent auditor on that auditor's own benchmark under a controlled, leakage-checked protocol "
               "that separates the benefit of reinforcement learning from that of a supervised router.")
    P.labelled("Keywords:",
               "Smart contracts, Vulnerability detection, Large language models, Multi-agent systems, "
               "Reinforcement learning, Proximal Policy Optimization, Cost-aware routing.")


