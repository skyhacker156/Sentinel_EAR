# PRED-002-I — FROZEN prospective protocol (C1)

**Freeze point:** the C1 commit on `claude/pred-002-i-c1` that introduces this revision; checksums are in `pred002/MANIFEST.sha256`. C1 supersedes the `f92bbae` freeze, which governed no session (none was ever captured). Sessions are bound to the code by `candidate_digest` (section 7): any change to `admission.py`, `capture.py`, `replay.py` or `evaluate.py` changes the digest, and sessions captured under another digest are refused automatically.

**Authority:** offline design and implementation only (founder PRED-002-I). Nothing here authorizes capture, acquisition, broker access or execution. PRED-001A STOP and all historical holds are preserved. No observations of any kind have been accessed under this protocol.

## 1. Question

Do continuous public order-book changes carry **incremental** information about the next 30 s midquote return beyond price momentum and signed execution flow?

## 2. Data eligible for evaluation

- Only **evaluation-purpose** sessions captured by `pred002/capture.py` under an exact founder authorization bound to this candidate's digest (section 7), with an authorization window starting at or after 2026-12-13T00:00:00Z.
- Excluded from evaluation in every role: OP01, BB-001/002 data, ORC-002-R1/R2 and any other prior recording. These may be used only to debug code, never to set or check anything in sections 3–5.
- Every authorized session enters in chronological order. There is no post hoc exclusion; exclusions are only the mechanical invalidation rules in `replay.py`.
- The sizing trial (section 6) is **not** an evaluation session. Admission refuses it automatically (wrong purpose, and its release ID and raw hash are the cited gate).

## 3. Measurement (as implemented in `replay.py`)

- **Information set:** receipt order (`utc_ns` taken immediately after `recv`). The 10 s snapshot grid at t reflects exactly the frames received ≤ t. Decisions are at UTC multiples of 30 s.
- **Book:** per product, from a complete two-sided snapshot; valid only after a subsequent heartbeat. `l2update` sizes are absolute and zero deletes. Validation happens after each whole batch. Invalidation (with reason and last valid batch time) on: missing initialization, malformed data, crossed or empty book, heartbeat gap > 5 s, frame lag > 5 s, venue time > 1 s ahead of receipt, receipt-clock jump > 250 ms or non-monotonic, ordinal or session break, or an incomplete 9-way subscription acknowledgement. Recovery requires a fresh snapshot and then a heartbeat. Epochs are never merged.
- **Band:** ±10 bp of the **pre-batch** mid. Book measurements use only changes in size at a fixed (side, price) inside the band.
  - `bid_add`/`ask_add`: visible net additions (USD).
  - `bid_depl`/`ask_depl`: visible net depletion (USD); **includes executions**.
  - `*_migr`: depth change caused only by the band moving with the mid (separate; not in NLI).
- **Depletion classification (secondary only):** `exec_attributed`, `cancel_inferred`, `depl_ambiguous` and `exec_masked`, as defined in the `replay.py` docstring. A batch is classified only once the product's next batch has been received. *Cancellations are inferred, never observed:* batch data carry no order IDs, within-batch churn nets out, and silent loss cannot be ruled out.
- **Signed flow:** taker side = opposite of maker `side`. `last_match` is ignored. A lookback with no trades gives `flow = 0`.

## 4. Primary hypothesis (one test)

For each symbol s ∈ {BTC-USD, ETH-USD, SOL-USD} and decision time t, over the lookback (t−30 s, t]:

- `mom_bp` = 10⁴ · ln(mid_t / mid_{t−30s})
- `flow` = (taker-buy USD − taker-sell USD) / (sum)
- **`nli`** = (ΔB − ΔA) / (|ΔB| + |ΔA|), where ΔB = bid_add − bid_depl and ΔA = ask_add − ask_depl. Undefined (row not eligible) when the denominator is 0.
- Outcome `ret_30s_bp` = 10⁴ · ln(mid_{t+30s} / mid_t). It requires the same epoch and no invalidation between t−30 s and t+30 s, and trade continuity in the lookback.

**H1:** adding `nli` to the baseline reduces out-of-sample squared error of `ret_30s_bp`, with a **positive** coefficient (net bid replenishment relative to the ask side precedes a rising mid).

**Models** (`evaluate.py`): OLS, symbol intercepts, common slopes, features z-scored per symbol using training rows only. Baseline B: `mom_bp + flow`. Full F: B + `nli`. No hyperparameters and nothing searched.

**Split:** campaign sessions 1–3 are training and 4–6 are held out (section 4a). Outcome windows never cross sessions. On the 30 s grid with a 30 s horizon, consecutive outcomes are non-overlapping within a symbol.

**Acceptance (all required; otherwise NOT ACCEPTED, with no respecification):**
- **A0 sample:** exactly 6 admitted sessions; ≥ 1,500 eligible training rows and ≥ 1,500 eligible held-out rows (pooled over symbols). Thresholds are unchanged from `f92bbae`.
- **A0 coverage:** valid-row share ≥ 70% for each symbol over all sessions.
- **A1 sign:** `nli` coefficient in F > 0 on training.
- **A2 held-out:** the per-timestamp loss differential d_t = Σ_s (e_B² − e_F²) has mean > 0, with a one-sided Newey–West (lag 4) t-test p < 0.01.
- **A3 consistency:** held-out ΔSSE > 0 in at least 2 of 3 symbols.

