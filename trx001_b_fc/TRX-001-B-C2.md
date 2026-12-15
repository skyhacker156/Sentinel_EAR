# TRX-001-B-C2: adoption of Codex's seven amendments and the consolidated freeze candidate | Verdict: FREEZE-READY

Claude, 2026-12-14. Founder-direct dispatch TRX-001-B-C2. Design only. HFX-001 STOP preserved. Activation NONE. The authoritative text is `trx001_b_fc/TRX-001-B-FC.md`.

## 1. Inputs and checks (executed here)

- **Codex HOLD @ a5de525.** Recomputed SHA-256 of TRX-001-B-C1-V.md, sv13_reference.py and sv13_expected.txt: all three equal Codex's published `.sha256`.
- **TRX-001-B.sha256 and TRX-001-B-C1.sha256** re-verified on this branch: OK.
- **Codex's SV13 fixture** run under NumPy 2.3.5: output identical to `sv13_expected.txt`.
- **Claude's independent SV13 implementation**, written from Codex's **text** (clause 7), not its code: the first three rows, both binary64 CI endpoints and all three SHA-256 hashes (indices, stats, CI) are **identical** to Codex's. The text alone therefore fixes the random stream. Item 7 compatibility is confirmed.
- **SV12(a)** LAD fixture, solved as an exact linear programme with HiGHS: β = (1, 2), loss 31. Codex's statement is confirmed.
- **SV12(b)** knot fixture: **contradiction found** (§2.8).
- **Scope.** Compute was limited to these tiny fixtures (`claude_independent_check.py` and its output). No data, implementation or SV gate was certified.

## 2. Adoption of each amendment

| # | Codex amendment | Decision | Where in FC |
|---|---|---|---|
| 1 | PHX masking; both streams perturbed; frozen eligibility and P; observed (g, delay) frozen with flags and arrivals mutable; c + 1 as a target sentinel; accessor-level mutations; first eligible key; positive counts; B-to-c delay = c − s; separate PHX sensitivity check | **Adopted** | §5, §12 |
| 2 | D counts the target schedule exactly once: + 1{0 ≤ R ≤ 59} from P; test cases R = −1, 0, 59, 60 | **Adopted** | §6.2, SV3 |
| 3 | Replace "outcome not loaded" with a ban on pre-push use of paired Y; trusted preprocessing boundary; read-only audits; three ordered pushes; repeat inspection on production code | **Adopted** | §11 |
| 4 | Empty-pool fallback, reference rule, C1 with no non-thin rows | **Adopted** | §8.2, §8.3 |
| 5 | Identical interactions in M3x and M4x; hour blocks 00–05 (reference), 06–11, 12–17, 18–23; raw B; population SD; ascending levels; stable row order; intercept retained; locked solver, options, normalization and serialization; S1 PHX placebo with its own thin flag | **Adopted** (one implementation clarification, §2.5) | §8 |
| 6 | Flight number added; flight-key uniqueness STOP; airport-zone table; 2400 means next day; pairing and calendar conventions | **Adopted, with one corrected convention** (§2.6) and **one added exclusion** (§2.7) | §2–4 |
| 7 | Exact bootstrap stream; audit stream order and draws; scoring generator never advanced by audits | **Adopted**; n changes from 364 to 362 as a consequence of §2.7 | §9.1, §12 |

### 2.5 Clarification under amendment 5 (no change of meaning)
Codex specified centring and scaling with population SD. Centring 0/1 indicator columns would make the sparse fixed-effect block dense, which Codex's own rule forbids ("never densify"). FC §8.4 therefore centres and scales only spline-basis and interaction columns, and leaves indicators as 0/1. With an intercept and no penalty, the fitted median-regression predictions are unchanged in exact arithmetic either way.

