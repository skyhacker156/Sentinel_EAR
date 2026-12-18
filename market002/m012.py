"""MARKET-012 temporal decay and mechanism falsification (retrospective exploratory; one IEX session).

Question: does apparent quote instability persist beyond observable recovery, or is the MARKET-011 association
explained by mechanical oscillation, quiet-control selection, recovery-conditioned selection, threshold or
baseline dependence, pseudoreplication, IEX-specific quoting, matching inadequacy, or activity/prior-volatility
confounding?

All quotes are IEX top of book (receipt = exchange timestamp). Descriptions are of observable quote changes only;
nothing infers cancellation, execution, NBBO behaviour or intent.

Frozen design (MARKET-012_PROTOCOL.md):
  * cases     MARKET-008 frozen detections (k4_f10, widening, motivating windows excluded) with a first recovery
              (census.evolve). D1 and D2 analysed separately.
  * anchors   recovery anchor t = first recovery update; delays d in {0, 0.1, 0.5, 1, 5, 10, 30, 60} s; each
              window is (t+d, t+d+1 s], re-anchored at the as-of quote at t+d. Detection anchor r+d is a
              case-side sensitivity for recovery-conditioned selection.
  * measures  same-side outward, opposite-side outward, |midpoint|, spread widening (bp of anchor midpoint);
              thresholds 2, 5 (primary), 10 bp. A window is censored unless the anchor is USABLE, every update in
              the window is USABLE, the as-of quote at the window end is USABLE, and no halt overlaps.
  * stability unconditional (all windows) and conditional on the same side staying within max(anchor spread,
              $0.01) of its d = 0 anchor price, continuously observable from the anchor to t+d.
  * controls  C0 MARKET-011 controls reproduced (reference; quiet by construction);
              C1 unrestricted: nearest earlier usable update, same symbol and dollar spread, outside detected
                 displacement episodes, whose longest follow-up (60 s + 1 s) ends >= 1 s before the case onset;
              C2 C1 plus prior-instability matching: same prior-60 s widening-candidate bucket, and prior 5 s update
                 count, prior-60 s spread excursion and prior-60 s midpoint range each within a factor of two.
  * inference effective counts (events, MARKET-008 clusters, symbols); cluster bootstrap (1,000 resamples of
              MARKET-008 clusters, fixed seed) for the primary paired difference; one session only.
"""
import bisect
import hashlib
import random
from statistics import median

from . import census, recon
from .engine import FRESH, S

CELL = "k4_f10"
DETECTORS = ("D1", "D2")
DELAYS_US = (0, 100_000, 500_000, 1_000_000, 5_000_000, 10_000_000, 30_000_000, 60_000_000)
WINDOW = S
THRESHOLDS = (2, 5, 10)
PRIMARY_THR = 5
TICK = 0.01
LOOKBACK = 900 * S
MARGIN = S
MIN_LEAD = DELAYS_US[-1] + WINDOW + MARGIN       # C1/C2: control follow-up ends >= 1 s before the case onset
RATIO = 2.0
BOOT_B = 1000
BOOT_SEED = "MARKET-012"
CONTROL_SETS = ("C0", "C1", "C2")
MIN_PAIRS = 20                                    # per delay, for the decision rule
LONG_DELAYS = ("5s", "10s", "30s", "60s")
MEASURES = ("same", "opposite", "mid", "spread")
M011_EXPECTED = {"D1": {"primary": (397, 289, 116), "activity_matched": (387, 280, 107)},
                 "D2": {"primary": (473, 372, 134), "activity_matched": (464, 366, 132)}}


def dkey(d):
    return "%gs" % (d / S)


def cand_bucket(n):
    return "0" if n == 0 else "1" if n == 1 else "2-3" if n <= 3 else "4+"


