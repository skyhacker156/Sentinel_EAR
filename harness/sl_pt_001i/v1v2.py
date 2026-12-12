"""V1/V2 correction (Strike I-1). The frozen Stage A function is wrapped, never edited.

DEFECT [OBS: harness/sl_pt_001/validate.py check_bars_response; run chain experiments/sl-pt-001/chain/events.jsonl
seq 16, run-stage-a-1]: V2 is initialised to NOT_EVALUATED and every V1 failure returns early, so a V1 failure
leaves V2 NOT_EVALUATED (DATA_INVALID). Seq 16 recorded V1 = FAIL, V2 = NOT_EVALUATED.
REQUIREMENT [OBS]: R4.2i §4.7 makes only V3-V11 dependent ("if V1 or V2 fails, V3 to V11 are NOT_EVALUATED");
TER-1 contract v2.x: "V1/V2 both evaluated"; auditor rule 'V1/V2 must evaluate' (PASS or FAIL only).
CORRECTION: whenever a bars response was received, V2 is evaluated independently of V1:
  PASS iff the body parses (strict JSON, sl_pt_001.validate.parse_json_tokens) as an object containing key
  next_page_token whose value is JSON null; otherwise FAIL (INCOMPLETE_RESPONSE). An unparseable body cannot
  establish a null token, so V2 FAILs (fail-closed) rather than staying unevaluated.
Identification status: DERIVED from the evidence and the contract. The Founder should confirm this is the same
correction the M1 audit identified (the audit verdict is not in the repository).
"""
from sl_pt_001.validate import check_bars_response as _frozen_check, parse_json_tokens


def v2_independent(body_raw):
    try:
        doc = parse_json_tokens(body_raw)
    except (ValueError, TypeError, AttributeError):
        return "FAIL"
    if isinstance(doc, dict) and "next_page_token" in doc and doc["next_page_token"] is None:
        return "PASS"
    return "FAIL"


def check_bars_response(header_raw, body_raw, *, symbol="BTC/USD"):
    if header_raw is None and body_raw is None:      # no response: R4.2i §10.4 row, V1..V11 NOT_EVALUATED
        return {"V1": "NOT_EVALUATED", "V2": "NOT_EVALUATED", "subreason": "FETCH_FAILED", "bars": []}
    out = dict(_frozen_check(header_raw, body_raw, symbol=symbol))
    if out["V2"] == "NOT_EVALUATED":
        out["V2"] = v2_independent(body_raw)
        out["V2_corrected"] = "yes"
    return out
