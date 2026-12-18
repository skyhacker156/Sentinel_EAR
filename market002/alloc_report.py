"""MARKET-005-I analysis of allocation policies A-D (retrospective exploratory; descriptive by default).

Interpretation rules (MARKET-005-I mandatory corrections):
  * Full-session diagnostics are kept; the primary policy comparison is the matched-budget window
    [10:30, 15:30) ET (five complete session-hours: 30 slots per observer in A, B and C).
  * Realized utilization is reported separately from outcome contrasts.
  * Where the selected/placebo missingness gap exceeds 5 percentage points the cell is DESCRIPTIVE_ONLY.
  * Percentile fills are a sensitivity display, NOT mathematical bounds (M has no finite upper bound).
  * Composition is controlled on both legs; unsupported symbols and symbol combinations are listed.
  * Same-symbol temporal controls report unavailable matches; nothing is substituted.
  * Spread restrictions 2, 5, 10, 20 and 50 bp are retrospective diagnostics only.
"""
import hashlib
import math

from .alloc import HOUR, MATCHED, blocks, decision_window, slots
from .engine import ARMS, ELLS, H, KAPPA, S, q60
from .ledger import placebo_index

CLASSIFICATION = "RETROSPECTIVE_EXPLORATORY"
MISSING_TOL_PP = 5.0
SPREAD_CUTOFFS_BP = (2, 5, 10, 20, 50)
LEAVE_OUT = ((), ("TSLA",), ("NVDA",), ("NVDA", "TSLA"))
RENEWAL_BINS_MIN = ((0, 5), (5, 30), (30, 60))
PSYM_EXCLUDE = 300 * S
MIN_CLUSTERS = 20
FILL_NOTE = ("percentile-fill sensitivity (per-symbol P5/P95 of observed M); NOT mathematical bounds: "
             "M is unbounded above, so no finite worst case exists")


def _mean(v):
    return sum(v) / len(v) if v else None


def _r(x, k=4):
    return None if x is None else round(x, k) + 0.0          # no negative zero


def _pct(v, q):
    """Nearest-rank percentile."""
    v = sorted(v)
    return v[max(0, math.ceil(q * len(v)) - 1)] if v else None


def _h(*parts):
    return int.from_bytes(hashlib.sha256("|".join(str(x) for x in parts).encode("utf-8")).digest()[:8], "big")


def windows(fx):
    lo, hi = decision_window(fx)
    return {"full_session": (lo, hi + S), "matched_1030_1530": MATCHED}


# --- extraction ---------------------------------------------------------------------------------------
def extract(rp, policy, psym=True, pool_outcomes=False):
    """Per-alert rows with both legs' outcomes, decision spreads, and (optionally) the same-symbol control
    and the outcomes of every symbol in the frozen placebo pool (for placebo reseeds)."""
    fx = rp.fx
    lo, hi = decision_window(fx)
    alerted = {}
    for a in rp.alerts.values():
        alerted.setdefault(a["p"], set()).add(a["symbol"])
    rows = []
    for seq in sorted(rp.alerts):
        a = rp.alerts[seq]
        p, sel, plc = a["p"], a["symbol"], a["placebo"]
        due = all(p + ell + H + KAPPA <= fx.end for ell in ELLS)
        row = {"seq": seq, "arm": a["arm"], "p": p, "sel": sel, "plc": plc,
               "hour": (p - fx.session_start) // HOUR,
               "min_since_renewal": ((p - fx.session_start) % HOUR) / (60.0 * S),
               "sel_spread": rp.score_log[(p, sel)]["spread"],
               "plc_spread": rp.score_log[(p, plc)]["spread"] if plc else None,
               "due": due, "M_sel": {}, "M_plc": {}, "st_sel": {}, "st_plc": {}, "SA_sel": {}, "SA_plc": {}}
        for ell in ELLS:
            o = a.get("outcomes", {}).get(ell)
            po = a.get("placebo_outcomes", {}).get(ell)
            row["M_sel"][ell] = o["M"] if o else None
            row["st_sel"][ell] = o["status"] if o else "NOT_DUE"
            row["SA_sel"][ell] = o["SA"] if o else None
            row["M_plc"][ell] = po["M"] if po else None
            row["st_plc"][ell] = (po["status"] if po else "NOT_DUE") if plc else "NO_PLACEBO"
            row["SA_plc"][ell] = po["SA"] if po else None
        if psym and due:
            row["psym"] = _psym(rp, policy, a, seq, lo, hi)
        if pool_outcomes and due and plc:
            pool = sorted(x for x in rp.syms if rp.score_log[(p, x)]["eligible"] and x not in alerted[p])
            row["pool"] = pool
            row["pool_M"] = {ell: {x: rp.outcome(x, p, q60(rp.syms[x], p), ell)["M"] for x in pool} for ell in ELLS}
            row["posthoc_match"] = all(row["pool_M"][ell][plc] == row["M_plc"][ell] for ell in ELLS)
        rows.append(row)
    return rows


