# OFC-080 Codex reconciliation

Original founder JSONL SHA-256 `36255018538dca114adb9a657d384cb22d2d3668256ae733496dc72121e34e4d`.
Stored with original bytes including CRLF. Seventeen records contain one plan,
eight probes and eight boundary records. No terminal summary is present.
All eight returned the expected bar on their first scheduled +3-second GET
(HTTP 200). Seven responses finished before +5 seconds. The remaining four
planned boundaries are unobserved; their absence does not establish the cause
or a missed bar. There are no target-missing responses.

The first GET began at 03:08:03.000496400Z and ended at
03:08:05.095970900Z, a UTC timestamp difference of 2095.4745 ms.
The separately recorded monotonic duration is 2094 ms. The expected
03:07:00Z bar was in that response. The observation supports availability
by the response timestamp. It cannot isolate server publication time or
attribute the longer first request to a specific cause.

GPT's reported primary summary includes all eight observations. Median
3.1246545 s, mean 3.3732483 s, maximum 5.0959709 s, sample standard
deviation 0.6963505931 s. Subsequent seven observations are descriptive
only. These observations support retaining :05 provisionally for the bounded
paper experiment without a candidate change. They supply no venue-wide
guarantee or elapsed-exposure ceiling.

P2 bounds requested sleep below 990 s and limits acquisitions to ten.
There is no monotonic elapsed-time deadline, and unresolved exposure can
persist beyond incident closure. The probe does not resolve that acceptance
condition. Activation NONE. No additional connectivity or release.
