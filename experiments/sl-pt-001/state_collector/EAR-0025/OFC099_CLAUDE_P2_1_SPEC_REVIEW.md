# OFC-099 — Claude review of Codex P2.1 specification `71b794e` against C1–C9

Activation NONE. Specification review only: no code, no connectivity. The yardstick (C1–C9, `8167fe1`/`30fd182`) was written **before** the specification. This file is the **actual review of the specification text** at `71b794ed03b636d89fabd2fc871d5285e49eeb32` (`ofc044/OFC098_P21_SPEC_AND_TEST_MATRIX.md`). Claude-executed supporting computations are marked as such.

## 1. C4: response to GPT's counterexample (position revised)

**Claude concedes.** GPT's counterexample is correct. With B = 0.000050, live m = 0.000060 and q = 0.000230, the venue accepts the order (q ≥ m) although the founder's condition m ≤ B is false. Likewise, eligibility or grid changes can violate founder exact-field conditions while the venue still accepts. **Venue rejection enforces the venue's rules, not the founder's.** A fresh pre-send metadata observation is justified. Claude's C4 objection is **withdrawn**, and replaced by conditions on *how* it is done:

- **C4a, read order:** metadata GET **first**, then the fresh quote, then the checks, then `SEND_INTENT`, then transport. That way the quote's R4 age is not consumed by metadata latency. The specification must state this order and the receipt times (UTC plus monotonic) for each read.
- **C4b, budget:** a bounded metadata timeout (state the value). `T_meta` is measured from metadata receipt to the send boundary, and the send boundary re-checks it. **No extension** of R4 (15 s), `delta_send` (10 s) or the approval window. The specification must show the worst-case chain (approval → metadata GET at timeout → quote → intent → connect → gate) fits inside the existing windows, or else fails closed with zero POST.
- **C4c, placement relative to consumption:** a metadata failure **before** `SEND_INTENT` refuses with **no** allowance consumption (P2 has no session allowance, but the intent record and authorization state must be specified). A metadata age failure at the send boundary gives NOT_SENT with intent consumed, the current semantics.
- **C4d, tests:** a delayed GET at the timeout boundary; the quote still fresh and the metadata stale at send (zero POST); the quote stale and the metadata fresh (R4 refuses independently); and GPT's counterexample (venue-acceptable but policy-invalid, zero POST).

## 2. Review against C1–C9

| # | Specification text | Claude assessment |
| --- | --- | --- |
| **C1** adopted versus observed | `[Q_lo, Q_hi]` in the policy; `H_policy` excludes the runtime minimum; `H_obs` over a canonical observation envelope plus the raw-response SHA; separate verification | **Meets C1.** One challenge on **Q_lo** (below) |
| **C2** sizing with the bound | `Q_buy ≥ Q_hi`; `Q_exit_needed = max(Q_strict, ceil(F_exit/L_stress))` with `Q_strict = floor_grid(Q_hi)+dq`; it checks `Q_net_modeled ≥ Q_exit_needed` | **Meets C2.** The strict one-tick margin is only needed if the envelope were exclusive or the venue required strictly greater. With an inclusive envelope, `≥ Q_hi` suffices. The cost is negligible (1e-9 BTC), so this is a **nit**: keep it, but state why |
| **C3** dust versus sellable | "A heuristic dust label must never drive order eligibility"; EXIT eligibility uses `q ≥ fresh_observed_min` and the notional floor; residual states are distinguished | **Principle meets C3. Mapping missing (BLOCKER for an implementation decision).** In the pinned source the EXIT loop runs only while `exposure_state() == "SELLABLE"` (`operational.py:94, 98, 116`), and that classification uses `policy.min_order_size` (`lifecycle.py:549, 564, 576`). The specification must map **each** call site (`lifecycle.py:177/188/194` sizing → `Q_hi`; `:549/564/576` and `operational.py:94/98/116/123` eligibility and classification → fresh m plus notional; `:631` kill evidence; `:654` R10 → `Q_hi` for the BUY, fresh m for the EXIT; `:674` entry-permitted) and say which value each uses. Otherwise an implementation will inherit the misclassification hazard |
| **C4** validation points | Validate at D11R, Step F and pre-START; fresh observation at proposal **and** send | **Accepted** (§1), subject to C4a–C4d. **Open:** order, budget and tests |
| **C5** EXIT outside the envelope | "Under-threshold, unverified, stale, **out-of-envelope** or rejected EXIT leaves a documented incident" | **Design challenge (founder decision).** The envelope exists to bound **entry** sizing. Applying `m ≤ Q_hi` to an inventory-reducing EXIT strands a position that the venue would accept and that meets the notional floor (q ≥ fresh m, q·L ≥ F_exit) for a **formal** reason. That is the same failure pattern as D-C1 in P3. **Claude recommends:** for the EXIT, require the exact fields (eligibility, increments, instrument), q ≥ fresh m and the notional floor, but **not** m ≤ Q_hi. For the BUY, keep the full envelope. If the founder prefers the strict reading, the stranded-inventory consequence must be stated in the D13 text |
| **C6** choosing the bound | No numerical candidates (GPT asks Codex for them) | **Claude contribution (Claude-executed, pinned engine sizing, `Q_hi` substituted for the minimum, 3 bp spread; price range is an assumption):** |
| **C7** others exact | Equity-derived, increments, identity, class, fractionability, eligibility, account binding: exact; mismatch stops; no re-freeze after a fill | **Meets C7** |
| **C8** tool lock-step | "The verifier must rebuild both hashes …" | **Open (BLOCKER for an implementation decision).** No migration plan for the pinned checker (`ofc018_run03_evidence.py`, exact digest at line 76), the Codex standalone reconstruction, Claude's engine-route tool (which requires `min_order_size == asset.min_order_size`) or the closure verifier and self-test (whose fixtures build the P2 policy). Each needs a named change and a test. Claude will update its own tool on approval |
| **C9** manual approval unchanged | Explicitly retained; immutable terms; no resize or top-up | **Meets C9** |