def _psym(rp, policy, a, seq, lo, hi):
    """Same symbol, one calendar second in the same session-hour within the decision window, excluding
    |t - p| <= 300 s. Unavailable matches are reported, never substituted."""
    fx, p, n = rp.fx, a["p"], a["symbol"]
    k = (p - fx.session_start) // HOUR
    a0, b0 = max(fx.session_start + k * HOUR, lo), min(fx.session_start + (k + 1) * HOUR - S, hi)
    cand = [t for t in range(a0, b0 + S, S) if abs(t - p) > PSYM_EXCLUDE]
    if not cand:
        return {"status": "UNAVAILABLE", "reason": "no_calendar_seconds"}
    t = cand[_h(fx.et_date, fx.header_seed, "PSYM", policy, a["arm"], seq) % len(cand)]
    sc = rp.score_log.get((t, n))
    if sc is None or not sc["eligible"]:
        return {"status": "UNAVAILABLE", "reason": "ineligible_at_draw", "t": t}
    if any(t + ell + H + KAPPA > fx.end for ell in ELLS):
        return {"status": "UNAVAILABLE", "reason": "outcome_not_due", "t": t}
    out = {"status": "AVAILABLE", "t": t, "spread": sc["spread"], "M": {}, "st": {}}
    for ell in ELLS:
        o = rp.outcome(n, t, q60(rp.syms[n], t), ell)
        out["M"][ell], out["st"][ell] = o["M"], o["status"]
    return out


# --- contrasts ----------------------------------------------------------------------------------------
def missingness(rows, ell):
    n = len(rows)
    sel_miss = sum(1 for r in rows if r["M_sel"][ell] is None)
    no_plc = sum(1 for r in rows if r["plc"] is None)
    plc_miss = sum(1 for r in rows if r["M_plc"][ell] is None)          # includes alerts with no placebo
    causes_sel, causes_plc = {}, {}
    for r in rows:
        if r["M_sel"][ell] is None:
            causes_sel[r["st_sel"][ell]] = causes_sel.get(r["st_sel"][ell], 0) + 1
        if r["M_plc"][ell] is None:
            causes_plc[r["st_plc"][ell]] = causes_plc.get(r["st_plc"][ell], 0) + 1
    sr = 100.0 * sel_miss / n if n else None
    pr = 100.0 * plc_miss / n if n else None
    gap = None if n == 0 else abs(pr - sr)
    return {"n_alerts": n, "selected_missing": sel_miss, "placebo_missing": plc_miss, "no_placebo": no_plc,
            "selected_missing_pct": _r(sr, 2), "placebo_missing_pct": _r(pr, 2), "gap_pp": _r(gap, 2),
            "tolerance_pp": MISSING_TOL_PP, "within_tolerance": gap is not None and gap <= MISSING_TOL_PP,
            "causes_selected": causes_sel, "causes_placebo": causes_plc}


def pairs(rows, ell):
    return [r for r in rows if r["M_sel"][ell] is not None and r["M_plc"][ell] is not None]


