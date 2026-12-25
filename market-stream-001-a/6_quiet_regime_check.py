"""Invented data only. (1) Does a second noisy volatility gauge with NO order content 'warn' of exits from quiet, even after
controlling the measured aggregate? (2) Power of a quiet-only onset test. (3) Variance implied by rising AR(1) dependence. Needs numpy."""
import numpy as np
rng = np.random.default_rng(20261225)
def logit(X, y, it=30):
    X = np.c_[np.ones(len(y)), (X-X.mean(0))/X.std(0)]; b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1/(1+np.exp(-X@b)); H = (X*(p*(1-p))[:, None]).T@X; b += np.linalg.solve(H, X.T@(y-p))
    return b, b/np.sqrt(np.diag(np.linalg.inv(H)))
S, W = 500, 23; tz = []; bz = []; rate = []; tz5 = []
for _ in range(200):
    v = np.zeros((S, W+1)); v[:, 0] = rng.normal(0, 1, S)
    for t in range(W): v[:, t+1] = .85*v[:, t] + np.sqrt(1-.85**2)*rng.normal(0, 1, S)
    m = v + rng.normal(0, .4, v.shape)            # measured aggregate volatility
    g = (v + rng.normal(0, .6, v.shape))[:, :-1]  # "coordination" gauge: really just volatility again
    a, y = m[:, :-1].ravel(), (m[:, 1:] > np.quantile(m, .5)).ravel().astype(float); g = g.ravel()
    q = a < np.quantile(a, 1/3)
    b, z = logit(np.c_[a[q], g[q]], y[q]); tz.append(z[2]); bz.append(b[2]); rate.append(y[q].mean())
print(f"quiet windows per run {int(q.sum())}; exit rate {np.mean(rate):.2f}; fake gauge after controlling the aggregate: mean z {np.mean(tz):+.1f}, odds ratio per SD {np.exp(np.mean(bz)):.2f}, flagged at 2.24 in {np.mean(np.array(tz)>2.24):.0%} of runs")
print("smallest detectable odds ratio per SD (t 2.24, 80% power), exit rate 10%, quiet third of 23 windows")
for s in (120, 250, 500, 1997):
    n = s*23/3; se = 1/np.sqrt(n*.09); print(f"  {s:5} sessions: {n:6.0f} windows, {n*.1:5.0f} exits, OR {np.exp(3.082*se):.2f}; with 1.5x error inflation {np.exp(1.5*3.082*se):.2f}")
print("AR(1) variance, fixed noise, relative to dependence 0.2:", {p: round((1-.04)/(1-p*p), 2) for p in (.2, .4, .5, .6, .8)})
