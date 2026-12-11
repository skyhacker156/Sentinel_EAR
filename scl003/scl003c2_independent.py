"""SCL-003C2-V independent raw-message recomputation, v3 (founder-local, offline).

Recomputes MOB-001 measurements for the SCL-003 recording from Coinbase's documented
message schema. It does not import or call mob001/observer.py. Python 3.12, standard
library only, no network, writes nothing.

Default output is PUBLIC-SAFE: hashes, pass/fail per criterion and row-match counts.
No prices, sizes, returns or market-derived statistics. --detail adds private
aggregates (counts, shares, returns) for the founder; do not publish them.

  py -3.12 scl003c2_independent.py RAW.jsonl DERIVED.jsonl DISPLAY.txt [--detail]

DISPLAY.txt = the saved terminal output of the capture (rows SCL-003 evaluated).

Changes from v1 (scl003c1_independent.py, SHA-256 6001bb11...4074cf); v3 replaces v2 (db51bb7b...01ab45):
 K1 No market-derived values in the source (v3: no commitment either). C7 compares the
    SCL-003 evaluation computed from independent measurements with the same evaluation
    computed from the observer's displayed values. SCL-003-V had already reproduced GPT's
    reported figures from those displayed values. Output is split into public and
    private (--detail).
 K2 The exchange-time imbalance variant is computed only on display rows (v1 was
    quadratic over all derived rows).
 K3 Display rows are matched to derived rows by full content, not by timestamp alone.
    Duplicate receipt timestamps no longer break matching.
 K4 Records FD-SCL-003C1: dF(t) = flow_60s(t) - flow_60s(t-10s). This is a
    post-assessment clarification for future replication, not preregistration.
    The thresholds are unchanged.
 K5 Refuses to run on Python other than 3.12.
 K6 Complete-window rule: the 60 s imbalance is undefined until 60 s of receipt time
    have passed since the first market_trades message (v1 used incomplete windows,
    which would have altered the evaluation; found by the synthetic tests).
"""
import bisect, hashlib, json, statistics, sys
from datetime import datetime
from decimal import Decimal as D, getcontext

getcontext().prec = 40
PRODUCT = "BTC-USD"
TOL_EQ = D("1e-18")
LOOK, REACT, HOLD, SAMPLE_TOL = 10, 3, 60, 2.0
# Frozen SCL-003 thresholds (unchanged)
TH_DEC, TH_FPREV, TH_DF = D("-0.10"), D("-0.40"), D("0.15")
DELTA_F = "flow_60s(t) - flow_60s(t-10s); FD-SCL-003C1 adopted for future replication only; not preregistered"
# Verifier admission thresholds fixed before any real run (verifier's choice, not founder policy)
MIN_SIDE_AGREE, MAX_UNCLASSIFIED, MIN_TICKER_BOOK = D("0.95"), D("0.10"), D("0.90")
MAX_NEG_LATENCY, MAX_P99_LATENCY = -0.5, 2.0

def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def jsonl(path, need):
    head = open(path, "rb").read(2)
    enc = "utf-16" if head in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    out = []
    with open(path, encoding=enc) as f:
        for line in f:
            line = line.strip()
            if line.startswith("{"):
                r = json.loads(line)
                if need in r: out.append(r)
    return out

class Book:
    def __init__(self): self.side = {"bid": {}, "offer": {}}; self.bb = self.ba = None
    def apply(self, side, px, qty):
        lv = self.side[side]
        if qty == 0: lv.pop(px, None)
        else: lv[px] = qty
        if side == "bid":
            if qty and (self.bb is None or px > self.bb): self.bb = px
            elif not qty and px == self.bb: self.bb = max(lv) if lv else None
        else:
            if qty and (self.ba is None or px < self.ba): self.ba = px
            elif not qty and px == self.ba: self.ba = min(lv) if lv else None

