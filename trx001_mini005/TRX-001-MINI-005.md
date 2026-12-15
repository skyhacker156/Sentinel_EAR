# TRX-001-MINI-005: observer reliability monitoring with baseline fallback | Findings

Claude, 2026-12-14/15. Founder-direct dispatch "SUBUTAI — TRX-001-MINI-005". **Exploratory only. Not verification.** No V1 seeds, acquisition, production change or financial activity. HFX-001 STOP and all holds preserved. Activation NONE.

## Provenance

- **Pre-execution declaration:** `PLAN.md` and `mini005.py`, pushed at a99b3ffdea6bb64035b9f561ae33524f4fa9ef1e (04:42:52 UTC) before any world was generated.
- **Executed code** sha256 05080b8a…162481e0, identical to the committed file. One run: `run_8n8v79ke0p3vqfx6gjx1q3921f`, **COMPLETE: 15/15 world-seeds, 862.6 s of 1,200 s.** No re-run or fix. Post-run work was read-only tabulation.
- **Shared code:** the generator, u paths, RH, EST, the oracle and stage-1 cross-fitting are spliced verbatim from MINI-004 (diff-checked).
- **The monitor reuses cached out-of-sample predictions,** so it needs no fits (0.1 s per world-seed).
- **Fits:** 150, all optimal (EFF-C).
- **Environment:** NumPy 2.3.5, SciPy 1.17.0, HiGHS 1.8.0. **Deviation:** CPython 3.13.18 (declared).

**The single pre-declared monitor:** fall back to SBA_H if the exponentially weighted (τ = 60 min) mean of paired completed loss differences (adaptive minus baseline), over same-day turns with gate-out ≤ t − 1, is > 0, or if its effective sample size is below 5.

## Answer to the primary question

**No, not with this rule. The observer detected its deterioration too late, and switched to the baseline too often when nothing was wrong.**

1. **Feedback is delayed.**
   - A prediction's error becomes observable only at gate-out, which is R + delay after the prediction, often 30–90 minutes. The monitor therefore learns of a change from errors made *before* the change, which still favour the adaptive model.
   - After the single reversal (C), median fallback latency was **98–123 minutes** (MON_EST) and 103–116 minutes (MON_RH).
   - In the first 2 hours after a change, the fallback rate *fell* to 0.18–0.31, below its 0.49–0.52 before the change.
   - Fallback peaked at 0.69–0.78 at 120–240 minutes, when the plain observers were already recovering.
2. **The sign threshold chatters.**
   - With small or zero true differences, D̄ > 0 occurs about half the time.
   - Fallback rate: 0.54–0.58 in A, 0.39–0.46 in B, about 0.50–0.55 in D and E.
   - It was about 0.8 at 05–07 everywhere, because of the minimum-evidence default.
3. **Simple forgetting beat monitoring.** RH30 (τ = 30) outperformed both monitored observers in C, D and E, and tied MON_EST in B.

## Overall predictive improvement

Δ against SBA_H in minutes, range across seeds, with the number of seeds whose CI excludes 0. These are exploratory day-block CIs.

| World | RH | EST | RH30 | MON_EST | MON_RH | Oracle |
|---|---|---|---|---|---|---|
| A | −0.002 to −0.001 | −0.001 to −0.000 | −0.000 to +0.000 | −0.000 | −0.001 to +0.000 | 0 |
| B | 0.325–0.485 | 0.329–0.525 | 0.303–0.432 | 0.303–0.452 | 0.296–0.430 | 0.643–0.762 |
| C | 0.162–0.192 | 0.053–0.065 | **0.248–0.312** | 0.037–0.070 | 0.073–0.123 | 1.037–1.142 |
| D | 0.013–0.021 | 0.007–0.022 | **0.026–0.040** | 0.004–0.018 | 0.005–0.018 | 0.949–1.030 |
| E | −0.000 to +0.005 | 0.035–0.054 | **0.056–0.084** | 0.001–0.020 | −0.003 to +0.000 | 0.697–0.743 |

**Monitor against its own observer:**
- MON_EST − EST: B −0.027 to −0.072 (2/3 significantly worse); C −0.016 to +0.005 (no difference); D −0.003 to −0.004; E −0.023 to −0.037 (3/3 worse).
- MON_RH − RH: B −0.029 to −0.055 (3/3 worse); C −0.069 to −0.101 (3/3 worse); D −0.003 to −0.008; E −0.002 to −0.005.

**Incremental value over simple forgetting:**
- MON_EST − RH30: C −0.195 to −0.252 (3/3); D −0.018 to −0.028 (2/3); E −0.036 to −0.076 (2/3); B −0.000 to +0.028 (1/3 positive).
- MON_RH − RH30: C −0.155 to −0.215; D −0.020 to −0.021; E −0.056 to −0.087 (all 3/3); B −0.007 to +0.005.

