# MARKET-002-I-C1 — Targeted implementation corrections (Claude)

Sentinel Labs / Subutai / MARKET-002-I-C1 · 17 December 2026 · Base candidate 1ad599c, independently reproduced (9/9 checksums, 31/31 tests, both ledger hashes). Targeted corrections only.

- Observer formulas, budgets, cooldowns, comparisons and holds are unchanged.
- No live connections, acquisition, credentials, broker access, orders or optimization.
- HFX-001 STOP. Activation NONE.

`MARKET-002-I.sha256` describes candidate 1ad599c and is **superseded** by `MARKET-002-I-C1.sha256`.

## B1 — Evidence gate before empirical comparative reporting

New functions in `report.py`:

- `comparative_report(reports, pair, key, ell)`
- `synthetic_diagnostic(...)`

The gate checks, in this order:

1. **REFUSED_SYNTHETIC** if any session is synthetic. Every fixture sets `synthetic = True`. No comparative number is returned.
2. **STOP** — reasons are listed and no D is returned — if any of these holds:
   - the rule version differs across sessions (a hash of the header's commits, constants, fees and arms);
   - arm missing-outcome rates differ by more than 5 points with any unexplained (cause-less) missing outcome;
   - placebo-adjusted session signs (D_s − placebo difference) disagree with the pooled sign in a majority of sessions.
3. **INSUFFICIENT** (counts only) if any of these holds:
   - fewer than 20 included sessions;
   - fewer than 200 resolved discordant decisions;
   - an arm's missing rate is at least 20%.
4. **REPORTABLE** otherwise: D, the realized half-width, a note that the half-width is not detection power, and "O3: none".

`synthetic_diagnostic` returns the ungated numbers, labelled "SYNTHETIC DIAGNOSTIC - not evidence". `run_synthetic` writes both, separately.

**Not enforceable in code, so they remain procedural STOP conditions:**

- presenting O1 or O2 as financial outcomes (the code emits "O3: none" everywhere);
- any directional reading of the screen;
- starting acquisition without authorization.

## B2 — 60-second latency sensitivity

Every alert now produces **two OUTCOME lines**, with `ell_s` = 30 (primary) and 60 (sensitivity):

| | ℓ = 30 | ℓ = 60 |
|---|---|---|
| t₁ | p + 30 | p + 60 |
| t₂ | p + 330 | p + 360 |
| Cutoff and write time | p + 390 | p + 420 |

**Admissibility.** Issuance stays governed by the primary rule: p ≤ 15:54:30. The sensitivity outcome is **INADMISSIBLE** when its t₂ is after 16:00:00, that is for p > 15:54:00. That line is still written at p + 420 with no measurements.

**Ordering.** OUTCOME lines with the same timestamp are ordered by referenced ALERT seq, then ℓ ascending.

**Unknown-correction censoring** uses each ℓ's own interval and cutoff.

**NOTEs.** A late correction is noted per ℓ whose cutoff has passed. The session report gives D_s for M and SA at both ℓ.

## B3 — Outcome evidence in the ledger

Each OUTCOME line, and its `placebo_outcome`, now records:

- `ell_s`, `t1_us`, `t2_us`, `cutoff_us`;
- `entry` and `exit`, each with `bid`, `ask`, `receipt_us`, `exch_us`, `age_us`, `fresh` and `valid`.

Quotes are recorded whether fresh or not, so a missing outcome carries its evidence. For example, MISSING_EXIT shows the stale exit quote's age.

## B4 — REVERSE-divergent fixture (Example 3)

The expected values were committed **before execution** in `MARKET-002-I-C1_EXAMPLE3_EXPECTED.md` (commit 460d86e).

**Construction.**

- **P** is W-like: S_A = 15.0986, Δρ = 0.
- **Q** mirrors U: d1 = 12, d2 = 3, so S_A = 14.1022 and Δρ = −1.3157.

| Arm | Fifth slot | Score |
|---|---|---|
| REMOVE | P | 15.0986 |
| RETAIN | P | (Q would be 12.7865) |
| **REVERSE** | **Q** | 15.4179 |

These selections hold for all 15 samples.

**Result: every pre-registered value was matched exactly:**

- the scores;
- the selections;
- Q at ℓ = 30: M 20.0000, signed −20.0000, SA 1, and all six O2 values;
- Q at ℓ = 60: M 20.0000, SA 0;
- P: M 0 and SA 0 at both ℓ;
- windowed session statistics: REVERSE − REMOVE gives M 4.0 and SA 0.2 at ℓ = 30, and M 4.0 and SA 0.0 at ℓ = 60; RETAIN − REMOVE gives 0.

**One deviation, disclosed and not altered.** The pre-registration said later alerts would be pending at the fixture end. In fact Q drops out of REVERSE's top 5 at 10:06:00, and REVERSE uses its sixth budget unit on **P at 10:06:14**. That alert's ℓ = 30 outcome resolves at 10:12:44, inside the fixture end of 10:13:00. The **unwindowed** session D_s(M) at ℓ = 30 is therefore 20/6 = 3.3333, not 4.0.

The pre-registered scope (alerts in [10:05:00, 10:05:15)) is now an explicit `window` argument to `session_report`. Both values are tested (`test_session_statistics`, `test_documented_deviation_unwindowed`).

## Verification

**48 tests pass** on Python 3.12.3 and 3.13 (Linux). That is 31 regression tests, adapted only where they read ℓ-specific lines or the fixture end, plus 17 new controls:

| Item | Tests |
|---|---|
| B1 | `EvidenceGate` ×8: synthetic refused; three insufficiency causes; reportable; three STOP causes |
| B2 | `LatencySensitivity` ×2: admissibility boundaries at both ℓ; ℓ = 60 cutoff and NOTEs (a cancel at the cutoff applies, at cutoff + 1 µs it does not) |
| B3 | `OutcomeEvidence` ×2: field consistency for decisions and placebos; stale-exit evidence |
| B4 | `Example3` ×5 |

**Intentional ledger hash changes.** These come from the extra ℓ = 60 OUTCOME lines, the evidence fields, and the default run end moving from 10:12:00 to the fixture end of 10:13:00 so that ℓ = 60 outcomes resolve. Primary ℓ = 30 values are unchanged.

| Fixture | 1ad599c | C1 | Lines |
|---|---|---|---|
| example1 | 210c38a5…55fb | `c3fc52494df527da6eabaacd8de6a4958e3b396f808e24f5827cd1909ba8a811` | 54 |
| example2 | 622429bb…6148 | `37371f304cb495f51edc828ffa611bee8cdfed67812aba2bfae20db32d8039bd` | 56 |
| example3 | — | `32d10b143df57fad67716933dc32083dbb3ff2a6577e42ccaa52dc5aed6b97c3` | 54 |

The hashes are identical under Python 3.12.3 and 3.13.

## Founder-local commands (Windows PowerShell 5.1, repository root)

```powershell
git fetch origin claude/market-002-i-c1; git checkout claude/market-002-i-c1
py -3.12 -m unittest -v market002.test_market002
foreach ($f in "example1","example2","example3") { py -3.12 -m market002.run_synthetic --fixture $f --out "$env:TEMP\m002_${f}_$(Get-Date -Format yyyyMMddHHmmss)" }
Get-FileHash -Algorithm SHA256 market002\*.py, MARKET-002-I-C1_*.md
```

## Remaining limitations

The MARKET-002-I report's limitations stand: synthetic message schema only; Windows byte reproducibility unverified; full-session performance unmeasured; engineered fixtures; tabulated t values; fees are assumptions; O3 is none; no evaluation authorized.

In addition:

- The gate's "logged cause" test accepts any recorded status as a cause. Whether a given cause *explains* a missing-rate gap is still a reviewer judgement.
- The placebo-sign STOP uses unweighted per-session signs. Ties (D_s = placebo difference) count as disagreement.
