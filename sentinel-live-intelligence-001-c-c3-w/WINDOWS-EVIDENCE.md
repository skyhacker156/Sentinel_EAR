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

## Still open before a PASS

1. Full Windows check on C3: 26/26, 48/48 and launcher 6/6. Not yet run.
2. `ping_check.py` on Windows, for the open condition in f9a6ead. Author result on Linux, Python 3.12, `websockets` 17.4:

   `50 s: collector pings 0, library-default pings 2, deliberate ping seen 1 -> PASS`

3. Codex's targeted review of C3.

Never exercised on Windows: real account-folder lookup, `w32tm` output, console Q, page launch.
