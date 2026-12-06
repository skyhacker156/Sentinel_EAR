# OFC-221 independent return

PASS. Both OFC-219 admission defects closed. Recommend founder acceptance of b9b9a0ef49643bd78b299fb87bd11c77014dfdf4, tree 83291825abad421b540d3613d0eedff2c19511b9, for the bounded RT03 experiment. Activation NONE.

The production CLI refused UNAUTHORIZED-RT04 with a $15.00 cap and SLPT001-P21-RT03 with a $20.00 cap. Each hit the intended admission error before release consumption or execution. The consume and execute call counts, consumed files, START authorities, send intents and synthetic POSTs were all zero.

The RT02 quote fixture moved from 43715.16 to 43717.82 ask. Authorized RT03 at fixed 5 bp produced a BUY of 0.000232851 BTC at limit 43737.01758, reservation $10.21, and one SELL. The no-input fixture completed flat with zero human order prompts; certified=no.

Verified package a4300d525603f983d29f0beb6fa9e890186bd4bb and exact ofc220 checker SHA-256 1dc1fde238616ce13fcd21a74ccf43cf4961ac9807b80183e003401df3ae272c. Checker candidate/tree and template candidate, policy, D11R, predecessor closure, experiment ID, cap and headroom matched. Checker and production predecessor release agreed. The exact checker passed 30/30 separately for fill, cap refusal before proposal, deadline refusal before proposal, and marketability refusal after proposal. Injecting $16.00 marker/authority evidence below the CLI admission layer produced the expected cap-check failure (29/30). No such release was admitted by the CLI.

Evidence is synthetic. Fixture identities and history reproduce the relevant journal structure; private D11R/policy, predecessor and smoke evidence pins were substituted in memory for checker exercises. Candidate/tree were checked against the real clean checkout. An initial fixture setup used an inconsistent D11R marker and correctly failed; aligning the synthetic marker to its report produced the recorded results. No private historical or Windows run, brokerage connection, broad regression or operational authorization.

Reproduce with check.py, the exact ofc220 checker and template together outside the clean checkout, isolated HOME/TMPDIR, no inherited PYTHONPATH, and python3.12 -B -E -s /path/to/check.py from harness. See results.txt.
