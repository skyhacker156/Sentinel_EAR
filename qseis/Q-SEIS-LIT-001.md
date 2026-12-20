# Q-SEIS-LIT-001 — Literature reconnaissance: earthquake magnitude revision (Claude)

Founder dispatch SUBUTAI — Q-SEIS-LIT-001, 2026-12-20. One bounded documentary reconnaissance: 12 primary
sources, USGS documentation, and the EDS-001-B-P probe (`da5773c`). No event-stream acquisition,
implementation, simulation, execution or charter amendment. BRIDGE-001 STOP and all holds preserved.
Activation NONE.

## Disposition: **STOP**

The descriptive Q-SEIS question (how far first-posted magnitudes sit from reviewed ones) is established
prior art and documented operational knowledge. The one question whose novelty could not be established,
whether a magnitude's revision trajectory at catalog timescales predicts its eventual reliability, fails the
SL-GOV-FOUNDATION-001 non-triviality test (F3) on documentary grounds. Its evidence path also needs weeks of
prospective collection in an unfamiliar domain. Neither alone would be decisive; together they leave no
admissible design.

## 1. What is established

**Preliminary magnitudes are biased low for larger events, and the bias is known.** Coughlin and colleagues,
working with USGS NEIC staff, compared the earliest PDL magnitudes with final catalog values days to weeks
later. Initial values often underestimated moderate and large earthquakes, while small-event estimates were
less biased [Coughlin 2017](https://doi.org/10.1088/1361-6382/aa5a60). USGS documents the same pattern
operationally: an initial global estimate within about 20 minutes, a first update within hours, and further
changes during catalog assembly. It describes 0.2–0.3 unit differences between agencies as ordinary
uncertainty (USGS FAQs, below). The full scale of revision under recalibration has also been measured. When
southern California redefined ML, 96% of events changed magnitude, by +1.5 to −2.3 units, mean −0.13
[Tormann 2010](https://doi.org/10.1785/0120090124) (not read in full). Catalog magnitude uncertainty, and how it
propagates into rate estimates and forecasts, was quantified by
[Werner 2008](https://doi.org/10.1029/2007jb005427) (not read in full).

**Why magnitudes change is documented, and it is procedural.** Revisions come mainly from two sources. One is
switching magnitude type, for example to Mw once available, by fixed size thresholds. The other is analyst
review that changes the location or the stations used (Alaska Earthquake Center explainer; USGS FAQ). ComCat
keeps superseded product versions and picks a preferred one by weight, then recency (ComCat product
documentation).

**Sequential estimation and convergence are a mature field in early warning (seconds to minutes).**
- *Rupture determinism.* Whether final magnitude is set early was argued directly:
  [Olson 2005](https://doi.org/10.1038/nature04214) (not read in full) for, and
  [Rydelek 2006](https://doi.org/10.1038/nature04963) (not read in full) against.
  [Meier 2016](https://doi.org/10.1002/2016GL070081) (not read in full) found a universal initial rupture
  behaviour. That implies magnitude cannot be known before the rupture has grown.
- *Saturation.* The time-window dependence of peak-displacement saturation is explained by a non-deterministic
  growth model, which gives Bayesian time-dependent magnitude uncertainty
  [Trugman 2019](https://doi.org/10.1029/2018jb017093) (not read in full).
- *Limits on warning.* The trade-off between timeliness and accuracy limits useful warning for strong shaking
  [Minson 2018](https://doi.org/10.1126/sciadv.aaq0504) (not read in full).
- *Calibration.* Calibrated probabilistic real-time magnitude estimation has been studied with deep learning,
  including calibration diagnostics [Münchmeyer 2021](https://doi.org/10.1093/gji/ggab139) (not read in full).
- *Operations.* ShakeAlert's magnitude evolution is compared routinely against ComCat
  [Lux 2024](https://doi.org/10.1785/0120230259) (not read in full). Its V3 adds an alert pause, an explicit
  speed-versus-accuracy stopping rule [McGuire 2025](https://doi.org/10.1785/0120240189) (not read in full).
- *Teleseismic convergence.* Convergence over tens of minutes is documented for W-phase Mw. Tohoku's solutions
  converged to Mw ≈ 9.0 about 40 minutes after origin, while traditional early magnitudes ran low
  [Duputel 2011](https://doi.org/10.5047/eps.2011.05.032) (not read in full).

## 2. Classification of the six topics

| Topic | Status |
|---|---|
| 1. Preliminary vs reviewed magnitude | **Established prior art** (Coughlin 2017; USGS documentation). Directly equivalent for global NEIC events, at least qualitatively |
| 2. Sequential estimation and convergence | **Established** (EEW and W-phase literature) |
| 3. Predictive information in revision trajectories | Seconds scale: **established** (Trugman 2019; Münchmeyer 2021). Catalog scale (minutes to weeks): **novelty not established**. No direct study found |
| 4. Revision timing vs eventual reliability | **Adjacent, non-equivalent** (Coughlin's timing of first notices; USGS processing stages). No direct study found |
| 5. EEW uncertainty, calibration, stopping rules | **Established** (Minson 2018; Trugman 2019; McGuire 2025) |
| 6. Version retention, informative missingness, selection bias | **Unresolved in literature as found**, but it is a data-access property, not a scientific question. EDS-001-B-P (author, 2 events) shows first-posted values are not reliably retained, so historical samples are retention-selected |

## 3. The one surviving question, and why it does not pass

*Candidate.* Given a posted ComCat magnitude, its age, version count, magnitude type and contributing source,
how well calibrated is it as a predictor of the reviewed value, and does the trajectory add information beyond
current value and type?

*F3, non-triviality: fails on documentary grounds.* The trajectory largely records which processing stage a
version comes from: an automatic solution, a type switch at documented thresholds, analyst review, catalog
assembly. Any "information in the trajectory" would mostly rediscover USGS procedure, which is known by
construction and documented. A residual effect beyond stage and type might exist. No source examined suggests
one, and the record offers no prior reason to expect it.

*Evidence path: costly.* Because early versions are not reliably retained, a clean sample needs prospective
capture of real-time feed versions over weeks, then waiting for review. That is a laptop-scale collector, but
it is a new acquisition campaign outside Sentinel's domain, for a likely result of modest significance.

*Comparator.* The natural baseline is "current value, with a type-specific spread". It is strong because of the
same procedural structure, so beating it is improbable and failing to beat it is uninformative.

## 4. Limitations

- Bounded search: 8 web searches, one full-text account (Coughlin 2017, via ar5iv; its bin-level numbers were
  not given in text). Other papers were read from abstracts or snippets only and are marked.
- Seismological agency reports, the ISC literature and non-English sources were not searched. A direct catalog
  revision study may exist there, so absence of evidence for topics 3 and 4 is weak.
- The NCEDC automatic-versus-reviewed comparison (AGU 2003 poster) and a third-party ComCat revision archive
  were seen in searches. They are not counted: not peer-reviewed.
- Author disclosure: Claude designed Q-SEIS and ran the EDS-001 probe.

## 5. Consequence for the charter

Q-SEIS does not supply a Goal 2 study. Goal 2 remains unmet. No amendment is proposed. EDS-001 can be recorded
as closed at the documentary stage if the founder adopts this STOP.

## Documentation consulted (not counted among primary sources)

- USGS, "Why/When does the USGS update the magnitude of an earthquake?" — https://www.usgs.gov/faqs/whywhen-does-usgs-update-magnitude-earthquake
- USGS, "Why do USGS earthquake magnitudes differ from those published by other agencies?" — https://www.usgs.gov/index.php/faqs/why-do-usgs-earthquake-magnitudes-differ-those-published-other-agencies
- USGS, "How Products Work in ComCat" — https://earthquake.usgs.gov/data/catalog/products.php
- Alaska Earthquake Center, "Why magnitudes evolve in the minutes after an earthquake" — https://earthquake.alaska.edu/why-magnitudes-evolve-minutes-after-earthquake
- EDS-001-B-P probe, `claude/eds-001-b` @ `da5773c`
