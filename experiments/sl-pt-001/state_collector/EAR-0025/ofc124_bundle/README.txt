OFC-124 offline independent-execution bundle (Claude-authored packaging; content is the unmodified Git history).

1. Fetch the five text parts and SHA256SUMS from this directory (GitHub connector reads are sufficient; no clone).
2. Verify: sha256sum -c SHA256SUMS            (all parts, the executor, this README)
3. Reassemble: cat sentinel_ofc124.bundle.b64.part00 ... part04 | base64 -d > sentinel_ofc124.bundle
   (Windows: concatenate in order, then certutil -decode)
   Expected bundle SHA-256: see BUNDLE.SHA256  (also embedded in ofc124_execute.py)
4. Run:  python3 -I -B ofc124_execute.py sentinel_ofc124.bundle <empty-dir>
   Needs: git, Python 3.12 or 3.13, openssl executable, loopback sockets. No network.
   Final line: OFC-124 INDEPENDENT EXECUTION COMPLETE   (about 3 minutes)

The bundle records complete history for refs pin/p21-baseline (0d6923d), pin/f3-port (ed4cd3f),
pin/runbook (8ef63ed, contains runner b2bcd18), pin/n1 (4b40cb0), pin/claude-tools (b885ded, contains 03ef832 and 92fabc1).
git verifies every commit and tree; the executor additionally checks 6 pinned commit/tree pairs.
Interpreter note: the reviewed runner requires 3.12; the executor runs it unchanged except that one guard line,
asserted to occur exactly once, also accepts 3.13. Report the interpreter actually used.
