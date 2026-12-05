#!/usr/bin/env python3
"""OFC-107 standalone P2.1 persisted-closure verifier (Claude; AUTHOR-GENERATED, not independently verified).

Standard library only: it imports nothing from the candidate harness. It re-derives every verdict from the
persisted bundle written by the candidate's `p21_closure.write_fixture_bundle` (P21_SYNTHETIC_CLOSURE_V1):

  1  manifest: SHA256SUMS covers exactly every file; no symlinks or extras
  2  journal: hash chain (seq, prev, SHA-256 of canonical {seq, prev, type, body})
  3  policy: one P21_POLICY; digest = SHA-256(canonical fields); FD-102A values exact
  4  observations: digest = SHA-256(canonical observation); raw asset bytes present, hash, and normalize to the
     recorded fields (BTC/USD, crypto, active, tradable, fractionable; positive plain decimals); increments
     equal the policy grid; BUY observations satisfy 0 < m <= Q_hi
  5  baseline: one P21_BASELINE, flat (btc 0), after the policy, same digest; no restart
  6  approvals: each SEND_INTENT binds a recorded PROPOSAL and AUTHORIZATION (same proposal_id, policy digest);
     request equals the approved side/qty/limit; intent before the approval deadline
  7  BUY sizing: approved BUY q/L/R equal independent section 2 arithmetic from the proposal quote
  8  send metadata: SEND_INTENT carries proposal and send observation digests that exist, match the side and,
     for BUY, satisfy the envelope; send observation age <= T_meta at the wire gate
  9  sequence: at most one BUY intent, then at most one EXIT intent, only after a positive BUY fill
 10  balances: cash/BTC rebuilt from baseline + fills/fees equal the final RECONCILE ledger
 11  terminal: each TERMINAL equals attributed fills; outcome FULL/PARTIAL/ZERO; no fill after terminal
 12  residual: class derived independently (F-2): zero -> FLAT; 0<btc<dq -> DUST only with a bound sub-grid
     proof; grid-sized -> fresh EXIT observation, quote and notional; compared with CLOSURE, P21_RESIDUAL and
     result.json; unresolved evidence (ambiguity, open order, failed reconcile, missing wire gate) -> UNRESOLVED
 13  milestone: result milestone equals the derived disposition

    python3 -I -B ofc107_p21_closure_verifier.py <bundle>
Exit 0: verified disposition printed. Exit 2: UNRESOLVED (nothing certified). Exit 1: FAIL: <reason>.
Limits: one synthetic invocation; detects inconsistency, not wholesale fabrication of a private bundle
(no external anchor); no operational provenance (F-3).
"""
import hashlib
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

KIND = "P21_SYNTHETIC_CLOSURE_V1"
GENESIS = "0" * 64
FD102A = {"schema": "OFC-102-P2.1", "entry_minimum_upper": "0.00005", "metadata_age_s": "15",
          "metadata_timeout_s": "4", "exit_excursion": "yes", "strict_exit_grid_steps": "1",
          "lower_predicate": "positive", "entry_inventory": "reconciled_exact_zero",
          "proposal_bid_headroom_bps": "20", "adverse_bid_fraction": "0.01", "f_res": "0.0025",
          "buy_cost_floor": "10.03", "exit_cost_floor": "10.03", "freshness_s": "15"}
FLAGS = {"symbol": "BTC/USD", "class": "crypto", "status": "active", "tradable": True, "fractionable": True}
NS = 10**9


class Fail(Exception):
    pass


def need(cond, why):
    if not cond:
        raise Fail(why)


def canon(v):
    """RFC 8785 for string/int/list/dict values with ASCII keys (the journal's value domain)."""
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def plain_positive(s):
    need(isinstance(s, str) and s and all(c in "0123456789." for c in s) and s.count(".") <= 1
         and s[0] != "." and s[-1] != "." and F(s) > 0, f"asset decimal {s!r}")
    return F(s)


