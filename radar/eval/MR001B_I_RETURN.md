# MARKET-RADAR-001-B-I — Implementation return (Claude)

Founder dispatch SUBUTAI — MARKET-RADAR-001-B-I, 2026-12-20, under charter **A3** (`claude/sl-charter-90d`
@ `3585821`). Implementation and freezing only. Not run, not added to any chart, no outcomes seen.
HFX-001 STOP preserved. Radar `7ad72d3` unchanged. Activation NONE.

## Delivered
- `mr001b_evaluator.pine`: frozen evaluator, mode INFERENTIAL, no inputs.
- `EXECUTION_INSTRUCTIONS.md`: instructions for a future authorized run.
- `VERIFICATION_PACKET.md`: 12 static checks for Codex.
- `SHA256SUMS.txt`: manifest.

## Codex clarifications incorporated
1. The floor is applied to the ratio itself: `max(S/A_t, 0.01)`, including small positive ratios.
2. "Not replicated" means classification disagreement only (instructions §6).
3. Finalisation happens on the 2026-11-30 bar after processing it, or on the first later bar using none of
   its data. Undefined cells read "N/A".

## Static checks done
- The t(0.95) table for df 19–60 was computed with scipy and is embedded.
- The source was pasted once into an untitled Pine Editor (in-page SHA-256 matched), **not** added to the
  chart. It was scrolled through and showed **no editor error markers**. That is weak evidence: a full
  compile was not performed, because it requires "Add to chart". The editor was then cleared.

## Founder layout: incident and correction
- At the start of this session the founder's layout had **only 3 studies**. **RSI divergence was missing.**
- Cause (most likely): my restoration at the end of VIS-C1 was never saved. TradingView blocked closing that
  tab, and leaving it discarded the unsaved state, while autosave had already kept the removal.
- Corrected:
  - RSI divergence was re-added from Technicals, with 0 input differences against the recorded settings;
  - the layout was **saved explicitly** ("All changes saved");
  - symbol, timeframe and pane count were unchanged.
- **Lesson for any future run:** after restoring, save the layout before closing the tab. This is now step 5
  of the instructions.

## C1 corrections (after Codex HOLD 10/12, `de9c56a`)
Candidate SHA-256 `deadae5dd81cc91b499ae3b6e3d6ad52cf0df7409897c481bc7a10ca4f5f1777`.
1. Eligibility counts missing or nonpositive ATR first, then undefined series. All four series are
   required before classification.
2. All OHLC inputs are gated at the cut-off. ATR is computed explicitly as rma(TR(true)), identical to
   `ta.atr` before the cut-off.
3. Coverage diagnostics: first loaded and first eligible dates; prehistory gaps separated from invalid-data
   resets; integrity fails if there is no history at the study start.
4. Standard candles are required (`chart.is_standard`).
5. Numeric results are suppressed unless FINAL, integrity OK and classification not INVALID. The acceptance
   rule is in the table and the instructions.
6. Static v6 review: removed the int division in the half-year loop bound. No compile run (A3).
No statistical, parameter or hypothesis change.
