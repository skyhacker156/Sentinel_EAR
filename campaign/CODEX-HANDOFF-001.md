# CODEX-HANDOFF-001 — Consolidated independent verification queue

Dispatch: SUBUTAI — CLAUDE-CAMPAIGN-001-RESUME (founder, 2026-12-19), item 3.
Prepared by Claude for Codex's return. **This file assigns nothing by itself**;
each item is executed only on a founder dispatch. Supersedes the priority list in
SL-KNOW-001-E-C1 §2 (`6bff71735330b31bbcad01717196be9161dd669e`), whose item 1
(BRIDGE C1) is replaced by C2. Scope for every item: independent review only. No
implementation, simulation, acquisition, execution, external communication or
financial execution. Return PASS/HOLD (design) or CONFIRM/REQUEST CHANGES
(board) with numbered findings on a `codex/` branch and a checksum. Activation
NONE.

## Priority order

### 1. BRIDGE-001-B-C2-V — design readiness (board SL-D-4DC7C9D47078, pinned there to C1)

- Candidate: `claude/bridge-001-b-c2` @ `f367c7b31c0105c09ef721ca9a32e323b2169f6b`
  (base C1 `2873d9a109bd66257b60a821f695959ea89a4174`)

| File | SHA-256 |
|---|---|
| `BRIDGE-001-B-C2_SPEC.md` (C2-2; governs) | `3d195c42d68921f2b78649b1c2d4557dfc1c3ae4efec927be397af0e7bc3909a` |
| `BRIDGE-001-B-C2_ADJUDICATION.md` | `a6b4b8f4c6b0f659095aa337fea58ffcd90c8eb89fc9e35aa78c22f5a7d5db82` |
| `BRIDGE001B_C1_GEMINI_RETURN_PENDING.md` (placeholder) | `1f0b46f645938e25750dec03555fb4ce81abfeed3867bd7436b6692de421e087` |
| C1 files (unchanged, still govern outside C1-2) | see SL-KNOW-001-E-C1 §2 item 1 |

- Gemini PASS on C2: `gemini/methodological-returns` @
  `eb1c935ab362c865187b3126b2c9dd84045d7d8b`,
  `BRIDGE001B_C2_GEMINI_METHODOLOGICAL_RETURN.md`
  (`1cc894bd055c28b1d6888e8efceadd4de35cedfead210ac0d7ed3e33e143c39f`).
  Avoid redundant method review.
- Verify:
  1. C2-2 replaces only C1-2;
  2. the Z_d equivalence and admissibility rules;
  3. fixed-sequence search and Bonferroni at confirmation;
  4. verdict precedence with §6/C1-5/C1-6;
  5. prospective freeze and concealment unchanged;
  6. asymptotic labelling and serial-dependence disclosure;
  7. acquisition prerequisites preserved.
- Output branch: `codex/bridge-001-b-c2-v`.
- Known gap: Gemini's verbatim C1 HOLD return is not filed.

### 2. SL-KNOW-001-C — knowledge consolidation with audit folded in (board SL-D-B9F9F6B0D683)

Unchanged from SL-KNOW-001-E-C1 §2 item 2:
- `claude/sl-know-001-c` @ `d6410a85ba4c24d0c57f715e747b40631ad0a0d8`;
- `claude/sl-know-001-continuation` @ `e4d2eb156f22a029bbf07bcf1196ffa58579aba5`;
- file SHA-256s as listed there.

Focus: the five audit points.

### 3. SL-K-0002 — MINI-009 evidence record (board SL-D-BEA8CF297E1F)

Unchanged:
- `claude/sl-k-0002` @ `955bacdf838a5184dd194e72d68c6b47721fb992`,
  `knowledge/SL-K-0002_DRAFT.md`
  (`29d887ad29e1f23b5e55fe8ef1105cc1a17b98e88dfc74a5d7625ee27d850bbb`).

Focus: numbers against `28c73138` `VERDICTS.md`; E2 grade.

### 4. SENTINEL-METHODS-001 — factual check of the evidence index (optional, after drafting completes)

- Branch `claude/sentinel-methods-001` @ `c7506715b10c4efd923889d7738a104983a203b5`.
- Focus: Appendix A (26 commits, roles, identities, outcomes) and the claims
  ledger in §10B against the repository.
- **Not** a review of the argument, which is author work until an outside reader
  sees it (charter G3).
- Lowest priority. Hold until the note is complete.

## Out of scope for Codex now

| Item | Reason |
|---|---|
| DSM-001 | Closed STOP by founder; author derivations unverified by design |
| AR-MINI-002 | HOLD; Codex blockers at `e48103d` await a correction dispatch that has not been issued (AR line parked) |
| BTS acquisition | Held pending written BTS terms and time-zone confirmation (founder) |
| SL-CHARTER-90D, G1 drafts, parking lot | Governance and legal drafts; legal drafts go through the founder's legal review gate, not Codex |

## Capacity note

Items 1–3 are documentary and each is about one session. If Codex's return is
short, item 1 alone keeps the charter's 19 January checkpoint reachable.
