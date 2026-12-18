"""MARKET-007-I temporal price and liquidity reconstruction (retrospective exploratory; descriptive only).

Every quote is IEX top of book as received in the sealed archive (receipt time = exchange timestamp). It is NOT
the consolidated NBBO: spreads, quote ages and stale intervals describe IEX quoting behaviour, not consolidated
market liquidity, and no consolidated figure can be inferred from them.

Frozen quote rule (engine.Sym): an as-of quote is USABLE only if age <= 2 s, exchange time <= receipt + 2 s,
0 < bid < ask, and the symbol is not halted. A non-usable as-of quote is recorded with its state and is never
replaced by an older quote (no forward fill). Returns use USABLE quotes only.

Nothing here selects a delay, threshold or strategy. The entry/exit grid is fixed by the dispatch
(entries 30, 60 s; exits 330, 360 s); every cell is reported, none is ranked.
"""
import math
from datetime import datetime, timedelta, timezone

from .engine import FEES_CENTS, FRESH, NOTIONAL, S, at

LABEL = "IEX_TOP_OF_BOOK (not consolidated NBBO; retrospective exploratory)"
OFFSETS = (-300, 0, 5, 10, 15, 30, 45, 60, 90, 120, 300, 315, 330, 345, 360, 390, 420)
ENTRIES, EXITS = (30, 60), (330, 360)
PATH = (-300, 420)
MATCHED = (at(10, 30), at(15, 30))
DECISION_KEYS = ("score", "s_a", "dr", "m5_bp", "spread_bp", "n5", "bn", "bid", "ask", "rank", "budget_left", "open")
TOL_BP = 1.0e-4                                    # ledger outcomes are written to 4 decimals


def _r(x, k=4):
    return None if x is None else round(x, k) + 0.0


def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def local_from_epoch_us(t_us, et_date):
    d = datetime.strptime(et_date, "%Y-%m-%d").replace(tzinfo=timezone(timedelta(hours=-5)))
    return t_us - int(d.timestamp()) * S


# --- quote state ---------------------------------------------------------------------------------------
def quote_state(sym, x):
    qi = sym.quote_info(x)
    if qi is None:
        return {"state": "NO_QUOTE"}
    out = {"bid": qi["bid"], "ask": qi["ask"], "age_s": qi["age"] / S}
    if sym.halted_at(x):
        out["state"] = "HALTED"
    elif not qi["valid"]:
        out["state"] = "INVALID"
    elif qi["age"] > FRESH:
        out["state"] = "STALE"
    elif qi["exch"] > qi["receipt"] + FRESH:
        out["state"] = "SKEW"
    else:
        mid = (qi["bid"] + qi["ask"]) / 2.0
        out.update(state="USABLE", mid=mid, spread_bp=1e4 * (qi["ask"] - qi["bid"]) / mid)
    return out


def usable(q):
    return q is not None and q["state"] == "USABLE"


# --- per-event reconstruction ----------------------------------------------------------------------------
def grid_cell(qe, qx):
    if not (usable(qe) and usable(qx)):
        return {"status": "MISSING", "entry_state": qe["state"], "exit_state": qx["state"]}
    mid = 1e4 * (qx["mid"] / qe["mid"] - 1.0)
    touch = 1e4 * (qx["bid"] / qe["ask"] - 1.0)
    lm, le, lx = 1e4 * math.log(qx["mid"] / qe["mid"]), 1e4 * math.log(qe["ask"] / qe["mid"]), \
        1e4 * math.log(qx["mid"] / qx["bid"])
    return {"status": "USABLE", "mid_bp": mid, "abs_mid_bp": abs(mid), "long_touch_bp": touch,
            "long_touch_net_bp": {str(c): touch - 2 * c / 100.0 / NOTIONAL * 1e4 for c in FEES_CENTS},
            "log_mid_bp": lm, "log_entry_half_spread_bp": le, "log_exit_half_spread_bp": lx,
            "log_long_touch_bp": lm - le - lx,
            "spread_entry_bp": qe["spread_bp"], "spread_exit_bp": qx["spread_bp"],
            "spread_change_bp": qx["spread_bp"] - qe["spread_bp"]}


