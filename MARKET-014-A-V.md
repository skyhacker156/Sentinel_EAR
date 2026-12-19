# MARKET-014-A-V | HOLD

Candidate `0e130ae35992c6151ee2a1ce0b1fc70f7ecab9bf` · 2026-12-18 · Sentinel_EAR

Withhold founder-local execution pending correction, targeted re-verification and separate authorization. HFX-001 economic STOP preserved. Activation NONE.

## Offline evidence

Python 3.12.16 on Linux. The preflight document and three manifest targets matched SHA-256. All 9 supplied tests passed under python3 -I. Independent checks used synthetic fixtures, dummy credentials and a socket audit guard. No live data, broker operations, paid resources or implementation changes.

## Blocking findings

1. **Redirects bypass destination and request limits.** In market014/probe.py lines 66–80, the initial GET is restricted but urlopen follows redirects. Substituting an in-memory 302 redirect via HTTPRedirectHandler.redirect_request produced a GET to example.invalid retaining both dummy APCA headers. No request was sent. Extra hops escape page accounting. Reject redirects before following them.
2. **Incomplete pagination can pass every verdict.** In test_probe.run_with(FakeAPI()), replace only the q3 response body with a lone opening brace, retaining HTTP 200. The last page records parse_error, yet all seven verdicts pass. Lines 104–120 treat an unreadable page as a terminal page. Earlier rows satisfy identity. Require valid page structure and successful completion before PASS. A 403 also leaves quote completeness marked PASS despite entitlement failure. Lines 220–225 proceed to quotes after a bars 403 despite the documented STOP.
3. **Time and coverage can falsely pass.** Replacing .000000000Z with .000000000XZ passes all verdicts because line 88 discards the suffix. In a separate run remove ten SPY bars from b1 and move its final 20:59 bar to 21:00Z. All verdicts pass with only 379 regular minute starts. Lines 142 and 196 count the closing boundary. Validate the full timestamp and count unique regular starts in [14:30, 21:00) UTC.
4. **Shareable output admits arbitrary text.** A synthetic 403 message containing CANARY survived in the summary page record (lines 112–115). Selected headers, field names, codes and tapes also lack value validation. An echoed credential or price could reach shared output. Limit shared data to validated values and fixed error categories. Raw response bodies, including errors, are saved locally. No real exposure was observed.

## Controls and limitations

- Initial URLs in main use only historical HTTPS GET bars and quotes, SPY/QQQ, SIP, fixed windows and limits. A repeating continuation token stopped at 4 and 40 calls respectively with both truncation flags set. The 44-call bound applies to logical calls only.
- Duplicate, off-minute and early bars triggered the expected checks. The supplied suite covers UTC nanoseconds, IEX-only rejection, missing credentials and existing output refusal. Exchange diversity is a proxy for feed identity.
- Windows PowerShell 5.1 review was static only. No obvious incompatible syntax found. The launcher uses hidden prompts, BSTR cleanup and environment removal in finally. It checks only the two Python files against a colocated manifest (lines 6–12). The instructions clone a mutable branch. Verify the pinned commit and launcher independently before any future run. Python exit 0 indicates completion only.
