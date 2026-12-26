#!/bin/bash
# Launcher branches in PowerShell 7 on Linux, offline. Usage: launcher_check.sh <pwsh> <python3.12 with pinned packages>
# Two checks added in C1 cover the A4 exit code and an altered regression test.
# The live step is replaced by a stub, so no request is possible. This does not test Windows PowerShell 5.1 itself.
set -u
PW=$1; PY=$2; HERE=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d); export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1
cp -r "$HERE" "$T/pkg"; BASE="$T/home/SentinelRuns/MARKET_COUNTERPOSITION_001"; mkdir -p "$BASE/venv/Scripts"
# Stand-in for the Windows interpreter path. "acquire" and the slow suites are stubbed; identity and preflights are real.
cat > "$BASE/venv/Scripts/python.exe" <<S
#!/bin/bash
case "\$*" in
  *"cp_main.py acquire") [ "\$APCA_API_KEY_ID" = KEY-ID-123 ] && [ "\$APCA_API_SECRET_KEY" = SECRET-456 ] && echo "STUB ACQUIRE keys received"; exit \${STUB_RC:-0};;
  *"cp_main.py evaluate") echo "STUB EVALUATE keys=\${APCA_API_KEY_ID:-none}"; exit 0;;
  *test_quick.py|*test_c1.py|*test_c2.py) echo "STUB TESTS"; exit \${TEST_RC:-0};;
  *) exec $PY "\$@";;
esac
S
chmod +x "$BASE/venv/Scripts/python.exe"
n=0; bad=0
run() { # name, expected exit, expected text, stage
  out=$(USERPROFILE="$T/home" HOME="$T/home" "$PW" -NoProfile -Command "
    function Read-Host { param([string]\$p, [switch]\$AsSecureString) if (\$p -match 'secret') { \$t = 'SECRET-456' } else { \$t = 'KEY-ID-123' }; ConvertTo-SecureString \$t -AsPlainText -Force }
    & '$T/pkg/run_counterposition.ps1' -Stage $4; \$c = \$LASTEXITCODE; \"KEYS_LEFT=\$(Test-Path Env:APCA_API_KEY_ID),\$(Test-Path Env:APCA_API_SECRET_KEY)\"; exit \$c" 2>&1); rc=$?
  n=$((n+1)); if [ $rc = "$2" ] && grep -q "$3" <<<"$out" && grep -q 'KEYS_LEFT=False,False' <<<"$out"; then echo "ok   $1"; else bad=$((bad+1)); echo "FAIL $1 (exit $rc)"; echo "$out" | tail -5; fi; }
auth() { C=$(sha256sum "$T/pkg/FROZEN_CODE.sha256" | cut -c1-64); printf 'STAGE=E3\r\nCODE_SHA256=%s\r\nE2_PASS_COMMIT=%040d\r\nFOUNDER_DISPATCH=SYNTHETIC-TEST\r\nENG_HOLDOUT_ADJUDICATION_COMMIT=%040d\r\n' "$C" 1 2 > "$BASE/E3_AUTHORIZATION.txt"; }
run "self test passes" 0 "SELFTEST OK" SelfTest
TEST_RC=1 run "failing tests stop it" 2 "offline tests failed" SelfTest
run "setup refuses to repeat" 2 "already exists" Setup
run "acquire locked without record" 2 "E3 authorization record is missing" Acquire
run "evaluate locked without record" 2 "E4 authorization record is missing" Evaluate
auth
run "acquire passes keys to the child only" 0 "STUB ACQUIRE keys received" Acquire
STUB_RC=10 run "A3 exit code is passed on, keys cleared" 10 "Share ONLY INTEGRITY_SUMMARY" Acquire
STUB_RC=11 run "A4 exit code is passed on, keys cleared" 11 "Share ONLY INTEGRITY_SUMMARY" Acquire
TEST_RC=1 run "failing tests block acquisition" 2 "offline tests failed" Acquire
touch "$BASE/E3.lock"; run "second acquisition refused" 2 "no second one" Acquire; rm "$BASE/E3.lock"
touch "$T/pkg/src/numpy.py"; run "unlisted file refused" 2 "unlisted file src/numpy.py" SelfTest; rm "$T/pkg/src/numpy.py"
cp "$T/pkg/src/cp_core.py" "$T/keep"; echo "#" >> "$T/pkg/src/cp_core.py"; run "altered code refused" 2 "checksum mismatch for src/cp_core.py" SelfTest
rm "$T/pkg/src/cp_core.py"; run "missing code refused" 2 "missing file src/cp_core.py" SelfTest; cp "$T/keep" "$T/pkg/src/cp_core.py"
for t in test_c1.py test_c2.py; do echo "#" >> "$T/pkg/tests/$t"; run "altered $t refused" 2 "checksum mismatch for tests/$t" SelfTest; cp "$HERE/tests/$t" "$T/pkg/tests/$t"; done
echo >> "$T/pkg/FROZEN_CODE.sha256"; run "altered manifest refused" 2 "does not match this launcher" SelfTest
echo "$n launcher checks, $bad failed"; rm -rf "$T"; exit $bad