def run(raw_p, der_p, disp_p):
    pub = {"verifier": "SCL-003C2-V v3", "delta_F": DELTA_F,
           "files": {"raw_sha256": sha256(raw_p), "derived_sha256": sha256(der_p), "display_sha256": sha256(disp_p)}}
    priv = {}
    raw = jsonl(raw_p, "kind"); der = jsonl(der_p, "received"); disp = jsonl(disp_p, "received")
    t_recv = [ts(r["received"]) for r in raw]
    aligned = len(raw) == len(der) and all(a["received"] == b["received"] for a, b in zip(raw, der))
    monotone = all(b >= a for a, b in zip(t_recv, t_recv[1:]))

    book, seqs, lat, tick = Book(), [], [], [0, 0]
    tl_t, tl_q, trades, seen, tickers, state = [], [], [], set(), [], []
    crossed = dup = 0
    for k, r in enumerate(raw):
        now = t_recv[k]
        if r["kind"] == "frame":
            m = json.loads(r["raw"]); ch = m.get("channel")
            seqs.append(m.get("sequence_num"))
            if "timestamp" in m: lat.append(now - ts(m["timestamp"]))
            for ev in m.get("events", []):
                if ch == "l2_data" and ev.get("product_id") == PRODUCT:
                    if ev.get("type") == "snapshot": book = Book()
                    for u in ev.get("updates", []):
                        book.apply(u["side"], D(u["price_level"]), D(u["new_quantity"]))
                        tl_t.append(ts(u.get("event_time") or m["timestamp"])); tl_q.append((book.bb, book.ba))
                    if book.bb is not None and book.ba is not None and book.bb >= book.ba: crossed += 1
                elif ch == "market_trades":
                    for tr in ev.get("trades", []):
                        if tr.get("product_id") != PRODUCT: continue
                        if tr["trade_id"] in seen: dup += 1; continue
                        seen.add(tr["trade_id"])
                        if ev.get("type") == "update":
                            trades.append((now, ts(tr["time"]), D(tr["price"]), D(tr["size"]), tr["side"]))
                elif ch == "ticker":
                    for tk in ev.get("tickers", []):
                        if tk.get("product_id") != PRODUCT: continue
                        tickers.append((now, D(tk["price"])))
                        if tk.get("best_bid") and tk.get("best_ask"):
                            q = (D(tk["best_bid"]), D(tk["best_ask"]))
                            ok = q == (book.bb, book.ba)
                            if not ok and tl_t:
                                j = bisect.bisect_right(tl_t, ts(m["timestamp"])) - 1
                                ok = j >= 0 and tl_q[j] == q
                            tick[0] += ok; tick[1] += 1
        state.append((book.bb, book.ba))
    s = [q for q in seqs if q is not None]
    gaps = sum(1 for a, b in zip(s, s[1:]) if b != a + 1)
    ls = sorted(lat); p99 = ls[int(0.99 * (len(ls) - 1))] if ls else None

    # Aggressor side: maker-side inversion (documented) vs quote rule on pre-trade book (exchange time)
    agree = disagree = unclass = D(0)
    for _, et, px, sz, side in trades:
        j = bisect.bisect_left(tl_t, et) - 1
        inv = "buy" if side == "SELL" else "sell"; q = None
        if j >= 0 and None not in tl_q[j]:
            b, a = tl_q[j]
            if px >= a: q = "buy"
            elif px <= b: q = "sell"
            else:
                mid = (a + b) / 2; q = "buy" if px > mid else "sell" if px < mid else None
        if q is None: unclass += sz
        elif q == inv: agree += sz
        else: disagree += sz
    tot = agree + disagree + unclass
    agree_sh = agree / (agree + disagree) if agree + disagree else None
    uncl_sh = unclass / tot if tot else None

    tr_start = next((t_recv[k] for k, r in enumerate(raw) if r["kind"] == "frame"
                     and json.loads(r["raw"]).get("channel") == "market_trades"), None)
    tr_t = [x[0] for x in trades]; tr_e = sorted(trades, key=lambda x: x[1]); tr_et = [x[1] for x in tr_e]
    tk_t = [x[0] for x in tickers]
    def flow(t, exch=False):
        if tr_start is None or t - tr_start < 60: return None   # K6 complete window only
        sel = tr_e[bisect.bisect_right(tr_et, t - 60):bisect.bisect_right(tr_et, t)] if exch else \
              trades[bisect.bisect_right(tr_t, t - 60):bisect.bisect_right(tr_t, t)]
        buy = sum((x[3] for x in sel if x[4] == "SELL"), D(0)); sell = sum((x[3] for x in sel if x[4] == "BUY"), D(0))
        return (buy - sell) / (buy + sell) if buy + sell else None
    def move(t, w=60):
        i = bisect.bisect_right(tk_t, t) - 1; j = bisect.bisect_right(tk_t, t - w) - 1
        return 100 * (tickers[i][1] / tickers[j][1] - 1) if i >= 0 and j >= 0 else None

    M = {k: [0, 0] for k in ("bid", "ask", "flow_60s", "move_60s_pct")}; obs_null = 0
    for k, d in enumerate(der if aligned else []):
        if d.get("status"): continue
        t = t_recv[k]
        for key, v in (("bid", state[k][0]), ("ask", state[k][1]), ("flow_60s", flow(t)), ("move_60s_pct", move(t))):
            o = d.get(key)
            if o is None: obs_null += v is not None; continue
            M[key][1] += 1; M[key][0] += v is not None and abs(v - D(o)) <= TOL_EQ

    # K3: display rows -> derived rows by full content
    by_recv = {}
    for k, d in enumerate(der): by_recv.setdefault(d["received"], []).append(k)
    rows, orows, unmatched, ambiguous, exch_diff = [], [], 0, 0, []
    num = lambda v: D(v) if v is not None else None
    for d in disp:
        ks = [k for k in by_recv.get(d["received"], []) if der[k] == d]
        if not ks: unmatched += 1; continue
        ambiguous += len(ks) > 1
        if d.get("status"): continue
        k = ks[-1]; t = t_recv[k]
        rows.append(dict(t=t, bid=state[k][0], ask=state[k][1], F=flow(t), mv=move(t)))
        orows.append(dict(t=t, bid=num(d.get("bid")), ask=num(d.get("ask")), F=num(d.get("flow_60s")),
                          mv=num(d.get("move_60s_pct"))))
        if d.get("flow_60s") is not None:
            fe = flow(t, True)
            if fe is not None: exch_diff.append(abs(fe - D(d["flow_60s"])))
    def evaluate(rows):
        T = [x["t"] for x in rows]
        def before(t):
            i = bisect.bisect_right(T, t) - 1; return rows[i] if i >= 0 and t - T[i] <= SAMPLE_TOL else None
        def after(t):
            i = bisect.bisect_left(T, t); return rows[i] if i < len(T) and T[i] - t <= SAMPLE_TOL else None
        c = dict(dec=0, Fprev=0, dF=0, up=0, all4=0, armB=0); Rs = []; maxdF = None
        for r in rows:
            if r["F"] is None or r["mv"] is None or None in (r["bid"], r["ask"]): continue
            p = before(r["t"] - LOOK)
            if p is None or p["F"] is None or None in (p["bid"], p["ask"]): continue
            e = after(r["t"] + REACT); x = after(e["t"] + HOLD) if e else None
            if x is None: continue
            dF = r["F"] - p["F"]  # FD-SCL-003C1
            dec, Fp, dok = r["mv"] <= TH_DEC, p["F"] <= TH_FPREV, dF >= TH_DF
            up = (r["bid"] + r["ask"]) > (p["bid"] + p["ask"])
            maxdF = dF if maxdF is None else max(maxdF, dF)
            c["dec"] += dec; c["Fprev"] += Fp; c["dF"] += dok; c["up"] += up
            c["all4"] += dec and Fp and dok and up; c["armB"] += dec and up
            Rs.append(x["bid"] / e["ask"] - 1)
        mean = f"{100 * sum(Rs) / len(Rs):.5f}" if Rs else "none"
        canon = (f"display={len(disp)};valid={len(rows)};evaluable={len(Rs)};dec={c['dec']};Fprev={c['Fprev']};dF={c['dF']};up={c['up']};"
                 f"all4={c['all4']};armB={c['armB']};wins={sum(v > 0 for v in Rs)};mean_gross_pct={mean}")
        return canon, maxdF

    canon, maxdF = evaluate(rows)
    ocanon, _ = evaluate(orows)

    crit = {
        "C1_integrity": aligned and monotone and gaps == 0 and dup == 0 and crossed == 0,
        "C2_timestamps": bool(ls) and ls[0] >= MAX_NEG_LATENCY and p99 <= MAX_P99_LATENCY,
        "C3_book": all(a == n > 0 for a, n in (M["bid"], M["ask"])) and tick[1] > 0
                   and D(tick[0]) / tick[1] >= MIN_TICKER_BOOK,
        "C4_side": agree_sh is not None and agree_sh >= MIN_SIDE_AGREE and uncl_sh <= MAX_UNCLASSIFIED,
        "C5_flow": M["flow_60s"][0] == M["flow_60s"][1] > 0,
        "C6_move": M["move_60s_pct"][0] == M["move_60s_pct"][1] > 0,
        "C7_evaluation": unmatched == 0 and bool(rows) and canon == ocanon,
    }
    pub.update(
        integrity={"raw_records": len(raw), "derived_rows": len(der), "aligned": aligned, "receipt_monotone": monotone,
                   "sequence_gaps": gaps, "duplicate_trade_ids": dup, "crossed_book_events": crossed},
        row_matches={k: f"{a}/{n}" for k, (a, n) in M.items()},
        display={"rows": len(disp), "unmatched": unmatched, "ambiguous_timestamp": ambiguous},
        side_inverted_convention_suspected=agree_sh is not None and agree_sh <= D("0.05"),
        evaluation_sha256={"independent": hashlib.sha256(canon.encode()).hexdigest(),
                           "observer_values": hashlib.sha256(ocanon.encode()).hexdigest()},
        criteria=crit, disposition="PASS" if all(crit.values()) else "HOLD")
    priv.update(
        latency_s={"min": round(ls[0], 3), "median": round(statistics.median(ls), 3), "p99": round(p99, 3),
                   "max": round(ls[-1], 3)} if ls else None,
        ticker_book_match=f"{tick[0]}/{tick[1]}", trades=len(trades),
        side_agree_share=str(agree_sh), side_unclassified_share=str(uncl_sh),
        observer_null_where_independent_defined=obs_null,
        flow_exchange_time_variant_max_abs_diff=str(max(exch_diff)) if exch_diff else None,
        evaluation_canonical=canon, evaluation_canonical_observer_values=ocanon, max_dF=str(maxdF))
    return pub, priv

def main(argv):
    if sys.version_info[:2] != (3, 12): sys.exit("Python 3.12 required")
    detail = "--detail" in argv; argv = [a for a in argv if a != "--detail"]
    if len(argv) != 3: sys.exit(__doc__)
    pub, priv = run(*argv)
    print(json.dumps(pub, indent=2))
    if detail:
        print("--- PRIVATE DETAIL: market-derived, do not publish ---")
        print(json.dumps(priv, indent=2))

if __name__ == "__main__":
    main(sys.argv[1:])
