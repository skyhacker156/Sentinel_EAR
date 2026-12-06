# OFC-219 independent return

HOLD candidate 01c16c12fa50f3ceb1c5f291c5d4b41b41ad309c, tree cf5e2f978f9c8c0b86c28585e798ad38e8464118. Activation NONE. FD-MKT-1 requires the single SLPT001-P21-RT03 experiment and a $15 ceiling. Two synthetic controls passed release parsing and reached order submission outside that scope.

| Independent control | Result |
|---|---|
| RT02 proposal bid/ask 43706.48/43715.16, fresh bid/ask 43706.70/43717.82 | BUY L=43737.01758 on fixture grid, q=0.000232851, R=10.21. One BUY and one EXIT (limit 43706.70), zero human order prompts. |
| Fresh ask 43737.03 above immutable L | One proposal, zero intents and POSTs. No repricing or retry. |
| Fresh matched renewal and release naming UNAUTHORIZED-RT04, as the first successor to RT02 | Accepted. One BUY and one EXIT at the recorded quotes. This is substitution of the successor identity, independent of the no-chaining guard. |
| $20.00 release, synthetic bid/ask 349990/350000 | Accepted. BUY L=350175, q=0.000050127, R=17.60, followed by EXIT. Same inputs under $15.00 refused before proposal/intent/POST. The supplied cap binds; the adopted maximum is missing from release validation. |

The independent control recomputed the BUY proposal ID from canonical body bytes and matched authorization, intent and simulated request to the proposal ID, price and quantity. Journal history remained a byte prefix. Re-executed only the 14 targeted author controls, all passed. They cover exact headroom string, cent-boundary reservation, historical binding, START scope, duplicate ID and chaining after ZERO, manual BUY and unchanged exit pricing. The production predecessor constants matched RT02 closure 2f973d44fe1e4176be3f3fcafe5bea3b60e3c1e8eb08acc2630a8e60f9862141 and release 920ed3c7b034346d908ec2ec52ea07e0ad722387f59f300b596608699c19c082. Runtime fixtures substituted synthetic closure and release digests in memory. Simulations used socket-disabled fixtures and synthetic time. No private historical bytes, broker session or native Windows execution.

Package inspection at e30eb7c06365bc9a26d4fe061d9cb7c4274443fb confirmed checker SHA-256 4859b9289a6717b28cdce19bde1af28bd7d4f9aba1cd4abf61dfb5518034eb80. Checker/template pins match; template specifies the correct RT03 ID, $15.00 cap and string "5". Checker admission binds renewal identity; post checks headroom but does not independently enforce the adopted cap. Its exactly-one-BUY-proposal assertion can also flag a legitimate pre-proposal cap refusal. Runbook at 629f53d searches ofc200-succ-*; the recorded location uses ofc206-succ-*. Locate the original start-rt02 and verify its pinned digest. Package review was static.

Smallest correction: validate the exact RT03 ID and maximum release cap at START admission before consuming the release; retain any tighter permitted cap and existing proposal/intent checks. Align package cap evidence and predecessor discovery. Repeat the two negative controls and recorded-quote positive on the corrected pin. No broad regression or production edits.

Reproduction: Python 3.12 -B from the candidate harness, with harness, tests_i and the ofc164/ofc199/ofc218 fixture directories on PYTHONPATH and a new temporary HOME/TMPDIR. Run test_mkt_headroom.py and check.py. The latter prints observed admissions, including the two failures of the adopted scope.
