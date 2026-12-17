"""Synthetic fixtures (MARKET-001-D-C2 Examples 1 and 2, with the MARKET-002-I Y correction).

Every symbol receives a valid quote every whole second from 09:30:00. Trade prices are constant per
symbol; only quotes carry the midpoint path. Base trades are evenly spaced, so every 300 s window holds
exactly Bn base trades and every 60 s window exactly Q60 base shares.
"""
from .engine import S, at

SPEC_COMMIT = "06d6efe4e56abe6b3041e793380abc952340c8c5"
C1_COMMIT = "8c9f9db96b93e0f69638124e55f29fc23a8fe4b7"
C2_COMMIT = "2482b8e0aea5dfa9f8acebc42a733b24aae4b363"
ET_DATE = "2026-12-14"
SEED = "5e4c" * 16


def d_equal(m5):
    """Equal half-window displacements (bp) compounding to m5 (bp)."""
    return 1e4 * ((1.0 + m5 / 1e4) ** 0.5 - 1.0)


class Fixture:
    def __init__(self, name, end=at(10, 13)):
        self.name = name
        self.synthetic = True       # every fixture is synthetic; the evidence gate refuses it
        self.session_start = at(9, 30)
        self.end = end
        self.et_date = ET_DATE
        self.header_seed = SEED
        self.spec_commit, self.c1_commit, self.c2_commit = SPEC_COMMIT, C1_COMMIT, C2_COMMIT
        self.symbols = {}
        self.extra_msgs = []        # (receipt, msg) for adversarial tests
        self.drop = []              # [a, b) receipt intervals removed (feed-gap tests)
        self._frames = None
        self._sig = None

    def add(self, name, *, price, m0, d1, d2, spread_bp, base_s=None, base_size=0, base_end=None,
            extras=(), steps=(), quote_end=None):
        """steps: extra (time, mid) quote changes after the scenario path."""
        self.symbols[name] = dict(price=price, m0=m0, d1=d1, d2=d2, spread_bp=spread_bp, base_s=base_s,
                                  base_size=base_size, base_end=base_end, extras=list(extras),
                                  steps=list(steps), quote_end=quote_end)
        self._frames = None

    def mid_path(self, spec):
        m1 = spec["m0"] * (1.0 + spec["d1"] / 1e4)
        m2 = m1 * (1.0 + spec["d2"] / 1e4)
        return [(at(9, 30), spec["m0"]), (at(10, 1), m1), (at(10, 4), m2)] + spec["steps"]

    @property
    def frames(self):
        sig = (repr(self.extra_msgs), repr(self.drop))
        if self._frames is None or self._sig != sig:
            self._frames, self._sig = self._build(), sig
        return self._frames

    def _build(self):
        msgs = []   # (receipt, order, msg)
        tid = 0
        for name in sorted(self.symbols):
            sp = self.symbols[name]
            path = self.mid_path(sp)
            qend = sp["quote_end"] or self.end
            k, t = 0, self.session_start
            while t <= qend:
                while k + 1 < len(path) and path[k + 1][0] <= t:
                    k += 1
                m = path[k][1]
                half = m * sp["spread_bp"] / 2e4
                msgs.append((t, 0, {"T": "q", "S": name, "bp": m - half, "ap": m + half, "t": t}))
                t += S
            if sp["base_s"]:
                step = int(round(sp["base_s"] * S))
                bend = sp["base_end"] or self.end
                t = self.session_start + step
                while t <= bend:
                    tid += 1
                    msgs.append((t, 1, {"T": "t", "S": name, "i": tid, "p": sp["price"], "s": sp["base_size"]}))
                    t += step
            for (t, size) in sp["extras"]:
                tid += 1
                msgs.append((t, 2, {"T": "t", "S": name, "i": tid, "p": sp["price"], "s": size}))
        for (t, m) in self.extra_msgs:
            msgs.append((t, 3, m))
        msgs = [x for x in msgs if not any(a <= x[0] < b for (a, b) in self.drop)]
        msgs.sort(key=lambda x: (x[0], x[1], x[2].get("S", ""), x[2].get("i", 0)))
        frames = []
        for (t, _, m) in msgs:
            if frames and frames[-1][0] == t:
                frames[-1][1].append(m)
            else:
                frames.append((t, [m]))
        return frames


