# ANTIHYDRA-006-A-C1 | Change ledger

| Document | Path | Commit | SHA-256 |
|---|---|---|---|
| Original (unchanged) | `antihydra-006-a/ANTIHYDRA-006-A.md` | `dbacfff037ef337af79dd4b36c62de969a83063f` | `0d4e9f4722575edd6e4f2acabfd2e05b36c185ca2d736c503e4b50b4955d0d43` |
| Derivative | `antihydra-006-a-c1/ANTIHYDRA-006-A-C1.md` | this branch | see `SHA256SUMS` |
| Basis (cited as V§n) | `antihydra-006-a-v/ANTIHYDRA-006-A-V.md` | `94d2bc8e4692224f7d904826d82ebc8abdef33ab` | `b9c8768c8856c8bcdbb41732d0c75bcc5456b37b74e15f34d1f5355ec2f49043` |

Anything not listed below is unchanged word for word. To see every edit, run
`git diff --no-index antihydra-006-a/ANTIHYDRA-006-A.md antihydra-006-a-c1/ANTIHYDRA-006-A-C1.md`.

| Item | Correction | Where | Basis |
|---|---|---|---|
| 1 | Withdrew the claim that no bounded phase-state representation exists. The explicit recursion is now described only by what it uses, and whether a bounded representation exists is left open. The depth count is labelled as the cost of this implementation, and "cannot run ahead of the orbit" is limited to this implementation. | Summary 3 and 5; §2 "What the explicit recursion uses"; §7; §8 "Not shown" | V§7 |
| 2 | The image-in-window filter is kept in both progressions, and T5 now states its empty-set convention. Retention is a stated hypothesis of Lemmas 3.3 and 3.4, and the one-unit drop limit assumes it. Loss of the sole qualifying deepest member at Lₙ is added to the even-step exceptions. "Ratchet" is replaced by sufficient conditions, with no general monotonicity conclusion. The 163 counts are relabelled as destination observations. | Opening paragraph; summary 2; "Why not" (ADMIT); T5; Lemmas 3.3–3.4; §3 consequence; §6 rows 4 and 7; §7; §8 | V§1–2 |
| 3 | Recorded the 11 power-of-three triggers (n = 39, 41, 54, 56, 58, 79, 102, 162, 170, 171, 188). None was a decrease, and no two-level jump occurred. This replaces "no edge cases". | Summary 2; §3 consequence; §6 new last row; §8 | V§2 |
| 4 | Kept D₁₄₃ = 27, at a safe step, as an exact finite counterexample to all-index bounds with C ≤ 26. | Summary 5; §4 status; §6 row 1; §8 | V§4 |
| 5 | Eventual uniform boundedness is stated as unresolved. Removed "implausible on proven grounds". "False for C ≤ 26" is limited to the all-index version. | Summary 5; "Why not" (COUNTEREXAMPLE); §4 status and verdict; §8 | V§4, V§6 |
| 6 | Withdrew the global claims "strictly stronger than survival" and "the converse fails". Kept the local distinctions: an additional test at steps with kₙ < n, and step 143, which is safe but fails the C = 26 test. | Summary 5; "Why not" (HOLD); §4 "In words" and verdict; §5(d) and its last paragraph; §7 | V§6 |
| 7 | The positivity-versus-reachability comparison is limited to steps with Jₙ ≥ 1 and stated for current safety. It is a comparison of ceilings that claims neither attainment nor a characterization of the safe prefix. Removed "that 1 is the conjecture". | Opening paragraph; summary 4; Theorem 3.2; §6 row 5 | V§3 |
| 8 | The tail bound excludes only late final-run starts, and it is vacuous after halting. Safety of the prefix is required, including early runs that finish after the cutoff. Removed the "eventual survival" wording. g(n) < G(n) is marked as a hypothesis. Theorem 4.1 is stated for integral C, with kₙ > n automatic. | Summary 5; Theorem 4.1; Theorem 5.1(b) and (c); required inequalities; finite exceptions; §8 | V§5 |
| 9 | Qualified the 005-B adjudication as requested: CRT count and exact translate mean; full-period existence under N_{L,B} > 0; L = 40 for the step-40 comparison; the depth identity and local consequences kept, without endorsing the global strictness of 005-B Theorem 3(e); no reclassification. | Header; new §9 | V§8 |

**Header and paths (no mathematical change)**
- The title and provenance paragraph identify the file as a derivative.
- The return line shows the closure classification set by the dispatch, STOP — NO INDEPENDENT LEVERAGE ESTABLISHED.
  It notes the original label and states that STOP is a research decision, not an impossibility theorem.
- File references point to `antihydra-006-a/`, where `check.py` is unchanged.
- The trigger list and the 158-pair count are attributed to V§2.

**Unchanged:** the notation, T1–T4, Propositions 2.1–2.2, Theorem 3.1 with its data, the running records, the N(C)
table, the lineage, and §6 rows 2, 3 and 6.

No new mathematical claims, computations, experiments or interpretations are introduced.
