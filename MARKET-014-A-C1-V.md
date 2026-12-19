# MARKET-014-A-C1-V | HOLD

Candidate `efd50e9267cc7418c4258fa1527d7e667da2eb06`  
Pin record `b4fe5167a6e09fe94ef44b250542743aa5a4e233`  
Baseline `0e130ae35992c6151ee2a1ce0b1fc70f7ecab9bf` reviewed in `15c6f92de48cb7d02ae291717e86ebcb74fa3281`.

Withhold founder-local execution. Two blocking cases remain within findings 2 and 4.

1. **Pagination false PASS** (market014/probe.py 167–176). Using the baseline FakeAPI, replace only HTTP 200 quote page q3 with `{"bars":{"SPY":[]},"next_page_token":null}`. C1 reports COMPLETE and all seven verdicts PASS. The requested quotes key is missing. Earlier pages already supply enough codes for both symbols. Require the requested payload key before accepting a terminal page and distinguish absence from explicit null.
2. **Header processing aborts** (probe.py 126–135, 152, 191). Mock only OPENER.open with an HTTP 200 response, body `{"bars":{},"next_page_token":null}` and X-RateLimit-Limit string `200`. Calling run_probe with its default http_get raises TypeError on the first response before summary creation. The first safe_headers call converts the value to an integer. The second passes that integer to DIGITS_RE.match. Sanitize once and verify through the default getter.

## Original reproductions

| Offline case | Baseline | C1 |
|---|---|---|
| Cross-host 302, mocked HTTPS dispatch | Second request retained both dummy keys | REDIRECT_REJECTED, one dispatch |
| q3 body reduced to opening brace | All PASS | Four failures including quote completeness |
| Bars 403 | Quotes attempted | Zero quote calls, NOT_RUN |
| Quotes 403 | Completeness PASS | Completeness FAIL |
| Fraction ending .000000000XZ | All PASS | Timestamp integrity FAIL |
| Remove ten SPY b1 rows and move 20:59 to 21:00 UTC | All PASS | Coverage FAIL at 379 regular starts |
| CANARY in error text, headers, field names, exchange and tape inputs | Present in summary | Absent |
| Repeating continuation token | 4 bars and 40 quotes | Same 44 maximum, no completion PASS |

PIN.txt names the exact candidate. Independently computed SHA-256 values for probe.py, test_probe.py and run_market014.ps1 match PIN.txt and SHA256SUMS.txt. Both embedded Python hashes match. Page limits remain 500 and 10,000 with 0.4 s pacing.

Python 3.12.16, synthetic delta checks only. No live requests, financial execution, implementation changes or broad regression. HFX-001 economic STOP preserved. Activation NONE.
