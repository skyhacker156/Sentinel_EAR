# CIA-001-A-C — Capability integration assessment (Claude)

Sentinel Labs / Subutai / CIA-001-A · 17 December 2026 · Bounded, read-only assessment. No implementation, experiments, new data, optimization, broker access or financial execution. MINI closure and HFX-001 STOP preserved. MARKET-001-D-C2 scope and its outstanding corrections are untouched. Activation NONE.

Dispatched in chat; no dispatch file. Read:

- `dispatch/market-001-d-c2` at 2a4476a (`MARKET-001-D-C2_Claude.txt`, not yet executed);
- `claude/market-001-d-c1` at 8c9f9db;
- `trx001_mini011/PLAN.md` at 250d983;
- the MINI-011-E summary at 45cb8f8 (read for APP-001-C).

## 1. Mapping

The MINI-011 framework judges a learned correction applied as b + m·z, where m = +1 retains it, 0 removes it and −1 reverses it. It scores each choice on delayed outcomes, and its key contrast is **reverse versus remove**.

In MARKET-001, the added term Δρ is the correction to A's ranking score:

| Arm | Score |
|---|---|
| Retain | S_A + Δρ (= observer B) |
| Remove | S_A (= observer A) |
| Reverse | S_A − Δρ |

**Ranking reversal is not trade reversal.** Reversing here flips the sign of the term's contribution to the *rank*, so symbols whose price response is *falling* rise up the list. Nothing in the observer has a trade direction:

- the movement is |m5|;
- Δρ is unsigned;
- there is no aggressor side, no long or short output, and no order.

A reverse arm is therefore not a short signal, a contrarian trade or a directional forecast. Any reading of it as a trade direction requires an immediate STOP (§5).

Recalibration (fitting w in S_A + w·Δρ) is excluded: it would be optimization. Only w ∈ {+1, 0, −1}.

## 2. Reusable components

- **Verified as code: none.** MARKET-001 is specification only. C1 is frozen and C2 is dispatched but unanswered. RADAR-LITE pieces were reviewed as patterns, not verified for equities.
- **Verified as documentary precedent (MINI-011-E, closed):**
  - the decision precedence, under which incomplete evidence or failed controls give HOLD;
  - mandatory reverse controls;
  - the paired comparison of reverse against remove;
  - keeping performance recovery separate from attribution;
  - one launch, no retries.

  These are reused as rules only. No MINI code, seeds, generator, classifier or bootstrap is reused, and MINI is not reopened.
- **Reusable unchanged from C1, subject to C2:**
  - the receipt clock;
  - eligibility, warm-up and resets;
  - the qualification stream, budget and cooldown;
  - the outcome "useful at h" with its recency test;
  - episodes and one-to-one credit;
  - the exposure denominator E;
  - append-only point-in-time publication.

  The reverse arm is a third, independent observer on the same stream, with its own budget. It cannot change A's or B's outputs, so the frozen A/B comparison stays intact.

## 3. Point-in-time information requirements

**At each publication p:**

- S_A, Δρ and the three arm ranks, computed only from receipts up to p;
- Δρ edge validity under C2. A missing middle edge sets Δρ = 0, which makes retain, remove and reverse identical for that symbol at p. Those publications must be logged as *indistinguishable*, not counted as agreement.

**A retain/remove/reverse disposition at decision time τ** may use only alerts whose outcomes are resolved by τ:

- useful@h needs p + h ≤ τ, with corrections as of p + h;
- episode credit needs the episode to have ended (or been censored) by τ.

**Every arm is logged at every publication**, including arms that are not "active". This keeps the three arms comparable later without reconstruction.

## 4. Delayed outcome availability

| Outcome | Available at |
|---|---|
| useful@15/30/60 | p + h, plus the correction cutoff at p + h |
| Episode credit | Episode end. This is unbounded within the session, and censored at 16:00 or at a gap. |
| Per-session counts and E | The close |
| Empirical screens (E1–E3 analogues) | Accumulated sessions only, after a separate authorization |

No disposition can be made intra-session from episode credit. The earliest possible disposition uses useful@30 only.

## 5. Smallest falsifiable hypothesis

> **H-R:** On the same stream and exposure, the reverse arm earns no more useful-and-credited alerts per hour than the remove arm.
>
> D30(reverse − remove) ≤ 0

**What falsifies it:** D30(reverse − remove) ≥ +1/h, using the same provisional threshold as MARKET-001, untuned. That outcome means Δρ's sign is mismatched: it helps when subtracted.

**Reliability, the incremental part:** the retain/remove/reverse ordering identified on an earlier, predeclared block of sessions must hold on the next block without refitting. If it flips, Δρ is unreliable across conditions.

This reuses MINI's reverse-versus-remove contrast exactly, and needs no new feature, weight or threshold.

## 6. Immediate STOP conditions

- Any change to A/B formulas, budget, comparisons, the frozen C1 sections or C2 scope.
- Any signed or directional quantity: invented aggressor labels, a tick test, long/short output, or treating a reverse rank as a trade direction.
- Any disposition using an outcome or episode not resolved at decision time.
- Any fitted weight, recalibration, threshold change or parameter sweep.
- Any reuse of MINI code or seeds, or any reopening of MINI.
- Arms sharing budget or state so that one arm alters another's output.
- Any route to broker, account, orders or data acquisition. HFX-001 STOP holds.
- The base specification failing synthetic correctness, or C2 remaining unresolved when the integration specification is frozen.

## Verdict

**ADMIT** for a separate integration specification only. It must be pinned on the resolved C2 commit and drafted after C2 returns, adding exactly one reverse arm with H-R, the block-persistence check and the STOP list above.

**What would change this to STOP:** C2 failing to resolve its blockers, or any requirement that the reverse arm carry a trade direction.
