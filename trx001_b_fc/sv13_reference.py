"""Proposed SV13 fixture only. No file inputs or analysis interface."""
from hashlib import sha256
import numpy as np

assert np.__version__ == "2.3.5"
n = 8
counts = [1, 2, 1, 3, 2, 1, 1, 2]
sums = [-3, 4, 0, 9, -1, 1, 4, -4]
rng = np.random.Generator(np.random.PCG64(20261214))
indices = np.empty((2000, n), dtype="<i8")
stats = np.empty(2000, dtype="<f8")
for b, row in enumerate(indices):
    for j in range(n):
        if j == 0 or rng.random() < 1/7:
            row[j] = rng.integers(0, n, dtype=np.int64)
        else:
            row[j] = (row[j-1] + 1) % n
    stats[b] = sum(sums[i] for i in row) / sum(counts[i] for i in row)
ci = np.percentile(stats, [2.5, 97.5], method="linear").astype("<f8")
print("numpy", np.__version__)
print("first three", indices[:3].tolist())
print("CI", [float(v).hex() for v in ci])
for name, array in zip(("indices", "stats", "CI"), (indices, stats, ci)):
    print(name, sha256(array.tobytes(order="C")).hexdigest())
