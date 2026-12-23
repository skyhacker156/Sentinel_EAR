"""SYNTHESIS-001-A arithmetic checks. Reads preserved records with `git show`; no reruns, no seeds, no fitting.
Run from anywhere inside the clone (needs NumPy and the two commits below): python synthesis-001-a/check.py"""
import io, json, subprocess
from fractions import Fraction as F
import numpy as np

def show(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, check=True).stdout

def wmed(q, w):
    o = np.argsort(q, kind="stable"); cs = np.cumsum(w[o])
    return q[o][np.searchsorted(cs, 0.5 * cs[-1])]

print("A. Recorded MAE(s) ladders: convex, and increasing from s = -2 to 2")
for name, c, d in (("MINI-010", "70cf092e", "trx001_mini010_e"), ("MINI-011", "45cb8f82", "trx001_mini011_e")):
    seeds = json.loads(show(c, f"{d}/run/aggregate.json"))["seed_results"]
    for k in sorted(seeds):
        f = seeds[k]["forward"]; L = f["ladder"]; v = np.array([L[str(x)] for x in sorted(map(float, L))])
        assert np.diff(v, 2).min() > 0 and np.diff(v).min() > 0 and f["sstar"]["ci_high"] < -1
        print(f"  {name} seed {k}: min 2nd difference {np.diff(v, 2).min():.4f}, s* interval upper end {f['sstar']['ci_high']:.2f}")

print("B. Clip identity on the preserved MINI-011 rows (S1 forward, S2 source, S3 reverse)")
worst, differ, n = 0.0, [], 0
for k in (1, 2, 3):
    z = np.load(io.BytesIO(show("45cb8f82", f"trx001_mini011_e/run/evidence_k{k}.npz")), allow_pickle=False)
    for s in ("S1", "S2", "S3"):
        y, p0, g, av = (z[f"{s}_{x}"] for x in ("y", "p0", "gh", "avail"))
        m = av.astype(bool) & (np.abs(g) > 0); q, w = (y - p0)[m] / g[m], np.abs(g[m]); W = w.sum() / len(y)
        e = {1: z[f"{s}_errA"].mean(), 0: z[f"{s}_errB"].mean(), -1: z[f"{s}_errC"].mean()}; med = wmed(q, w); cms = []
        for a, c in ((-1, 0), (0, 1)):
            cm = float(np.average(np.clip(q, a, c), weights=w)); cms.append(cm); n += 1
            worst = max(worst, abs((e[c] - e[a]) - W * ((c - a) - 2 * (cm - a))))
            assert (e[c] < e[a]) == (cm > (a + c) / 2)
            if (med > (a + c) / 2) != (e[c] < e[a]): differ.append((k, s, (a, c), round(float(med), 4), round(cm, 4)))
        print(f"  seed {k} {s}: s* {med:.3f}, clipped mean on [-1,0] {cms[0]:.3f}, on [0,1] {cms[1]:.3f}")
print(f"  largest identity error {worst:.1e}; comparisons {n}; median rule picks the other action in {differ}")
assert worst < 1e-12

print("C. Certificate threshold mu/(mu+R)")
for K in (8, 10, 12, 14, 15):
    L = 80 - K; r = []
    for rival, R in ((60, 10), (50, 20)):
        mu = abs(L - rival) - abs(L - 70); r.append(F(mu, mu + R))
    print(f"  BND-002 K={K}: against 60 {r[0]}, against 50 {r[1]}")
    if K >= 10: assert r[0] == F(15 - K, 20 - K) and r[1] == F(2 * L - 120, 2 * L - 100)
d = F(51, 100) * 2 - F(49, 100) * 10
print(f"  BRIDGE 0.51/0.49 law: remove's advantage over retain {float(d)}, threshold {float(F(2, 12)):.4f} against delta 0.49")

print("D. AR-MINI limit: a weight that lowers squared error can drop the winner")
v, h, T = (.80, .79, .50), (.10, .105, .0), (.05, .07, -.12); C, V = sum(a * b for a, b in zip(h, T)), sum(t * t for t in T)
pick = lambda b: max(range(3), key=lambda i: v[i] + b * T[i])
assert 0 < 1 < 2 * C / V and pick(0) == 0 and pick(1) == 1 and max(range(3), key=lambda i: v[i] + h[i]) == 0
print(f"  2*beta_star {2 * C / V:.3f} > 1, so weight 1 lowers squared error; top-1 choice moves from the winner to another")
