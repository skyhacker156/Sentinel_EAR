# OFC-140 independent return | HOLD WITH SPECIFIC DEFICIENCY

Activation NONE. Track A HOLD. Founder PowerShell NONE. Candidate b3fa0113949e39e81a7354fba3e3bf7957164166, tree 5d240f97fea79494ffe38a795de335c36bcc9970, independently resolved in a fresh clone. Offline synthetic Linux / Python 3.12.16 verification. No broker observation, real credentials or order authority.

## B-140-1 | Required quote freshness uses a pre-observation clock

On the gated CLI, run_gated evaluates _now() as an argument to sealed_observation before its sealed GET. After the GET the policy check still uses that earlier value. The accepted p21.check_feasibility samples the clock after observation. This matters even with an entirely successful GET within its four-second deadline.

Independent control quote_age_control.py invoked the normal CLI with Claude's loopback fixture and advanced a synthetic clock by 200 ms across the sealed GET. Quote age moved from 14.9 to 15.1 seconds against a 15-second limit. Actual: both required checks PASS, exit 0, private receipt RECORDED. Expected: stale quote failure, no receipt. This control's unittest OK means the defect reproduced. It makes no assertion about actual broker latency.

Smallest correction for Claude: sample the injectable clock after sealed receipt, immediately before operative feasibility, and use it for the quote predicate and proposal. Add a boundary-crossing fixture asserting FAIL and unchanged receipt registry. Return a successor pin for independent review. A later D2R consumer needs a completely passing, receipted report. Do not advance acceptance or FD-B-2.

## Remaining critical path

Diff from accepted A 97cbb70 contains five files. The preflight change dispatches the gated command. Execution engine, StubBroker refusal and sealed transport are byte-unchanged. Transport SHA-256 f8d09c4402edcb512bf44beab75903ba12705f8f3b5410b758b4ae91e9a4b693. Compared the provenance module directly to the extracted OFC-110 reference: byte-identical, SHA-256 0c9a8bccadf8b7b6ac0972f61946ed068bf27d3f002606e88b9ed623c6894400. The normalizer is shared. The legacy transport admits HTTPS GET on approved paper/data path families. The normal check constructs fixed account, BTC asset, positions, orders, lookup, FILL, BTC quote and paginated bars requests plus a separate fixed sealed asset GET.

The candidate freezes cash/equity and the sealed asset bytes, checks three venue increments against the earlier asset response, carries the operative fields/digest in the proposal and digest in readiness/provenance, and segregates the legacy proposal. CAP and cash/R7/R8/R12 checks are present. Public sealed transport failures use bounded labels. The P2.1 proposal fields are available for later D2R subject to full-report PASS and receipt validation. Individual proposal fields can exist in a failed report. No D2R implementation or end-to-end D2R verification.

Release trust is manual. Exact published bytes and the operator-compared digest bind the record to the checkout. The exclusive marker applies within the private domain to that digest. The lock covers consumption through receipt and cleanup. A failed run consumes its release. Those controls work independently of the clock defect.

## Independent stage evidence

OFC-134 commands with OFC-139 B stage, translated to Bash, isolated HOME and cleared process environment. Python audit hook restricted network resolution and connection to loopback, with synthetic fixtures. Tools commit 03ef8328480668771580ff89d897c8b487e50091, verified tree a461128d06cdcf2b76b528e24fa6b4bd95a83d2b. Verified both archive digests against the runbook, GPT probe blob 5ee4e8b3642ae2eef2c8463698d939187d0f7bfc. SHA-256 below refers to each independent combined stdout/stderr log.

Nine stages passed: intraday 415, legacy 214, N1/N3 7, N2 3, parity 16 + 12, G 6, GPT probe 3, A integration 21, B gated 15. Total 712 overlapping executions. Independent timing control additional. These are independently executed runs of mostly author-supplied tests. The timing control was designed separately.
~~~
e15e143dbc2a4172bb4488153a9ae61bf3a020da249f78ff000a1f37bc92f39c  logs/A.log
5cad67c1f5c4fe5d4846e4d3ba5f29904c92253f65e25e225cdfd92a993add41  logs/B.log
540e151a687be84381245821a27ae0c613ef9b3f863a5bf8fd02e955d73375b5  logs/G.log
ae4e604b21e1773bab37608d384fa620272b5ea151058ee328c1ab49b3fe0e80  logs/control.log
b7a261b5e15e8195ceb36373c587affff5c119a6963144e10b30e5b096361c5c  logs/intraday.log
61fec90022db64e800320e31cbd45be6507a2feeb78b50c892bee56f28196b4c  logs/legacy.log
edeba64586ee9093bd5c9ad87261636bfc2c2356816129fbbd0030d8f923abf1  logs/n1n3.log
1bc42de4a9990d7347a7a7d42c94d15d02c8903a138e0f4d13c08458c48b4aff  logs/n2.log
a6edacdca4ccc2a34449868e56acaa4e43c1a4825457aea71fb6efc78e358ae0  logs/parity.log
1ef149fa15624a8fabcdf727fea6b89f41db3988a33d88ce2036d2ad4dbac985  logs/probe.log
~~~
Stage invocations (run from candidate harness):
~~~bash
set -u
r=$PWD
a=experiments/sl-pt-001/state_collector/EAR-0025
h=$r/review/harness
ti=$h/tests_i
ref=$r/ev/ofc110_f3
export ORACLE_DIR=$r/ev/ofc107_claude_tools
cd "$h"
run(){ label=$1; paths=$2; shift 2; PYTHONPATH="$r/guard:$h:$paths" python3.12 -B "$@" >"$r/logs/$label.log" 2>&1; echo "$label $?" ; }
run intraday "$ti" -m unittest discover -s tests_i
run legacy "$ti" -m unittest discover -s tests
run n1n3 "$ti" -m unittest test_ofc115_n1_n3
run n2 "$ref" "$r/review/$a/ofc115/test_n2_adapter_conformance.py"
run parity "$ti:$ORACLE_DIR:$ref" "$r/review/$a/ofc115/ofc115_parity.py"
run G "$ti:$ORACLE_DIR:$r/tools/$a" -m unittest -k test_G ofc113_claude_f3_port_probe_test
run probe "$ti" "$r/ev/probe.py"
run A "$ti:$ref" "$r/review/$a/ofc132/test_a_integration.py"
run B "$ti:$ref" "$r/review/$a/ofc138/test_b_gated_d11r.py"
~~~
