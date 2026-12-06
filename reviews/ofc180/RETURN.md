# OFC-180 independent verification return

Recommend founder acceptance of b4a9233d82a95e88a57b4c71674df6db783125f3 for the bounded paper experiment. Full tree c2ffb0e5002c49ac2c510b3464835d470afa4754 matches the OFC-179 return. Parent cb8cdb4c876ada87643376e438e5bac2197a88a3. Clean before and after execution. Activation NONE.

OFC-178 matrix passed all 14 cases. Fresh Step F and PRE_START refused string "False" for each flag, EUR and omitted currency. Additional independent controls exercised 32 boundary cases including missing and numeric flags, integer/string one as valid multipliers, and Boolean true, float one and padded text as invalid. Every ineligible case had zero simulated POSTs and intents. Refusals preserved the receipt registry. Valid raw and projected renewals passed. The author projected-renewal challenge also rejected six malformed projections.

All six pinned OFC-177 challenges passed, including both D11R anchors, the conditional discrepancy classification and the final approval deadline. Targeted controls preceded the single mandatory run of 745 overlapping author-suite executions. Synthetic transport or loopback TLS, isolated homes, no operational credentials. This return supplies independent execution evidence. Founder acceptance, X2 policy reproduction and separate D15R, Step F and D13 releases remain outstanding. FD-C-7 P-A, FD-V-2 and full FD-C-3 certification requirements stand.

## Reproduction

With pinned Git inputs available locally and a clean successor checkout, keep the two review scripts together outside the checkout and run `python3.12 -B run.py /path/to/successor /new/evidence/path`. The runner contains the exact stage commands, reference pins and expected counts. Observed Python 3.12.16.

| Stage | Observed executions | Exit | Log SHA-256 |
|---|---:|---:|---|
| ofc178 | 14 cases | 0 | `f6668cb813bd16596a62dffc2eb1934e463249bcb8adcf81a31ffa73d6e0fed2` |
| boundaries | 1 | 0 | `740a5b2288e2009385f52c3f7cb0ecffa2fa40d7cd978fd00caa7b1ec3d5d22b` |
| renewal | 1 | 0 | `ca9d3c68d7a820715f7bd093db72ce4122dd5639fa0179c11cba16e4dc60c779` |
| independent | 6 | 0 | `07e944d7c016991231de5dabeb8909fe9db00f29aac2a841d70fb2592985a84c` |
| intraday | 415 | 0 | `c60b399751930bbc9cae4a1268ef494c012886fa214cba72efc9815ecd0aff0b` |
| legacy | 214 | 0 | `c40b4414408635a50a8e275b839fd7f29e872c5fe96485cd3ddf3fa44561b993` |
| n1n3 | 7 | 0 | `ac4f85c1e799f966c39b62761f1a2123366d98604199fde7d204545a16469352` |
| n2 | 3 | 0 | `49393bac861a907d7325a0f9fe114401846e0caa7cfaf007eec9b71fb80310db` |
| parity | 16 + 12 | 0 | `9af7c3f7d45f0c63cfe26bb49ebcca525abce7834e9b40b36031798b46a40e26` |
| G | 6 | 0 | `0677c5a80bd054278e0a2c1b677bc4734e2ef7e3184b2915c57e0db7b3edce72` |
| probe | 3 | 0 | `1d424d617a156ea037f386405dacbf44d0964cedd72d026ad936fb94252f45e4` |
| A | 21 | 0 | `98ea8518eea5e1f9f9048aac105481fe16db86b9c95a896b756f7cef7099565e` |
| B | 17 | 0 | `d22da4ba694cfa222198efe69fce89ae44eddc6ae5fedf5581d24f1bd59f6af0` |
| C | 31 | 0 | `2f2959149b89fc89c9bc82033888e2b61a1b3e44d6394ec41735e174f70a1488` |

Runner exit 0. The boundaries method contains 32 subcases.
