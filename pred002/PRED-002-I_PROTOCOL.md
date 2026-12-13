# PRED-002-I — FROZEN prospective protocol (C2: 50 attended 15-minute sessions)

**Freeze point:** the C5 commit on `claude/pred-002-i-c5` that introduces this revision; checksums are in `pred002/MANIFEST.sha256`. Earlier freezes (`f92bbae`, `8d47ba7`, `7567ae7`, `61739e6`, `780aead`) governed no evaluation session; none has been captured. Sessions are bound to the code by `candidate_digest` (section 7): any change to `admission.py`, `campaign.py`, `capture.py`, `replay.py` or `evaluate.py` changes the digest, and evaluation sessions captured under another digest are refused automatically. The only exception is sizing *evidence* (section 6).

**Authority:** offline design and implementation only (founder PRED-002-I). Nothing here authorizes capture, acquisition, broker access or execution. PRED-001A STOP and all historical holds are preserved. No observations of any kind have been accessed under this protocol.

## 1. Question

Do continuous public order-book changes carry **incremental** information about the next 30 s midquote return beyond price momentum and signed execution flow?

## 2. Data eligible for evaluation

- Only **evaluation-purpose** sessions captured by `pred002/capture.py` under an exact founder authorization bound to this candidate's digest (section 7), with an authorization window starting at or after 2026-12-13T00:00:00Z.
- Excluded from evaluation in every role: OP01, BB-001/002 data, ORC-002-R1/R2 and any other prior recording. These may be used only to debug code, never to set or check anything in sections 3–5.
- Every authorized session enters in chronological order. There is no post hoc exclusion; exclusions are only the mechanical invalidation rules in `replay.py`.
- The sizing trial (section 6) is **not** an evaluation session. Admission refuses it automatically (wrong purpose, and its release ID and raw hash are the cited gate).

## 3. Measurement (as implemented in `replay.py`)

- **Information set:** receipt order (`utc_ns` taken immediately after `recv`). The 10 s snapshot at grid time t reflects exactly the frames received **strictly before t** (`utc_ns < t`). A frame received at exactly t belongs to the next snapshot. Decisions are at UTC multiples of 30 s.
- **Book:** per product, from a complete two-sided snapshot; valid only after a subsequent heartbeat. `l2update` sizes are absolute and zero deletes. Validation happens after each whole batch. Invalidation (with reason and last valid batch time) on: missing initialization, malformed data, crossed or empty book, heartbeat gap > 5 s, frame lag > 5 s, venue time > 1 s ahead of receipt, receipt-clock jump > 250 ms or non-monotonic, ordinal or session break, or an incomplete 9-way subscription acknowledgement. Recovery requires a fresh snapshot and then a heartbeat. Epochs are never merged.
- **Band:** ±10 bp of the **pre-batch** mid. Book measurements use only changes in size at a fixed (side, price) inside the band.
  - `bid_add`/`ask_add`: visible net additions (USD).
  - `bid_depl`/`ask_depl`: visible net depletion (USD); **includes executions**.
  - `*_migr`: depth change caused only by the band moving with the mid (separate; not in NLI).
- **Depletion classification (secondary only):** `exec_attributed`, `cancel_inferred`, `depl_ambiguous` and `exec_masked`, as defined in the `replay.py` docstring. A batch is classified only once the product's next batch has been received. *Cancellations are inferred, never observed:* batch data carry no order IDs, within-batch churn nets out, and silent loss cannot be ruled out.
- **Signed flow:** taker side = opposite of maker `side`. `last_match` is ignored. A lookback with no trades gives `flow = 0`.

**HOLD-TS1 (equal timestamp): RESOLVED in C5.** The founder adopted the implemented exclusive receipt-time cutoff. The text above now matches the code: snapshots use `utc_ns < t`, and the lookback and outcome intervals are half-open, [t−30 s, t) and [t, t+30 s). The measurement code is unchanged. The `replay.py` module docstring still says "utc_ns <= t"; that line is **superseded by this section** and was deliberately left unedited so that `replay.py` stays byte-identical to the code SZ-2 ran under (section 6). `evaluate.PRE_EVALUATION_HOLDS` is now empty.

## 4. Primary hypothesis (one test)

For each symbol s ∈ {BTC-USD, ETH-USD, SOL-USD} and decision time t, over the receipt-time lookback [t−30 s, t), i.e. the frames with t−30 s ≤ `utc_ns` < t:

