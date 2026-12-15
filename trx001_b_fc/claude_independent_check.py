# Claude's independent check, written from the TEXT of TRX-001-B-C1-V clause 7 / SV12, not from sv13_reference.py.
import sys, hashlib, numpy as np
from scipy.optimize import linprog
assert np.__version__ == "2.3.5"
# --- SV13 convention (fixture data values taken from Codex fixture: counts/sums are data, not algorithm) ---
n, R = 8, 2000
counts = np.array([1,2,1,3,2,1,1,2]); sums = np.array([-3,4,0,9,-1,1,4,-4])
g = np.random.Generator(np.random.PCG64(20261214))
idx = np.zeros((R, n), dtype="<i8"); st = np.zeros(R, dtype="<f8")
p = 1.0/7.0
for r in range(R):
    cur = int(g.integers(0, n))
    idx[r, 0] = cur
    for j in range(1, n):
        if g.random() < p:
            cur = int(g.integers(0, n))
        else:
            cur = (cur + 1) % n
        idx[r, j] = cur
    st[r] = sums[idx[r]].sum() / counts[idx[r]].sum()
ci = np.percentile(st, [2.5, 97.5], method="linear").astype("<f8")
print("first three", idx[:3].tolist())
print("CI", [float(v).hex() for v in ci])
for nm, a in (("indices", idx), ("stats", st), ("CI", ci)):
    print(nm, hashlib.sha256(a.tobytes(order="C")).hexdigest())
# --- SV12(a) LAD known answer via exact LP ---
x = np.array([0,1,2,3,4.]); y = np.array([1,3,5,7,40.])
# vars: b0,b1 free; u_i,v_i >=0 ; y - b0 - b1 x = u - v ; min sum(u+v)
nobs = 5; c = np.r_[0,0, np.ones(2*nobs)]
A = np.hstack([np.c_[np.ones(nobs), x], np.eye(nobs), -np.eye(nobs)]); 
res = linprog(c, A_eq=A, b_eq=y, bounds=[(None,None)]*2+[(0,None)]*(2*nobs), method="highs")
print("LAD", res.status, np.round(res.x[:2], 12).tolist(), res.fun)
# --- SV12(b) type-7 knots for df4 (K=5) ---
q = 0.05 + 0.90*np.arange(5)/4
for name, levels in (("(50,50)",(50,50)),("(30,40,30)",(30,40,30)),("(20x5)",(20,)*5),("(60,40)",(60,40))):
    v = np.repeat(np.arange(len(levels)), levels).astype(float)
    k = np.unique(np.quantile(v, q, method="linear"))
    ncol = 1 if len(k) < 3 else len(k) - 1
    print("knots", name, k.tolist(), "unique", len(k), "cols", ncol)
