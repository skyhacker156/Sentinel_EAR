"""Static EFF-C verification only. No solve or campaign."""
from pathlib import Path
from hashlib import sha256
import sys

root = Path(__file__).resolve().parent
original = Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'trx001_b_fc/TRX-001-B-FC.md'
base = original.read_bytes()
assert sha256(base).hexdigest() == 'e013af2e6b36da4952f7a31c685841f18d94d20d1a7ce715487a8b7c71afa4d7'
old = b'### 8.5 Estimator\n'
end = b'### 8.6 Folds\n'
assert base.count(old)==base.count(end)==1
a,b = base.index(old),base.index(end)
section = """### 8.5 Estimator
Median regression by bounded dual LAD (Arm C). For n training rows and p columns of X, minimize −yᵀd subject to Xᵀd = 0 and −1 ≤ dᵢ ≤ 1 for all n coordinates.
- Use float64 arithmetic and the training CSR design in frozen order. Call scipy.optimize.linprog(-y, A_eq=X.T.tocsr(), b_eq=np.zeros(p), bounds=(-1, 1), method="highs-ipm") with default crossover and no solver options.
- Use the ratified EFF-C environment.lock (NumPy 2.3.5, SciPy 1.17.0, bundled HiGHS 1.8.0).
- Status other than optimal: STOP.
- Recover β = −result.eqlin.marginals. Out-of-fold prediction = X_test β, as produced by this exact formulation and environment.
- y is reported DEP_DELAY in integer minutes, with no clipping or transformation.
- LAD may have multiple optimal solutions. Equal training objectives do not guarantee equal predictions. Near zero, Δ_H can change sign across solutions. Preserve all existing strict sign tests, thresholds and labels without rounding, tolerance or alternative solution selection.

""".encode()
actual=(root/'TRX-001-EFF-C.md').read_bytes()
assert actual==base[:a]+section+base[b:]
assert all(line in section for line in base[a:b].splitlines() if line.startswith((b'- Status',b'- y is')))
print('PASS: pinned base, exact replacement, unchanged prefix and suffix, STOP and target preserved')
print(sha256(actual).hexdigest())
