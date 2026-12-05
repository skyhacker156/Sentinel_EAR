# OFC-097 — Claude: intraday metadata drift; evidence preserved; shortest compliant P2 renewal; conservative-bound assessment

**Track A: HOLD.** Activation NONE. No rerun or release. No silent digest equivalence.

## 1. Evidence preserved (all founder-reported and relayed in GPT's records; Claude has not inspected private bytes)

| Step | Record | Key evidence |
| --- | --- | --- |
| S0 | OFC-087 | offline PASS at P2 `ac66815` |
| S1 D11R (R-B1) | OFC-087 | 03:03:06Z, report `2a2a9ee2…2ca52`, 14/14, digest `e66c81df…` |
| S2 Stage D (R-B2) | OFC-088 / `7b4ab55` | export `d5891e48…`. Reconstructed by Codex `44f7b48`, GPT (OFC-089) and Claude `2ededec` |
| R-B3 D2R-07B | OFC-091 | adopted `e66c81df…`, UTC day 2026-12-05 |
| S3 binding | OFC-092 | PASS |
| S4 D15R-07B (R-B4) | OFC-094 | `mode_a_smoke_2026-12-05T032255Z_a8503d`, StartupSec 2. Smoke result `8ef9edfc…`, terminal `c3857770…`, journal snapshot `6b3632a4…`. FLAT, zero orders, lock released |
| S5 Step F-07B (R-B5) | OFC-097 | 03:24:37Z, preflight 14/14, report `9e24b8df…2a5809b`. **Offline validator STOP: "fresh report differs from signed D2 digest".** Fresh digest `da0f11a6…`. Sole changed field `min_order_size` `0.000022733` → `0.000022737` (+4 ticks). Interval from D11R: 1,291 s |

All releases R-B1 to R-B5 are **consumed**. The D2R-07B adoption of `e66c81df…` stands, but no fresh observation can now satisfy it unless the venue value reverts. The D15R-07B smoke remains valid history. It **will not** serve as the prefix for a renewed digest, because the verifier requires a prefix smoke under the same digest.

## 2. Does the existing policy permit a conservative upper bound? **No; an amendment is required.**

- **Checker:** `ofc018_run03_evidence.py:76` requires `adopted == policy_digest` **exactly**, and the digest covers all 27 fields, `min_order_size` included. There is no tolerance path.
- **Engine:** `min_order_size` enters sizing as a `max()` floor (`lifecycle.py:188, 194`), dust versus sellable classification (`:549, 564, 576`), R10 (`:654`) and the entry-permitted check (`:674`).
- **Risk relevance at current magnitudes:** about 0.0000227 BTC against q ≈ 0.000231 and net ≈ 0.000230, so the minimum is **about 10× below every binding quantity**. The $10.03 cost floors bind the size. A 4-tick drift changes no sizing, cap, dust or exposure outcome. It changes only the digest. Treating it as harmless would nevertheless be a **policy change**, not an interpretation. It needs a new pin (evidence tool plus policy field semantics) and its verification, and it is Codex's OFC-097 design scope.

## 3. Venue cadence: what the evidence does and does not show

- **Yesterday:** `0.000016867` held from 01:04Z through 01:56Z (D11R, Step F, D15R-07, Step F-07: four matching digests over about 52 minutes) **while the bid moved about $400**. The value is therefore not recomputed continuously from price.
- **Today:** it changed between 03:03:06Z and 03:24:37Z (21.5 minutes).
- Both values sit near $1 of notional at some reference price, but **the update cadence and trigger are unobserved**. No claim about cadence is made.

**Operational meaning:** under P2, the whole chain from D11R through START must fall **inside one unchanged-metadata interval**. Observed intervals so far are at least 52 minutes (unchanged) and at most 21.5 minutes (changed). A strict renewal is therefore **feasible but not assured**. Every check (Step F, pre-START, START) fails closed on drift, so the failure mode is safe but costs the attempt.

## 4. Shortest compliant P2 renewal under existing rules (strict; no code)

| # | Gate | Required? | Why |
| --- | --- | --- | --- |
| 1 | **Fresh D11R-07C** (release) | **Yes** | A new digest must be bound to a D11R observation. Re-designating the failed Step F report (`9e24b8df…`) as a D11R is possible only by founder decision, and it gives **no** timing advantage: it is older than a fresh D11R taken at the start of the renewal. Claude recommends a fresh D11R |
| 2 | **Stage D-07C**: disclosure release, export, publish; three independent reconstructions | **Yes** | The digest changed. The tools are ready: Claude's `ofc087_stage_d_engine_route.py` against reference `7b4ab55` will name the changed field(s) in seconds. Codex and GPT reconstructions as at OFC-088/089 |
| 3 | **D2R-07C** plus S3 binding | **Yes** | A new digest needs adoption. It supersedes D2R-07B |
| 4 | **D15R-07C smoke** (release) | **Yes** | The closure verifier requires the newest pre-run snapshot to be a smoke **under the adopted digest**. The OFC-035 precedent also requires D15R after a digest change |
| 5 | **Step F-07C** (release) | **Yes** | Retained by OFC-083 |
| 6 | **D13-07C + pre-START-07C**, then run, then S7 closure | **Yes** | Unchanged |

