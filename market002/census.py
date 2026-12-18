"""MARKET-008-I outcome-blind census of asymmetric IEX quote disturbances (retrospective exploratory).

Everything is IEX top of book from the sealed archive (receipt time = exchange timestamp). Descriptions are of
observable quote and trade-print changes only: nothing here infers cancellation, execution, NBBO behaviour or
participant intent. Every economic figure is IEX-displayed and CONSOLIDATED_UNKNOWN.

Two detectors, always reported separately, never selected between:
  D1  MARKET-008-A historical baseline (unchanged): one side moves away from its 60 s whole-second median by
      >= max(k*s0, f bp of m0) while the other side stays within max(s0, $0.01) of its median.
  D2  local: the same thresholds and tolerance applied to the change from the immediately preceding quote
      update, which must be USABLE and at most 2 s old. The historical baseline is still required and supplies
      s0 and m0 (spread scaling and context).
Grid k in {2, 4, 8} x f in {5, 10, 20} bp, primary k = 4, f = 10; all cells reported, none ranked.

Phase 1 (detection) uses only data received at or before each update and returns lists that the runner writes
and hashes before phase 2 (outcomes, controls, economics) reads them back.
"""
import bisect
import hashlib
import json
from statistics import median

from . import recon
from .engine import FRESH, S, at, hms

GRID_K, GRID_F = (2, 4, 8), (5, 10, 20)
PRIMARY = "k4_f10"
CELLS = ["k%d_f%d" % (k, f) for k in GRID_K for f in GRID_F]
DETECTORS = ("D1", "D2")
CLASSES = ("widening", "contraction")
BASE = 60 * S
BASE_MIN_SHARE = 0.8
D2_MAX_AGE = 2 * S
REFRACTORY, REFRACTORY_SENS = 60 * S, 300 * S
CLUSTER_GAP = 5 * S
HORIZONS = (1, 2, 3, 5, 10, 30, 60, 300)
SUSTAIN = 10 * S
EPISODE_MAX = 300 * S
CONTAM_MARGIN = 5 * S
TICK = 0.01
ETFS = ("IWM", "QQQ", "SPY")
# Motivating disturbances (MARKET-007-E) and the alert seconds of the selections they came from (MARKET-008-I-C1
# audit). The third selection's alert second was not stated; it is caught by the measurement-span overlap rule.
MOTIVATING = (("NVDA", at(12, 5, 30)), ("NVDA", at(12, 50, 30)), ("AMZN", at(15, 25, 30)))
MOTIVATING_SELECTIONS = (("NVDA", at(12, 0, 0)), ("AMZN", at(15, 20, 0)))
MOT_MARGIN = 300 * S                       # around each disturbance and each selection's measurement span
SELECTION_SPAN = 420 * S                   # last MARKET-007 measurement offset
PRECEDENCE = ("UNOBSERVABLE", "DETERIORATED", "ADJUSTED", "RECOVERED", "STILL_DISPLACED", "PERSISTENT_WIDE", "OTHER")
CONTROLS_PER_EVENT = 3
RATIO_BAND = (0.5, 2.0)
LABEL = recon.LABEL


def cell_params(cell):
    k, f = cell[1:].split("_f")
    return int(k), int(f)


def motivating_windows():
    """Exclusion windows per symbol: disturbance +/- 300 s, and each explicit selection's span
    [alert - 300 s, alert + 420 s + 300 s]."""
    w = [(s, t - MOT_MARGIN, t + MOT_MARGIN) for s, t in MOTIVATING]
    w += [(s, p - MOT_MARGIN, p + SELECTION_SPAN + MOT_MARGIN) for s, p in MOTIVATING_SELECTIONS]
    return w


def in_motivating(symbol, t):
    """Census time t (detection, opportunity or control second) inside a motivating exclusion window."""
    return any(symbol == s and a <= t <= b for s, a, b in motivating_windows())


def motivating_selection(symbol, p):
    """An alert leg is a motivating instrument-time selection if it is one of the explicit selections or if its
    measurement span [p, p + 420 s] overlaps a motivating disturbance +/- 300 s on its symbol."""
    if (symbol, p) in MOTIVATING_SELECTIONS:
        return True
    return any(symbol == s and p <= t + MOT_MARGIN and p + SELECTION_SPAN >= t - MOT_MARGIN for s, t in MOTIVATING)


def _h(*parts):
    return int.from_bytes(hashlib.sha256("|".join(str(x) for x in parts).encode("utf-8")).digest()[:8], "big")


