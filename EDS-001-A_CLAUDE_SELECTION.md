# EDS-001-A — Evidence-driven research problem selection (Claude)

Sentinel Labs / Subutai / EDS-001-A · 18 December 2026. Assessment only.

- **Closed lines:** PP-001-A and ODA-001-A STOP accepted and closed without implementation. MARKET sequence, MINI, PRED-001A and HFX-001 economic STOP remain closed.
- No data acquisition, implementation, experiments or paid resources. Activation NONE.

**Selection rule.** A candidate is ADMITTED only if a **concrete unresolved question** exists that **freely available, independently timestamped evidence** can resolve, and can resolve prospectively. Having a dataset is not a reason. A question already answered in the literature is STOP.

**Required structure.** Each environment must show four things:
- (a) the underlying event time;
- (b) the time the information was received or published;
- (c) the delay between the two;
- (d) a later outcome, recorded independently of (b).

## Candidates

### 1. Seismology: USGS ANSS ComCat, rapid versus reviewed earthquake parameters (outside the four named domains; a public hazard-information system)
- **Structure:**
  - (a) origin time, a physical event estimated from waveforms;
  - (b) a version timestamp (update time) on every contributed product as it passes through the Product Distribution Layer;
  - (c) publication minus origin;
  - (d) the reviewed or final catalog magnitude and location.
- **Accessibility:** free public FDSN event web service and GeoJSON. Historical superseded product versions are believed to be retrievable per event; **confirm before any work**.
- **Ground truth:** strong but not perfect, since the reviewed magnitude is itself an estimate. It is authoritative and produced independently of the rapid release.
- **Identifiability:** high. Origin time is physical and publication time is machine-stamped. USGS documents why magnitudes are revised: more data arrive, and the magnitude type changes.
- **Prior art:**
  - Underestimation of large events in the initial release is documented: Coughlin et al., arXiv 1611.09812, initial versus final comparison.
  - Magnitude convergence in earthquake early warning (EEW) systems is heavily studied: ElarmS/G-larmS, Early-est, ML final-magnitude prediction.
  - **Apparently unaddressed:** a public, preregistered calibration audit of the *operational ComCat first-posted magnitude* as a predictor of the final magnitude, conditioned on publication latency, magnitude type and contributing network, scored prospectively on future events.
- **Unresolved question (Q-SEIS):** *Is the first-posted ComCat magnitude a calibrated estimate of the reviewed magnitude? Is any bias predictable at publication time from latency, magnitude type and network alone, so that a fixed, preregistered correction reduces error on events that have not yet occurred?*
- **Falsifiability:** excellent. Earthquakes occur continuously, so a correction frozen on history is scored on the next N events, and the reviewed values settle within days to weeks.
- **Compute:** trivial (catalog metadata only).
- **Significance:** moderate. Rapid magnitudes drive alerting products, and users of the feeds act on first-posted values.
- **Kill condition:** if a literature check (step 0, no data) finds a published latency-conditional calibration of operational ComCat or NEIC first releases, then STOP.
- **Verdict: ADMIT** (subject to the step-0 prior-art check).

### 2. Aviation: FAA ATCSCC Ground Delay Program advisories versus BTS realized delays
- **Structure:** (a) the capacity shortfall or weather; (b) advisory issue time and revisions (ATCSCC advisory archive); (c) issue time relative to delay onset; (d) BTS carrier-reported actual departure and arrival times.
- **Accessibility:** free. BTS publication lags by months.
- **Ground truth:** good for times, though carrier-reported; the weather is also observable (METAR).
- **Prior art:** **saturated.** GDP duration prediction, revisions and their cost, decision consistency and causal analysis of excess delay are all extensively studied (NASA Ames, Berkeley/NEXTOR, Ren–Kim–Kuhn, arXiv 2405.11211).
- **Falsifiability:** limited by the BTS lag. The Sentinel TRX/CAS line already used BOS delay data.
- **Verdict: STOP.** No open question is left that this evidence uniquely resolves.

### 3. Distributed computing: public status-page incidents versus actual outage onset
- **Structure:** (a) outage onset; (b) the posting time of the status-page incident; (c) disclosure lag; (d) resolution.
- **Ground truth:** **weak.** Onset is self-reported by the provider and often revised. Independent observation needs proprietary third-party monitors.
- **Prior art:** recent and direct. An IJCA (Nov 2026) reconstruction covers a decade of cloud incident lifecycles from the public record; there are also vendor reports on disclosure lag (UptimeRobot 2026; Metrist via Catchpoint).
- **Verdict: STOP.** Onset can't be identified independently, and the question is already worked.

### 4. Public forecasting: NWS watches and warnings versus storm reports, and economic data vintages (ALFRED)
- **Structure:** (a) the event or reference-period value; (b) forecast or vintage issue time; (c) lead time or revision lag; (d) the verified outcome or final revision.
- **Accessibility and ground truth:** excellent and free.
- **Prior art:** **saturated.** Official NWS warning verification statistics exist, and the real-time-data and revision literature is large.
- **Verdict: STOP.** Answering a known question with a clean dataset would be manufacturing a hypothesis.

### 5. Financial markets: SEC EDGAR acceptance timestamps, 8-K event dates and price outcomes
- **Structure:** (a) the 8-K event date; (b) EDGAR acceptance and posting times; (c) event-to-filing and acceptance-to-posting lags; (d) returns.
- **Prior art:** **saturated.** Rogers–Skinner–Zechman (2017) on dissemination lag, plus extensive studies of event date versus filing date price discovery.
- **Constraints:** intraday outcomes need paid data. The domain is adjacent to the closed MARKET sequence and HFX-001.
- **Verdict: STOP.**

## Ranking
1. **Seismology, Q-SEIS: ADMIT** (the only admissible candidate)
2–5. Aviation, distributed computing, public forecasting, financial markets: **STOP**

## Recommended next dispatch (for orchestrator decision; nothing started)
**EDS-001-B, step 0 only:** a no-data literature and documentation check.
- (i) prior calibration studies of operational NEIC/ComCat first-posted magnitudes;
- (ii) whether ComCat exposes superseded product versions with update times for historical events.

Proceed to a preregistered protocol only if (i) finds no prior answer and (ii) is confirmed. Otherwise close EDS-001 with no admissible candidate.
