# PRED-002-I-C6-V | Conditional PASS for prospective 900-second campaign acquisition

Candidate b1e752b9606b9f798bc1c238fef86b32e54dc63f. B1 closed. Carry forward unaffected C5-V findings from 0e2e449a6ca44d9aa93ee7b3437c55ded775dddc.

- Manifest 14/14 matched. MANIFEST.sha256 digest 1b3c11536d1b3d70b0b97a36be78b300039f71003f8e5030029922c1e30f52a2.
- Independently recomputed five-file digest efa41111bdfb6b9535eddeed14c6317bda064c7ca61c28e85d7e83aa1fc093da.
- Production delta confined to campaign.cmd_slot. Both SlotAuthorizationReuse tests passed. Independent synthetic probes used a passing sizing fixture and intercepted capture. Exact reuse reached the stub once. Separate schedule_sha256 and sizing_raw_sha256 mutations each raised AdmissionError naming the field before any capture call. File hashes and modification times remained unchanged in all three probes. No slot directory was created.

Before slot 1, founder must verify the sealed SZ-2 raw SHA-256 locally, pass sizing-check under C6 and publish the frozen 50-slot schedule or its hash. None of these local conditions was certified here. No evaluation authority. PRED-001A STOP and all unrelated holds preserved. No live access, predictive evaluation or financial execution.
