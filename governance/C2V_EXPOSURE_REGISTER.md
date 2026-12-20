# BRIDGE-001-B-C2-V — Exposure register (blinding limitations)

Prepared by the author before release. **Clean isolation is not achievable for
this assignment**; Stage 1 blinding is procedural. These are the known routes by
which withheld material is reachable:

| # | Route | Content exposed | Mitigation |
|---|---|---|---|
| E1 | Board entry `SL-D-9F54A3EDF855` (permanent, cannot be edited) | Full earlier dispatch, including review verdicts, an author verdict on the secondary-metric gap, and the author comparison | Superseded by the new entry; founder asked to archive. Reviewer instructed not to open it before Stage 1 |
| E2 | Board entry `SL-D-4DC7C9D47078` (C1, still "In review") | C1 framing | Founder asked to archive |
| E3 | Repository branches `gemini/methodological-returns`, `claude/bridge-001-b-c2`, `claude/bridge-001-b-c1-return` | All Stage 2 material | Instruction only |
| E4 | Commit messages, e.g. `f367c7b3` ("finite-sample control assessed impractical"), `eb1c935a` ("(PASS)"), `db647ce1` ("(METHODOLOGICAL HOLD)") | Verdicts and author conclusions | Stage 1 should work from the packet's extracts, not branch logs |
| E5 | Frozen C1 adjudication | §1 rulings and review findings sit in the same file as the governing corrections | Packet extracts only §2, by line range |
| E6 | C1-2 text in the packet (superseded) | The superseded rule, including the guarantee wording C2 replaces | Necessary: the reviewer must see what C2 replaces. It is part of the artifact, not a review verdict |
| E7 | Prior context the reviewer may hold from founder relays or other sessions | Unknown | Reviewer asked to disclose any prior exposure in Stage 1 |
| E8 | This governance commit itself | The Stage 2 manifest lists withheld items by name and location | The manifest titles name sources neutrally; its questions use "R1 asks" without stating verdicts. Still a pointer to withheld material |

**Packet scan.** Searching the Stage 1 packet for PASS, HOLD, Gemini, accept,
adjudicat, verdict and review found:
- procedural mentions only: "Codex review" in the design pipeline and "(for
  review …)" in a section title;
- the word "accept" as used inside the C1-2 rule text.

No reviewer or author verdict appears.