If a symbol has no or constant training values for a feature, the result is *not evaluable*, which counts as NOT ACCEPTED.

**Power:** not computed. Sentinel data give no prior effect size for `nli`, and the sample thresholds are fixed design choices. A NOT ACCEPTED result on the minimum sample is therefore weak evidence of absence.

**Interpretation limit:** acceptance means statistical incremental information in held-out midquote returns only. It is not economic value: there are no spreads, fees, latency or fills. Any economic follow-up is a separate protocol.

## 4a. Prospective sample and stopping (fixed before any evaluation acquisition)

- **Campaign:** exactly **6 evaluation sessions**, each authorized separately with `campaign_index` 1…6, at the fixed evaluation limits (14,400 s, 5,000,000 frames, 8 GiB). All six must cite the same passed sizing gate (release ID and raw SHA-256).
- **Order:** sessions are captured and evaluated in index order. Their capture spans must be strictly increasing and non-overlapping. Duplicate directories, session IDs, release IDs or raw archives are refused.
- **No interim analysis:** `evaluate.py` refuses any campaign other than exactly 6 sessions. Between sessions, the only permitted checks are integrity ones (`summary.json` and the replay `summary.json` for stop reason, acknowledgements, invalidations and coverage). No outcome rows are inspected.
- **No replacement or extension:** every authorized evaluation session counts as captured, including early stops; its valid rows are whatever replay yields. If A0 fails after session 6, the result is **INSUFFICIENT — NOT ACCEPTED**: no seventh session and no re-run. A failed or unusable sizing gate means the evaluation campaign is not authorizable under this protocol; shrinking limits requires a new protocol.
- **Single evaluation:** run once, after session 6, on the six directories in index order.
- **Expected size (planning only, not a criterion):** at full coverage, 3 × 480 decision times × 3 symbols = 4,320 rows per half. The thresholds need 1,500, which corresponds to about 35% eligibility.

## 5. Secondary (descriptive, labelled, no acceptance claim)

`depth_imb` (10 bp USD depth imbalance level), `ret_10s_bp` and `ret_60s_bp` (60 s overlaps the 30 s grid, so it needs HAC), the classification components, same-price refill (fraction and time to full refill within 10 s, censored at invalidation or snapshot), migration, per-pair lag, invalidation reasons and excluded shares.

## 6. Bounded acquisition-sizing trial (PREPARED — requires separate founder authorization)

Purpose: measure rates and integrity, not predictive value. The output is never used in sections 3–5.

- **One run:** `python -m pred002.capture --out NEW_DIR --authorization SIZING_AUTH.json`. The purpose `sizing` fixes the limits at exactly 900 s, 500,000 frames and 1 GiB (16 MiB reserved for stop metadata). Maximum message 16 MiB; receive queue 32. Then `python -m pred002.replay NEW_DIR/raw.jsonl NEW_DIR/replay`.
- **Sizing vs. evaluation:** sizing measures rates and integrity only. It needs no campaign index and no gate, and it can never be evaluation data. Evaluation needs the passed sizing gate, a campaign index and the evaluation limits.
- **Preconditions** (carried over from ORC-002-C1): `websockets==17.4`; a clock sync check before the run (Windows: `w32tm /query /status`); an empty new output directory; the raw SHA-256 recorded by the founder.
- **Report:** stop reason; 9/9 acknowledgements; per product/channel frames, bytes and largest frame; maximum frames per second; heartbeat age; per-pair lag p50/p99/max; invalidations with reasons; trade-continuity counts; book-valid share of 10 s snapshots; share of finalized depletion that is ambiguous; disk free before and after.
- **Gate for a later multi-hour proposal** (evidence for a founder decision, not automatic): stop = `duration`; 9/9 acknowledgements; book valid in ≥ 95% of snapshots per symbol; zero trade-continuity faults; per-pair lag p99 < 1 s; largest frame < 16 MiB; linear projection to 4 h (×16) of both frames and bytes < 50% of the CAP ceilings (5,000,000 frames; 8 GiB).

## 7. Exact authorization (enforced by `admission.py` before any connection, and again at evaluation)

The founder writes one JSON file per session, with **exactly** these keys:

```json
{"release_id": "PRED002-SZ-1", "purpose": "sizing", "candidate_digest": "<python -c \"from pred002.admission import candidate_digest as d; print(d())\">",
 "seconds": 900, "frames": 500000, "bytes": 1073741824,
 "not_before_utc": "2026-12-14T15:00:00Z", "not_after_utc": "2026-12-14T19:00:00Z",
 "campaign_index": null, "sizing_release_id": null, "sizing_raw_sha256": null}
```

For evaluation: `"purpose": "evaluation"`, `seconds` 14400, `frames` 5000000, `bytes` 8589934592, `campaign_index` 1–6, `sizing_release_id` and a 64-hex lowercase `sizing_raw_sha256` naming the passed sizing session.

Rules:
- The digest must equal this candidate's.
- The limits must equal the purpose's fixed values.
- The window must be positive, at most 24 h, and contain the start time.
- Evaluation windows must start at or after 2026-12-13T00:00:00Z.
- Release IDs match `[A-Za-z0-9._-]{1,64}`.
- The output directory must not exist.

Capture copies the authorization and writes `session.json` (session ID, release ID, purpose, campaign index, digest, authorization SHA-256 and start time) **before** connecting. No credentials belong in this file.
