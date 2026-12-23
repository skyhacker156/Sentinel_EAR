"""ANTIHYDRA-002-A small fixtures only: 3000 orbit steps, exact integers."""
from math import log2
def T(a): return (3*a)//2
def v2(x):
    r=0
    while x%2==0: x//=2; r+=1
    return r
N=3000; a=[8]; b=[0]
for n in range(N): b.append(b[-1]+(2 if a[n]%2==0 else -1)); a.append(T(a[n]))
print("Lemma 1: a_n <= 8*(3/2)^n for n<=3000 (exact: 2^n a_n <= 8*3^n):", all(2**n*a[n] <= 8*3**n for n in range(N+1)))
print("Theorem 2 bound (exact): 2^n * 2^v <= 8*3^n for v = v2(a_n - 1) and v = v2(a_n), n<=3000:", all(2**n*2**v2(a[n]-1) <= 8*3**n and 2**n*2**v2(a[n]) <= 8*3**n for n in range(N+1)))
L=log2(1.5)
rich=[k for k in range(N+1) if b[k] >= 3 + k*L]
print("steps k with b_k >= 3 + k*log2(3/2) (theorem bites at the next odd block):", len(rich), "| largest such k:", max(rich) if rich else None)
print("min over k<=3000 of (3 + k*log2(1.5) - b_k): %.2f, at k=%d; value at 3000: %.1f"%(min(3+k*L-b[k] for k in range(N+1)), min(range(N+1),key=lambda k:3+k*L-b[k]), 3+N*L-b[N]))
# explicit member of the excluded family agreeing with 8's prefix on L0 letters
L0=100; t=0
while not (b[L0]+2*t+1 >= 3 + (L0+t)*L): t+=1
s=b[L0]+2*t+1
print("family member at L=%d: 8's first %d parities, then 0^%d 1^%d; first passage exactly at its end; excluded since 2^%d * 2^%d > 8*3^%d: %s"%(L0,L0,t,s,s,L0+t,L0+t, 2**s*2**(L0+t) > 8*3**(L0+t)))
w=[x%2 for x in a[:L0]]+[0]*t+[1]*s; r=0; fp=None
for i,e in enumerate(w):
    r+= -1 if e else 2
    if r<0: fp=i+1; break
print("   first passage index",fp,"word length",len(w))
