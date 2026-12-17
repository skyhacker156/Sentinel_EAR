Verdict: PARTIALLY DISTINCT
No existing published research, open-source repository, or documented commercial system verified in this assessment implements the complete eight-part combination of SUBUTAI — PRIOR-001-G as a unified experimental apparatus. In particular, the combination of:
 * Simultaneous retain, remove, and reverse treatments of a single incremental price-response correction on a shared baseline,
 * Identical attention budgets with independent decision histories under prospective delayed-outcome evaluation,
 * Separation of selection and timing effects,
 * Pre-resolution detection of deteriorating or inverted observer reliability, and
 * Explicit manual execution latency plus transaction-cost constraints
is not rendered redundant by prior art. At the same time, the constituent pieces are heavily decomposed across mature literatures: online learning with experts and drift detection handle reliability tracking; market microstructure and ABIDES handle discrete-event latency and order-book mechanics; Amihud-style illiquidity handles price-response scaling; and shadow-trading labs handle non-executing evaluation against fills.
Capability Coverage Matrix
| Requirement | Closest Prior-Art Families | Coverage Status |
|---|---|---|
| 1. Deterministic observers on identical point-in-time data | Replay engines, shadow-trading harnesses, River streaming pipelines | Strong (separately) |
| 2. Shared baseline + single incremental price-response correction | Feature-ablation suites, Amihud-scaled factor models | Moderate (mostly static/offline) |
| 3. Simultaneous retain / remove / reverse treatments | Causal/counterfactual replay, adversarial sign-flip tests | Low as a co-scheduled 3-arm observer panel |
| 4. Identical attention budgets, independent histories | Multi-armed/sleeping-expert allocations, isolated sim agents | Low–Moderate |
| 5. Prospective delayed-outcome evaluation | Shadow ledgers, forward-return evaluators | Moderate–Strong |
| 6. Separation of selection vs. timing effects | Brinson-style attribution, execution-shortfall decomposition | Moderate (rarely inside live observer panels) |
| 7. Pre-resolution reliability / inversion detection | ADWIN/DDM drift detectors, tracking-error/sign-agreement monitors | Low–Moderate (usually lag realization) |
| 8. Explicit manual latency + transaction costs | ABIDES network/queue latency, worst-fill shadow ledgers | Moderate–Strong (usually automated/API-paced) |
Ten Closest Precedents
1. csnyder256/shadow-options-trading-lab (ATLAS)
 * Verified source & publication date: GitHub repository (csnyder256/shadow-options-trading-lab); snapshot/topic metadata shows active work in 2024–2026 (no single formal release date verified in search snippets).
 * Methodological overlap: Runs multiple strategies in unison against live market data in a mechanically non-executing shadow mode, writing append-only ledgers and grading fills conservatively (worst-fill discipline) rather than optimistic midpoints.
 * Material differences: Targets options contracts and anti-peeking/ledger integrity rather than a controlled retain/remove/reverse treatment of one price-response correction, explicit selection-vs.-timing attribution, or human-paced manual latency modeling.
 * Redundancy: No.
 * Replacement potential: Partial — useful only as an architectural reference for hard non-execution boundaries and append-only shadow accounting, not as a replacement for SUBUTAI's experimental arms.
2. ABIDES / abides-jpmc-public (Agent-Based Interactive Discrete Event Simulation)
 * Verified source & publication date: Byrd, Hybinette, & Balch, ABIDES: Towards High-Fidelity Market Simulation for AI Research (arXiv:1904.12066, April 26, 2019); open-source repositories abides-sim/abides and jpmorganchase/abides-jpmc-public (public snapshot June 2025).
 * Methodological overlap: Multi-agent discrete-event market simulator with configurable pairwise message/network latencies, exchange matching mechanics, and isolated agent populations.
 * Material differences: Simulates endogenous market clearing and automated/RL agents rather than holding a fixed point-in-time feed with simultaneous retain/remove/reverse observer treatments or pre-resolution sign-inversion alarms.
 * Redundancy: No.
 * Replacement potential: Partial — can substitute for synthetic microstructure/latency stress tests, not for SUBUTAI's controlled treatment matrix.
3. River (online-ml/river)
 * Verified source & publication date: Open-source Python streaming ML library (online-ml/river, merging creme and scikit-multiflow; documentation snapshots from 0.9.0 onward, actively maintained).
 * Methodological overlap: Single-pass streaming evaluation (predict_one / learn_one), online metrics, pipelines, and concept-drift detectors.
 * Material differences: Built for general streaming ML and drift detection, not financial execution latency, transaction-cost constraints, selection-vs.-timing decomposition, or coordinated retain/remove/reverse observer cohorts.
 * Redundancy: No.
 * Replacement potential: Partial — viable for auxiliary drift/telemetry primitives, not for the orchestration or attribution layer.