def ceil_g(x, g):
    return math.ceil(x / g) * g


def floor_g(x, g):
    return math.floor(x / g) * g


def load(folder):
    folder = Path(folder)
    files = sorted(p for p in folder.rglob("*") if p.is_file() or p.is_symlink())
    need(not any(p.is_symlink() for p in files), "symlink in bundle")
    listed = [p for p in files if p != folder / "SHA256SUMS.txt"]
    expect = "".join(f"{sha(p.read_bytes())}  {p.relative_to(folder).as_posix()}\n" for p in listed)
    need((folder / "SHA256SUMS.txt").read_text(encoding="ascii") == expect, "manifest mismatch")
    need({p.relative_to(folder).as_posix() for p in listed if not p.relative_to(folder).as_posix()
          .startswith("raw_assets/")} == {"journal.jsonl", "result.json"}, "unexpected bundle file")
    rows = [json.loads(l) for l in (folder / "journal.jsonl").read_bytes().splitlines() if l.strip()]
    prev = GENESIS
    for i, r in enumerate(rows):
        need(set(r) == {"seq", "prev", "type", "body", "hash"} and r["seq"] == i and r["prev"] == prev
             and r["hash"] == sha(canon({k: r[k] for k in ("seq", "prev", "type", "body")})),
             f"journal chain broken at {i}")
        prev = r["hash"]
    raw = (folder / "result.json").read_bytes()
    result = json.loads(raw)
    need(raw == canon(result) + b"\n" and result.get("kind") == KIND, "result.json form")
    assets = {p.stem: p.read_bytes() for p in (folder / "raw_assets").glob("*.json")}
    return rows, result, assets