# --- measurement -----------------------------------------------------------------------------------------
def window(sym, a, side, level=None):
    """Observable quote changes in (a, a + 1 s] relative to the as-of quote at a (re-anchored)."""
    q = recon.quote_state(sym, a)
    if q["state"] != "USABLE":
        return {"status": "ANCHOR_" + q["state"]}
    if sym.halt_overlaps(a, a + WINDOW):
        return {"status": "HALT"}
    oside = "bid" if side == "ask" else "ask"
    sg, so = (1 if side == "ask" else -1), (1 if oside == "ask" else -1)
    m0, sp0 = q["mid"], q["ask"] - q["bid"]
    same = opp = mid = spr = 0.0
    reached = False
    n = 0
    qt = sym.qt
    i = bisect.bisect_right(qt, a)
    while i < len(qt) and qt[i] <= a + WINDOW:
        u = qt[i]
        v = recon.quote_state(sym, u)
        if v["state"] != "USABLE":
            return {"status": "CENSORED_UNUSABLE_UPDATE"}
        n += 1
        same = max(same, sg * (v[side] - q[side]) * 1e4 / m0)
        opp = max(opp, so * (v[oside] - q[oside]) * 1e4 / m0)
        mid = max(mid, abs(v["mid"] - m0) * 1e4 / m0)
        spr = max(spr, ((v["ask"] - v["bid"]) - sp0) * 1e4 / m0)
        if level is not None and sg * (v[side] - level) >= -1e-9:
            reached = True
        i = bisect.bisect_right(qt, u)
    if recon.quote_state(sym, a + WINDOW)["state"] != "USABLE":
        return {"status": "CENSORED_STALE_AT_END"}
    out = {"status": "OK", "same": same, "opposite": opp, "mid": mid, "spread": spr, "updates": n,
           "anchor_spread_bp": sp0 * 1e4 / m0}
    if level is not None:
        out["reached_detection_level"] = reached
    return out


def stable_through(sym, t0, a, side):
    """Same side within max(anchor spread, $0.01) of its price at t0, continuously observable over [t0, a]."""
    q0 = recon.quote_state(sym, t0)
    if q0["state"] != "USABLE":
        return False
    if a <= t0:
        return True
    if sym.halt_overlaps(t0, a):
        return False
    ref, tol = q0[side], max(q0["ask"] - q0["bid"], TICK)
    qt = sym.qt
    i, last = bisect.bisect_right(qt, t0), t0
    while i < len(qt) and qt[i] <= a:
        u = qt[i]
        if u - last > FRESH:
            return False
        v = recon.quote_state(sym, u)
        if v["state"] != "USABLE" or abs(v[side] - ref) > tol:
            return False
        last, i = u, bisect.bisect_right(qt, u)
    if a - last > FRESH:
        return False
    v = recon.quote_state(sym, a)
    return v["state"] == "USABLE" and abs(v[side] - ref) <= tol


