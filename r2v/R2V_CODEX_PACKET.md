# SENTINEL-METHODS-001-R2-V — Codex factual verification packet (low compute)

Candidate (frozen): `claude/sentinel-methods-001` @
`dfb41d738aafde823e54aef6597f53e99c391ec0`. Freeze record at `dc5a212f`.

**Blind-first.** This packet contains only the claims to be checked, their
sources, and retrieval commands. No author assessment, earlier review verdict or
adjudication is included, and none is needed. The claims themselves are the
artifact under check. Stage 2 is not required: no earlier assessment of these
claims exists except your own V11.

**Disclose prior exposure** (you produced C2-V, the V11 clearance and the C3.1-V
Stage 1).

**Scope.** Factual checks of the record only. No recomputation of experiments,
no review of the argument, no execution. Activation NONE.

**Output.** For each item, give PASS / FAIL / CANNOT CHECK with a one-line
reason. Commit with a checksum to `codex/methods-r2-v`.

**Compute.** About 30 `git show` / `git log` reads and no runs. V7 needs reading
two Python files.

Notation in commands: `F=claude/sentinel-methods-001@dfb41d73` means read
`git show dfb41d73:methods/<file>`.

---

### V1 — Evidence index, 26 MINI commits

- **Claim:** `EVIDENCE_INDEX.md` Appendix A1 lists 26 commits with time, Git
  identity, role branch and outcome.
- **Check:**

```
git show dfb41d73:methods/EVIDENCE_INDEX.md | grep -oE '`[0-9a-f]{40}`' | tr -d '`' | sort -u > /tmp/shas
while read s; do git log -1 --format='%H %ci %an %s' $s; done < /tmp/shas
```

- Compare each with its A1 row (time to the minute, author field, outcome in the
  commit subject).
- **PASS** if every SHA resolves and its row matches.

### V3 — MINI-008 scorecard

- **Claim:** 2 SUPPORTED, 8 MIXED; within P8 (MINI-008's own P8), a three-way
  interaction is opposite in sign.
- **Check:** `git show 9d2a5211:trx001_mini008/TRX-001-MINI-008.md`, section
  "Prediction scorecard".

### V4 — MINI-009 effect and verdicts

- **Claim:** 4/4 predictions SUPPORTED; P480 frozen harm 0.18–0.23 min across 3
  seeds; inside a ±0.5 min practical margin.
- **Check:** `git show 28c73138:trx001_mini009_e/VERDICTS.md`.

### V5 — MINI-010 and MINI-011 classifications

- **Claim A:** MINI-010 is SOURCE-WEAK, with no mechanism class.
  - **Check:**
    `git show 70cf092e:trx001_mini010_e/run/aggregate.json`, keys
    `evaluation.classification` and `evaluation.source`.
- **Claim B:** MINI-011 is SIGN-MISMATCH DOMINANT as the sole class, with 9/9
  controls passing.
  - **Check:**
    `git show 45cb8f82:trx001_mini011_e/run/terminal.json`, keys `label`,
    `classes` and `controls`.
- **Claim C:** the class definition (Appendix B) is the P1/P2/P3/P4a/P5
  conjunction.
  - **Check:**
    `git show 194c1706:trx001_mini010_p_c1/PLAN.md`, §7.1 table and §7.2–§7.3
    class rules.

### V7 — Code enforcement (ledger L28)

- **Claim:** wall-clock budgets, process-group cutoffs and a verified-evidence
  gate before verdicts are enforced in code from MINI-009-I-C1. MINI-011's
  preflight pin check runs before any seed is consumed.
- **Check (read only):**
  - `git show a36005b2:trx001_mini009/mini009.py`: search for the budget, cutoff,
    killpg or process-group handling, and the gate before verdict output;
  - `git show 3f2cb4cd:trx001_mini011/mini011.py`: the pin or preflight check and
    its position relative to run-directory claim and child start.
- **PASS** if each mechanism exists and is ordered as claimed.

### V13 — Other-line outcomes (ledger L32)

- **Claim:** these lines ended without a positive finding at the cited commits,
  and **no portfolio tally is claimed**.
- **Check:** each subject or file:

| Line | Claimed outcome | Commit |
|---|---|---|
| HFX-001 | STOP, cited in | `723bbf01` |
| CCR-002-A | STOP | `6c8da5a0` |
| MARKET-012 | INCONCLUSIVE | `3ce8d3c1` |
| DSM-001 | STOP | `7c7f1ef5` |

- Also confirm that `METHODS_NOTE.md` §9 makes no claim about the share of
  lines, by grepping "most" in §9.

### V17 — P8 definition and values (ledger L35)

- **Claim:** P8 is an exploratory consistency check, "Rem ≈ baseline_shift",
  never used by any verdict.
  - **Check:** `194c1706:trx001_mini010_p_c1/PLAN.md` §7.1, "Informational
    predictions".
- **Claim:** in MINI-011 seeds 1–3, Rem is 0.051 / 0.059 / 0.043 and
  baseline_shift is 0.265 / 0.230 / 0.244. Rem − baseline_shift is −0.214 /
  −0.171 / −0.201, with every interval upper bound below −0.10.
  - **Check:** `45cb8f82:trx001_mini011_e/run/terminal.json`, keys
    `seeds.<k>.Rem`, `.baseline_shift` and `.P8_rem_minus_drift`.

### V18 — BRIDGE STOP facts (ledger L36, L37)

- **Claim A (counterexample).** With b = 0, z = 10 and P(Y=4) = 0.51,
  P(Y=10) = 0.49:
  - the median 4 lies in remove's cell [−5, 5];
  - expected absolute losses are remove 6.94 and retain 3.06.

  Hand arithmetic is enough.
- **Claim B (eligibility).** With ℓ_T = T − A and s = D − A, ℓ_T − s = T − D < 0
  for D > T, so z = 0.
  - **Check** against the definitions in
    `git show 52b241a6:BRIDGE-001-B-C3_SPEC.md` (C3-1) and
    `git show f367c7b3:BRIDGE-001-B_DESIGN.md` §2.
- **Claim C (timeline).** Both defective inputs are present in the first design
  `de5b2ead` (§2 z definition; §5 B2 margin), and first flagged at `70d9df69`.
  - **Check:** `git log -1 --format=%ci` for each commit in `METHODS_NOTE.md`
    §6.3. Confirm that §2 and §5 of `de5b2ead:BRIDGE-001-B_DESIGN.md` contain
    them.