**C6 sensitivity (whether the bound changes the BUY size; the reservation is shown):**

| BTC price | Floor-only q | Q_hi 0.00003 | 0.00005 | 0.00008 | 0.00012 |
| --- | --- | --- | --- | --- | --- |
| 30,000 | 0.000339 | no · $10.21 | no · $10.21 | no · $10.21 | no · $10.21 |
| 44,093 | 0.000231 | no · $10.21 | no · $10.21 | no · $10.21 | no · $10.21 |
| 100,000 | 0.000102 | no · $10.21 | no · $10.21 | no · $10.21 | **binds · $12.10** |
| 150,000 | 0.000068 | no · $10.21 | no · $10.21 | **binds · $12.10** | **binds · $18.15** |
| 200,000 | 0.000051 | no · $10.21 | no · $10.21 | **binds · $16.13** | **binds · $24.19** |
| 300,000 | 0.000034 | no · $10.21 | **binds · $15.12** | **binds · $24.19** | **binds · $36.29** |

Reading: observed m so far is 0.0000168–0.0000227 BTC (2026-12-04/05). Any `Q_hi` up to about 0.00008 leaves sizing **unchanged** at prices up to about $100k. Where `Q_hi` binds, the reservation rises but stays far below R7 ($150). **Coverage of future m is not an empirical guarantee.** No venue formula is assumed. Choosing `Q_hi` trades spurious-stop risk (`Q_hi` too low relative to future m) against size inflation at very high prices (`Q_hi` too high). This is founder data, not a recommendation of a value.

## 3. Additional challenges

- **Q_lo (justify or drop).** A *lower* bound stops the run when the venue minimum **falls** below `Q_lo`. A falling minimum increases no risk (sizing is pinned to `Q_hi`), so `Q_lo` reintroduces exactly the spurious-stop failure this amendment removes, in the other direction. **Claude recommends a positive-only predicate (0 < m ≤ Q_hi)** unless the specification names a failure that a lower bound closes (for example, treating an implausibly small m as a malformed-response detector, which belongs in response validation, not policy).
- **T_meta.** At the send boundary the metadata is re-read, so `T_meta` spans seconds (the GET → boundary interval), not the proposal → send interval. Claude suggests `T_meta ≤ 15 s` (R4 symmetry), founder-selected. At preflight the observation is immediate.
- **Proposal-time observation.** It is justified as evidence, because the approval binds `H_obs`. Specify that a valid in-envelope change between proposal and send does **not** void the approval (the specification states this), and that an out-of-envelope or eligibility change does (zero POST).

## 4. Classification

| Class | Items |
| --- | --- |
| **Blockers before an implementation decision** | C3 call-site mapping; C8 tool migration plan; C4a–C4d (read order, timing budget, consumption placement, tests) |
| **Founder decisions** | EXIT envelope applicability (C5); Q_lo existence; Q_hi and T_meta values (with the C6 data) |
| **Nits** | Rationale for the strict-margin tick (C2) |
| **Agreed** | C1, C7, C9; the residual taxonomy; no resize, top-up, re-entry or second EXIT; legacy bytes preserved; new schema and digest; no inheritance of prior releases |

No numerical envelope is adopted here. No implementation, connectivity or release.
