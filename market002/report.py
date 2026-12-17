"""Pairwise matching, missingness and session-level reporting (MARKET-002-B C1 section 2, C2 section 3)."""
import math
from .engine import ARMS, S

PAIRS = (("RETAIN", "REMOVE"), ("REVERSE", "REMOVE"), ("RETAIN", "REVERSE"))
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093,
        20: 2.086, 25: 2.060, 30: 2.042}


def t975(df):
    if df in T975:
        return T975[df]
    keys = sorted(k for k in T975 if k <= df)
    return T975[keys[-1]] if df <= 30 else 1.96


def match(dx, dy, window=15 * S):
    """Deterministic matching. dx, dy: lists of dicts with keys p, symbol, seq.
    Returns (pairs [(x, y)], x_exclusive, y_exclusive)."""
    cands = []
    for x in dx:
        for y in dy:
            if x["symbol"] == y["symbol"] and abs(x["p"] - y["p"]) <= window:
                cands.append((abs(x["p"] - y["p"]), min(x["p"], y["p"]), x["symbol"], x["p"], x["seq"], y["seq"], x, y))
    cands.sort(key=lambda c: c[:6])
    mx, my, pairs = set(), set(), []
    for c in cands:
        x, y = c[6], c[7]
        if x["seq"] in mx or y["seq"] in my:
            continue
        mx.add(x["seq"])
        my.add(y["seq"])
        pairs.append((x, y))
    return pairs, [x for x in dx if x["seq"] not in mx], [y for y in dy if y["seq"] not in my]


def _val(d, key):
    o = d.get("outcome")
    return None if o is None else o.get(key)


def session_pair(decs, x_arm, y_arm, key="M"):
    """Session statistic D_s = mean_X - mean_Y over included decisions (paired exclusion), with diagnostics."""
    dx = [d for d in decs if d["arm"] == x_arm]
    dy = [d for d in decs if d["arm"] == y_arm]
    pairs, ex, ey = match(dx, dy)
    inc_x, inc_y, missing_paired = [], [], 0
    timing = 0.0
    for x, y in pairs:
        vx, vy = _val(x, key), _val(y, key)
        if vx is None or vy is None:
            missing_paired += 1
            continue
        inc_x.append(vx)
        inc_y.append(vy)
        timing += vx - vy
    miss_x = sum(1 for d in ex if _val(d, key) is None)
    miss_y = sum(1 for d in ey if _val(d, key) is None)
    sel_x = [_val(d, key) for d in ex if _val(d, key) is not None]
    sel_y = [_val(d, key) for d in ey if _val(d, key) is not None]
    inc_x += sel_x
    inc_y += sel_y
    rec = {"pair": x_arm + "-" + y_arm, "outcome": key, "concordant": len(pairs), "x_exclusive": len(ex),
           "y_exclusive": len(ey), "missing_paired": missing_paired, "missing_x_exclusive": miss_x,
           "missing_y_exclusive": miss_y, "selection_total": sum(sel_x) - sum(sel_y), "timing_total": timing,
           "n_x": len(inc_x), "n_y": len(inc_y), "D_s": None}
    if inc_x and inc_y:
        rec["D_s"] = sum(inc_x) / len(inc_x) - sum(inc_y) / len(inc_y)
    return rec


def decisions(rp):
    out = []
    for seq in sorted(rp.alerts):
        a = rp.alerts[seq]
        out.append({"seq": seq, "arm": a["arm"], "p": a["p"], "symbol": a["symbol"],
                    "outcome": a.get("outcome"), "placebo": a["placebo"], "placebo_out": a.get("placebo_out")})
    return out


def session_report(rp):
    decs = decisions(rp)
    rep = {"fixture": rp.fx.name, "et_date": rp.fx.et_date, "O3_actual_financial_outcomes": "none",
           "arms": {}, "pairs": [], "pending_at_end": sum(1 for d in decs if d["outcome"] is None)}
    for arm in ARMS:
        ds = [d for d in decs if d["arm"] == arm]
        res = [d for d in ds if d["outcome"] and d["outcome"]["M"] is not None]
        pl = [d["placebo_out"]["M"] for d in ds if d.get("placebo_out") and d["placebo_out"]["M"] is not None]
        rep["arms"][arm] = {"decisions": len(ds), "resolved_M": len(res),
                            "missing_M": sum(1 for d in ds if d["outcome"] and d["outcome"]["M"] is None),
                            "mean_M": (sum(d["outcome"]["M"] for d in res) / len(res)) if res else None,
                            "placebo_mean_M": (sum(pl) / len(pl)) if pl else None}
    for (x, y) in PAIRS:
        for key in ("M", "SA"):
            rep["pairs"].append(session_pair(decs, x, y, key))
    return rep


def aggregate(reports, pair, key="M"):
    """Mean of D_s over included sessions with a t interval on S'-1 degrees of freedom."""
    ds = [r["D_s"] for rep in reports for r in rep["pairs"] if r["pair"] == pair and r["outcome"] == key
          and r["D_s"] is not None]
    n = len(ds)
    out = {"pair": pair, "outcome": key, "sessions_included": n, "D": None, "half_width": None}
    if n == 0:
        return out
    m = sum(ds) / n
    out["D"] = m
    if n >= 2:
        sd = math.sqrt(sum((d - m) ** 2 for d in ds) / (n - 1))
        out["half_width"] = t975(n - 1) * sd / math.sqrt(n)
    return out