4. Amihud (2002) — Illiquidity and Stock Returns
 * Verified source & publication date: Yakov Amihud, Illiquidity and Stock Returns: Cross-Section and Time-Series Effects, Journal of Financial Markets (working paper 2000; published 2002).
 * Methodological overlap: Quantifies price-response per unit of trading volume (|return| / dollar volume), grounding empirical price-impact/illiquidity scaling.
 * Material differences: Cross-sectional/time-series asset-pricing metric; contains no multi-observer shadow apparatus, treatment reversal, attention budgets, or latency/timing separation.
 * Redundancy: No.
 * Replacement potential: None as a system; usable only as a baseline liquidity/impact scalar.
5. Prediction with Expert Advice & Sleeping/Specialist Experts Literature
 * Verified source & publication date: Foundational online-learning formalisms (Littlestone & Warmuth 1994; Cesa-Bianchi & Lugosi 2006; specialist/defensive forecasting extensions such as arXiv:0902.4127, 2009; ongoing minimax/anytime work through 2026).
 * Methodological overlap: Tracks multiple experts under shared or restricted availability/activation ("sleeping" experts) and compares cumulative/relative loss.
 * Material differences: Abstract loss minimization generally assumes realized outcomes and lacks explicit retain/remove/reverse sign treatments, manual execution latency, and microstructure cost accounting.
 * Redundancy: No.
 * Replacement potential: Low — informs weighting/auditing math rather than replacing the harness.
6. Latency-Optimal Execution & Shadow Price of Latency Literature
 * Verified source & publication date: Market-microstructure latency/slippage studies (e.g., The Shadow Price of Latency, ResearchGate/working-paper record 349831719).
 * Methodological overlap: Models how execution delays degrade fill quality relative to transaction costs and order-book movement.
 * Material differences: Focuses on optimal order placement under automated/colocation delays rather than multi-arm observer ablation or pre-resolution reliability inversion detection.
 * Redundancy: No.
 * Replacement potential: Low.
7. Adaptive Markets Hypothesis (AMH) Literature
 * Verified source & publication date: Andrew W. Lo, The Adaptive Markets Hypothesis, Journal of Portfolio Management (30th Anniversary Issue, 2004).
 * Methodological overlap: Frames strategy survival, regime-dependent decay, and crowding/negative feedback across competing market participants.
 * Material differences: Conceptual/macroeconomic framework with no software harness, treatment-reversal protocol, or deterministic observer-budget specification.
 * Redundancy: No.
 * Replacement potential: None.
8. Position-Aware Trading & Module Ablation Systems (e.g., FinPos)
 * Verified source & publication date: FinPos: A Position-Aware Trading Agent System (arXiv:2510.27251v2, January 2026).
 * Methodological overlap: Pairs stateful position tracking with component-removal ablation studies.
 * Material differences: Post-hoc/offline module ablations on agent architectures rather than live simultaneous retain/remove/reverse treatments of a single price-response term with manual-latency attribution.
 * Redundancy: No.
 * Replacement potential: Low.
9. Execution-Guided Counterfactual Replay & Temporal Interventions
 * Verified source & publication date: Execution-Guided Counterfactual Synthesis in Temporal Graphs (arXiv:2609.11170v2, September 2026).
 * Methodological overlap: Uses replay/intervention edits (including timing shifts and deletions) to test frozen predictors.
 * Material differences: Graph/temporal-reasoning domain; lacks financial shadow ledgers, cost/latency constraints, and observer-cohort reliability monitoring.
 * Redundancy: No.
 * Replacement potential: Low.
10. Shadow-Mode vs. Paper-Trading Evaluation Frameworks
 * Verified source & publication date: Practitioner/engineering literature (e.g., Referential Labs, Backtesting vs Paper Trading, May 2026).
 * Methodological overlap: Highlights point-in-time capture, slippage/spread gaps, and execution-timing divergence between backtests and shadow runs.
 * Material differences: Operational guidance rather than a controlled causal/ablation experiment with sign-reversal arms or pre-resolution inversion diagnostics.
 * Redundancy: No.
 * Replacement potential: Low.
Novelty Stress-Test & Build-vs.-Buy Takeaway
 * Strongest invalidate-novelty attack: A reviewer could argue SUBUTAI is "just factorial feature/sign ablation wired into a shadow backtester with drift alerts." That attack holds only if your retain/remove/reverse arms are run sequentially on static logs without shared attention budgets, independent histories, or explicit latency/cost accounting.
 * Where novelty survives: Co-anchoring three-way sign/presence treatments on one price-response correction inside budget-matched, history-independent shadow observers, paired with selection-vs.-timing decomposition and pre-resolution inversion signals.
 * Practical build boundary: Keep SUBUTAI's orchestration, treatment ledger, and attribution logic internal; borrow only isolated primitives (append-only shadow discipline, streaming drift stats, or synthetic latency checks) where they do not distort point-in-time determinism.
