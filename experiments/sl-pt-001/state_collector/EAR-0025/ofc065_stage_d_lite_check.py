"""OFC-065 Stage D-lite check (Claude). Offline, read-only, standard library only.

Decides whether a NEW sanitized Tier 2 export can reuse the existing independent Stage D reconstructions
(Codex and GPT, f0055da) of the export published at e07c242. The policy digest is a function of `policy_fields`
only, so byte-identical fields plus an identical digest mean the prior reconstructions apply unchanged.

    python -I -B ofc065_stage_d_lite_check.py <new RUN03_D11_TIER2.json> <new SHA256SUMS_RUN03_D11.txt> <reference RUN03_D11_TIER2.json>

Exit 0 prints STAGE D-LITE MATCH. Exit 1 prints STAGE D-LITE DIFFERS and requires a full Stage D reconstruction.
"""
import hashlib, json, sys
from pathlib import Path

REFERENCE_SHA = "e84e9e8c63474daca197d1e2941d11a153bdb6bf333ac9f63d74a97d455e9249"
DIGEST = "6e7a62045e18aa73eb60235883c59fbcb6b6ba11c05928af2ddd5acd963ada6b"


def main(new, sums, ref):
    raw, ref_raw = Path(new).read_bytes(), Path(ref).read_bytes()
    if hashlib.sha256(ref_raw).hexdigest() != REFERENCE_SHA:
        return "STAGE D-LITE DIFFERS: reference export is not e07c242 (e84e9e8c...)"
    nsha = hashlib.sha256(raw).hexdigest()
    if Path(sums).read_text(encoding="utf-8").splitlines() != [f"{nsha}  RUN03_D11_TIER2.json"]:
        return "STAGE D-LITE DIFFERS: new export manifest mismatch"
    n, r = json.loads(raw), json.loads(ref_raw)
    if n.get("kind") != "RUN03_D11_TIER2" or n.get("source") != "LIVE_READ_ONLY_PAPER" or \
            n.get("flat_and_no_open_orders") is not True or n.get("private_report_manifest_verified") is not True:
        return "STAGE D-LITE DIFFERS: new export kind, source or flat/manifest flags"
    canon = lambda d: json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    if canon(n["policy_fields"]) != canon(r["policy_fields"]):
        diff = sorted(k for k in set(n["policy_fields"]) | set(r["policy_fields"])
                      if n["policy_fields"].get(k) != r["policy_fields"].get(k))
        return f"STAGE D-LITE DIFFERS: policy_fields differ in {diff}"
    if hashlib.sha256(canon(n["policy_fields"])).hexdigest() != DIGEST or n["policy_digest"] != DIGEST:
        return "STAGE D-LITE DIFFERS: digest"
    if n["asset"] != r["asset"]:
        return "STAGE D-LITE DIFFERS: asset metadata"
    print(f"new export sha256 {nsha}; observed_utc {n['observed_utc']}; modeled {json.dumps(n['modeled'], sort_keys=True)}")
    return None


if __name__ == "__main__":
    why = main(*sys.argv[1:4])
    if why:
        print(why); sys.exit(1)
    print(f"STAGE D-LITE MATCH: policy_fields byte-identical to e07c242; digest {DIGEST}; prior Codex/GPT reconstructions (f0055da) apply")
