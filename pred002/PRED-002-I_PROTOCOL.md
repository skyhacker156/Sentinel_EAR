# PRED-002-I — FROZEN prospective protocol

**Freeze point:** the Git commit that first introduces this file on `claude/pred-002-i`. Checksums are in `pred002/MANIFEST.sha256`. Any change to this file, `pred002/replay.py` or `pred002/evaluate.py` after the freeze voids the protocol for any session already captured.

**Authority:** offline design and implementation only (founder PRED-002-I). Nothing here authorizes capture, acquisition, broker access or execution. PRED-001A STOP and all historical holds are preserved. No observations of any kind have been accessed under this protocol.

## 1. Question

Do continuous public order-book changes carry **incremental** information about the next 30 s midquote return beyond price momentum and signed execution flow?

## 2. Data eligible for evaluation

- Only sessions captured by `pred002/capture.py` at the freeze commit (or a later commit that leaves `replay.py`/`evaluate.py` byte-identical), **started after the freeze commit**, under a separate founder authorization.
- Excluded from evaluation in every role: OP01, BB-001/002 data, ORC-002-R1/R2 and any other prior recording. These may be used only to debug code, never to set or check anything in sections 3–5.
- Every authorized session enters in chronological order. There is no post hoc exclusion; exclusions are only the mechanical invalidation rules in `replay.py`.
- The sizing trial (section 6) is **not** an evaluation session.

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

**Split:** sessions ordered chronologically; the first ⌊n/2⌋ are training and the rest are held out. Outcome windows never cross sessions. On the 30 s grid with a 30 s horizon, consecutive outcomes are non-overlapping within a symbol.

**Acceptance (all required; otherwise NOT ACCEPTED, with no respecification):**
- **A0 sample:** n ≥ 2 sessions; ≥ 1,500 eligible training rows and ≥ 1,500 eligible held-out rows (pooled over symbols).
- **A0 coverage:** valid-row share ≥ 70% for each symbol over all sessions.
- **A1 sign:** `nli` coefficient in F > 0 on training.
- **A2 held-out:** the per-timestamp loss differential d_t = Σ_s (e_B² − e_F²) has mean > 0, with a one-sided Newey–West (lag 4) t-test p < 0.01.
- **A3 consistency:** held-out ΔSSE > 0 in at least 2 of 3 symbols.

**Power:** not computed. Sentinel data give no prior effect size for `nli`, and the sample thresholds are fixed design choices. A NOT ACCEPTED result on the minimum sample is therefore weak evidence of absence.

**Interpretation limit:** acceptance means statistical incremental information in held-out midquote returns only. It is not economic value: there are no spreads, fees, latency or fills. Any economic follow-up is a separate protocol.

## 5. Secondary (descriptive, labelled, no acceptance claim)

`depth_imb` (10 bp USD depth imbalance level), `ret_10s_bp` and `ret_60s_bp` (60 s overlaps the 30 s grid, so it needs HAC), the classification components, same-price refill (fraction and time to full refill within 10 s, censored at invalidation or snapshot), migration, per-pair lag, invalidation reasons and excluded shares.

## 6. Bounded acquisition-sizing trial (PREPARED — requires separate founder authorization)

Purpose: measure rates and integrity, not predictive value. The output is never used in sections 3–5.

- **One run:** `python -m pred002.capture --out NEW_DIR --authorization <FOUNDER_ID>` with defaults 900 s, 500,000 frames and 1 GiB (16 MiB reserved for stop metadata). Maximum message 16 MiB; receive queue 32. Then `python -m pred002.replay NEW_DIR/raw.jsonl NEW_DIR/replay`.
- **Preconditions** (carried over from ORC-002-C1): `websockets==17.4`; a clock sync check before the run (Windows: `w32tm /query /status`); an empty new output directory; the raw SHA-256 recorded by the founder.
- **Report:** stop reason; 9/9 acknowledgements; per product/channel frames, bytes and largest frame; maximum frames per second; heartbeat age; per-pair lag p50/p99/max; invalidations with reasons; trade-continuity counts; book-valid share of 10 s snapshots; share of finalized depletion that is ambiguous; disk free before and after.
- **Gate for a later multi-hour proposal** (evidence for a founder decision, not automatic): stop = `duration`; 9/9 acknowledgements; book valid in ≥ 95% of snapshots per symbol; zero trade-continuity faults; per-pair lag p99 < 1 s; largest frame < 16 MiB; linear projection to 4 h (×16) of both frames and bytes < 50% of the CAP ceilings (5,000,000 frames; 8 GiB).
