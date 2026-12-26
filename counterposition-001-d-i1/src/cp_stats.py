"""Protocol section 4: exact conventions for every statistic. Undefined values are objects, never numbers."""
import math

import numpy as np

import cp_const as C


class Undefined:
    """Protocol 4.3. Any comparison raises, so an undefined value cannot decide anything by accident."""

    def __init__(self, cause):
        self.cause = cause

    def _no(self, *_):
        raise TypeError("comparison with an undefined statistic")

    __lt__ = __le__ = __gt__ = __ge__ = __float__ = __bool__ = _no

    def __repr__(self):
        return "UNDEFINED:" + self.cause


def defined(x):
    return not isinstance(x, Undefined)


def finite(x):
    """A nonfinite float becomes undefined; everything else is unchanged."""
    return Undefined("NONFINITE") if isinstance(x, float) and not math.isfinite(x) else x


def fsum(xs):
    """Correctly rounded sum, or None if it is not a finite double."""
    try:
        v = math.fsum(xs)
    except (OverflowError, ValueError):
        return None
    return v if math.isfinite(v) else None


def mean(xs):
    if not xs:
        return Undefined("EMPTY_SET")
    total = fsum(xs)
    return Undefined("NONFINITE") if total is None else total / len(xs)


def clustered_se(psi):
    """psi: (session, influence) pairs in event order."""
    by = {}
    for s, p in psi:
        by.setdefault(s, []).append(p)
    if len(by) < 2:
        return Undefined("SINGLE_CLUSTER")
    sums = [fsum(v) for v in by.values()]
    if any(x is None for x in sums):
        return Undefined("SE_NONFINITE")
    var = fsum([x * x for x in sums])
    if var is None:
        return Undefined("SE_NONFINITE")
    se = math.sqrt(var)
    return Undefined("SE_ZERO") if se <= C.SE_ZERO else se


def t_ratio(est, se):
    if not defined(est):
        return est
    if not defined(se):
        return Undefined("SE_INVALID")
    t = est / se
    return t if math.isfinite(t) else Undefined("NONFINITE")


def mean_test(ys, sess):
    m = mean(ys)
    if not defined(m):
        return {"mean": m, "se": Undefined("MEAN_UNDEFINED"), "t": m}
    n = len(ys)
    se = clustered_se([(s, (y - m) / n) for y, s in zip(ys, sess)])
    return {"mean": m, "se": se, "t": t_ratio(m, se)}


def contrast_test(ys, sess, fail):
    """Failures minus holds, with within-session covariance between the two groups kept."""
    c = [y for y, f in zip(ys, fail) if f]
    h = [y for y, f in zip(ys, fail) if not f]
    mc, mh = mean(c), mean(h)
    for m in (mc, mh):
        if not defined(m):
            return {"mean": m, "se": Undefined("MEAN_UNDEFINED"), "t": m}
    est = mc - mh
    if not math.isfinite(est):
        u = Undefined("NONFINITE")
        return {"mean": u, "se": Undefined("MEAN_UNDEFINED"), "t": u}
    # A group inside one session sums to zero there. With both groups so confined the SE is zero by construction.
    if all(len({s for s, g in zip(sess, fail) if bool(g) is want}) < 2 for want in (True, False)):
        u = Undefined("SINGLE_CLUSTER")
        return {"mean": est, "se": u, "t": t_ratio(est, u)}
    se = clustered_se([(s, (y - mc) / len(c) if f else -(y - mh) / len(h)) for y, s, f in zip(ys, sess, fail)])
    return {"mean": est, "se": se, "t": t_ratio(est, se)}


def percentile(values, permille):
    """Linear interpolation, h = (n-1)p, with h split in exact integers."""
    if not values:
        return Undefined("EMPTY_SET")
    if not all(map(math.isfinite, values)):
        return Undefined("NONFINITE")
    x = sorted(values)
    i, rem = divmod((len(x) - 1) * permille, 1000)
    return finite(x[i] + rem / 1000 * (x[i + 1] - x[i])) if rem else x[i]


def random_control(up, mean_c, chunk=100):
    """Row r is draw r, column i is failure i. Chunked by rows; identical to one (10000, n) array."""
    if not up:
        return {"p975": Undefined("EMPTY_SET"), "rank": Undefined("EMPTY_SET")}
    base, rng, draws = np.asarray(up, dtype=np.float64), np.random.default_rng(C.SEED), []
    for start in range(0, C.DRAWS, chunk):
        r = rng.integers(0, 2, size=(min(chunk, C.DRAWS - start), len(up)), dtype=np.int64)
        for row in ((2 * r - 1) * base).tolist():
            m = mean(row)
            if not defined(m):
                return {"p975": Undefined("NONFINITE_DRAW"), "rank": Undefined("NONFINITE_DRAW")}
            draws.append(m)
    rank = sum(x < mean_c for x in draws) if defined(mean_c) else Undefined("MEAN_UNDEFINED")
    return {"p975": percentile(draws, 975), "rank": rank}


def halves(ys, sess, n_sessions):
    cut = (n_sessions + 1) // 2
    return (mean([y for y, s in zip(ys, sess) if s < cut]),
            mean([y for y, s in zip(ys, sess) if s >= cut]))


def trimmed(ys, sess):
    by = {}
    for y, s in zip(ys, sess):
        by.setdefault(s, []).append(y)
    sums = {s: fsum(v) for s, v in by.items()}
    if any(v is None for v in sums.values()):
        return Undefined("NONFINITE")
    order = sorted(sums, key=lambda s: (-sums[s], s))      # largest first; earlier date first on ties
    drop = set(order[:(len(order) + 99) // 100])
    return mean([y for y, s in zip(ys, sess) if s not in drop])


def arm(ys, sess):
    out = {"n": len(ys)}
    out.update(mean_test(ys, sess))
    if not all(map(math.isfinite, ys)):        # a comparison with a nonfinite value would still pick a side
        out.update({k: Undefined("NONFINITE") for k in ("share_positive", "mean_win", "mean_loss")})
        return out
    out["share_positive"] = mean([1.0 if y > 0 else 0.0 for y in ys])
    out["mean_win"] = mean([y for y in ys if y > 0])
    out["mean_loss"] = mean([y for y in ys if y < 0])
    return out