def decompose(grid, key):
    """Symmetric fixed-entry / fixed-exit decomposition of R(60,360) - R(30,330); exact (entry + exit = total)."""
    c = {k: grid[k] for k in ("30-330", "30-360", "60-330", "60-360")}
    if any(v["status"] != "USABLE" for v in c.values()):
        return None
    g = {k: v[key] for k, v in c.items()}
    entry = 0.5 * ((g["60-330"] - g["30-330"]) + (g["60-360"] - g["30-360"]))
    exit_ = 0.5 * ((g["30-360"] - g["30-330"]) + (g["60-360"] - g["60-330"]))
    return {"total": g["60-360"] - g["30-330"], "entry_effect": entry, "exit_effect": exit_}


def reconstruct(syms, ev, keep_path=False):
    """ev: {policy, observer, seq, leg, symbol, p, decision}. Returns the event record and optionally its path."""
    sym, p = syms[ev["symbol"]], ev["p"]
    path = {o: quote_state(sym, p + o * S) for o in range(PATH[0], PATH[1] + 1)}
    q = {o: path[o] for o in OFFSETS}
    q0 = q[0]
    grid = {"%d-%d" % (e, x): grid_cell(q[e], q[x]) for e in ENTRIES for x in EXITS}
    exc = {}
    for e in ENTRIES:
        for x in EXITS:
            k = "%d-%d" % (e, x)
            if not usable(q[e]):
                exc[k] = {"status": "ENTRY_NOT_USABLE"}
                continue
            seg = [path[o] for o in range(e + 1, x + 1)]
            mv = [1e4 * (s["mid"] / q[e]["mid"] - 1.0) for s in seg if usable(s)]
            exc[k] = {"status": "USABLE" if mv else "NO_USABLE_SECONDS", "seconds": len(seg),
                      "usable_seconds": len(mv),
                      "favorable_bp": max(mv) if mv else None, "adverse_bp": min(mv) if mv else None}
    post = [path[o] for o in range(1, PATH[1] + 1)]
    states = {}
    for s in path.values():
        states[s["state"]] = states.get(s["state"], 0) + 1
    run = best = 0
    for o in range(1, PATH[1] + 1):
        run = 0 if usable(path[o]) else run + 1
        best = max(best, run)
    sp_post = [s["spread_bp"] for s in post if usable(s)]
    rec = {
        "policy": ev["policy"], "observer": ev["observer"], "seq": ev["seq"], "leg": ev["leg"],
        "symbol": ev["symbol"], "p": p, "time": ev["time"], "matched": MATCHED[0] <= p < MATCHED[1],
        "session_hour": (p - at(9, 30)) // (3600 * S), "min_since_renewal": ((p - at(9, 30)) % (3600 * S)) / (60.0 * S),
        # observable at or before the decision second p
        "decision_time": {"ledger_features": ev.get("decision", {}),
                          "quote_minus300": q[-300], "quote_0": q0},
        # information that exists only after p (outcome side)
        "retrospective": {
            "quotes": {str(o): q[o] for o in OFFSETS if o > 0},
            "mid_change_from_0_bp": {str(o): (1e4 * (q[o]["mid"] / q0["mid"] - 1.0)
                                              if usable(q[o]) and usable(q0) else None) for o in OFFSETS if o > 0},
            "spread_change_from_0_bp": {str(o): (q[o]["spread_bp"] - q0["spread_bp"]
                                                 if usable(q[o]) and usable(q0) else None) for o in OFFSETS if o > 0},
            "grid": grid,
            "decomposition_mid": decompose(grid, "mid_bp"),
            "decomposition_long_touch": decompose(grid, "long_touch_bp"),
            "excursions": exc,
            "path": {"state_counts": states, "post_usable_share": sum(1 for s in post if usable(s)) / len(post),
                     "longest_unusable_run_post_s": best,
                     "spread_post_min_bp": min(sp_post) if sp_post else None,
                     "spread_post_max_bp": max(sp_post) if sp_post else None,
                     "max_spread_expansion_from_0_bp": (max(sp_post) - q0["spread_bp"]) if sp_post and usable(q0) else None,
                     "max_spread_contraction_from_0_bp": (q0["spread_bp"] - min(sp_post)) if sp_post and usable(q0) else None},
            "ledger_outcome": ev.get("ledger_outcome", {}),
        },
    }
    rec["consistency"] = consistency(rec)
    pth = None
    if keep_path:
        pth = [[o, s["state"], s.get("bid"), s.get("ask"), s.get("age_s")] for o, s in sorted(path.items())]
    return rec, pth


