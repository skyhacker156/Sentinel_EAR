"""RT04 local evidence extract. OFFLINE and READ-ONLY: no network, no credentials, nothing written; prints to stdout only.

  py -3.12 -I -B rt04_extract.py JOURNAL.jsonl P21_OPERATIONAL_CLOSURE.json

Verifies the closure digest and the journal hash chain, then prints the exact ledger side of the RT04 discrepancy.
It prints no account identifiers, order ids, fill ids or provenance. Exit 0 = extracted, 1 = STOP.
"""
import hashlib
import json
import sys
from decimal import Decimal, getcontext

CLOSURE = "8453cfd96b132ea11dcaa47ccc7f8fdc917cf51d6359537ba02b83a446a77b39"
RELEASE = "76ef258077d8d7ac6f709d12d73b170f421fb0ff4cbb444df3ca5c15583885ed"
getcontext().prec = 60


def stop(why):
    print("STOP:", why)
    sys.exit(1)


def main(journal, closure, expected=CLOSURE):
    raw = open(closure, "rb").read()
    if hashlib.sha256(raw).hexdigest() != expected:
        stop("closure file is not the reported RT04 closure")
    doc = json.loads(raw)
    J = [json.loads(x) for x in open(journal, "rb") if x.strip()]
    prev = "0" * 64
    for i, r in enumerate(J):
        body = json.dumps({k: r[k] for k in ("seq", "prev", "type", "body")}, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False).encode()
        if r["seq"] != i or r["prev"] != prev or hashlib.sha256(body).hexdigest() != r["hash"]:
            stop(f"journal chain fails at seq {i}")
        prev = r["hash"]
    a, e = doc["journal"]["anchor_seq"], doc["journal"]["end_seq"]
    if not 0 <= a < e < len(J) or J[a]["hash"] != doc["journal"]["anchor_hash"] or J[e]["hash"] != doc["journal"]["end_hash"] \
            or J[a]["body"].get("release_sha256") != RELEASE:
        stop("closure anchors do not match this journal")
    R = J[a:e + 1]
    print("closure digest, journal chain, anchors: OK   records", len(R), " after end:", len(J) - 1 - e)
    print("outcome", json.dumps(doc["outcome"], sort_keys=True))
    for o in doc["orders"]:
        print("order", o["request"]["side"], "qty", o["request"]["qty"], "limit", o["request"]["limit_price"],
              "terminal", json.dumps(o["terminal"]))
    side = {r["body"]["coid"]: r["body"]["request"]["side"] for r in R if r["type"] == "SEND_INTENT"}
    cash = Decimal(0)
    for r in R:
        if r["type"] == "FILL":
            q, p, s = Decimal(r["body"]["qty"]), Decimal(r["body"]["price"]), side.get(r["body"]["coid"], "?")
            cash += q * p if s == "buy" else -q * p
            print("fill", s, "qty", q, "price", p, "gross usd", q * p)
    print("net gross usd spent", cash)
    for t in ("P21_BASELINE", "RECONCILE", "P21_RESIDUAL", "OP_FEE_PENDING", "LEDGER_HALT"):
        for r in (J if t == "P21_BASELINE" else R):
            if r["type"] == t and (t != "P21_BASELINE" or r["seq"] > a - 60):
                b = r["body"]
                keep = {"P21_BASELINE": ("cash", "btc"), "RECONCILE": ("ok", "failures", "ledger"),
                        "P21_RESIDUAL": ("state", "held_btc", "quote")}.get(t, ("btc", "usd", "why"))
                if t == "RECONCILE":       # L-3 text can carry venue order ids
                    b = dict(b, failures=[x if x.startswith("L-2 ") else x[:3] + " (redacted)" for x in b["failures"]])
                print(t, "seq", r["seq"], json.dumps({k: b[k] for k in keep if k in b}, sort_keys=True))
    n = [r for r in R if r["type"] == "P21_PROPOSAL_REFUSED" and r["body"].get("side") == "EXIT"]
    print("EXIT proposals refused:", len(n), " EXIT intents:", sum(v == "sell" for v in side.values()))
    for k in sorted({json.dumps(r["body"]["failures"]) for r in n}):
        print("  reason", k)


if __name__ == "__main__":
    main(*sys.argv[1:3])
