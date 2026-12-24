"""ANTIHYDRA-006-A: small exact checks behind the analytical assessment.

Range: the orbit of 8 to n = 200 and the fastest family F(n, b_n) on that range (the same range as
ANTIHYDRA-005-B), plus a few off-path lattice points with n <= 70 and at most 400 members each.
No window census beyond n <= 20 (sanity check of the window identity), no orbit extension.

Notation
  T(x) = floor(3x/2), so T(2q+d) = 3q+d for d in {0,1}; U(3q+d) = 2q+d for d in {0,1} inverts it.
  depth d(y) = number of U-steps before a value = 2 (mod 3) appears.
  window I_n = (7(3/2)^n, 8(3/2)^n] = [L_n, U_n].
  F(n,B) = {y in I_n : y = 1 mod 2^(B+1)},  J(n,B) = |F(n,B)|.
  kappa(n,B) = 1 + max depth on F(n,B);  Delta(n,B) = kappa(n,B) - floor(log3 J(n,B)) - 1.
  Along the orbit: K_fast(n) = kappa(n, b_n), J_n = J(n, b_n), D_n = Delta(n, b_n).
  run s(y) = v2(y-1) for odd y (0 for even y); margin of y in F(n,B): s(y) - (B+1).
"""
import math

def T(a): return (3 * a) // 2
def U(y): return (2 * y + y % 3) // 3
def depth(y):
    d = 0
    while y % 3 != 2:
        if y <= 1: return 10**9
        y = U(y); d += 1
    return d
def v2(x):
    r = 0
    while x % 2 == 0: x //= 2; r += 1
    return r
def run(y): return v2(y - 1) if y % 2 else 0
def ilog3(J):
    k = 0
    while 3**(k + 1) <= J: k += 1
    return k
def pow3m1(J):  # is J + 1 a power of 3 (J in {2, 8, 26, ...})?
    x = J + 1
    while x % 3 == 0: x //= 3
    return x == 1 and J >= 2

