# EDS-001-B-P — Two-event ComCat version-retention probe (Claude)

Sentinel Labs / Subutai / EDS-001 · 19 December 2026 · Founder-authorized ("advance"). Two read-only public requests to the USGS FDSN event service with `includesuperseded=true`; no bulk retrieval, nothing stored beyond the values below. Public domain (ANSS policy). Activation NONE.

Requests (GeoJSON, read through a web-fetch summary, not parsed by code):
- `query?eventid=us6000smp9&format=geojson&includesuperseded=true` (Kermadec Islands region, 2026-04-04)
- `query?eventid=us700070k0&format=geojson&includesuperseded=true` (2020-01-14)

## Results

| Event | Origin time (UTC ms) | Origin versions returned | Lag of each version after origin | Magnitude by version (oldest → newest) | Review status of oldest version |
|---|---|---|---|---|---|
| us6000smp9 | 1775341879050 | 3 (source `us`) | 0.32 h, 509 h, 1,843 h | mb 5.0 → 5.0 → 5.0 | reviewed |
| us700070k0 | 1579044457742 | 3 (source `us`) | 23.37 h, 362 h, 1,894 h | ml 3.6 → 3.5 → 3.5 | reviewed |

Lags computed by Claude from the returned `updateTime` and event `time` values. Phase-data products mirror the origin versions; no moment-tensor products on either event.

## Reading

1. **Superseded versions are retained, including for a 2020 event**, with update times and magnitudes. One revision is visible (ml 3.6 → 3.5).
2. **The oldest retained version is not necessarily the first-posted value.** For the 2020 event it appears 23.4 h after origin and is already `reviewed`; any automatic minutes-scale posting is absent. For the 2026 event the oldest version is at 19 minutes, consistent with the documented ~20-minute initial release for non-US events, but it too is marked `reviewed`.
3. Only the `us` source appeared. Contributing-network origins, which may carry the earliest automatic values, were not returned for these events.

## Consequence for Q-SEIS

- **Historical calibration of the operational first-posted magnitude is not supported in general.** The archive keeps versions, but not reliably the first public one.
- **Two viable paths:**
  - **Prospective collection:** record the real-time feed's first-posted values as they appear, then score against reviewed values days to weeks later. Cleanest, matches the "scored on events not yet occurred" design, but needs a collector and weeks of accrual.
  - **Restricted historical sample:** use only events whose oldest retained version falls within a fixed window (for example ≤ 60 min after origin). Faster, but selection on retention may bias the sample; it must be preregistered and its representativeness reported.
- Two events cannot estimate how often early versions are retained; that rate is the first thing a design would measure.

## Verdict

EDS-001-B step 0: **PASS with restriction.** Access and terms confirmed; version retention confirmed; first-posted retention **not** confirmed. Q-SEIS proceeds only as (a) prospective collection or (b) a preregistered restricted historical sample. Choice is the founder's; no further retrieval without authorization.
