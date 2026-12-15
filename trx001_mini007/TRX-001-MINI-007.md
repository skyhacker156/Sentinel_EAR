# TRX-001-MINI-007: observer memory × feedback-latency factorial | Findings

Claude, 2026-12-15. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-007". **Exploratory only. Not verification.** No V1 seeds, historical acquisition or production amendment. HFX-001 STOP and all holds preserved. Activation NONE.

## Provenance

- **Pre-execution declaration:** `PLAN.md` and `mini007.py`, pushed at 8fdd6e3555bb60f4febb77127db3256c9e9b1ab0 (05:40:03 UTC) before execution.
- **Executed code** sha256 cdb08bc2…fdb94a0, identical to the committed file. One run: `run_c7498w9vzpymdc39p6jnhz6yks`, **COMPLETE: 9/9 world-seeds, 735.4 s of 1,200 s**, two concurrent single-threaded children. No re-run or fix.
- **Tables:** from the read-only `tabulate.py` in `tables.txt`.
- **Fits:** 225, all optimal (EFF-C).
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0. **Deviation:** CPython 3.13.18 (declared).
- **Reuse check:** in all 9 world-seeds, the six cells that coincide with MINI-006 reproduced its prediction hashes byte for byte: SBA_H, RH30 at nat, and RH120 at d00, d30, d60 and nat.

**Arms.** In arms d00, d30 and d60 an outcome becomes visible at min(g_j, t_j + d). **These are PRIVILEGED:** they reveal outcomes before departure. **nat** is the only causal arm. Memory τ ∈ {15, 30, 60, 120, 240} min. 20 cells per world-seed.

## Answer

**Yes. In these worlds memory and latency interact systematically, and every pre-declared interaction contrast in the reversal world has the same sign in all three seeds.** Faster feedback increases the advantage of short memory over long memory.

- **World-level interaction** IC_d = [Δ(15, d) − Δ(240, d)] − [Δ(15, nat) − Δ(240, nat)] (World C; every CI excludes 0):

  | Arm | IC_d |
  |---|---|
  | d00 | +0.154 to +0.179 |
  | d30 | +0.087 to +0.118 |
  | d60 | +0.069 to +0.084 |

- **Event-level interaction on the first-240-minute cumulative excess** (negative means short memory gains relatively more): d00 −49 to −51, d30 −39 to −41, d60 −27 to −31 minutes per event.
- **Latency effect at fixed memory** (C, Δ for d00 against nat): +0.56 to +0.63 for τ = 15–60, +0.50 to +0.55 for τ = 120, and +0.39 to +0.45 for τ = 240. Latency matters most for short-to-medium memory.

## 1. Pre-change predictive benefit (C, pre-change bin, Δ against SBA_H)

- It is positive in every cell.
- It falls with latency at every memory: for τ = 30, from +0.39–0.46 at d00 to +0.17–0.28 at nat.
- It peaks at τ = 30–60 and is lowest at τ = 240 in every column.

## 2. Post-change inversion (C)

| Memory | d00 | d30 | d60 | nat |
|---|---|---|---|---|
| **Magnitude** (minimum post-change ρ) |||||
| τ = 15 | **+0.10 to +0.25** (no inversion) | −0.84 to −0.81 | −0.83 to −0.80 | −0.81 to −0.80 |
| τ = 30 | −0.34 to −0.21 | −0.86 to −0.84 | −0.85 to −0.84 | −0.84 to −0.83 |
| τ = 60 | −0.69 to −0.66 | −0.86 to −0.85 | −0.86 to −0.84 | −0.85 to −0.83 |
| τ = 120 / 240 | −0.85 to −0.80 | −0.87 to −0.85 | −0.86 to −0.84 | −0.86 to −0.83 |
| **Duration** (first post-change bin with ρ > 0; identical across seeds except where noted) |||||
| τ = 15 | 0–30 | 30–60 | 60–120 | 120–240 |
| τ = 30 | 30–60 | 60–120 | 60–120 | 120–240 |
| τ = 60 | 30–60 | 60–120 | 120–240 | 120–240 |
| τ = 120 | 60–120 | 60–120 (one seed 120–240) | 120–240 | 120–240 |
| τ = 240 | 60–120 / 120–240 | 120–240 | 120–240 | 240+ |

- **Magnitude** falls only when feedback is immediate *and* memory is short. Under natural feedback every memory inverts at −0.80 or below.
- **Duration** grows with both factors.

## 3. First-240-minute cumulative excess error per reversal (C, minutes against SBA_H; − = beneficial)

