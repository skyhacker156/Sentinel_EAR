SL-KNOW-001-C · DRAFT · Bounded consolidation: early inference, reliability bounds, observer inversion, accelerated research
Grades: SL-K E0–E4 (Sentinel_Labs 6798b59). M = proof (E-scale N/A). Commits in Sentinel_EAR unless stated. Not independently reviewed. Holds preserved; HFX-001 STOP; Activation NONE.

1 EARLY INFERENCE FROM INCOMPLETE PROCESSES
M · Before any target outcome is released, decision-time information cannot fix retain/remove/reverse: a two-world pair makes each of retain and reverse uniquely optimal; removal is minimax-regret but not a neutral default (OBS-001-C c80b518).
M · In the MINI generator: UNIDENTIFIABLE before release and from persistence alone; identifiable in the limit after releases under stationarity (finite-sample unknown); identifiable from the full law only with privileged information (OBS-002-C 7a543ac).
M · Pending ages cannot rule out an action prospectively; only the outcome range can. In a fixed past group exact sup/inf bounds give an earliest guaranteed decision (OBS-003-C 1f95cae; Gemini cross-read 86a3764).
M · Individual pending ages add nothing over counts at support level, or under the full law with history; open with frozen features only; holds only if the simulator structure is true (OBS-004-C aa23379; Gemini 86a3764).

2 MATHEMATICAL RELIABILITY BOUNDARIES
M · A claim about a future holds iff the earliest attainable time over all compatible continuations clears the deadline; one attainable counterexample refutes it; sufficient bounds confirm only (BND-003-A-C 523fb49; Gemini 86a3764).
M · ACT/WAIT/ABSTAIN threshold p* = (B+c)/(A·g(t+ℓ)+B); latency and cost raise it (BND-005-A bfc2209; literature unchecked).
Empirical boundary · E2 · HFX-001: at 52.68 bp round-trip cost no BTC/USD horizon 1–24 h passes (24 h top decile 0.1010 vs ≤0.10, ~1% miss); independently recomputed (Ripeness 90215c84, verifier cc4d75d7). Negative result; scope one 90-day archive.

3 DELAYED OBSERVER SIGN INVERSION (synthetic)
E1 · MINI-008: delayed or natural feedback loses its benefit near memory+delay scale; anti-phase benefit near P120 (exploratory, 9d2a521).
E2 · MINI-009: P120-trained observer harms at P480 (B −0.211 min mean); ρ(RH,u) −0.17→+0.38 (28c73138; review 86180df3).
Negative · MINI-010 SOURCE-WEAK, preserved (70cf092e).
E2 · MINI-011 SIGN-MISMATCH DOMINANT; accepted as SL-K-0001 E2 (45cb8f82; board SL-KNOW-001-B v6). Causality unestablished; P8 and reverse-s* anomalies unexplained. Phenomenon itself is established concept shift.

4 ACCELERATED RESEARCH (early trajectory selection)
HOLD · AR-001 LCBench: no data licence; NAS-Bench-201 and PD1 STOP on task count (08e8336).
Unindexed · AR-MINI-001 E1 results not in any committed record (protocol fc996b45, impl 885def7e).
E0 · "Trajectory ranking helps early, hurts late" is a hypothesis; AR-MINI-002 HOLD on three implementation blockers (code 0171ef1; Codex e48103d). No finding.

CROSS-DOMAIN SPECULATION (not evidence)
S · Phase-lag/aliasing analogy for MINI inversion (author background, unsearched). S · TRX transfer of "accumulated incomplete recovery" to markets: not supported; MARKET-011/012 explained by within-episode oscillation and control selection (INCONCLUSIVE, 3ce8d3c).

MOST CONSEQUENTIAL UNRESOLVED QUESTION
Under what explicit, testable dependence between released and pending outcomes does a deployable decision-time signal identify the correct correction (retain/remove/reverse) before outcomes arrive, and does that hold outside the generator? Every positive result is synthetic or retrospective; the proofs show prospective identification needs exactly this link.

MISSING · Independent proof review beyond Gemini; AR-MINI-001 E1.
