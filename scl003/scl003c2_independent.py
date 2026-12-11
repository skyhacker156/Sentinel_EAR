"""SCL-003C3-V independent raw-message recomputation, v4 (founder-local, offline).

Recomputes MOB-001 measurements for the SCL-003 recording from Coinbase's documented
message schema. It does not import or call mob001/observer.py. Python 3.12, standard
library only, no network, writes nothing.

ALL OUTPUT IS LOCAL ONLY pending a data-rights review: do not publish it, row-match
counts included. Default output carries no prices, sizes, returns or evaluation hashes.
--detail adds private aggregates for the founder.

SCOPE (V2): measures bid, ask, flow_60s and move_60s_pct only. spread, depth_imbalance
and move_300s_pct are NOT verified. C7 compares SCL-003 evaluation summaries computed
by one shared evaluator on independent versus observer values. It does not
independently verify the evaluator, and it does not establish tape identity beyond the
founder-local binding (C0).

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
 V1 (v4) Exchange-time order of book states is checked, not manufactured. If l2
    event times are not monotone, the quote rule and ticker fallback are not used:
    C4 becomes INCONCLUSIVE (not PASS) and the ticker check compares receipt state only.
 V3 (v4) C0 binds the recording: its first and terminal receipt seconds must equal
    the SCL-003 capture window, the last record must be a terminal event, and receipt
    times must be monotone. The display must equal an exact reconstruction under the
    capture's display rule (a row is printed when its receipt second or status changes):
    complete, in order, nothing extra. Observer null where an independent value exists
    is now a failure (C5/C6), not just informational.
 V4 (v4) Quote-rule disagreement is a diagnostic. It does not establish that the side
    convention is inverted, and it is reported without a defect inference.
 P1 (v4) Evaluation hashes removed from all output; only equality is reported.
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
# SCL-003 capture window (public metadata from the dispatch): first and terminal receipt seconds, UTC
CAPTURE_WINDOW = ("2026-12-11T02:46:53", "2026-12-11T02:52:19")
TERMINAL_KINDS = {"timeout", "bounded stop"}
MEASURED = ["bid", "ask", "flow_60s", "move_60s_pct"]
NOT_MEASURED = ["spread", "depth_imbalance", "move_300s_pct"]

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

def run(raw_p, der_p, disp_p, window=CAPTURE_WINDOW):
    pub = {"verifier": "SCL-003C3-V v4", "output": "LOCAL ONLY pending data-rights review",
           "delta_F": DELTA_F, "measured_fields": MEASURED, "not_measured": NOT_MEASURED,
           "files": {"raw_sha256": sha256(raw_p), "derived_sha256": sha256(der_p), "display_sha256": sha256(disp_p)}}
    priv = {}
    raw = jsonl(raw_p, "kind"); der = jsonl(der_p, "received"); disp = jsonl(disp_p, "received")
    t_recv = [ts(r["received"]) for r in raw]
    aligned = len(raw) == len(der) and all(a["received"] == b["received"] for a, b in zip(raw, der))
    monotone = all(b >= a for a, b in zip(t_recv, t_recv[1:]))

    book, seqs, lat, tick = Book(), [], [], [0, 0]
    tl_mono = [True]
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
                        et = ts(u.get("event_time") or m["timestamp"])
                        if tl_t and et < tl_t[-1]: tl_mono[0] = False   # V1: never sort to repair
                        tl_t.append(et); tl_q.append((book.bb, book.ba))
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
                            if not ok and tl_t and tl_mono[0]:
                                j = bisect.bisect_right(tl_t, ts(m["timestamp"])) - 1
                                ok = j >= 0 and tl_q[j] == q
                            tick[0] += ok; tick[1] += 1
        state.append((book.bb, book.ba))
    s = [q for q in seqs if q is not None]
    gaps = sum(1 for a, b in zip(s, s[1:]) if b != a + 1)
    ls = sorted(lat); p99 = ls[int(0.99 * (len(ls) - 1))] if ls else None

    # Aggressor side: maker-side inversion (documented) vs quote rule on pre-trade book (exchange time)
    agree = disagree = unclass = D(0)
    for _, et, px, sz, side in (trades if tl_mono[0] else []):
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

    M = {k: [0, 0] for k in MEASURED}; obs_null = {k: 0 for k in MEASURED}
    for k, d in enumerate(der if aligned else []):
        if d.get("status"): continue
        t = t_recv[k]
        for key, v in (("bid", state[k][0]), ("ask", state[k][1]), ("flow_60s", flow(t)), ("move_60s_pct", move(t))):
            o = d.get(key)
            if o is None: obs_null[key] += v is not None; continue
            M[key][1] += 1; M[key][0] += v is not None and abs(v - D(o)) <= TOL_EQ

    # V3: display must equal exact reconstruction under the capture's display rule
    expect_idx, last = [], None
    for k, d in enumerate(der):
        key = (d["received"][:19], tuple(d.get("status") or []))
        if key != last: expect_idx.append(k)
        last = key
    display_exact = len(disp) == len(expect_idx) and all(disp[i] == der[k] for i, k in enumerate(expect_idx))
    disp_recv = [ts(d["received"]) for d in disp]
    display_monotone = all(b2 >= a2 for a2, b2 in zip(disp_recv, disp_recv[1:]))
    rows, orows, exch_diff = [], [], []
    num = lambda v: D(v) if v is not None else None
    for k in (expect_idx if display_exact else []):
        d = der[k]
        if d.get("status"): continue
        t = t_recv[k]
        rows.append(dict(t=t, bid=state[k][0], ask=state[k][1], F=flow(t), mv=move(t)))
        orows.append(dict(t=t, bid=num(d.get("bid")), ask=num(d.get("ask")), F=num(d.get("flow_60s")),
                          mv=num(d.get("move_60s_pct"))))
        if d.get("flow_60s") is not None:
            fe = flow(t, True)
            if fe is not None: exch_diff.append(abs(fe - D(d["flow_60s"])))
    # C0: binding to the original recording
    first_sec = raw[0]["received"][:19] if raw else None
    last_sec = raw[-1]["received"][:19] if raw else None
    terminal = bool(raw) and raw[-1]["kind"] in TERMINAL_KINDS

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
        "C0_recording_binding": (first_sec, last_sec) == tuple(window) and terminal and monotone,
        "C1_integrity": aligned and monotone and gaps == 0 and dup == 0 and crossed == 0,
        "C2_timestamps": bool(ls) and ls[0] >= MAX_NEG_LATENCY and p99 <= MAX_P99_LATENCY,
        "C3_book": all(a == n > 0 for a, n in (M["bid"], M["ask"])) and obs_null["bid"] == obs_null["ask"] == 0
                   and tick[1] > 0
                   and D(tick[0]) / tick[1] >= MIN_TICKER_BOOK,
        "C4_side": ("INCONCLUSIVE" if not tl_mono[0] else
                    agree_sh is not None and agree_sh >= MIN_SIDE_AGREE and uncl_sh <= MAX_UNCLASSIFIED),
        "C5_flow": M["flow_60s"][0] == M["flow_60s"][1] > 0 and obs_null["flow_60s"] == 0,
        "C6_move": M["move_60s_pct"][0] == M["move_60s_pct"][1] > 0 and obs_null["move_60s_pct"] == 0,
        "C7_evaluation": display_exact and display_monotone and bool(rows) and canon == ocanon,
    }
    pub.update(
        integrity={"raw_records": len(raw), "derived_rows": len(der), "aligned": aligned, "receipt_monotone": monotone,
                   "sequence_gaps": gaps, "duplicate_trade_ids": dup, "crossed_book_events": crossed,
                   "l2_exchange_time_monotone": tl_mono[0], "terminal_event": terminal,
                   "window_match": (first_sec, last_sec) == tuple(window)},
        row_matches={k: f"{a}/{n}" for k, (a, n) in M.items()},
        observer_null_where_independent_defined=obs_null,
        display={"rows": len(disp), "expected_rows": len(expect_idx), "exact_reconstruction": display_exact,
                 "monotone": display_monotone},
        quote_rule_diagnostic=("not computed: exchange-time order unreliable" if not tl_mono[0] else
                               "majority disagreement with maker-side inversion (diagnostic only; does not establish inversion)"
                               if agree_sh is not None and agree_sh < D("0.5") else "majority agreement (diagnostic only)"),
        evaluation_equal=canon == ocanon,
        evaluation_note="shared evaluator; not independent verification of the evaluator or of tape identity",
        criteria=crit, disposition="PASS" if all(v is True for v in crit.values()) else "HOLD")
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
    window = CAPTURE_WINDOW
    if "--capture-window" in argv:   # synthetic tests only; real run must use the default
        i = argv.index("--capture-window"); window = (argv[i + 1], argv[i + 2]); del argv[i:i + 3]
    if len(argv) != 3: sys.exit(__doc__)
    pub, priv = run(*argv, window=window)
    print(json.dumps(pub, indent=2))
    if detail:
        print("--- PRIVATE DETAIL: market-derived, do not publish ---")
        print(json.dumps(priv, indent=2))

if __name__ == "__main__":
    main(sys.argv[1:])