def raw(pr, ell):
    ms, mp = _mean([r["M_sel"][ell] for r in pr]), _mean([r["M_plc"][ell] for r in pr])
    return {"n_pairs": len(pr), "mean_M_selected_bp": _r(ms), "mean_M_placebo_bp": _r(mp),
            "delta_bp": _r(None if ms is None else ms - mp)}


def composition(pr, ell, universe):
    """Both-leg control: equal weight over symbols supported on BOTH legs (S*), within-symbol means per leg.
    Legs are compared within symbol across pairs (unpaired); unsupported symbols and combinations are listed."""
    sel, plc, combos = {}, {}, {}
    for r in pr:
        sel.setdefault(r["sel"], []).append(r["M_sel"][ell])
        plc.setdefault(r["plc"], []).append(r["M_plc"][ell])
        combos[(r["sel"], r["plc"])] = combos.get((r["sel"], r["plc"]), 0) + 1
    support = sorted(s for s in universe if s in sel and s in plc)
    per = {s: {"n_selected": len(sel.get(s, [])), "n_placebo": len(plc.get(s, [])),
               "mean_M_selected_bp": _r(_mean(sel.get(s, []))), "mean_M_placebo_bp": _r(_mean(plc.get(s, [])))}
           for s in sorted(universe)}
    unsupported = {s: ("selected_only" if s in sel else "placebo_only" if s in plc else "neither")
                   for s in sorted(universe) if s not in support}
    d = _mean([_mean(sel[s]) - _mean(plc[s]) for s in support]) if support else None
    legs_in = sum(len(sel[s]) + len(plc[s]) for s in support)
    all_combos = [(a, b) for a in sorted(universe) for b in sorted(universe) if a != b]
    return {"delta_bp": _r(d), "support_symbols": support, "unsupported_symbols": unsupported,
            "legs_in_support": legs_in, "legs_total": 2 * len(pr), "per_symbol": per,
            "observed_combinations": {a + ">" + b: c for (a, b), c in sorted(combos.items())},
            "unsupported_combinations": [a + ">" + b for (a, b) in all_combos if (a, b) not in combos],
            "n_unsupported_combinations": sum(1 for x in all_combos if x not in combos),
            "note": "equal weights over symbols supported on both legs; symbols outside S* do not contribute"}


def spread_diag(pr, ell):
    out = {}
    for c in SPREAD_CUTOFFS_BP:
        for leg in ("both", "selected", "placebo"):
            keep = [r for r in pr
                    if (leg == "placebo" or r["sel_spread"] <= c) and (leg == "selected" or r["plc_spread"] <= c)]
            out["%dbp_%s" % (c, leg)] = raw(keep, ell)
    return {"label": "RETROSPECTIVE_DIAGNOSTIC (original 2/5/10/20/50 bp restrictions)", "cells": out}


def renewal(pr, ell):
    return {"%d-%dmin" % b: raw([r for r in pr if b[0] <= r["min_since_renewal"] < b[1]], ell)
            for b in RENEWAL_BINS_MIN}


def fill_sensitivity(rows, ell, pool_by_symbol):
    lo_s, lo_p, hi_s, hi_p, unfillable = [], [], [], [], 0
    for r in rows:
        if r["plc"] is None:
            unfillable += 1
            continue
        vs, vp = r["M_sel"][ell], r["M_plc"][ell]
        ps, pp = pool_by_symbol.get(r["sel"], []), pool_by_symbol.get(r["plc"], [])
        if (vs is None and not ps) or (vp is None and not pp):
            unfillable += 1
            continue
        lo_s.append(vs if vs is not None else _pct(ps, 0.05))
        hi_s.append(vs if vs is not None else _pct(ps, 0.95))
        lo_p.append(vp if vp is not None else _pct(pp, 0.95))
        hi_p.append(vp if vp is not None else _pct(pp, 0.05))
    d_lo = None if not lo_s else _mean(lo_s) - _mean(lo_p)
    d_hi = None if not hi_s else _mean(hi_s) - _mean(hi_p)
    return {"label": FILL_NOTE, "delta_selected_P5_placebo_P95_bp": _r(d_lo),
            "delta_selected_P95_placebo_P5_bp": _r(d_hi), "n_filled_rows": len(lo_s), "unfillable_rows": unfillable}


