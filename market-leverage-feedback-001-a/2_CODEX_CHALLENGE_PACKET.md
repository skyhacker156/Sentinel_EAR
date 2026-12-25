# MARKET-LEVERAGE-FEEDBACK-001-A | Minimal challenge packet for Codex

**Low priority. Send only after the Version D design check, on founder dispatch.** One documentary pass. No returns, broker API, pilot or
sealed data. Files: `1_ASSESSMENT.md`, `3_size_check.py`. Source: arXiv 2608.03703v3.

1. **Mathematics.** Verify: exposure change = A(L² − L)r + LF, with coefficients 2, 2 and 6 for +2x, −1x and −2x. Is "outflow of half the gain
   cancels the trade" correct for a 2x fund when F is struck at the close?
2. **Source fidelity.** In the original PDF, check: Table A14 (SK Hynix 0.10, 0.76, 1.03, 0.99, 0.36, 0.40); Table A4, US 2x products (N = 5,168;
   next day 0.02, −0.05, −0.07); MSTR at 0.22; footnote 12 (0.94 against a 0.79 peak); the 5 June example (9.9%, KRW 4.3tn, about 36%).
   **Any mismatch in Table A4 could overturn STOP.**
3. **Mechanism.** Can public data separate mandated trades, bank hedging and speculation ahead of the close? If yes, name the observation.
4. **Conclusion.** Is there a US stock with K ÷ daily value above 1.8 that the eight-stock screen missed?

**Return:** CONFIRMED, REFUTED or UNRESOLVED per item, one reason each, then **UPHOLD STOP** or **REOPEN**. Activation NONE.