def consistency(rec):
    """Reconstructed frozen-window midpoint return must equal the ledger's signed outcome where it RESOLVED."""
    out = {"checked": 0, "mismatch": 0, "ledger_excluded": 0, "details": []}
    for ell, key in (("30", "30-330"), ("60", "60-360")):
        lo = rec["retrospective"]["ledger_outcome"].get(ell)
        if lo is None:
            continue
        g = rec["retrospective"]["grid"][key]
        if lo["status"] == "RESOLVED":
            out["checked"] += 1
            if g["status"] != "USABLE" or abs(round(g["mid_bp"], 4) - float(lo["signed_bp"])) > TOL_BP:
                out["mismatch"] += 1
                out["details"].append({"ell": ell, "ledger": lo, "reconstructed": g.get("mid_bp")})
        elif g["status"] == "USABLE":
            out["ledger_excluded"] += 1                   # quotes usable but frozen outcome excluded (halt, gap...)
    return out


# --- aggregation --------------------------------------------------------------------------------------
def unique_instrument_time(recs):
    seen, out = set(), []
    for r in sorted(recs, key=lambda r: r["seq"]):
        k = (r["symbol"], r["p"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def _vals(recs, f):
    out = []
    for r in recs:
        v = f(r)
        if v is not None:
            out.append((r, v))
    return out


def sensitivity(pairs):
    """Leave-one-event-out, leave-one-symbol-out and drop-largest-k (k = 1..3) for a list of (rec, value)."""
    if not pairs:
        return None
    vals = [v for _, v in pairs]
    n, tot = len(vals), sum(vals)
    loo = [((tot - v) / (n - 1) if n > 1 else None, r) for r, v in pairs]
    loo_v = [x for x in loo if x[0] is not None]
    srt = sorted(vals, reverse=True)
    syms = sorted({r["symbol"] for r, _ in pairs})
    loso = {}
    for s in syms:
        keep = [v for r, v in pairs if r["symbol"] != s]
        loso[s] = {"n": len(keep), "mean": _r(_mean(keep))}
    top = sorted(pairs, key=lambda x: -x[1])[:3]
    return {"n": n, "mean": _r(tot / n),
            "loo_min": _r(min(loo_v, key=lambda x: x[0])[0]) if loo_v else None,
            "loo_min_event": _ident(min(loo_v, key=lambda x: x[0])[1]) if loo_v else None,
            "loo_max": _r(max(loo_v, key=lambda x: x[0])[0]) if loo_v else None,
            "loo_max_event": _ident(max(loo_v, key=lambda x: x[0])[1]) if loo_v else None,
            "drop_largest_k": {str(k): _r(_mean(srt[k:])) for k in (1, 2, 3) if n > k},
            "largest_events": [dict(_ident(r), value=_r(v)) for r, v in top],
            "top3_share_of_sum": _r(sum(v for _, v in top) / tot) if tot else None,
            "leave_one_symbol_out": loso}


def _ident(r):
    return {"policy": r["policy"], "observer": r["observer"], "seq": r["seq"], "symbol": r["symbol"],
            "time": r["time"]}


def _missing_counts(recs, f):
    c = {}
    for r in recs:
        s = f(r)
        c[s] = c.get(s, 0) + 1
    return c


def aggregate(recs):
    out = {"n_events": len(recs), "label": LABEL}
    rq = lambda r: r["retrospective"]
    out["offset_state_counts"] = {
        str(o): _missing_counts(recs, (lambda r, o=o: (r["decision_time"]["quote_minus300"] if o == -300 else
                                                       r["decision_time"]["quote_0"] if o == 0 else
                                                       rq(r)["quotes"][str(o)])["state"])) for o in OFFSETS}
    out["mean_mid_change_from_0_bp"] = {str(o): _r(_mean([rq(r)["mid_change_from_0_bp"][str(o)] for r in recs]))
                                        for o in OFFSETS if o > 0}
    out["mean_abs_mid_change_from_0_bp"] = {
        str(o): _r(_mean([abs(v) for v in (rq(r)["mid_change_from_0_bp"][str(o)] for r in recs) if v is not None]))
        for o in OFFSETS if o > 0}
    out["mean_spread_change_from_0_bp"] = {str(o): _r(_mean([rq(r)["spread_change_from_0_bp"][str(o)] for r in recs]))
                                           for o in OFFSETS if o > 0}
    g = {}
    for e in ENTRIES:
        for x in EXITS:
            k = "%d-%d" % (e, x)
            cells = [rq(r)["grid"][k] for r in recs]
            ok = [c for c in cells if c["status"] == "USABLE"]
            g[k] = {"n_usable": len(ok), "n_missing": len(cells) - len(ok),
                    "missing_states": _missing_counts([c for c in cells if c["status"] != "USABLE"],
                                                      lambda c: c["entry_state"] + "/" + c["exit_state"])}
            for f in ("mid_bp", "abs_mid_bp", "long_touch_bp", "log_mid_bp", "log_entry_half_spread_bp",
                      "log_exit_half_spread_bp", "log_long_touch_bp", "spread_entry_bp", "spread_exit_bp",
                      "spread_change_bp"):
                g[k]["mean_" + f] = _r(_mean([c[f] for c in ok]))
            for c_ in FEES_CENTS:
                g[k]["mean_long_touch_net_%dc_bp" % c_] = _r(_mean([c["long_touch_net_bp"][str(c_)] for c in ok]))
            g[k]["sensitivity_long_touch"] = sensitivity(
                _vals(recs, lambda r, k=k: rq(r)["grid"][k].get("long_touch_bp")))
            g[k]["sensitivity_mid"] = sensitivity(_vals(recs, lambda r, k=k: rq(r)["grid"][k].get("mid_bp")))
    out["grid"] = g
    for name in ("decomposition_mid", "decomposition_long_touch"):
        d = [rq(r)[name] for r in recs if rq(r)[name] is not None]
        tot, en, ex = _mean([x["total"] for x in d]), _mean([x["entry_effect"] for x in d]), \
            _mean([x["exit_effect"] for x in d])
        out[name] = {"n_complete": len(d), "mean_total_bp": _r(tot), "mean_entry_effect_bp": _r(en),
                     "mean_exit_effect_bp": _r(ex),
                     "exit_share_of_total": _r(ex / tot) if tot else None,
                     "sensitivity_total": sensitivity(_vals(recs, lambda r, n=name: (rq(r)[n] or {}).get("total")))}
    exc = {}
    for k in rq(recs[0])["excursions"] if recs else ():
        cs = [rq(r)["excursions"][k] for r in recs]
        ok = [c for c in cs if c["status"] == "USABLE"]
        exc[k] = {"n_usable": len(ok), "mean_favorable_bp": _r(_mean([c["favorable_bp"] for c in ok])),
                  "mean_adverse_bp": _r(_mean([c["adverse_bp"] for c in ok])),
                  "mean_usable_second_share": _r(_mean([c["usable_seconds"] / c["seconds"] for c in ok]))}
    out["excursions"] = exc
    pa = [rq(r)["path"] for r in recs]
    out["quote_state_path"] = {
        "mean_post_usable_share": _r(_mean([x["post_usable_share"] for x in pa])),
        "mean_longest_unusable_run_post_s": _r(_mean([x["longest_unusable_run_post_s"] for x in pa])),
        "max_longest_unusable_run_post_s": max([x["longest_unusable_run_post_s"] for x in pa]) if pa else None,
        "mean_max_spread_expansion_from_0_bp": _r(_mean([x["max_spread_expansion_from_0_bp"] for x in pa])),
        "mean_max_spread_contraction_from_0_bp": _r(_mean([x["max_spread_contraction_from_0_bp"] for x in pa]))}
    conc = {"by_session_hour": {}, "by_minutes_since_renewal": {}, "by_symbol": {}}
    for r in recs:
        h = str(r["session_hour"])
        conc["by_session_hour"][h] = conc["by_session_hour"].get(h, 0) + 1
        b = "0-5" if r["min_since_renewal"] < 5 else "5-30" if r["min_since_renewal"] < 30 else "30-60"
        conc["by_minutes_since_renewal"][b] = conc["by_minutes_since_renewal"].get(b, 0) + 1
        conc["by_symbol"][r["symbol"]] = conc["by_symbol"].get(r["symbol"], 0) + 1
    out["temporal_concentration"] = conc
    return out


def summarize(recs):
    """policy x window x leg x weighting. Observer-weighted counts every alert; unique counts each instrument-time
    once."""
    out = {}
    for pol in sorted({r["policy"] for r in recs}):
        for win in ("matched_1030_1530", "full_session"):
            for leg in ("selected", "placebo"):
                base = [r for r in recs if r["policy"] == pol and r["leg"] == leg
                        and (win == "full_session" or r["matched"])]
                for wname, sub in (("observer_weighted", base), ("unique_instrument_time", unique_instrument_time(base))):
                    out.setdefault(pol, {}).setdefault(win, {}).setdefault(leg, {})[wname] = aggregate(sub)
                obs = {}
                for o in sorted({r["observer"] for r in base}):
                    obs[o] = aggregate([r for r in base if r["observer"] == o])
                out[pol][win][leg]["by_observer"] = obs
    return out