def spread_in(a, b, n):
    """n times evenly inside (a, b] (microseconds), deterministic."""
    return [a + (b - a) * (i + 1) // (n + 1) for i in range(n)]


def post_q1200():
    """U/H post-alert extras for Q60 = 1,200 (C2 timeline, base 200 every 10 s)."""
    return [(at(10, 5, 25), 900), (at(10, 5, 38), 500), (at(10, 5, 50), 1000),
            (at(10, 6, 30), 2400), (at(10, 7, 30), 600)]


def post_q1000():
    """Z post-alert extras for Q60 = 1,000 (base 250 every 15 s)."""
    return [(at(10, 5, 25), 500), (at(10, 5, 38), 500), (at(10, 5, 50), 1000),
            (at(10, 6, 30), 2000), (at(10, 7, 30), 500)]


def add_h(fx):
    """H1-H4: S = 30, 29, 28, 27 with Bn = n5 = 30, spread 1 bp, Delta-rho = 0."""
    import math
    for i, target in enumerate((30, 29, 28, 27), 1):
        m5 = target + 1.0 - math.log(2.0)
        d = d_equal(m5)
        fx.add("H%d" % i, price=50.0, m0=50.0, d1=d, d2=d, spread_bp=1.0, base_s=10, base_size=200,
               extras=post_q1200())


def add_filler(fx):
    fx.add("F1", price=20.0, m0=20.0, d1=2.0, d2=2.0, spread_bp=5.0, base_s=10, base_size=200)


W1 = (at(10, 0, 14), at(10, 2, 30))     # extras here are in W1 for every sample 10:05:00-10:05:14
W2 = (at(10, 2, 44), at(10, 5, 0))      # extras here are in W2 for every sample


def example1(u_post_move=True):
    fx = Fixture("C2-Example-1")
    add_h(fx)
    add_filler(fx)
    # W: |m5| 16, s 2, n5 50, Bn 25 (base 200 every 12 s -> Q60 1,000). At p, base gives 12 in W1 and
    # 13 in W2; 13 + 12 extras equalize both windows at 25 trades, so V1 = V2 and Delta-rho = 0.
    d = d_equal(16.0)
    fx.add("W", price=40.0, m0=40.0, d1=d, d2=d, spread_bp=2.0, base_s=12, base_size=200,
           extras=[(t, 200) for t in spread_in(*W1, 13)] + [(t, 200) for t in spread_in(*W2, 12)])
    # U: d1 3, d2 12, s 2, n5 60, Bn 30 (base 200 every 10 s -> Q60 1,200); 15 + 15 extras of 200 at $50
    # give V1 = V2 = 6,000 sh x $50 = $300k.
    m2 = 50.0 * (1 + 3.0 / 1e4) * (1 + 12.0 / 1e4)
    steps = [(at(10, 8), m2 * 1.001)] if u_post_move else []    # +10 bp at 10:08:00 (MARKET-002 M)
    fx.add("U", price=50.0, m0=50.0, d1=3.0, d2=12.0, spread_bp=2.0, base_s=10, base_size=200,
           extras=[(t, 200) for t in spread_in(*W1, 15)] + [(t, 200) for t in spread_in(*W2, 15)] + post_q1200(),
           steps=steps)
    return fx


def y_trades():
    """Corrected Y history (MARKET-002-I section 1): the 300-share trade moves from 10:05:05 to 10:04:50
    and a 300-share post-alert trade is added at 10:05:50."""
    return [(at(10, 1, 30), 2000), (at(10, 3, 30), 150), (at(10, 4, 30), 150), (at(10, 4, 50), 300),
            (at(10, 5, 50), 300), (at(10, 6, 30), 300), (at(10, 7, 30), 100)]


def example2():
    fx = Fixture("C2-Example-2")
    add_h(fx)
    add_filler(fx)
    # Z: |m5| 12, s 1, n5 120, Bn 20 (base 250 every 15 s -> Q60 1,000); 50 + 50 extras of 250 -> V1 = V2.
    d = d_equal(12.0)
    fx.add("Z", price=30.0, m0=30.0, d1=d, d2=d, spread_bp=1.0, base_s=15, base_size=250,
           extras=[(t, 250) for t in spread_in(*W1, 50)] + [(t, 250) for t in spread_in(*W2, 50)] + post_q1000())
    # Y: $10, d1 2, d2 20, s 10, n5 4, Bn 8 (history 31 sh every 37.5 s until 10:00:00; Q60 floors to 100).
    fx.add("Y", price=10.0, m0=10.0, d1=2.0, d2=20.0, spread_bp=10.0, base_s=37.5, base_size=31,
           base_end=at(10, 0), extras=y_trades())
    return fx


def example3():
    """B4: REVERSE selects Q while REMOVE and RETAIN select P (MARKET-002-I-C1_EXAMPLE3_EXPECTED.md)."""
    fx = Fixture("C1-Example-3")
    add_h(fx)
    add_filler(fx)
    d = d_equal(16.0)
    fx.add("P", price=40.0, m0=40.0, d1=d, d2=d, spread_bp=2.0, base_s=12, base_size=200,
           extras=[(t, 200) for t in spread_in(*W1, 13)] + [(t, 200) for t in spread_in(*W2, 12)])
    m2 = 50.0 * (1 + 12.0 / 1e4) * (1 + 3.0 / 1e4)
    fx.add("Q", price=50.0, m0=50.0, d1=12.0, d2=3.0, spread_bp=2.0, base_s=10, base_size=200,
           extras=[(t, 200) for t in spread_in(*W1, 15)] + [(t, 200) for t in spread_in(*W2, 15)]
           + post_q1200() + [(at(10, 10, 20), 8000)],
           steps=[(at(10, 8), m2 * 0.998)])
    return fx
