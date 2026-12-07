"""
paper/refs.py

Reference list as data, formatted as APA 7 (paper/build_paper.py) or IEEE (paper/build_ieee.py).
In-text citations are written in APA form in the content files, e.g. "(Luu et al., 2016)" or
"Durieux et al. (2020)"; the IEEE builder replaces them with [n] in order of first appearance,
using KEY = (first author's surname, year).

Every entry is a published work known to the authors; verify details (pages, DOI) against the
publisher's page before submission.
"""

from __future__ import annotations

# kind: conf | journal | arxiv | book | web | report
R = [
    dict(a=[("Aggarwal", "P."), ("Madaan", "A."), ("Anand", "A."), ("Potharaju", "S. P."), ("Mishra", "S."),
            ("Zhou", "P."), ("Gupta", "A."), ("Rajagopal", "D."), ("Kappaganthu", "K."), ("Yang", "Y."),
            ("Upadhyay", "S."), ("Faruqui", "M."), ("Mausam", "")], y=2024,
         t="AutoMix: Automatically mixing language models", kind="conf",
         v="Advances in Neural Information Processing Systems 37 (NeurIPS 2024)",
         vi="Advances in Neural Information Processing Systems (NeurIPS)", url="https://arxiv.org/abs/2310.12963"),
    dict(a=[("Atzei", "N."), ("Bartoletti", "M."), ("Cimoli", "T.")], y=2017,
         t="A survey of attacks on Ethereum smart contracts (SoK)", kind="conf",
         v="Principles of Security and Trust (POST 2017), Lecture Notes in Computer Science, vol. 10204",
         vi="Principles of Security and Trust (POST), LNCS vol. 10204", pp="164–186", pub="Springer"),
    dict(a=[("Breiman", "L.")], y=2001, t="Random forests", kind="journal", v="Machine Learning",
         vol="45", no="1", pp="5–32"),
    dict(a=[("Brown", "T."), ("Mann", "B."), ("Ryder", "N."), ("Subbiah", "M."), ("Kaplan", "J. D."),
            ("Dhariwal", "P.")], etal=True, y=2020, t="Language models are few-shot learners", kind="conf",
         v="Advances in Neural Information Processing Systems 33 (NeurIPS 2020)",
         vi="Advances in Neural Information Processing Systems (NeurIPS)", pp="1877–1901"),
    dict(a=[("Buterin", "V.")], y=2014, kind="web",
         t="A next-generation smart contract and decentralized application platform",
         v="Ethereum white paper", url="https://ethereum.org/en/whitepaper/"),
    dict(a=[("Chen", "H."), ("Pendleton", "M."), ("Njilla", "L."), ("Xu", "S.")], y=2020,
         t="A survey on Ethereum systems security: Vulnerabilities, attacks, and defenses", kind="journal",
         v="ACM Computing Surveys", vol="53", no="3", pp="Article 67"),
    dict(a=[("Chen", "L."), ("Zaharia", "M."), ("Zou", "J.")], y=2023, kind="arxiv",
         t="FrugalGPT: How to use large language models while reducing cost and improving performance",
         arx="2305.05176"),
    dict(a=[("David", "I."), ("Zhou", "L."), ("Qin", "K."), ("Song", "D."), ("Cavallaro", "L."), ("Gervais", "A.")],
         y=2023, t="Do you still need a manual smart contract audit?", kind="arxiv", arx="2306.12338"),
    dict(a=[("Devlin", "J."), ("Chang", "M.-W."), ("Lee", "K."), ("Toutanova", "K.")], y=2019, kind="conf",
         t="BERT: Pre-training of deep bidirectional transformers for language understanding",
         v="Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational "
           "Linguistics (NAACL-HLT)", vi="Proc. NAACL-HLT", pp="4171–4186"),
    dict(a=[("Du", "Y."), ("Li", "S."), ("Torralba", "A."), ("Tenenbaum", "J. B."), ("Mordatch", "I.")], y=2024,
         t="Improving factuality and reasoning in language models through multiagent debate", kind="conf",
         v="Proceedings of the 41st International Conference on Machine Learning (ICML 2024), PMLR 235",
         vi="Proc. 41st Int. Conf. Machine Learning (ICML)"),
    dict(a=[("Durieux", "T."), ("Ferreira", "J. F."), ("Abreu", "R."), ("Cruz", "P.")], y=2020, kind="conf",
         t="Empirical review of automated analysis tools on 47,587 Ethereum smart contracts",
         v="Proceedings of the 42nd International Conference on Software Engineering (ICSE 2020)",
         vi="Proc. 42nd Int. Conf. Software Engineering (ICSE)", pp="530–541", pub="ACM"),
    dict(a=[("Efron", "B."), ("Tibshirani", "R. J.")], y=1993, t="An introduction to the bootstrap", kind="book",
         pub="Chapman & Hall/CRC"),
    dict(a=[("Feist", "J."), ("Grieco", "G."), ("Groce", "A.")], y=2019, kind="conf",
         t="Slither: A static analysis framework for smart contracts",
         v="2019 IEEE/ACM 2nd International Workshop on Emerging Trends in Software Engineering for Blockchain "
           "(WETSEB)", vi="Proc. IEEE/ACM 2nd Int. Workshop Emerging Trends Softw. Eng. Blockchain (WETSEB)",
         pp="8–15", pub="IEEE"),
    dict(a=[("Feng", "Z."), ("Guo", "D."), ("Tang", "D."), ("Duan", "N."), ("Feng", "X."), ("Gong", "M."),
            ("Shou", "L."), ("Qin", "B."), ("Liu", "T."), ("Jiang", "D."), ("Zhou", "M.")], y=2020, kind="conf",
         t="CodeBERT: A pre-trained model for programming and natural languages",
         v="Findings of the Association for Computational Linguistics: EMNLP 2020",
         vi="Findings of the Association for Computational Linguistics: EMNLP", pp="1536–1547"),
    dict(a=[("Ferreira", "J. F."), ("Cruz", "P."), ("Durieux", "T."), ("Abreu", "R.")], y=2020, kind="conf",
         t="SmartBugs: A framework to analyze Solidity smart contracts",
         v="Proceedings of the 35th IEEE/ACM International Conference on Automated Software Engineering (ASE 2020)",
         vi="Proc. 35th IEEE/ACM Int. Conf. Automated Software Engineering (ASE)", pp="1349–1352", pub="ACM"),
    dict(a=[("Ghaleb", "A."), ("Pattabiraman", "K.")], y=2020, kind="conf",
         t="How effective are smart contract analysis tools? Evaluating smart contract static analysis tools "
           "using bug injection",
         v="Proceedings of the 29th ACM SIGSOFT International Symposium on Software Testing and Analysis "
           "(ISSTA 2020)", vi="Proc. 29th ACM SIGSOFT Int. Symp. Software Testing and Analysis (ISSTA)",
         pp="415–427", pub="ACM"),
    dict(a=[("Guo", "D."), ("Lu", "S."), ("Duan", "N."), ("Wang", "Y."), ("Zhou", "M."), ("Yin", "J.")], y=2022,
         kind="conf", t="UniXcoder: Unified cross-modal pre-training for code representation",
         v="Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics (ACL 2022)",
         vi="Proc. 60th Annu. Meeting Assoc. Computational Linguistics (ACL)", pp="7212–7225"),
    dict(a=[("Hong", "S."), ("Zhuge", "M."), ("Chen", "J."), ("Zheng", "X."), ("Cheng", "Y."), ("Zhang", "C.")],
         etal=True, y=2024, kind="conf",
         t="MetaGPT: Meta programming for a multi-agent collaborative framework",
         v="International Conference on Learning Representations (ICLR 2024)",
         vi="Int. Conf. Learning Representations (ICLR)"),
    dict(a=[("Hu", "S."), ("Huang", "T."), ("İlhan", "F."), ("Tekin", "S. F."), ("Liu", "L.")], y=2023, kind="conf",
         t="Large language model-powered smart contract vulnerability detection: New perspectives",
         v="2023 5th IEEE International Conference on Trust, Privacy and Security in Intelligent Systems and "
           "Applications (TPS-ISA)", vi="Proc. 5th IEEE Int. Conf. Trust, Privacy and Security in Intelligent "
           "Systems and Applications (TPS-ISA)", pub="IEEE", url="https://arxiv.org/abs/2310.01152"),
    dict(a=[("Jiang", "B."), ("Liu", "Y."), ("Chan", "W. K.")], y=2018, kind="conf",
         t="ContractFuzzer: Fuzzing smart contracts for vulnerability detection",
         v="Proceedings of the 33rd ACM/IEEE International Conference on Automated Software Engineering (ASE 2018)",
         vi="Proc. 33rd ACM/IEEE Int. Conf. Automated Software Engineering (ASE)", pp="259–269", pub="ACM"),
    dict(a=[("Jolliffe", "I. T."), ("Cadima", "J.")], y=2016, kind="journal",
         t="Principal component analysis: A review and recent developments",
         v="Philosophical Transactions of the Royal Society A", vol="374", no="2065", pp="20150202"),
    dict(a=[("Kalra", "S."), ("Goel", "S."), ("Dhawan", "M."), ("Sharma", "S.")], y=2018, kind="conf",
         t="ZEUS: Analyzing safety of smart contracts",
         v="Network and Distributed System Security Symposium (NDSS 2018)",
         vi="Proc. Network and Distributed System Security Symp. (NDSS)"),
    dict(a=[("Li", "G."), ("Hammoud", "H. A. A. K."), ("Itani", "H."), ("Khizbullin", "D."), ("Ghanem", "B.")],
         y=2023, kind="conf",
         t="CAMEL: Communicative agents for \"mind\" exploration of large language model society",
         v="Advances in Neural Information Processing Systems 36 (NeurIPS 2023)",
         vi="Advances in Neural Information Processing Systems (NeurIPS)"),
    dict(a=[("Li", "L."), ("Chu", "W."), ("Langford", "J."), ("Schapire", "R. E.")], y=2010, kind="conf",
         t="A contextual-bandit approach to personalized news article recommendation",
         v="Proceedings of the 19th International Conference on World Wide Web (WWW 2010)",
         vi="Proc. 19th Int. Conf. World Wide Web (WWW)", pp="661–670", pub="ACM"),
    dict(a=[("Liu", "Z."), ("Qian", "P."), ("Wang", "X."), ("Zhuang", "Y."), ("Qiu", "L."), ("Wang", "X.")],
         y=2023, kind="journal",
         t="Combining graph neural networks with expert knowledge for smart contract vulnerability detection",
         v="IEEE Transactions on Knowledge and Data Engineering", vol="35", no="2", pp="1296–1310"),
    dict(a=[("Luu", "L."), ("Chu", "D.-H."), ("Olickel", "H."), ("Saxena", "P."), ("Hobor", "A.")], y=2016,
         kind="conf", t="Making smart contracts smarter",
         v="Proceedings of the 2016 ACM SIGSAC Conference on Computer and Communications Security (CCS)",
         vi="Proc. ACM SIGSAC Conf. Computer and Communications Security (CCS)", pp="254–269", pub="ACM"),
    dict(a=[("Mossberg", "M."), ("Manzano", "F."), ("Hennenfent", "E."), ("Groce", "A."), ("Grieco", "G."),
            ("Feist", "J."), ("Brunson", "T."), ("Dinaburg", "A.")], y=2019, kind="conf",
         t="Manticore: A user-friendly symbolic execution framework for binaries and smart contracts",
         v="Proceedings of the 34th IEEE/ACM International Conference on Automated Software Engineering (ASE 2019)",
         vi="Proc. 34th IEEE/ACM Int. Conf. Automated Software Engineering (ASE)", pp="1186–1189", pub="IEEE"),
    dict(a=[("NCC Group", "")], org=True, y=2018, kind="web",
         t="DASP – Decentralized Application Security Project: Top 10 of 2018", url="https://dasp.co"),
    dict(a=[("Nikolić", "I."), ("Kolluri", "A."), ("Sergey", "I."), ("Saxena", "P."), ("Hobor", "A.")], y=2018,
         kind="conf", t="Finding the greedy, prodigal, and suicidal contracts at scale",
         v="Proceedings of the 34th Annual Computer Security Applications Conference (ACSAC 2018)",
         vi="Proc. 34th Annu. Computer Security Applications Conf. (ACSAC)", pp="653–663", pub="ACM"),
    dict(a=[("Ong", "I."), ("Almahairi", "A."), ("Wu", "V."), ("Chiang", "W.-L."), ("Wu", "T."),
            ("Gonzalez", "J. E."), ("Kadous", "M. W."), ("Stoica", "I.")], y=2024, kind="arxiv",
         t="RouteLLM: Learning to route LLMs with preference data", arx="2406.18665"),
    dict(a=[("OpenAI", "")], org=True, y=2025, kind="arxiv", t="gpt-oss-120b & gpt-oss-20b model card",
         arx="2508.10925"),
    dict(a=[("Paszke", "A."), ("Gross", "S."), ("Massa", "F."), ("Lerer", "A."), ("Bradbury", "J."),
            ("Chanan", "G.")], etal=True, y=2019, kind="conf",
         t="PyTorch: An imperative style, high-performance deep learning library",
         v="Advances in Neural Information Processing Systems 32 (NeurIPS 2019)",
         vi="Advances in Neural Information Processing Systems (NeurIPS)", pp="8024–8035"),
    dict(a=[("Pedregosa", "F."), ("Varoquaux", "G."), ("Gramfort", "A."), ("Michel", "V."), ("Thirion", "B."),
            ("Grisel", "O.")], etal=True, y=2011, kind="journal", t="Scikit-learn: Machine learning in Python",
         v="Journal of Machine Learning Research", vol="12", pp="2825–2830"),
    dict(a=[("Perez", "D."), ("Livshits", "B.")], y=2021, kind="conf",
         t="Smart contract vulnerabilities: Vulnerable does not imply exploited",
         v="Proceedings of the 30th USENIX Security Symposium", vi="Proc. 30th USENIX Security Symp.",
         pub="USENIX Association"),
    dict(a=[("Qian", "C."), ("Liu", "W."), ("Liu", "H."), ("Chen", "N."), ("Dang", "Y."), ("Li", "J.")],
         etal=True, y=2024, kind="conf", t="ChatDev: Communicative agents for software development",
         v="Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024)",
         vi="Proc. 62nd Annu. Meeting Assoc. Computational Linguistics (ACL)"),
    dict(a=[("Raffin", "A."), ("Hill", "A."), ("Gleave", "A."), ("Kanervisto", "A."), ("Ernestus", "M."),
            ("Dormann", "N.")], y=2021, kind="journal",
         t="Stable-Baselines3: Reliable reinforcement learning implementations",
         v="Journal of Machine Learning Research", vol="22", no="268", pp="1–8"),
    dict(a=[("Schick", "T."), ("Dwivedi-Yu", "J."), ("Dessì", "R."), ("Raileanu", "R."), ("Lomeli", "M."),
            ("Hambro", "E."), ("Zettlemoyer", "L."), ("Cancedda", "N."), ("Scialom", "T.")], y=2023, kind="conf",
         t="Toolformer: Language models can teach themselves to use tools",
         v="Advances in Neural Information Processing Systems 36 (NeurIPS 2023)",
         vi="Advances in Neural Information Processing Systems (NeurIPS)"),
    dict(a=[("Schulman", "J."), ("Moritz", "P."), ("Levine", "S."), ("Jordan", "M."), ("Abbeel", "P.")], y=2016,
         kind="conf", t="High-dimensional continuous control using generalized advantage estimation",
         v="International Conference on Learning Representations (ICLR 2016)",
         vi="Int. Conf. Learning Representations (ICLR)"),
    dict(a=[("Schulman", "J."), ("Wolski", "F."), ("Dhariwal", "P."), ("Radford", "A."), ("Klimov", "O.")],
         y=2017, kind="arxiv", t="Proximal policy optimization algorithms", arx="1707.06347"),
    dict(a=[("Shazeer", "N."), ("Mirhoseini", "A."), ("Maziarz", "K."), ("Davis", "A."), ("Le", "Q."),
            ("Hinton", "G."), ("Dean", "J.")], y=2017, kind="conf",
         t="Outrageously large neural networks: The sparsely-gated mixture-of-experts layer",
         v="International Conference on Learning Representations (ICLR 2017)",
         vi="Int. Conf. Learning Representations (ICLR)"),
    dict(a=[("Sun", "Y."), ("Wu", "D."), ("Xue", "Y."), ("Liu", "H."), ("Wang", "H."), ("Xu", "Z."), ("Xie", "X."),
            ("Liu", "Y.")], y=2024, kind="conf",
         t="GPTScan: Detecting logic vulnerabilities in smart contracts by combining GPT with program analysis",
         v="Proceedings of the 46th IEEE/ACM International Conference on Software Engineering (ICSE 2024)",
         vi="Proc. 46th IEEE/ACM Int. Conf. Software Engineering (ICSE)", pub="ACM"),
    dict(a=[("Sutton", "R. S."), ("Barto", "A. G.")], y=2018, kind="book",
         t="Reinforcement learning: An introduction (2nd ed.)", pub="MIT Press"),
    dict(a=[("Tikhomirov", "S."), ("Voskresenskaya", "E."), ("Ivanitskiy", "I."), ("Takhaviev", "R."),
            ("Marchenko", "E."), ("Alexandrov", "Y.")], y=2018, kind="conf",
         t="SmartCheck: Static analysis of Ethereum smart contracts",
         v="Proceedings of the 1st International Workshop on Emerging Trends in Software Engineering for "
           "Blockchain (WETSEB)", vi="Proc. 1st Int. Workshop Emerging Trends Softw. Eng. Blockchain (WETSEB)",
         pp="9–16", pub="ACM"),
    dict(a=[("Torres", "C. F."), ("Schütte", "J."), ("State", "R.")], y=2018, kind="conf",
         t="Osiris: Hunting for integer bugs in Ethereum smart contracts",
         v="Proceedings of the 34th Annual Computer Security Applications Conference (ACSAC 2018)",
         vi="Proc. 34th Annu. Computer Security Applications Conf. (ACSAC)", pp="664–676", pub="ACM"),
    dict(a=[("Tsankov", "P."), ("Dan", "A."), ("Drachsler-Cohen", "D."), ("Gervais", "A."), ("Bünzli", "F."),
            ("Vechev", "M.")], y=2018, kind="conf", t="Securify: Practical security analysis of smart contracts",
         v="Proceedings of the 2018 ACM SIGSAC Conference on Computer and Communications Security (CCS)",
         vi="Proc. ACM SIGSAC Conf. Computer and Communications Security (CCS)", pp="67–82", pub="ACM"),
    dict(a=[("Vaswani", "A."), ("Shazeer", "N."), ("Parmar", "N."), ("Uszkoreit", "J."), ("Jones", "L."),
            ("Gomez", "A. N."), ("Kaiser", "Ł."), ("Polosukhin", "I.")], y=2017, kind="conf",
         t="Attention is all you need", v="Advances in Neural Information Processing Systems 30 (NeurIPS 2017)",
         vi="Advances in Neural Information Processing Systems (NeurIPS)", pp="5998–6008"),
    dict(a=[("Wang", "J."), ("Wang", "J."), ("Athiwaratkun", "B."), ("Zhang", "C."), ("Zou", "J.")], y=2024,
         kind="arxiv", t="Mixture-of-agents enhances large language model capabilities", arx="2406.04692"),
    dict(a=[("Wei", "J."), ("Wang", "X."), ("Schuurmans", "D."), ("Bosma", "M."), ("Ichter", "B."), ("Xia", "F."),
            ("Chi", "E."), ("Le", "Q. V."), ("Zhou", "D.")], y=2022, kind="conf",
         t="Chain-of-thought prompting elicits reasoning in large language models",
         v="Advances in Neural Information Processing Systems 35 (NeurIPS 2022)",
         vi="Advances in Neural Information Processing Systems (NeurIPS)", pp="24824–24837"),
    dict(a=[("Wei", "Z."), ("Sun", "J."), ("Zhang", "Z."), ("Zhang", "X."), ("Li", "M."), ("Hou", "Z.")], y=2025,
         kind="journal", t="LLM-SmartAudit: Advanced smart contract vulnerability detection",
         v="IEEE Transactions on Software Engineering", url="https://arxiv.org/abs/2410.09381"),
    dict(a=[("Wood", "G.")], y=2014, kind="report",
         t="Ethereum: A secure decentralised generalised transaction ledger", v="Ethereum project yellow paper"),
    dict(a=[("Wu", "Q."), ("Bansal", "G."), ("Zhang", "J."), ("Wu", "Y."), ("Li", "B."), ("Zhu", "E.")],
         etal=True, y=2024, kind="conf",
         t="AutoGen: Enabling next-gen LLM applications via multi-agent conversation",
         v="Conference on Language Modeling (COLM 2024)", vi="Proc. Conf. Language Modeling (COLM)",
         url="https://arxiv.org/abs/2308.08155"),
    dict(a=[("Yang", "A.")], etal=True, y=2025, kind="arxiv", t="Qwen3 technical report", arx="2505.09388"),
    dict(a=[("Yao", "S."), ("Zhao", "J."), ("Yu", "D."), ("Du", "N."), ("Shafran", "I."), ("Narasimhan", "K."),
            ("Cao", "Y.")], y=2023, kind="conf", t="ReAct: Synergizing reasoning and acting in language models",
         v="International Conference on Learning Representations (ICLR 2023)",
         vi="Int. Conf. Learning Representations (ICLR)"),
    dict(a=[("Zhang", "Z."), ("Zhang", "B."), ("Xu", "W."), ("Lin", "Z.")], y=2023, kind="conf",
         t="Demystifying exploitable bugs in smart contracts",
         v="Proceedings of the 45th IEEE/ACM International Conference on Software Engineering (ICSE 2023)",
         vi="Proc. 45th IEEE/ACM Int. Conf. Software Engineering (ICSE)", pp="615–627", pub="IEEE"),
    dict(a=[("Zhuang", "Y."), ("Liu", "Z."), ("Qian", "P."), ("Liu", "Q."), ("Wang", "X."), ("He", "Q.")],
         y=2020, kind="conf", t="Smart contract vulnerability detection using graph neural network",
         v="Proceedings of the 29th International Joint Conference on Artificial Intelligence (IJCAI 2020)",
         vi="Proc. 29th Int. Joint Conf. Artificial Intelligence (IJCAI)", pp="3283–3290"),
    # ── added in revision (guide feedback): verified against publisher / arXiv pages ──
    dict(a=[("Zheng", "Z."), ("Su", "J."), ("Chen", "J."), ("Lo", "D."), ("Zhong", "Z."), ("Ye", "M.")], y=2024,
         kind="journal", t="DAppSCAN: Building large-scale datasets for smart contract weaknesses in DApp projects",
         v="IEEE Transactions on Software Engineering", vol="50", no="6", pp="1360–1373"),
    dict(a=[("Liu", "Y."), ("Xue", "Y."), ("Wu", "D."), ("Sun", "Y."), ("Li", "Y."), ("Shi", "M."), ("Liu", "Y.")],
         y=2025, kind="conf",
         t="PropertyGPT: LLM-driven formal verification of smart contracts through retrieval-augmented property generation",
         v="Network and Distributed System Security Symposium (NDSS 2025)",
         vi="Proc. Network and Distributed System Security Symp. (NDSS)"),
    dict(a=[("Ma", "W."), ("Wu", "D."), ("Sun", "Y."), ("Wang", "T."), ("Liu", "S."), ("Zhang", "J."), ("Xue", "Y."),
            ("Liu", "Y.")], y=2025, kind="conf",
         t="Combining fine-tuning and LLM-based agents for intuitive smart contract auditing with justifications",
         v="Proceedings of the 47th IEEE/ACM International Conference on Software Engineering (ICSE 2025)",
         vi="Proc. 47th IEEE/ACM Int. Conf. Software Engineering (ICSE)", pp="1742–1754", pub="IEEE"),
    dict(a=[("Ding", "D."), ("Mallick", "A."), ("Wang", "C."), ("Sim", "R."), ("Mukherjee", "S."), ("Rühle", "V."),
            ("Lakshmanan", "L. V. S."), ("Awadallah", "A. H.")], y=2024, kind="conf",
         t="Hybrid LLM: Cost-efficient and quality-aware query routing",
         v="International Conference on Learning Representations (ICLR 2024)",
         vi="Int. Conf. Learning Representations (ICLR)"),
    dict(a=[("Hu", "Q. J."), ("Bieker", "J."), ("Li", "X."), ("Jiang", "N."), ("Keigwin", "B."), ("Ranganath", "G.")],
         etal=True, y=2024, kind="arxiv", t="RouterBench: A benchmark for multi-LLM routing system", arx="2403.12031"),
    dict(a=[("Yue", "M."), ("Zhao", "J."), ("Zhang", "M."), ("Du", "L."), ("Yao", "Z.")], y=2024, kind="conf",
         t="Large language model cascades with mixture of thought representations for cost-efficient reasoning",
         v="International Conference on Learning Representations (ICLR 2024)",
         vi="Int. Conf. Learning Representations (ICLR)"),
    dict(a=[("Deng", "G."), ("Liu", "Y."), ("Mayoral-Vilches", "V."), ("Liu", "P."), ("Li", "Y."), ("Xu", "Y.")],
         etal=True, y=2024, kind="conf",
         t="PentestGPT: Evaluating and harnessing large language models for automated penetration testing",
         v="Proceedings of the 33rd USENIX Security Symposium", vi="Proc. 33rd USENIX Security Symp.",
         pp="847–864", pub="USENIX Association"),
    dict(a=[("Fang", "R."), ("Bindu", "R."), ("Gupta", "A."), ("Kang", "D.")], y=2024, kind="arxiv",
         t="LLM agents can autonomously exploit one-day vulnerabilities", arx="2404.08144"),
    dict(a=[("Thompson", "W. R.")], y=1933, kind="journal",
         t="On the likelihood that one unknown probability exceeds another in view of the evidence of two samples",
         v="Biometrika", vol="25", no="3/4", pp="285–294"),
    dict(a=[("Auer", "P."), ("Cesa-Bianchi", "N."), ("Fischer", "P.")], y=2002, kind="journal",
         t="Finite-time analysis of the multiarmed bandit problem", v="Machine Learning", vol="47", pp="235–256"),
    dict(a=[("Chu", "W."), ("Li", "L."), ("Reyzin", "L."), ("Schapire", "R. E.")], y=2011, kind="conf",
         t="Contextual bandits with linear payoff functions",
         v="Proceedings of the 14th International Conference on Artificial Intelligence and Statistics (AISTATS), "
           "PMLR 15", vi="Proc. 14th Int. Conf. Artificial Intelligence and Statistics (AISTATS)", pp="208–214"),
    dict(a=[("Agrawal", "S."), ("Goyal", "N.")], y=2013, kind="conf",
         t="Thompson sampling for contextual bandits with linear payoffs",
         v="Proceedings of the 30th International Conference on Machine Learning (ICML 2013), PMLR 28",
         vi="Proc. 30th Int. Conf. Machine Learning (ICML)", pp="127–135"),
    dict(a=[("Mnih", "V."), ("Kavukcuoglu", "K."), ("Silver", "D."), ("Rusu", "A. A."), ("Veness", "J."),
            ("Bellemare", "M. G.")], etal=True, y=2015, kind="journal",
         t="Human-level control through deep reinforcement learning", v="Nature", vol="518", no="7540", pp="529–533"),
    dict(a=[("Holm", "S.")], y=1979, kind="journal", t="A simple sequentially rejective multiple test procedure",
         v="Scandinavian Journal of Statistics", vol="6", no="2", pp="65–70"),
    dict(a=[("Cohen", "J.")], y=1988, kind="book", t="Statistical power analysis for the behavioral sciences (2nd ed.)",
         pub="Lawrence Erlbaum Associates"),
    dict(a=[("Field", "C. A."), ("Welsh", "A. H.")], y=2007, kind="journal", t="Bootstrapping clustered data",
         v="Journal of the Royal Statistical Society: Series B (Statistical Methodology)", vol="69", no="3",
         pp="369–390"),
    dict(a=[("Guo", "D."), ("Ren", "S."), ("Lu", "S."), ("Feng", "Z."), ("Tang", "D."), ("Liu", "S.")], etal=True,
         y=2021, kind="conf", t="GraphCodeBERT: Pre-training code representations with data flow",
         v="International Conference on Learning Representations (ICLR 2021)",
         vi="Int. Conf. Learning Representations (ICLR)"),
]


