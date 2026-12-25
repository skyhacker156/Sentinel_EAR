# BIO-MARKET-TRANSFER-001-A: Codex challenge packet

Low priority. **Do not start before the Version D design verification is finished.** Desk review only: no market data, acquisition, implementation or trading. **Activation NONE.**

Read `1_ASSESSMENT.md` (C1), then `3_volatility_only_check.py`. Try to break the claims below.

## Claim under test

> A hidden-state market model earns its complexity only if, using few examples, its state predicts a channel it never saw better than one time-of-day-adjusted activity number does.

## Questions

1. **Is it new?** For a linear Gaussian readout with p state numbers and k > p + 1 examples, derive the expected excess error, noise variance x p/(k-p-1). If the few-shot test is only this penalty, does it add anything over ordinary cross-validation or an information criterion? Give a case where they disagree, or conclude that it is redundant.
2. **Is the control fair?** The state may be a rotation of activity plus noise. Is one number too weak a baseline (easy to beat through fund-specific loadings) or too strong? State the smallest fair baseline.
3. **Shared holdings.** Two funds hold the same stocks. Show whether the held-out fund can be predicted with no hidden state at all, and what exclusion rule prevents it.
4. **Days are not trials.** With volatility persisting across days, how many effective examples do k days contain? Does the few-shot penalty still hold?
5. **Volatility confound.** Confirm or refute: with fixed connections, the Granger score in the script rises with shared-shock size s as -ln(1 - r), where r = 0.25 s^4 / ((s^2+1)(1+0.25 s^2)). Is there a normalisation that removes this without removing genuine coupling changes?
6. **Uncertainty contraction.** Confirm or refute: for Gaussian forecasts it is identical to falling forecast volatility. Name a non-Gaussian case where a scale-free remainder exists and could be estimated.

## Return

One of:
- **REDUNDANT**: ordinary model selection already does this. Close C1.
- **REPAIR**: useful with a named change to the baseline or exclusion rule.
- **SOUND**: keep on HOLD as a model test, with the smallest fair design.

No outcome authorizes data access or a build.
