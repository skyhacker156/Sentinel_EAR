"""Targeted synthetic tests for scl003c2_independent.py v4 / SCL-003C3-V (offline, no market data).

Usage: python3.12 test_scl003c2.py OBSERVER_PY VERIFIER_PY WORKDIR
The observer is used only to generate reference rows (the object under verification).
"""
import copy, json, random, subprocess, sys, hashlib
from datetime import datetime, timezone, timedelta
from decimal import Decimal as D
from pathlib import Path

OBS, VER, WD = sys.argv[1], sys.argv[2], Path(sys.argv[3])
T0 = datetime(2030, 1, 1, tzinfo=timezone.utc)
iso = lambda t: (T0 + timedelta(seconds=t)).isoformat()

def tape(seconds=200, seed=7):
    rnd = random.Random(seed); seq = 0; recs = []
    bid = D("1000.00"); tid = 0
    def frame(t, msg):
        nonlocal seq
        msg = {"sequence_num": seq, "timestamp": iso(t), **msg}; seq += 1
        recs.append({"received": iso(t + 0.05), "kind": "frame", "raw": json.dumps(msg)})
    book = lambda b: [{"side": "bid", "price_level": str(b), "new_quantity": "2", "event_time": iso(0)},
                      {"side": "offer", "price_level": str(b + D("0.01")), "new_quantity": "2", "event_time": iso(0)}]
    frame(0, {"channel": "heartbeats", "events": [{"heartbeat_counter": "0"}]})
    frame(0, {"channel": "l2_data", "events": [{"type": "snapshot", "product_id": "BTC-USD", "updates": book(bid)}]})
    frame(0, {"channel": "market_trades", "events": [{"type": "snapshot", "trades": [
        {"product_id": "BTC-USD", "trade_id": "s0", "time": iso(0), "side": "BUY", "size": "1", "price": str(bid)}]}]})
    frame(0, {"channel": "ticker", "events": [{"type": "snapshot", "tickers": [
        {"product_id": "BTC-USD", "price": str(bid), "best_bid": str(bid), "best_ask": str(bid + D("0.01"))}]}]})
    for s in range(1, seconds):
        t = float(s)
        frame(t, {"channel": "heartbeats", "events": [{"heartbeat_counter": str(s)}]})
        old = bid; bid = bid + D(rnd.choice([-3, -2, -1, 0, 1, 2, 3])) / 100
        ups = []
        if bid != old:
            ups += [{"side": "bid", "price_level": str(old), "new_quantity": "0", "event_time": iso(t + .01)},
                    {"side": "offer", "price_level": str(old + D("0.01")), "new_quantity": "0", "event_time": iso(t + .01)}]
        ups += [{"side": "bid", "price_level": str(bid), "new_quantity": "2", "event_time": iso(t + .01)},
                {"side": "offer", "price_level": str(bid + D("0.01")), "new_quantity": "2", "event_time": iso(t + .01)}]
        ups.sort(key=lambda u: u["new_quantity"] != "0")   # removals first, never crossed
        frame(t + .01, {"channel": "l2_data", "events": [{"type": "update", "product_id": "BTC-USD", "updates": ups}]})
        trs = []
        for _ in range(rnd.randint(1, 3)):
            tid += 1; buy = rnd.random() < 0.45
            trs.append({"product_id": "BTC-USD", "trade_id": str(tid), "time": iso(t + .02),
                        "side": "SELL" if buy else "BUY",          # maker side
                        "size": str(D(rnd.randint(1, 50)) / 100),
                        "price": str(bid + D("0.01") if buy else bid)})
        frame(t + .02, {"channel": "market_trades", "events": [{"type": "update", "trades": trs}]})
        frame(t + .03, {"channel": "ticker", "events": [{"type": "update", "tickers": [
            {"product_id": "BTC-USD", "price": trs[-1]["price"], "best_bid": str(bid), "best_ask": str(bid + D("0.01"))}]}]})
    recs.append({"received": iso(seconds + 0.5), "kind": "timeout", "raw": None})
    return recs

def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows: f.write(json.dumps(r) + "\n")

def observe(name, recs):
    d = WD / name; d.mkdir(parents=True, exist_ok=True)
    write(d / "raw.jsonl", recs)
    if (d / "derived.jsonl").exists(): (d / "derived.jsonl").unlink()
    subprocess.run([sys.executable, OBS, "replay", str(d / "raw.jsonl"), str(d / "derived.jsonl")],
                   check=True, capture_output=True)
    der = [json.loads(l) for l in open(d / "derived.jsonl")]
    disp, last = [], None
    for r in der:                       # capture display rule: print when second or status changes
        key = (r["received"][:19], tuple(r["status"]))
        if key != last: disp.append(r)
        last = key
    write(d / "display.txt", disp)
    return d, der, disp

