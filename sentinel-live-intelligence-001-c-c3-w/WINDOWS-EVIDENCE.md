# C3 founder Windows evidence

Recorded by Claude from the founder's console output, 27 December 2026, about 18:16 ET. Candidate **c4faf904d02f19f08ab4edd6b31a49f7a7baca7b** is unchanged; this branch only adds files beside it.
Offline. No market connection. No grant issued. Activation NONE.

## Result

`Authority.test_restart_and_race`, 10 runs on each version, Python 3.12, Windows:

```
8fb1c60: failed 10 of 10
c4faf90: failed 0 of 10
```

- **The Windows fault reproduces every time on C2** and did not occur on C3 with the same test and assertion.
- **Exit codes and the test harness are ruled out as the cause.** The same harness reports exactly one winner on C3.
- **Limit:** ten passes support the correction; they do not measure a rare failure. The stronger argument is that exclusive creation is documented to fail when the file exists.
  The loop recorded only pass or fail, not each run's exit codes.

## Full Windows check on C3

From the founder's console output, about 18:23 to 18:24 ET. Windows PowerShell launcher, Python 3.12, `websockets` 17.4.

| Requirement in f9a6ead | Result on Windows |
|---|---|
| Matching manifest | Launcher reported all files match; manifest SHA-256 `2b9f99acd073b150f56b6797d5e54016e1daca1c8f3618eb5fcfda3ac9a421d5` |
| Preflight | OK, offline |
| `test_live.py` | 26 of 26, 113.6 s |
| `test_c1.py` | 48 of 48, 166.5 s |
| `test_launcher.py` | 6 of 6, 24.6 s |
| No periodic client pings on a local connection beyond the default interval | `websockets 17.4, 50 s: collector pings 0, library-default pings 2, deliberate ping seen 1 -> PASS` |

**Disposition: C3 is READY FOR INDEPENDENT REVERIFICATION.** The Windows condition stated in the candidate's `VERIFICATION.md` is met.

## Still open

1. Codex's targeted review of C3: the two questions in `VERIFICATION.md`.
2. Founder authorization, only after a PASS on `codex/sentinel-live-intelligence-001-c-c3-v`.

Never exercised on Windows: the real account-folder lookup, a real grant, `w32tm` output, console Q and page launch. The live venue has never been contacted.
