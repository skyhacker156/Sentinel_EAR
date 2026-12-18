"""Pairwise matching, missingness and session-level reporting (MARKET-002-B C1 section 2, C2 section 3)."""
import math
from .engine import ARMS, ELL, ELLS, S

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


def _val(d, key, ell=ELL):
    o = (d.get("outcomes") or {}).get(ell)
    return None if o is None else o.get(key)


def _pval(d, key, ell=ELL):
    o = (d.get("placebo_outcomes") or {}).get(ell)
    return None if o is None else o.get(key)


def session_pair(decs, x_arm, y_arm, key="M", ell=ELL):
    """Session statistic D_s = mean_X - mean_Y over included decisions (paired exclusion), with diagnostics."""
    dx = [d for d in decs if d["arm"] == x_arm]
    dy = [d for d in decs if d["arm"] == y_arm]
    val = lambda d, k: _val(d, k, ell)
    pairs, ex, ey = match(dx, dy)
    inc_x, inc_y, missing_paired = [], [], 0
    timing = 0.0
    for x, y in pairs:
        vx, vy = val(x, key), val(y, key)
        if vx is None or vy is None:
            missing_paired += 1
            continue
        inc_x.append(vx)
        inc_y.append(vy)
        timing += vx - vy
    miss_x = sum(1 for d in ex if val(d, key) is None)
    miss_y = sum(1 for d in ey if val(d, key) is None)
    sel_x = [val(d, key) for d in ex if val(d, key) is not None]
    sel_y = [val(d, key) for d in ey if val(d, key) is not None]
    inc_x += sel_x
    inc_y += sel_y
    px = [_pval(d, key, ell) for d in dx if val(d, key) is not None and _pval(d, key, ell) is not None]
    py = [_pval(d, key, ell) for d in dy if val(d, key) is not None and _pval(d, key, ell) is not None]
    plc = (sum(px) / len(px) - sum(py) / len(py)) if px and py else None
    rec = {"pair": x_arm + "-" + y_arm, "outcome": key, "ell_s": ell // S, "concordant": len(pairs),
           "x_exclusive": len(ex), "discordant_resolved": len(sel_x) + len(sel_y),
           "placebo_diff": plc,
           "y_exclusive": len(ey), "missing_paired": missing_paired, "missing_x_exclusive": miss_x,
           "missing_y_exclusive": miss_y, "selection_total": sum(sel_x) - sum(sel_y), "timing_total": timing,
           "n_x": len(inc_x), "n_y": len(inc_y), "D_s": None}
    if inc_x and inc_y:
        rec["D_s"] = sum(inc_x) / len(inc_x) - sum(inc_y) / len(inc_y)
    missing = {}
    for arm, ds in ((x_arm, dx), (y_arm, dy)):
        miss = [d for d in ds if val(d, key) is None and (d.get("outcomes") or {}).get(ell) is not None]
        done = [d for d in ds if (d.get("outcomes") or {}).get(ell) is not None]
        missing[arm] = {"resolved_or_missing": len(done), "missing": len(miss),
                        "unexplained": sum(1 for d in miss if not d["outcomes"][ell].get("status"))}
    rec["missing_by_arm"] = missing
    return rec


def decisions(rp):
    out = []
    for seq in sorted(rp.alerts):
        a = rp.alerts[seq]
        out.append({"seq": seq, "arm": a["arm"], "p": a["p"], "symbol": a["symbol"],
                    "outcome": a.get("outcome"), "outcomes": a.get("outcomes", {}), "placebo": a["placebo"],
                    "placebo_out": a.get("placebo_out"), "placebo_outcomes": a.get("placebo_outcomes", {})})
    return out