def reference_canon(disp):
    """Evaluation from observer display rows (SCL-003-V method), independent of the verifier."""
    rows = [dict(t=datetime.fromisoformat(r["received"]).timestamp(), **r) for r in disp if r["status"] == []]
    T = [r["t"] for r in rows]; import bisect
    def b(t):
        i = bisect.bisect_right(T, t) - 1; return rows[i] if i >= 0 and t - T[i] <= 2 else None
    def a(t):
        i = bisect.bisect_left(T, t); return rows[i] if i < len(T) and T[i] - t <= 2 else None
    c = dict(dec=0, Fprev=0, dF=0, up=0, all4=0, armB=0); Rs = []
    for r in rows:
        if r["flow_60s"] is None or r["move_60s_pct"] is None: continue
        p = b(r["t"] - 10)
        if p is None or p["flow_60s"] is None: continue
        e = a(r["t"] + 3); x = a(e["t"] + 60) if e else None
        if x is None: continue
        dF = D(r["flow_60s"]) - D(p["flow_60s"])
        dec = D(r["move_60s_pct"]) <= D("-0.10"); Fp = D(p["flow_60s"]) <= D("-0.40"); dok = dF >= D("0.15")
        up = D(r["bid"]) + D(r["ask"]) > D(p["bid"]) + D(p["ask"])
        c["dec"] += dec; c["Fprev"] += Fp; c["dF"] += dok; c["up"] += up
        c["all4"] += dec and Fp and dok and up; c["armB"] += dec and up
        Rs.append(D(x["bid"]) / D(e["ask"]) - 1)
    mean = f"{100 * sum(Rs) / len(Rs):.5f}" if Rs else "none"
    return (f"display={len(disp)};valid={len(rows)};evaluable={len(Rs)};dec={c['dec']};Fprev={c['Fprev']};dF={c['dF']};"
            f"up={c['up']};all4={c['all4']};armB={c['armB']};wins={sum(v > 0 for v in Rs)};mean_gross_pct={mean}")

WIN = ["--capture-window", iso(0.05)[:19], iso(200.5)[:19]]
def verify(d, _unused=None, window=True):
    cmd = [sys.executable, VER, str(d / "raw.jsonl"), str(d / "derived.jsonl"), str(d / "display.txt"), "--detail"]
    if window: cmd += WIN
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    pub_text = out.split("--- PRIVATE DETAIL")[0]
    priv = json.loads(out.split("do not publish ---", 1)[1])
    pub = json.loads(pub_text); pub["_priv"] = priv
    return pub, pub_text

results = []
def check(name, cond): results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name)

base = tape()
d, der, disp = observe("clean", base)
canon = reference_canon(disp); h = hashlib.sha256(canon.encode()).hexdigest()
pub, text = verify(d, h)
check("T1 clean tape: C1-C7 all pass, disposition PASS", pub["disposition"] == "PASS")
check("T1 evaluation matches separate reference evaluator", pub["_priv"]["evaluation_canonical"] == canon)
check("T1 rows compared (flow and move non-empty)", all(int(v.split("/")[1]) > 0 for v in pub["row_matches"].values()))
import re
check("T7 default output: no prices, no evaluation summaries or hashes (P1)",
      "1000." not in text and "canonical" not in text and len(re.findall(r"[0-9a-f]{64}", text)) == 3)
d8 = WD / "evalshift"; d8.mkdir(exist_ok=True)
write(d8 / "raw.jsonl", base); write(d8 / "derived.jsonl", der)
disp8 = copy.deepcopy(disp); j = next(i for i, r in enumerate(disp8) if r.get("move_60s_pct"))
for r in disp8[j:j + 40]:
    if r.get("move_60s_pct"): r["move_60s_pct"] = "-5"   # displayed values no longer the observer's
write(d8 / "display.txt", disp8)
p8, _ = verify(d8)
check("T8 displayed values altered: not an exact reconstruction, C7 fails",
      not p8["display"]["exact_reconstruction"] and not p8["criteria"]["C7_evaluation"])

inv = copy.deepcopy(base)
for r in inv:
    m = json.loads(r["raw"]) if r["kind"] == "frame" else None
    if m and m["channel"] == "market_trades" and m["events"][0]["type"] == "update":
        for tr in m["events"][0]["trades"]: tr["side"] = "BUY" if tr["side"] == "SELL" else "SELL"
        r["raw"] = json.dumps(m)