# --- prior features (information at the anchor second only) ----------------------------------------------
class Features:
    def __init__(self, ctx, hits):
        self.ctx, self.hits, self._mr = ctx, hits, {}

    def midrange(self, n, x):
        start, end = -(-(x - census.BASE) // S) * S, ((x - S) // S) * S
        key = (n, start, end)
        if key not in self._mr:
            mids = [s["mid"] for s in (self.ctx.sec_state(n, t) for t in range(start, end + S, S))
                    if s["state"] == "USABLE"]
            self._mr[key] = (1e4 * (max(mids) - min(mids)) / median(mids)) if mids else None
        return self._mr[key]

    def at(self, n, x):
        sym = self.ctx.syms[n]
        q = recon.quote_state(sym, x)
        base = self.ctx.baseline(n, x)
        h = self.hits.get(n, [])
        f = {"usable": q["state"] == "USABLE", "baseline_valid": base["valid"],
             "prior5s_updates": bisect.bisect_left(sym.qt, x) - bisect.bisect_left(sym.qt, x - 5 * S),
             "prior60s_candidates": bisect.bisect_right(h, x) - bisect.bisect_left(h, x - census.BASE)}
        if f["usable"]:
            f["spread"] = round(q["ask"] - q["bid"], 6)
            f["spread_bp"] = 1e4 * (q["ask"] - q["bid"]) / q["mid"]
        if base["valid"]:
            f["spread_excursion"] = base["spread_max_bp"] / base["s0_bp"] if base["s0_bp"] > 0 else None
            f["midrange_bp"] = self.midrange(n, x)
        return f


def within(a, b, floor=1.0):
    if a is None or b is None:
        return False
    return max(a + floor, b + floor) <= RATIO * min(a + floor, b + floor)


# --- cases -------------------------------------------------------------------------------------------------
def cases(ctx, frozen, d):
    out, excluded = [], {"motivating_window": 0, "no_first_recovery_300s": 0, "window_after_archive_end": 0}
    for e in frozen["lists"][d][CELL]["widening"]["events"]:
        if e["motivating_window"]:
            excluded["motivating_window"] += 1
            continue
        ev = census.evolve(ctx, e)
        if ev["first_recovery_s"] is None:
            excluded["no_first_recovery_300s"] += 1
            continue
        t = e["r"] + round(ev["first_recovery_s"] * S)
        if t + S > ctx.fx.end or census.in_motivating(e["symbol"], t):
            excluded["window_after_archive_end"] += 1
            continue
        k8 = e["disp_bp"] >= max(8 * e["s0_bp"], 20.0)
        out.append({"e": e, "t": t, "evolve": ev, "nested_k8_f20": k8})
    return out, excluded


def episode_intervals(ctx, frozen, d, case_list):
    """Detected displacement episodes [onset, first recovery + 1 s] (or onset + 300 s) per symbol."""
    rec = {c["e"]["id"]: c["t"] for c in case_list}
    iv = {}
    for e in frozen["lists"][d][CELL]["widening"]["events"]:
        end = rec.get(e["id"])
        end = (end + S) if end is not None else e["r"] + census.EPISODE_MAX
        iv.setdefault(e["symbol"], []).append((e["r"], end))
    return iv


def merge(iv):
    """Per symbol: sorted, merged intervals (starts list, ends list) for O(log n) membership."""
    out = {}
    for n, xs in iv.items():
        m = []
        for a, b in sorted(xs):
            if m and a <= m[-1][1]:
                m[-1][1] = max(m[-1][1], b)
            else:
                m.append([a, b])
        out[n] = ([a for a, _ in m], [b for _, b in m])
    return out


def inside(iv, n, x):
    if n not in iv:
        return False
    if isinstance(iv[n], tuple):
        st, en = iv[n]
        i = bisect.bisect_right(st, x) - 1
        return i >= 0 and x <= en[i]
    return any(a <= x <= b for a, b in iv[n])


_MOT = {}


def motivating(n, x):
    if not _MOT:
        for s_, a, b in census.motivating_windows():
            _MOT.setdefault(s_, []).append((a, b))
    return any(a <= x <= b for a, b in _MOT.get(n, ()))


# --- C0: MARKET-011 controls, reproduced line for line (reference/market011_local.py) ---------------------
def m011_pool(ctx, raw):
    pool = {}
    for n, sym in ctx.syms.items():
        hits = sorted(e["r"] for d in ("D1", "D2") for e in raw[d]["k4_f10"]["widening"] if e["symbol"] == n)
        j = bisect.bisect_left(sym.qt, ctx.lo + 60 * S)
        while j < len(sym.qt) and sym.qt[j] <= ctx.hi:
            t = sym.qt[j]
            j = bisect.bisect_right(sym.qt, t)
            h = bisect.bisect_right(hits, t)
            if h and hits[h - 1] >= t - 60 * S:
                continue
            if census.in_motivating(n, t) or not ctx.usable_update(n, j - 1):
                continue
            if not ctx.baseline(n, t)["valid"]:
                continue
            q = recon.quote_state(sym, t)
            if q["state"] != "USABLE":
                continue
            b = bisect.bisect_left(sym.qt, t) - bisect.bisect_left(sym.qt, t - 5 * S)
            pool.setdefault((n, round(q["ask"] - q["bid"], 6)), []).append((t, b))
    return pool


def m011_pairs(cases_tl, pool, ctx, activity):
    """Same order, eligibility and greedy rule as MARKET-011 match(); returns the pairs themselves."""
    used, pairs = set(), []
    for t, e in sorted(cases_tl, key=lambda p: (p[0], p[1]["r"])):
        n = e["symbol"]
        sym = ctx.syms[n]
        q = recon.quote_state(sym, t)
        w = round(q["ask"] - q["bid"], 6)
        a = bisect.bisect_left(sym.qt, t) - bisect.bisect_left(sym.qt, t - 5 * S)
        L = pool.get((n, w), [])
        i = bisect.bisect_left(L, (e["r"] - S,)) - 1
        while i >= 0:
            u, b = L[i]
            i -= 1
            if u < t - 900 * S:
                break
            if activity and max(a + 1, b + 1) > 2 * min(a + 1, b + 1):
                continue
            if any((n, j) in used for j in range(u // S - 1, u // S + 2)):
                continue
            used.add((n, u // S))
            pairs.append((n, t, u, e["side"], a, b, e["id"]))
            break
    return pairs


def m011_path(sym, t, side):
    """MARKET-011 path(): peak same-side outward move in (t, t + 1 s]; None if anything unusable."""
    q = recon.quote_state(sym, t)
    if q["state"] != "USABLE" or sym.halt_overlaps(t, t + S):
        return None
    sign = 1 if side == "ask" else -1
    i = bisect.bisect_right(sym.qt, t)
    peak = 0
    while i < len(sym.qt) and sym.qt[i] <= t + S:
        u = sym.qt[i]
        v = recon.quote_state(sym, u)
        if v["state"] != "USABLE":
            return None
        peak = max(peak, sign * (v[side] - q[side]) * 10000 / q["mid"])
        i = bisect.bisect_right(sym.qt, u)
    return peak


def m011_counts(ctx, pairs):
    rows = [(m011_path(ctx.syms[n], t, s), m011_path(ctx.syms[n], u, s)) for n, t, u, s, a, b, _ in pairs]
    good = [r for r in rows if None not in r]
    return (len(rows), sum(1 for x, _ in good if x >= 5), sum(1 for _, y in good if y >= 5))


# --- C1 / C2 ----------------------------------------------------------------------------------------------
def match_new(ctx, case_list, feats, iv, cset):
    """Nearest earlier control update; unrestricted on prior detections (C1) or prior-instability matched (C2).
    Unmatched cases are reported with the last failing criterion, never replaced."""
    used, out = set(), {}
    miv = merge(iv)
    for c in sorted(case_list, key=lambda c: (c["t"], c["e"]["r"])):
        e, n = c["e"], c["e"]["symbol"]
        sym = ctx.syms[n]
        cf = c["features"]
        if not cf["usable"] or (cset == "C2" and not cf["baseline_valid"]):
            out[e["id"]] = {"status": "UNMATCHED", "reason": "case_anchor_features_unavailable"}
            continue
        hi, lo = e["r"] - MIN_LEAD, e["r"] - LOOKBACK
        k = bisect.bisect_right(sym.qt, hi) - 1
        found, reason = None, "no_candidate_update_in_lookback"
        while k >= 0 and sym.qt[k] >= lo:
            u = sym.qt[k]
            k0 = bisect.bisect_left(sym.qt, u)
            kk = bisect.bisect_right(sym.qt, u) - 1
            k = k0 - 1
            if motivating(n, u) or inside(miv, n, u) or not ctx.usable_update(n, kk):
                reason = "candidates_in_episodes_motivating_or_unusable"
                continue
            q = recon.quote_state(sym, u)
            if q["state"] != "USABLE" or round(q["ask"] - q["bid"], 6) != cf["spread"]:
                reason = "no_same_dollar_spread"
                continue
            if any((n, j) in used for j in range(u // S - 1, u // S + 2)):
                continue
            f = feats.at(n, u)
            if cset == "C2":
                if not f["baseline_valid"]:
                    reason = "control_baseline_invalid"
                    continue
                if cand_bucket(f["prior60s_candidates"]) != cand_bucket(cf["prior60s_candidates"]):
                    reason = "prior_instability_bucket"
                    continue
                if not within(f["prior5s_updates"], cf["prior5s_updates"]):
                    reason = "prior5s_activity"
                    continue
                if not within(f["spread_excursion"], cf["spread_excursion"], floor=0.0):
                    reason = "spread_excursion"
                    continue
                if not within(f["midrange_bp"], cf["midrange_bp"]):
                    reason = "prior_midrange"
                    continue
            found = (u, f)
            break
        if found is None:
            out[e["id"]] = {"status": "UNMATCHED", "reason": reason}
            continue
        u, f = found
        used.add((n, u // S))
        out[e["id"]] = {"status": "MATCHED", "u": u, "features": f}
    return out


# --- per-pair measurement ---------------------------------------------------------------------------------
def measure_case(ctx, c):
    e, sym = c["e"], ctx.syms[c["e"]["symbol"]]
    level = e[e["side"]]                                    # displaced same-side price at detection
    rec, det = {}, {}
    for d in DELAYS_US:
        w = window(sym, c["t"] + d, e["side"], level)
        w["stable"] = stable_through(sym, c["t"], c["t"] + d, e["side"])
        rec[dkey(d)] = w
        det[dkey(d)] = window(sym, e["r"] + d, e["side"])
    return rec, det


def measure_control(ctx, n, u, side, onset):
    sym = ctx.syms[n]
    out = {}
    for d in DELAYS_US:
        if u + d + WINDOW >= onset:                          # follow-up must end before the case onset
            out[dkey(d)] = {"status": "CONTAMINATED_BY_CASE_ONSET"}
            continue
        w = window(sym, u + d, side)
        w["stable"] = stable_through(sym, u, u + d, side)
        out[dkey(d)] = w
    return out


# --- aggregation -------------------------------------------------------------------------------------------
def _mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def _r(x, k=4):
    return None if x is None else round(x, k) + 0.0


def boot_ci(rows, thr, seed):
    """Cluster bootstrap of the paired difference in rates (case - control) at thr; rows: (cluster, x, y)."""
    by = {}
    for cl, x, y in rows:
        s = by.setdefault(cl, [0, 0])
        s[0] += (x >= thr) - (y >= thr)
        s[1] += 1
    keys = sorted(by, key=str)
    if len(keys) < 2:
        return None
    rng = random.Random(int.from_bytes(hashlib.sha256(seed.encode()).digest()[:8], "big"))
    vals = []
    for _ in range(BOOT_B):
        sd = sn = 0
        for _ in keys:
            s = by[keys[rng.randrange(len(keys))]]
            sd += s[0]
            sn += s[1]
        vals.append(100.0 * sd / sn)
    vals.sort()
    return [_r(vals[int(0.025 * BOOT_B)], 2), _r(vals[int(0.975 * BOOT_B) - 1], 2)]


def contrast(pairs, anchor, dk, cond, seed, boot=True):
    """pairs: list of dicts with case/ctrl measurements per anchor/delay. Returns paired summary."""
    rows, cens_case, cens_ctrl, unstable = [], {}, {}, 0
    for p in pairs:
        a = p["case_" + anchor][dk]
        b = p["ctrl"][dk]
        if a["status"] != "OK" or b["status"] != "OK":
            if a["status"] != "OK":
                cens_case[a["status"]] = cens_case.get(a["status"], 0) + 1
            if b["status"] != "OK":
                cens_ctrl[b["status"]] = cens_ctrl.get(b["status"], 0) + 1
            continue
        if cond == "stable" and not (a.get("stable") and b.get("stable")):
            unstable += 1
            continue
        rows.append((p, a, b))
    out = {"pairs_considered": len(pairs), "usable_pairs": len(rows), "censored_case": cens_case,
           "censored_control": cens_ctrl, "excluded_not_stable": unstable if cond == "stable" else None,
           "effective_events": len({p["id"] for p, _, _ in rows}),
           "effective_clusters": len({p["cluster"] for p, _, _ in rows}),
           "symbols": len({p["symbol"] for p, _, _ in rows})}
    if not rows:
        return out
    n = len(rows)
    for m in MEASURES:
        mo = {}
        for k in THRESHOLDS:
            x = sum(1 for _, a, _ in rows if a[m] >= k)
            y = sum(1 for _, _, b in rows if b[m] >= k)
            mo["%dbp" % k] = {"case": x, "control": y, "case_pct": _r(100.0 * x / n, 2),
                              "control_pct": _r(100.0 * y / n, 2), "delta_pp": _r(100.0 * (x - y) / n, 2),
                              "case_only": sum(1 for _, a, b in rows if a[m] >= k > b[m]),
                              "control_only": sum(1 for _, a, b in rows if b[m] >= k > a[m])}
        mo["median_case_bp"] = _r(median(a[m] for _, a, _ in rows))
        mo["median_control_bp"] = _r(median(b[m] for _, _, b in rows))
        out[m] = mo
    if boot:
        out["same"]["%dbp" % PRIMARY_THR]["cluster_bootstrap_95"] = boot_ci(
            [(p["cluster"], a["same"], b["same"]) for p, a, b in rows], PRIMARY_THR, seed)
    if anchor == "recovery":
        lv = [a for _, a, _ in rows if a["same"] >= PRIMARY_THR]
        out["mechanical_oscillation"] = {
            "case_windows_reaching_detection_level": sum(1 for _, a, _ in rows if a.get("reached_detection_level")),
            "case_windows_same_ge_primary": len(lv),
            "of_which_reaching_detection_level": sum(1 for a in lv if a.get("reached_detection_level"))}
    return out


def smd(a, b):
    a, b = [x for x in a if x is not None], [x for x in b if x is not None]
    if len(a) < 2 or len(b) < 2:
        return None
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    s = ((va + vb) / 2) ** 0.5
    return _r((ma - mb) / s, 3) if s > 0 else None


FEATURES = ("spread_bp", "prior5s_updates", "prior60s_candidates", "spread_excursion", "midrange_bp")


def adequacy(case_list, pairs, matches):
    cf = {c["e"]["id"]: c["features"] for c in case_list}
    matched = [p for p in pairs]
    out = {"cases": len(case_list), "matched": len(matched), "unmatched": len(case_list) - len(matched),
           "unmatched_reasons": {}, "smd_case_minus_control": {}, "matched_vs_unmatched_case_means": {}}
    for cid, m in matches.items():
        if m["status"] != "MATCHED":
            out["unmatched_reasons"][m["reason"]] = out["unmatched_reasons"].get(m["reason"], 0) + 1
    ids = {p["id"] for p in matched}
    for f in FEATURES:
        out["smd_case_minus_control"][f] = smd([cf[p["id"]].get(f) for p in matched],
                                               [p["ctrl_features"].get(f) for p in matched])
        out["matched_vs_unmatched_case_means"][f] = [
            _r(_mean([cf[i].get(f) for i in ids])),
            _r(_mean([v.get(f) for k, v in cf.items() if k not in ids]))]
    out["median_case_minus_control_gap_s"] = _r(median((p["t"] - p["u"]) / S for p in matched)) if matched else None
    return out


def verdict(det_out):
    """MARKET-012_PROTOCOL decision rule, applied mechanically to one detector's results."""
    co = det_out["control_sets"]
    g = lambda z: z.get("same", {}).get("%dbp" % PRIMARY_THR, {})
    c2 = co["C2"]
    flags = {}
    thin = [dk for dk in LONG_DELAYS if c2["recovery"][dk]["unconditional"]["usable_pairs"] < MIN_PAIRS
            or c2["recovery"][dk]["stable"]["usable_pairs"] < MIN_PAIRS]
    flags["c2_delays_below_min_pairs"] = thin
    pos = all((g(c2["recovery"][dk]["unconditional"]).get("delta_pp") or 0) > 0 for dk in LONG_DELAYS)
    ci = all(((g(c2["recovery"][dk]["unconditional"]).get("cluster_bootstrap_95") or [0, 0])[0] or 0) > 0
             for dk in LONG_DELAYS)
    stab = all((g(c2["recovery"][dk]["stable"]).get("delta_pp") or 0) > 0 for dk in LONG_DELAYS)
    nn = all((g(c2["excluding_NVDA"][dk]["unconditional"]).get("delta_pp") or 0) > 0 for dk in LONG_DELAYS)
    osc = []
    for dk in LONG_DELAYS:
        mo = c2["recovery"][dk]["unconditional"].get("mechanical_oscillation", {})
        n = mo.get("case_windows_same_ge_primary", 0)
        osc.append(n == 0 or mo.get("of_which_reaching_detection_level", 0) / n < 0.5)
    flags.update(c2_long_delays_positive=pos, c2_long_delays_ci_excludes_zero=ci, c2_stable_positive=stab,
                 c2_excluding_NVDA_positive=nn, not_carried_by_detection_level_returns=all(osc))
    d0 = lambda cs: g(co[cs]["recovery"]["0s"]["unconditional"]).get("delta_pp")
    flags["delta_pp_at_0s"] = {cs: d0(cs) for cs in CONTROL_SETS}
    if thin:
        v = "INCONCLUSIVE (too few matched usable C2 pairs at delays >= 5 s)"
    elif pos and ci and stab and nn and all(osc):
        v = "NOT_FALSIFIED (single-session description only)"
    else:
        v = "PERSISTENCE_NOT_SUPPORTED (clustering or within-episode oscillation not excluded)"
    return {"verdict": v, "criteria": flags}