def session_report(rp, window=None):
    """window: optional (s0, s1) local-microsecond scoring interval [s0, s1) for decisions."""
    decs = decisions(rp)
    if window is not None:
        decs = [d for d in decs if window[0] <= d["p"] < window[1]]
    rep = {"fixture": rp.fx.name, "et_date": rp.fx.et_date, "O3_actual_financial_outcomes": "none",
           "synthetic": bool(getattr(rp.fx, "synthetic", True)), "rule_version": rule_version(rp),
           "retrospective": bool(getattr(rp.fx, "retrospective", False)),
           "archive_seal": getattr(rp.fx, "archive_seal", None),
           "session_id": session_id(rp),
           "arms": {}, "pairs": [], "pending_at_end": sum(1 for d in decs if d["outcome"] is None),
           "window_us": list(window) if window is not None else None}
    for arm in ARMS:
        ds = [d for d in decs if d["arm"] == arm]
        res = [d for d in ds if d["outcome"] and d["outcome"]["M"] is not None]
        pl = [d["placebo_out"]["M"] for d in ds if d.get("placebo_out") and d["placebo_out"]["M"] is not None]
        rep["arms"][arm] = {"decisions": len(ds), "resolved_M": len(res),
                            "missing_M": sum(1 for d in ds if d["outcome"] and d["outcome"]["M"] is None),
                            "mean_M": (sum(d["outcome"]["M"] for d in res) / len(res)) if res else None,
                            "placebo_mean_M": (sum(pl) / len(pl)) if pl else None}
    for ell in ELLS:
        for (x, y) in PAIRS:
            for key in ("M", "SA"):
                rep["pairs"].append(session_pair(decs, x, y, key, ell))
    return rep


def session_id(rp):
    """Session identity: sha256(et_date | final ledger hash)."""
    import hashlib
    import json
    last = json.loads(rp.ledger.lines[-1])["hash"]
    return hashlib.sha256((rp.fx.et_date + "|" + last).encode("ascii")).hexdigest()


def rule_version(rp):
    """Hash of the frozen rule inputs recorded in the ledger header (excluding per-session fields)."""
    import hashlib
    import json
    h = json.loads(rp.ledger.lines[0])
    keep = {k: h[k] for k in ("spec_commit", "c1_commit", "c2_commit", "h_s", "ell_s", "ell_max_s", "kappa_s",
                              "fees_cents_per_side", "arms")}
    return hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()