# --- context: quote and trade state built from the sealed archive --------------------------------------
class Context:
    def __init__(self, rp, window):
        self.rp, self.syms, self.fx = rp, rp.syms, rp.fx
        self.lo, self.hi = window
        self.ss = rp.fx.session_start
        self.n_sec = (rp.fx.end - self.ss) // S + 1
        self.sec = {n: [recon.quote_state(sym, self.ss + i * S) for i in range(self.n_sec)]
                    for n, sym in self.syms.items()}
        self._base = {}

    def sec_state(self, n, t):
        i = (t - self.ss) // S
        return self.sec[n][i] if 0 <= i < self.n_sec else {"state": "NO_QUOTE"}

    def baseline(self, n, r):
        """Medians over USABLE whole-second states in [r - 60 s, r - 1 s] (MARKET-008-A section 3)."""
        start = -(-(r - BASE) // S) * S
        end = ((r - S) // S) * S
        key = (n, start, end)
        if key in self._base:
            return self._base[key]
        sym = self.syms[n]
        out = {"valid": False}
        if start < self.ss or end < start:
            out["reason"] = "insufficient_history"
        else:
            st = [self.sec_state(n, t) for t in range(start, end + S, S)]
            us = [s for s in st if s["state"] == "USABLE"]
            counts = {}
            for s in st:
                counts[s["state"]] = counts.get(s["state"], 0) + 1
            share = len(us) / len(st)
            out.update(n_seconds=len(st), usable_share=share, state_counts=counts)
            resets = self.rp.global_resets + sym.resumes
            if sym.halt_overlaps(start, end + S):
                out["reason"] = "halt"
            elif self.rp.gap_overlaps(start, end + S):
                out["reason"] = "feed_gap"
            elif any(start < x <= end + S for x in resets):
                out["reason"] = "reset"
            elif share < BASE_MIN_SHARE:
                out["reason"] = "usable_share_below_0.8"
            else:
                b0, a0 = median(s["bid"] for s in us), median(s["ask"] for s in us)
                sp = [s["ask"] - s["bid"] for s in us]
                s0, m0 = median(sp), (b0 + a0) / 2.0
                out.update(valid=True, b0=b0, a0=a0, s0=s0, m0=m0, s0_bp=1e4 * s0 / m0,
                           spread_min_bp=1e4 * min(sp) / m0, spread_max_bp=1e4 * max(sp) / m0,
                           bid_levels=len({s["bid"] for s in us}), ask_levels=len({s["ask"] for s in us}))
        self._base[key] = out
        return out

    def usable_update(self, n, k):
        sym = self.syms[n]
        r = sym.qt[k]
        bid, ask, exch = sym.qv[k]
        return 0 < bid < ask and exch <= r + FRESH and not sym.halted_at(r)

    def intensity(self, n, r):
        sym = self.syms[n]
        qa, qb = bisect.bisect_right(sym.qt, r - 60 * S), bisect.bisect_right(sym.qt, r)
        q5 = bisect.bisect_right(sym.qt, r - 5 * S)
        ta, tb = bisect.bisect_right(sym.tt, r - 60 * S), bisect.bisect_right(sym.tt, r)
        t5 = bisect.bisect_right(sym.tt, r - 5 * S)
        return {"quote_updates_60s": qb - qa, "quote_updates_5s": qb - q5, "iex_trade_prints_60s": tb - ta,
                "iex_trade_prints_5s": tb - t5, "iex_trade_shares_60s": sum(sym.tsh[ta:tb])}


# --- phase 1: detection ----------------------------------------------------------------------------------
def _moves(rb, ra, bid, ask):
    """Away (widening) and toward (contraction) moves per side, each with the opposite side's absolute move."""
    return {("widening", "bid"): (rb - bid, abs(ask - ra)), ("widening", "ask"): (ask - ra, abs(bid - rb)),
            ("contraction", "bid"): (bid - rb, abs(ask - ra)), ("contraction", "ask"): (ra - ask, abs(bid - rb))}


def detect(ctx):
    """Return (candidates, opportunities). Uses only data received at or before each update."""
    cands = {d: {c: {cl: [] for cl in CLASSES} for c in CELLS} for d in DETECTORS}
    opp = {d: {"updates_scanned": 0, "evaluable_updates": 0, "not_evaluable": {}, "motivating_window_updates": 0,
               "contraction_feasible": {c: 0 for c in CELLS}} for d in DETECTORS}
    cell_par = [(c,) + cell_params(c) for c in CELLS]
    for n in sorted(ctx.syms):
        sym = ctx.syms[n]
        qt, qv = sym.qt, sym.qv
        i0, i1 = bisect.bisect_left(qt, ctx.lo), bisect.bisect_right(qt, ctx.hi)
        prev = None                                       # (receipt, bid, ask, usable) of the previous update
        j = i0 - 1                                       # last update before the window (qt[j] < lo)
        if j >= 0:
            prev = (qt[j], qv[j][0], qv[j][1], ctx.usable_update(n, j))
        k = i0
        while k < i1:
            kk = bisect.bisect_right(qt, qt[k]) - 1      # last update at this receipt time (as-of semantics)
            r = qt[k]
            bid, ask, _ = qv[kk]
            cur_ok = ctx.usable_update(n, kk)
            for d in DETECTORS:
                opp[d]["updates_scanned"] += 1
            base = ctx.baseline(n, r) if cur_ok else None
            reasons = {}
            if not cur_ok:
                reasons = {"D1": "current_not_usable", "D2": "current_not_usable"}
            elif not base["valid"]:
                reasons = {"D1": "baseline_" + base["reason"], "D2": "baseline_" + base["reason"]}
            else:
                if prev is None or not prev[3]:
                    reasons["D2"] = "previous_not_usable"
                elif r - prev[0] > D2_MAX_AGE:
                    reasons["D2"] = "previous_older_than_2s"
            mot = in_motivating(n, r)
            for d in DETECTORS:
                if mot:
                    opp[d]["motivating_window_updates"] += 1      # outside every evidentiary denominator
                if d in reasons:
                    if not mot:
                        ne = opp[d]["not_evaluable"]
                        ne[reasons[d]] = ne.get(reasons[d], 0) + 1
                    continue
                if not mot:
                    opp[d]["evaluable_updates"] += 1
                rb, ra = (base["b0"], base["a0"]) if d == "D1" else (prev[1], prev[2])
                s0, m0 = base["s0"], base["m0"]
                tol = max(s0, TICK)
                mv = _moves(rb, ra, bid, ask)
                thr_min = max(GRID_K[0] * s0, GRID_F[0] * m0 / 1e4)
                feas_max = (ra - rb) + tol
                if thr_min < feas_max and not mot:
                    for c, kc, fc in cell_par:
                        if max(kc * s0, fc * m0 / 1e4) < feas_max:
                            opp[d]["contraction_feasible"][c] += 1
                best = {}
                for (cl, side), (disp, oppm) in mv.items():
                    if disp >= thr_min and oppm <= tol and (cl not in best or disp > best[cl][1]):
                        best[cl] = (side, disp, oppm)
                if not best:
                    continue
                ctx_info = None
                for c, kc, fc in cell_par:
                    thr = max(kc * s0, fc * m0 / 1e4)
                    for cl, (side, disp, oppm) in best.items():
                        if disp < thr or (cl == "contraction" and not thr < feas_max):
                            continue
                        if ctx_info is None:
                            ctx_info = _context(ctx, n, r, base, prev, d, bid, ask)
                        cands[d][c][cl].append(dict(ctx_info, cls=cl, side=side, detector=d, cell=c,
                                                    disp_bp=1e4 * disp / m0, opposite_move_bp=1e4 * oppm / m0,
                                                    tol_bp=1e4 * tol / m0, threshold_bp=1e4 * thr / m0,
                                                    disp=disp, ref_bid=rb, ref_ask=ra))
            prev = (r, bid, ask, cur_ok)
            k = kk + 1
    return cands, opp


def _context(ctx, n, r, base, prev, d, bid, ask):
    sym = ctx.syms[n]
    info = {"symbol": n, "r": r, "time": recon_time(r), "bid": bid, "ask": ask, "s0": base["s0"],
            "s0_bp": base["s0_bp"], "m0": base["m0"], "b0": base["b0"], "a0": base["a0"],
            "baseline_usable_share": base["usable_share"], "baseline_spread_min_bp": base["spread_min_bp"],
            "baseline_spread_max_bp": base["spread_max_bp"], "baseline_bid_levels": base["bid_levels"],
            "baseline_ask_levels": base["ask_levels"],
            "previous_update_age_s": None if prev is None else (r - prev[0]) / S,
            "first_frozen_sampler_second": recon_time(-(-r // S) * S),
            "session_hour": (r - ctx.ss) // (3600 * S)}
    info.update(ctx.intensity(n, r))
    i = bisect.bisect_right(sym.tt, r - S)
    j = bisect.bisect_right(sym.tt, r)
    pb, pa = (prev[1], prev[2]) if prev else (None, None)
    info["iex_print_at_previous_bid_or_ask_1s"] = any(sym.tpx[x] in (pb, pa) for x in range(i, j))
    return info


def recon_time(t):
    return hms(t)


def apply_refractory(events, gap):
    kept, last = [], {}
    for e in sorted(events, key=lambda e: (e["r"], e["symbol"])):
        if e["symbol"] in last and e["r"] < last[e["symbol"]] + gap:
            continue
        kept.append(e)
        last[e["symbol"]] = e["r"]
    return kept


def cluster(events):
    """Single linkage on detection time: consecutive events within 5 s share a cluster (any symbols)."""
    out, cid, prev = [], -1, None
    for e in sorted(events, key=lambda e: (e["r"], e["symbol"])):
        if prev is None or e["r"] - prev > CLUSTER_GAP:
            cid += 1
        e["cluster"] = cid
        prev = e["r"]
        out.append(e)
    syms = {}
    for e in out:
        syms.setdefault(e["cluster"], set()).add(e["symbol"])
    for e in out:
        s = syms[e["cluster"]]
        e["cluster_size_symbols"] = len(s)
        e["cluster_label"] = "multi_symbol" if len(s) > 1 else "single_symbol"
        e["cluster_includes_etf"] = any(x in ETFS for x in s)
    return out


def freeze(cands, opp, window, meta):
    """Detection lists (refractory 60 s primary, 300 s sensitivity), clusters and motivating-window flags."""
    lists = {}
    for d in DETECTORS:
        for c in CELLS:
            for cl in CLASSES:
                cs = cands[d][c][cl]
                # Motivating-window candidates form their own stream, so they never suppress an admissible
                # detection through the refractory rule; their clusters are separate ("M" prefix).
                main = [x for x in cs if not in_motivating(x["symbol"], x["r"])]
                motc = [x for x in cs if in_motivating(x["symbol"], x["r"])]
                ev_main = cluster(apply_refractory(main, REFRACTORY))
                ev_mot = cluster(apply_refractory(motc, REFRACTORY))
                for e in ev_main:
                    e["motivating_window"] = False
                for e in ev_mot:
                    e["motivating_window"] = True
                    e["cluster"] = "M%d" % e["cluster"]
                ev = ev_main + ev_mot
                wid = sorted((x["symbol"], x["r"]) for x in cands[d][c]["widening"])
                for i, e in enumerate(ev):
                    e["id"] = "%s-%s-%s-%d" % (d, c, cl, i)
                    if cl == "contraction":
                        # detection-time information only: a widening candidate on the same symbol, same detector
                        # and cell, in the previous 60 s (a toward-move may be the return of a displaced side)
                        j = bisect.bisect_left(wid, (e["symbol"], e["r"] - REFRACTORY))
                        e["follows_widening_candidate_60s"] = (j < len(wid) and wid[j][0] == e["symbol"]
                                                               and wid[j][1] < e["r"])
                sens_main = apply_refractory(main, REFRACTORY_SENS)
                lists.setdefault(d, {}).setdefault(c, {})[cl] = {
                    "candidates": len(cs), "candidates_in_motivating_windows": len(motc), "events": ev,
                    "events_refractory_300s": len(sens_main) + len(apply_refractory(motc, REFRACTORY_SENS)),
                    "events_refractory_300s_evidentiary": len(sens_main)}
    return {"classification": "RETROSPECTIVE_EXPLORATORY", "label": LABEL, "meta": meta,
            "parameters": {"grid_k": GRID_K, "grid_f_bp": GRID_F, "primary": PRIMARY, "baseline_s": BASE // S,
                           "baseline_min_usable_share": BASE_MIN_SHARE, "d2_max_previous_age_s": D2_MAX_AGE // S,
                           "refractory_s": REFRACTORY // S, "refractory_sensitivity_s": REFRACTORY_SENS // S,
                           "cluster_gap_s": CLUSTER_GAP // S, "tick": TICK,
                           "motivating_disturbances": [[s, recon_time(t)] for s, t in MOTIVATING],
                           "motivating_selections": [[s, recon_time(p)] for s, p in MOTIVATING_SELECTIONS],
                           "motivating_windows": [[s, recon_time(a), recon_time(b)] for s, a, b in motivating_windows()],
                           "motivating_selection_rule": "explicit selection, or measurement span [p, p+420 s] "
                                                        "overlapping a disturbance +/- 300 s on the symbol",
                           "window": [recon_time(window[0]), recon_time(window[1])]},
            "opportunities": opp, "lists": lists}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


# --- phase 2: outcomes (reads only the frozen lists) ----------------------------------------------------
def flags(e, q, disp0=None, thr=None):
    """Observable state of the quote q relative to the event's reference prices (no inference)."""
    if q is None or q.get("state") != "USABLE":
        return {"usable": False}
    sgn = -1.0 if (e["cls"], e["side"]) in (("widening", "bid"), ("contraction", "ask")) else 1.0
    d_ref, o_ref = (e["ref_bid"], e["ref_ask"]) if e["side"] == "bid" else (e["ref_ask"], e["ref_bid"])
    d_now, o_now = (q["bid"], q["ask"]) if e["side"] == "bid" else (q["ask"], q["bid"])
    disp0 = e["disp"] if disp0 is None else disp0
    tol = max(e["s0"], TICK)
    md, mo = d_now - d_ref, o_now - o_ref
    disp_t = sgn * md
    f = {"usable": True, "displacement_bp": 1e4 * disp_t / e["m0"],
         "recovered": abs(md) <= tol and abs(mo) <= tol,
         "adjusted": sgn * mo >= 0.5 * disp0,
         "deteriorated": disp_t >= 1.5 * disp0,
         "persistent_wide": (q["ask"] - q["bid"]) >= 2 * e["s0"],
         "spread_ratio": (q["ask"] - q["bid"]) / e["s0"],
         "abs_mid_change_bp": abs(1e4 * ((q["bid"] + q["ask"]) / 2 / e["m0"] - 1))}
    if thr is not None:
        f["displaced"] = disp_t >= thr and abs(mo) <= tol
        f["still_displaced"] = disp_t >= thr
    return f


def classify(f):
    """Deterministic precedence; every flag is also kept as a separate label."""
    if not f["usable"]:
        return "UNOBSERVABLE"
    for name in ("deteriorated", "adjusted", "recovered", "still_displaced", "persistent_wide"):
        if f.get(name):
            return name.upper()
    return "OTHER"


def horizons(ctx, e):
    sym = ctx.syms[e["symbol"]]
    out = {}
    thr = e["threshold_bp"] * e["m0"] / 1e4
    for h in HORIZONS:
        q = recon.quote_state(sym, e["r"] + h * S)
        f = flags(e, q, thr=thr)
        out[str(h)] = {"class": classify(f), "state": q["state"],
                       **{k: v for k, v in f.items() if k != "usable"}}
    return out


def evolve(ctx, e):
    """Event-time path over (r, r + 300 s]: first recovery, sustained recovery, repeated displacement."""
    sym = ctx.syms[e["symbol"]]
    thr = e["threshold_bp"] * e["m0"] / 1e4
    r = e["r"]
    a, b = bisect.bisect_right(sym.qt, r), bisect.bisect_right(sym.qt, r + EPISODE_MAX)
    ups = []
    k = a
    while k < b:
        kk = bisect.bisect_right(sym.qt, sym.qt[k]) - 1
        q = recon.quote_state(sym, sym.qt[kk])
        ups.append((sym.qt[kk], flags(e, q, thr=thr)))
        k = kk + 1
    first_rec = first_adj = first_redisp = sustained = None
    sustained_censored = False
    re_entries_before_rec = redisp_after_rec = unusable_updates = 0
    displaced_state = True
    for i, (t, f) in enumerate(ups):
        if not f["usable"]:
            unusable_updates += 1
            continue
        if first_adj is None and f["adjusted"]:
            first_adj = t
        if f["recovered"] and first_rec is None:
            first_rec = t
        if f["recovered"] and sustained is None and not sustained_censored:
            ok = sustained_at(ctx, e, t)
            if ok == "CENSORED":
                sustained_censored = True
            elif ok:
                sustained = t
        now = f["displaced"]
        if now and not displaced_state:
            if first_rec is None:
                re_entries_before_rec += 1
            else:
                redisp_after_rec += 1
                if first_redisp is None:
                    first_redisp = t
        displaced_state = now
    res = min([x for x in (first_rec, first_adj) if x is not None], default=None)
    end = res if res is not None else r + EPISODE_MAX
    vis = 0
    for t in range(-(-r // S) * S, end + 1, S):
        f = flags(e, ctx.sec_state(e["symbol"], t), thr=thr)
        vis += bool(f["usable"] and f["displaced"])
    unus, run, best = 0, 0, 0
    for t in range(-(-r // S) * S, r + EPISODE_MAX + 1, S):
        ok = ctx.sec_state(e["symbol"], t)["state"] == "USABLE"
        unus += not ok
        run = 0 if ok else run + 1
        best = max(best, run)
    i, j = bisect.bisect_left(sym.tt, r), bisect.bisect_right(sym.tt, end)
    px = sym.tpx[i:j]
    rel = lambda t: None if t is None else (t - r) / S
    return {"first_recovery_s": rel(first_rec), "sustained_recovery_s": rel(sustained),
            "sustained_recovery_censored": sustained_censored,
            "first_opposite_adjustment_s": rel(first_adj), "first_resolution_s": rel(res),
            "resolution_censored_300s": res is None, "episode_end_s": (end - r) / S,
            "displacement_reentries_before_first_recovery": re_entries_before_rec,
            "repeated_displacements_after_first_recovery": redisp_after_rec,
            "first_repeated_displacement_s": rel(first_redisp),
            "quote_updates_in_300s": len(ups), "unusable_updates_in_300s": unusable_updates,
            "unusable_seconds_300s": unus, "longest_unusable_run_s": best,
            "frozen_sampler_seconds_displaced": vis, "visible_on_1s_grid": vis > 0,
            "iex_trade_prints_until_end": len(px), "iex_trade_shares_until_end": sum(sym.tsh[i:j]),
            "iex_print_min_rel_m0_bp": (1e4 * (min(px) / e["m0"] - 1)) if px else None,
            "iex_print_max_rel_m0_bp": (1e4 * (max(px) / e["m0"] - 1)) if px else None}


def sustained_at(ctx, e, T):
    """Recovery observed continuously over [T, T + 10 s] under the frozen freshness rule: every quote update in
    the interval is inspected and USABLE and recovered; consecutive updates are at most 2 s apart (so the as-of
    quote never goes stale); the as-of quote at T + 10 s is USABLE and recovered; no halt overlaps. Returns
    "CENSORED" if the archive ends before T + 10 s."""
    sym = ctx.syms[e["symbol"]]
    end = T + SUSTAIN
    if end > ctx.fx.end:
        return "CENSORED"
    if sym.halt_overlaps(T, end):
        return False
    qt = sym.qt
    k, b, last = bisect.bisect_right(qt, T), bisect.bisect_right(qt, end), T
    while k < b:
        kk = bisect.bisect_right(qt, qt[k]) - 1
        t = qt[kk]
        if t - last > FRESH:
            return False
        f = flags(e, recon.quote_state(sym, t))
        if not (f["usable"] and f["recovered"]):
            return False
        last, k = t, kk + 1
    if end - last > FRESH:
        return False
    f = flags(e, recon.quote_state(sym, end))
    return bool(f["usable"] and f["recovered"])


def economics(ctx, symbol, t):
    """IEX-displayed long execution at the MARKET-007 grid relative to t (CONSOLIDATED_UNKNOWN)."""
    sym = ctx.syms[symbol]
    out = {}
    for en in recon.ENTRIES:
        for ex in recon.EXITS:
            out["%d-%d" % (en, ex)] = recon.grid_cell(recon.quote_state(sym, t + en * S),
                                                      recon.quote_state(sym, t + ex * S))
    return out


def controls(ctx, e, same_list_events):
    """Primary controls use only information available at the control second. Unavailable controls are
    reported, never replaced. future_clean marks controls with no detected event in the next 300 s."""
    n, r = e["symbol"], e["r"]
    h = (r - ctx.ss) // (3600 * S)
    a, b = max(ctx.ss + h * 3600 * S, ctx.lo), min(ctx.ss + (h + 1) * 3600 * S - S, ctx.hi)
    secs = (b - a) // S + 1
    times = sorted(x["r"] for x in same_list_events if x["symbol"] == n)
    e_int = e["quote_updates_60s"]
    out = []
    for j in range(1, CONTROLS_PER_EVENT + 1):
        t = a + (_h(ctx.fx.et_date, ctx.fx.header_seed, "CTRL", e["id"], j) % secs) * S
        c = {"j": j, "time": recon_time(t), "t": t}
        i = bisect.bisect_right(times, t)
        past = [x for x in times[:i] if x >= t - 300 * S]
        future = [x for x in times[i:] if x <= t + 300 * S]
        base = ctx.baseline(n, t)
        q = ctx.sec_state(n, t)
        reason = None
        if in_motivating(n, t):
            reason = "motivating_window"
        elif past:
            reason = "detected_event_in_previous_300s"
        elif not base["valid"]:
            reason = "baseline_" + base["reason"]
        elif q["state"] != "USABLE":
            reason = "quote_not_usable"
        elif (t - ctx.ss) // (1800 * S) != (r - ctx.ss) // (1800 * S):
            reason = "different_half_hour"
        else:
            sr = base["s0"] / e["s0"]
            ir = (ctx.intensity(n, t)["quote_updates_60s"] + 1) / (e_int + 1)
            if not RATIO_BAND[0] <= sr <= RATIO_BAND[1]:
                reason = "baseline_spread_ratio_outside_0.5_2"
            elif not RATIO_BAND[0] <= ir <= RATIO_BAND[1]:
                reason = "update_intensity_ratio_outside_0.5_2"
        if reason:
            c.update(status="UNAVAILABLE", reason=reason)
        else:
            pseudo = dict(e, ref_bid=base["b0"], ref_ask=base["a0"], s0=base["s0"], m0=base["m0"], r=t)
            c.update(status="AVAILABLE", future_clean=not future,
                     horizons={str(hh): flags(pseudo, recon.quote_state(ctx.syms[n], t + hh * S)) for hh in HORIZONS},
                     economics=economics(ctx, n, t))
        out.append(c)
    return out


def outcomes(ctx, frozen):
    """Phase 2 over the frozen lists. Full detail for the primary cell; fixed horizons for every cell."""
    res = {}
    for d in DETECTORS:
        for c in CELLS:
            for cl in CLASSES:
                L = frozen["lists"][d][c][cl]
                for e in L["events"]:
                    e["horizons"] = horizons(ctx, e)
                    if c == PRIMARY:
                        e["evolution"] = evolve(ctx, e)
                        e["economics"] = economics(ctx, e["symbol"], e["r"])
                        e["controls"] = controls(ctx, e, L["events"])
                res.setdefault(d, {}).setdefault(c, {})[cl] = L["events"]
    return res


# --- contamination of MARKET-005/007 measurement offsets -------------------------------------------------
def episodes(events):
    out = {}
    for e in events:
        end = e["r"] + int(e["evolution"]["episode_end_s"] * S) + CONTAM_MARGIN
        out.setdefault(e["symbol"], []).append((e["r"], end))
    return out


def contaminated(eps, symbol, t):
    return any(a <= t <= b for a, b in eps.get(symbol, ()))


def contamination(recs, eps_by_det):
    """MARKET-007 grid means with and without legs whose entry or exit offset lies in a primary-cell widening
    episode (D1, D2 separately), and with the motivating instrument-times removed (reported separately)."""
    out = {}
    for pol in sorted({r["policy"] for r in recs}):
        for win in ("matched_1030_1530", "full_session"):
            for leg in ("selected", "placebo"):
                base = [r for r in recs if r["policy"] == pol and r["leg"] == leg
                        and (win == "full_session" or r["matched"])]
                for wname, sub in (("observer_weighted", base),
                                   ("unique_instrument_time", recon.unique_instrument_time(base))):
                    cell = {}
                    for en in recon.ENTRIES:
                        for ex in recon.EXITS:
                            k = "%d-%d" % (en, ex)
                            rows = [r for r in sub if r["retrospective"]["grid"][k]["status"] == "USABLE"]
                            mot = lambda r: motivating_selection(r["symbol"], r["p"])
                            variants = {"all_legs_reference": rows, "excluding_motivating": [r for r in rows if not mot(r)]}
                            for d, eps in eps_by_det.items():
                                bad = lambda r, eps=eps: (contaminated(eps, r["symbol"], r["p"] + en * S)
                                                          or contaminated(eps, r["symbol"], r["p"] + ex * S))
                                variants["excluding_census_" + d] = [r for r in rows if not bad(r)]
                                variants["excluding_census_%s_and_motivating" % d] = [r for r in rows
                                                                                      if not bad(r) and not mot(r)]
                                variants["contaminated_count_" + d] = sum(1 for r in rows if bad(r))
                            cell[k] = {}
                            for v, rr in variants.items():
                                if isinstance(rr, int):
                                    cell[k][v] = rr
                                    continue
                                g = [r["retrospective"]["grid"][k] for r in rr]
                                cell[k][v] = {"n": len(g),
                                              "mean_mid_bp": _r(_mean([x["mid_bp"] for x in g])),
                                              "mean_long_touch_bp": _r(_mean([x["long_touch_bp"] for x in g]))}
                    out.setdefault(pol, {}).setdefault(win, {}).setdefault(leg, {})[wname] = cell
    return out


# --- summaries -----------------------------------------------------------------------------------------
def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def _r(x, k=4):
    return None if x is None else round(x, k) + 0.0


def _q(v, p):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    return v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]


def dist(v):
    v = [x for x in v if x is not None]
    return {"n": len(v), "p25": _r(_q(v, 0.25)), "median": _r(_q(v, 0.5)), "p75": _r(_q(v, 0.75))}


def count_by(events, f):
    c = {}
    for e in events:
        k = str(f(e))
        c[k] = c.get(k, 0) + 1
    return dict(sorted(c.items()))


def summarize_list(events, opp_d, cell, cls, primary):
    ev = [e for e in events if not e["motivating_window"]]
    excl_clusters = {e["cluster"] for e in events if e["motivating_window"]}
    cl_ev = [e for e in ev if e["cluster"] not in excl_clusters]
    reps = {}
    for e in cl_ev:
        if e["cluster"] not in reps or e["r"] < reps[e["cluster"]]["r"]:
            reps[e["cluster"]] = e
    reps = list(reps.values())
    denom = opp_d["evaluable_updates"] if cls == "widening" else opp_d["contraction_feasible"][cell]
    out = {"evidentiary_events": len(ev), "events_in_motivating_windows": len(events) - len(ev),
           "evidentiary_clusters": len(reps), "opportunities": denom,
           "events_per_10k_opportunities": _r(1e4 * len(ev) / denom) if denom else None,
           "mechanically_infeasible": cls == "contraction" and denom == 0,
           "contraction_following_widening_candidate_60s": (sum(1 for e in ev if e.get("follows_widening_candidate_60s"))
                                                            if cls == "contraction" else None),
           "contraction_not_following_widening_60s": (sum(1 for e in ev if not e.get("follows_widening_candidate_60s"))
                                                       if cls == "contraction" else None),
           "cluster_size_symbols": count_by(reps, lambda e: e["cluster_size_symbols"]),
           "cluster_labels": count_by(reps, lambda e: e["cluster_label"]),
           "clusters_including_etf": sum(1 for e in reps if e["cluster_includes_etf"]),
           "by_symbol": count_by(ev, lambda e: e["symbol"]), "by_session_hour": count_by(ev, lambda e: e["session_hour"]),
           "by_side": count_by(ev, lambda e: e["side"]),
           "disp_bp": dist([e["disp_bp"] for e in ev]), "baseline_s0_bp": dist([e["s0_bp"] for e in ev]),
           "horizons_event_level": {}, "horizons_cluster_level": {}}
    for h in HORIZONS:
        for lvl, xs in (("horizons_event_level", ev), ("horizons_cluster_level", reps)):
            hs = [x["horizons"][str(h)] for x in xs]
            out[lvl][str(h)] = {"class_precedence": count_by(hs, lambda x: x["class"]),
                                "flags": {f: sum(1 for x in hs if x.get(f)) for f in
                                          ("recovered", "adjusted", "deteriorated", "still_displaced",
                                           "persistent_wide")},
                                "unobservable_states": count_by([x for x in hs if x["class"] == "UNOBSERVABLE"],
                                                                lambda x: x["state"])}
    if primary:
        for lvl, xs in (("event_level", ev), ("cluster_level", reps)):
            evo = [x["evolution"] for x in xs]
            out["evolution_" + lvl] = {
                "first_recovery_s": dist([x["first_recovery_s"] for x in evo]),
                "sustained_recovery_s": dist([x["sustained_recovery_s"] for x in evo]),
                "first_opposite_adjustment_s": dist([x["first_opposite_adjustment_s"] for x in evo]),
                "first_resolution_s": dist([x["first_resolution_s"] for x in evo]),
                "no_recovery_within_300s": sum(1 for x in evo if x["first_recovery_s"] is None),
                "no_sustained_recovery_within_300s": sum(1 for x in evo if x["sustained_recovery_s"] is None),
                "sustained_recovery_censored": sum(1 for x in evo if x["sustained_recovery_censored"]),
                "resolution_censored_300s": sum(1 for x in evo if x["resolution_censored_300s"]),
                "events_with_reentry_before_first_recovery": sum(1 for x in evo if x["displacement_reentries_before_first_recovery"]),
                "events_with_repeated_displacement_after_recovery": sum(1 for x in evo if x["repeated_displacements_after_first_recovery"]),
                "visible_on_1s_grid": sum(1 for x in evo if x["visible_on_1s_grid"]),
                "longest_unusable_run_s": dist([x["longest_unusable_run_s"] for x in evo]),
                "with_iex_trade_prints_until_end": sum(1 for x in evo if x["iex_trade_prints_until_end"])}
        ctl = [c for e in ev for c in e["controls"]]
        out["controls"] = {"drawn": len(ctl), "available": sum(1 for c in ctl if c["status"] == "AVAILABLE"),
                           "available_future_clean": sum(1 for c in ctl if c.get("future_clean")),
                           "unavailable_reasons": count_by([c for c in ctl if c["status"] != "AVAILABLE"],
                                                           lambda c: c["reason"]),
                           "events_with_no_available_control": sum(
                               1 for e in ev if not any(c["status"] == "AVAILABLE" for c in e["controls"]))}
        out["event_minus_control"] = {"primary_available_controls": _contrast(ev, False),
                                      "sensitivity_future_clean_controls": _contrast(ev, True)}
        out["economics_iex_displayed"] = _econ(ev)
    return out


def _contrast(ev, future_clean):
    out = {}
    for h in HORIZONS:
        diffs_sr, diffs_mid, n_unobs = [], [], 0
        for e in ev:
            fe = e["horizons"][str(h)]
            cs = [c["horizons"][str(h)] for c in e["controls"] if c["status"] == "AVAILABLE"
                  and (c["future_clean"] or not future_clean)]
            cs = [c for c in cs if c["usable"]]
            if fe["class"] == "UNOBSERVABLE" or not cs:
                n_unobs += 1
                continue
            diffs_sr.append(fe["spread_ratio"] - _mean([c["spread_ratio"] for c in cs]))
            diffs_mid.append(fe["abs_mid_change_bp"] - _mean([c["abs_mid_change_bp"] for c in cs]))
        out[str(h)] = {"n": len(diffs_sr), "not_comparable": n_unobs,
                       "mean_spread_ratio_diff": _r(_mean(diffs_sr)), "mean_abs_mid_change_diff_bp": _r(_mean(diffs_mid))}
    return out


def _econ(ev):
    out = {"label": "IEX-displayed, not executable-verified; CONSOLIDATED_UNKNOWN"}
    for k in ("30-330", "30-360", "60-330", "60-360"):
        g = [e["economics"][k] for e in ev if e["economics"][k]["status"] == "USABLE"]
        cg = [c["economics"][k] for e in ev for c in e["controls"] if c["status"] == "AVAILABLE"
              and c["economics"][k]["status"] == "USABLE"]
        out[k] = {"events_usable": len(g), "events_missing": len(ev) - len(g),
                  "events_mean_long_touch_bp": _r(_mean([x["long_touch_bp"] for x in g])),
                  "events_mean_mid_bp": _r(_mean([x["mid_bp"] for x in g])),
                  "controls_usable": len(cg), "controls_mean_long_touch_bp": _r(_mean([x["long_touch_bp"] for x in cg])),
                  "controls_mean_mid_bp": _r(_mean([x["mid_bp"] for x in cg]))}
    return out


def calibration(events_all):
    """Motivating-window events: calibration display only, excluded from every evidentiary figure."""
    rows = []
    for d, cells in events_all.items():
        for cl, evs in cells[PRIMARY].items():
            for e in evs:
                if e["motivating_window"]:
                    rows.append({"detector": d, "class": cl, "symbol": e["symbol"], "time": e["time"],
                                 "side": e["side"], "disp_bp": _r(e["disp_bp"]),
                                 "opposite_move_bp": _r(e["opposite_move_bp"]), "tol_bp": _r(e["tol_bp"]),
                                 "first_recovery_s": e["evolution"]["first_recovery_s"]})
    return {"label": "CALIBRATION ONLY - motivating events are outcome-selected and never evidence", "rows": rows}
