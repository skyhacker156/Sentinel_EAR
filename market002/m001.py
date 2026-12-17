"""MARKET-001-D C1/C2 episode labels, useful@30 and U counts (used to verify the C2 fixtures)."""
from .engine import S, KAPPA, HIST, q60


def _vol(sym, a, b):
    return sym.window(a, b, b + KAPPA)


def _event(rp, sym, a, b):
    return sym.halt_overlaps(a, b) or rp.gap_overlaps(a, b) or any(a < r <= b for r in rp.reconnects)


def episodes(rp, name, follow_end):
    """List of (onset, end) with end None if not observed by follow_end. Onset buckets need complete Q60."""
    sym = rp.syms[name]
    out = []
    a = rp.fx.session_start
    while a + 120 * S + KAPPA <= follow_end:
        if a < rp.reset_time(sym, a) + HIST or _event(rp, sym, a, a + 120 * S):
            a += 60 * S
            continue
        q_a, q_b = q60(sym, a), q60(sym, a + 60 * S)
        if _vol(sym, a, a + 60 * S)[1] >= 3 * q_a and _vol(sym, a + 60 * S, a + 120 * S)[1] >= 3 * q_b:
            b, end = a + 120 * S, None
            while b + 60 * S + KAPPA <= follow_end:
                if _event(rp, sym, b, b + 60 * S):
                    end = b
                    break
                if _vol(sym, b, b + 60 * S)[1] < 1.5 * q60(sym, b):
                    end = b
                    break
                b += 60 * S
            out.append((a, end))
            if end is None:
                break
            a = end
        else:
            a += 60 * S
    return out


def useful30(rp, name, p):
    """True / False, or None if censored."""
    sym = rp.syms[name]
    if _event(rp, sym, p, p + 30 * S):
        return None
    q = q60(sym, p)
    _, vol, _ = _vol(sym, p, p + 30 * S)
    n_f, vol_f, _ = _vol(sym, p + 20 * S, p + 30 * S)
    return bool(vol >= 1.5 * q and n_f >= 1 and vol_f >= 0.5 * q and sym.quote(p + 30 * S) is not None)


def u_counts(rp, arms, s0, s1, follow_end):
    """U per arm for alerts with p in [s0, s1); returns (U dict, per-alert detail)."""
    eps = {}
    detail = []
    credited = set()
    U = {a: 0 for a in arms}
    for seq in sorted(rp.alerts):
        a = rp.alerts[seq]
        if a["arm"] not in arms or not (s0 <= a["p"] < s1):
            continue
        n, p = a["symbol"], a["p"]
        if n not in eps:
            eps[n] = episodes(rp, n, follow_end)
        use = useful30(rp, n, p)
        match = None
        for (on, end) in eps[n]:
            if on - 60 * S <= p and (end is None or p < end):
                match = on
                break
        credit = False
        if use is not None and match is not None and (a["arm"], n, match) not in credited:
            credited.add((a["arm"], n, match))
            credit = True
        if credit and use:
            U[a["arm"]] += 1
        detail.append({"arm": a["arm"], "symbol": n, "p": p, "useful": use, "onset": match, "credited": credit})
    return U, detail
