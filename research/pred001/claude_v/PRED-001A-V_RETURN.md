# PRED-001A-V — Claude independent verification return

**Verdict: STOP for prospective validation of the BTC displayed-liquidity (depth-sign) result.**
**Data integrity and pipeline: PASS.** These are separate findings. The archive and script are sound; the OP01 evidence does not single out BTC depth sign as a hypothesis worth freezing.

Base pin: `gpt/pred-001a` @ `ae11f4f037b17886eba8a96ad94afa73261e74b0` (`research/pred001/`).
Scope: offline, one archive (OP01). No optimization, no parameter changes, no acquisition, no broker access, no execution. All historical holds (P2, P3, BB-001..004, ORC-001/002, VANISH-001, HALF-LIFE-001) unchanged.

## Independently executed vs static review

**Independently executed (Claude, this branch):**
- SHA-256 of `raw(10).jsonl` = `d5076ef34e28b2ae092a45d00ec59c2fe27ab6b8101eec0e7aa195d5cd7f2c4f`, matches README and `pred001_feasibility.json`.
- Author script re-executed as written: output identical to published `pred001_feasibility.json` on every key (sha256, counts, start, end, diagnostics, rows).
- Independent parser and row builder (`pred001a_v_verify.py`, stdlib only, no code reused) rebuilt all 34 rows; flow, depth and outcome values identical to published.
- Trade-ID coverage, maker/taker convention, clock-lag, snapshot-age, per-cell hit rates, exact tests and multiplicity (all below).

**Static review only (read, not separately tested):** the choice of grid anchor, 30 s lookback, 60 s horizon, ±1 bp neutral band and 5 s freshness cap. These were taken as given; no alternatives were run (by instruction).

## Methodological findings

1. **Causal alignment — PASS.** Features at decision time t use only frames *received* at or before t, and the snapshot's exchange time must also be ≤ t. Flow uses matches received in (t−30, t]. The outcome mid is the last quote received ≤ t+60. Minimum receive-minus-exchange lag across all three symbols is 0.208 s (none negative), so no evidence of clock inversion. Note: the feature lookback at t+60 overlaps the previous outcome window — serial dependence, not leakage.
2. **Maker/taker — PASS.** Coinbase `match.side` is the maker side; the script signs maker-sell as positive (taker buying). Confirmed empirically: `ticker.side` (taker) is opposite `match.side` in 8478/8478 BTC, 1186/1186 ETH, 866/866 SOL matched trade IDs.
3. **Trade-ID coverage — PASS.** 0 duplicates, 0 internal gaps for all three symbols. First match ID = first heartbeat `last_trade_id` + 1, and the last heartbeat ID ≤ last match ID, so no missing trades at the edges either.
4. **Freshness — PASS, with a construct caveat.** 5 s cap on both receive and exchange age. BTC maximum snapshot age 0.38 s; ETH and SOL up to about 4.4 s, and data-driven abstention dropped 5/14 ETH and 3/14 SOL grid points. **Caveat:** ticker messages fire only on trades, so "displayed liquidity" is top-of-book size *immediately after the last trade*, not a continuous L1 book. That makes depth imbalance mechanically coupled to which side was just hit. Any successor must name this construct correctly or use a level-2/L1 quote channel.
5. **Non-overlapping outcomes — PASS within symbol, FAIL as independent sample.** 60 s outcomes on a 60 s grid are endpoint-adjacent and non-overlapping. But there are only 14 grid points in 897 s, and BTC/ETH/SOL share the same timestamps, so cross-symbol rows are not independent observations.
6. **Neutral outcomes.** ±1 bp band. BTC has 2 neutrals, both under depth-negative; the script's "hits/coverage" counts them as misses (9/14). Excluding neutrals: 9/12.
7. **Abstentions.** Depth sign effectively never abstains (it is zero only at exact equality). Agreement abstains about half the time. Abstention does not inflate the BTC depth figure.
8. **Baseline comparability — weak.** The window drifted up: always-up scores 8/12 non-neutral BTC outcomes. Depth sign scores 9/12, one hit better than the naive baseline on the same sample. The 2×2 is depth+ → up 5/5, depth− → up 3, down 4. Fisher exact one-sided p = 0.071 (two-sided 0.081).
9. **Selection / multiplicity — decisive.** 12 feature×symbol cells were examined; BTC depth is the best of them. Bonferroni-adjusted p ≈ 0.85. Depth sign points the *other way* on ETH (2/8) and SOL (2/6). The early/late split (4/7, 5/7) is not a holdout, because the rule was singled out after the whole window was seen.

## Verdict rationale

The pipeline is clean and reproducible, so OP01's numbers are what they say. But "BTC depth sign" is one cell out of 12, beats an always-up baseline by one observation, has n = 12 with unadjusted p ≈ 0.07, and reverses on the two other symbols. Freezing it as *the* prospective hypothesis would promote noise selected from a single window. OP01 provides no evidence of predictive advantage, consistent with BB-004 FINAL and HALF-LIFE-001.

## What would change this

- A successor that is framed as a **new pre-registered hypothesis, not validation of OP01**, which: includes all three symbols with direction stated in advance; uses an always-up/drift baseline and a momentum-conditioned baseline; states the neutral-band handling and abstention rule; and is powered in advance. Exact one-sided binomial (α = 0.05, 80% power, against 0.5; computed by Claude): 23 non-neutral observations if the true hit rate were 0.75, and 158 if it were 0.6. The always-up baseline above shows that 0.5 is itself too generous a null in a trending window.
- Naming the measured construct honestly (post-trade top-of-book size) or switching to a continuous quote channel. That would need separately authorized code, so it is not proposed here.
- Any such recording needs separate founder authorization. Nothing is authorized by this return.

## Artifacts

- `research/pred001/claude_v/pred001a_v_verify.py` — standalone verifier, stdlib only. Run: `python pred001a_v_verify.py 'raw(10).jsonl' pred001_feasibility.json`. Executed once by Claude; exit 0; all outputs as stated above.