- `mom_bp` = 10⁴ · ln(mid_t / mid_{t−30s})
- `flow` = (taker-buy USD − taker-sell USD) / (sum)
- **`nli`** = (ΔB − ΔA) / (|ΔB| + |ΔA|), where ΔB = bid_add − bid_depl and ΔA = ask_add − ask_depl. Undefined (row not eligible) when the denominator is 0.
- Outcome `ret_30s_bp` = 10⁴ · ln(mid_{t+30s} / mid_t), where mid_x is the mid of the book built from the frames received before x. The outcome interval is [t, t+30 s) in receipt time. It requires the same epoch and no invalidation between the snapshots at t−30 s and t+30 s, and trade continuity in the lookback.

**H1:** adding `nli` to the baseline reduces out-of-sample squared error of `ret_30s_bp`, with a **positive** coefficient (net bid replenishment relative to the ask side precedes a rising mid).

**Models** (`evaluate.py`): OLS, symbol intercepts, common slopes, features z-scored per symbol using training rows only. Baseline B: `mom_bp + flow`. Full F: B + `nli`. No hyperparameters and nothing searched.

**Split:** campaign slots 1–25 are training and 26–50 are held out (section 4a). Outcome windows never cross sessions. On the 30 s grid with a 30 s horizon, consecutive outcomes are non-overlapping within a symbol.

**Acceptance (all required; otherwise NOT ACCEPTED, with no respecification):**
- **A0 sample:** exactly 50 admitted slots (captured or marked missed); ≥ 1,500 eligible training rows and ≥ 1,500 eligible held-out rows (pooled over symbols). Thresholds are unchanged from `f92bbae`.
- **A0 coverage:** valid-row share ≥ 70% for each symbol over all sessions.
- **A1 sign:** `nli` coefficient in F > 0 on training.
- **A2 held-out:** the per-timestamp loss differential d_t = Σ_s (e_B² − e_F²) has mean > 0, with a one-sided Newey–West (lag 4) t-test p < 0.01. C2: autocovariance terms are summed within each session only, never across a session boundary. The lag and threshold are unchanged.
- **A3 consistency:** held-out ΔSSE > 0 in at least 2 of 3 symbols.

If a symbol has no or constant training values for a feature, the result is *not evaluable*, which counts as NOT ACCEPTED.

**Power:** not computed. Sentinel data give no prior effect size for `nli`, and the sample thresholds are fixed design choices. A NOT ACCEPTED result on the minimum sample is therefore weak evidence of absence.

**Interpretation limit:** acceptance means statistical incremental information in held-out midquote returns only. It is not economic value: there are no spreads, fees, latency or fills. Any economic follow-up is a separate protocol.

## 4a. Prospective sample, schedule and stopping (fixed before any evaluation acquisition)

- **Campaign:** exactly **50 attended evaluation sessions of 900 s** (500,000 frames, 1 GiB each). Slots 1–25 are training and 26–50 are held out. All cite one passed sizing gate (release ID and raw SHA-256).
- **Schedule (session-selection control):** before slot 1, the founder writes `schedule.json` with 50 slot windows and publishes it, or its SHA-256, to Git. Admission enforces:
  - windows of at most 1 h, in index order;
  - each window starting at least 15 min after the previous one ends, and none before 2026-12-13T00:00:00Z;
  - every evaluation authorization citing the schedule hash with its window exactly equal to its slot.

  Inside a window, the session starts as soon as practicable. The start must not depend on market conditions, and no charts or feeds are consulted to choose it.
- **Missed slots:** a slot not started within its window is marked missed (`campaign missed`, only after the window ends). It counts with zero rows and is **never replaced or rescheduled**. A captured slot can never be marked missed.
- **Early stops** count as captured, with whatever valid rows replay yields. There is no re-run.
- **Order:** slots run in index order. Capture spans are strictly increasing and non-overlapping. Duplicates of any kind are refused.
- **Progress without evaluation:** `campaign progress` reports, per slot, only status, stop reason, frame count, raw SHA-256 and counts of decision, valid and eligible rows, plus cumulative eligible rows against 1,500/1,500. It prints no features, returns or model output. The founder pushes `progress.json` after each slot, so the raw hash of every captured slot is on record before later slots. A slot whose hash was published can never later appear as missed.
- **Single evaluation:** `campaign evaluate` runs once, after slot 50. `evaluate.py` refuses any other campaign size. If A0 fails, the result is **INSUFFICIENT — NOT ACCEPTED**: no slot 51 and no re-run.

### 4b. Feasibility of 50 × 15 min (assessed; planning only, not a criterion)

