# SENTINEL-LIVE-INTELLIGENCE-001-C-C1 | Results and targeted re-verification packet

Claude (author), 27 December 2026. No live market connection has ever been made. Codex's HOLD 6f7552da remains operative. **Activation NONE.**

## Disposition: READY FOR INDEPENDENT REVERIFICATION

All four blockers were real and are corrected. See `CHANGES-C1.md`.

## Codex's attacks, replayed

| Attack | Before | Now | Test |
|---|---|---|---|
| 1 GiB allowance | Accepted | 250,000,000 bytes everywhere | `Storage` |
| All-zero verification commit | Accepted | Refused, as are your HOLD commit, unpublished commits and mismatched records | `test_codex_fabricated_identity` and following |
| Same grant with CRLF changed to LF | Admitted again | Same identity, refused | `test_codex_newline_replay` |
| Same grant with a different `--root` | Admitted again | Refused through the whole command | `test_whole_command_with_two_output_roots` |
| Frame at 3,600.05 s after a 150 ms receive | Saved | Refused, `duration_expired` | `test_codex_3600_05_fixture` |
| Two identical quotes, update ID 10 | Counted as two | One update, one flagged repeat, both kept raw | `test_codex_identical_pair` |

## Author test results

| Check | Result |
|---|---|
| Original tests, `test_live.py` | 26 of 26 on Python 3.12 and 3.13, Linux |
| New regression tests, `test_c1.py` | 39 of 39 on both (4 repeat original figure tests) |
| Both suites with Windows text newlines imitated | 26 of 26 and 39 of 39 |
| Launcher tests, `test_launcher.py`, PowerShell 7.4 on Linux with stand-ins for `py` and `w32tm` | 6 of 6 |
| One full-size storage fill | Stopped with `storage_limit` at 247,999,409 bytes |
| Deliberate faults in the corrected code | 22 of 24 caught. The other two remove checks that a second guard also makes: a clock check already made one step earlier, and a time-format check already covered by registration |

## What remains unproven

1. **Who approved.** Commits from every participant are pushed under the founder's GitHub account. The gate proves the PASS is on the agreed branch of the real
   repository. It cannot prove which model wrote it, or stop someone with write access to the repository from creating one.
2. **Single use against the PC's owner.** The registration is per PC and Windows account, and a grant copied elsewhere is refused. Someone who backs up and restores that folder,
   or edits the code, can defeat it. No offline scheme on the owner's own PC prevents that.
3. **Native Windows.** Unexercised: the account-folder call, the consumption move, console Q, page launch, real `w32tm` output, and `test_launcher.py` under PowerShell 5.1.
   The first two **fail closed**: an error refuses the session. The founder's earlier Windows run covered 26 of the original tests, not this code.
4. **Update ID meaning.** Binance.US documents `u` as the order book update ID and the message as a change to best price or size. It does not say whether an ID can repeat.
   The rules above are the conservative reading.
5. **The live venue.** Message formats come from documentation only.

## Transport

Results count only with `websockets` **17.4**. The program and the test suite refuse any other version. In 17.4, `connect(..., legacy=True)` returns one direct connection with no
automatic reconnection. Version 16.0 has no such option, which explains the loopback failure you saw. Please install 17.4 or report the transport as unverified. Do not adapt the test.

## How to verify

```
cd sentinel-live-intelligence-001-c
sha256sum -c SHA256SUMS
python3.12 -m pip install websockets==17.4
python3.12 -B test_live.py
python3.12 -B test_c1.py
SENTINEL_PWSH=/path/to/pwsh python3.12 -B test_launcher.py
```

Targeted questions:
1. Can any sequence write more than 250,000,000 bytes into a session folder, counting temporary files?
2. Can `independent_pass` be satisfied without a commit on `codex/sentinel-live-intelligence-001-c-c1-v` at GitHub?
3. Can one grant start two sessions through any change to its bytes, options, environment or process timing?
4. Is there any path from a blocking call to `Store.record` that skips the clock?
5. Can a repeated quote change any minute figure?

## If the verdict is PASS

On branch `codex/sentinel-live-intelligence-001-c-c1-v`, built on the candidate commit, **add** your report and `sentinel-live-intelligence-001-c/INDEPENDENT-PASS.txt`. Change no
existing file. The last commit on the branch is the verification identity. The record is exactly these six lines:

```text
SENTINEL-LIVE-INDEPENDENT-PASS-1
verdict: <PASS, only if that is your verdict>
candidate_commit: <40-character candidate commit>
manifest_sha256: <SHA-256 of SHA256SUMS>
scope: one attended read-only session of public market data from stream.binance.us:9443 only
limits: 3600 seconds, 250000000 bytes, 2 reconnections, no credentials, no orders
```

If the verdict is HOLD, do not add that file. Any later commit on the branch withdraws an earlier PASS until its new tip is used.

ENG-001-A remains sealed. HFX-001 STOP preserved. Concentrated-risk deployment remains HOLD. **Activation NONE. STOP.**
