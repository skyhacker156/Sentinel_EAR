# OFC-178 independent return

HOLD. Activation NONE. Candidate cb8cdb4c876ada87643376e438e5bac2197a88a3, tree e2e15aa5962d31aa8e9a038878f5a806e8c4945c. Inspected both changed files against f08bc400a229f3b386060375ccc414a5e97eb853.

Python 3.12.16 synthetic fixtures, isolated home, sockets refused. Each raw "False" flag (trading_blocked, account_blocked, shorting_enabled), EUR and missing currency passed Step F and produced a verified renewal. Following a clean renewal each invalid fresh PRE_START account produced two SEND_INTENTs and two simulated POSTs with the fixture's matching manual approvals. Genuine false/USD passed, including projected renewal. Genuine trading_blocked=true refused at each boundary with zero POSTs/intents.

Require actual false at both raw reads for the three flags, USD currency, and separately validate canonical projected strings and USD in renewal verification. A projection loses upstream Boolean type.

Pinned OFC-177 runner 06e9ea0296568a5ca95db12a11a51445af76158b, controls 00d4e7290dc0f7c644f5b108162bd204398959f4. Six methods, two failing PRE_START subtests in method 01, stage exit 1 and runner exit 2. Log SHA-256 20fea4aad0b9b20e4e459314ad35396189e68edab284978cf79f6b38716179af. Both anchor challenges, discrepancy and deadline controls passed. Expectations match the interface. Missing refusals skip the subsequent side-effect assertions. Package omits missing currency and malformed Step F coverage. No runner malfunction observed through targeted stage. Broad regression stopped.

Run check.py with the candidate harness, harness/tests_i and experiments/sl-pt-001/state_collector/EAR-0025/ofc164 on PYTHONPATH in an isolated home. Exit 1 reproduces the failure. JSONL columns are stage, field, value, omitted, refused, simulated POSTs and intents. Independently rerun on corrected pin, require zero POSTs/intents on every ineligible case, then run mandated regression once. Existing certification and founder releases stand.
