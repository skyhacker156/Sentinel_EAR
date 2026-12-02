"""SL-PT-001 OFC-006 - identifier scrub and check for the stage H round-trip export (founder tooling; stdlib only).

    py -3.12 -I ofc006_export_sanitize_check.py <journal_snapshot.jsonl> <export.json> <sanitized_out.json>

Why: export_round_trip_evidence.py aliases identifier FIELDS, but it keeps free-text fields ("failures", "why",
"reconciliation_failures"). Some engine messages embed identifiers in that text (for example
"L-3 unmediated broker order <venue id>" or "fill <activity id>: ..."). This step:
  1. collects every identifier value from the private journal (client order ids, venue/order ids, authorization and
     proposal ids, fill activity ids, request hashes, L-3 baseline ids, the request's client_order_id);
  2. replaces each occurrence inside any string of the export with "[ID]" (the failure text itself is kept);
  3. refuses (exit 2, nothing written) if anything identifier-shaped remains: a UUID, an SL1I- order id, or a run of
     32+ hex characters.
It never adds data. Offline; reads two private files and writes one sanitized file.
"""
import json
import re
import sys

ID_KEYS = {"coid", "client_order_id", "venue_id", "auth_id", "proposal_id", "fill_id", "request_sha256", "id",
           "order_id", "l3_baseline_order_ids"}
PATTERNS = [re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"),
            re.compile(r"SL1I-[0-9a-fA-F]+"), re.compile(r"[0-9a-fA-F]{32,}")]


def collect(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ID_KEYS:
                for x in (v if isinstance(v, list) else [v]):
                    if isinstance(x, str) and len(x) >= 6:
                        out.add(x)
            collect(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect(v, out)


def scrub(obj, ids, n):
    if isinstance(obj, dict):
        return {k: scrub(v, ids, n) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub(v, ids, n) for v in obj]
    if isinstance(obj, str):
        s = obj
        for i in ids:
            if i in s:
                n[0] += s.count(i); s = s.replace(i, "[ID]")
        return s
    return obj


def residue(obj, found):
    if isinstance(obj, dict):
        for k, v in obj.items():
            residue(k, found); residue(v, found)
    elif isinstance(obj, list):
        for v in obj:
            residue(v, found)
    elif isinstance(obj, str):
        for p in PATTERNS:
            found += p.findall(obj)
    return found


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    ids = set()
    with open(argv[0], encoding="utf-8") as f:
        for line in f:
            if line.strip():
                collect(json.loads(line).get("body", {}), ids)
    with open(argv[1], encoding="utf-8") as f:
        exp = json.load(f)
    if exp.get("journal_chain_verified") is not True:
        print("STOP: export does not carry a verified journal chain"); return 2
    n = [0]
    ids = sorted(ids, key=len, reverse=True)                     # longest first: no partial-overlap leftovers
    clean = scrub(exp, ids, n)
    left = residue(clean, [])
    if left:
        print(f"STOP: {len(left)} identifier-shaped string(s) remain after scrubbing; nothing written")
        return 2
    clean["sanitized"] = {"tool": "ofc006_export_sanitize_check.py", "identifier_occurrences_replaced": n[0]}
    with open(argv[2], "w", encoding="utf-8") as f:
        json.dump(clean, f, indent=1, sort_keys=True)
    print(f"SANITIZED: {n[0]} identifier occurrence(s) replaced; no identifier-shaped residue; wrote {argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
