# RADAR-001-C3-V | Claude independent targeted verification

Candidate: `codex/radar-001-c3` `26363549fb2260264aa638bbcb7cca2a6064a84c` (tree `7dd2570995e0199e6521c98f4ddda4c411cae2a6`). Its only parent is C2 `d787f068d1061135cac3fe2b9243918dc8362822`.
Delta vs C2: `harness/sl_pt_001i/reality.py` (+3/-2, one expression) and the new `radar001/test_pd2x.py` (4 tests).
Reviewer: Claude, not the author of C3. Offline only. No broker access, credentials, orders, recordings or merges.
Activation: NONE. All holds preserved.

## Verdict: PASS (offline, targeted). B1 closed.

Operational release still needs the separately authorized steps listed below.

## Independently executed (Claude, Linux)

| Check | C2 `d787f06` | C3 `2636354` |
|---|---|---|
| B1 probe, ETH/USD, fee rounded up to 1e-9 | BREACH | **BOUNDED** |
| B1 probe, ETH/USD, 1e-9 past the bound (2e-9 total) | BREACH | **BREACH** (refused) |
| B1 probe, BTC/USD, same two cases | BOUNDED / BREACH | BOUNDED / BREACH (unchanged) |
| `exit_plan` after BOUNDED at an exitable q (0.003383891 @ $3,000) | ETH: Refusal "state is not reconciled" | ETH: **ExitPlan** (SELL eligible) |
| `exit_plan` after BREACH | Refusal | Refusal |
| `radar001.test_terminal`, `test_adapter`, `test_pd2x`, Python 3.12 | n/a | 48/48 OK |
| Same, Python 3.13.18 | n/a | 48/48 OK |
| C3 `test_pd2x.py` run against C2 code | 3/4 FAIL (BTC test passes) | 4/4 OK |

The new tests fail on the defect and pass on the fix, so they test something real.

**Correction to C2-V.** My original B1 quantity (0.003343891 at $3,000) sits below the live EXIT floor once the fee is taken. At C3 it reconciles BOUNDED but `exit_plan` refuses it with "below live EXIT floor". The B1 finding is unaffected, because the reconciliation verdict does not depend on the floor. The exit-eligibility check above therefore uses an exitable quantity. The kernel sizes the real trade to exitable quantities.

## Targeted confirmations

- **Corrected BOUNDED reconciliation:** confirmed. The selected base asset now gets the same provisional 1e-9 reporting allowance as BTC. The profile status stays `UNVERIFIED` and the record is attributed `UNATTRIBUTED` (tested). This is a reporting hypothesis, not fee evidence.
- **Eligible SELL plan:** confirmed for an exitable quantity. A BREACH still blocks SELL (`_intent_failures`).
- **Above-bound refusal:** confirmed. Anything beyond the fee bound plus 1e-9 is a BREACH (probe and `test_boundary_and_refusal`).
- **Cumulative and single-use limits:** confirmed. The 1e-9 allowance applies once per trip at trip level. Reusing the same fills raises ValueError, and a second fill in the same trip with +0.5e-9 is a BREACH (`test_once_per_trip`). One entry attempt, one SELL per trip and one-use releases are unchanged from C2.
- **Paper-only scope:** confirmed. The only production caller of `reality.alpaca_paper` is `P21PaperEngine` (`p21_paper.py:398`). The offline StubBroker path does not use it.
- **Unchanged BTC behavior:** confirmed. Same 1e-9 step, same verdicts at both pins.

## Carried forward from C2-V (unaffected by this delta)

Every C2-V acceptance item still holds: selected-pair binding, eligibility, dollar risk, fresh venue quotes, typed entry confirmation, discretionary SELL, fee denomination, paper isolation, duplicate-order prevention. The C2-V holding limits also still apply: SELL ends at `exit_deadline_utc`, the trip handoff lasts 300 s, a partial SELL leaves residual exposure, and stop and target levels are informational only.

## Gaps for the founder path (no implementation requested)

- G1. `preflight scan` does not record asset `id`, `fractionable` or `max_order_size`, and `preflight check` records metadata for BTC/USD only. The asset ids for the eligibility snapshot therefore come from one founder GET of the crypto asset list. It is an input only: D11R and Step F re-check the id under seal (`d11r_f3.py:203`, `normalize_asset`).
- G2. No repo tool builds `eligibility.json`. A transform for the founder is provided below. Its fields are inputs, not broker evidence.
- G3. The C3 checkout has no `orc002/`, so the recording runs from a separate worktree pinned at ORC-002-C1 `9e2d65409c2927809f4d30990ada18654cf22033`.
- G4. The snapshot requires `positions == []`, `open_orders == []` and **cash == equity**. Founder-observed equity was $3,000.04. If any position, including dust, remains from earlier trips, screening is refused. A separate disposition would be needed first.

## Founder authorizations required

1. **FD-RADAR-RO-1:** read-only paper readiness. `preflight check --live-read-only`, `preflight scan --live-read-only`, and one GET of `/v2/assets?asset_class=crypto`. GET-only, no orders.
2. **FD-ORC002-R2:** one ORC recording (900 s) with collector `9e2d654`, under the ORC-002-C1 pre-run conditions.
3. Later, separately, after a pair is selected: the FD-B-2 D11R release for that pair, then digest adoption, the GET-only Step F release and a one-use FD-TRIP release. Not prepared here.

## PowerShell 5.1 sequence

See the chat SITREP or the file `RADAR-001-C3-V_FOUNDER_SEQUENCE.ps1.txt` on this branch. All outputs go outside the repo. Stop at any failed step.
