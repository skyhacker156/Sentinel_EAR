# OFC-063 — Round-trip temporal coherence: Claude operational assessment

**ROUND-TRIP TIMING REVIEW (Claude): HOLD.** The operator-level remedy is **inadequate** under the existing implementation. Codex's independent review is pending; this assessment does not substitute for it. Activation NONE. Run 07 evidence (Step F-07, the D15R-07 prefix, PreDur 2 and StartupSec 2) is preserved: no `mode_a` has run since the smoke.

## 1. The structural coupling

In the pinned `run_mode_a`, the EXIT proposal is created after `hold_s = 120` plus BUY settle time *s*. Because 120 s ≡ 0 (mod 60), **the EXIT proposal falls at the BUY send second + s (+ about 0.5 s)**, inside the same minute frame. R21 is unconditional, so both legs must complete in-minute. First-contact mode makes one EXIT attempt, so an R21-refused EXIT means an open position: an incident.

Settle time *s* is not known in advance. It is about 1 s with an immediate fill, plus 5 s for each `fill_wait_s` re-read, so it ranges over about 1–11 s.

## 2. Inspection budget (exact enumeration)

Model: the BUY is proposed at second *p_b*. Each leg must send before :58 (a 2 s margin). The EXIT must not fall before :05 (bar publication). The table shows the best balanced split.

| BUY proposal | s = 1 s | s = 6 s | s = 11 s |
| --- | --- | --- | --- |
| :05 | 26 / 25.5 s | 23 / 23.5 s | 21 / 20.5 s |
| :07 | 25 / 24.5 s | 22 / 22.5 s | 20 / 19.5 s |
| :15 (OFC-062 target) | 21 / 20.5 s | 18 / 18.5 s | **16 / 15.5 s** |

These are **upper bounds**. Reaching them requires hitting the exact balanced BUY approval second *without knowing s*. Observed approval latencies were 14.3 s (Run 05) and 26.0 s (Run 06). The OFC-062 rule (approve the BUY at :18–:28) would leave about 3–13 s for the BUY: that is a **hurried approval** and is **withdrawn**. Moving the BUY target to :05–:07 improves the budget only to about 20–25 s per leg, and still depends on the unknown *s*.

**Conclusion:** with the existing implementation, no operator procedure gives adequate, unhurried inspection on **both** legs with margin. Any minute-alignment of the BUY alone shifts the obstruction to the EXIT. This is a demonstrated blocking defect for a governed round trip. It is not a defect in R21, which stays correct.

## 3. Smallest viable remedy, for Codex to assess (not implemented; not authorized)

**Minute-align the end of the first-contact hold.** After `market.sleep(hold_s)`, also wait until the next UTC second ≡ :05 (≤ 60 s extra), then propose the EXIT.

- **Effect:** the EXIT proposal always lands at about :05–:06, giving about 50 s for EXIT inspection. The BUY is decoupled from the EXIT and keeps its whole minute: proposal at about :15 gives about 40 s. Both legs become unhurried.
- **Untouched:** R21, R4, freshness, headroom, the cost floors, sizing, tokens, manual approvals, the digest. **Only the passive hold lengthens**, by at most 60 s (120–180 s). The 1% modeled EXIT stress remains the disclosed bound on post-entry movement. A longer hold slightly increases exposure to it; that is a methodological note for Gemini.
- **Scope:** a few lines in `operational.py` for the first-contact path, plus tests: EXIT proposal second ∈ [:05, :07] for any BUY send second and settle time; no change to the refusal paths; zero POST on refusal.
- **Cost:** a new candidate pin. That brings independent verification, Windows tests, a new D11R or its renewal (the digest is unaffected only if no policy field changes; this change touches no policy field), and the renewal gates. Codex and GPT should confirm whether the digest is unchanged. If so, the Stage D records carry forward.

**Alternatives considered:**
- **One EXIT re-proposal after an R21 refusal (first-contact only).** It keeps exposure-reducing intent, but changes the one-attempt semantics and still requires the human to race the minute.
- **Accept the 16–25 s per-leg budget as a disclosed residual** for one bounded paper experiment. That is GPT's and the founder's call. Claude does not recommend it, given the hurried-approval constraint and the incident risk on the EXIT.
- **Rely on `mode_a recover` after an EXIT refusal.** Rejected: that plans an incident.

## 4. State held

- Ready and unchanged: the D13-07 and pre-START-07 drafts ([OFC-062](FOUNDER_OFC062_RUN07_D13_PRESTART.md)), the aligned launch block, and the closure block. **Do not sign D13-07** until the HOLD is resolved.
- The D11R and D2R-07 window ends at 23:00 UTC 2026-12-04. A remedy needing a new pin will most likely require a fresh D11R on a later UTC day.