def verify(folder):
    rows, result, assets = load(folder)
    pols = [r for r in rows if r["type"] == "P21_POLICY"]
    need(len(pols) == 1, "expected exactly one P21_POLICY")
    policy, pdig = pols[0]["body"]["policy"], pols[0]["body"]["policy_digest"]
    need(sha(canon(policy)) == pdig, "policy digest")
    need(all(policy.get(k) == v for k, v in FD102A.items()), "FD-102A parameter differs")
    dq, dp = F(policy["qty_increment"]), F(policy["price_increment"])
    q_hi, t_meta, fresh = F(policy["entry_minimum_upper"]), int(policy["metadata_age_s"]) * NS, int(policy["freshness_s"]) * NS
    h, s, f_res = F(int(policy["proposal_bid_headroom_bps"]), 10000), F(policy["adverse_bid_fraction"]), F(policy["f_res"])
    f_buy, f_exit = F(policy["buy_cost_floor"]), F(policy["exit_cost_floor"])
    run = rows[pols[0]["seq"] + 1:]
    need(not any(r["type"] == "ENGINE_START" for r in run), "restart inside invocation")
    base = [r for r in run if r["type"] == "P21_BASELINE"]
    need(len(base) == 1 and base[0]["body"]["btc"] == "0" and base[0]["body"]["policy_digest"] == pdig,
         "flat baseline")
    cash, btc = F(base[0]["body"]["cash"]), F(0)

    obs = {}
    for r in run:
        if r["type"] in ("P21_METADATA", "P21_METADATA_REFUSED") and "observation" in r["body"]:
            b, o = r["body"], r["body"]["observation"]
            need(sha(canon(o)) == b["observation_digest"] and b["policy_digest"] == pdig, "observation digest")
            rawb = assets.get(o["raw_sha256"])
            need(rawb is not None and sha(rawb) == o["raw_sha256"], "raw asset missing or altered")
            if r["type"] == "P21_METADATA":
                a = json.loads(rawb)
                need(all(type(a.get(k)) is type(v) and a[k] == v for k, v in FLAGS.items()), "asset eligibility")
                fl = o["fields"]
                for k in ("min_order_size", "min_trade_increment", "price_increment"):
                    need(plain_positive(a[k]) == F(fl[k]), f"recorded field {k}")
                need(F(fl["min_trade_increment"]) == dq and F(fl["price_increment"]) == dp, "asset grid changed")
                need(0 <= int(b["received_utc_ns"]) - int(b["start_utc_ns"]) and
                     int(b["start_mono_ns"]) <= int(b["received_mono_ns"]) < int(b["deadline_mono_ns"]),
                     "metadata outside its request deadline")
                need(int(b["deadline_mono_ns"]) - int(b["start_mono_ns"]) <= int(b["configured_timeout_ns"])
                     == int(policy["metadata_timeout_s"]) * NS, "metadata deadline exceeds 4 s")
                if b["side"] == "BUY":
                    need(0 < F(fl["min_order_size"]) <= q_hi, "BUY metadata outside envelope")
                obs[b["observation_digest"]] = dict(b, seq=r["seq"])

    props = {r["body"]["proposal_id"]: r["body"] for r in run if r["type"] == "PROPOSAL"}
    auths = {r["body"]["auth_id"]: r["body"] for r in run if r["type"] == "AUTHORIZATION"}
    book, fills_seen, scope, gates = {}, set(), [], {}
    filled = {"buy": F(0), "sell": F(0)}
    for r in run:
        t, b = r["type"], r["body"]
        if t == "SEND_INTENT":
            p, a = props.get(b["proposal_id"]), auths.get(b["auth_id"])
            need(p and a and a["proposal_id"] == b["proposal_id"] and p["policy_digest"] == a["policy_digest"] == pdig,
                 "intent not bound to recorded proposal/authorization")
            body = {k: v for k, v in p.items() if k != "proposal_id"}
            need(sha(canon(body)) == b["proposal_id"], "proposal id does not hash its terms")
            req, side = b["request"], {"BUY": "buy", "EXIT": "sell"}[p["side"]]
            need(req["side"] == side and F(req["qty"]) == F(p["q"]) and F(req["limit_price"]) == F(p["L"])
                 and req["type"] == "limit" and req["time_in_force"] == "ioc" and req["symbol"] == "BTC/USD"
                 and sha(canon(req)) == b["request_sha256"], "request differs from approved terms")
            need(int(b["checked_utc_ns"]) <= int(a["deadline_ns"]), "intent after approval deadline")
            po, so = obs.get(b["proposal_observation_digest"]), obs.get(b["send_observation_digest"])
            need(po and so and po["side"] == so["side"] == p["side"] and p["observation_digest"] == po["observation_digest"],
                 "send metadata binding")
            need((b["metadata_excursion"] == "yes") == (F(so["observation"]["fields"]["min_order_size"]) > q_hi),
                 "send excursion flag differs from send observation")
            if side == "buy":
                need(not scope, "BUY not first")
                qa, qb = F(p["quote"]["ask"]), F(p["quote"]["bid"])
                lb, ls = ceil_g(qa, dp), floor_g(qb * (1 - h) * (1 - s), dp)
                need(ls > 0, "stress price")
                qe = max(floor_g(q_hi, dq) + dq, ceil_g(f_exit / ls, dq))
                qq = ceil_g(max(q_hi, f_buy / lb, qe / (1 - f_res)), dq)
                rr = ceil_g(qq * lb * (1 + f_res), F(1, 100))
                need((F(p["q"]), F(p["L"]), F(p["R"])) == (qq, lb, rr), "BUY sizing differs from section 2")
                need(floor_g(qq * (1 - f_res), dq) >= qe, "modeled EXIT infeasible")
            else:
                need(scope == ["buy"] and filled["buy"] > 0, "EXIT without filled BUY or second EXIT")
                sm = F(so["observation"]["fields"]["min_order_size"])
                need(F(p["q"]) >= sm, "EXIT below observed minimum")
            scope.append(side)
            book[b["coid"]] = {"side": side, "q": F(req["qty"]), "sum": F(0), "closed": False, "known": False,
                               "send_obs": so}
        elif t == "METADATA_TRANSPORT_GATE":
            st = book[b["coid"]]
            age = int(b["gate_mono_ns"]) - int(st["send_obs"]["received_mono_ns"])
            ok = not b["failures"] and 0 <= age <= t_meta
            need(ok == (not b["failures"]), "wire gate disposition contradicts metadata age")
            gates[b["coid"]] = ok
        elif t in ("ORDER_ACK", "AMBIGUOUS", "AMBIGUOUS_RESOLVED", "FILL", "TERMINAL", "NOT_SENT", "REJECTED"):
            st = book.get(b["coid"])
            need(st is not None and not st["closed"], f"{t} unattributed or after terminal")
            if t in ("ORDER_ACK", "AMBIGUOUS_RESOLVED"):
                need(gates.get(b["coid"]) is True, "acceptance without passing wire gate")
                st["known"] = True
            elif t == "AMBIGUOUS":
                st["ambiguous"] = True
            elif t == "FILL":
                need(st["known"] and b["fill_id"] not in fills_seen, "unattributed or duplicate fill")
                fills_seen.add(b["fill_id"])
                q, px, fu, fb = (F(b[k]) for k in ("qty", "price", "fee_usd", "fee_btc"))
                need(q > 0 and px > 0 and fu >= 0 and fb >= 0, "fill values")
                st["sum"] += q
                need(st["sum"] <= st["q"], "overfill")
                sign = 1 if st["side"] == "buy" else -1
                btc += sign * q - fb
                cash -= sign * q * px + fu
                need(btc >= 0 and cash >= 0, "negative balance")
            elif t == "TERMINAL":
                outcome = "FULL" if st["sum"] == st["q"] else "PARTIAL" if st["sum"] else "ZERO"
                need(st["known"] and F(b["filled_qty"]) == st["sum"] and b["outcome"] == outcome
                     and {"BUY": "buy", "EXIT": "sell"}[b["side"]] == st["side"], "terminal does not reconcile")
                filled[st["side"]] += st["sum"]
                st["closed"] = True
            else:
                need(not st["known"] and not st["sum"], "refusal after acceptance")
                st["closed"] = True

    need(len(rows) >= 3 and [r["type"] for r in rows[-3:]] == ["RECONCILE", "CLOSURE", "P21_RESIDUAL"],
         "final records out of order")
    rec, clo, res = rows[-3]["body"], rows[-2]["body"], rows[-1]["body"]
    need(sum(r["type"] == "CLOSURE" for r in run) == 1 and sum(r["type"] == "P21_RESIDUAL" for r in run) == 1,
         "repeated closure")
    need(result["closure"] == dict(clo, p21_residual_state=res["state"]), "result.json differs from journal")
    need(F(result["filled_buy_btc"]) == filled["buy"] and F(result["filled_exit_btc"]) == filled["sell"],
         "reported fills differ")
    if rec["ok"] == "yes":
        need(F(rec["ledger"]["cash"]) == cash and F(rec["ledger"]["held_btc"]) == btc == F(res["held_btc"]),
             "balances disagree with reconciliation")
    pending = (rec["ok"] != "yes" or clo.get("ambiguous") or any(not st["closed"] or st.get("ambiguous")
               for st in book.values()) or any(gates.get(c) is not True for c, st in book.items() if st["known"]))
    if btc:
        need(clo["entries_permitted"] == "no" and clo["operationally_closed"] == "no", "nonzero shown closed")
    if pending:
        need(clo["operationally_closed"] == "no", "unresolved shown closed")
        return {"disposition": "UNRESOLVED", "exact_inventory_btc": str(btc)}

    state, expo = derive_residual(run, res, rec, rows[-3]["seq"], btc, obs, policy, pdig)
    need(res["state"] == state and clo["exposure_state"] == expo and clo["position_state"] == expo,
         f"residual labels ({res['state']}/{clo['exposure_state']}) contradict derived {state}/{expo}")
    if expo == "DUST":
        need(F(clo["dust_btc"]) == btc, "dust quantity misreported")
    if not btc:
        need(clo["operationally_closed"] == "yes", "flat not closed")
        disp = "ROUND_TRIP_COMPLETED" if filled["buy"] and filled["sell"] else "NO_ENTRY"
    elif expo == "DUST" and filled["sell"]:
        disp = "ROUND_TRIP_EXECUTED_RESIDUAL_DUST"
    else:
        disp = "ROUND_TRIP_INCOMPLETE"
    need(result["milestone"] == disp, f"milestone {result['milestone']} != derived {disp}")
    return {"disposition": disp, "exact_inventory_btc": str(btc), "residual_state": state}


