"""BIO-MARKET-TRANSFER-001-A. INVENTED DATA ONLY. No market or biological data.

Question 1: with every connection held FIXED, do the biology scores rise when
only the size of the shared shock rises (an ordinary volatility increase)?
Question 2: is predictive-uncertainty contraction distinct from falling volatility?
Question 3: what does a few-shot held-out-channel test measure in the simplest
linear case, and does it notice structure beyond one shared activity number?
"""
import numpy as np
rng = np.random.default_rng(20261225)
corr = lambda a: np.corrcoef(a, rowvar=False)

def world(T, s):
    # f: shared shock (sd=s). Channels 0-4 load 1.0, 5-9 load 0.3. Channel 9
    # reacts to the shock one step late. Own noise sd=1. Nothing else changes.
    f = s * rng.standard_normal(T + 1)
    b = np.array([1.0] * 5 + [0.3] * 5)
    x = f[1:, None] * b + rng.standard_normal((T, 10))
    x[:, 9] = 0.5 * f[:-1] + rng.standard_normal(T)
    return x

def dnb(x):
    c = np.abs(corr(x)); iu = np.triu_indices(5, 1)
    return x[:, :5].std(0).mean() * c[:5, :5][iu].mean() / c[:5, 5:].mean()

def granger(x, src=0, dst=9):
    y, own, oth = x[1:, dst], x[:-1, dst], x[:-1, src]
    def rss(*c):
        A = np.column_stack([np.ones(len(y)), *c])
        r = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
        return (r ** 2).mean()
    return np.log(rss(own) / rss(own, oth))

print("Q1. Connections fixed; only shared-shock size s changes. Mean of 200 runs, T=2000")
print("  s   DNB index  mean corr(0-4)  mean 0.5(1+corr)  Granger 0->9  formula")
for s in (0.5, 1.0, 1.5, 2.0):
    R = []
    for _ in range(200):
        x = world(2000, s); c = corr(x)[np.triu_indices(5, 1)].mean()
        R.append((dnb(x), c, .5 * (1 + c), granger(x)))
    m = np.mean(R, 0)
    # one-lag predictor: explained variance of channel 9 = .25 s^2 * s^2/(s^2+1)
    v = .25 * s * s + 1; g = -np.log(1 - .25 * s ** 4 / (s * s + 1) / v)
    print(f" {s:3.1f}  {m[0]:8.3f}  {m[1]:12.3f}  {m[2]:15.3f}  {m[3]:12.4f}  {g:8.4f}")

print("\nQ1b. Rescaling every channel equally (x3): DNB changes, Granger does not")
x = world(20000, 1.0)
print(f"  DNB {dnb(x):.3f} -> {dnb(3*x):.3f};  Granger {granger(x):.4f} -> {granger(3*x):.4f}")

print("\nQ2. Perfect Gaussian forecaster: forecast entropy = 0.5*ln(2*pi*e*var)")
for sd in (1.0, 0.5, 0.25):
    print(f"  volatility {sd:4.2f}: entropy {0.5*np.log(2*np.pi*np.e*sd*sd):6.3f};"
          f"  after dividing by volatility {0.5*np.log(2*np.pi*np.e):6.3f}")

print("\nQ3a. True state has 1 number. Model carries d extra useless numbers.")
print("  Held-out-channel error above the floor, k training examples, 4000 runs")
print("   k   d   simulated   p/(k-p-1), p=1+d")
for k in (20, 1000):
    for d in (0, 5, 10):
        p, e = 1 + d, []
        for _ in range(4000 if k == 20 else 400):
            Z = rng.standard_normal((k, p)); y = Z[:, 0] + rng.standard_normal(k)
            w = np.linalg.lstsq(Z, y, rcond=None)[0]; w[0] -= 1
            e.append(w @ w)
        print(f" {k:4d} {d:3d}   {np.mean(e):8.4f}   {p/(k-p-1):8.4f}")

print("\nQ3b. Hidden-state model versus ONE shared activity number, held-out channel")
print("  R2 on unseen data; T=4000 train/4000 test; 9 inputs, 1 held-out channel; 100 runs")
def r2(Ztr, ytr, Zte, yte):
    A = lambda Z: np.column_stack([np.ones(len(Z)), Z])
    w = np.linalg.lstsq(A(Ztr), ytr, rcond=None)[0]
    return 1 - ((yte - A(Zte) @ w) ** 2).mean() / yte.var()
for name, second in (("one shared factor (no regimes)", 0.0), ("two genuine factors", 1.0)):
    out = []
    for _ in range(100):
        F = rng.standard_normal((8000, 2)) * [1, second]
        B = np.column_stack([np.ones(10), np.where(np.arange(10) % 2, 1., -1.)])
        X = F @ B.T + rng.standard_normal((8000, 10))
        I, y = X[:, :9], X[:, 9]; tr, te = slice(0, 4000), slice(4000, 8000)
        V = np.linalg.svd(I[tr] - I[tr].mean(0), full_matrices=False)[2][:3].T
        one = I.mean(1, keepdims=True); st = I @ V
        perm = rng.permutation(4000)
        out.append((r2(one[tr], y[tr], one[te], y[te]), r2(st[tr], y[tr], st[te], y[te]),
                    r2(st[tr][perm], y[tr], st[te][perm], y[te])))
    m = np.mean(out, 0)
    print(f"  {name:32s} one number {m[0]:.3f} | 3-number state {m[1]:.3f} | gain {m[1]-m[0]:+.3f} | mismatched {m[2]:+.3f}")
