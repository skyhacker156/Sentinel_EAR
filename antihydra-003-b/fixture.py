"""ANTIHYDRA-003-B fixture: exact check of the sandwich lemma. Words of length <= 14; starts 2..500 for 400 steps."""
from fractions import Fraction as Fr
lam=Fr(2,3)
def T(a): return (3*a)//2
# Lemma 1: tau(w) = (1/3) sum w_i lam^i over an infinite word; test with every 14-letter prefix and both extreme tails
ok1=ok2=True
K=14
for v in range(2**K):
    w=[(v>>i)&1 for i in range(K)]
    base=Fr(1,3)*sum(Fr(e)*lam**i for i,e in enumerate(w))
    lo, hi = base, base + lam**K          # tails all-0 and all-1 (sup)
    for s in range(1,K-1):
        if all(w[:s]): ok1 &= lo >= 1-lam**s              # (i) s leading ones => tau >= 1 - lam^s
        if s>=3 and hi >= 1-lam**s and (K - s) >= 4:       # (ii) tau could reach 1 - lam^s => first s-2 letters are ones
            ok2 &= all(w[:s-2])
print("Lemma 1(i)  s leading odd steps  =>  tau >= 1 - (2/3)^s, all 14-letter prefixes:", ok1)
print("Lemma 1(ii) tau >= 1 - (2/3)^s  =>  first s-2 steps odd, all 14-letter prefixes:", ok2)
# Theorem 2 on integer orbits: halt => exists j frac_j <= lam^{b_j+1}; exists j frac_j <= lam^{b_j+3} => halt
N=400; bad=0; halts=0
for a0 in range(2,501):
    a=[a0]
    for _ in range(N+60): a.append(T(a[-1]))
    w=[x%2 for x in a]; b=[0]
    for e in w: b.append(b[-1]+(-1 if e else 2))
    tau=[Fr(1,3)*sum(Fr(w[n+i])*lam**i for i in range(60)) for n in range(N)]  # truncation < lam^60
    h=next((n for n in range(1,N+1) if b[n]<0),None)
    pre=range(h if h else N)
    A = any((1-tau[j]) <= lam**(b[j]+1) + lam**60 for j in pre if b[j]>=0)
    C = any((1-tau[j]) < lam**(b[j]+3) - lam**60 for j in pre if b[j]>=0)
    if h: halts+=1
    bad += (bool(h) and not A) or (C and not h)
print("Theorem 2 on starts 2..500 over 400 steps: halters %d; violations of either implication: %d"%(halts,bad))
