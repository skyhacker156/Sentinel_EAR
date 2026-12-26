"""Version C (E1-C2) against Version D on the same synthetic data. Usage: python -I -B tests/differential.py <path to the E1-C2 folder>
The calendar line compares D's 2,246 dates and 108 request intervals with the first 2,246 and 108 of C.
Each version runs in its own process. Events and every reported number must be bit-identical."""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def digest():
    sys.path[:0] = [os.path.join(sys.argv[2], "src"), HERE]
    import random
    import cp_calendar as K
    import cp_core as X
    import cp_decide as D
    import cp_report as R
    dates, clock = K.load_sessions(), K.Clock()
    out = {"calendar": hashlib.sha256(repr((dates[:2246], K.intervals(clock)[:108])).encode()).hexdigest()}
    for seed, size in ((1, 2246), (2, 2246), (3, 400), (4, 401), (5, 60), (6, 5)):
        rnd, table = random.Random(seed), []
        for s in range(size):
            p, bars = 40000, []
            for _ in range(390):
                path = [p]
                for _ in range(5):
                    path.append(path[-1] + rnd.randrange(-6, 7))
                bars.append((path[0] / 100, max(path) / 100, min(path) / 100, path[-1] / 100))
                p = path[-1]
            for m in rnd.sample(range(390), rnd.randrange(0, 4) if s % 60 else 8):
                bars[m] = None
            if seed == 2:                               # planted reversal, so the later rows are reached as well
                bars = shift(X, s, bars)
            table.append(bars)
        scan = X.scan_all(table)
        r = R.compute(scan, dates[:size])
        d = D.decide(R.quantities(r))
        out["seed %d, %d sessions" % (seed, size)] = [
            len(scan.events), d["row"], d["cost_row"], hashlib.sha256(repr(scan).encode()).hexdigest(),
            hashlib.sha256(json.dumps([R.plain(r), d], sort_keys=True).encode()).hexdigest()]
    print(json.dumps(out))


def shift(X, s, bars):
    for e in X.scan_session(s, bars)[0]:
        if e.F:
            for m in range(e.k + 8, e.k + 16):
                o, h, l, c = bars[m]
                x = -e.d * (0.12 if m > e.k + 8 else 0.06)
                bars[m] = (o + x, h + x, l + x, c + x)
    return bars


if __name__ == "__main__":
    if sys.argv[1] == "--digest":
        digest()
    else:
        roots = (os.path.abspath(sys.argv[1]), os.path.dirname(HERE))
        jobs = [subprocess.Popen([sys.executable, "-I", "-B", os.path.abspath(__file__), "--digest", r], stdout=subprocess.PIPE) for r in roots]
        a, b = (json.loads(j.communicate()[0]) for j in jobs)
        for k in a:
            print("%-24s %-9s %s" % (k, "identical" if a[k] == b[k] else "DIFFERS", a[k][:3] if isinstance(a[k], list) else ""))
        sys.exit(a != b)