def key(r):
    return (r["a"][0][0], r["y"])


BY_KEY = {}
for r in R:
    k = key(r)
    assert k not in BY_KEY, f"duplicate citation key {k}"
    BY_KEY[k] = r


# ── APA 7 ──
def _apa_authors(r):
    if r.get("org"):
        return r["a"][0][0]
    names = [f"{l}, {i}".strip().rstrip(",") if i else l for l, i in r["a"]]
    if r.get("etal"):
        return ", ".join(names) + ", et al."
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + ", & " + names[-1]


def apa(r):
    a = _apa_authors(r)
    a = a if a.endswith(".") else a + "."
    s = f"{a} ({r['y']}). "
    k = r["kind"]
    if k == "journal":
        s += f"{r['t']}. *{r['v']}"
        s += f", {r['vol']}*" if r.get("vol") else "*"
        s += f"({r['no']})" if r.get("no") else ""
        s += f", {r['pp']}." if r.get("pp") else "."
    elif k == "conf":
        s += f"{r['t']}. In *{r['v']}*"
        s += f" (pp. {r['pp']})" if r.get("pp") and not r["pp"].startswith("Article") else ""
        s += f". {r['pub']}." if r.get("pub") else "."
    elif k == "arxiv":
        s += f"{r['t']}. *arXiv preprint* arXiv:{r['arx']}."
    elif k == "book":
        s += f"*{r['t']}*. {r['pub']}."
    else:  # web, report
        s += f"*{r['t']}*" + (f". {r['v']}" if r.get("v") else "") + "."
    if r.get("url") and k != "arxiv":
        s += f" {r['url']}"
    return s