N = 200
a = [8]
for _ in range(N + 2): a.append(T(a[-1]))
w = [x % 2 for x in a]
b = [0]
for e in w: b.append(b[-1] + (-1 if e else 2))
def Lw(n): return 7 * 3**n // 2**n + 1
def Uw(n): return 8 * 3**n // 2**n
def Jc(n, B): m = 2**(B + 1); return (Uw(n) - 1) // m - (Lw(n) - 2) // m
def fam(n, B):
    m = 2**(B + 1); y0 = 1 + m * (-(-(Lw(n) - 1) // m))
    return range(y0, Uw(n) + 1, m)
def kap(n, B):
    ds = [depth(y) for y in fam(n, B)]
    return 1 + max(ds) if ds else None
assert all(run(a[n]) <= b[n] for n in range(N + 1)), "orbit fails before n = 200"

print("== Task 1: exact transfer identities ==")
ok = True; lowfall = 0
for n in range(1, N):
    l, rho = Lw(n) - 1, (7 * 3**n) % 2**n
    q = (l % 2) * 2**n + 3 * rho; eps = q // 2**(n + 1)
    ok &= eps in (0, 1) and Lw(n + 1) - 1 == T(l) + eps and (7 * 3**(n + 1)) % 2**(n + 1) == q - eps * 2**(n + 1)
    u, sig = Uw(n), (8 * 3**n) % 2**n
    q2 = (u % 2) * 2**n + 3 * sig; eps2 = q2 // 2**(n + 1)
    ok &= eps2 in (0, 1) and Uw(n + 1) == T(u) + eps2
    ok &= Lw(n + 1) - 1 <= T(Lw(n)) and T(Uw(n)) <= Uw(n + 1)
    lowfall += T(Lw(n)) == Lw(n + 1) - 1
print("T1 endpoint carries l_{n+1} = T(l_n) + eps_n (eps in {0,1}), same for U_n; T(I_n) within [L_{n+1}-1, U_{n+1}] (1<=n<200):", ok,
      "| T(L_n) = L_{n+1}-1 occurs", lowfall, "times")
print("T2 reserve b_{n+1} = b_n + 2 - 3 w_n and b_n = -n (mod 3), n <= 200:", all((b[n] + n) % 3 == 0 for n in range(N + 1)))
do, de, okf = 0, 0, True
for n in range(1, N):
    for B in range(0, int(n * math.log2(1.5)) + 5):
        J = Jc(n, B)
        if J < 1: continue
        if J <= 10**6: assert J == len(fam(n, B))
        if B >= 1: do = max(do, abs(Jc(n + 1, B - 1) - 3 * J))
        J2 = Jc(n + 1, B + 2); de = max(de, abs(8 * J2 - 3 * J))  # exact integers (no floats)
        if J2 >= 1: okf &= ilog3(J2) <= ilog3(J)
print("T3 counts on the lattice (all n<200, all B with J>=1): max|J(n+1,B-1) - 3J(n,B)| = %d (bound 5); max|J(n+1,B+2) - 3J(n,B)/8| = %d/8 (bound 13.5/8); even step never raises floor(log3 J): %s" % (do, de, okf))
ok = True
for n in range(8, N + 1):
    B = b[n]; J = Jc(n, B)
    if J == 0: continue
    y0 = fam(n, B)[0]; r = (7 * 3**n) % 2**(n + B + 1)
    for k in range(1, 9):
        M = 3**k
        ok &= y0 % M == (1 - r * pow(2, -n, M) + (2**(B + 1) if r >= 2**n else 0)) % M
print("T4a phase: y0 = 1 - r 2^-n + 2^(b+1)[r >= 2^n] (mod 3^k), r = 7*3^n mod 2^(n+b+1)  (8<=n<=200, k<=8):", ok)
ok = True; fresh = 0
for n in range(1, N):
    M = n + b[n] + 1; r = (7 * 3**n) % 2**M; r1 = (7 * 3**(n + 1)) % 2**(n + 1 + b[n + 1] + 1)
    if w[n] == 1: ok &= r1 == (3 * r) % 2**M
    else:
        beta = ((7 * 3**n) >> M) & 7; ok &= r1 == (3 * (r + 2**M * beta)) % 2**(M + 3); fresh += 3
print("T4b phase recursion: odd step r -> 3r mod 2^M (closed); even step needs 3 new binary digits of 7*3^n (n<200):", ok, "| new digits used:", fresh)
ok = True; maxsrc = {"carried only": 0, "entrant only": 0, "tie": 0, "boundary": 0, "depth 0": 0}
for n in range(1, N):
    Bp = b[n + 1]
    if Jc(n + 1, Bp) == 0: continue
    q = 2**(Bp + 2); e = (2 * pow(3, -1, q)) % q
    lo, hi = Lw(n), Uw(n) + 1
    S = []
    for res, tag in ((1, "carried"), (e, "entrant")):
        y = lo + ((res - lo) % q)
        while y <= hi:
            if Lw(n + 1) <= T(y) <= Uw(n + 1): S.append((y, "boundary" if y == hi else tag))
            y += q
    target = {y for y in fam(n + 1, Bp) if y % 3 != 2}
    ok &= {T(y) for y, _ in S} == target
    top = {}
    for y, tag in S: top[tag] = max(top.get(tag, 0), depth(y) + 1)
    best = max(top.values(), default=0)
    ok &= kap(n + 1, Bp) - 1 == best
    if best == 0: maxsrc["depth 0"] += 1
    elif top.get("carried", -1) == best and top.get("entrant", -1) == best: maxsrc["tie"] += 1
    elif top.get("carried", -1) == best: maxsrc["carried only"] += 1
    elif top.get("entrant", -1) == best: maxsrc["entrant only"] += 1
    else: maxsrc["boundary"] += 1
print("T5 exact depth transfer: positive-depth members of F(n+1,b_{n+1}) = T(F(n, b_{n+1}+1) u E(n, b_{n+1}) u {U_n+1}) (n<200):", ok)
print("    deepest member at n+1 comes from:", maxsrc)

print("== Task 2: what determines D_n ==")
rows = {}
for n in range(1, N + 1):
    B = b[n]; ys = list(fam(n, B))
    if not ys: continue
    ds = [depth(y) for y in ys]; md = max(ds)
    rows[n] = dict(B=B, J=len(ys), K=1 + md, D=md - ilog3(len(ys)), ys=ys, ds=ds, md=md)
byJ = {}
for n, r in rows.items(): byJ.setdefault(r["J"], []).append((n, r["D"]))
pairs = sorted(((J, min(v, key=lambda t: t[1]), max(v, key=lambda t: t[1])) for J, v in byJ.items() if len(v) > 1 and max(x[1] for x in v) > min(x[1] for x in v)), key=lambda t: t[1][1] - t[2][1])
print("2a equal J (hence equal J mod 3^k for every k), different D:", pairs[:4], "  (J, (n, D) low, (n, D) high)")
def Tk(x, k):
    for _ in range(k): x = T(x)
    return x
R = {k: {Tk(z, k) % 3**k for z in range(2**k)} for k in range(1, 13)}
def cword(z, k):  # parity word v of z (k letters) and c(v) = sum v_j 2^j 3^(k-1-j)
    c, x = 0, z
    for j in range(k): c += (x % 2) * 2**j * 3**(k - 1 - j); x = T(x)
    return c
okR = all(3**k * z == 2**k * Tk(z, k) + cword(z, k) for k in range(1, 11) for z in range(2**k)) and \
      all(R[k] == {(-pow(2, -k, 3**k) * cword(z, k)) % 3**k for z in range(2**k)} for k in range(1, 13))
print("2b 3^k z = 2^k T^k z + c(v(z)) for z < 2^k (k<=10), and R_k = {-2^-k c(v) mod 3^k} (k<=12):", okR)
print("   |R_k| = 2^k for k<=12:", all(len(R[k]) == 2**k for k in R),
      "| each class of R_k has exactly 2 lifts in R_{k+1} (k<=11):",
      all(sum(((c + 3**k * t) % 3**(k + 1)) in R[k + 1] for t in range(3)) == 2 for k in range(1, 12) for c in R[k]))
ok = True
for n, r in rows.items():
    y0, m, J = r["ys"][0], 2**(r["B"] + 1), r["J"]
    for k in range(1, 13):
        crit = J >= 3**k or any((y0 + j * m) % 3**k in R[k] for j in range(J))
        ok &= crit == (r["K"] > k)
print("2c [K_fast(n) > k] equals the residue criterion on (min(J,3^k), y0 mod 3^k, 2^(b+1) mod 3^k) for k<=12, n<=200:", ok)

print("== Task 3: positivity versus reachability ==")
Ds = {n: r["D"] for n, r in rows.items()}
print("3a D_n >= 0 at every step with J_n > 0:", all(d >= 0 for d in Ds.values()), "| steps with J_n>0:", len(Ds), "| D_n = 0 at", sum(d == 0 for d in Ds.values()))
ok = True; nodd = exc = drops = 0; minodd = 99
for n in range(1, N):
    if w[n] == 1 and n in rows:
        r = rows[n]; deep = [y for y, d in zip(r["ys"], r["ds"]) if d == r["md"]]
        if not any(T(y) >= Lw(n + 1) for y in deep): exc += 1; continue
        nodd += 1; r1 = rows[n + 1]
        ok &= r1["K"] >= r["K"] + 1 and r1["D"] >= r["D"] - (1 if pow3m1(r["J"]) else 0)
        minodd = min(minodd, r1["D"] - r["D"]); drops += r1["D"] < r["D"]
print("3b odd path steps: K_fast(n+1) >= K_fast(n)+1 and D_{n+1} >= D_n - [J_n+1 a power of 3]:", ok, "(%d steps, %d boundary exceptions, min change %d, decreases %d)" % (nodd, exc, minodd, drops))
ok = True; nev = 0; evd = []
for n in range(1, N):
    if w[n] == 0 and n in rows and n + 1 in rows:
        r = rows[n]; deep = [y for y, d in zip(r["ys"], r["ds"]) if d == r["md"]]
        evd.append(rows[n + 1]["D"] - r["D"])
        if any(run(y) - (r["B"] + 1) >= 3 and Lw(n + 1) <= T(y) for y in deep):
            nev += 1; ok &= rows[n + 1]["K"] >= r["K"] + 1 and rows[n + 1]["D"] >= r["D"] + 1
print("3c even path steps with a deepest member of margin >= 3: K_fast rises and D_{n+1} >= D_n + 1:", ok, "(%d steps) | all even steps: D change ranges %d..%d" % (nev, min(evd), max(evd)))
ok = True; pts = off = 0
for n in range(1, 71):
    for B in range(1, int(n * math.log2(1.5)) + 4):
        J = Jc(n, B)
        if not 1 <= J <= 400: continue
        ys = list(fam(n, B)); ds = [depth(y) for y in ys]; md = max(ds)
        deep = [y for y, d in zip(ys, ds) if d == md and T(y) >= Lw(n + 1)]
        if deep: ok &= kap(n + 1, B - 1) >= md + 2
        if any(run(y) - (B + 1) >= 3 for y in deep): ok &= kap(n + 1, B + 2) >= md + 2
        pts += 1; off += B != b[n]
print("3d same two transfer laws at lattice points n<=70, 1<=J<=400:", ok, "(%d points, %d of them off the path)" % (pts, off))
win = True
for n in range(1, 21):
    win &= [y for y in range(Lw(n), Uw(n) + 1) if depth(y) >= n] == [a[n]] and depth(a[n]) == n
print("3e window identity P_n cap I_n = {a_n}, depth(a_n) = n, checked directly for n<=20:", win)
odd = [n for n in range(3, N + 1) if w[n] == 1]
vals = [(n, n - ilog3(Jc(n, 0))) for n in odd]
print("3f positivity alone: Delta(n,0) = n - floor(log3 J(n,0)) at each odd a_n, e.g.", vals[:3], "...", vals[-2:],
      "| min Delta(n,0)/n over n>=20: %.3f | of these n, %d have n = 0 mod 3" % (min(d / n for n, d in vals if n >= 20), sum(n % 3 == 0 for n in odd)))

print("== Tasks 4 and 6: counterexamples and records ==")
r = rows[143]; y = r["ys"][r["ds"].index(r["md"])]
print("4a n=143: b=%d, J=%d, K_fast=%d, D=%d, deepest y = 1 + 2^%d * %d, depth %d, n+b = %d = 0 mod 3" % (r["B"], r["J"], r["K"], r["D"], r["B"] + 1, (y - 1) >> (r["B"] + 1), r["md"], 143 + r["B"]))
rec, best = [], -1
for n in sorted(Ds):
    if Ds[n] > best: best = Ds[n]; rec.append((n, best, rows[n]["J"]))
print("4b running record of D_n (n, D, J):", rec)
z = y
for _ in range(r["md"]): z = U(z)
line = []
x = z
for j in range(0, 33):
    t = 143 - r["md"] + j
    if Lw(t) <= x <= Uw(t) and run(x) >= b[t] + 1: line.append((t, j, run(x), b[t], run(x) - b[t] - 1, Ds[t]))
    x = T(x)
print("4c lineage of the n=143 witness: root z = %d (z = 2 mod 3) at step %d; family membership (step, depth, run, b, margin, D):" % (z, 143 - r["md"]), line)
print("   its step-141 ancestor is even and lies in E(141, b_142):", U(U(y)) % 2 == 0 and (U(U(y)) - (2 * pow(3, -1, 2**(b[142] + 2)))) % 2**(b[142] + 2) == 0)

print("== Task 5: what a bound would buy ==")
G = {n: n - ilog3(Jc(n, 0)) for n in range(1, N + 1)}
ok = all(G[n] >= (n + 1) * math.log(2, 3) - math.log(1 + 2 * (2 / 3)**n, 3) - 1e-9 for n in range(1, N + 1))
print("5a G(n) = n - floor(log3 J(n,0)) >= (n+1) log3 2 - log3(1 + 2(2/3)^n) for n<=200:", ok, "| G(200) =", G[200])
tab = [(C, max([n for n in G if G[n] <= C], default=0)) for C in (0, 5, 10, 20, 26, 27, 30, 50, 100)]
print("5b N(C) = last n <= 200 with G(n) <= C  (failure can start only at n <= N(C) when D <= C):", tab)
print("   beyond n = 200, G(n) >= %.1f, so N(C) above is final for C <= 126; orbit survives through n = 200 (checked at the top)" % ((201) * math.log(2, 3) - math.log(1 + 2 * (2 / 3)**201, 3)))

print("== Task 7: cost ==")
print("7  depth evaluations needed to know D_n for n<=200: %d (max %d at n=%d); orbit steps needed to check survival on the same range: %d"
      % (sum(r["J"] for r in rows.values()), max(r["J"] for r in rows.values()), max(rows, key=lambda n: rows[n]["J"]), N))
