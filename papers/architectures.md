# 🏗️ Agent Architectures & Frameworks

16 papers beyond the ones in [the main list](../README.md#architectures), newest first. You can also [search everything at once](https://js-lee-ai.github.io/awesome-llm-agent-papers/).

- [Choose Your Moment: Selective Evolution of LLM Agents via Latent Reasoning Dynamics](https://arxiv.org/abs/2612.33056) (Yuan et al., ICLR 2027)
- [An Information Theoretic Perspective on Agentic System Design](https://arxiv.org/abs/2512.21720) (He et al., ICLR 2026) - *Estimates mutual information between a context and its summary to compare compressor models. On LongHealth, scaling the compressor from 1.5B to 7B raises accuracy by 60%, against 12% for scaling the predictor from 70B to 405B.*
- [Analytica: Soft Propositional Reasoning for Robust and Scalable LLM-Driven Analysis](https://arxiv.org/abs/2604.23072) (Cheng et al., ICLR 2026)
- [A²FM: An Adaptive Agent Foundation Model for Tool-Aware Hybrid Reasoning](https://arxiv.org/abs/2510.12838) (Chen et al., ICLR 2026)
- [Expanding the Capability Frontier of LLM Agents with ZPD-Guided Data Synthesis](https://openreview.net/forum?id=c5bf47nDx1) (Chen et al., ICLR 2026)
- [FlowSearcher: Synthesizing Memory-Guided Agentic Workflows for Web Information Seeking](https://openreview.net/forum?id=34v7DVz2l0) (Xiang et al., ICLR 2026)
- [Huxley-Gödel Machine: Human-Level Coding Agent Development by an Approximation of the Optimal Self-Improving Machine](https://openreview.net/forum?id=T0EiEuhOOL) (Wang et al., ICLR 2026, oral)
- [Multi-View Encoders for Performance Prediction in LLM-Based Agentic Workflows](https://arxiv.org/abs/2505.19764) (Trirat et al., ICLR 2026)
- [Scaling Agents via Continual Pre-training](https://arxiv.org/abs/2509.13310) (Su et al., ICLR 2026) - *Adds continual pre-training on synthesized agent data before post-training a 30B deep research model. With the same fine-tuning data, BrowseComp-en rises from 28.6% to 39.9%, but BrowseComp-zh (43.3%) stays below DeepSeek-V3.1 (49.2%).*
- [Textual Equilibrium Propagation for Deep Compound AI Systems](https://arxiv.org/abs/2601.21064) (Chen et al., ICLR 2026)
- [Agent Skill Acquisition for Large Language Models via CycleQD](https://arxiv.org/abs/2410.14735) (Kuroki et al., ICLR 2025)
- [AgentRefine: Enhancing Agent Generalization through Refinement Tuning](https://arxiv.org/abs/2501.01702) (Fu et al., ICLR 2025)
- [Learn-by-interact: A Data-Centric Framework for Self-Adaptive Agents in Realistic Environments](https://arxiv.org/abs/2501.10893) (Su et al., ICLR 2025) - *Synthesizes agent trajectories from documentation, then rewrites the instructions to match what the agent did. Training on this data lifts Codestral-22B on WebArena from 4.7% to 24.2%, but generation and filtering need many LLM calls.*
- [Proactive Agent: Shifting LLM Agents from Reactive Responses to Active Assistance](https://arxiv.org/abs/2410.12361) (Lu et al., ICLR 2025) - *Trains models to offer help unprompted, using 6,790 events and a reward model fitted to human accept or reject labels. Fine-tuned Qwen2-7B reaches 66.47% F1 against 64.60% for GPT-4o, yet about half of its offers are false alarms.* [[code](https://github.com/thunlp/ProactiveAgent)]
- [Simulating Human-like Daily Activities with Desire-driven Autonomy](https://arxiv.org/abs/2412.06435) (Wang et al., ICLR 2025)
- [Lemur: Harmonizing Natural Language and Code for Language Agents](https://arxiv.org/abs/2310.06830) (Xu et al., ICLR 2024, spotlight)