def _rows(reports, pair, key, ell):
    return [r for rep in reports for r in rep["pairs"]
            if r["pair"] == pair and r["outcome"] == key and r.get("ell_s") == ell // S]


def aggregate(reports, pair, key="M", ell=ELL):
    """Mean of D_s over included sessions with a t interval on S'-1 degrees of freedom (no gating)."""
    ds = [r["D_s"] for r in _rows(reports, pair, key, ell) if r["D_s"] is not None]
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


# --- MARKET-002-B sections 7-8: evidence gate -------------------------------------------------------

MIN_SESSIONS = 20
MIN_DISCORDANT = 200
MAX_MISSING_RATE = 0.20
MAX_MISSING_GAP = 0.05


def synthetic_diagnostic(reports, pair, key="M", *, ell):
    """Ungated numbers, explicitly labelled. Never evidence."""
    out = aggregate(reports, pair, key, ell)
    out["label"] = "SYNTHETIC DIAGNOSTIC - not evidence; not a comparative result"
    out["ell_s"] = ell // S
    return out


def comparative_report(reports, pair, key="M", *, ell):
    """Gated comparative report: STOP, REFUSED_SYNTHETIC, RETROSPECTIVE_EXPLORATORY, INSUFFICIENT or REPORTABLE.
    ell must be given explicitly (30 or 60 seconds, in microseconds); there is no default."""
    if ell not in ELLS:
        raise ValueError("ell must be explicitly 30 s or 60 s (microseconds)")
    x_arm, y_arm = pair.split("-")
    base = {"pair": pair, "outcome": key, "ell_s": ell // S, "O3_actual_financial_outcomes": "none"}
    if not reports:
        return dict(base, status="INSUFFICIENT", reasons=["no sessions"])
    ids = [rep.get("session_id") for rep in reports]
    dates = [rep.get("et_date") for rep in reports]
    bad = [i for i in ids if not valid_session_id(i)]
    bad_dates = [d for d in dates if not valid_iso_date(d)]
    if bad or bad_dates or len(set(ids)) != len(ids) or len(set(dates)) != len(dates):
        return dict(base, status="STOP",
                    reasons=["invalid or duplicate session identity (lowercase 64-hex session_id and canonical "
                             "ISO et_date, each unique)"])
    if any(r.get("ell_s") not in (30, 60) for rep in reports for r in rep.get("pairs", [])):
        return dict(base, status="STOP", reasons=["comparison row without an explicit, valid ell_s (30 or 60)"])
    if any(not isinstance(rep.get("retrospective"), bool) for rep in reports):
        return dict(base, status="STOP", reasons=["session without an explicit retrospective classification"])
    per = [[r for r in rep.get("pairs", []) if r.get("pair") == pair and r.get("outcome") == key
            and r.get("ell_s") == ell // S] for rep in reports]
    if any(len(rows_s) != 1 for rows_s in per):
        return dict(base, status="STOP",
                    reasons=["each session must contain exactly one comparison row for this pair, outcome and "
                             "latency (missing or duplicate comparison identity)"])
    if any(rep.get("synthetic", True) for rep in reports):
        return dict(base, status="REFUSED_SYNTHETIC",
                    reasons=["synthetic sessions present; use synthetic_diagnostic"])
    if any(rep["retrospective"] for rep in reports):
        return dict(base, status="RETROSPECTIVE_EXPLORATORY",
                    reasons=["historical (retrospective) sessions are permanently excluded from the prospective "
                             "reliability gate; counts and labelled diagnostics only"],
                    counts={"sessions_supplied": len(reports),
                            "discordant_resolved": sum(r[0]["discordant_resolved"] for r in per),
                            "missing_by_arm": [r[0]["missing_by_arm"] for r in per]},
                    diagnostic=dict(_agg_rows([r[0] for r in per]),
                                    label="RETROSPECTIVE EXPLORATORY - not prospective evidence"))
    stop = []
    if len({rep.get("rule_version") for rep in reports}) != 1:
        stop.append("rule or constants changed across sessions")
    rows = [rows_s[0] for rows_s in per]
    tot = {a: [0, 0, 0] for a in (x_arm, y_arm)}       # decisions with outcome, missing, unexplained
    for r in rows:
        for a in (x_arm, y_arm):
            m = r["missing_by_arm"][a]
            tot[a][0] += m["resolved_or_missing"]
            tot[a][1] += m["missing"]
            tot[a][2] += m["unexplained"]
    rate = {a: (tot[a][1] / tot[a][0] if tot[a][0] else 1.0) for a in tot}
    if abs(rate[x_arm] - rate[y_arm]) > MAX_MISSING_GAP and (tot[x_arm][2] or tot[y_arm][2]):
        stop.append("arm missing-outcome rates differ by more than 5 points without a logged cause")
    ds = [r["D_s"] for r in rows if r["D_s"] is not None]
    if ds:
        pooled = sum(ds) / len(ds)
        adj = [r["D_s"] - r["placebo_diff"] for r in rows if r["D_s"] is not None and r["placebo_diff"] is not None]
        if pooled != 0 and adj:
            agree = sum(1 for v in adj if v != 0 and (v > 0) == (pooled > 0))
            if agree * 2 <= len(adj):
                stop.append("placebo-adjusted session signs inconsistent with the pooled effect in a majority")
    counts = {"sessions_included": len(ds), "sessions_supplied": len(reports),
              "discordant_resolved": sum(r["discordant_resolved"] for r in rows if r["D_s"] is not None),
              "discordant_in_excluded_sessions": sum(r["discordant_resolved"] for r in rows if r["D_s"] is None),
              "missing_rate": rate}
    if counts["sessions_included"] > len(set(ids)):
        stop.append("included sessions exceed unique supplied sessions")
    if stop:
        return dict(base, status="STOP", reasons=stop, counts=counts)
    need = []
    if len(ds) < MIN_SESSIONS:
        need.append("sessions %d < %d" % (len(ds), MIN_SESSIONS))
    if counts["discordant_resolved"] < MIN_DISCORDANT:
        need.append("discordant resolved %d < %d" % (counts["discordant_resolved"], MIN_DISCORDANT))
    for a in rate:
        if rate[a] >= MAX_MISSING_RATE:
            need.append("%s missing rate %.3f >= 0.20" % (a, rate[a]))
    if need:
        return dict(base, status="INSUFFICIENT", reasons=need, counts=counts)
    agg = _agg_rows(rows)
    return dict(base, status="REPORTABLE", counts=counts, D=agg["D"], half_width=agg["half_width"],
                note="realized interval only; not detection power")


def valid_session_id(v):
    import re
    return isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) is not None


def valid_iso_date(v):
    import re
    from datetime import date
    if not (isinstance(v, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", v)):
        return False
    try:
        return date.fromisoformat(v).isoformat() == v
    except ValueError:
        return False


def _agg_rows(rows):
    ds = [r["D_s"] for r in rows if r["D_s"] is not None]
    n = len(ds)
    out = {"D": None, "half_width": None}
    if n:
        m = sum(ds) / n
        out["D"] = m
        if n >= 2:
            sd = math.sqrt(sum((d - m) ** 2 for d in ds) / (n - 1))
            out["half_width"] = t975(n - 1) * sd / math.sqrt(n)
    return out