d2, _, _ = observe("inverted", inv)
p2, _ = verify(d2)
check("T2 inverted maker side: C4 fails; disagreement reported as diagnostic only (V4)",
      p2["criteria"]["C4_side"] is False and "diagnostic only" in p2["quote_rule_diagnostic"]
      and "side_inverted_convention_suspected" not in p2)
check("T2 inverted maker side: C5 still consistent (same-code agreement is not side validity)", p2["criteria"]["C5_flow"])

d3 = WD / "corrupt"; d3.mkdir(exist_ok=True)
write(d3 / "raw.jsonl", base); der3 = copy.deepcopy(der)
k = next(i for i, r in enumerate(der3) if r.get("flow_60s"))
der3[k]["flow_60s"] = str(D(der3[k]["flow_60s"]) + D("0.001")); write(d3 / "derived.jsonl", der3)
write(d3 / "display.txt", disp)
p3, _ = verify(d3, h)
check("T3 one corrupted observer flow value: C5 fails", not p3["criteria"]["C5_flow"])

gap = [r for i, r in enumerate(base) if i != 40]  # verifier-only test; observer not rerun
d4 = WD / "gap"; d4.mkdir(exist_ok=True)
write(d4 / "raw.jsonl", gap); write(d4 / "derived.jsonl", [r for i, r in enumerate(der) if i != 40])
write(d4 / "display.txt", disp)
p4, _ = verify(d4)
check("T4 dropped frame: sequence gap detected, C1 fails", p4["integrity"]["sequence_gaps"] >= 1 and not p4["criteria"]["C1_integrity"])

dup = copy.deepcopy(base); dup[61]["received"] = dup[60]["received"]
d5, der5, disp5 = observe("duptime", dup)
p5, _ = verify(d5, hashlib.sha256(reference_canon(disp5).encode()).hexdigest())
check("T5 duplicate receipt timestamp: display reconstructed exactly", p5["display"]["exact_reconstruction"])
check("T5 duplicate receipt timestamp: verdict PASS", p5["disposition"] == "PASS")

# --- SCL-003C3-V controls
uns = copy.deepcopy(base)
for r in uns[200:]:
    m = json.loads(r["raw"]) if r["kind"] == "frame" else None
    if m and m["channel"] == "l2_data":
        m["events"][0]["updates"][0]["event_time"] = iso(1); r["raw"] = json.dumps(m); break
d9, _, _ = observe("unsorted", uns)
p9, _ = verify(d9)
check("T9 unsorted exchange-time book states: C4 INCONCLUSIVE, not repaired, HOLD (V1)",
      p9["criteria"]["C4_side"] == "INCONCLUSIVE" and not p9["integrity"]["l2_exchange_time_monotone"]
      and p9["disposition"] == "HOLD")

d10 = WD / "obsnull"; d10.mkdir(exist_ok=True)
write(d10 / "raw.jsonl", base); der10 = copy.deepcopy(der)
k = [i for i, r in enumerate(der10) if r.get("flow_60s")][50]; der10[k]["flow_60s"] = None
write(d10 / "derived.jsonl", der10); write(d10 / "display.txt", disp)
p10, _ = verify(d10)
check("T10 unexpected observer null: gated, C5 fails (V3)",
      p10["observer_null_where_independent_defined"]["flow_60s"] == 1 and not p10["criteria"]["C5_flow"])

d11 = WD / "omit"; d11.mkdir(exist_ok=True)
write(d11 / "raw.jsonl", base); write(d11 / "derived.jsonl", der)
write(d11 / "display.txt", disp[:100] + disp[101:])
p11, _ = verify(d11)
check("T11 display row omitted: C7 fails (V3)", not p11["criteria"]["C7_evaluation"])

d12 = WD / "reorder"; d12.mkdir(exist_ok=True)
write(d12 / "raw.jsonl", base); write(d12 / "derived.jsonl", der)
ro = disp[:]; ro[100], ro[101] = ro[101], ro[100]; write(d12 / "display.txt", ro)
p12, _ = verify(d12)
check("T12 display rows reordered: C7 fails (V3)", not p12["criteria"]["C7_evaluation"])

p13, _ = verify(d, window=False)
check("T13 recording outside the SCL-003 capture window: C0 fails (V3 binding)",
      not p13["criteria"]["C0_recording_binding"] and p13["disposition"] == "HOLD")

print(f"{sum(ok for _, ok in results)}/{len(results)} checks passed")
sys.exit(0 if all(ok for _, ok in results) else 1)
