# BRIDGE-001-B-C1-F — BTS field check (C1-7), documentary (Claude)

Sentinel Labs / Subutai / BRIDGE-001 · 19 December 2026. Public documentation read only; no data downloaded. Acquisition remains deferred. Activation NONE.

Sources: 14 CFR § 234.4 (eCFR, current), the content of BTS Form 234 reports; TranStats database profile "Airline On-Time Performance Data" (QO_VQ=EFD).

| Required by C1-7 | Status | Basis |
|---|---|---|
| Tail number | **Reported** | § 234.4(a)(2) |
| Origin and destination codes (to link inbound to outbound by tail and time) | **Reported** | § 234.4(a)(3) |
| CRS scheduled departure and arrival | **Reported** | § 234.4(a)(5) |
| Actual gate departure and arrival | **Reported** | § 234.4(a)(6); gate times per § 234.4(f) and TranStats definitions |
| Wheels-off and wheels-on | **Reported** | § 234.4(a)(9) |
| Cancellation (with cause) and diversion (airport, wheels times) | **Reported** | § 234.4(a)(16), (a)(25)–(29); cancelled and diverted flights are reportable |
| Time zone of the time fields | **Unconfirmed** | Neither source states it. Must be confirmed from the download's field documentation; cross-midnight handling likewise |
| Licence or terms of use | **Unconfirmed** | TranStats page states none. Do not repeat AR-001's LCBench failure: obtain a written statement (BTS policy page or answers@dot.gov) before acquisition |
| Revision history / release timing | Not stated | Consistent with C1 scope: revisions are out of scope |

**Design consequences (no change to C1 rules):**
1. **Leakage fields excluded from all inputs:** departure and arrival delay, delay-cause minutes (including "late-arriving aircraft", § 234.4(a)(21)), elapsed times and taxi times. These encode post-T outcomes. Only fields whose event time is ≤ T may enter the reconstruction; the concealment test must cover them explicitly.
2. **Inbound airborne at T** is defined as wheels-off ≤ T < wheels-on.
3. **Tail-number quality** (missing or reused tails) must be measured on the development month and reported; units with unlinkable inbound legs are excluded and counted.

**Verdict:** the required fields exist by regulation. Two items block acquisition until confirmed in writing: time zone of time fields, and terms of use.