- **Startup and end losses.** A decision at t needs a valid snapshot at t−30 s and an outcome at t+30 s inside the session. Measured by replay on a clean synthetic 900 s session (test `SessionYield`), this gives **27–28 eligible decision times per symbol of 30** (start offsets 0, 5 and 29 s). That is a clean maximum of **81–84 rows per session** and **2,025–2,100 rows per half**.
- **Margin.** A0 needs 1,500 per half, so pooled eligibility must reach **71–74% of the clean maximum**. Each missed slot costs about 84 rows. At full per-session yield, about 6 missed slots per half exhaust the margin; at 80% yield, about 3. **The design is feasible but marginal.** Real-data losses (stale heartbeats, invalidations, undefined `nli`) are unknown until the sizing trial.
- **Session boundaries.** Outcome windows never cross sessions, and the first and last 30 s of each session are lost by construction (already included above). z-scores pool training slots.
- **Serial dependence.** Within a session, consecutive 30 s outcomes do not overlap, but the next lookback contains the previous outcome window. NW lag 4 (2 min) covers that. Cross-session terms are excluded; slots are at least 15 min apart.
- **Pre-campaign feasibility gate** (section 6): the sizing trial's eligible row count (a count only) must reach **≥ 68 of the 81–84 maximum**, about 81%, which tolerates about 2 missed slots per half. Below that, scheduling the campaign is expected to end INSUFFICIENT, and the founder decides before any schedule is written.

## 5. Secondary (descriptive, labelled, no acceptance claim)

`depth_imb` (10 bp USD depth imbalance level), `ret_10s_bp` and `ret_60s_bp` (60 s overlaps the 30 s grid, so it needs HAC), the classification components, same-price refill (fraction and time to full refill within 10 s, censored at invalidation or snapshot), migration, per-pair lag, invalidation reasons and excluded shares.

## 6. Bounded acquisition-sizing trial (PREPARED — requires separate founder authorization)

Purpose: measure rates and integrity, not predictive value. The output is never used in sections 3–5.

- **One run:** `python -m pred002.capture --out NEW_DIR --authorization SIZING_AUTH.json`. The purpose `sizing` fixes the limits at exactly 900 s, 500,000 frames and 1 GiB (16 MiB reserved for stop metadata). Maximum message 16 MiB; receive queue 32. Then `python -m pred002.replay NEW_DIR/raw.jsonl NEW_DIR/replay`.
- **Sizing vs. evaluation:** sizing measures rates and integrity only. It needs no campaign index and no gate, and it can never be evaluation data. Evaluation needs the passed sizing gate, a campaign index and the evaluation limits.
- **Preconditions** (carried over from ORC-002-C1): `websockets==17.4`; a clock sync check before the run (Windows: `w32tm /query /status`); an empty new output directory; the raw SHA-256 recorded by the founder.
- **Report:** stop reason; 9/9 acknowledgements; per product/channel frames, bytes and largest frame; maximum frames per second; heartbeat age; per-pair lag p50/p99/max; invalidations with reasons; trade-continuity counts; book-valid share of 10 s snapshots; share of finalized depletion that is ambiguous; disk free before and after.
- **The sizing run itself is unchanged** (900 s, 500,000 frames, 1 GiB, purpose `sizing`). It remains excluded from evaluation and can never fill a campaign slot.
- **Gate check:** `python -m pred002.campaign sizing-check ROOT` (count-only; writes `sizing_check.json`). In addition to the items below, it rejects the evidence for any unparseable outer line or inner body, any ordinal not equal to its line number from 0, any line from another session, a missing final newline, or a mismatch between `summary.json` byte/frame counts and the raw file. It records the raw SHA-256, which the founder seals independently before replay. Book validity uses **all 10 s snapshots** as its denominator, not the 30 s decision rows.
- **SZ-2 carried forward (C5).** The founder reported SZ-2: PASS on all 11 checks; 46,549 frames; 26,742,136 bytes; 84 eligible rows; 100% book validity on 10 s snapshots for BTC, ETH and SOL; zero trade-continuity faults; raw SHA-256 `e12b5c3a8c68fb71f839f31c916c9e3451ae7b6ad0f7be549d53f2ce2df6a9ff`. These figures are founder-reported; Claude has not seen the archive. SZ-2 ran under C4 digest `4eb39e69…0f2f`.
  - C5 leaves `capture.py` and `replay.py` byte-identical to C4, so acquisition behaviour and every gate count are unchanged. **No new sizing acquisition is required.**
  - `admission.COMPATIBLE_SIZING` pins the C4 digest to the SHA-256 of those two files. `sizing-check` accepts SZ-2's authorization only while both pins match. New captures and every evaluation authorization still require the current digest.
  - The founder re-runs `campaign sizing-check ROOT` under C5 (offline, no acquisition). `campaign slot` refuses to start unless `sizing_check.json` shows a pass for the exact raw archive in `ROOT/sizing`.
