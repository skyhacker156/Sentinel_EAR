"""Synthetic sequences only; no market data. Entropy rate = H(marginal) - I(next; current).
H depends on how much of each event type occurred; only I depends on their order. Needs numpy."""
import numpy as np
rng = np.random.default_rng(20261225); K = 15
def parts(x):
    a, b = x[:-1], x[1:]; J = np.zeros((K, K)); np.add.at(J, (a, b), 1); J /= J.sum()
    p, q = J.sum(1), J.sum(0); m = J > 0
    I = (J[m]*np.log(J[m]/np.outer(p, q)[m])).sum(); Hq = -(q[q > 0]*np.log(q[q > 0])).sum()
    return (Hq-I)/np.log(K), I
def z(x, block, n=60):
    I = parts(x)[1]; s = []
    for _ in range(n):
        y = x.copy()
        for i in range(0, len(x), block): y[i:i+block] = rng.permutation(y[i:i+block])
        s.append(parts(y)[1])
    return (I-np.mean(s))/np.std(s)
flat = np.ones(K)/K
conc = np.r_[np.full(5, .16), np.full(10, .02)]
def iid(p, N): return rng.choice(K, N, p=p)
def drifting(N):                       # mix changes minute by minute, order within a minute is random
    return np.concatenate([rng.choice(K, 60, p=(conc if rng.random() < .5 else np.roll(conc, 5))) for _ in range(N//60)])
def ordered(N, p=.15):                 # flat mix, but the last state repeats with probability p
    x = iid(flat, N)
    for t in range(1, N):
        if rng.random() < p: x[t] = x[t-1]
    return x
cases = {"A even mix, random order": lambda N: iid(flat, N), "B concentrated mix, random order": lambda N: iid(conc, N),
         "C mix drifts by minute, random within": drifting, "D even mix, real sequence": ordered}
for N in (120, 900):
    print(f"window {N} s | normalized entropy | apparent order I | z full shuffle | z within-minute shuffle | share of |z|>1.96 (full, within)")
    for k, f in cases.items():
        R = []
        for _ in range(80):
            x = f(N); h, I = parts(x); R.append((h, I, z(x, N), z(x, 60)))
        R = np.array(R); m = R.mean(0); s = (abs(R[:, 2:]) > 1.96).mean(0)
        print(f"  {k:40} {m[0]:.2f}  {m[1]:.2f}  {m[2]:+.1f}  {m[3]:+.1f}   {s[0]:.2f} {s[1]:.2f}")
for d in (40, 120, 250): print(f"{d} sessions x 23 windows = {23*d}; smallest partial correlation at t 2.24, 80% power {3.082/np.sqrt(23*d):.3f}, with 1.5x error inflation {1.5*3.082/np.sqrt(23*d):.3f}")
tr = 38509593/36; print(f"SPY trades/day (published 2025 count) {tr/1e6:.2f}m; 120 sessions = {120*tr/1e6:.0f}m trades, about {120*tr/1e4:,.0f} pages of 10,000, {120*tr/1e4/200/60:.1f} h at 200/min")
