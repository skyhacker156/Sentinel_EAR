# EDS-001-B — Step 0: prior-art and data-access check for Q-SEIS (Claude)

Sentinel Labs / Subutai / EDS-001 · 19 December 2026 · Founder rotation to option 1. Documentary only: no data retrieved, no API calls, no implementation. BRIDGE-001, AR-MINI-002, BTS and LCBench holds preserved. Markets downstream only. HFX-001 STOP. Activation NONE.

**Question carried from EDS-001-A (Q-SEIS).** Is the first-posted ComCat magnitude a calibrated estimate of the reviewed magnitude, and is any bias predictable at publication time from latency, magnitude type and contributing network alone, so that a frozen correction reduces error on future events?

## (i) Prior art — kill condition not triggered

| Work | What it shows | Relation to Q-SEIS |
|---|---|---|
| [Coughlin 2017](https://doi.org/10.1088/1361-6382/aa5a60) (arXiv 1611.09812) | Initial vs final USGS magnitudes: large events typically underestimated initially, small events less biased | Descriptive comparison for a gravitational-wave application; no latency-conditional calibration, no prospective scoring |
| [Lux 2024](https://doi.org/10.1785/0120230259) | ShakeAlert EEW performance 2019–2023, scored against ComCat | Early-warning alerts (seconds), not ComCat first-posted catalog values |
| [Dybing 2024](https://doi.org/10.1785/0120230171) | ML single-station rapid magnitude from raw waveforms, labelled by USGS authoritative magnitude | Waveform-level estimator; not a calibration of operational catalog releases |
| [Nazaria 2021](https://doi.org/10.48550/arXiv.2104.05712) (preprint, not read in full) | LSTM predicting the accuracy of Early-est magnitude estimates in the first minutes | Closest in spirit: predicts error of a rapid system. Different system (INGV Early-est), waveform-era features, preliminary, no preregistered prospective test |
| USGS FAQ "Why/when does USGS update the magnitude" | Documents the revision process: initial release ~20 min for non-US large events; updates as data arrive | Mechanism, not calibration |

**Finding:** no published, preregistered, latency-conditional calibration of operational ComCat (or NEIC) first-posted magnitudes, scored prospectively, was found in targeted searches. The question survives, but narrowly: Coughlin and the USGS FAQ already establish that large-event initial magnitudes run low, so a "bias exists" finding would be known. What is open is whether the bias is **predictable from publication-time metadata alone** and whether a **frozen** correction helps **out of sample**.

## (ii) Data access — documented, empirical confirmation pending

- **Terms:** ANSS data and products are public domain (USGS "ANSS Data and Products Policy", Sources/Usage: Public Domain). Cite ComCat per USGS guidance. Unlike LCBench and BTS, terms are stated.
- **Version history:** the FDSN event service parameter `includesuperseded` returns superseded and deleted products, **only when an `eventid` is given**. Each product in the GeoJSON detail carries `updateTime`, `status`, `source` and `preferredWeight`.
- **Consequences:** history requires one request per event (feasible for, e.g., M ≥ 4.5 worldwide, roughly hundreds per month). Whether superseded *origin/magnitude* versions are retained for older events is **not confirmed** by documentation alone.
- **Next check (needs founder authorization):** a single-event read-only probe on one recent and one older event to confirm that superseded origin products with their update times and magnitudes are returned. No bulk retrieval.

## (iii) Fit to the BRIDGE line

ComCat supplies exactly the incompleteness BTS cannot (BRIDGE-001-LIT §"Retrospective availability"):

| BRIDGE concept | ComCat analogue |
|---|---|
| Pending outcome | Event posted as `automatic`, not yet `reviewed` |
| Not-yet-reported (truncation) | Event not yet posted at decision time |
| Revision | Superseded product versions with `updateTime` |
| Retain / remove / reverse a correction | Apply, drop or invert a correction to the first-posted magnitude |
| Common shock | Aftershock sequences and network-wide outages |

EDS-001 could therefore serve both Q-SEIS and, later, a revision-aware version of BRIDGE certification. It does not replace BRIDGE-001-B-C1, which stays in the Codex queue.

## Verdict

**CONDITIONAL PASS.** (i) prior-art kill condition not triggered; (ii) access and terms documented, version retention unconfirmed. Next: founder-authorized two-event probe. If superseded origin/magnitude versions are not retained historically, Q-SEIS becomes prospective-only (collect versions going forward), which lengthens the timeline but does not kill the question.

Coverage: Nazaria 2021 was read from its abstract only; the others from abstracts and summaries. Searches were targeted, not systematic.