def psym_summary(rows, ell):
    avail = [r for r in rows if r.get("psym", {}).get("status") == "AVAILABLE"]
    reasons = {}
    for r in rows:
        ps = r.get("psym")
        if ps is None:
            reasons["not_evaluated"] = reasons.get("not_evaluated", 0) + 1
        elif ps["status"] != "AVAILABLE":
            reasons[ps["reason"]] = reasons.get(ps["reason"], 0) + 1
    comp = [r for r in avail if r["M_sel"][ell] is not None and r["psym"]["M"][ell] is not None]
    miss = len(avail) - len(comp)
    ms, mc = _mean([r["M_sel"][ell] for r in comp]), _mean([r["psym"]["M"][ell] for r in comp])
    return {"label": "same symbol, calendar second in same session-hour, |t-p|>300 s; no substitution",
            "available": len(avail), "unavailable": sum(reasons.values()), "unavailable_reasons": reasons,
            "available_but_outcome_missing": miss, "n_complete": len(comp), "mean_M_selected_bp": _r(ms),
            "mean_M_control_bp": _r(mc), "delta_bp": _r(None if ms is None else ms - mc)}


def reseeds(fx, rows, ell, n):
    """Placebo re-draws under the frozen pool rule (seed suffixed |R<r>); descriptive reference only."""
    usable = [r for r in rows if "pool" in r and r["M_sel"][ell] is not None]
    if not usable or n <= 0:
        return {"n_reseeds": 0}
    ds = []
    for k in range(n):
        s, pl = [], []
        for r in usable:
            i = placebo_index(fx.et_date, fx.header_seed + "|R%d" % k, r["seq"], len(r["pool"]))
            m = r["pool_M"][ell][r["pool"][i]]
            if m is not None:
                s.append(r["M_sel"][ell])
                pl.append(m)
        if s:
            ds.append(_mean(s) - _mean(pl))
    return {"n_reseeds": len(ds), "delta_P2_5": _r(_pct(ds, 0.025)), "delta_P50": _r(_pct(ds, 0.5)),
            "delta_P97_5": _r(_pct(ds, 0.975)), "posthoc_mismatch": sum(1 for r in usable if not r["posthoc_match"]),
            "note": "reference distribution only; not a p-value (fewer than 20 clusters)"}


def overlap(rows):
    per_sec = {}
    for r in rows:
        per_sec[r["p"]] = per_sec.get(r["p"], 0) + 1
    ev = sorted([(r["p"] + ELLS[0], 1) for r in rows] + [(r["p"] + ELLS[0] + H, -1) for r in rows])
    cur = mx = 0
    for _, d in ev:
        cur += d
        mx = max(mx, cur)
    return {"max_alerts_same_second": max(per_sec.values()) if per_sec else 0,
            "seconds_with_multiple_alerts": sum(1 for v in per_sec.values() if v > 1),
            "max_concurrent_outcome_windows_ell30": mx}


def cell(fx, rows, ell, universe, pool_by_symbol, n_reseeds, policy):
    rows = [r for r in rows if r["due"]]
    miss = missingness(rows, ell)
    pr = pairs(rows, ell)
    clusters = len({r["hour"] for r in pr})
    if not miss["within_tolerance"]:
        interp = "DESCRIPTIVE_ONLY: selected/placebo missingness gap %s pp exceeds %s pp" % (miss["gap_pp"],
                                                                                           MISSING_TOL_PP)
    elif not pr:
        interp = "DESCRIPTIVE_ONLY: no complete pairs"
    else:
        interp = "EXPLORATORY_NO_INFERENCE: %d session-hour clusters (< %d); single session" % (clusters,
                                                                                               MIN_CLUSTERS)
    out = {"interpretation": interp, "clusters": clusters, "missingness": miss, "raw": raw(pr, ell),
           "composition_both_legs": composition(pr, ell, universe),
           "leave_out": {("-".join(lo) or "none"): {"raw": raw([r for r in pr if r["sel"] not in lo and r["plc"] not in lo], ell),
                                                   "composition_delta_bp": composition(
                                                       [r for r in pr if r["sel"] not in lo and r["plc"] not in lo],
                                                       ell, [u for u in universe if u not in lo])["delta_bp"]}
                         for lo in LEAVE_OUT},
           "spread_restrictions": spread_diag(pr, ell), "minutes_since_renewal": renewal(pr, ell),
           "fill_sensitivity": fill_sensitivity(rows, ell, pool_by_symbol),
           "same_symbol_control": psym_summary(rows, ell)}
    if policy != "D":
        out["placebo_reseeds"] = reseeds(fx, rows, ell, n_reseeds)
    return out


