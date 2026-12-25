# MARKET-CAMPAIGN-001-A | Independent challenge packet for Codex

**Send after the Version D design check, on founder dispatch.** One pass, documentary. No market data, backtest, Version D change, pilot
returns or sealed data. Read `1_ASSESSMENT.md` §3 and `3_power_simulation.py`.

**Claim under challenge (P1).** For a fixed intraday rule with a positive gross edge, a pre-signal volatility state identifies profitable
trades only if gross payoff grows faster with volatility (σ^a) than all-in cost does (σ^b).

**Try to break it:**

1. **Tautology.** Is P1 a falsifiable claim about markets, or algebra? If algebra, state the smallest empirical claim that survives.
2. **Novelty.** Name one published test of payoff and cost elasticity *jointly*, on a fixed rule, with a state known before the signal. One
   suffices to downgrade P1.
3. **Identifiability.** The state uses the same 30-minute window that defines the breakout level. Can σ's effect be separated from the
   selection of breakouts and from hour of day?
4. **Mechanism.** Check b ≈ 2/3 from microstructure invariance at fixed volume. Does it apply within one instrument through time?
5. **Power.** Rerun or rederive the table. Does any defensible test confirm a filter near break-even with about 8,400 events? If so, my HOLD
   is wrong.
6. **Gate.** Is "SUPPORTED and at least 2 bp gross" sound, or does choosing P1 on D's result bias a test on overlapping 2016–2023 data?
7. **Ranking.** Should P2 or P3, or none, rank first?

**Return:** for each item CONFIRMED, REFUTED or UNRESOLVED with one reason; then one line: **RETAIN HOLD / STOP P1 / RAISE P1**.
Activation NONE.