**Compression without changing any gate:**
- run S1 (D11R) only when the A-Team is live for an immediate Stage D turnaround;
- publish the export at once;
- run the three reconstructions in parallel;
- sign D2R and run S3, S4 and S5 back to back, then S6 directly after the Step F PASS.

Today the D11R → Step F gap was 21.5 minutes; most of it was relay latency, not computation.

**Runbook deltas:**
- S1 requires the newest `mode_a` to be `015341Z`. It must now expect **`mode_a_smoke_2026-12-05T032255Z_a8503d`**.
- The S2 publication branch must be new (for example `founder/ofc-097-run07c-stage-d`).
- Claude will issue those exact edits only on founder selection of option A below.

## 5. Options for the founder decision (Claude's recommendation)

- **A. Strict renewal now or tomorrow (UTC day 2026-12-05 runs until 19:00 US Eastern Saturday).** Fully compliant, no code. Risk of another drift STOP at Step F, pre-START or START. Cost per failed attempt: about 5 to 6 founder records.
- **B. Read-only metadata cadence measurement first.** An authenticated GET of the BTC/USD asset at, say, one sample per minute for 60 minutes, under its own read-only release. It would show whether a 25 to 35 minute chain can fit between updates. It needs a small new probe (offline-reviewed) and paper credentials, because the asset endpoint is on the paper API.
- **C. Narrow amendment (P2.1, via Codex's OFC-097 design):** bind a conservative bound instead of the exact value. For example: the policy fixes `min_order_size_bound`; the checker accepts a fresh `min_order_size ≤ bound` with every other field exact; the engine sizes with `max(bound, fresh)`. That preserves all risk semantics, because the size is set by the cost floors, about 10× above the minimum. It needs a new pin and the full verification cycle, and the renewal chain then becomes robust to sub-bound drift.

**Claude recommends C as the durable fix, with A as optional:** one compressed strict attempt is reasonable only if the founder and the A-Team can run it with minimal latency before C lands. **B** is worth doing only if C is rejected. An exact digest over a venue-maintained convenience parameter is the design limitation exposed here, and the same issue will recur under P3 unless the dynamic-observation schema handles it (OFC-097 Codex design).

## 6. OFC-089 continuing (Track B): Claude non-author review of P3 `88f2b61` (tree `02493eac7f3a96bbe786c8faf56637ae6e74c8c9`; archive handoff `a9c79e4`)

**Claude-executed:**
- targeted **18/18**, `tests_i` **394**, `tests` **214**;
- P2 closure-verifier self-test (standalone zip) **11/11**;
- engine-route digest `6e7a6204…` unchanged (no Policy change);
- Claude's tamper probe, re-run with the chain check bypassed to test independence.

GPT has not executed this pin.

| Probe | `a462f6f` | `88f2b61` |
| --- | --- | --- |
| Forged REFUSED gate on a coid with ACK and a filled TERMINAL (**T-1**) | accepted | **refused**: "refused transport gate contradicts submission outcome" |
| Missing gate record on a coid with a submission outcome (**T-2**) | `NOT_OBSERVED` (neutral) | **`NOT_OBSERVED` / outcome `UNRESOLVED_MISSING_GATE`**, with the observed outcomes listed. Absence is never treated as success |
| Gate time before intent; stale quote binding; EXIT revocation `ALL` with no failures; duplicate record | refused | refused |

Results now carry `outcome` (for example `FILLED`) and `observed_outcomes`, separating pre-wire refusal, NOT_SENT, ambiguous and acknowledged or filled evidence.

**Return:** P3 OFFLINE CANDIDATE `88f2b61`: **Claude-executed checks PASS; T-1 and T-2 closed; no remaining Claude offline finding** (D-C1 closed at `a462f6f`; T-3 and T-4 closed). Remaining blockers are operational and disclosed: G-P3-01 (cross-root and rollback) and G-P3-05 (trusted operational inputs). Separately, the OFC-097 venue-metadata drift applies to P3 as well and needs Codex's dynamic-observation design. Not GPT-verified.
