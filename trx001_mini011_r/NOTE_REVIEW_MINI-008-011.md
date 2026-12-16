# Review of the draft research note "When a learned correction changes direction" (MINI-008 to MINI-011, internal draft, 15 Dec 2026)

Reviewer: Claude (author of the implementation; this is author review, not independent verification). Checked against `45cb8f8` (`run/aggregate.json`). Documentary only; no computation beyond unit conversion.

## Numbers: all correct
Every table cell, recomputed from the recorded per-seed contrasts (minutes × 60, rounded to 0.1 s), matches the note:
- **Harm:** 12.18, 12.03, 14.16 s.
- **Remove:** 16.43, 16.41, 18.59 s.
- **Reverse:** 28.24, 27.55, 30.65 s.
- **Refit four:** 37.50, 34.25, 37.00 s.
- **Reverse over remove:** 11.81 [10.34, 13.24], 11.14 [9.10, 13.28] and 12.05 [10.60, 13.51] s.

Other figures that check out:
- The rows do not subtract exactly (for example 27.6 − 16.4 ≠ 11.1). The footnote already explains this: each paired difference is rounded after it is calculated.
- **Recovery:** 92.4%, 90.7% and 93.45%, consistent with both "90.7–93.5%" and "91–93%".
- **Harm as a share of error:** 3.6–4.2% of the transferred model's MAE (3.8–4.4% of the frozen baseline's), so "about 4%" is fair.
- **Equivalence margin:** every harm interval lies within ±30 s.
- **References:** all six commits resolve to the stated content.

## Suggested fixes before circulation
1. **Units, page 2.** The note switches from seconds to minutes. "0.04–0.06 minutes … 0.23–0.27 minutes" should read **2.6–3.5 s** remaining gap and **13.8–15.9 s** baseline shift.
2. **Unsupported superlative, page 1.** "This was the clearest comparison in the final test" isn't supported: the harm and removal intervals are about as precise. Suggest "This is the comparison the final test was designed to make."
3. **Prior art.** The note never says that the phenomenon is known. Add one sentence: this is an instance of concept shift (the input–target relationship changes while the inputs barely move), and refitting a small part of a model is a standard repair (Moreno-Torres et al. 2012; Gama et al. 2014; Janssen et al. 2008; Kirichenko et al. 2023). That sentence is optional for an internal draft and required for any external release (MINI-011-R §9).
4. **Optional addition: why reversal is not enough.** The realised relationship at P480 is about 2.4–2.9 times the learned response, in the opposite direction (retrospective diagnostic s*). That explains why refitting beats fixed reversal, and it costs one sentence.
5. **Optional addition: thin source gate.** MINI-011's forward source lower bounds were +0.024, +0.010 and +0.007 min. Saying so makes clear that the formal pass rests on a narrow gate. The mechanism predictions themselves held in both MINI-010 and MINI-011.
6. **Clarity.** "The model received no task to detect the change on its own" reads oddly. Suggest "The model did not detect the change itself; the study applied each intervention."

## Accurate as written
The note gets these points right, and they should stay:
- MINI-010 is kept SOURCE-WEAK.
- MINI-011 is described as a post-hoc-selected second attempt with frozen criteria and one run.
- Recovery is separated from attribution, and the P8 failure is stated.
- The difference between removal and a no-observer fit is disclaimed.
- Review status and limits are stated honestly.
- No trading or general-law claim is made.

HFX-001 STOP. Activation NONE. Sequence remains closed.