| Memory | d00 | d30 | d60 | nat |
|---|---|---|---|---|
| τ = 15 | −90 to −73 | −56 to −45 | −28 to −20 | **+3 to +9** |
| τ = 30 | −85 to −70 | −50 to −40 | −22 to −15 | **+10 to +15** |
| τ = 60 | −70 to −58 | −38 to −28 | −10 to −3 | **+20 to +27** |
| τ = 120 | −45 to −36 | −15 to −9 | **+9 to +14** | **+28 to +35** |
| τ = 240 | −13 to −8 | **+9 to +16** | **+24 to +30** | **+25 to +32** |

**Boundary consistency (measure 7):** the beneficial/harmful sign map is **identical in all three seeds in all 20 cells**. The boundary runs along the anti-diagonal: a cell is harmful once latency plus memory is long enough. **Under natural feedback every memory is harmful after a reversal**, least so at τ = 15.

## 4. Recovery time (C, first post-change bin with Δ ≥ 0)

- **The pattern tracks inversion duration.** τ = 15: 0–30 (d00), 30–60 (d30), 60–120 (d60), 120–240 (nat). τ = 120 and 240 under natural feedback: 240+.
- **The trade-off under natural feedback:**
  - short memory is more harmful immediately: in the 0–30 bin, τ = 15 is −1.04 to −1.44 against −0.57 to −0.83 for τ = 240;
  - but it recovers sooner: in the 120–240 bin, τ = 15 is +0.69 to +0.99 against −0.33 to −0.41 for τ = 240.

## 5. Stable-world predictive cost and negative control

- **World B (stable).**
  - Every cell is significantly beneficial against SBA_H in all seeds (+0.27 to +0.66).
  - Against τ = 120 at the same latency, short memory has a consistent stable-world cost: τ = 15 is −0.06 to −0.11 at nat and −0.02 to −0.05 at d00. τ = 240 costs −0.03 to +0.00; τ = 60 is within ±0.02.
  - B's interaction contrast is positive at d00 (+0.058 to +0.081, CIs exclude 0) and not significant at d30 and d60.
- **World A (null).**
  - Every cell is within ±0.012 minutes.
  - At d00 only, short memories show small non-significant gains (+0.007 to +0.012 for τ = 15). This is consistent with privileged immediate feedback exposing short-range residual autocorrelation, and it vanishes under natural feedback.
  - The only CIs excluding 0 are τ = 120 and 240 at −0.001 to −0.002 minutes.

## 6. Interaction summary

- **In C,** short memory dominates long memory at every latency: at nat, τ = 15 and 30 give +0.25 to +0.31 against τ = 240's +0.09 to +0.11. The gap widens as feedback gets faster, as the IC contrasts show.
- **In B,** the same direction holds at d00, but under slower feedback memory differences are small and favour τ = 60–120.
- **No winner is selected and no law is fitted.**

## 7. Pre-change alignment against later inversion and recovery (descriptive only)

- **Alignment rises with memory and with faster feedback:** pre-change ρ goes from 0.43–0.46 (τ = 15, nat) to 0.63–0.64 (τ = 120–240, d00).
- **Across the 20 cells,** Spearman of pre-change ρ against:
  - cumulative excess: −0.14, −0.50, −0.37;
  - recovery bin: −0.22, −0.53, −0.43;
  - inversion end bin: −0.05, −0.37, −0.38;
  - inversion magnitude: −0.16, +0.04, −0.14.

  Higher alignment therefore did **not** go with greater inversion or slower recovery across cells, because faster feedback raises alignment *and* speeds recovery.
- **Within a fixed latency** (for example nat), longer memory raises alignment and also raises later harm (cumulative excess +3 to +9 at τ = 15 against +25 to +32 at τ = 240).
- The association therefore depends on which factor varies. **It is confounded by design and not causally isolated.**

## Cost

- Per world-seed: 132.9–179.7 s with two concurrent; 25 fits 110.8–157.6 s; build 8.6–12.0 s.
- Peak RSS ≤ 0.69 GB.
- Aggregate 735.4 s.

## Limits and status

- **Limits:**
  - RH only (no EST, no monitor);
  - one fold, three paired seeds per world, one generator family;
  - change processes chosen a priori;
  - bins are descriptive without multiplicity control;
  - the bootstrap excludes fitting variance;
  - the privileged arms are counterfactual.
- **Status:** nothing here changes the frozen TRX-001-B-FC / EFF-C protocol, V1 or historical scoring. No memory or latency is recommended.

## Files

- `PLAN.md`, `mini007.py`: pre-declared.
- `tabulate.py`, `tables.txt`: read-only tabulation.
- `run/summary.json`, `run/ledger.json`, `run/seed_*.json`: complete per-seed outputs, including reuse flags.
- `SHA256SUMS`.

**Reproduce:** `MINI006_RUN=<repo>/trx001_mini006/run python mini007.py`, then `python tabulate.py run`.