# ── IEEE ──
def _ieee_authors(r):
    if r.get("org"):
        return r["a"][0][0]
    names = [f"{i} {l}".strip() for l, i in r["a"]]
    if r.get("etal") or len(names) > 6:
        return names[0] + " et al."
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + ", and " + names[-1]


def ieee(r):
    a = _ieee_authors(r)
    k = r["kind"]
    s = f"{a}, “{r['t']},” "
    if k == "journal":
        s += f"*{r['v']}*"
        s += f", vol. {r['vol']}" if r.get("vol") else ""
        s += f", no. {r['no']}" if r.get("no") else ""
        if r.get("pp"):
            s += f", {r['pp'].replace('Article', 'Art.')}" if r["pp"].startswith("Article") else f", pp. {r['pp']}"
        s += f", {r['y']}."
    elif k == "conf":
        s += f"in *{r.get('vi', r['v'])}*, {r['y']}"
        s += f", pp. {r['pp']}." if r.get("pp") else "."
    elif k == "arxiv":
        s += f"*arXiv preprint arXiv:{r['arx']}*, {r['y']}."
    elif k == "book":
        s = f"{a}, *{r['t']}*. {r['pub']}, {r['y']}."
    else:
        s += (f"{r['v']}, " if r.get("v") else "") + f"{r['y']}."
    if r.get("url") and k != "arxiv":
        s += f" [Online]. Available: {r['url']}"
    return s