def derive_residual(run, res, rec, rec_seq, btc, obs, policy, pdig):
    """F-2 taxonomy derived from evidence, never from the engine's labels."""
    if btc == 0:
        return "EXACT_ZERO", "FLAT"
    dq, dp = F(policy["qty_increment"]), F(policy["price_increment"])
    need(res["policy_digest"] == pdig, "residual policy digest")
    last = next((r for r in reversed(run) if r["type"] in ("P21_METADATA", "P21_METADATA_REFUSED")), None)
    cur = obs.get(last["body"].get("observation_digest")) if last and last["type"] == "P21_METADATA" else None
    need(res["observation_digest"] == (cur["observation_digest"] if cur else "UNAVAILABLE"),
         "residual not bound to the current observation")
    if btc < dq:
        # rows[-3:] are RECONCILE, CLOSURE, P21_RESIDUAL (checked), so no position event follows the proof's RECONCILE
        proof = (cur is not None and res.get("grid_observation_digest") == cur["observation_digest"]
                 and res.get("reconcile_seq") == rec_seq and F(res.get("quantity_increment", "0")) == dq
                 and F(rec["ledger"]["held_btc"]) == btc)
        return ("BELOW_QUANTITY_FLOOR", "DUST") if proof else ("METADATA_UNRESOLVED", "UNRESOLVED")
    need("grid_observation_digest" not in res, "sub-grid proof on a grid-sized residual")
    if not cur or cur["side"] != "EXIT":
        return "METADATA_UNRESOLVED", "UNRESOLVED"
    now, tick, tm = int(res["checked_utc_ns"]), int(res["checked_mono_ns"]), int(policy["metadata_age_s"]) * NS
    if not (0 <= now - int(cur["received_utc_ns"]) <= tm and 0 <= tick - int(cur["received_mono_ns"]) <= tm):
        return "METADATA_UNRESOLVED", "UNRESOLVED"
    q = floor_g(btc, dq)
    if q < F(cur["observation"]["fields"]["min_order_size"]):
        return "BELOW_QUANTITY_FLOOR", "DUST"
    qt = res.get("quote")
    if not qt or not 0 < F(qt["bid"]) < F(qt["ask"]) or not 0 <= now - int(qt["t_ns"]) <= int(policy["freshness_s"]) * NS:
        return "QUOTE_UNRESOLVED", "UNRESOLVED"
    if q * floor_g(F(qt["bid"]), dp) < F(policy["exit_cost_floor"]):
        return "BELOW_NOTIONAL_FLOOR", "UNRESOLVED"
    return "ELIGIBLE_RESIDUAL", "SELLABLE"


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 1
    try:
        out = verify(argv[0])
    except (Fail, KeyError, ValueError, TypeError, ZeroDivisionError, OSError) as e:
        print(f"P21 CLOSURE VERIFY FAIL: {type(e).__name__}: {e}")
        return 1
    print(json.dumps(out, sort_keys=True))
    return 2 if out["disposition"] == "UNRESOLVED" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
