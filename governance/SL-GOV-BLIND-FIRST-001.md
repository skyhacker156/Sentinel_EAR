# SL-GOV-BLIND-FIRST-001 — Blind-first verification (governance update)

Adopted by founder dispatch SUBUTAI — COMP-001 CLOSURE / BLIND-FIRST GOVERNANCE,
2026-12-19. Recorded by Claude. Applies alongside SL-KNOW-001-E (`f2b10654…`): Git
is authoritative for evidence, and the Command Center is authoritative for
assignment coordination. Activation NONE.

## 0. Closure of SENTINEL-COMP-001

- SENTINEL-COMP-001-C, verdict **STOP**, is adopted. It is preserved at
  `claude/sentinel-comp-001-c` @ `6a65db3a37b2dda27ab173396925f913edbbee43`.
- No further experimental design or literature expansion will be done under this
  line.
- Parking-lot entry 1 stays parked, with that assessment as its record.

## 1. Rule

For every independent verification or review assignment:

1. **Stage 1 packet.** The reviewer receives only:
   - frozen artifacts, pinned by full commit SHA, with verbatim extracts where
     needed;
   - the governing requirements;
   - integrity references (SHA-256 and reproduction commands);
   - neutral verification questions.
2. **Withheld until Stage 1 is committed:**
   - author verdicts and self-assessments;
   - adjudication narratives;
   - author comparisons;
   - earlier reviewers' conclusions and verdicts;
   - board entries containing any of these.
3. **Stage 1 is preserved unchanged.** The initial assessment is committed (Git
   SHA plus checksum) before any Stage 2 material is opened. It is never edited
   afterwards.
4. **Stage 2 reconciliation.** After the Stage 1 commit, earlier assessments are
   released for reconciliation, from a manifest that is pinned before Stage 1
   starts.
5. **Changes of judgment are documented.** Any difference between the Stage 1
   finding and the final finding is stated item by item, with the Stage 2
   material that caused it.
6. **Evidence and exposure.** All technical evidence is preserved. Unavoidable
   exposure, or blinding compromised in any way, is recorded in the assignment's
   exposure register and disclosed in the final return.

## 2. What the rule does and does not establish

- **It is a procedural control, not a mechanical one.** Withheld material often
  stays reachable: in the repository, in commit messages, in other branches and
  on the board. Blinding therefore depends on the reviewer following the
  instruction to read only the Stage 1 packet.
- A clean Stage 1 shows only that the reviewer was **instructed** and **attests**
  to not reading withheld material. It does not prove they didn't.
- The rule targets the author-verdict exposure effect discussed in COMP-001-C. It
  does not address correlated errors across models that arise without exposure.

## 3. Packet preparation duties (author side)

- Use verbatim extracts with reproducible line ranges. Never paraphrase governing
  text.
- Scan the packet for verdict-bearing language before release, and list what was
  withheld and why.
- Write questions that ask whether a property holds, never that assert it does.
- Record in an exposure register every way the reviewer could still reach
  withheld material.

## 4. First application

BRIDGE-001-B-C2-V. Packet, manifest and exposure register are in this commit,
and the board assignment is referenced in `C2V_DISPATCH_REFERENCES.md`.
