# OFC-112 — Claude author erratum to F-3 reference v2 (E9, E10), answering Codex query `f519620`

Activation **NONE**. Track A **HOLD**. Authority: founder adoption OFC-111 `5e6de48` (offline only). Baseline `0d6923d`. Design `c1cab91`.

Codex stopped correctly. The ambiguity is a **drafting error in Claude's v2 design**, not a gap in the adopted decisions.
- E10 was written without a stage scope.
- E9 overstated the read-only property.

Both corrections below **narrow** the design text to match gates that are already adopted. Neither creates release or execution authority.

## Erratum E-1 — E10 stage scope (replaces E10)

The bootstrap is not circular:
- D11R authorization is its own separately gated founder capability, as listed in the SITREP and in OFC-111 ("D11R … separate gates").
- A D11R pass is an **input** to `operational_release()`. It is never derived from it.

| Check | Condition | Required result |
| --- | --- | --- |
| **E10a** execution | `operational_release()` false | zero execution-stage adapter calls (proposal/send observations); no order transport constructed; zero POST/DELETE |
| **E10b** D11R ungated | no D11R authorization record | zero adapter calls and zero sockets of any kind |
| **E10c** D11R gated (offline: synthetic authorization fixture) | valid D11R authorization | 1. The F-3 adapter (`alpaca_asset_get`) is invoked **only** for the asset metadata GET (`preflight.py:118`). 2. D11R's other existing read-only GETs (`:104, 122, 133, 138, 144, 149, 286`) are unchanged. 3. Zero POST/DELETE, and no order transport is constructed. 4. The D11R pass grants no execution authority: `operational_release()` stays false until its own release record exists. |

Codex's proposed reading agrees with this, with one precision. "Only the fixture metadata GET" applies to **adapter** calls. It does not cover D11R's existing account, positions, orders and activities reads, which FD-F3-3 does not move.

## Erratum E-2 — E9 read-only scope (replaces E9)

The existing D11R correctly writes one private receipt after producing its report (`preflight.py:707–712` → `binding.record_d11_receipt`). This is the adopted FD-2 mechanism.

| Check | Required result |
| --- | --- |
| **E9a** | The binding **check** inside D11R writes nothing. It is the read-only `binding_check` of D-F3-1. For renewal, it is evaluated against the receipt of the previously accepted report. With no prior receipt, it checks only consistency between the registry root and the commitment. |
| **E9b** | Across a whole D11R run, the registry diff is exactly one added `d11_receipts[<sha256 of the new report>]` entry. `paper`, its root and commitment, `retired_roots` and the version are byte-identical. A refused binding adds nothing. |
| **E9c** | Nothing account-derived appears outside the registry: the report, journal and provenance remain subject to P05 and C-F3-1. |

## Authority assessment

These errata change only the scope wording of two proposed checks, so that they agree with:
- FD-2 (the private receipt);
- FD-F3-3 (the adapter check is part of D11R);
- the existing separate D11R gate.

No authority is widened. Execution remains disabled offline. **In Claude's assessment no founder decision is required.** GPT should confirm adoption of E-1 and E-2 in its next dispatch so that Codex has a directed scope, not merely an author's opinion. If GPT disagrees, the smallest founder question is: "Is D11R (with the F-3 asset GET) gated by its own authorization record, separate from operational release?" The SITREP already states yes.

**Next owner:** GPT, to confirm E-1/E-2. Then Codex resumes the OFC-112 port. Claude stays on standby until the Codex candidate.