**On balance, monitoring added nothing over simple forgetting.**

## Post-change behaviour

**Cumulative excess error per change event, first 240 minutes** (Σ over the event's pairs of |e_model| − |e_SBA_H|, in minutes; mean over 90 events per seed):

| C seed | MON_EST | EST | MON_RH | RH | RH30 | Oracle |
|---|---|---|---|---|---|---|
| 1 | +16.8 | +25.3 | +27.5 | +28.5 | +10.4 | −110.3 |
| 2 | +19.3 | +27.4 | +31.5 | +35.0 | +14.7 | −101.7 |
| 3 | +14.8 | +20.6 | +22.9 | +27.5 | +15.4 | −93.5 |

- The monitor reduced EST's post-change excess by about 6–9 minutes per event. RH30 had the lowest excess in two of three seeds and was within 0.6 of MON_EST in the third.
- In D (613–665 events per seed), cumulative excess per event was within ±0.2 minutes for every observer and monitor. Changes are too frequent for any of them to matter.

**C since-change bins** (Δ against SBA_H, range over seeds):

| Bin | MON_EST | EST | RH30 | Fallback rate (MON_EST) |
|---|---|---|---|---|
| 0–120 min | −0.37 to −0.67 | −0.44 to −0.73 | −1.11 to −1.51 | 0.18–0.31 |
| 120–240 min | −0.10 to −0.12 | −0.28 to −0.39 | **+0.54 to +0.85** | 0.69–0.75 |
| 240+ min | +0.20 to +0.28 | +0.28 to +0.31 | +0.75 to +0.85 | 0.52–0.57 |

RH30 does worst at first and recovers first. Its short memory turns over the stale residuals within about 2 hours.

## The other requested measures

- **Detection latency.**
  - C: median 98–123 minutes; 94–99% of events had a fallback within 240 minutes.
  - D: median 6–7 minutes and 73–79% within 240 minutes. That reflects the roughly 50% background fallback rate, not detection.
- **False alarms in stable environments.**
  - Fallback rates were 0.54–0.58 in A and 0.39–0.46 in B.
  - In A this is harmless: MON against H stays within ±0.001 minutes.
  - In B it is costly (next bullet).
- **Foregone benefit from unnecessary fallback (B).**
  - Gross (clipped) 0.29–0.31 minutes per pair; net cost 0.027–0.073 minutes per pair. That net cost is where MON_EST falls below EST.
  - In E, the gross figure is 0.16–0.20 for MON_EST.
- **Recovery time (C).**
  - MON_EST switched back to the adaptive model at a median of 129–271 minutes after the change; 17–22 of 90 events never switched back.
  - Every observer's first post-change bin with Δ ≥ 0 was 240+, except RH30 at 120–240 and the oracle at 0–30.
- **Harm flags.** C: every post-change bin to 240 minutes is harmful for EST and both monitors, and to 120 minutes for RH and RH30. World-level MON against RH30 is negative in C, D and E, and MON against its own observer is negative in B and E. The full list is in `run/seed_*.json`.
- **Negative control (A).** No material effect. World-level |Δ| ≤ 0.002 minutes. The flagged CIs (A1 EST −0.001; A2 RH −0.002) are negligible in size.

## Interpretation and limits

- **The main obstacle is feedback delay.** Any monitor that judges reliability from completed outcomes is structurally late here, by roughly one turnaround plus delay (about 1–2 hours). That is comparable to the harm window it is meant to shorten. A symmetric, zero-threshold rule also has no margin, so it chatters under the null and gives up benefit when the observer is in fact reliable.
- **Shortening memory was simpler and better** in every changing world, at a small cost in stable B (the RH30 to RH gap was −0.02 to −0.05).
- **Limits:**
  - one rule (no thresholds or hysteresis explored, by design);
  - one fold, three seeds per world, one generator family;
  - change processes chosen a priori;
  - descriptive bins without multiplicity control;
  - the bootstrap excludes fitting variance;
  - the observer form still mirrors the generator.
- **Status:** RH, RH30, EST and the monitors remain outside the frozen TRX-001-B-FC / EFF-C protocol. Nothing here changes V1 or historical scoring.

## Files

- `PLAN.md`, `mini005.py`: pre-declared.
- `run/summary.json`, `run/ledger.json`, `run/seed_*.json`: per-seed comparisons, monitor statistics, events, bins and harm flags.
- `run/err_npz_not_committed.sha256`: hashes of the 15 per-pair arrays (about 27 MB, regenerable).
- `SHA256SUMS`.

**Reproduce:** run `python mini005.py` in a clean directory with the declared versions.