- **Capture frame ceiling (C3):** capacity is checked before each receive, so no frame beyond the limit is received and discarded.
- **Gate before writing the 50-slot schedule** (evidence for a founder decision, not automatic): stop = `duration`; 9/9 acknowledgements; book valid in ≥ 95% of snapshots per symbol; zero trade-continuity faults; per-pair lag p99 < 1 s; largest frame < 16 MiB; frames and bytes < 50% of the 900 s limits (an evaluation slot has the same limits); **eligible decision rows ≥ 68** in the sizing replay `summary.json`, using `primary_eligible_rows` summed over symbols (a count only; no values inspected).

## 7. Exact authorization (enforced by `admission.py` before any connection, and again at evaluation)

The founder writes one JSON file per session, with **exactly** these keys:

```json
{"release_id": "PRED002-SZ-1", "purpose": "sizing", "candidate_digest": "<python -c \"from pred002.admission import candidate_digest as d; print(d())\">",
 "seconds": 900, "frames": 500000, "bytes": 1073741824,
 "not_before_utc": "2026-12-14T15:00:00Z", "not_after_utc": "2026-12-14T19:00:00Z",
 "campaign_index": null, "sizing_release_id": null, "sizing_raw_sha256": null, "schedule_sha256": null}
```

For evaluation: `"purpose": "evaluation"`, `seconds` 900, `frames` 500000, `bytes` 1073741824, `campaign_index` 1–50, `sizing_release_id` and a 64-hex lowercase `sizing_raw_sha256` naming the passed sizing session, a 64-hex `schedule_sha256`, and a window equal to the slot's. For sizing, `schedule_sha256` is null. `campaign slot` writes evaluation authorizations automatically.

Rules:
- The digest must equal this candidate's.
- The limits must equal the purpose's fixed values.
- The window must be positive, at most 24 h, and contain the start time.
- Evaluation windows must start at or after 2026-12-13T00:00:00Z.
- Release IDs match `[A-Za-z0-9._-]{1,64}`.
- The output directory must not exist.

Capture copies the authorization and writes `session.json` (session ID, release ID, purpose, campaign index, digest, authorization SHA-256 and start time) **before** connecting. No credentials belong in this file.

## 8. Founder-local campaign readiness (Windows PowerShell 5.1, from the repository root; `ROOT` = the campaign folder that holds `sizing\` from SZ-2)

Each live step needs its own founder authorization; none is granted here.

**A. Pin the candidate (offline)**
```
git fetch origin claude/pred-002-i-c5
git checkout <C5 commit SHA>
cd pred002; Get-Content MANIFEST.sha256      # compare against Get-FileHash -Algorithm SHA256 <file>
cd ..; python -c "from pred002.admission import candidate_digest as d; print(d())"
```
Use a clean checkout. The digest printed must equal the C5 digest in `PRED-002-I-C5_DELTA.md`.

**B. Re-verify SZ-2 under C5 (offline; no acquisition)**
```
Get-FileHash -Algorithm SHA256 ROOT\sizing\raw.jsonl      # must be E12B5C3A...A9FF
python -m pred002.campaign sizing-check ROOT              # expect 11 x PASS, SIZING GATE PASSED
```
Push `ROOT\sizing_check.json`, without the raw archive. If any item fails, stop and report: no schedule is written.

**C. Write and publish the schedule (before slot 1)**

Write `ROOT\schedule.json` with exactly 50 slots: each window at most 1 h, in index order, each starting at least 15 min after the previous window ends, the first on or after 2026-12-13T00:00:00Z.
```
python -m pred002.campaign schedule ROOT                  # prints schedule_sha256
```
Commit `schedule.json` (or its SHA-256) to Git **before** starting slot 1. The schedule cannot change afterwards: every authorization cites its hash.

**D. Each slot, in order, inside its window**
```
w32tm /query /status                                       # clock sync check
python -m pred002.campaign slot ROOT --index K             # writes ROOT\auth\slotKK.json and records 15 min
python -m pred002.campaign progress ROOT                   # counts only
```
Push `ROOT\progress.json` after every slot. Start as soon as practicable after the window opens. Do not consult charts or feeds to choose the start, and do not re-run a slot. If a window passes unused:
```
python -m pred002.campaign missed ROOT --index K           # only after the window has ended
```

**E. After slot 50 only (needs a separate authorization)**
```
python -m pred002.campaign evaluate ROOT
```
This is a single evaluation. INSUFFICIENT counts as not accepted, with no extension.

`schedule.json` format: `{"campaign": "PRED-002-I-C2", "slots": [{"index": 1, "not_before_utc": "…Z", "not_after_utc": "…Z"}, … 50 entries]}`. The campaign tag stays `PRED-002-I-C2`, the version that defined the schedule format.