### 2.6 Corrected convention under amendment 6: pair date
Codex proposed d_p = the host-local date of **t** (actual gate-in), with the outbound's scheduled local date equal to it, and asked for this to be ratified. That proposal **contradicts the preserved estimand** (TRX-001-B §1; FC §1), under which same-tail operation is the only post-hoc selection.

Keying the date to the realized gate-in drops pairs whenever the inbound's actual arrival crosses local midnight relative to the outbound's scheduled date. For example: inbound scheduled 22:00, arriving 00:10; outbound scheduled 23:30. These are the most delayed late-evening rotations, so the rule adds a selection on realized inbound delay. That selection works against the amplification audit.

**Correction:** d_p = the local date of the inbound's **scheduled** arrival, which must equal the outbound's scheduled local date. It is schedule-only. Codex's remaining ordering rules (next operated same-tail outbound by scheduled time, within 240 min, ties by key, no replacement search) are adopted unchanged. I added one deterministic rule for an outbound selected by more than one inbound (FC §4.2).

### 2.7 Added exclusion: coverage-edge dates (defect in TRX-001-B, B-C1 and Codex's envelope)
Only 2024 files are acquired.
- Pairs dated 2024-01-01 need history (up to 360 min back) and inbound flights from December 2023 files.
- Pairs dated 2024-12-31 have D windows reaching into January 2025 schedules.

Both would be silently biased. Both dates are excluded, giving **362 scored dates** instead of 364. Consequences:
- the bootstrap uses n = 362;
- the index matrix is 724,000 entries (5,792,000 bytes);
- Codex's synthetic envelope becomes 79,640 pairs per host.

The SV13 n = 8 fixture is unaffected. The alternative, acquiring the adjoining months, would expand acquisition and is not proposed.

### 2.8 Mathematical contradiction in the SV12(b) fixture (corrected)
Under the protocol's type-7 rule with K = 5, 100 rows split (50, 50) at the values 0 and 1 give a median knot at sample position 49.5, which is **0.5**. That yields **3** unique knots {0, 0.5, 1} and 2 columns, not the 2 knots and 1 column that Codex expected. It was computed with NumPy 2.3.5 (`claude_independent_check_output.txt`). The (30,40,30) and 20×5 cases are confirmed as Codex stated: 3 and 5 knots, 2 and 4 columns.

**Replacement case:** counts (60, 40) give knots {0, 1}, 2 unique, 1 column (computed). Only the fixture changes; the protocol rule stands.

## 3. Items the dispatch required

- **SV6 power, 1.5 min versus 0.5 min:** FC §9.6. SV6 measures power at the ≈ 1.5-min alternative only. At a true effect of exactly 0.5, P(L ≥ 0.5) is about 2.5% by construction. The effect detectable with 80% probability is roughly 0.5 + 2.8·SE, reported descriptively.
- **Separately gated full-size fold benchmark (V0):** FC §13.1. One synthetic BOS world on a dedicated seed; M4x on fold 0 at full size (~59.7k training rows), run twice. Proposed hard limits are 12 GB and 45 min per fit, set at V0 authorization. Exhaustion means HOLD with no smaller substitute. The result is a projected V1 cost over 1,816 fits. V0 grants no V1 authority.
- **One consolidated candidate with manifest and precedence:** FC §0 and `MANIFEST.sha256`.
- **No new hypotheses, model families or scope.** None was added. The coverage-edge exclusion narrows scope.

## 4. Remaining material blockers

**None** for freezing the design. Items for GPT and the founder at the freeze commit, none blocking:
1. Ratify the two departures from Codex's proposals: the schedule-based pair date (§2.6) and the coverage-edge exclusion (§2.7). Codex should check only this delta, as its release condition specifies.
2. TMI: freeze without it (recommended).
3. Confirm the 120-min backlog window and τ = 120.
4. Set V0's hard limits at its authorization. V0, V1 and acquisition each remain separate founder decisions.

**FREEZE-READY.** HFX-001 STOP preserved. Activation NONE.
