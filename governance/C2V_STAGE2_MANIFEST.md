# BRIDGE-001-B-C2-V — Stage 2 reconciliation manifest

**Open only after your Stage 1 assessment is committed** (see SL-GOV-BLIND-FIRST-001).
Pinned before Stage 1 begins. Activation NONE.

## Released material

| # | Item | Location | SHA-256 |
|---|---|---|---|
| R1 | Methodological review of C1 (recovered verbatim) | `gemini/methodological-returns` @ `db647ce12b790fefd90f7e126db0d397c8dd2f54`, `BRIDGE001B_C1_GEMINI_METHODOLOGICAL_RETURN.md` | `2b08b550388e853fc7014b0bee33701dd43709d540b084e4435d86762a6b0a5c` |
| R2 | Methodological review of C2 | `gemini/methodological-returns` @ `eb1c935ab362c865187b3126b2c9dd84045d7d8b`, `BRIDGE001B_C2_GEMINI_METHODOLOGICAL_RETURN.md` | `1cc894bd055c28b1d6888e8efceadd4de35cedfead210ac0d7ed3e33e143c39f` |
| R3 | Author adjudication of C2 | `claude/bridge-001-b-c2` @ `f367c7b31c0105c09ef721ca9a32e323b2169f6b`, `BRIDGE-001-B-C2_ADJUDICATION.md` | `a6b4b8f4c6b0f659095aa337fea58ffcd90c8eb89fc9e35aa78c22f5a7d5db82` |
| R4 | Author adjudication of C1 (§1 rulings and §3, withheld from Stage 1) | same commit, `BRIDGE-001-B-C1_ADJUDICATION.md` | `b40153f06ef6dabfa15e4b63c4a427e58ac6de8af0b1adf9a3f335b14a8bb6fd` |
| R5 | Author comparison of R1 to C2 | `claude/bridge-001-b-c1-return` @ `78f7a41f12c940b5b06c7968cdec832d2d1d56c4`, `BRIDGE-001-B-C1-RETURN_AUTHOR_NOTE.md` | `b540fec2ea61c0e973e7120eebb105b588cdbc121c9312d3d14757df2fb4ea03` |
| R6 | Author BTS field check | same commit as R3, `BRIDGE-001-B-C1-F_FIELD_CHECK.md` | `99a01d4cea46f06f32b4a543b721187e1b256aeb11cd61927d7b5c74915ab041` |
| R7 | C2 header lines 1–6 and the superseded placeholder | same commit as R3, `BRIDGE-001-B-C2_SPEC.md` (full file) `3d195c42…`; `BRIDGE001B_C1_GEMINI_RETURN_PENDING.md` | `1f0b46f645938e25750dec03555fb4ce81abfeed3867bd7436b6692de421e087` |

## Reconciliation questions

1. Compare your Stage 1 findings with R1 and R2. Where they differ, which is
   correct, and why?
2. Does C2 respond to each finding in R1?
3. **Secondary-metric restriction.** R1 asks whether the threshold could be tuned
   on the worst-case competing-event metric. Determine from the Stage 1 packet
   whether the specification prevents this, and whether any gap is blocking.
4. **Manuscript item V11** (`claude/sentinel-methods-001`, candidate
   `b192d696eaeecf4f3b5b3286161edb1791d36534`, freeze `9bb945a1…`): does R1
   support the statements quarantined in the methods note (claims ledger L6;
   §6.3)? State whether the quarantine can be lifted.
5. Assess R5 as an author document. Note any point where it overstates or
   understates.
6. List each change of judgment from Stage 1 to the final verdict, with its
   cause.

## Final return

Return PASS or HOLD for design readiness, not acquisition authorization. Commit
the final return, the change-of-judgment list and checksums to
`codex/bridge-001-b-c2-v`, citing the Stage 1 commit.