def analyze_policy(rp, policy, n_reseeds=1000):
    fx = rp.fx
    rows = extract(rp, policy, psym=True, pool_outcomes=(policy != "D" and n_reseeds > 0))
    universe = sorted(fx.symbols)
    pool_by_symbol = {ell: {} for ell in ELLS}
    for r in rows:
        for ell in ELLS:
            for leg, key in (("sel", "M_sel"), ("plc", "M_plc")):
                if r[leg] and r[key][ell] is not None:
                    pool_by_symbol[ell].setdefault(r[leg], []).append(r[key][ell])
    res = {"policy": policy, "classification": CLASSIFICATION,
           "gate_eligible": policy != "D", "observers": {}}
    for wname, (a, b) in windows(fx).items():
        wr = [r for r in rows if a <= r["p"] < b]
        res.setdefault("overlap", {})[wname] = overlap(wr)
    for arm in ARMS:
        ar = [r for r in rows if r["arm"] == arm]
        ob = {"utilization": {}, "windows": {}}
        for wname, (a, b) in windows(fx).items():
            wr = [r for r in ar if a <= r["p"] < b]
            avail = slots(fx, policy, None if wname == "full_session" else (a, b))
            ob["utilization"][wname] = {"alerts": len(wr), "slots": avail,
                                        "realized_utilization": None if not avail else _r(len(wr) / avail, 4),
                                        "blocks": None if policy == "D" else
                                        len(blocks(fx, policy, None if wname == "full_session" else (a, b)))}
            if policy == "C":
                no = [x for x in rp.no_opp if x[0] == arm and a <= x[1] < b]
                rs = {}
                for x in no:
                    rs[x[3]] = rs.get(x[3], 0) + 1
                ob["utilization"][wname]["no_opportunity"] = len(no)
                ob["utilization"][wname]["no_opportunity_reasons"] = rs
            ob["windows"][wname] = {str(ell // S): cell(fx, wr, ell, universe, pool_by_symbol[ell], n_reseeds, policy)
                                    for ell in ELLS}
        res["observers"][arm] = ob
    if policy == "D":
        res["diagnostics"] = d_diagnostics(rp, rows)
    return res


def d_diagnostics(rp, rows):
    from .hist import eligibility_share
    fx = rp.fx
    lo, hi = decision_window(fx)
    out = {"label": "DIAGNOSTIC_ONLY (unbudgeted qualification supply; excluded from every gate)", "observers": {}}
    for arm in ARMS:
        ar = [r for r in rows if r["arm"] == arm]
        sym, hour, ren = {}, {}, {}
        for r in ar:
            sym[r["sel"]] = sym.get(r["sel"], 0) + 1
            hour[str(r["hour"])] = hour.get(str(r["hour"]), 0) + 1
            b = next("%d-%dmin" % x for x in RENEWAL_BINS_MIN if x[0] <= r["min_since_renewal"] < x[1])
            ren[b] = ren.get(b, 0) + 1
        out["observers"][arm] = {"episodes": len(ar), "by_symbol": sym, "by_session_hour": hour,
                                 "by_minutes_since_renewal": ren}
    out["eligible_share_by_symbol"] = eligibility_share(rp, lo, min(hi, fx.end))
    return out
