"""Checks for ADDENDUM-2. Synthetic data only. te_file is transcribed from '317 pages.pdf'
(Sentinel-Nexus-with-4-D-Second-Generation- @ 9a1fbdc), section 'TE Function (Fixed for stability)'."""
import numpy as np
from math import comb
rng = np.random.default_rng(1312)

def binq(s, n=5):
    return np.digitize(s, np.quantile(s, np.linspace(0, 1, n + 1)[1:-1]))

def te_file(X, Y, n=5):
    a, b = binq(X, n), binq(Y, n)
    yf, yp, xp = b[1:], b[:-1], a[:-1]
    jf = np.histogramdd([yf, yp, xp], bins=n, density=True)[0] + 1e-12
    m = np.histogram(yp, bins=n, density=True)[0] + 1e-12
    return -np.sum(m * np.log(m)) + np.sum(jf * np.log(jf))   # the file then applies max(0, .)

def H(*c):
    k = np.unique(np.stack(c), axis=1, return_counts=True)[1]
    p = k / k.sum()
    return -(p * np.log2(p)).sum()

def te_plugin(X, Y, n=5):
    a, b = binq(X, n), binq(Y, n)
    yf, yp, xp = b[1:], b[:-1], a[:-1]
    return H(yf, yp) - H(yp) - H(yf, yp, xp) + H(yp, xp)

def noise(N): return rng.normal(size=N), rng.normal(size=N)
def driven(N):
    x, e = noise(N); y = e.copy(); y[1:] = 0.9 * x[:-1] + 0.436 * e[1:]
    return x, y
def walks(N): x, e = noise(N); return x.cumsum(), e.cumsum()
def trends(N):
    s, t = 10 ** rng.uniform(-3, 1, 2)
    x = np.linspace(0, 10, N) + s * rng.normal(size=N)
    return x, np.r_[x[0], x[:-1]] + t * rng.normal(size=N)

for g in (noise, walks, driven, trends):
    v = np.array([te_file(*g(50)) for _ in range(1000)])
    print(f"file code, {g.__name__:7s}: max raw {v.max():.3f}; share above 0: {(v > 0).mean():.3f}")
    assert v.max() < 0
print("largest composite with TE = 0:", round(.25 + .15 + .10 + .10 * .5, 2), "(entry threshold 0.80)")
for n, N in ((5, 150), (3, 20)):
    v = [te_plugin(*noise(N), n) for _ in range(2000)]
    print(f"plug-in TE, pure noise, {n} bins, N={N}: mean {np.mean(v):.3f}, 5-95% {np.percentile(v, [5, 95]).round(3)}")
def corrected(g):
    d = []
    for _ in range(300):
        x, y = g(50); d.append(te_plugin(x, y) - np.mean([te_plugin(rng.permutation(x), y) for _ in range(30)]))
    return np.mean(d)
print("minus shuffled baseline: noise", round(corrected(noise), 3), "| driven", round(corrected(driven), 3))
# 'pressure' bands in the file: 1, 5, 30, 45, 20 trades; wins 0, 2, 9, 24, 9
P = lambda k: comb(44, k) * comb(57, 65 - k) / comb(101, 65)
print("pressure >= 0.80: 33/65 = %.2f%%; below: 11/36 = %.2f%%; Fisher p = %.3f" %
      (100*33/65, 100*11/36, sum(P(k) for k in range(8, 45) if P(k) <= P(33) * (1 + 1e-9))))
