# OFC-142 | B-140-1 CLOSED (offline synthetic scope)

Verified commit 4c31ef258852038fa964e46b740381f8bae40f13, tree 18736e8b21e8dd7fd4a9b863c70bbf60c9abb8bd, parent b3fa0113949e39e81a7354fba3e3bf7957164166. Delta: three production lines replaced to sample the injected clock after sealed receipt, plus 41 test lines covering crossing and exact equality.

Ran the existing OFC-140 independent timing control once with the expected outcome reversed to stale-quote FAIL, exit 2 and byte-identical receipt registry. Reused the isolated environment, network guard, synthetic credentials and loopback fixture. Command: `python3.12 -B late142.py` under the same cleared environment and guarded PYTHONPATH as OFC-140.

1/1 OK. Quote age 14.9 s before GET and 15.1 s on return; limit 15 s. PREFLIGHT_FAIL, stale-quote diagnostic, exit 2, registry unchanged. Combined log SHA-256: cdb18939a7d63e980eb03e711e34ec407c7440e8cbaf8ece0252a32be3899f47.

This single control is the independent successor execution. The prior 712 independent executions apply to the parent. The 714 successor executions are author evidence. Founder PowerShell NONE; GPT coordinates founder offline verification and separate B acceptance. Activation NONE; Track A HOLD; FD-B-2 separate.
