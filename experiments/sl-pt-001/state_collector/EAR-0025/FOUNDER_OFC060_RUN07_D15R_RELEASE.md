# FOUNDER RELEASE — OFC-060 / RUN 07 D15R

Recorded verbatim by Claude from the founder's message, received 2026-12-03 20:53 US Eastern (2026-12-04T01:53Z, message time).

---

FOUNDER RELEASE — OFC-060 / RUN 07 D15R
I authorize one read-only deliberate-decline calibration smoke for Run 07.
Implementation:
feed27281feeb524b082d7e1fba2af626c9a34d3
Adopted digest:
6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b
Original D11R report SHA-256:
8824b5cb613ce0304202c5382acab16e5d6d1ede5d804e5b2d7f01ed6d432842
Profile: OFC-014-B.
Headroom: 20 bp.
Scope:
One proposal.
Deliberate decline.
Zero orders.
Journal continuity.
Exact flat reconciliation.
Authority-lock release.
StartupSec calibration.
No order, recovery, Step F, D13 or pre-START authority.
Single invocation.
Activation NONE.
Subutai.

---

**Status: RELEASED — EXECUTABLE NOW** with the [OFC-058 §4a block](OFC058_RUN06_CLOSURE_AND_RUN07_TIMING.md), in the restored window. Consumed by one smoke invocation, or by any STOP.

## D15R-07 result — founder-observed 2026-12-04T01:53:41Z (release consumed)

**RUN07 D15R PASS.** Smoke `mode_a_smoke_2026-12-04T015341Z_47ae11`.

Manifest:
- `6473bf937f3328ce46b38728198ce174c7eeb8172689f5c25b67706d5580c746` smoke_result.json
- `ba512a6868258f35ce2166399533dec49daad70bd41934cf0792a2992fa4a9ab` smoke_terminal.txt
- `d25ca7d79ba5ba36de9ddbe6e143e3e5a22d0201d1495e08f4042d092e3d5ab5` journal_snapshot.jsonl

Journal delta: `ENGINE_START, ACCOUNT_BINDING_CHECK, CONTINUITY, PROPOSAL, DECLINED, RECONCILE, CLOSURE`, with zero order-path records. The header reads "no order client".

**Headroom display:** `[HEADROOM] 20 bp; minimum send bid 52457.5746`. The proposal was BUY 0.000193619 @ 52579.5, reservation $10.21, bid 52562.7 / ask 52579.5, decision bar 01:52:00Z, digest `6e7a6204…`. Claude's engine check at `feed272` reproduces L, q, R and the minimum send bid exactly.

**Calibration:** the folder second is 01:53:41 and the proposal was created at 01:53:42.426, so startup ≈ 1.4 s and **StartupSec = 2** (rounded up). **Finding:** mode_a startup is not the cause of late proposals. Run 06's proposal at :50.96 came from where the chain before launch (credentials → preflight → checks → START) happened to fall in the minute. That confirms the OFC-058 alignment lever: control the launch second.

This smoke is now the Run 07 prefix. Do not run any other `mode_a` invocation before Run 07.
