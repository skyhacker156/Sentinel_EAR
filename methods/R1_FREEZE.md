# SENTINEL-METHODS-001-R1-FREEZE — Freeze record

Founder dispatch SUBUTAI — SENTINEL-METHODS-001-R1-FREEZE, 2026-12-19. Recorded by
Claude. No manuscript changes in this commit. No self-certification, experiments
or external submission. All operational holds preserved. Activation NONE.

## 1. Frozen candidate

**Candidate for independent factual verification:**
`claude/sentinel-methods-001` @ `b192d696eaeecf4f3b5b3286161edb1791d36534`.

Preserved unchanged at that commit (SHA-256 as in `MANIFEST.sha256` there):

| File | SHA-256 |
|---|---|
| `METHODS_NOTE.md` (R1) | `79831aa8d07e841b3135ffd37549375b7c35c70dc8871668071a41831b1b4bcb` |
| `CLAIMS_LEDGER.md` | `8c6bab66488fcc539de6e6dd64e46ab5ec7f74c899bac615cdabf6d31b1d75db` |
| `EVIDENCE_INDEX.md` | `430fd305bb557ad145dad40089e484de8f9f08f9883e1f0ce8db5428ba065230` |
| `VERIFICATION_REQUIREMENTS.md` | `9ee9e5b25079b96b6d0ee02c5bd9c61b1e3ad8971c00e30c0275b66859156509` |
| `reviews/METHODS-001-D_REVIEW_RETURN.md` (verbatim) | `dccfe4f76b232c7362b1e0a460db00052d11ad85616dc29d36aff6c0a9e90a98` |
| `reviews/R1_ADJUDICATION.md` (author) | `0d63de3b1c4da5e14d46e6b56bc90fca72c57037b8c3d01eb463dabf6316049c` |
| `MANIFEST.sha256` | covers the above and drafts A–C |

Later edits, if any, require a new founder dispatch and a new candidate commit.

## 2. Priority verification requirements (carried forward)

From `VERIFICATION_REQUIREMENTS.md`, to be performed by someone other than the
author:

| ID | Check |
|---|---|
| V1 | Evidence index A1: each of the 26 MINI commits (SHA, time, identity, branch, outcome) |
| V3 | MINI-008 scorecard against `9d2a5211` |
| V4 | MINI-009 effect and verdicts against `28c73138` |
| V5 | MINI-010 SOURCE-WEAK and MINI-011 SIGN-MISMATCH DOMINANT, 9/9 controls, against `70cf092e` and `45cb8f82` |
| V7 | Supervisor and entry-point code for code-enforced pins, budgets, gates and preflight (L28) |
| V11 | The C1 HOLD return, once filed, against the C2 correction (L6, L19) |
| V13 | Cited other-line verdicts and the absence of a portfolio tally (L32) |

The remaining V items stay open at their recorded priority.

**Codex queue.** Unchanged in order (CODEX-HANDOFF-001, `95c54742`). Item 4's pin
`c7506715` is superseded by this candidate, `b192d696`. Its scope narrows to the
priority checks above.

## 3. C1 evidence quarantine (preserved)

Statements resting on the Gemini C1 HOLD return (L6; §6.3, §7.3, §10.2) remain
quarantined until:
1. the verbatim return is recovered and filed unchanged; and
2. it is assessed by someone other than the author against C2
   (`f367c7b31c0105c09ef721ca9a32e323b2169f6b`).

Until then, those statements support no other claim.

## 4. Editorial consideration recorded for later adjudication (not applied)

§10.4 should distinguish three things it currently lists together:
- **(a) claim-specific falsification:** a finding that shows one ledger row false,
  e.g. V1 errors, attribution logs for L8;
- **(b) resolution of uncertainty:** a finding that turns an unknown into a known
  without refuting anything, e.g. measuring inter-model error correlation, or a
  portfolio tally;
- **(c) falsification of framework-level effectiveness:** evidence bearing on
  whether the arrangement improves research outcomes. The note makes no such
  claim, so this would need a comparative design and cannot come from re-checking
  the record.

To be taken up only in a future revision dispatch.
